"""OpenAPI documentation tests for the generate and health routes.

Removing a redundant ``response_model`` must not drop the documented schema:
FastAPI derives it from the return annotation. The 422 bodies these routes
return are documented too, because the UI reads ``detail`` as a string.
"""

from __future__ import annotations

import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.services.llm import LLMService
from app.services.pipeline import Pipeline
from app.services.research import ResearchService
from tests.conftest import FakeLLMTransport, llm_response, make_settings


@pytest.fixture
def client():
    settings = make_settings()
    responses = [llm_response({"slide_title": "Topic", "bullet_points": ["a", "b"], "speaker_notes": "n"})]
    llm = LLMService(settings, client=httpx.AsyncClient(transport=FakeLLMTransport(responses)))
    app = create_app(settings)
    app.state.pipeline = Pipeline(settings, llm=llm, research=ResearchService(settings))
    with TestClient(app) as test_client:
        yield test_client


def _schema_ref(schema: dict) -> str:
    return schema["content"]["application/json"]["schema"]["$ref"]


def test_health_keeps_its_documented_schema(client):
    schema = client.get("/openapi.json").json()
    assert _schema_ref(schema["paths"]["/api/v1/health"]["get"]["responses"]["200"]).endswith(
        "/HealthResponse"
    )


def test_generate_plan_keeps_its_documented_schema(client):
    schema = client.get("/openapi.json").json()
    operation = schema["paths"]["/api/v1/generate/plan"]["post"]
    assert _schema_ref(operation["responses"]["200"]).endswith("/GenerateResponse")


def test_generate_routes_document_the_422_body(client):
    schema = client.get("/openapi.json").json()
    for path in ("/api/v1/generate", "/api/v1/generate/plan"):
        responses = schema["paths"][path]["post"]["responses"]
        assert responses["422"]["description"] == (
            "The syllabus could not be turned into a deck."
        ), path


def test_health_still_answers_with_the_same_body(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "llm_configured": True,
        "research_configured": False,
        "model": "test/model",
    }


def test_generate_plan_returns_a_string_detail_on_pipeline_failure(client):
    response = client.post(
        "/api/v1/generate/plan",
        json={"syllabus_text": "   ", "depth": "High-Level"},
    )
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)
