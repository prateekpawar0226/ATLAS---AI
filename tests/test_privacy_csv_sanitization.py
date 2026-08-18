"""Unit tests for CSV formula injection protection and cell sanitization."""

import pytest
from app.privacy.csv_sanitizer import (
    sanitize_csv_cell,
    sanitize_csv_row,
    sanitize_csv_records,
)


def test_csv_cell_formula_injection_defense():
    """Verifies that cells beginning with formula triggers (=, +, -, @, \\t, \\r) are safely escaped."""
    # Malicious formula payloads
    assert sanitize_csv_cell("=cmd|'/C calc'!A0") == "'=cmd|'/C calc'!A0"
    assert sanitize_csv_cell("+2+5+cmd()") == "'+2+5+cmd()"
    assert sanitize_csv_cell("-5+8") == "'-5+8"
    assert sanitize_csv_cell("@SUM(1+1)") == "'@SUM(1+1)"
    assert sanitize_csv_cell("\t=1+1") == "'\t=1+1"

    # Benign text
    assert sanitize_csv_cell("Normal Text") == "Normal Text"
    assert sanitize_csv_cell(12345) == 12345
    assert sanitize_csv_cell(None) is None


def test_csv_row_and_records_sanitization():
    """Verifies that lists and dictionaries of records are sanitized across all fields."""
    row = ["Employee Name", "=1+1", "Clean Notes", "@alert"]
    sanitized_row = sanitize_csv_row(row)
    assert sanitized_row == ["Employee Name", "'=1+1", "Clean Notes", "'@alert"]

    records = [
        {"title": "=HYPERLINK(\"http://evil.com\")", "count": 10},
        {"title": "Clean Title", "count": 20},
    ]
    sanitized_records = sanitize_csv_records(records)
    assert sanitized_records[0]["title"] == "'=HYPERLINK(\"http://evil.com\")"
    assert sanitized_records[0]["count"] == 10
    assert sanitized_records[1]["title"] == "Clean Title"
