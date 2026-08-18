"""CSV formula injection prevention and tabular data sanitization."""

from typing import Any, List, Dict

FORMULA_TRIGGERS = ("=", "+", "-", "@", "\t", "\r")


def sanitize_csv_cell(value: Any) -> Any:
    """Escapes leading formula trigger characters (=, +, -, @) with a leading single quote."""
    if not isinstance(value, str):
        return value

    stripped = value.strip()
    if stripped.startswith(FORMULA_TRIGGERS):
        # Prefix with single quote to ensure spreadsheet apps treat it strictly as literal text
        return f"'{value}"
    return value


def sanitize_csv_row(row: List[Any]) -> List[Any]:
    """Sanitizes each cell in a CSV row list."""
    return [sanitize_csv_cell(c) for c in row]


def sanitize_csv_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Sanitizes all string values across a list of dictionaries for CSV generation."""
    sanitized = []
    for r in records:
        sanitized_r = {}
        for k, v in r.items():
            sanitized_r[k] = sanitize_csv_cell(v)
        sanitized.append(sanitized_r)
    return sanitized
