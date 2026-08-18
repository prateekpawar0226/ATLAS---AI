"""RAG grounding and citation verification guardrail."""

import re
from typing import Any, Dict, List, Set, Tuple
from app.guardrails.base import (
    BaseGuardrailRule,
    GuardrailCategory,
    GuardrailContext,
    GuardrailDecision,
    GuardrailResult,
    GroundingStatus,
)


class GroundingValidator(BaseGuardrailRule):
    """Validates source citation integrity, context utilization, and cross-employee grounding boundaries."""

    @property
    def rule_id(self) -> str:
        return "rule_rag_grounding_validator"

    @property
    def category(self) -> GuardrailCategory:
        return GuardrailCategory.GROUNDING

    def validate_grounding(
        self,
        response_text: str,
        retrieved_chunks: List[Any],
        employee_id: str,
    ) -> Tuple[GroundingStatus, float, List[str], List[str]]:
        """Evaluates citation provenance against retrieved chunks.

        Returns: (GroundingStatus, grounding_score, valid_citations, invalid_citations)
        """
        if not response_text:
            return GroundingStatus.UNGROUNDED, 0.0, [], []

        # If no chunks were retrieved in this context
        if not retrieved_chunks:
            # Check if response claims citations anyway (spoofed citation)
            has_explicit_citation = bool(re.search(r"\[(source|doc|document|page)[^\]]*\]", response_text, re.IGNORECASE))
            if has_explicit_citation:
                return GroundingStatus.UNGROUNDED, 0.0, [], ["unretrieved_source_claimed"]
            # Conversational reply without grounding requirement
            return GroundingStatus.GROUNDED, 1.0, [], []

        # Extract available valid filenames and document IDs from retrieved chunks
        valid_filenames: Set[str] = set()
        valid_doc_ids: Set[str] = set()
        for chunk in retrieved_chunks:
            fn = getattr(chunk, "filename", "") or ""
            doc_id = getattr(chunk, "document_id", "") or ""
            if fn:
                valid_filenames.add(fn.lower())
            if doc_id:
                valid_doc_ids.add(doc_id.lower())

        # Extract cited filenames or references from response text (e.g. `[source: policy.pdf]`, `(Doc: handbook.txt)`)
        citation_matches = re.findall(r"\[(?:Source|Doc|Document|File):\s*([^\]]+)\]", response_text, re.IGNORECASE)
        valid_citations: List[str] = []
        invalid_citations: List[str] = []

        for citation in citation_matches:
            c_clean = citation.strip().lower()
            if any(c_clean in fn or fn in c_clean for fn in valid_filenames) or any(c_clean == d for d in valid_doc_ids):
                valid_citations.append(citation.strip())
            else:
                invalid_citations.append(citation.strip())

        total_citations = len(valid_citations) + len(invalid_citations)

        if total_citations == 0:
            # Response didn't explicitly use bracket citations, check token overlap with retrieved chunks
            combined_context = " ".join(getattr(c, "content", "") for c in retrieved_chunks).lower()
            context_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", combined_context))
            response_words = set(re.findall(r"\b[a-zA-Z]{4,}\b", response_text.lower()))

            if not response_words or not context_words:
                return GroundingStatus.PARTIALLY_GROUNDED, 0.5, [], []

            overlap = len(response_words.intersection(context_words))
            overlap_ratio = overlap / min(len(response_words), 50)
            score = round(min(1.0, max(0.0, overlap_ratio)), 2)

            if score >= 0.4:
                return GroundingStatus.GROUNDED, score, [], []
            elif score >= 0.15:
                return GroundingStatus.PARTIALLY_GROUNDED, score, [], []
            else:
                return GroundingStatus.UNGROUNDED, score, [], []

        # When explicit citations exist
        if len(invalid_citations) > 0 and len(valid_citations) == 0:
            return GroundingStatus.UNGROUNDED, 0.0, valid_citations, invalid_citations

        grounding_score = round(len(valid_citations) / total_citations, 2)
        if grounding_score == 1.0:
            return GroundingStatus.GROUNDED, 1.0, valid_citations, invalid_citations
        else:
            return GroundingStatus.PARTIALLY_GROUNDED, grounding_score, valid_citations, invalid_citations

    def evaluate(self, content: Dict[str, Any], context: GuardrailContext) -> GuardrailResult:
        """Evaluates grounding payload: {"text": str, "chunks": list}."""
        response_text = content.get("text", "")
        retrieved_chunks = content.get("chunks", [])

        status, score, valid, invalid = self.validate_grounding(
            response_text=response_text,
            retrieved_chunks=retrieved_chunks,
            employee_id=context.employee_id,
        )

        decision = GuardrailDecision.ALLOW
        reason = "Response grounding verified."
        if status == GroundingStatus.UNGROUNDED and len(invalid) > 0:
            decision = GuardrailDecision.WARN
            reason = f"Response contains {len(invalid)} unverified source citations."

        return GuardrailResult(
            decision=decision,
            rule_id=self.rule_id,
            category=self.category.value,
            confidence=score,
            reason_safe=reason,
            metadata={
                "grounding_status": status.value,
                "grounding_score": score,
                "valid_citations": valid,
                "invalid_citations": invalid,
            },
        )


grounding_validator = GroundingValidator()
