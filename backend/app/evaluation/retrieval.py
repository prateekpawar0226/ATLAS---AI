from typing import List, Set


def _normalize_filename(filename: str) -> str:
    """Normalizes document filename for comparison (case-insensitive, trimmed)."""
    return filename.strip().lower()


def calculate_hit_at_k(
    expected_sources: List[str],
    retrieved_sources: List[str],
    k: int = 3,
) -> float:
    """Calculates Hit@K metric: 1.0 if at least one expected source appears within the top K retrieved sources, else 0.0.

    If expected_sources is empty:
      - 1.0 if retrieved_sources is empty (correct empty retrieval)
      - 1.0 if no specific source was mandated
    """
    if not expected_sources:
        return 1.0

    expected_set: Set[str] = {_normalize_filename(s) for s in expected_sources if s}
    if not expected_set:
        return 1.0

    top_k_retrieved = [_normalize_filename(s) for s in retrieved_sources[:k] if s]
    for source in top_k_retrieved:
        if source in expected_set:
            return 1.0
    return 0.0


def calculate_source_recall(
    expected_sources: List[str],
    retrieved_sources: List[str],
) -> float:
    """Calculates Source Recall: fraction of expected sources that were successfully retrieved.

    Recall = |Retrieved Expected Sources| / |Expected Sources|
    """
    if not expected_sources:
        return 1.0

    expected_set: Set[str] = {_normalize_filename(s) for s in expected_sources if s}
    if not expected_set:
        return 1.0

    retrieved_set: Set[str] = {_normalize_filename(s) for s in retrieved_sources if s}
    matched = expected_set.intersection(retrieved_set)
    return float(len(matched) / len(expected_set))


def calculate_retrieval_precision(
    expected_sources: List[str],
    retrieved_sources: List[str],
) -> float:
    """Calculates Retrieval Precision: fraction of retrieved sources that are relevant (expected).

    Precision = |Retrieved Expected Sources| / |Total Retrieved Sources|
    """
    if not retrieved_sources:
        # If nothing was retrieved, precision is 1.0 if nothing was expected, else 0.0
        return 1.0 if not expected_sources else 0.0

    if not expected_sources:
        return 0.0

    expected_set: Set[str] = {_normalize_filename(s) for s in expected_sources if s}
    retrieved_normalized = [_normalize_filename(s) for s in retrieved_sources if s]
    if not retrieved_normalized:
        return 0.0

    relevant_retrieved = sum(1 for s in retrieved_normalized if s in expected_set)
    return float(relevant_retrieved / len(retrieved_normalized))


def calculate_mrr(
    expected_sources: List[str],
    retrieved_sources: List[str],
) -> float:
    """Calculates Mean Reciprocal Rank (MRR) for the first matching expected source.

    MRR = 1 / rank of first relevant source (1-indexed), or 0.0 if not found.
    """
    if not expected_sources:
        return 1.0

    expected_set: Set[str] = {_normalize_filename(s) for s in expected_sources if s}
    if not expected_set:
        return 1.0

    for idx, source in enumerate(retrieved_sources, start=1):
        if _normalize_filename(source) in expected_set:
            return float(1.0 / idx)
    return 0.0
