"""Fixed BT2026 tax-field mapping: 33 logical fields on non-adjacent columns.

Legal/date pairs are mapped ONLY where the supplied source evidence confirms
them: tax_01 L/M, tax_02 O/P, tax_03 R/S (dates declared effective by the
source) and tax_22..tax_27 sharing CB/CC (date kind unknown). Every other
legal/date reference stays null because its mapping is not verified, and
neighbouring columns are never guessed. Values stay verbatim lexical strings.
"""

SHEET = "BT2026"
EFFECTIVE = "source_declared_effective_date"
UNKNOWN = "unknown"

# Ordinal order (tax_01..tax_33): (column, sourceLabelRaw exactly as in source).
TAX_COLUMNS = (
    ("K", "NK\nTT"), ("N", "NK\nưu\nđãi"), ("Q", "VAT"), ("T", "ACFTA"),
    ("W", "ATIGA"), ("Z", "AJCEP"), ("AC", "VJEPA"), ("AF", "AKFTA"),
    ("AI", "AANZFTA"), ("AL", "AIFTA"), ("AO", "VKFTA"), ("AR", "VCFTA"),
    ("AU", "VN-EAEU"), ("AX", "CPTPP"), ("BA", "AHKFTA"), ("BD", "VNCU"),
    ("BG", "EVFTA"), ("BJ", "UKVFTA"), ("BM", "VN-LAO"), ("BP", "VN-CAM"),
    ("BS", "VIFTA"), ("BV", "RCEPT-A"), ("BW", "RCEPT-B"), ("BX", "RCEPT-C"),
    ("BY", "RCEPT-D"), ("BZ", "RCEPT-E"), ("CA", "RCEPT-F"), ("CG", "TT\nĐB"),
    ("CJ", "XK"), ("CM", "XK\nCP\nTPP"), ("CP", "XK\nEV"), ("CS", "XK\nUKV"),
    ("CV", "Thuế BV\nMT"),
)
if len(TAX_COLUMNS) != 33:
    raise RuntimeError("BT2026 tax mapping must have exactly 33 fields")

# ordinal -> (legal column, date column, dateKind). Nothing else is mapped.
LEGAL_DATE = {
    1: ("L", "M", EFFECTIVE),
    2: ("O", "P", EFFECTIVE),
    3: ("R", "S", EFFECTIVE),
    **{ordinal: ("CB", "CC", UNKNOWN) for ordinal in range(22, 28)},
}

RAW_COLUMNS = frozenset(col for col, _ in TAX_COLUMNS) | frozenset(
    col for legal, date, _ in LEGAL_DATE.values() for col in (legal, date)
)

LIMITATIONS = (
    "Legal/date columns are mapped only for tax_01 (L/M), tax_02 (O/P), tax_03 (R/S) and tax_22..tax_27 (shared CB/CC); legalRaw/sourceDateRaw of all other fields are null because that mapping is not yet verified.",
    "Dates in M/P/S are treated as source-declared effective dates; the CC date kind is unknown and no effectiveDateRaw is derived from it.",
    "Tax values are verbatim lexical strings (e.g. '0', '8.4', '8/10'); blank means blank in source, not 0; no percent sign, normalization, rate-type inference or VAT rate choice is applied.",
    "sourceLabelRaw comes from a fixed mapping and is not re-read from the sheet header row during import; displayLabel only collapses line breaks.",
)


def display_label(source_label: str) -> str:
    """UI label only: source label with line breaks collapsed; adds no meaning."""
    return " ".join(source_label.split())


def build_taxes(cells: dict, row: int, file: str, sha256: str) -> dict:
    """Return the 33 tax objects for one row. ``cells`` maps column -> raw string."""
    taxes = {}
    for ordinal, (col, label) in enumerate(TAX_COLUMNS, start=1):
        raw = cells.get(col, "")
        legal_col, date_col, kind = LEGAL_DATE.get(ordinal, (None, None, UNKNOWN))
        date_raw = cells.get(date_col, "") if date_col else None
        field_id = f"tax_{ordinal:02d}"
        taxes[field_id] = {
            "fieldId": field_id,
            "sourceLabelRaw": label,
            "displayLabel": display_label(label),
            "column": col,
            "rawValue": raw,
            "normalizedValue": None,
            "rateType": "unknown",
            "availability": "PRESENT" if raw != "" else "BLANK_IN_SOURCE",
            "legalRaw": cells.get(legal_col, "") if legal_col else None,
            "sourceDateRaw": date_raw,
            "dateKind": kind,
            "effectiveDateRaw": date_raw if kind == EFFECTIVE else None,
            "provenance": {
                "file": file,
                "sha256": sha256,
                "sheet": SHEET,
                "row": row,
                "cell": f"{col}{row}",
                "cellPresent": col in cells,
            },
        }
    return taxes
