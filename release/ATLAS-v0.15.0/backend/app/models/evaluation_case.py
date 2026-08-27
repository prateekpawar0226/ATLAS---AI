import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


class EvaluationCase(Base):
    """Stores structured evaluation test cases for benchmarking AI Employee capabilities."""
    __tablename__ = "evaluation_cases"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = Column(String(36), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True, index=True)
    category = Column(String(50), nullable=False, index=True)  # e.g., knowledge_lookup, tool_usage, etc.
    difficulty = Column(String(20), nullable=False, default="medium")  # easy, medium, hard
    question = Column(Text, nullable=False)
    expected_answer_facts = Column(JSON, nullable=False, default=list)  # List[str]
    expected_sources = Column(JSON, nullable=False, default=list)  # List[str] filenames
    expected_tools = Column(JSON, nullable=False, default=list)  # List[str] tool names
    active = Column(Boolean, nullable=False, default=True, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    employee = relationship("Employee", backref="evaluation_cases")
    case_results = relationship("EvaluationCaseResult", back_populates="case", cascade="all, delete-orphan")
