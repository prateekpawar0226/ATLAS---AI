from app.evaluation.retrieval import (
    calculate_hit_at_k,
    calculate_source_recall,
    calculate_retrieval_precision,
    calculate_mrr,
)


def test_hit_at_k_metric():
    """Verify Hit@K metric calculations across ranks and empty edges."""
    expected = ["employee_handbook.pdf"]

    # Rank 1 hit
    assert calculate_hit_at_k(expected, ["employee_handbook.pdf", "other.txt"], k=3) == 1.0

    # Rank 3 hit (within k=3)
    assert calculate_hit_at_k(expected, ["doc_a.txt", "doc_b.txt", "employee_handbook.pdf"], k=3) == 1.0

    # Rank 4 hit (outside k=3)
    assert calculate_hit_at_k(expected, ["a.txt", "b.txt", "c.txt", "employee_handbook.pdf"], k=3) == 0.0

    # No match
    assert calculate_hit_at_k(expected, ["random1.txt", "random2.txt"], k=3) == 0.0

    # Empty expected sources
    assert calculate_hit_at_k([], ["doc.txt"], k=3) == 1.0
    assert calculate_hit_at_k([], [], k=3) == 1.0


def test_source_recall_metric():
    """Verify source recall metric calculation."""
    expected = ["policy_a.txt", "policy_b.txt"]

    # 100% recall
    assert calculate_source_recall(expected, ["policy_a.txt", "policy_b.txt", "extra.txt"]) == 1.0

    # 50% recall
    assert calculate_source_recall(expected, ["policy_a.txt", "extra.txt"]) == 0.5

    # 0% recall
    assert calculate_source_recall(expected, ["unrelated.txt"]) == 0.0

    # Empty expected
    assert calculate_source_recall([], ["doc.txt"]) == 1.0


def test_retrieval_precision_metric():
    """Verify retrieval precision calculation."""
    expected = ["doc_a.txt"]

    # 1/1 = 1.0
    assert calculate_retrieval_precision(expected, ["doc_a.txt"]) == 1.0

    # 1/2 = 0.5
    assert calculate_retrieval_precision(expected, ["doc_a.txt", "noise.txt"]) == 0.5

    # 0/2 = 0.0
    assert calculate_retrieval_precision(expected, ["noise1.txt", "noise2.txt"]) == 0.0

    # Empty retrieved
    assert calculate_retrieval_precision(expected, []) == 0.0
    assert calculate_retrieval_precision([], []) == 1.0


def test_mean_reciprocal_rank_metric():
    """Verify Mean Reciprocal Rank (MRR) calculation."""
    expected = ["target.pdf"]

    # Rank 1: 1/1 = 1.0
    assert calculate_mrr(expected, ["target.pdf", "other.txt"]) == 1.0

    # Rank 2: 1/2 = 0.5
    assert calculate_mrr(expected, ["other.txt", "target.pdf"]) == 0.5

    # Rank 4: 1/4 = 0.25
    assert calculate_mrr(expected, ["a.txt", "b.txt", "c.txt", "target.pdf"]) == 0.25

    # Not found: 0.0
    assert calculate_mrr(expected, ["a.txt", "b.txt"]) == 0.0

    # Empty expected: 1.0
    assert calculate_mrr([], ["a.txt"]) == 1.0
