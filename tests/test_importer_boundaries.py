"""Public-API regression for BT2026 hierarchy boundaries and tax cell presence."""
import contextlib
import hashlib
import json
import os
import sqlite3
import tempfile
import unittest
import zipfile
from xml.sax.saxutils import escape

from backend.build_snapshot import import_workbook
from backend.tax_fields import TAX_COLUMNS

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
HORSE = "Thịt ngựa, lừa, la, tươi, ướp lạnh hoặc đông lạnh"
HONEY = "Mật ong tự nhiên"
HAIR = "Tóc người, chưa xử lý, đã hoặc chưa rửa sạch hoặc gột tẩy; phế liệu tóc người"
LEAF = "- - Vải vân chéo khác từ xơ staple polyeste"
ROWS = (  # (F or "" for no F cell, G, extra cells {col: (kind, value)})
    ("0204", "Thịt cừu hoặc dê, tươi, ướp lạnh hoặc đông lạnh", {}),
    ("02041000", "- Thịt cừu non, tươi hoặc ướp lạnh", {}),
    ("02050000", HORSE, {"K": ("n", "0"), "N": ("s", "")}),  # Q deliberately absent
    ("0408", "Trứng chim và trứng gia cầm, đã bóc vỏ", {}),
    ("04089900", "- Loại khác", {}),
    ("04090000", HONEY, {}),
    ("0410", "Côn trùng và sản phẩm ăn được gốc động vật, chưa được chi tiết hoặc ghi ở nơi khác", {}),
    ("04101000", "- Côn trùng", {}),
    ("05010000", HAIR, {}),
    ("5514", "Vải dệt thoi từ xơ staple tổng hợp, pha chủ yếu với bông", {}),
    ("", "- Đã nhuộm:", {}),
    ("55142300", LEAF, {}),
    ("55142300", LEAF, {}),  # duplicate code, separate record
)


def build_xlsx(path):
    sst, rows = [], []
    for r, (f, g, extra) in enumerate(ROWS, start=1):
        cells = {**({"F": ("s", f)} if f else {}), "G": ("s", g), **extra}
        xml = []
        for col in sorted(cells, key=lambda c: (len(c), c)):
            kind, val = cells[col]
            if kind == "s":
                if val not in sst:
                    sst.append(val)
                xml.append(f'<c r="{col}{r}" t="s"><v>{sst.index(val)}</v></c>')
            else:
                xml.append(f'<c r="{col}{r}"><v>{val}</v></c>')
        rows.append(f'<row r="{r}">' + "".join(xml) + "</row>")
    rel = f'<Relationships xmlns="{PKG}">'
    parts = {
        "_rels/.rels": rel + f'<Relationship Id="rId1" Type="{REL}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'<workbook xmlns="{NS}" xmlns:r="{REL}"><sheets><sheet name="BT2026" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": rel + f'<Relationship Id="rId1" Type="{REL}/worksheet" Target="worksheets/sheet1.xml"/>'
        f'<Relationship Id="rId2" Type="{REL}/sharedStrings" Target="sharedStrings.xml"/></Relationships>',
        "xl/sharedStrings.xml": f'<sst xmlns="{NS}" count="{len(sst)}" uniqueCount="{len(sst)}">'
        + "".join(f"<si><t>{escape(t)}</t></si>" for t in sst) + "</sst>",
        "xl/worksheets/sheet1.xml": f'<worksheet xmlns="{NS}"><sheetData>' + "".join(rows) + "</sheetData></worksheet>",
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, body in parts.items():
            zf.writestr(name, HDR + body)


class ImporterBoundaryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        xlsx = os.path.join(cls.tmp.name, "fixture.xlsx")
        build_xlsx(xlsx)
        with open(xlsx, "rb") as fh:
            sha = hashlib.sha256(fh.read()).hexdigest()
        out = os.path.join(cls.tmp.name, "out", "snapshot.sqlite3")
        cls.source = import_workbook(xlsx, out, sha)
        with contextlib.closing(sqlite3.connect(out)) as conn:
            rows = conn.execute("SELECT row_number, hs_code, record_json FROM records ORDER BY row_number").fetchall()
        cls.recs = {r: json.loads(j) for r, _, j in rows}
        cls.hs = [h for _, h, _ in rows]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def cells(self, row):
        return [p["cell"] for p in self.recs[row]["descriptionRawParts"]]

    def test_standalone_items_drop_stale_group(self):
        for row, raw in ((3, HORSE), (6, HONEY), (9, HAIR)):
            rec = self.recs[row]
            self.assertEqual(rec["descriptionRawParts"], [{"raw": raw, "sheet": "BT2026", "cell": f"G{row}", "row": row}])
            self.assertEqual(rec["descriptionComposed"], raw)
            self.assertEqual((rec["hsRaw"], rec["hsNormalized"]), (ROWS[row - 1][0], ROWS[row - 1][0]))
            self.assertEqual((rec["provenance"]["cell"], rec["provenance"]["row"]), (f"F{row}", row))
            self.assertEqual((rec["sourceFlags"], rec["reviewStatus"]), ([], "VALIDATED_LEXICAL"))

    def test_in_group_and_nested_chain_retained(self):
        self.assertEqual(self.cells(2), ["G1", "G2"])
        self.assertEqual(self.cells(5), ["G4", "G5"])
        self.assertEqual(self.cells(8), ["G7", "G8"])
        for row in (12, 13):
            self.assertEqual(self.cells(row), ["G10", "G11", f"G{row}"])
            self.assertEqual(self.recs[row]["sourceFlags"], [])
        self.assertEqual(self.hs.count("55142300"), 2)
        c = self.source["counts"]
        self.assertEqual((c["xmlRows"], c["pureAsciiCode4"], c["pureAsciiCode8"], c["distinctCode8"]), (13, 4, 9, 8))
        self.assertEqual((c["duplicateCode8Groups"], c["blankFHeadingRows"], c["flaggedRecords"], c["storedRecords"]), (1, 1, 0, 9))

    def test_tax_fields_and_cell_presence(self):
        taxes = self.recs[3]["taxes"]
        self.assertEqual(list(taxes), [f"tax_{i:02d}" for i in range(1, 34)])
        for (fid, tax), (col, label) in zip(taxes.items(), TAX_COLUMNS):
            self.assertEqual((tax["fieldId"], tax["column"], tax["sourceLabelRaw"]), (fid, col, label))
            self.assertEqual(tax["provenance"]["cell"], f"{col}3")
            self.assertIs(tax["provenance"]["cellPresent"], col in ("K", "N"))
            if col != "K":
                self.assertEqual((tax["rawValue"], tax["availability"]), ("", "BLANK_IN_SOURCE"))
        k, n, q = taxes["tax_01"], taxes["tax_02"], taxes["tax_03"]
        self.assertEqual((k["column"], k["rawValue"], k["availability"]), ("K", "0", "PRESENT"))
        self.assertEqual((n["column"], n["rawValue"]), ("N", ""))
        self.assertIs(n["provenance"]["cellPresent"], True)
        self.assertEqual((q["column"], q["rawValue"]), ("Q", ""))
        self.assertIs(q["provenance"]["cellPresent"], False)


if __name__ == "__main__":
    unittest.main()
