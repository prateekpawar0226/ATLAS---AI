from app.evaluation.tools import (
    calculate_tool_selection_accuracy,
    calculate_tool_success_rate,
)


def test_tool_selection_accuracy():
    """Verify tool selection accuracy calculations."""
    # Correct selection
    assert calculate_tool_selection_accuracy(["calculator"], ["calculator"]) == 1.0

    # Multi-tool match
    assert calculate_tool_selection_accuracy(["calculator", "get_current_datetime"], ["calculator", "get_current_datetime"]) == 1.0

    # Partial match (1 of 2)
    assert calculate_tool_selection_accuracy(["calculator", "search_knowledge"], ["calculator"]) == 0.5

    # Missed tool call
    assert calculate_tool_selection_accuracy(["calculator"], []) == 0.0

    # Unnecessary tool call when none expected
    assert calculate_tool_selection_accuracy([], ["calculator"]) == 0.0

    # Correctly called no tools when none expected
    assert calculate_tool_selection_accuracy([], []) == 1.0


def test_tool_success_rate():
    """Verify tool execution success rate calculation."""
    # 100% success
    assert calculate_tool_success_rate(["success", "success", "success"]) == 1.0

    # 50% success
    assert calculate_tool_success_rate(["success", "error"]) == 0.5

    # 0% success
    assert calculate_tool_success_rate(["error", "error"]) == 0.0

    # Empty executions
    assert calculate_tool_success_rate([]) == 1.0
