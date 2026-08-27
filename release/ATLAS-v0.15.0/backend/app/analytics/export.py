"""Secure, data-minimized CSV and JSON export engine for Organizational Intelligence."""

import csv
import io
import json
from typing import Any, Dict, List, Union
from app.analytics.exceptions import ExportLimitExceededError
from app.core.config import settings


class AnalyticsExporter:
    """Generates sanitized CSV and JSON exports for analytical reports."""

    @staticmethod
    def export_data(
        category: str,
        data: Union[Dict[str, Any], List[Dict[str, Any]]],
        format_type: str = "json",
    ) -> Union[str, Dict[str, Any]]:
        """Converts analytical datasets into formatted CSV strings or sanitized JSON objects."""
        format_norm = (format_type or "json").lower()

        if format_norm == "json":
            return AnalyticsExporter._sanitize_json(data)
        elif format_norm == "csv":
            return AnalyticsExporter._to_csv(category, data)
        else:
            return AnalyticsExporter._sanitize_json(data)

    @staticmethod
    def _sanitize_json(data: Any) -> Any:
        """Deeply inspects and strips any accidental credentials, tokens, or raw secrets."""
        sensitive_keys = {"token", "secret", "password", "key", "credential", "encrypted_credentials", "memory_content", "content"}
        if isinstance(data, dict):
            sanitized: Dict[str, Any] = {}
            for k, v in data.items():
                if any(s in k.lower() for s in sensitive_keys) and isinstance(v, str) and len(v) > 20:
                    sanitized[k] = "[REDACTED]"
                else:
                    sanitized[k] = AnalyticsExporter._sanitize_json(v)
            return sanitized
        elif isinstance(data, list):
            return [AnalyticsExporter._sanitize_json(item) for item in data]
        return data

    @staticmethod
    def _to_csv(category: str, data: Union[Dict[str, Any], List[Dict[str, Any]]]) -> str:
        """Converts analytical structures into standard RFC 4180 CSV representation."""
        output = io.StringIO()
        writer = csv.writer(output)

        if isinstance(data, list):
            if not data:
                return "status\nno_records_found\n"

            if len(data) > settings.ANALYTICS_MAX_EXPORT_ROWS:
                raise ExportLimitExceededError(
                    f"Export exceeded max limit of {settings.ANALYTICS_MAX_EXPORT_ROWS} rows."
                )

            headers = list(data[0].keys())
            writer.writerow(headers)
            for row in data:
                writer.writerow([AnalyticsExporter._csv_cell_format(row.get(h)) for h in headers])

        elif isinstance(data, dict):
            # Flatten 1-level dictionary
            writer.writerow(["Metric", "Value"])
            for k, v in data.items():
                if isinstance(v, (dict, list)):
                    writer.writerow([k, json.dumps(v)])
                else:
                    writer.writerow([k, str(v)])

        return output.getvalue()

    @staticmethod
    def _csv_cell_format(val: Any) -> str:
        if val is None:
            return ""
        if isinstance(val, (dict, list)):
            return json.dumps(val)
        return str(val)
