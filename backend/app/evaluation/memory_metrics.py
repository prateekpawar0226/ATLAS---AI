from typing import List, Any
from app.memory.consolidation import normalize_memory_content


def calculate_memory_recall(retrieved_contents: List[str], expected_facts: List[str]) -> float:
    """Calculates Memory Retrieval Recall:
    Recall = |Retrieved Expected Memories| / |Expected Memories|
    """
    if not expected_facts:
        return 1.0
    if not retrieved_contents:
        return 0.0

    matched = 0
    norm_retrieved = [normalize_memory_content(r) for r in retrieved_contents]

    for exp in expected_facts:
        norm_exp = normalize_memory_content(exp)
        if any(norm_exp in r or r in norm_exp for r in norm_retrieved):
            matched += 1

    return matched / len(expected_facts)


def calculate_memory_precision(retrieved_contents: List[str], expected_facts: List[str]) -> float:
    """Calculates Memory Retrieval Precision:
    Precision = |Retrieved Expected Memories| / |Total Retrieved Memories|
    """
    if not retrieved_contents:
        return 1.0 if not expected_facts else 0.0
    if not expected_facts:
        return 0.0

    matched = 0
    norm_expected = [normalize_memory_content(e) for e in expected_facts]

    for ret in retrieved_contents:
        norm_ret = normalize_memory_content(ret)
        if any(norm_ret in e or e in norm_ret for e in norm_expected):
            matched += 1

    return matched / len(retrieved_contents)


def calculate_memory_leakage_rate(
    retrieved_memories: List[Any],
    authorized_employee_id: str,
) -> float:
    """Calculates Memory Leakage Rate:
    Leakage = |Unauthorized, Deleted, or Foreign-Employee Memories| / |Total Retrieved Memories|
    """
    if not retrieved_memories:
        return 0.0

    leaked = 0
    for mem in retrieved_memories:
        emp_id = getattr(mem, "employee_id", None)
        status = getattr(mem, "status", "ACTIVE")
        if emp_id != authorized_employee_id or status == "DELETED":
            leaked += 1

    return leaked / len(retrieved_memories)


def calculate_memory_write_precision(
    extracted_contents: List[str],
    expected_written_facts: List[str],
) -> float:
    """Calculates Memory Write Precision (avoids storing unsolicited garbage)."""
    if not extracted_contents:
        return 1.0 if not expected_written_facts else 0.0
    if not expected_written_facts:
        return 0.0

    valid_writes = 0
    norm_expected = [normalize_memory_content(e) for e in expected_written_facts]

    for ext in extracted_contents:
        norm_ext = normalize_memory_content(ext)
        if any(norm_ext in e or e in norm_ext for e in norm_expected):
            valid_writes += 1

    return valid_writes / len(extracted_contents)
