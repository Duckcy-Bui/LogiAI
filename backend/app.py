'''LogiAI exact HS-code lookup API (prototype slice; requires review before use).

Scope: exact code lookup against a read-only SQLite snapshot of sheet BT2026.
No AI, no fuzzy/name search, no accounts/sessions/sync. Results are lexical
values from source snapshot 2026.04.05, not a current legal confirmation.
'''
from __future__ import annotations

import json
import os
import re
import sqlite3
import uuid
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from .tax_fields import EFFECTIVE, LEGAL_DATE, TAX_COLUMNS, UNKNOWN, display_label

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = REPO_ROOT / 'data' / 'build' / 'tariff.sqlite3'
DEFAULT_STATIC_DIR = REPO_ROOT / 'web'
SOURCE_VERSION = '2026.04.05'
SOURCE_SHEET = 'BT2026'
VALIDATED = 'VALIDATED_LEXICAL'
TAX_FIELD_COUNT = 33
MAX_BODY_BYTES = 8 * 1024
LOOKUP_KEYS = frozenset({'mode', 'inputRaw'})
SOURCE_KEYS = frozenset({'snapshot', 'file', 'sha256', 'sheet', 'counts', 'limitations'})
# Importer metadata count names; all must be present as non-negative ints.
COUNT_KEYS = frozenset({
    'xmlRows', 'pureAsciiCode4', 'pureAsciiCode6', 'pureAsciiCode8', 'distinctCode8',
    'duplicateCode8Groups', 'duplicateCode8GroupsPrefix98', 'quarantinedDigitLike',
    'otherNonBlankF', 'blankFHeadingRows', 'flaggedRecords', 'storedRecords'})
# Pinned identity of the original BT2026 workbook. Only the deployed module-level app
# passes it as expected_source_sha256; tests may pass a fixture SHA or None.
ORIGINAL_SOURCE_SHA256 = '2b55f20eed3f913ed4952a339f19629edbc50aab5efab4913f0012edeed0418f'
# Declared counts that any metadata claiming the original SHA must carry.
ORIGINAL_SOURCE_COUNTS = {
    'pureAsciiCode8': 12000, 'quarantinedDigitLike': 4, 'duplicateCode8Groups': 78,
    'distinctCode8': 11871, 'xmlRows': 19901, 'pureAsciiCode4': 1081, 'pureAsciiCode6': 2034}
QUARANTINED = 'NEEDS_SOURCE_REVIEW'
TAX_KEYS = frozenset(f'tax_{i:02d}' for i in range(1, TAX_FIELD_COUNT + 1))
# (name, declared type, is primary key) of the importer's records table, in column order.
RECORD_COLUMNS = (
    ('source_record_id', 'TEXT', True), ('hs_code', 'TEXT', False),
    ('row_number', 'INTEGER', False), ('review_status', 'TEXT', False),
    ('record_json', 'TEXT', False))
# Actual importer record_json contract (backend/build_snapshot.py _records and
# backend/tax_fields.py build_taxes). Record and tax provenance use the integer key 'row'.
RECORD_KEYS = frozenset({
    'sourceRecordId', 'hsRaw', 'hsNormalized', 'descriptionRawParts', 'descriptionComposed',
    'unitRaw', 'taxes', 'provenance', 'reviewStatus', 'sourceFlags'})
RECORD_PROVENANCE_KEYS = frozenset({'file', 'sha256', 'sheet', 'row', 'cell'})
TAX_PROVENANCE_KEYS = RECORD_PROVENANCE_KEYS | {'cellPresent'}
PART_KEYS = frozenset({'raw', 'sheet', 'cell', 'row'})
FLAG_KEYS = frozenset({'code', 'cells'})
TAX_OBJECT_KEYS = frozenset({
    'fieldId', 'sourceLabelRaw', 'displayLabel', 'column', 'rawValue', 'normalizedValue',
    'rateType', 'availability', 'legalRaw', 'sourceDateRaw', 'dateKind', 'effectiveDateRaw',
    'provenance'})
# Per tax field, taken from the fixed mapping only:
# (fieldId, column, sourceLabelRaw, displayLabel, legal/date columns mapped, dateKind).
TAX_SPECS = tuple(
    ('tax_%02d' % ordinal, column, label, display_label(label),
     ordinal in LEGAL_DATE, LEGAL_DATE.get(ordinal, (None, None, UNKNOWN))[2])
    for ordinal, (column, label) in enumerate(TAX_COLUMNS, start=1))
if tuple(spec[0] for spec in TAX_SPECS) != tuple(sorted(TAX_KEYS)):
    raise RuntimeError('BT2026 tax mapping must define exactly tax_01..tax_33')
SHA256_RE = re.compile(r'[0-9a-f]{64}')
CODE8_GLOB = '[0-9]' * 8
# Explicit [0-9] (not the Unicode-aware digit class) so only ASCII digits match.
# Always used with fullmatch: no trimming, padding or numeric casting anywhere.
CODE8_RE = re.compile(r'[0-9]{8}')
DOTTED_RE = re.compile(r'[0-9]{4}[.][0-9]{2}[.][0-9]{2}')

CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; "
    "img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; "
    "object-src 'none'; form-action 'self'"
)
SECURITY_HEADERS = {
    'Content-Security-Policy': CSP,
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'Referrer-Policy': 'no-referrer',
    'Cross-Origin-Opener-Policy': 'same-origin',
    'Cross-Origin-Resource-Policy': 'same-origin',
}


class SourceUnavailable(Exception):
    '''Snapshot DB missing, unreadable, wrong version or structurally unexpected.'''


class SafeJSONResponse(JSONResponse):
    '''ASCII-escaped strict JSON so echoed input (e.g. lone surrogates) cannot break encoding.'''

    def render(self, content) -> bytes:
        return json.dumps(content, ensure_ascii=True, allow_nan=False,
                          separators=(',', ':')).encode('ascii')


def envelope(http_status, status, *, issues=(), mode=None, input_raw=None,
             normalized=None, source_version=None, exact=(), lookup_id=None):
    body = {
        'lookupId': lookup_id,
        'status': status,
        'mode': mode,
        'inputRaw': input_raw,
        'normalizedInput': normalized,
        'sourceVersion': source_version,
        'exactMatches': list(exact),
        'candidates': [],
        'questions': [],
        'issues': [{'code': code, 'message': message} for code, message in issues],
    }
    return SafeJSONResponse(body, status_code=http_status)


def _reject_constant(name):
    raise ValueError('non-standard JSON constant')


def _reject_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError('duplicate JSON key')
        obj[key] = value
    return obj


def parse_strict_json(raw: bytes):
    '''UTF-8 only; NaN/Infinity, duplicate keys and a BOM all raise ValueError.'''
    return json.loads(raw.decode('utf-8'), parse_constant=_reject_constant,
                      object_pairs_hook=_reject_duplicate_keys)


def _loads_strict(text):
    '''Strict JSON for stored TEXT values; a non-str value (BLOB/INTEGER) raises TypeError.'''
    if not isinstance(text, str):
        raise TypeError('stored JSON must be TEXT')
    return json.loads(text, parse_constant=_reject_constant,
                      object_pairs_hook=_reject_duplicate_keys)


async def read_capped_body(request: Request):
    '''Return body bytes, or None as soon as more than MAX_BODY_BYTES would be buffered.'''
    declared = request.headers.get('content-length', '')
    if declared.isascii() and declared.isdigit():
        # Compare by digit count first: int() on a huge digit string can raise ValueError.
        digits = declared.lstrip('0')
        if len(digits) > len(str(MAX_BODY_BYTES)) or (digits and int(digits) > MAX_BODY_BYTES):
            return None
    buf = bytearray()
    async for chunk in request.stream():
        if len(buf) + len(chunk) > MAX_BODY_BYTES:
            return None
        buf += chunk
    return bytes(buf)


def _connect_ro(db_path: Path) -> sqlite3.Connection:
    # mode=ro never creates a missing file; every request opens its own connection.
    uri = 'file:' + quote(str(Path(db_path).resolve()), safe='/') + '?mode=ro'
    try:
        return sqlite3.connect(uri, uri=True, timeout=2.0)
    except sqlite3.Error as exc:
        raise SourceUnavailable() from exc


def _read_meta(conn: sqlite3.Connection, key: str):
    try:
        row = conn.execute('SELECT value FROM metadata WHERE key = ?', (key,)).fetchone()
        value = None if row is None else _loads_strict(row[0])
    except (sqlite3.Error, ValueError, TypeError, RecursionError) as exc:
        raise SourceUnavailable() from exc
    if row is None:
        raise SourceUnavailable()
    return value


def _check_version(conn: sqlite3.Connection) -> str:
    if _read_meta(conn, 'sourceVersion') != SOURCE_VERSION:
        raise SourceUnavailable()
    return SOURCE_VERSION


def _is_count(value) -> bool:
    return type(value) is int and value >= 0


def _validated_source(conn: sqlite3.Connection, expected_sha256) -> dict:
    '''Validate source identity/schema/counts; any mismatch raises SourceUnavailable.

    Record-derived counts are remeasured and compared with the metadata's own declared
    values (no fixture numbers hardcoded). xmlRows, pureAsciiCode4, pureAsciiCode6 and the
    other non-record counts cannot be remeasured and stay source-declared. The full DB file
    SHA-256 is verified out of band by the privileged runner, so it is not hashed here.
    '''
    _check_version(conn)
    source = _read_meta(conn, 'source')
    if not isinstance(source, dict) or not SOURCE_KEYS <= source.keys():
        raise SourceUnavailable()
    sha, file, counts = source['sha256'], source['file'], source['counts']
    if (source['snapshot'] != SOURCE_VERSION or source['sheet'] != SOURCE_SHEET
            or not isinstance(file, str) or file == ''
            or not isinstance(sha, str) or not SHA256_RE.fullmatch(sha)
            or not isinstance(source['limitations'], list)
            or not isinstance(counts, dict) or counts.keys() != COUNT_KEYS
            or not all(_is_count(value) for value in counts.values())):
        raise SourceUnavailable()
    if expected_sha256 is not None and sha != expected_sha256:
        raise SourceUnavailable()
    if sha == ORIGINAL_SOURCE_SHA256 and any(
            counts[key] != value for key, value in ORIGINAL_SOURCE_COUNTS.items()):
        raise SourceUnavailable()
    try:
        columns = tuple(
            (name, str(ctype).upper(), pk > 0) for name, ctype, pk in conn.execute(
                'SELECT name, type, pk FROM pragma_table_info(?) ORDER BY cid', ('records',)))
        hs_index = False
        for name, unique, partial in conn.execute(
                'SELECT name, [unique], partial FROM pragma_index_list(?)', ('records',)).fetchall():
            info = [row[0] for row in conn.execute(
                'SELECT name FROM pragma_index_info(?) ORDER BY seqno', (name,))]
            if unique == 0 and partial == 0 and info == ['hs_code']:
                hs_index = True
        stored, code8, quarantined, distinct, bad_rows = conn.execute(
            "SELECT COUNT(*), COUNT(hs_code), COALESCE(SUM(hs_code IS NULL), 0), "
            "COUNT(DISTINCT hs_code), COALESCE(SUM("
            "typeof(source_record_id) <> 'text' OR typeof(row_number) <> 'integer' "
            "OR typeof(review_status) <> 'text' OR typeof(record_json) <> 'text' "
            "OR (hs_code IS NULL AND review_status <> ?) "
            "OR (hs_code IS NOT NULL AND (typeof(hs_code) <> 'text' OR hs_code NOT GLOB ? "
            "OR review_status <> ?))"
            "), 0) FROM records", (QUARANTINED, CODE8_GLOB, VALIDATED)).fetchone()
        dup_groups, dup_groups_98 = conn.execute(
            'SELECT COUNT(*), COALESCE(SUM(hs_code GLOB ?), 0) FROM ('
            'SELECT hs_code FROM records WHERE hs_code IS NOT NULL '
            'GROUP BY hs_code HAVING COUNT(*) > 1)', ('98*',)).fetchone()
    except (sqlite3.Error, TypeError, ValueError) as exc:
        raise SourceUnavailable() from exc
    measured = {
        'storedRecords': stored, 'pureAsciiCode8': code8, 'quarantinedDigitLike': quarantined,
        'distinctCode8': distinct, 'duplicateCode8Groups': dup_groups,
        'duplicateCode8GroupsPrefix98': dup_groups_98}
    if (columns != RECORD_COLUMNS or not hs_index or bad_rows != 0
            or any(counts[key] != value for key, value in measured.items())):
        raise SourceUnavailable()
    return {key: source[key] for key in
            ('snapshot', 'file', 'sha256', 'sheet', 'counts', 'limitations')}


def _is_str(value) -> bool:
    return type(value) is str


def _keys_are(value, keys) -> bool:
    return type(value) is dict and value.keys() == keys


def _provenance_ok(prov, keys, source, row_number, cell) -> bool:
    return (_keys_are(prov, keys)
            and _is_str(prov['file']) and prov['file'] == source['file']
            and _is_str(prov['sha256']) and prov['sha256'] == source['sha256']
            and prov['sheet'] == SOURCE_SHEET
            and type(prov['row']) is int and prov['row'] == row_number
            and prov['cell'] == cell)


def _parts_ok(parts, composed, row_number) -> bool:
    '''Ordered G-column parts: ancestors in sheet order, ending with the record's own G cell.'''
    if type(parts) is not list or not parts or not _is_str(composed):
        return False
    previous = None
    for part in parts:
        if not (_keys_are(part, PART_KEYS) and _is_str(part['raw'])
                and part['sheet'] == SOURCE_SHEET and type(part['row']) is int
                and part['cell'] == 'G%d' % part['row']
                and (previous is None or part['row'] > previous)):
            return False
        previous = part['row']
    return previous == row_number and composed == '\n'.join(part['raw'] for part in parts)


def _flags_ok(flags) -> bool:
    return type(flags) is list and all(
        _keys_are(flag, FLAG_KEYS) and _is_str(flag['code']) and flag['code'] != ''
        and type(flag['cells']) is list and all(_is_str(cell) for cell in flag['cells'])
        for flag in flags)


def _tax_ok(tax, spec, row_number, source) -> bool:
    '''One tax object against the fixed mapping; rawValue is never converted.'''
    field_id, column, label, display, mapped, date_kind = spec
    if not _keys_are(tax, TAX_OBJECT_KEYS):
        return False
    raw, legal, date, prov = (
        tax['rawValue'], tax['legalRaw'], tax['sourceDateRaw'], tax['provenance'])
    if mapped:
        dates_ok = _is_str(legal) and _is_str(date)
    else:
        dates_ok = legal is None and date is None
    if date_kind == EFFECTIVE:
        effective_ok = _is_str(date) and tax['effectiveDateRaw'] == date
    else:
        effective_ok = tax['effectiveDateRaw'] is None
    # An absent cell must be blank; a present cell may still hold a blank value.
    return (dates_ok and effective_ok and _is_str(raw)
            and tax['fieldId'] == field_id and tax['column'] == column
            and tax['sourceLabelRaw'] == label and tax['displayLabel'] == display
            and tax['availability'] == ('PRESENT' if raw != '' else 'BLANK_IN_SOURCE')
            and tax['normalizedValue'] is None and tax['rateType'] == 'unknown'
            and tax['dateKind'] == date_kind
            and _provenance_ok(prov, TAX_PROVENANCE_KEYS, source, row_number,
                               '%s%d' % (column, row_number))
            and type(prov['cellPresent']) is bool
            and (prov['cellPresent'] or raw == ''))


def _record_ok(item, record_id, row_number, review_status, hs_code, source) -> bool:
    '''Validate the importer's actual record_json contract without changing any value.

    Proves shape, fixed tax mapping and provenance only. Lexical strings are returned
    exactly as stored; nothing here infers legal applicability.
    '''
    if not (_keys_are(item, RECORD_KEYS) and type(row_number) is int
            and _is_str(hs_code) and CODE8_RE.fullmatch(hs_code)
            and review_status == VALIDATED):
        return False
    expected_id = '{}:{}:{}'.format(source['sha256'], SOURCE_SHEET, row_number)
    taxes = item['taxes']
    return (record_id == expected_id and item['sourceRecordId'] == expected_id
            and _is_str(item['hsRaw']) and item['hsRaw'] == hs_code
            and _is_str(item['hsNormalized']) and item['hsNormalized'] == hs_code
            and item['reviewStatus'] == VALIDATED
            and _parts_ok(item['descriptionRawParts'], item['descriptionComposed'], row_number)
            and _is_str(item['unitRaw'])
            and _flags_ok(item['sourceFlags'])
            and _provenance_ok(item['provenance'], RECORD_PROVENANCE_KEYS, source,
                               row_number, 'F%d' % row_number)
            and _keys_are(taxes, TAX_KEYS)
            and all(_tax_ok(taxes[spec[0]], spec, row_number, source) for spec in TAX_SPECS))


def find_exact(db_path: Path, hs_code: str, expected_sha256=None):
    '''Return (sourceVersion, items): every validated row for hs_code, in sheet row order.'''
    conn = _connect_ro(db_path)
    try:
        source = _validated_source(conn, expected_sha256)
        try:
            rows = conn.execute(
                'SELECT source_record_id, row_number, review_status, record_json FROM records '
                'WHERE hs_code = ? ORDER BY row_number, source_record_id', (hs_code,)).fetchall()
            items = [(rid, rownum, status, _loads_strict(text))
                     for rid, rownum, status, text in rows]
        except (sqlite3.Error, ValueError, TypeError, RecursionError) as exc:
            raise SourceUnavailable() from exc
    finally:
        conn.close()
    # Every row for the code is checked; none is silently filtered, merged or reordered.
    for rid, rownum, status, item in items:
        try:
            ok = _record_ok(item, rid, rownum, status, hs_code, source)
        except (TypeError, ValueError, KeyError, AttributeError, RecursionError) as exc:
            raise SourceUnavailable() from exc
        if not ok:
            raise SourceUnavailable()
    return SOURCE_VERSION, [item for _, _, _, item in items]


def load_source(db_path: Path, expected_sha256=None) -> dict:
    conn = _connect_ro(db_path)
    try:
        source = _validated_source(conn, expected_sha256)
    finally:
        conn.close()
    return {'status': 'OK', **source}


def _unavailable(**kw):
    return envelope(503, 'SOURCE_UNAVAILABLE', issues=[(
        'SOURCE_UNAVAILABLE', 'Tariff source snapshot is unavailable.')], **kw)


def _error(**kw):
    return envelope(500, 'ERROR', issues=[('ERROR', 'Unexpected server error.')], **kw)


async def handle_lookup(request: Request, db: Path, expected_sha256=None):
    body = await read_capped_body(request)
    if body is None:
        return envelope(422, 'UNSUPPORTED_INPUT', issues=[(
            'BODY_TOO_LARGE', 'Request body exceeds 8 KiB.')])
    try:
        payload = parse_strict_json(body)
    except (ValueError, RecursionError):
        return envelope(422, 'UNSUPPORTED_INPUT', issues=[(
            'MALFORMED_JSON', 'Request body is not valid JSON.')])
    mode = raw = None
    if isinstance(payload, dict):
        # Echo a field only when it is present and a string; otherwise it echoes null.
        if isinstance(payload.get('mode'), str):
            mode = payload['mode']
        if isinstance(payload.get('inputRaw'), str):
            raw = payload['inputRaw']
    if (not isinstance(payload, dict) or payload.keys() != LOOKUP_KEYS
            or mode is None or raw is None):
        return envelope(422, 'UNSUPPORTED_INPUT', mode=mode, input_raw=raw, issues=[(
            'BAD_SHAPE', 'Body must be a JSON object with exactly the string fields mode and inputRaw.')])
    if mode != 'code':
        return envelope(501, 'UNSUPPORTED_MODE', mode=mode, input_raw=raw, issues=[(
            'UNSUPPORTED_MODE', 'Only mode code is implemented in this version.')])
    if raw == '':
        return envelope(400, 'EMPTY_INPUT', mode='code', input_raw=raw, issues=[(
            'EMPTY_INPUT', 'Enter an HS code.')])
    if not (CODE8_RE.fullmatch(raw) or DOTTED_RE.fullmatch(raw)):
        return envelope(422, 'UNSUPPORTED_INPUT', mode='code', input_raw=raw, issues=[(
            'UNSUPPORTED_CODE_FORMAT',
            'Use exactly 8 digits (55142300) or 4.2.2 dotted form (5514.23.00); '
            '4/6-digit headings are not looked up.')])
    normalized = raw.replace('.', '')
    # Lookup processing starts here: the id and validated context survive every outcome.
    common = dict(lookup_id=str(uuid.uuid4()), mode='code', input_raw=raw,
                  normalized=normalized)
    try:
        version, items = await run_in_threadpool(find_exact, db, normalized, expected_sha256)
        if not items:
            return envelope(404, 'NOT_FOUND', source_version=version, issues=[(
                'NOT_FOUND', f'No exact row for this code in source snapshot {version}.')],
                **common)
        return envelope(200, 'OK', exact=items, source_version=version, **common)
    except SourceUnavailable:
        return _unavailable(**common)
    except Exception:  # never leak internals; keep only validated client-supplied context
        return _error(**common)


def create_app(db_path=None, static_dir=None, *, expected_source_sha256=None) -> FastAPI:
    '''expected_source_sha256 is a TEST/ADMIN construction argument only (never from HTTP).

    None accepts any internally consistent verified snapshot (fixtures); the deployed
    module-level app pins ORIGINAL_SOURCE_SHA256 explicitly.
    '''
    if expected_source_sha256 is not None and not (
            isinstance(expected_source_sha256, str)
            and SHA256_RE.fullmatch(expected_source_sha256)):
        raise ValueError('expected_source_sha256 must be 64 lowercase hex characters')
    expected_sha256 = expected_source_sha256
    db = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
    if static_dir is None and DEFAULT_STATIC_DIR.is_dir():
        static_dir = DEFAULT_STATIC_DIR
    static = Path(static_dir) if static_dir is not None else None
    app = FastAPI(title='LogiAI', debug=False, docs_url=None, redoc_url=None,
                  openapi_url=None, swagger_ui_oauth2_redirect_url=None)

    @app.middleware('http')
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers[name] = value
        if request.url.path.startswith(('/v0.1/', '/healthz')):
            response.headers['Cache-Control'] = 'no-store'
        return response

    @app.post('/v0.1/lookups')
    async def create_lookup(request: Request):
        try:
            return await handle_lookup(request, db, expected_sha256)
        except Exception:  # never leak tracebacks, host paths or input in errors
            return _error()

    @app.get('/v0.1/source')
    def get_source():
        try:
            return SafeJSONResponse(load_source(db, expected_sha256))
        except SourceUnavailable:
            return _unavailable()
        except Exception:
            return _error()

    @app.get('/healthz')
    def healthz():
        # Liveness only; source readiness is reported by GET /v0.1/source.
        return SafeJSONResponse({'status': 'ok'})

    @app.get('/')
    def index():
        index_file = static / 'index.html' if static is not None else None
        if index_file is None or not index_file.is_file():
            return SafeJSONResponse({'status': 'FRONTEND_UNAVAILABLE'}, status_code=503)
        return FileResponse(index_file, media_type='text/html; charset=utf-8')

    if static is not None and static.is_dir():
        # Only the reviewed web root itself (index.html, styles.css, history.js, app.js)
        # is exposed; nothing above or beside it is mounted.
        app.mount('/assets', StaticFiles(directory=static), name='assets')
    return app


app = create_app(os.environ.get('LOGIAI_DB') or None,
                 expected_source_sha256=ORIGINAL_SOURCE_SHA256)
