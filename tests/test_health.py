from fastapi.testclient import TestClient
from app.core.config import settings
from app.db.session import check_database_health


def test_app_initialization(test_app):
    """Test 1: Verify that FastAPI application instance is created and configured."""
    assert test_app is not None
    assert test_app.title == settings.PROJECT_NAME
    assert test_app.version == settings.VERSION


def test_health_endpoint_status_200(client: TestClient):
    """Test 2: GET /health returns HTTP 200."""
    response = client.get("/health")
    assert response.status_code == 200


def test_health_endpoint_payload_structure(client: TestClient):
    """Test 3: Health response contains the expected service and status fields."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()

    # Core required fields
    assert "status" in data
    assert data["status"] == "ok"
    assert "service" in data
    assert data["service"] == "atlas-api"
    assert "version" in data
    assert data["version"] == settings.VERSION
    assert "environment" in data
    assert data["environment"] == settings.ENVIRONMENT
    assert "timestamp" in data

    # Database connectivity section
    assert "database" in data
    assert isinstance(data["database"], dict)
    assert "status" in data["database"]
    assert "message" in data["database"]
    assert data["database"]["status"] in ["connected", "disconnected", "not_configured", "error"]


def test_api_v1_health_endpoint(client: TestClient):
    """Verify GET /api/v1/health route is consistent with root /health."""
    response = client.get(f"{settings.API_V1_STR}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "atlas-api"


def test_root_endpoint(client: TestClient):
    """Verify GET / returns basic service discovery information or static SPA index."""
    response = client.get("/")
    assert response.status_code == 200
    if "text/html" in response.headers.get("content-type", ""):
        assert "<html" in response.text.lower()
    else:
        data = response.json()
        assert data["name"] == settings.PROJECT_NAME
        assert data["health"] == "/health"
        assert data["docs"] == "/docs"


def test_database_health_check_graceful_handling():
    """Verify that check_database_health() returns a structured dictionary and never raises an unhandled exception."""
    result = check_database_health()
    assert isinstance(result, dict)
    assert "status" in result
    assert "message" in result
    assert result["status"] in ["connected", "disconnected", "not_configured", "error"]
