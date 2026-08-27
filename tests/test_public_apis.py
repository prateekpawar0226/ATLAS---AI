"""Tests for Open-Source Public APIs Tool (Frankfurter, Open-Meteo, Wikipedia, GitHub, Tech News)."""

import pytest
from app.tools.builtin.public_apis_tool import PublicAPIsTool
from app.tools.base import ToolExecutionContext


def test_public_apis_tool_registration():
    """Verify tool parameter schema and definition."""
    tool = PublicAPIsTool()
    assert tool.definition.name == "fetch_public_api_data"
    assert tool.definition.enabled is True
    schema = tool.definition.parameters_schema
    assert "source" in schema["properties"]
    assert "query" in schema["properties"]


def test_public_apis_currency_exchange():
    """Verify currency exchange rates retrieval."""
    tool = PublicAPIsTool()
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    result = tool.execute(ctx, {"source": "currency_exchange", "query": "EUR,USD,GBP"})
    assert result.status == "success"
    assert "rates" in result.output
    assert "source" in result.output


def test_public_apis_weather():
    """Verify geospatial weather forecast telemetry."""
    tool = PublicAPIsTool()
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    result = tool.execute(ctx, {"source": "weather_forecast", "query": "37.7749,-122.4194"})
    assert result.status == "success"
    assert "current_weather" in result.output


def test_public_apis_wikipedia():
    """Verify Wikipedia knowledge grounding retrieval."""
    tool = PublicAPIsTool()
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    result = tool.execute(ctx, {"source": "wikipedia_summary", "query": "Artificial intelligence"})
    assert result.status == "success"
    assert "extract" in result.output


def test_public_apis_github():
    """Verify GitHub repository public telemetry."""
    tool = PublicAPIsTool()
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    result = tool.execute(ctx, {"source": "github_repo", "query": "facebook/react"})
    assert result.status == "success"
    assert "stars" in result.output or "full_name" in result.output


def test_public_apis_tech_news():
    """Verify tech news trends from Hacker News open data."""
    tool = PublicAPIsTool()
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    result = tool.execute(ctx, {"source": "tech_news", "query": "kubernetes"})
    assert result.status == "success"
    assert "top_discussions" in result.output
