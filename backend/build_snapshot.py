"""Streaming importer: verified BT2026 workbook -> immutable lexical SQLite snapshot.

Usage: python -m backend.build_snapshot --xlsx PATH --out PATH --expected-sha256 HEX

The SHA-256 is checked before any parsing and before any output is touched. The
workbook XML is resolved through OOXML relationships and streamed with
iterparse (rows cleared after use); no openpyxl/pandas and no whole-sheet load.
A new temp SQLite file is built next to --out and atomically replaces it only
after a successful build.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import posixpath
import re
import sqlite3
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET

from .tax_fields import LIMITATIONS as TAX_LIMITATIONS
from .tax_fields import RAW_COLUMNS, SHEET, build_taxes

SOURCE_VERSION = "2026.04.05"
VALIDATED = "VALIDATED_LEXICAL"
QUARANTINED = "NEEDS_SOURCE_REVIEW"
MAX_PART_BYTES = 512 * 1024 * 1024
NEEDED_COLUMNS = frozenset({"F", "G", "I"}) | RAW_COLUMNS
_DIGITS = re.compile(r"[0-9]+")  # ASCII only (str.isdigit accepts other scripts)
_DIGIT_LIKE = re.compile(r"[\s\u00a0]*[0-9][0-9.\s\u00a0]*")
_DASH_PREFIX = re.compile(r"[ \t\u00a0]*((?:-[ \t\u00a0]*)+)")
_CELL_REF = re.compile(r"([A-Z]{1,3})([0-9]+)")
_SHA_HEX = re.compile(r"[0-9a-fA-F]{64}")
_INSERT = "INSERT INTO records VALUES (?, ?, ?, ?, ?)"
_SCHEMA = """
PRAGMA journal_mode = OFF;
PRAGMA synchronous = OFF;
CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE records (
    source_record_id TEXT PRIMARY KEY,
    hs_code TEXT,
    row_number INTEGER,
    review_status TEXT,
    record_json TEXT NOT NULL
);
"""

COUNT_DEFINITIONS = {
    "xmlRows": "<row> elements in the BT2026 sheet XML, including header and blank rows",
    "pureAsciiCode4": "rows whose F raw is exactly 4 ASCII digits (hierarchy group nodes, not items)",
    "pureAsciiCode6": "rows whose F raw is exactly 6 ASCII digits (hierarchy nodes, not padded items)",
    "pureAsciiCode8": "rows whose F raw is exactly 8 ASCII digits; each row stored as its own record",
    "distinctCode8": "distinct 8-digit F values (8-digit codes are not unique)",
    "duplicateCode8Groups": "8-digit F values that occur on more than one row",
    "duplicateCode8GroupsPrefix98": "duplicate 8-digit groups whose code starts with 98",
    "quarantinedDigitLike": "rows whose F raw is digit-like (ASCII digits, dots, whitespace incl. NBSP) with at least 4 digits but is not exactly 4, 6 or 8 ASCII digits",
    "otherNonBlankF": "rows with non-blank F that is neither a pure code nor digit-like (e.g. header text)",
    "blankFHeadingRows": "rows with blank F and non-blank G (description headings)",
    "flaggedRecords": "stored records carrying at least one sourceFlags entry",
    "storedRecords": "records written = pureAsciiCode8 + quarantinedDigitLike",
}
LIMITATIONS = (
    "Snapshot 2026.04.05 of a source workbook; it is not a confirmation of currently applicable law.",
    "Counts are lexical filter results per countDefinitions; they say nothing about legal validity.",
    "Exact lookup returns every matching source row; duplicate codes are never merged.",
    "Description ancestry is reconstructed from the leading '-' depth in column G; records with sourceFlags need human review.",
    "Digit-like malformed codes are quarantined (NEEDS_SOURCE_REVIEW, hsNormalized null) and excluded from exact lookup.",
) + TAX_LIMITATIONS


class SnapshotImportError(Exception):
    """Import refused or failed; messages contain no host paths."""


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _open_part(zf: zipfile.ZipFile, name: str):
    try:
        info = zf.getinfo(name)
    except KeyError:
        raise SnapshotImportError(f"missing package part {name}") from None
    if info.file_size > MAX_PART_BYTES:
        raise SnapshotImportError(f"package part too large: {name}")
    return zf.open(info)


def _resolve(base_part: str, target: str) -> str:
    if target.startswith("/"):
        path = target.lstrip("/")
    else:
        path = posixpath.join(posixpath.dirname(base_part), target)
    path = posixpath.normpath(path)
    if path == ".." or path.startswith("../"):
        raise SnapshotImportError("relationship target escapes the package")
    return path


def _rels(zf: zipfile.ZipFile, part: str) -> dict:
    folder, base = posixpath.split(part)
    found = {}
    with _open_part(zf, posixpath.join(folder, "_rels", base + ".rels")) as f:
        for _, el in ET.iterparse(f):
            if _local(el.tag) == "Relationship" and el.get("TargetMode") != "External":
                found[el.get("Id")] = (el.get("Type", ""), el.get("Target", ""))
    return found


def _locate(zf: zipfile.ZipFile):
    """Return (sheet part, sharedStrings part or None) for BT2026 via relationships."""
    office = [t for typ, t in _rels(zf, "").values() if typ.endswith("/officeDocument")]
    if len(office) != 1:
        raise SnapshotImportError("workbook part not found exactly once")
    workbook = _resolve("", office[0])
    rids = []
    with _open_part(zf, workbook) as f:
        for _, el in ET.iterparse(f):
            if _local(el.tag) == "sheet" and el.get("name") == SHEET:
                rids += [v for k, v in el.attrib.items() if k.startswith("{") and _local(k) == "id"]
    if len(rids) != 1:
        raise SnapshotImportError(f"sheet {SHEET} not found exactly once")
    rels = _rels(zf, workbook)
    if rids[0] not in rels:
        raise SnapshotImportError(f"relationship for sheet {SHEET} is missing")
    sst = [_resolve(workbook, t) for typ, t in rels.values() if typ.endswith("/sharedStrings")]
    return _resolve(workbook, rels[rids[0]][1]), (sst[0] if sst else None)


def _shared_strings(zf: zipfile.ZipFile, part: str | None) -> list:
    """Indexed shared strings, raw lexical text (rich runs joined, phonetic rPh skipped)."""
    strings: list = []
    if part is None:
        return strings
    with _open_part(zf, part) as f:
        root, buf, phonetic = None, [], 0
        for event, el in ET.iterparse(f, events=("start", "end")):
            name = _local(el.tag)
            if event == "start":
                if root is None:
                    root = el
                if name == "si":
                    buf = []
                elif name == "rPh":
                    phonetic += 1
            elif name == "rPh":
                phonetic -= 1
            elif name == "t" and not phonetic:
                buf.append(el.text or "")
            elif name == "si":
                strings.append("".join(buf))
                root.clear()
    return strings


def _cell_value(c, sst: list) -> str:
    kind = c.get("t")
    if kind == "inlineStr":
        out = []
        for is_el in (x for x in c if _local(x.tag) == "is"):
            for x in is_el:
                if _local(x.tag) == "t":
                    out.append(x.text or "")
                elif _local(x.tag) == "r":
                    out += [y.text or "" for y in x if _local(y.tag) == "t"]
        return "".join(out)
    value = next((x.text or "" for x in c if _local(x.tag) == "v"), None)
    if value is None:
        return ""
    return sst[int(value)] if kind == "s" else value  # numbers stay XML lexical text


def _col_index(letters: str) -> int:
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n


def _col_letters(n: int) -> str:
    out = ""
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(65 + r) + out
    return out


def _iter_rows(zf: zipfile.ZipFile, part: str, sst: list):
    """Yield (row_number, {column: raw}) for needed columns only, one row at a time."""
    with _open_part(zf, part) as f:
        holder, last_row = None, 0
        for event, el in ET.iterparse(f, events=("start", "end")):
            name = _local(el.tag)
            if event == "start":
                if name == "sheetData":
                    holder = el
                continue
            if name != "row":
                continue
            last_row = int(el.get("r") or last_row + 1)
            cells, col_no = {}, 0
            for c in el:
                if _local(c.tag) != "c":
                    continue
                m = _CELL_REF.fullmatch(c.get("r") or "")
                col_no = _col_index(m.group(1)) if m else col_no + 1
                col = m.group(1) if m else _col_letters(col_no)
                if col in NEEDED_COLUMNS:
                    cells[col] = _cell_value(c, sst)
            yield last_row, cells
            el.clear()
            if holder is not None:
                holder.clear()


def _depth(text: str) -> int:
    m = _DASH_PREFIX.match(text)
    return m.group(1).count("-") if m else 0


def _part(raw: str, row: int) -> dict:
    return {"raw": raw, "sheet": SHEET, "cell": f"G{row}", "row": row}


def _push_heading(stack: list, loose: list, raw: str, row: int, code: str | None = None) -> None:
    depth = _depth(raw)
    if depth == 0:
        loose.append(_part(raw, row))  # undashed heading: never attached silently
        return
    while stack and stack[-1][0] >= depth:
        stack.pop()
    stack.append((depth, _part(raw, row), code))  # code: 6-digit F, None for blank-F headings


def _records(rows, file: str, sha: str, counts: dict):
    """Hierarchy state machine; yields one immutable record per 8-digit/quarantined row.

    A 4-digit group or 6-digit heading is attached only when its code prefixes
    the item code. A well-formed item outside the current group closes it and
    clears the stale nested headings; an undashed item left without any
    applicable parent is a self-contained source row (own G text only).
    """
    group, stack, loose, last_item_row = None, [], [], 0
    for row, cells in rows:
        counts["xmlRows"] += 1
        f, g = cells.get("F", ""), cells.get("G", "")
        pure = bool(_DIGITS.fullmatch(f))
        if f == "":
            if g != "":
                counts["blankFHeadingRows"] += 1
                _push_heading(stack, loose, g, row)
            continue
        if pure and len(f) == 4:
            counts["pureAsciiCode4"] += 1
            group, stack, loose = (f, _part(g, row)), [], []
            continue
        if pure and len(f) == 6:
            counts["pureAsciiCode6"] += 1
            if group is not None and group[0] != f[:4]:
                group, stack, loose = None, [], []  # 6-digit node outside the current group
            _push_heading(stack, loose, g, row, f)
            continue
        valid = pure and len(f) == 8
        if valid:
            counts["pureAsciiCode8"] += 1
        elif _DIGIT_LIKE.fullmatch(f) and sum(ch in "0123456789" for ch in f) >= 4:
            counts["quarantinedDigitLike"] += 1
        else:
            counts["otherNonBlankF"] += 1
            continue
        flags, depth = [], _depth(g)
        digits = f if valid else "".join(ch for ch in f if ch in "0123456789")
        stale_group = None
        if group is not None and group[0] != digits[:4]:
            pending = [p["cell"] for p in [group[1]] + [e[1] for e in stack] + loose if p["row"] > last_item_row]
            if pending:  # headings after the last item: unclear which code they describe
                flags.append({"code": "HEADING_NOT_APPLICABLE_TO_CODE", "cells": pending})
            stale_group = group[1]["cell"]
            if valid:  # group boundary crossed: drop the stale hierarchy
                group, stack, loose = None, [], []
            cur_group, cur_stack, cur_loose = None, [], []
        else:  # quarantined rows never mutate hierarchy state
            cur_group, cur_stack, cur_loose = group, (stack if valid else list(stack)), loose
        if depth:
            while cur_stack and cur_stack[-1][0] >= depth:
                cur_stack.pop()
        cut = next((i for i, e in enumerate(cur_stack) if e[2] is not None and e[2] != digits[:6]), None)
        if cut is not None:
            flags.append({"code": "STALE_SUBHEADING_NOT_ATTACHED", "cells": [e[1]["cell"] for e in cur_stack[cut:]]})
            del cur_stack[cut:]
        standalone = valid and depth == 0 and cur_group is None and not cur_stack and not cur_loose
        if depth == 0:
            parents = []  # do not guess which nested headings apply
            if not standalone:
                flags.append({"code": "LEAF_WITHOUT_DASH_DEPTH", "cells": [e[1]["cell"] for e in cur_stack]})
        else:
            parents = [e[1] for e in cur_stack]
            if depth != (cur_stack[-1][0] + 1 if cur_stack else 1):
                flags.append({"code": "DESCRIPTION_DEPTH_GAP", "cells": [f"G{row}"]})
        if stale_group is not None and not standalone:
            flags.append({"code": "GROUP_CODE_NOT_APPLICABLE", "cells": [stale_group]})
        if cur_group is None and not standalone:
            flags.append({"code": "NO_GROUP_HEADING", "cells": []})
        if cur_loose:
            flags.append({"code": "UNDASHED_HEADING_NOT_ATTACHED", "cells": [p["cell"] for p in cur_loose]})
        if not valid:
            flags.append({"code": "MALFORMED_CODE_QUARANTINED", "cells": [f"F{row}"]})
        last_item_row = row
        parts = ([cur_group[1]] if cur_group else []) + parents + [_part(g, row)]
        yield {
            "sourceRecordId": f"{sha}:{SHEET}:{row}",
            "hsRaw": f,
            "hsNormalized": f if valid else None,
            "descriptionRawParts": parts,
            "descriptionComposed": "\n".join(p["raw"] for p in parts),
            "unitRaw": cells.get("I", ""),
            "taxes": build_taxes(cells, row, file, sha),
            "provenance": {"file": file, "sha256": sha, "sheet": SHEET, "row": row, "cell": f"F{row}"},
            "reviewStatus": VALIDATED if valid else QUARANTINED,
            "sourceFlags": flags,
        }


def _build(zf: zipfile.ZipFile, db_path: str, file: str, sha: str) -> dict:
    sheet_part, sst_part = _locate(zf)
    sst = _shared_strings(zf, sst_part)
    counts = {key: 0 for key in COUNT_DEFINITIONS}
    codes: dict = {}
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(_SCHEMA)
        batch = []
        for rec in _records(_iter_rows(zf, sheet_part, sst), file, sha, counts):
            code = rec["hsNormalized"]
            if code is not None:
                codes[code] = codes.get(code, 0) + 1
            if rec["sourceFlags"]:
                counts["flaggedRecords"] += 1
            batch.append((rec["sourceRecordId"], code, rec["provenance"]["row"], rec["reviewStatus"],
                          json.dumps(rec, ensure_ascii=False, separators=(",", ":"))))
            if len(batch) >= 1000:
                conn.executemany(_INSERT, batch)
                batch.clear()
        conn.executemany(_INSERT, batch)
        if counts["pureAsciiCode8"] == 0:
            raise SnapshotImportError(f"no 8-digit code rows found in {SHEET}")
        dups = [c for c, n in codes.items() if n > 1]
        counts.update(
            distinctCode8=len(codes),
            duplicateCode8Groups=len(dups),
            duplicateCode8GroupsPrefix98=sum(c.startswith("98") for c in dups),
            storedRecords=counts["pureAsciiCode8"] + counts["quarantinedDigitLike"],
        )
        source = {
            "snapshot": SOURCE_VERSION,
            "file": file,
            "sha256": sha,
            "sheet": SHEET,
            "counts": counts,
            "countDefinitions": COUNT_DEFINITIONS,
            "limitations": list(LIMITATIONS),
        }
        conn.executemany("INSERT INTO metadata (key, value) VALUES (?, ?)", [
            ("source", json.dumps(source, ensure_ascii=False)),
            ("sourceVersion", json.dumps(SOURCE_VERSION)),
        ])
        conn.execute("CREATE INDEX records_hs_code ON records (hs_code)")
        conn.commit()
    finally:
        conn.close()
    with open(db_path, "rb") as fh:
        os.fsync(fh.fileno())
    return source


def import_workbook(xlsx: str, out: str, expected_sha256: str) -> dict:
    """Verify hash, stream BT2026, atomically write SQLite. Returns source metadata."""
    expected = str(expected_sha256)
    if not _SHA_HEX.fullmatch(expected):
        raise SnapshotImportError("expected sha256 must be 64 hex characters")
    with open(xlsx, "rb") as fh:  # same descriptor is hashed and then parsed
        digest = hashlib.sha256()
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
        actual = digest.hexdigest()
        if actual != expected.lower():
            raise SnapshotImportError(f"sha256 mismatch (got {actual}); nothing parsed or written")
        fh.seek(0)
        try:
            zf = zipfile.ZipFile(fh)
        except zipfile.BadZipFile as exc:
            raise SnapshotImportError("file is not a valid xlsx zip package") from exc
        with zf:
            out_dir = os.path.dirname(os.path.abspath(out))
            os.makedirs(out_dir, exist_ok=True)
            fd, tmp = tempfile.mkstemp(prefix=".tariff-", suffix=".sqlite3.tmp", dir=out_dir)
            os.close(fd)
            try:
                source = _build(zf, tmp, os.path.basename(xlsx), actual)
                os.chmod(tmp, 0o444)
                os.replace(tmp, out)
            except BaseException:
                with contextlib.suppress(FileNotFoundError):
                    os.unlink(tmp)
                raise
    return source


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m backend.build_snapshot",
        description="Build the BT2026 exact-lookup SQLite snapshot from a hash-verified xlsx.",
    )
    parser.add_argument("--xlsx", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--expected-sha256", required=True)
    args = parser.parse_args(argv)
    try:
        source = import_workbook(args.xlsx, args.out, args.expected_sha256)
    except SnapshotImportError as exc:
        print(f"import refused: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # no traceback or host paths by default
        print(f"import failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(json.dumps(source["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
