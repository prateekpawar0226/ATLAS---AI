import re
from typing import Set


def normalize_memory_content(text: str) -> str:
    """Normalizes memory content by converting to lowercase, stripping punctuation,
    and collapsing whitespace for deduplication and indexing.
    """
    if not text:
        return ""
    # Lowercase
    cleaned = text.lower()
    # Remove punctuation
    cleaned = re.sub(r"[^\w\s]", " ", cleaned)
    # Collapse whitespace
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def tokenize(text: str) -> Set[str]:
    """Extracts alphanumeric word tokens from normalized text."""
    normalized = normalize_memory_content(text)
    return set(normalized.split()) if normalized else set()


def calculate_jaccard_similarity(text1: str, text2: str) -> float:
    """Calculates token Jaccard similarity between two texts."""
    tokens1 = tokenize(text1)
    tokens2 = tokenize(text2)

    if not tokens1 and not tokens2:
        return 1.0
    if not tokens1 or not tokens2:
        return 0.0

    intersection = len(tokens1.intersection(tokens2))
    union = len(tokens1.union(tokens2))
    return intersection / union if union > 0 else 0.0


def are_memories_duplicate(text1: str, text2: str, threshold: float = 0.80) -> bool:
    """Determines whether two memory texts are duplicates via exact normalized matching
    or token similarity exceeding the threshold.
    """
    norm1 = normalize_memory_content(text1)
    norm2 = normalize_memory_content(text2)

    if norm1 == norm2:
        return True

    similarity = calculate_jaccard_similarity(text1, text2)
    return similarity >= threshold
