import pytest
from app.tools.base import ToolExecutionContext, ToolValidationError
from app.tools.builtin.datetime_tool import DateTimeTool


@pytest.fixture
def datetime_tool():
    return DateTimeTool()


@pytest.fixture
def dummy_context():
    return ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")


def test_datetime_tool_default_utc(datetime_tool, dummy_context):
    """Verify datetime tool returns structured data in UTC by default."""
    res = datetime_tool.execute({}, dummy_context)
    assert "datetime" in res
    assert "date" in res
    assert "time" in res
    assert "day_of_week" in res
    assert "timezone" in res
    assert res["timezone"] == "UTC"
    assert len(res["date"].split("-")) == 3
    assert len(res["time"].split(":")) == 3


def test_datetime_tool_custom_timezone(datetime_tool, dummy_context):
    """Verify datetime tool respects valid IANA timezones."""
    res_ny = datetime_tool.execute({"timezone": "America/New_York"}, dummy_context)
    assert res_ny["timezone"] == "America/New_York"

    res_kolkata = datetime_tool.execute({"timezone": "Asia/Kolkata"}, dummy_context)
    assert res_kolkata["timezone"] == "Asia/Kolkata"


def test_datetime_tool_invalid_timezone(datetime_tool, dummy_context):
    """Verify invalid timezone strings raise ToolValidationError."""
    with pytest.raises(ToolValidationError) as exc:
        datetime_tool.execute({"timezone": "Invalid/Timezone_123"}, dummy_context)
    assert "invalid timezone" in str(exc.value).lower()
