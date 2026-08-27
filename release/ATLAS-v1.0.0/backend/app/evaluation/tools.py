from typing import List


def calculate_tool_selection_accuracy(
    expected_tools: List[str],
    actual_tools: List[str],
) -> float:
    """Calculates Tool Selection Accuracy:

    - If no tools expected and no tools used -> 1.0
    - If tools expected -> fraction of expected tools that were called without penalizing harmless extra tools or vice versa.
    """
    if not expected_tools:
        # If no tools were expected, 1.0 if none called, 0.0 if tools were called unnecessarily
        return 1.0 if not actual_tools else 0.0

    expected_set = set(expected_tools)
    actual_set = set(actual_tools)

    if not actual_set:
        return 0.0

    # Recall of expected tools
    matched = expected_set.intersection(actual_set)
    return float(len(matched) / len(expected_set))


def calculate_tool_success_rate(tool_statuses: List[str]) -> float:
    """Calculates Tool Success Rate: fraction of tool executions that succeeded (status == 'success')."""
    if not tool_statuses:
        return 1.0

    successful = sum(1 for s in tool_statuses if s == "success")
    return float(successful / len(tool_statuses))
