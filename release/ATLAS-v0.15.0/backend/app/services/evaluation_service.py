import time
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.core.logging import logger
from app.gateway.gateway import AIGateway, ai_gateway as default_ai_gateway
from app.models.employee import Employee
from app.models.conversation import Conversation
from app.models.evaluation_case import EvaluationCase
from app.models.evaluation_run import EvaluationRun, EvaluationCaseResult
from app.evaluation.dataset import SYNTHETIC_EVALUATION_DATASET
from app.evaluation.retrieval import (
    calculate_hit_at_k,
    calculate_source_recall,
    calculate_retrieval_precision,
    calculate_mrr,
)
from app.evaluation.answer import (
    calculate_fact_coverage,
    calculate_groundedness,
    calculate_answer_relevance,
    detect_unsupported_claims,
)
from app.evaluation.tools import (
    calculate_tool_selection_accuracy,
    calculate_tool_success_rate,
)
from app.services.conversation_service import ConversationService


class EvaluationService:
    """Service orchestrating evaluation datasets, run execution, and metrics benchmarking."""

    @staticmethod
    def seed_default_cases(db: Session) -> List[EvaluationCase]:
        """Populates the database with default synthetic evaluation test cases if none exist."""
        existing_count = db.query(EvaluationCase).count()
        if existing_count > 0:
            return db.query(EvaluationCase).all()

        seeded = []
        for item in SYNTHETIC_EVALUATION_DATASET:
            case = EvaluationCase(
                id=item.get("id"),
                category=item["category"],
                difficulty=item.get("difficulty", "medium"),
                question=item["question"],
                expected_answer_facts=item.get("expected_answer_facts", []),
                expected_sources=item.get("expected_sources", []),
                expected_tools=item.get("expected_tools", []),
                active=True,
            )
            db.add(case)
            seeded.append(case)

        db.commit()
        logger.info("Seeded %d default evaluation cases into database", len(seeded))
        return seeded

    @staticmethod
    def list_cases(db: Session, active_only: bool = True) -> List[EvaluationCase]:
        """Lists evaluation test cases."""
        query = db.query(EvaluationCase)
        if active_only:
            query = query.filter(EvaluationCase.active == True)
        return query.order_by(EvaluationCase.created_at.asc()).all()

    @staticmethod
    def create_case(
        db: Session,
        category: str,
        question: str,
        expected_answer_facts: Optional[List[str]] = None,
        expected_sources: Optional[List[str]] = None,
        expected_tools: Optional[List[str]] = None,
        difficulty: str = "medium",
        employee_id: Optional[str] = None,
    ) -> EvaluationCase:
        """Creates a new evaluation test case."""
        case = EvaluationCase(
            category=category,
            question=question,
            expected_answer_facts=expected_answer_facts or [],
            expected_sources=expected_sources or [],
            expected_tools=expected_tools or [],
            difficulty=difficulty,
            employee_id=employee_id,
            active=True,
        )
        db.add(case)
        db.commit()
        db.refresh(case)
        return case

    @staticmethod
    def get_case(db: Session, case_id: str) -> Optional[EvaluationCase]:
        """Gets a single evaluation case by ID."""
        return db.query(EvaluationCase).filter(EvaluationCase.id == case_id).first()

    @staticmethod
    def execute_evaluation_run(
        db: Session,
        dataset_name: str = "synthetic_v1",
        gateway: Optional[AIGateway] = None,
    ) -> EvaluationRun:
        """Executes an evaluation run over all active test cases and calculates aggregate quality metrics."""
        gateway = gateway or default_ai_gateway

        # Ensure test cases are seeded
        cases = EvaluationService.list_cases(db, active_only=True)
        if not cases:
            EvaluationService.seed_default_cases(db)
            cases = EvaluationService.list_cases(db, active_only=True)

        # Get or create a benchmark employee for running evaluation tests
        eval_emp = db.query(Employee).filter(Employee.name == "ATLAS Evaluation Benchmark Agent").first()
        if not eval_emp:
            eval_emp = Employee(
                name="ATLAS Evaluation Benchmark Agent",
                role="General AI Operations & Policy Specialist",
                responsibilities="Company policies, calculations, date/time queries, and assistance",
                system_instructions="Answer accurately, execute tools when required, and cite sources.",
                status="active",
            )
            db.add(eval_emp)
            db.commit()
            db.refresh(eval_emp)

        # Create EvaluationRun
        run = EvaluationRun(
            dataset_name=dataset_name,
            total_cases=len(cases),
            status="running",
            metrics={},
            started_at=datetime.now(timezone.utc),
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        # Aggregate metric accumulators
        hit_at_k_scores: List[float] = []
        source_recall_scores: List[float] = []
        retrieval_precision_scores: List[float] = []
        mrr_scores: List[float] = []
        fact_coverage_scores: List[float] = []
        groundedness_scores: List[float] = []
        relevance_scores: List[float] = []
        tool_accuracy_scores: List[float] = []
        tool_success_scores: List[float] = []
        latencies: List[float] = []

        passed_count = 0
        failed_count = 0

        for case in cases:
            case_start = time.perf_counter()
            # Create a clean conversation for each case
            conv = Conversation(employee_id=eval_emp.id)
            db.add(conv)
            db.commit()
            db.refresh(conv)

            actual_answer = ""
            retrieved_sources: List[str] = []
            actual_tools: List[str] = []
            tool_statuses: List[str] = []
            error_msg: Optional[str] = None

            try:
                user_msg, assistant_msg, sources, tool_execs = ConversationService.send_message(
                    db=db,
                    conversation_id=conv.id,
                    content=case.question,
                    ai_gateway=gateway,
                )
                actual_answer = assistant_msg.content or ""
                retrieved_sources = [s.filename for s in sources if s.filename]
                actual_tools = [t.tool_name for t in tool_execs]
                tool_statuses = [t.status for t in tool_execs]
            except Exception as exc:
                error_msg = str(exc)
                logger.error("Error executing evaluation case %s: %s", case.id, exc)

            case_latency_ms = round((time.perf_counter() - case_start) * 1000, 2)
            latencies.append(case_latency_ms)

            # Calculate individual metrics
            hit_k = calculate_hit_at_k(case.expected_sources, retrieved_sources, k=3)
            s_recall = calculate_source_recall(case.expected_sources, retrieved_sources)
            r_prec = calculate_retrieval_precision(case.expected_sources, retrieved_sources)
            mrr = calculate_mrr(case.expected_sources, retrieved_sources)

            f_coverage = calculate_fact_coverage(case.expected_answer_facts, actual_answer)
            grounded = calculate_groundedness(actual_answer, retrieved_sources)
            relevance = calculate_answer_relevance(case.question, actual_answer)
            unsupported = detect_unsupported_claims(actual_answer, retrieved_sources)

            t_acc = calculate_tool_selection_accuracy(case.expected_tools, actual_tools)
            t_success = calculate_tool_success_rate(tool_statuses)

            hit_at_k_scores.append(hit_k)
            source_recall_scores.append(s_recall)
            retrieval_precision_scores.append(r_prec)
            mrr_scores.append(mrr)
            fact_coverage_scores.append(f_coverage)
            groundedness_scores.append(grounded)
            relevance_scores.append(relevance)
            tool_accuracy_scores.append(t_acc)
            tool_success_scores.append(t_success)

            # Pass/Fail determination:
            # Passes if no execution error, fact coverage >= 0.5 (if expected), and tool accuracy >= 0.5 (if tools expected)
            case_passed = error_msg is None and f_coverage >= 0.5 and t_acc >= 0.5 and (hit_k >= 0.5 or not case.expected_sources)
            if case_passed:
                passed_count += 1
            else:
                failed_count += 1

            case_metrics = {
                "hit_at_k": hit_k,
                "source_recall": s_recall,
                "retrieval_precision": r_prec,
                "mrr": mrr,
                "fact_coverage": f_coverage,
                "groundedness": grounded,
                "answer_relevance": relevance,
                "tool_selection_accuracy": t_acc,
                "tool_success_rate": t_success,
                "unsupported_claims_count": len(unsupported),
            }

            case_result = EvaluationCaseResult(
                run_id=run.id,
                case_id=case.id,
                question=case.question,
                actual_answer=actual_answer,
                expected_facts=case.expected_answer_facts,
                retrieved_sources=retrieved_sources,
                actual_tools=actual_tools,
                metrics=case_metrics,
                passed=case_passed,
                latency_ms=case_latency_ms,
                error_message=error_msg,
            )
            db.add(case_result)

        # Aggregate Run Metrics
        num_cases = len(cases) if len(cases) > 0 else 1
        aggregate_metrics = {
            "hit_at_k": round(sum(hit_at_k_scores) / num_cases, 4),
            "source_recall": round(sum(source_recall_scores) / num_cases, 4),
            "retrieval_precision": round(sum(retrieval_precision_scores) / num_cases, 4),
            "mrr": round(sum(mrr_scores) / num_cases, 4),
            "fact_coverage": round(sum(fact_coverage_scores) / num_cases, 4),
            "groundedness": round(sum(groundedness_scores) / num_cases, 4),
            "answer_relevance": round(sum(relevance_scores) / num_cases, 4),
            "tool_selection_accuracy": round(sum(tool_accuracy_scores) / num_cases, 4),
            "tool_success_rate": round(sum(tool_success_scores) / num_cases, 4),
            "avg_latency_ms": round(sum(latencies) / num_cases, 2),
            "total_evaluated_cases": len(cases),
        }

        run.passed_cases = passed_count
        run.failed_cases = failed_count
        run.status = "completed"
        run.metrics = aggregate_metrics
        run.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(run)
        logger.info(
            "Evaluation Run %s completed [%d passed / %d failed, fact_coverage=%.2f, tool_acc=%.2f]",
            run.id,
            passed_count,
            failed_count,
            aggregate_metrics["fact_coverage"],
            aggregate_metrics["tool_selection_accuracy"],
        )
        return run

    @staticmethod
    def get_run(db: Session, run_id: str) -> Optional[EvaluationRun]:
        """Retrieves an EvaluationRun by ID."""
        return db.query(EvaluationRun).filter(EvaluationRun.id == run_id).first()

    @staticmethod
    def list_runs(db: Session) -> List[EvaluationRun]:
        """Lists past EvaluationRuns sorted chronologically descending."""
        return db.query(EvaluationRun).order_by(EvaluationRun.started_at.desc()).all()

    @staticmethod
    def get_run_results(db: Session, run_id: str) -> List[EvaluationCaseResult]:
        """Retrieves individual case results for a run."""
        return (
            db.query(EvaluationCaseResult)
            .filter(EvaluationCaseResult.run_id == run_id)
            .order_by(EvaluationCaseResult.created_at.asc())
            .all()
        )

    @staticmethod
    def get_latest_metrics(db: Session) -> Dict[str, Any]:
        """Returns the aggregate quality metrics from the most recent completed evaluation run."""
        latest_run = (
            db.query(EvaluationRun)
            .filter(EvaluationRun.status == "completed")
            .order_by(EvaluationRun.completed_at.desc())
            .first()
        )
        if not latest_run:
            return {
                "has_run": False,
                "hit_at_k": 0.0,
                "source_recall": 0.0,
                "retrieval_precision": 0.0,
                "mrr": 0.0,
                "fact_coverage": 0.0,
                "groundedness": 0.0,
                "answer_relevance": 0.0,
                "tool_selection_accuracy": 0.0,
                "tool_success_rate": 0.0,
                "avg_latency_ms": 0.0,
            }

        return {
            "has_run": True,
            "run_id": latest_run.id,
            "completed_at": latest_run.completed_at.isoformat() if latest_run.completed_at else None,
            "passed_cases": latest_run.passed_cases,
            "failed_cases": latest_run.failed_cases,
            **latest_run.metrics,
        }


evaluation_service = EvaluationService()
