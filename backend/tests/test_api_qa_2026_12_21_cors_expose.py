"""CORS must expose every custom response header the API advertises.

The UI is served from another origin (``localhost:3000`` -> ``localhost:8000``),
so browser JavaScript can only read headers named in the
``Access-Control-Expose-Headers`` response header. Starlette's
``CORSMiddleware`` builds that header from its ``expose_headers`` argument and
overwrites whatever the route set, so a header added only to the response
(``X-Edezee-Slides``) reached curl but not the browser.
"""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

from tests.conftest import make_settings

ORIGIN = "http://localhost:3000"


@pytest.fixture()
def client() -> TestClient:
    # Demo mode keeps this test offline: it needs no model or search provider.
    return TestClient(create_app(make_settings(demo_mode=True, openrouter_api_key="")))


def _exposed_headers(response) -> set[str]:
    raw = response.headers.get("access-control-expose-headers", "")
    return {name.strip().lower() for name in raw.split(",") if name.strip()}


def test_browser_origin_can_read_every_custom_header(client: TestClient) -> None:
    response = client.post(
        "/api/v1/generate",
        json={"syllabus_text": "1. Mitosis\n2. Meiosis"},
        headers={"Origin": ORIGIN},
    )

    assert response.status_code == 200
    exposed = _exposed_headers(response)
    assert {"content-disposition", "x-edezee-diagnostics", "x-edezee-slides"} <= exposed


def test_exposed_slide_count_matches_the_diagnostics(client: TestClient) -> None:
    response = client.post(
        "/api/v1/generate",
        json={"syllabus_text": "1. Mitosis\n2. Meiosis\n3. DNA"},
        headers={"Origin": ORIGIN},
    )

    assert response.status_code == 200
    assert "x-edezee-slides" in _exposed_headers(response)
    diagnostics = json.loads(response.headers["x-edezee-diagnostics"])
    assert int(response.headers["x-edezee-slides"]) == diagnostics["slides_generated"] == 3


def test_custom_headers_are_sent_without_a_browser_origin(client: TestClient) -> None:
    """The header data must survive dropping the route-level expose list."""

    response = client.post("/api/v1/generate", json={"syllabus_text": "Mitosis"})

    assert response.status_code == 200
    assert response.headers["x-edezee-slides"] == "1"
    assert json.loads(response.headers["x-edezee-diagnostics"])["slides_generated"] == 1
