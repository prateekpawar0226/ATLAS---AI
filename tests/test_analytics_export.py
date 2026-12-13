"""Unit and integration tests for sanitized analytical CSV and JSON exports."""

import json
import pytest
from app.analytics.export import AnalyticsExporter
from app.analytics.exceptions import ExportLimitExceededError


def test_export_data_json_sanitization():
    raw_data = {
        "organization_id": "org_123",
        "total_tasks": 10,
        "api_key_leak": "sk-proj-123456789012345678901234567890",
        "nested": {
            "token": "bearer_secret_token_12345678901234567890",
            "safe_metric": 42,
        },
    }

    sanitized = AnalyticsExporter.export_data("overview", raw_data, format_type="json")
    assert "atlas_report_metadata" in sanitized
    report_data = sanitized["report_data"]
    assert report_data["total_tasks"] == 10
    assert report_data["api_key_leak"] == "[REDACTED_SECURE]"
    assert report_data["nested"]["token"] == "[REDACTED_SECURE]"
    assert report_data["nested"]["safe_metric"] == 42


def test_export_data_csv_formatting():
    list_data = [
        {"employee_id": "e1", "name": "Analyst AI", "tasks": 5},
        {"employee_id": "e2", "name": "Coder AI", "tasks": 12},
    ]

    csv_out = AnalyticsExporter.export_data("employees", list_data, format_type="csv")
    assert isinstance(csv_out, str)
    assert "Employee Id,Name,Tasks" in csv_out
    assert "e1,Analyst AI,5" in csv_out
    assert "e2,Coder AI,12" in csv_out


def test_export_row_bounding(monkeypatch):
    from app.core.config import settings
    monkeypatch.setattr(settings, "ANALYTICS_MAX_EXPORT_ROWS", 2)

    oversized_data = [
        {"id": 1},
        {"id": 2},
        {"id": 3},
    ]

    with pytest.raises(ExportLimitExceededError):
        AnalyticsExporter.export_data("test", oversized_data, format_type="csv")
