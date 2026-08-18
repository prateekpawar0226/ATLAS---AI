import os
import sys
import hashlib
import re
import uuid
from pathlib import Path
from typing import Any, Dict, Generator, List, Optional
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

# Ensure backend directory is in sys.path
backend_path = Path(__file__).resolve().parent.parent / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.db.session import Base, get_db
from app.main import app
from app.gateway.base import (
    BaseAIProvider,
    AIResponse,
    ToolCallRequest,
    AIProviderTimeoutError,
    AIProviderUnavailableError,
)
from app.gateway.gateway import get_ai_gateway, ai_gateway as gateway_singleton
from app.rag.embeddings.base import BaseEmbeddingProvider, EmbeddingError
from app.rag.embeddings.service import embedding_service, get_embedding_service
from app.storage.local_storage import LocalDocumentStorage, document_storage

# In-memory SQLite database for fast, isolated test execution
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


class MockAIProvider(BaseAIProvider):
    """Configurable mock AI provider supporting tool-calling simulations for automated testing."""

    def __init__(self, default_response: str = "This is a verified test response from the AI Employee."):
        self.default_response = default_response
        self.should_timeout = False
        self.should_fail = False
        self.last_system_instruction = ""
        self.last_messages: List[Dict[str, Any]] = []
        self.last_tools: Optional[List[Dict[str, Any]]] = None
        self.tool_calls_to_return: List[ToolCallRequest] = []
        self.responses_queue: List[AIResponse] = []
        self.call_count: int = 0

    def generate_response(
        self,
        system_instruction: str,
        conversation_messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> AIResponse:
        self.call_count += 1
        self.last_system_instruction = system_instruction
        self.last_messages = list(conversation_messages)
        self.last_tools = tools

        if self.should_timeout:
            raise AIProviderTimeoutError("Mock provider timed out")
        if self.should_fail:
            raise AIProviderUnavailableError("Mock provider unavailable")

        if self.responses_queue:
            return self.responses_queue.pop(0)

        if self.tool_calls_to_return:
            tool_calls = list(self.tool_calls_to_return)
            self.tool_calls_to_return = []
            return AIResponse(
                content=None,
                tool_calls=tool_calls,
            )

        return AIResponse(
            content=self.default_response,
            tool_calls=[],
        )


class MockEmbeddingProvider(BaseEmbeddingProvider):
    """Deterministic mock embedding provider with bag-of-words keyword overlap support."""

    def __init__(self, dimension: int = 128):
        self._dimension = dimension
        self.should_fail = False
        self.call_count = 0

    @property
    def dimension(self) -> int:
        return self._dimension

    def _generate_vector(self, text: str) -> List[float]:
        vec = [0.0] * self._dimension
        words = [w.lower() for w in re.findall(r'[a-zA-Z0-9]+', text)]
        for w in words:
            h = int(hashlib.md5(w.encode("utf-8")).hexdigest(), 16)
            idx = h % self._dimension
            vec[idx] += 1.0

        norm = sum(x * x for x in vec) ** 0.5
        if norm > 0:
            return [round(x / norm, 6) for x in vec]
        vec[0] = 1.0
        return vec

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        self.call_count += 1
        if self.should_fail:
            raise EmbeddingError("Mock embedding provider failure")
        return [self._generate_vector(t) for t in texts]


@pytest.fixture(scope="session")
def test_app():
    """Provides the FastAPI application instance."""
    return app


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Initializes SQLite in-memory database schema before test run."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session() -> Generator:
    """Yields a database session wrapped in a transactional rollback for test isolation."""
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def mock_ai_provider() -> MockAIProvider:
    """Provides a fresh mock AI provider."""
    provider = MockAIProvider()
    gateway_singleton.set_provider(provider)
    return provider


@pytest.fixture
def mock_provider(mock_ai_provider) -> MockAIProvider:
    """Alias for backwards compatibility with Phase 2 test fixtures."""
    return mock_ai_provider


@pytest.fixture
def mock_embedding_provider() -> MockEmbeddingProvider:
    """Provides a fresh mock embedding provider."""
    provider = MockEmbeddingProvider()
    embedding_service.set_provider(provider)
    return provider


@pytest.fixture
def ai_gateway():
    """Provides the active AI Gateway instance."""
    from app.gateway.gateway import ai_gateway as gateway_inst
    return gateway_inst


@pytest.fixture
def sample_employee(db_session):
    """Provides a persisted active sample employee for testing."""
    from app.models.employee import Employee
    emp = Employee(
        name="Atlas Test Agent",
        role="Operations Assistant",
        responsibilities="Assist with general tasks and tests",
        system_instructions="Be helpful, precise, and concise.",
        status="active",
    )
    db_session.add(emp)
    db_session.commit()
    db_session.refresh(emp)
    return emp


@pytest.fixture
def client(db_session, mock_ai_provider, mock_embedding_provider, tmp_path) -> Generator:
    """Provides a FastAPI TestClient with database session, mock AI Gateway, and mock Embedding Provider overridden."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    def override_get_ai_gateway():
        return gateway_singleton

    def override_get_embedding_service():
        return embedding_service

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_ai_gateway] = override_get_ai_gateway
    app.dependency_overrides[get_embedding_service] = override_get_embedding_service

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def auth_user(db_session):
    """Provides a persisted active test user with hashed password."""
    from app.models.user import User
    from app.auth.password import password_hasher
    user = User(
        email="testowner@atlas.local",
        password_hash=password_hasher.hash_password("AtlasSecurePass123!"),
        display_name="Test Owner",
        status="ACTIVE",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_org(db_session, auth_user):
    """Provides a persisted active organization with OWNER membership."""
    from app.models.organization import Organization
    from app.models.membership import Membership
    org = Organization(
        name="Atlas Test Organization",
        slug="atlas-test-org",
        status="ACTIVE",
    )
    db_session.add(org)
    db_session.flush()

    mem = Membership(
        organization_id=org.id,
        user_id=auth_user.id,
        role="OWNER",
        status="ACTIVE",
    )
    db_session.add(mem)
    db_session.commit()
    db_session.refresh(org)
    return org


@pytest.fixture
def auth_headers(auth_user, auth_org) -> Dict[str, str]:
    """Generates valid Bearer Authorization and X-Organization-Id headers."""
    from app.auth.tokens import token_service
    token = token_service.create_access_token(
        user_id=auth_user.id,
        extra_claims={"org_id": auth_org.id, "role": "OWNER"},
    )
    return {
        "Authorization": f"Bearer {token}",
        "X-Organization-Id": auth_org.id,
    }

