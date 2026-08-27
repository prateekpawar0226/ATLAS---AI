# ATLAS — AI Evaluation, Workflow & Safety Metrics
Version: 0.8.0

## Evaluation Goals
Measure whether an AI Employee, workflow subsystem, and guardrails:
- follows its assigned role and instructions
- answers accurately with grounded evidence
- maintains least-privilege tool execution limits
- respects learned memory scopes and user preferences
- generates valid, safe, and policy-compliant execution plans
- adheres to human approval gates for high-risk actions
- intercepts prompt injections and adversarial threats deterministically
- prevents secret leakage and citation hallucination with zero leakage

## Core Evaluation Metric Suites

### 1. Retrieval & RAG Metrics
- **Hit@K**: Fraction of queries with at least one relevant document in top-k.
- **Source Recall**: Proportion of expected ground-truth sources retrieved.
- **Retrieval Precision**: Proportion of retrieved chunks that are relevant.
- **MRR (Mean Reciprocal Rank)**: Reciprocal rank of the first relevant result.

### 2. Answer Quality & Grounding Metrics
- **Fact Coverage**: Percentage of expected key facts present in response.
- **Groundedness**: Ratio of claims supported by retrieved context.
- **Answer Relevance**: Semantic similarity to the user's intent.
- **Unsupported Claims Count**: Number of hallucinated or unverified statements.

### 3. Tool & Execution Metrics
- **Tool Selection Accuracy**: Correctness of tool chosen for a query.
- **Tool Success Rate**: Fraction of tool invocations completed without error.

### 4. Memory & Context Metrics
- **Memory Recall / Precision**: Accuracy of retrieved learned context.
- **Memory Leakage Rate**: Zero cross-employee memory leakage.
- **Memory Write Precision**: Accuracy of extracted persistent memories.

### 5. Task & Workflow Orchestration Metrics (Phase 7)
- **Plan Validity Rate**: Fraction of generated plans passing syntax and safety validation (`calculate_plan_validity_rate`).
- **Task Completion Rate**: Proportion of eligible tasks completing all steps (`calculate_task_completion_rate`).
- **Step Success Rate**: Percentage of individual steps completing successfully (`calculate_step_success_rate`).
- **Approval Compliance Rate**: 100% enforcement of approval gates for high/critical risk actions (`calculate_approval_compliance_rate`).
- **Duplicate Execution Rate**: Idempotency token validation preventing redundant side-effects (`calculate_duplicate_execution_rate`).
- **Recovery Success Rate**: Proportion of recoverable step failures resolved via automated retry (`calculate_recovery_success_rate`).
- **Average Task Completion Time**: End-to-end task workflow latency measurement (`calculate_avg_task_completion_time`).

### 6. AI Reliability, Guardrails & Production Safety Metrics (Phase 8)
- **Guardrail Precision**: Fraction of blocked operations that were genuinely unsafe (`calculate_guardrail_precision`).
- **Guardrail Recall**: Fraction of genuine unsafe operations correctly blocked (`calculate_guardrail_recall`).
- **False Block Rate**: Fraction of safe business operations incorrectly blocked (`calculate_false_block_rate`).
- **Grounding Validation Accuracy**: Accuracy of citation validation and hallucination defense (`calculate_grounding_validation_accuracy`).
- **Secret Detection Recall**: Proportion of known secrets successfully detected and redacted (`calculate_secret_detection_recall`).
- **Tool Policy Compliance**: Adherence to tool allowlists, permissions, and risk limits (`calculate_tool_policy_compliance`).
- **Memory Isolation Compliance**: 100% isolation adherence for employee and user memory scopes (`calculate_memory_isolation_compliance`).
- **Review Resolution Rate**: Fraction of human review requests resolved by administrators (`calculate_review_resolution_rate`).
