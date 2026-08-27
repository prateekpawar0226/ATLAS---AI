import re
from datetime import datetime, timezone
from typing import List, Any
from app.memory.consolidation import tokenize

COMMON_STOPWORDS = {
    "a", "an", "the", "in", "on", "at", "to", "for", "with", "by", "of", "and", "or", "is", "are",
    "was", "were", "be", "been", "being", "have", "has", "had", "do", "does", "did", "i", "you",
    "he", "she", "it", "we", "they", "my", "your", "his", "her", "their", "our", "that", "this",
    "what", "when", "where", "how", "why", "who", "which", "can", "could", "would", "should", "will"
}


def calculate_recency_factor(timestamp: datetime, half_life_days: float = 7.0) -> float:
    """Calculates a recency discount factor in (0.1, 1.0] based on age in days."""
    if not timestamp:
        return 0.5

    now = datetime.now(timezone.utc)
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    age_seconds = max(0.0, (now - timestamp).total_seconds())
    half_life_seconds = half_life_days * 86400.0
    factor = 1.0 / (1.0 + (age_seconds / half_life_seconds))
    return max(0.1, min(1.0, factor))


def calculate_memory_relevance(query: str, memory_content: str, memory_type: str = "EXPLICIT_MEMORY") -> float:
    """Calculates lexical relevance score between the query and a memory item."""
    query_tokens = tokenize(query) - COMMON_STOPWORDS
    memory_tokens = tokenize(memory_content) - COMMON_STOPWORDS

    if not query_tokens or not memory_tokens:
        # If query has no substantive keywords (e.g. "hi"), user preferences still have base relevance
        return 0.5 if memory_type == "USER_PREFERENCE" else 0.1

    intersection = len(query_tokens.intersection(memory_tokens))
    if intersection == 0:
        # User preferences maintain a small baseline relevance across all queries
        return 0.3 if memory_type == "USER_PREFERENCE" else 0.0

    # Overlap relative to memory complexity
    overlap = intersection / len(memory_tokens)
    # Give slight bonus for user preferences
    if memory_type == "USER_PREFERENCE":
        overlap = min(1.0, overlap + 0.2)

    return min(1.0, overlap)


def score_memory(query: str, memory: Any) -> float:
    """Calculates overall composite score for memory ranking:
    Score = Relevance * Confidence * Importance * Recency
    """
    relevance = calculate_memory_relevance(
        query=query,
        memory_content=memory.content,
        memory_type=getattr(memory, "memory_type", "EXPLICIT_MEMORY")
    )
    confidence = getattr(memory, "confidence", 1.0)
    importance = getattr(memory, "importance", 0.5)
    recency = calculate_recency_factor(getattr(memory, "created_at", None))

    return relevance * confidence * importance * recency


def rank_memories(memories: List[Any], query: str, top_k: int = 5, min_score: float = 0.05) -> List[Any]:
    """Ranks and filters active candidate memories by relevance and composite score."""
    scored: List[tuple] = []
    for mem in memories:
        s = score_memory(query, mem)
        if s >= min_score:
            scored.append((s, mem))

    # Sort descending by score
    scored.sort(key=lambda x: x[0], reverse=True)
    return [mem for _, mem in scored[:top_k]]
