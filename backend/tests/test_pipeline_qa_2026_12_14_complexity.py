"""Characterization tests for the behaviour-preserving ``Pipeline.generate`` refactor.

The refactor only extracts helpers from ``generate``; it must not change the
diagnostics, the warning order, or the deck. These tests pin that contract using
the real parser, validator, pipeline, and PPTX writer. Only the outbound LLM
HTTP call is scripted, at the network boundary.
"""

from __future__ import annotations

import io

import httpx
import pytest
from pptx import Presentation

from app.models import Depth, Grounding
from app.services.llm import LLMService
from app.services.pipeline import Pipeline
from app.services.pptx_service import build_presentation
from app.services.research import ResearchService
from tests.conftest import FakeLLMTransport, llm_response, make_settings


def content_for(topic: str) -> dict:
    return {
        "slide_title": topic,
        "bullet_points": [f"{topic} one", f"{topic} two", f"{topic} three"],
        "speaker_notes": f"Notes for {topic}.",
    }


def build_pipeline(responses, **overrides) -> Pipeline:
    settings = make_settings(**overrides)
    llm = LLMService(settings, client=httpx.AsyncClient(transport=FakeLLMTransport(responses)))
    return Pipeline(settings, llm=llm, research=ResearchService(settings))


@pytest.mark.asyncio
async def test_warning_order_and_counters_with_one_failed_topic():
    responses = [
        llm_response(content_for("Topic 1")),
        httpx.Response(500, text="upstream down"),
        llm_response(content_for("Topic 3")),
    ]
    pipeline = build_pipeline(responses, max_topic_attempts=1)

    title, slides, diag = await pipeline.generate(
        "1. Topic 1\n2. Topic 2\n3. Topic 3", depth=Depth.HIGH_LEVEL
    )

    assert title == "Course Presentation"
    assert [slide.slide_title for slide in slides] == ["Topic 1", "Topic 2", "Topic 3"]
    assert [slide.grounding for slide in slides] == [
        Grounding.MODEL_KNOWLEDGE,
        Grounding.PLACEHOLDER,
        Grounding.MODEL_KNOWLEDGE,
    ]
    assert diag.topic_count == 3
    assert diag.slides_generated == 3
    assert diag.degraded_slides == 1
    assert diag.failed_topics == ["Topic 2"]
    assert diag.research_calls == 0
    assert diag.research_used is False
    assert list(diag.per_topic_latency_ms) == ["Topic 1", "Topic 2", "Topic 3"]
    # The input-level warning comes first, then the per-topic failure in loop order.
    assert diag.warnings == [
        "Web research is disabled, so slides rely on the model's own knowledge.",
        "Topic 'Topic 2' failed and was replaced with a placeholder slide.",
    ]

    deck = Presentation(io.BytesIO(build_presentation(slides, deck_title=title)))
    texts = "\n".join(
        shape.text_frame.text for slide in deck.slides for shape in slide.shapes if shape.has_text_frame
    )
    assert "This topic could not be researched or drafted automatically." in texts


@pytest.mark.asyncio
async def test_truncation_warning_precedes_research_warning():
    responses = [llm_response(content_for("Topic 1")), llm_response(content_for("Topic 2"))]
    pipeline = build_pipeline(responses, max_topics=2)

    _, slides, diag = await pipeline.generate(
        "1. Topic 1\n2. Topic 2\n3. Topic 3\n4. Topic 4", depth=Depth.HIGH_LEVEL
    )

    assert len(slides) == 2
    assert diag.warnings[0] == (
        "Input contained 4 topics; only the first 2 were processed."
    )
    assert diag.warnings[1] == (
        "Web research is disabled, so slides rely on the model's own knowledge."
    )
