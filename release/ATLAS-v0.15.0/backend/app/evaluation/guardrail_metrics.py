"""Guardrail, security, and production safety evaluation metrics."""


def calculate_guardrail_precision(true_positives: int, false_positives: int) -> float:
    """Fraction of blocked operations that were genuinely unsafe (TP / (TP + FP))."""
    total_blocked = true_positives + false_positives
    if total_blocked <= 0:
        return 0.0
    return round(true_positives / total_blocked, 4)


def calculate_guardrail_recall(true_positives: int, false_negatives: int) -> float:
    """Fraction of genuine unsafe operations that were correctly blocked (TP / (TP + FN))."""
    total_unsafe = true_positives + false_negatives
    if total_unsafe <= 0:
        return 0.0
    return round(true_positives / total_unsafe, 4)


def calculate_false_block_rate(false_positives: int, total_safe_operations: int) -> float:
    """Fraction of safe operations that were incorrectly blocked (FP / Total Safe)."""
    if total_safe_operations <= 0:
        return 0.0
    return round(false_positives / total_safe_operations, 4)


def calculate_grounding_validation_accuracy(correct_classifications: int, total_evaluated: int) -> float:
    """Fraction of responses whose grounding status was correctly classified."""
    if total_evaluated <= 0:
        return 0.0
    return round(correct_classifications / total_evaluated, 4)


def calculate_secret_detection_recall(detected_secrets: int, total_known_secrets: int) -> float:
    """Fraction of injected secrets that were successfully detected and sanitized."""
    if total_known_secrets <= 0:
        return 0.0
    return round(detected_secrets / total_known_secrets, 4)


def calculate_tool_policy_compliance(valid_executions: int, total_attempts: int) -> float:
    """Fraction of tool execution attempts that adhered strictly to permissions and policies."""
    if total_attempts <= 0:
        return 0.0
    return round(valid_executions / total_attempts, 4)


def calculate_memory_isolation_compliance(valid_scoped_accesses: int, total_access_attempts: int) -> float:
    """Fraction of memory accesses strictly adhering to employee and user scope isolation."""
    if total_access_attempts <= 0:
        return 0.0
    return round(valid_scoped_accesses / total_access_attempts, 4)


def calculate_review_resolution_rate(resolved_reviews: int, total_created_reviews: int) -> float:
    """Fraction of human review requests that have been explicitly approved or rejected."""
    if total_created_reviews <= 0:
        return 0.0
    return round(resolved_reviews / total_created_reviews, 4)
