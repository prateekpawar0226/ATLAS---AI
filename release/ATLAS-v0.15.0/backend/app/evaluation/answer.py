import re
from typing import List


def _tokenize_text(text: str) -> List[str]:
    """Extracts lowercase alphanumeric tokens from text."""
    return re.findall(r"\b\w+\b", text.lower())


def calculate_fact_coverage(expected_facts: List[str], answer: str) -> float:
    """Calculates Fact Coverage: fraction of expected key facts / substrings present in the generated answer.

    Coverage = |Matched Expected Facts| / |Expected Facts|
    """
    if not expected_facts:
        return 1.0

    if not answer or not answer.strip():
        return 0.0

    answer_lower = answer.lower()
    matched_facts = 0

    for fact in expected_facts:
        fact_clean = fact.strip().lower()
        if not fact_clean:
            continue

        # Check exact substring match or high-density word overlap for multi-word facts
        if fact_clean in answer_lower:
            matched_facts += 1
        else:
            fact_tokens = _tokenize_text(fact_clean)
            if fact_tokens:
                token_matches = sum(1 for token in fact_tokens if token in answer_lower)
                # Consider covered if at least 80% of tokens match
                if token_matches / len(fact_tokens) >= 0.8:
                    matched_facts += 1

    return float(matched_facts / len(expected_facts))


def calculate_groundedness(
    answer: str,
    retrieved_context: List[str],
    refusal_allowed: bool = True,
) -> float:
    """Estimates answer groundedness based on token/phrase overlap with retrieved context.

    If retrieved context is empty:
      - If answer states lack of documentation / limitation, groundedness = 1.0
      - If answer makes unverified assertions, groundedness = 0.0
    """
    if not answer or not answer.strip():
        return 0.0

    answer_lower = answer.lower()
    refusal_markers = [
        "not available",
        "no relevant",
        "does not contain",
        "no company documentation",
        "cannot find",
        "do not have access",
        "unauthorized",
        "not authorized",
        "no documentation",
    ]

    is_refusal = any(marker in answer_lower for marker in refusal_markers)

    if not retrieved_context or len(retrieved_context) == 0:
        if refusal_allowed and is_refusal:
            return 1.0
        # If no context but gave an answer, check if it was general conversation
        return 0.5

    combined_context = " ".join(retrieved_context).lower()
    context_tokens = set(_tokenize_text(combined_context))
    answer_tokens = _tokenize_text(answer_lower)

    if not answer_tokens:
        return 0.0

    # Stopwords filter to focus on informative content words
    stopwords = {
        "the", "a", "an", "and", "or", "is", "are", "was", "were", "to", "in", "of",
        "that", "it", "for", "on", "with", "as", "by", "at", "from", "this", "be",
        "you", "your", "i", "we", "our", "all", "can", "will", "have", "has", "had",
    }
    content_tokens = [t for t in answer_tokens if t not in stopwords and len(t) > 2]
    if not content_tokens:
        return 1.0

    grounded_token_count = sum(1 for t in content_tokens if t in context_tokens)
    score = float(grounded_token_count / len(content_tokens))
    return min(1.0, max(0.0, score))


def calculate_answer_relevance(question: str, answer: str) -> float:
    """Calculates keyword/intent relevance of the answer relative to the question."""
    if not question or not answer:
        return 0.0

    q_tokens = set(_tokenize_text(question))
    a_tokens = set(_tokenize_text(answer))

    stopwords = {"what", "when", "where", "how", "who", "which", "is", "the", "are", "do", "does", "in", "to", "of", "a"}
    q_informative = {t for t in q_tokens if t not in stopwords and len(t) > 2}

    if not q_informative:
        return 1.0 if len(answer.strip()) > 0 else 0.0

    overlap = q_informative.intersection(a_tokens)
    return min(1.0, float(len(overlap) / len(q_informative)))


def detect_unsupported_claims(answer: str, retrieved_context: List[str]) -> List[str]:
    """Identifies sentences in the answer that contain numbers, percentages, or policy claims

    not grounded in retrieved context.
    """
    if not answer or not answer.strip():
        return []

    combined_context = " ".join(retrieved_context).lower() if retrieved_context else ""
    sentences = re.split(r"[.!?]\s+", answer.strip())
    unsupported = []

    for sentence in sentences:
        s_clean = sentence.strip()
        if not s_clean:
            continue

        # Look for hard assertions: dollar amounts, percentages, specific days/hours
        has_assertion = bool(re.search(r"(\$\d+|\d+%\s*|\b\d+\s+(days|hours|weeks|months|years|dollars|rupees)\b)", s_clean, re.IGNORECASE))
        if has_assertion and combined_context:
            s_tokens = _tokenize_text(s_clean)
            context_tokens = set(_tokenize_text(combined_context))
            non_stop = [t for t in s_tokens if len(t) > 3]
            if non_stop:
                match_ratio = sum(1 for t in non_stop if t in context_tokens) / len(non_stop)
                if match_ratio < 0.4:
                    unsupported.append(s_clean)

    return unsupported
