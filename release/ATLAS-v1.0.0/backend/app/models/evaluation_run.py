import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, DateTime, JSON, ForeignKey, Boolean, Float, Text
from sqlalchemy.orm import relationship
from app.db.session import Base


class EvaluationRun(Base):
    """Stores execution batches of evaluation runs and their aggregate quality metrics."""
    __tablename__ = "evaluation_runs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    dataset_name = Column(String(100), nullable=False, default="synthetic_v1", index=True)
    total_cases = Column(Integer, nullable=False, default=0)
    passed_cases = Column(Integer, nullable=False, default=0)
    failed_cases = Column(Integer, nullable=False, default=0)
    status = Column(String(20), nullable=False, default="running", index=True)  # running, completed, failed
    metrics = Column(JSON, nullable=False, default=dict)  # Aggregate metrics
    started_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    results = relationship("EvaluationCaseResult", back_populates="run", cascade="all, delete-orphan")


class EvaluationCaseResult(Base):
    """Stores individual evaluation outcome per test case in a run."""
    __tablename__ = "evaluation_case_results"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id = Column(String(36), ForeignKey("evaluation_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    case_id = Column(String(36), ForeignKey("evaluation_cases.id", ondelete="SET NULL"), nullable=True, index=True)
    question = Column(Text, nullable=False)
    actual_answer = Column(Text, nullable=False, default="")
    expected_facts = Column(JSON, nullable=False, default=list)
    retrieved_sources = Column(JSON, nullable=False, default=list)
    actual_tools = Column(JSON, nullable=False, default=list)
    metrics = Column(JSON, nullable=False, default=dict)  # Hit@k, recall, precision, mrr, fact_coverage, etc.
    passed = Column(Boolean, nullable=False, default=False, index=True)
    latency_ms = Column(Float, nullable=False, default=0.0)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    run = relationship("EvaluationRun", back_populates="results")
    case = relationship("EvaluationCase", back_populates="case_results")
