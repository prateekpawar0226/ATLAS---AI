"""Controlled workflow executor that drives sequential task step execution."""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.logging import logger
from app.gateway.gateway import AIGateway
from app.models.task import Task, TaskStep, Approval
from app.observability.tracer import ObservabilityTracer
from app.services.retrieval_service import retrieval_service
from app.services.memory_service import MemoryService
from app.tools.base import ToolExecutionContext
from app.tools.executor import tool_executor
from app.guardrails.base import GuardrailContext
from app.guardrails.workflow_guard import workflow_safety_guard
from app.workflow.context import TaskContext
from app.workflow.state_machine import TaskStateMachine, InvalidTransitionError


class WorkflowExecutionError(Exception):
    """Raised when workflow execution encounters an unrecoverable error."""
    pass


class WorkflowExecutor:
    """Drives sequential, crash-safe execution of task workflows.

    For each step: policy check → risk check → approval check → execute →
    verify → persist → advance. Supports idempotency, retry, pause/resume,
    and cancellation.
    """

    def execute(self, db: Session, task: Task, ai_gateway: AIGateway) -> Task:
        """Executes a task from its current state, processing steps sequentially.

        Returns the task after execution halts (completion, approval wait, failure, etc.).
        """
        if TaskStateMachine.is_task_terminal(task.status):
            logger.warning("Task %s is in terminal state '%s', skipping execution.", task.id, task.status)
            return task

        # Transition to RUNNING
        if task.status == "READY":
            self._transition_task(db, task, "RUNNING")
            task.started_at = datetime.now(timezone.utc)
            db.commit()
        elif task.status == "WAITING_APPROVAL":
            # Resuming after approval — task stays WAITING_APPROVAL until we verify
            pass
        elif task.status != "RUNNING":
            raise WorkflowExecutionError(
                f"Cannot execute task in status '{task.status}'. Must be READY, RUNNING, or WAITING_APPROVAL."
            )

        # Build execution context
        context = TaskContext(
            original_request=task.description or task.title,
            plan_title=task.title,
            plan_description=task.description or "",
        )

        # Load any already-completed step results into context
        for step in task.steps:
            if step.status == "COMPLETED" and step.output_reference:
                context.record_step_result(step.sequence, step.output_reference)

        tracer = ObservabilityTracer(
            employee_id=task.employee_id,
            conversation_id=task.conversation_id or "",
        )

        try:
            for step in sorted(task.steps, key=lambda s: s.sequence):
                # Skip already completed/cancelled/skipped steps
                if step.status in ("COMPLETED", "SKIPPED", "CANCELLED"):
                    continue

                # Check if task was cancelled or paused externally
                db.refresh(task)
                if task.status in ("CANCELLED", "PAUSED"):
                    logger.info("Task %s externally set to '%s', halting execution.", task.id, task.status)
                    return task

                # Transition step to READY then RUNNING
                if step.status == "PENDING":
                    self._transition_step(db, step, "READY")
                if step.status in ("READY", "FAILED"):
                    if step.status == "FAILED":
                        # Retry path
                        if step.retry_count >= step.max_retries:
                            logger.warning(
                                "Step %s exhausted retries (%d/%d), failing task.",
                                step.id, step.retry_count, step.max_retries,
                            )
                            self._fail_task(db, task, "max_retries_exceeded", "Step exceeded maximum retry count.")
                            return task
                        self._transition_step(db, step, "READY")
                    self._transition_step(db, step, "RUNNING")
                    step.started_at = datetime.now(timezone.utc)
                    db.commit()

                # Check approval requirement
                if step.requires_approval and step.status == "RUNNING":
                    # Check if already approved
                    existing_approval = self._get_active_approval(db, task.id, step.id)
                    if existing_approval and existing_approval.decision == "APPROVED":
                        context.record_approval(step.sequence, "APPROVED")
                        logger.info("Step %s already approved, continuing.", step.id)
                    elif existing_approval and existing_approval.decision == "REJECTED":
                        context.record_approval(step.sequence, "REJECTED")
                        self._transition_step(db, step, "FAILED")
                        step.error_category = "approval_rejected"
                        step.error_message_safe = existing_approval.decision_reason or "Step was rejected."
                        db.commit()
                        self._fail_task(db, task, "approval_rejected", "A required step was rejected.")
                        return task
                    elif existing_approval and existing_approval.decision == "EXPIRED":
                        self._transition_step(db, step, "FAILED")
                        step.error_category = "approval_expired"
                        step.error_message_safe = "Approval expired before decision."
                        db.commit()
                        self._fail_task(db, task, "approval_expired", "Approval expired.")
                        return task
                    else:
                        # Need to create/wait for approval
                        self._create_approval_request(db, task, step)
                        self._transition_step(db, step, "WAITING_APPROVAL")
                        self._transition_task(db, task, "WAITING_APPROVAL")
                        db.commit()
                        logger.info("Task %s waiting for approval on step %s.", task.id, step.id)
                        return task

                # Idempotency check — skip if execution_key already has output
                if step.execution_key and step.output_reference:
                    logger.info("Step %s already executed (idempotency key: %s), skipping.", step.id, step.execution_key)
                    if step.status != "COMPLETED":
                        self._transition_step(db, step, "COMPLETED")
                        step.completed_at = datetime.now(timezone.utc)
                        task.completed_steps = min(task.completed_steps + 1, task.total_steps)
                        db.commit()
                    context.record_step_result(step.sequence, step.output_reference)
                    continue

                # Assign execution key for idempotency
                if not step.execution_key:
                    step.execution_key = str(uuid.uuid4())
                    db.commit()

                # Workflow Safety Guardrail Check (Phase 8)
                existing_approval = self._get_active_approval(db, task.id, step.id)
                guard_res = workflow_safety_guard.evaluate(
                    content={
                        "task_status": task.status,
                        "step_status": step.status,
                        "step_risk": step.risk_level,
                        "approval_decision": existing_approval.decision if existing_approval else None,
                    },
                    context=GuardrailContext(
                        employee_id=task.employee_id,
                        task_id=task.id,
                        step_id=step.id,
                    ),
                )
                if guard_res.is_blocked:
                    logger.warning("Workflow step %s blocked by safety guard: %s", step.id, guard_res.reason_safe)
                    self._transition_step(db, step, "FAILED")
                    step.error_category = "guardrail_blocked"
                    step.error_message_safe = guard_res.reason_safe
                    db.commit()
                    self._fail_task(db, task, "guardrail_blocked", guard_res.reason_safe)
                    return task

                # Execute the step
                try:
                    with tracer.trace_stage(f"WORKFLOW_STEP_{step.sequence}", {"step_type": step.step_type}):
                        output = self._execute_step(db, task, step, context, ai_gateway)

                    step.output_reference = output
                    self._transition_step(db, step, "COMPLETED")
                    step.completed_at = datetime.now(timezone.utc)
                    step.error_category = None
                    step.error_message_safe = None
                    task.completed_steps = min(task.completed_steps + 1, task.total_steps)
                    db.commit()

                    context.record_step_result(step.sequence, output)
                    logger.info("Step %d completed for task %s.", step.sequence, task.id)

                except Exception as exc:
                    error_cat = self._categorize_error(exc)
                    step.error_category = error_cat
                    step.error_message_safe = str(exc)[:500]
                    step.retry_count += 1

                    if error_cat in settings.RETRYABLE_ERROR_CATEGORIES and step.retry_count < step.max_retries:
                        self._transition_step(db, step, "FAILED")
                        db.commit()
                        logger.warning(
                            "Step %d failed (retryable: %s), retry %d/%d.",
                            step.sequence, error_cat, step.retry_count, step.max_retries,
                        )
                        # Re-process this step on next loop iteration via FAILED → READY path
                        continue
                    else:
                        self._transition_step(db, step, "FAILED")
                        db.commit()
                        self._fail_task(db, task, error_cat, str(exc)[:500])
                        return task

            # All steps completed
            self._transition_task(db, task, "COMPLETED")
            task.completed_at = datetime.now(timezone.utc)
            db.commit()
            logger.info("Task %s completed successfully (%d steps).", task.id, task.total_steps)
            return task

        except InvalidTransitionError as e:
            logger.error("Invalid state transition during task %s: %s", task.id, str(e))
            raise WorkflowExecutionError(str(e)) from e

    def _execute_step(
        self,
        db: Session,
        task: Task,
        step: TaskStep,
        context: TaskContext,
        ai_gateway: AIGateway,
    ) -> Dict[str, Any]:
        """Dispatches step execution based on step_type."""
        step_type = step.step_type

        if step_type == "KNOWLEDGE_RETRIEVAL":
            query = (step.input_reference or {}).get("query", context.original_request[:200])
            chunks = retrieval_service.search_knowledge(
                session=db,
                employee_id=task.employee_id,
                query_text=query,
            )
            for chunk in chunks:
                context.add_knowledge_reference(chunk.document_id)
            return {
                "retrieved_count": len(chunks),
                "document_ids": [c.document_id for c in chunks],
                "summaries": [{"filename": c.filename, "similarity": c.similarity} for c in chunks[:5]],
            }

        elif step_type == "MEMORY_RETRIEVAL":
            query = (step.input_reference or {}).get("query", context.original_request[:200])
            memories = MemoryService.search_memories(
                db=db,
                employee_id=task.employee_id,
                query=query,
                top_k=settings.MAX_MEMORIES_PER_REQUEST,
            )
            for mem in memories:
                context.add_memory_reference(str(mem.id))
            return {
                "retrieved_count": len(memories),
                "memory_ids": [str(m.id) for m in memories],
                "summaries": [{"type": m.memory_type, "content": m.content[:100]} for m in memories[:5]],
            }

        elif step_type == "TOOL_EXECUTION":
            tool_name = step.tool_name
            if not tool_name:
                raise ValueError("TOOL_EXECUTION step must have a tool_name.")
            arguments = (step.input_reference or {}).get("arguments", {})
            exec_context = ToolExecutionContext(
                employee_id=task.employee_id,
                conversation_id=task.conversation_id or "",
                db_session=db,
            )
            result = tool_executor.execute_tool(
                tool_name=tool_name,
                arguments=arguments,
                context=exec_context,
            )
            context.record_tool_output(step.sequence, result.output)
            if result.status != "success":
                raise RuntimeError(f"Tool '{tool_name}' failed: {result.error or 'unknown error'}")
            return {
                "tool_name": tool_name,
                "status": result.status,
                "output": result.output,
                "duration_ms": result.duration_ms,
            }

        elif step_type == "LLM_PROCESSING":
            system_instruction = (
                f"You are processing a structured task step. "
                f"The user's original request was: {context.original_request[:500]}"
            )
            conversation_messages = [
                {"role": "user", "content": context.original_request},
            ]
            response = ai_gateway.generate_response(
                system_instruction=system_instruction,
                conversation_messages=conversation_messages,
                tools=None,
            )
            return {
                "response": response.content or "",
                "model": getattr(response, "model", "unknown"),
            }

        elif step_type == "HUMAN_APPROVAL":
            # This type is handled by the approval gate above; if we reach here,
            # the step has already been approved
            return {"status": "approved"}

        elif step_type == "VERIFICATION":
            # Verify that previous steps produced output
            previous_seq = step.sequence - 1
            if previous_seq > 0:
                prev_output = context.get_previous_output(previous_seq)
                if prev_output is None:
                    raise ValueError(f"Verification failed: step {previous_seq} has no output.")
            return {"verified": True, "checked_step": previous_seq if previous_seq > 0 else None}

        else:
            raise ValueError(f"Unknown step type: {step_type}")

    def _transition_task(self, db: Session, task: Task, target_status: str) -> None:
        """Validates and applies a task status transition."""
        TaskStateMachine.validate_task_transition(task.status, target_status)
        logger.info("Task %s: %s → %s", task.id, task.status, target_status)
        task.status = target_status
        db.commit()

    def _transition_step(self, db: Session, step: TaskStep, target_status: str) -> None:
        """Validates and applies a step status transition."""
        TaskStateMachine.validate_step_transition(step.status, target_status)
        logger.info("Step %s (seq %d): %s → %s", step.id, step.sequence, step.status, target_status)
        step.status = target_status
        db.commit()

    def _fail_task(self, db: Session, task: Task, error_category: str, error_message: str) -> None:
        """Transitions task to FAILED state with error details."""
        task.error_category = error_category
        task.error_message_safe = error_message[:500]
        # Cancel any remaining pending/ready steps
        for s in task.steps:
            if s.status in ("PENDING", "READY"):
                try:
                    self._transition_step(db, s, "CANCELLED")
                except InvalidTransitionError:
                    pass
        self._transition_task(db, task, "FAILED")

    def _create_approval_request(self, db: Session, task: Task, step: TaskStep) -> Approval:
        """Creates a pending approval record for a step."""
        from datetime import timedelta
        approval = Approval(
            task_id=task.id,
            step_id=step.id,
            requested_by="system",
            decision="PENDING",
            action_summary=step.description or step.title,
            risk_level=step.risk_level,
            tool_name=step.tool_name,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=settings.APPROVAL_EXPIRATION_HOURS),
        )
        db.add(approval)
        db.commit()
        db.refresh(approval)
        logger.info("Created approval request %s for step %s of task %s.", approval.id, step.id, task.id)
        return approval

    def _get_active_approval(self, db: Session, task_id: str, step_id: str) -> Optional[Approval]:
        """Gets the most recent approval for a step, checking for expiration."""
        approval = (
            db.query(Approval)
            .filter(Approval.task_id == task_id, Approval.step_id == step_id)
            .order_by(Approval.requested_at.desc())
            .first()
        )
        if approval and approval.decision == "PENDING" and approval.expires_at:
            if datetime.now(timezone.utc) > approval.expires_at.replace(tzinfo=timezone.utc) if approval.expires_at.tzinfo is None else approval.expires_at:
                approval.decision = "EXPIRED"
                approval.decided_at = datetime.now(timezone.utc)
                db.commit()
        return approval

    @staticmethod
    def _categorize_error(exc: Exception) -> str:
        """Classifies exception into retryable/non-retryable error categories."""
        msg = str(exc).lower()
        if "timeout" in msg:
            return "timeout"
        if "rate limit" in msg or "429" in msg:
            return "rate_limit"
        if "validation" in msg or "invalid" in msg:
            return "validation_error"
        if "tool" in msg:
            return "tool_error"
        return "provider_error"
