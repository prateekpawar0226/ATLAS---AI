from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.models.conversation import Conversation
from app.models.ai_interaction import AIInteraction
from app.observability.tracer import ObservabilityTracer
from app.observability.metrics import calculate_percentile, aggregate_latency_statistics
from app.services.observability_service import observability_service


def test_percentile_calculations():
    """Verify percentile calculation accuracy."""
    data = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0]
    p50 = calculate_percentile(data, 50.0)
    p95 = calculate_percentile(data, 95.0)

    assert 45.0 <= p50 <= 55.0
    assert 90.0 <= p95 <= 100.0

    # Empty list
    assert calculate_percentile([], 50.0) == 0.0


def test_observability_tracer_and_secret_redaction():
    """Verify ObservabilityTracer stages and secret masking."""
    tracer = ObservabilityTracer(employee_id="emp-1", conversation_id="conv-1")
    assert tracer.request_id.startswith("req_")

    with tracer.trace_stage("REQUEST", {"api_key": "secret_key_value", "query": "hello"}):
        pass

    assert len(tracer.stages) == 1
    stage = tracer.stages[0]
    assert stage.stage == "REQUEST"
    assert stage.duration_ms >= 0.0
    assert stage.metadata["api_key"] == "[REDACTED]"
    assert stage.metadata["query"] == "hello"


def test_observability_service_persistence_and_endpoints(client: TestClient, db_session: Session):
    """Verify AI interaction persistence and observability API queries."""
    # 1. Create employee & conversation
    emp = Employee(name="Obs Agent", role="Tester", responsibilities="Testing", system_instructions="Test", status="active")
    db_session.add(emp)
    db_session.commit()
    conv = Conversation(employee_id=emp.id)
    db_session.add(conv)
    db_session.commit()

    # 2. Record simulated interaction
    tracer = ObservabilityTracer(employee_id=emp.id, conversation_id=conv.id)
    tracer.record_stage_manual("REQUEST", 2.5)
    tracer.record_stage_manual("RETRIEVAL", 10.0)
    tracer.record_stage_manual("MODEL", 50.0)
    tracer.record_stage_manual("TOOL", 5.0)
    tracer.tool_call_count = 1
    tracer.retrieval_count = 1
    observability_service.record_interaction(db_session, tracer)

    # 3. Query /observability/summary
    res = client.get("/api/v1/observability/summary")
    assert res.status_code == 200
    summary = res.json()
    assert summary["total_requests"] >= 1
    assert summary["successful_requests"] >= 1
    assert summary["error_rate"] == 0.0

    # 4. Query /observability/latency
    res_lat = client.get("/api/v1/observability/latency")
    assert res_lat.status_code == 200
    lat_data = res_lat.json()
    assert "overall" in lat_data
    assert "model" in lat_data
    assert lat_data["overall"]["count"] >= 1

    # 5. Query /observability/errors
    res_err = client.get("/api/v1/observability/errors")
    assert res_err.status_code == 200
    err_data = res_err.json()
    assert "total_errors" in err_data

    # 6. Query /observability/tools
    res_tools = client.get("/api/v1/observability/tools")
    assert res_tools.status_code == 200
    tools_data = res_tools.json()
    assert "total_tool_executions" in tools_data

    # 7. Query /observability/retrieval
    res_ret = client.get("/api/v1/observability/retrieval")
    assert res_ret.status_code == 200
    ret_data = res_ret.json()
    assert "total_retrieval_queries" in ret_data
