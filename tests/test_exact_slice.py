"""Exact-code slice contract tests (unittest, offline, no network).

Only the public contracts import_workbook(xlsx, out, expected_sha256) and create_app(db_path, static_dir=None,
*, expected_source_sha256=None) are exercised, plus the SQLite schema and HTTP envelope from the spec. Every expected value is hand-coded from
the supplied source evidence. None is taken from backend constants.
"""
import hashlib
import json
import os
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
import uuid
import zipfile
from xml.sax.saxutils import escape

from fastapi.testclient import TestClient

from backend.app import create_app
from backend.build_snapshot import import_workbook

SNAP = '2026.04.05'
SHEET = 'BT2026'
G8557 = ('Vải dệt thoi bằng xơ staple tổng hợp, có hàm lượng loại xơ này chiếm dưới 85% tính theo '
         'khối lượng, pha chủ yếu hoặc pha duy nhất với bông, định lượng trên 170 g/m2')
G8562 = '- Đã nhuộm:'
G8565 = '- - Vải dệt thoi khác từ xơ staple polyeste'
# (ordinal, column, raw source header, raw value in row 8565), copied by hand from the evidence table.
TAX = [
    (1, 'K', 'NK\nTT', '18'), (2, 'N', 'NK\nưu\nđãi', '12'), (3, 'Q', 'VAT', '8/10'), (4, 'T', 'ACFTA', '5'),
    (5, 'W', 'ATIGA', '0'), (6, 'Z', 'AJCEP', '5'), (7, 'AC', 'VJEPA', '5'), (8, 'AF', 'AKFTA', '0'),
    (9, 'AI', 'AANZFTA', '0'), (10, 'AL', 'AIFTA', '5'), (11, 'AO', 'VKFTA', '0'), (12, 'AR', 'VCFTA', '0'),
    (13, 'AU', 'VN-EAEU', '0'), (14, 'AX', 'CPTPP', '0'), (15, 'BA', 'AHKFTA', '12'), (16, 'BD', 'VNCU', ''),
    (17, 'BG', 'EVFTA', '0'), (18, 'BJ', 'UKVFTA', '0'), (19, 'BM', 'VN-LAO', '0'), (20, 'BP', 'VN-CAM', ''),
    (21, 'BS', 'VIFTA', '8.4'), (22, 'BV', 'RCEPT-A', '12'), (23, 'BW', 'RCEPT-B', '12'),
    (24, 'BX', 'RCEPT-C', '12'), (25, 'BY', 'RCEPT-D', '12'), (26, 'BZ', 'RCEPT-E', '12'),
    (27, 'CA', 'RCEPT-F', '12'), (28, 'CG', 'TT\nĐB', ''), (29, 'CJ', 'XK', ''), (30, 'CM', 'XK\nCP\nTPP', ''),
    (31, 'CP', 'XK\nEV', ''), (32, 'CS', 'XK\nUKV', ''), (33, 'CV', 'Thuế BV\nMT', ''),
]
LEGAL = {1: ('L', '15/2023/QĐ-TTg', 'M', '15/07/2023'), 2: ('O', '26/2023/NĐ-CP', 'P', '15/07/2023'),
         3: ('R', '181/2025/NĐ-CP', 'S', '01/07/2025')}
RCEPT = ('CB', '129/2022/NĐ-CP', 'CC', '30/12/2022')
DUP_ROWS = list(range(19076, 19085))
QUAR = {19499: '9849170\u00a0', 19501: '9849170\u00a0', 19502: '9849170\u00a0', 19512: '9849190\u00a0'}
ENVELOPE = {'lookupId', 'status', 'mode', 'inputRaw', 'normalizedInput', 'sourceVersion',
            'exactMatches', 'candidates', 'questions', 'issues'}
MAIN = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
PKG = 'http://schemas.openxmlformats.org/package/2006/relationships'
ODR = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
CTX = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'
TMP = XLSX = SHA = DB = None


class Num(str):
    """Marks a numeric (non shared-string) cell; its lexical text is written verbatim into <v>."""


def col_index(col):
    n = 0
    for ch in col:
        n = n * 26 + ord(ch) - 64
    return n


def sub(d, *keys):
    return {k: d[k] for k in keys}


def bt_rows():
    rows = {
        4: {c: h for _, c, h, _ in TAX},  # header row (position assumed; importer mapping must be fixed)
        5: {'K': Num('1'), 'U': Num('4'), 'CD': Num('27')},  # stray numeric labels, must not drive mapping
        20: {'F': '0101', 'G': 'Ngựa, lừa, la sống.'},
        21: {'F': '010121', 'G': '- Ngựa:'},
        22: {'F': '01012100', 'G': '- - Loại thuần chủng để nhân giống', 'I': 'con', 'K': Num('0')},
        8557: {'F': '5514', 'G': G8557},
        8562: {'G': G8562},
        19070: {'F': '9805', 'G': 'Nhóm 9805 (fixture)'},
    }
    # U8565 / CD8565 are decoy neighbours: they must never be read as legal/date cells.
    r = {'F': '55142300', 'G': G8565, 'I': 'kg/m/m2', 'U': 'NEIGHBOR-U', 'CD': 'NEIGHBOR-CD', 'BP': ''}
    for _, c, _, v in TAX:
        if v == '8/10':
            r[c] = v
        elif v:
            r[c] = Num(v)
    for lc, lv, dc, dv in list(LEGAL.values()) + [RCEPT]:
        r[lc], r[dc] = lv, dv
    rows[8565] = r
    for i, n in enumerate(DUP_ROWS):
        rows[n] = {'F': '98050000', 'G': f'- Dòng trùng {i}', 'I': 'kg', 'K': Num(str(i))}
    for n, raw in QUAR.items():
        rows[n] = {'F': raw, 'G': '- Mã cần rà soát'}
    return rows


def sheet_xml(rows, sst):
    out = []
    for rn in sorted(rows):
        cells = []
        for c in sorted(rows[rn], key=col_index):
            v, ref = rows[rn][c], f'{c}{rn}'
            if isinstance(v, Num):
                cells.append(f"<c r='{ref}'><v>{v}</v></c>")
            else:
                cells.append(f"<c r='{ref}' t='s'><v>{sst.setdefault(v, len(sst))}</v></c>")
        out.append(f"<row r='{rn}'>{''.join(cells)}</row>")
    return f"<?xml version='1.0' encoding='UTF-8'?><worksheet xmlns='{MAIN}'><sheetData>{''.join(out)}</sheetData></worksheet>"


def build_xlsx(path):
    sst = {}
    parts = {  # BT2026 is NOT the first sheet and uses non-positional ids, so relationships must be resolved
        'xl/worksheets/sheet1.xml': sheet_xml({8565: {'F': '99999999', 'G': 'decoy on BIA'}}, sst),
        'xl/worksheets/sheet9.xml': sheet_xml(bt_rows(), sst),
    }
    sis = ''.join(f"<si><t xml:space='preserve'>{escape(s)}</t></si>" for s in sst)
    parts['xl/sharedStrings.xml'] = (f"<?xml version='1.0' encoding='UTF-8'?><sst xmlns='{MAIN}' "
                                     f"count='{len(sst)}' uniqueCount='{len(sst)}'>{sis}</sst>")
    parts['xl/workbook.xml'] = (f"<?xml version='1.0' encoding='UTF-8'?><workbook xmlns='{MAIN}' xmlns:r='{ODR}'>"
                                f"<sheets><sheet name='BIA' sheetId='1' r:id='rId1'/>"
                                f"<sheet name='{SHEET}' sheetId='3' r:id='rId7'/></sheets></workbook>")
    parts['xl/_rels/workbook.xml.rels'] = (
        f"<?xml version='1.0' encoding='UTF-8'?><Relationships xmlns='{PKG}'>"
        f"<Relationship Id='rId1' Type='{ODR}/worksheet' Target='worksheets/sheet1.xml'/>"
        f"<Relationship Id='rId7' Type='{ODR}/worksheet' Target='worksheets/sheet9.xml'/>"
        f"<Relationship Id='rId9' Type='{ODR}/sharedStrings' Target='sharedStrings.xml'/></Relationships>")
    parts['_rels/.rels'] = (f"<?xml version='1.0' encoding='UTF-8'?><Relationships xmlns='{PKG}'>"
                            f"<Relationship Id='rId1' Type='{ODR}/officeDocument' Target='xl/workbook.xml'/>"
                            "</Relationships>")
    ov = ''.join(f"<Override PartName='/{p}' ContentType='{CTX}{t}+xml'/>" for p, t in [
        ('xl/workbook.xml', 'sheet.main'), ('xl/worksheets/sheet1.xml', 'worksheet'),
        ('xl/worksheets/sheet9.xml', 'worksheet'), ('xl/sharedStrings.xml', 'sharedStrings')])
    parts['[Content_Types].xml'] = (
        "<?xml version='1.0' encoding='UTF-8'?>"
        "<Types xmlns='http://schemas.openxmlformats.org/package/2006/content-types'>"
        "<Default Extension='rels' ContentType='application/vnd.openxmlformats-package.relationships+xml'/>"
        f"<Default Extension='xml' ContentType='application/xml'/>{ov}</Types>")
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in ('[Content_Types].xml', '_rels/.rels', 'xl/workbook.xml', 'xl/_rels/workbook.xml.rels',
                     'xl/sharedStrings.xml', 'xl/worksheets/sheet1.xml', 'xl/worksheets/sheet9.xml'):
            z.writestr(name, parts[name].encode('utf-8'))
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def ro(path):
    return sqlite3.connect(pathlib.Path(path).as_uri() + '?mode=ro', uri=True)


def find_counts(obj):
    # Locate the metadata mapping that carries the importer storedRecords count, wherever it is nested.
    if isinstance(obj, dict):
        if 'storedRecords' in obj:
            return obj
        for v in obj.values():
            found = find_counts(v)
            if found is not None:
                return found
    return None


def setUpModule():
    global TMP, XLSX, SHA, DB
    TMP = tempfile.mkdtemp(prefix='logiai-test-')
    XLSX = os.path.join(TMP, 'fixture.xlsx')
    SHA = build_xlsx(XLSX)
    DB = os.path.join(TMP, 'tariff.sqlite3')
    import_workbook(XLSX, DB, SHA)


def tearDownModule():
    shutil.rmtree(TMP, ignore_errors=True)


class ImporterTests(unittest.TestCase):
    def test_records_duplicates_and_quarantine(self):
        con = ro(DB)
        try:
            rows = con.execute('SELECT hs_code, row_number, review_status, record_json FROM records '
                               'ORDER BY row_number').fetchall()
            meta = dict(con.execute('SELECT key, value FROM metadata').fetchall())
        finally:
            con.close()
        valid = [(h, n) for h, n, s, _ in rows if s == 'VALIDATED_LEXICAL']
        self.assertEqual(valid, [('01012100', 22), ('55142300', 8565)] + [('98050000', n) for n in DUP_ROWS])
        quar = {n: (h, s, json.loads(j)) for h, n, s, j in rows if n in QUAR}
        self.assertEqual(set(quar), set(QUAR))
        for n, (h, s, rec) in quar.items():
            self.assertIsNone(h)
            self.assertEqual(s, 'NEEDS_SOURCE_REVIEW')
            self.assertEqual(rec['hsRaw'], QUAR[n])  # NBSP kept verbatim
            self.assertIsNone(rec['hsNormalized'])
        self.assertEqual(len(rows), 15)  # 4/6-digit parents, header rows and the BIA decoy are not records
        self.assertEqual(json.loads(meta['sourceVersion']), SNAP)
        src = json.loads(meta['source'])
        self.assertEqual((src['sha256'], src['sheet'], src['snapshot']), (SHA, SHEET, SNAP))

    def test_wrong_or_tampered_hash_leaves_outputs_untouched(self):
        d = tempfile.mkdtemp(dir=TMP)
        out, fresh = os.path.join(d, 'out.sqlite3'), os.path.join(d, 'fresh.sqlite3')
        with open(out, 'wb') as f:
            f.write(b'previous-output')
        tampered = os.path.join(d, 'tampered.xlsx')
        with open(XLSX, 'rb') as src, open(tampered, 'wb') as dst:
            dst.write(src.read() + b'\0')
        before = sorted(os.listdir(d))
        for xlsx, digest in ((XLSX, '0' * 64), (XLSX, SHA[::-1]), (tampered, SHA)):
            for target in (out, fresh):
                with self.assertRaises((Exception, SystemExit)):
                    import_workbook(xlsx, target, digest)
        self.assertEqual(sorted(os.listdir(d)), before)  # no new output, no leftover temp file
        with open(out, 'rb') as f:
            self.assertEqual(f.read(), b'previous-output')
        import_workbook(XLSX, out, SHA)  # a verified import replaces the old output
        con = ro(out)
        try:
            self.assertEqual(con.execute('SELECT COUNT(*) FROM records').fetchone()[0], 15)
        finally:
            con.close()


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = TestClient(create_app(DB, static_dir=None))

    def post(self, body):
        return self.c.post('/v0.1/lookups', json=body)

    def raw(self, data):
        return self.c.post('/v0.1/lookups', content=data, headers={'Content-Type': 'application/json'})

    def ok(self, raw):
        r = self.post({'mode': 'code', 'inputRaw': raw})
        self.assertEqual(r.status_code, 200, r.text)
        b = r.json()
        self.assertEqual(set(b), ENVELOPE)
        uuid.UUID(b['lookupId'])
        self.assertEqual((b['status'], b['mode'], b['inputRaw'], b['sourceVersion']), ('OK', 'code', raw, SNAP))
        self.assertEqual((b['candidates'], b['questions'], b['issues']), ([], [], []))
        return b

    def err(self, r, status, code):
        self.assertEqual(r.status_code, status, r.text)
        b = r.json()
        self.assertEqual(set(b), ENVELOPE)
        self.assertEqual(b['status'], code)  # top-level status is the contract; issue codes are specific causes
        self.assertEqual((b['exactMatches'], b['candidates'], b['questions']), ([], [], []))
        self.assertTrue(isinstance(b['issues'], list) and b['issues'])
        for i in b['issues']:
            self.assertTrue(isinstance(i['code'], str) and i['code'], i)
            self.assertTrue(isinstance(i['message'], str) and i['message'], i)
        for leak in ('Traceback', TMP, 'File "'):
            self.assertNotIn(leak, r.text)
        return b

    def test_exact_item_provenance_ancestry_and_taxes(self):
        b = self.ok('55142300')
        self.assertEqual(b['normalizedInput'], '55142300')
        (m,) = b['exactMatches']
        self.assertEqual((m['hsRaw'], m['hsNormalized'], m['unitRaw'], m['reviewStatus']),
                         ('55142300', '55142300', 'kg/m/m2', 'VALIDATED_LEXICAL'))
        self.assertTrue(m['sourceRecordId'].endswith(':BT2026:8565'))
        self.assertEqual(sub(m['provenance'], 'sha256', 'sheet', 'row', 'cell'),
                         {'sha256': SHA, 'sheet': SHEET, 'row': 8565, 'cell': 'F8565'})
        self.assertEqual([(p['raw'], p['sheet'], p['cell'], p['row']) for p in m['descriptionRawParts']],
                         [(G8557, SHEET, 'G8557', 8557), (G8562, SHEET, 'G8562', 8562),
                          (G8565, SHEET, 'G8565', 8565)])
        self.assertIn(G8565, m['descriptionComposed'])
        taxes = m['taxes']
        self.assertEqual(set(taxes), {f'tax_{i:02d}' for i in range(1, 34)})
        for o, col, header, raw in TAX:
            t = taxes[f'tax_{o:02d}']
            with self.subTest(field=o):
                self.assertEqual((t['fieldId'], t['sourceLabelRaw'], t['column'], t['rawValue']),
                                 (f'tax_{o:02d}', header, col, raw))
                self.assertTrue(isinstance(t['displayLabel'], str) and t['displayLabel'])
                self.assertEqual((t['normalizedValue'], t['rateType']), (None, 'unknown'))
                self.assertEqual(t['availability'], 'PRESENT' if raw else 'BLANK_IN_SOURCE')
                self.assertEqual(sub(t['provenance'], 'sha256', 'sheet', 'row', 'cell'),
                                 {'sha256': SHA, 'sheet': SHEET, 'row': 8565, 'cell': f'{col}8565'})
                if o in LEGAL:
                    exp = (LEGAL[o][1], LEGAL[o][3], 'source_declared_effective_date', LEGAL[o][3])
                elif 22 <= o <= 27:
                    exp = (RCEPT[1], RCEPT[3], 'unknown', None)
                else:  # no verified pair: never borrow neighbouring cells
                    exp = (None, None, 'unknown', None)
                self.assertEqual((t['legalRaw'], t['sourceDateRaw'], t['dateKind'], t['effectiveDateRaw']), exp)

    def test_dotted_and_leading_zero_inputs(self):
        for raw, norm, cells in (('5514.23.00', '55142300', ['G8557', 'G8562', 'G8565']),
                                 ('01012100', '01012100', ['G20', 'G21', 'G22']),
                                 ('0101.21.00', '01012100', ['G20', 'G21', 'G22'])):
            with self.subTest(raw=raw):
                b = self.ok(raw)
                self.assertEqual(b['normalizedInput'], norm)
                (m,) = b['exactMatches']
                self.assertEqual((m['hsRaw'], m['hsNormalized']), (norm, norm))
                self.assertEqual([p['cell'] for p in m['descriptionRawParts']], cells)
        t = self.ok('01012100')['exactMatches'][0]['taxes']
        self.assertEqual((t['tax_01']['rawValue'], t['tax_01']['availability']), ('0', 'PRESENT'))
        self.assertEqual((t['tax_02']['rawValue'], t['tax_02']['availability']), ('', 'BLANK_IN_SOURCE'))

    def test_duplicate_rows_stay_distinct_in_row_order(self):
        ms = self.ok('98050000')['exactMatches']
        self.assertEqual([m['provenance']['row'] for m in ms], DUP_ROWS)
        self.assertEqual(len({m['sourceRecordId'] for m in ms}), 9)
        self.assertEqual([m['descriptionRawParts'][-1]['raw'] for m in ms], [f'- Dòng trùng {i}' for i in range(9)])
        self.assertEqual([m['taxes']['tax_01']['rawValue'] for m in ms], [str(i) for i in range(9)])

    def test_not_found_and_quarantine_not_matchable(self):
        for raw in ('12345678', '99999999', '98491700', '98491900', '00005514'):
            with self.subTest(raw=raw):
                b = self.err(self.post({'mode': 'code', 'inputRaw': raw}), 404, 'NOT_FOUND')
                uuid.UUID(b['lookupId'])
                self.assertEqual((b['inputRaw'], b['normalizedInput']), (raw, raw))

    def test_empty_and_unsupported_strings(self):
        self.err(self.post({'mode': 'code', 'inputRaw': ''}), 400, 'EMPTY_INPUT')
        for raw in ('   ', '5514', '551423', '9849170', '9849170\u00a0', ' 55142300', '55142300 ', '55142300\n',
                    '551423000', '5514.2300', '5514.23.0', '55.14.23.00', '5514-23-00', '5514 23 00',
                    '５５１４２３００', '٥٥١٤٢٣٠٠', '5514.23.00.', '+55142300', '5514230O'):
            with self.subTest(raw=raw):
                self.err(self.post({'mode': 'code', 'inputRaw': raw}), 422, 'UNSUPPORTED_INPUT')

    def test_bad_shapes_and_malformed_json(self):
        bodies = [{'mode': 'code', 'inputRaw': v} for v in (55142300, 5514.23, None, True, ['55142300'], {'v': '1'})]
        bodies += [{'mode': 'code'}, {'inputRaw': '55142300'}, {}, {'mode': 'code', 'inputRaw': '55142300', 'x': 1}]
        for body in bodies:
            with self.subTest(body=body):
                b = self.err(self.post(body), 422, 'UNSUPPORTED_INPUT')
                for k in ('mode', 'inputRaw'):  # only string-typed request fields are echoed
                    v = body.get(k)
                    self.assertEqual(b[k], v if isinstance(v, str) else None, k)
        for data in (b'', b'{', b'{"mode":"code","inputRaw":"55142300"', b'[]', b'"55142300"', b'null',
                     b'\xff\xfe', b'{"mode":"code","inputRaw":"55142300"} trailing'):
            with self.subTest(data=data):
                b = self.err(self.raw(data), 422, 'UNSUPPORTED_INPUT')
                self.assertEqual((b['mode'], b['inputRaw'], b['normalizedInput']), (None, None, None))

    def test_other_modes_not_implemented(self):
        for mode in ('description', 'CODE', 'ai'):
            with self.subTest(mode=mode):
                b = self.err(self.post({'mode': mode, 'inputRaw': 'Vải dệt thoi polyeste'}), 501, 'UNSUPPORTED_MODE')
                self.assertEqual(b['mode'], mode)

    def test_body_cap_8kib(self):
        base = b'{"mode":"code","inputRaw":"55142300"}'
        self.assertEqual(self.raw(base + b' ' * (8192 - len(base))).status_code, 200)
        self.err(self.raw(base + b' ' * (8193 - len(base))), 422, 'UNSUPPORTED_INPUT')
        self.err(self.raw(base + b' ' * 100000), 422, 'UNSUPPORTED_INPUT')

    def test_source_metadata(self):
        r = self.c.get('/v0.1/source')
        self.assertEqual(r.status_code, 200)
        s = r.json()
        self.assertEqual(s['status'], 'OK')
        self.assertEqual((s['snapshot'], s['sha256'], s['sheet']), (SNAP, SHA, SHEET))
        self.assertIsInstance(s['file'], str)
        self.assertIsInstance(s['counts'], dict)
        self.assertTrue(isinstance(s['limitations'], list) and s['limitations'])
        self.assertNotIn(TMP, r.text)

    def test_source_unavailable(self):
        d = tempfile.mkdtemp(dir=TMP)
        missing, garbage, empty = (os.path.join(d, n) for n in ('missing.sqlite3', 'garbage.sqlite3', 'empty.sqlite3'))
        with open(garbage, 'wb') as f:
            f.write(b'not a sqlite database' * 100)
        con = sqlite3.connect(empty)
        con.execute('CREATE TABLE unrelated (x)')
        con.commit()
        con.close()
        for path in (missing, garbage, empty):
            with self.subTest(path=os.path.basename(path)):
                c = TestClient(create_app(path, static_dir=None))
                r = c.post('/v0.1/lookups', json={'mode': 'code', 'inputRaw': '55142300'})
                b = self.err(r, 503, 'SOURCE_UNAVAILABLE')
                uuid.UUID(b['lookupId'])
                self.assertEqual((b['inputRaw'], b['normalizedInput']), ('55142300', '55142300'))
                self.assertEqual(c.get('/v0.1/source').status_code, 503)
                h = c.get('/healthz')  # liveness only: independent of source availability
                self.assertEqual((h.status_code, h.json()), (200, {'status': 'ok'}))
        self.assertFalse(os.path.exists(missing))  # read-only open must not create the DB

    def test_headers_docs_cors_health(self):
        h = self.c.get('/healthz', headers={'Origin': 'https://evil.example'})
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.json(), {'status': 'ok'})
        self.assertNotIn(TMP, h.text)
        for r in (h, self.post({'mode': 'code', 'inputRaw': '55142300'})):
            csp = {p.strip() for p in r.headers.get('content-security-policy', '').split(';')}
            for d in ("default-src 'self'", "script-src 'self'", "style-src 'self'", "connect-src 'self'",
                      "img-src 'self' data:", "frame-ancestors 'none'", "base-uri 'none'"):
                self.assertIn(d, csp)
            self.assertNotEqual(r.headers.get('access-control-allow-origin'), '*')
        for path in ('/docs', '/redoc', '/openapi.json', '/docs/oauth2-redirect', '/v0.1/sessions'):
            self.assertEqual(self.c.get(path).status_code, 404, path)

    def test_index_served_from_static_dir(self):
        d = tempfile.mkdtemp(dir=TMP)
        files = {'index.html': '<!doctype html><title>LogiAI fixture</title>',
                 'styles.css': '/* logiai-css-fixture */', 'app.js': '// logiai-js-fixture'}
        for name, text in files.items():  # assets sit directly in static_dir, not static_dir/assets
            with open(os.path.join(d, name), 'w', encoding='utf-8') as f:
                f.write(text)
        c = TestClient(create_app(DB, static_dir=d))
        r = c.get('/')
        self.assertEqual(r.status_code, 200)
        self.assertIn('LogiAI fixture', r.text)
        for path, marker in (('/assets/styles.css', 'logiai-css-fixture'), ('/assets/app.js', 'logiai-js-fixture')):
            with self.subTest(path=path):
                a = c.get(path)
                self.assertEqual(a.status_code, 200, path)
                self.assertIn(marker, a.text)

    def test_expected_source_sha256_hook(self):
        body = {'mode': 'code', 'inputRaw': '55142300'}
        good = TestClient(create_app(DB, static_dir=None, expected_source_sha256=SHA))
        self.assertEqual(good.post('/v0.1/lookups', json=body).status_code, 200)
        self.assertEqual(good.get('/v0.1/source').status_code, 200)
        bad = TestClient(create_app(DB, static_dir=None, expected_source_sha256='0' * 64))
        b = self.err(bad.post('/v0.1/lookups', json=body), 503, 'SOURCE_UNAVAILABLE')
        self.assertEqual((b['inputRaw'], b['normalizedInput']), ('55142300', '55142300'))
        self.assertEqual(bad.get('/v0.1/source').status_code, 503)

    def test_invalid_count_metadata_is_unavailable(self):
        with open(DB, 'rb') as f:
            before = hashlib.sha256(f.read()).hexdigest()
        for label, bump in (('overcount', 1), ('negative', None)):
            with self.subTest(variant=label):
                d = tempfile.mkdtemp(dir=TMP)
                bad = os.path.join(d, 'bad.sqlite3')
                shutil.copyfile(DB, bad)  # never modify the published (0444) fixture itself
                os.chmod(bad, 0o644)
                con = sqlite3.connect(bad)
                try:
                    for key, value in con.execute('SELECT key, value FROM metadata').fetchall():
                        try:
                            doc = {key: json.loads(value)}
                        except (TypeError, ValueError):
                            continue
                        counts = find_counts(doc)
                        if counts is not None:
                            break
                    else:
                        self.fail('no storedRecords count in metadata')
                    n = counts['storedRecords']
                    self.assertIsInstance(n, int)
                    counts['storedRecords'] = n + bump if bump else -1
                    con.execute('UPDATE metadata SET value = ? WHERE key = ?',
                                (json.dumps(doc[key], ensure_ascii=False), key))
                    con.commit()
                finally:
                    con.close()
                c = TestClient(create_app(bad, static_dir=None))
                for raw in ('55142300', '12345678'):
                    self.err(c.post('/v0.1/lookups', json={'mode': 'code', 'inputRaw': raw}),
                             503, 'SOURCE_UNAVAILABLE')
                self.assertEqual(c.get('/v0.1/source').status_code, 503)
        with open(DB, 'rb') as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), before)


if __name__ == '__main__':
    unittest.main()
