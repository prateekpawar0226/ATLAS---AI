"""Task context accumulator for workflow execution data."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class TaskContext:
    """Holds accumulated execution context for a running task workflow.

    Stores step results, knowledge references, memory references, tool outputs,
    and approval decisions. Uses references (IDs) rather than full document copies.
    Never exposes internal chain-of-thought or raw LLM internals.
    """

    original_request: str = ""
    plan_title: str = ""
    plan_description: str = ""

    # Step outputs keyed by step sequence number
    step_results: Dict[int, Dict[str, Any]] = field(default_factory=dict)

    # Knowledge reference IDs from retrieval steps
    knowledge_references: List[str] = field(default_factory=list)

    # Memory reference IDs from memory retrieval steps
    memory_references: List[str] = field(default_factory=list)

    # Tool execution outputs keyed by step sequence
    tool_outputs: Dict[int, Dict[str, Any]] = field(default_factory=dict)

    # Approval decisions keyed by step sequence
    approval_decisions: Dict[int, str] = field(default_factory=dict)

    def record_step_result(self, sequence: int, result: Dict[str, Any]) -> None:
        """Records the output of a completed step."""
        self.step_results[sequence] = result

    def record_tool_output(self, sequence: int, output: Dict[str, Any]) -> None:
        """Records tool execution output for a step."""
        self.tool_outputs[sequence] = output

    def record_approval(self, sequence: int, decision: str) -> None:
        """Records an approval decision for a step."""
        self.approval_decisions[sequence] = decision

    def add_knowledge_reference(self, ref_id: str) -> None:
        """Tracks a knowledge document reference."""
        if ref_id not in self.knowledge_references:
            self.knowledge_references.append(ref_id)

    def add_memory_reference(self, ref_id: str) -> None:
        """Tracks a memory reference."""
        if ref_id not in self.memory_references:
            self.memory_references.append(ref_id)

    def get_previous_output(self, sequence: int) -> Optional[Dict[str, Any]]:
        """Gets the output from a previous step, or None."""
        return self.step_results.get(sequence)
