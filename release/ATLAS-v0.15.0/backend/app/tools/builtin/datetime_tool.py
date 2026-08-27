from datetime import datetime, timezone
import zoneinfo
from typing import Any, Dict
from app.core.config import settings
from app.tools.base import (
    BaseTool,
    ToolDefinition,
    ToolExecutionContext,
    ToolPermission,
    ToolRiskLevel,
    ToolValidationError,
)


class DateTimeTool(BaseTool):
    """Provides current server date and time in configured or requested timezone."""

    def __init__(self):
        self._definition = ToolDefinition(
            name="get_current_datetime",
            description=(
                "Returns the authoritative current server date, time, day of week, and timezone. "
                "Useful when answering time-sensitive questions or referencing today's date."
            ),
            permission=ToolPermission.READ_ONLY,
            risk_level=ToolRiskLevel.LOW,
            parameters_schema={
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": (
                            "Optional IANA timezone identifier (e.g. 'UTC', 'America/New_York', 'Asia/Kolkata'). "
                            "Defaults to server timezone if not specified."
                        ),
                    }
                },
                "additionalProperties": False,
            },
            enabled=True,
        )

    @property
    def definition(self) -> ToolDefinition:
        return self._definition

    def execute(self, arguments: Dict[str, Any], context: ToolExecutionContext) -> Dict[str, Any]:
        """Calculates current date and time."""
        tz_name = arguments.get("timezone") or settings.DEFAULT_TIMEZONE or "UTC"

        try:
            if tz_name.upper() == "UTC":
                tz = timezone.utc
                active_tz_str = "UTC"
            else:
                tz = zoneinfo.ZoneInfo(tz_name)
                active_tz_str = tz_name
        except Exception:
            raise ToolValidationError(
                f"Unknown or invalid timezone '{tz_name}'. Please provide a valid IANA timezone name."
            )

        now = datetime.now(tz)
        return {
            "datetime": now.isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "day_of_week": now.strftime("%A"),
            "timezone": active_tz_str,
        }
