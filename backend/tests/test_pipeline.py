"""End-to-end pipeline tests using the real parser, validator, and PPTX writer.

Only the two outbound HTTP calls are stubbed. A topic that fails drafting must
still produce a placeholder slide, and the diagnostics must account for it.
"""

from __future__ import annotations

import io
import json

import httpx
import pytest
from pptx import Presentation

from app.models import Depth, Grounding, Slide
from app.services.llm import LLMService
from app.services.pipeline import Pipeline, PipelineError
from app.services.pptx_service import build_presentation
from app.services.research import ResearchService
from tests.conftest import FakeLLMTransport, llm_response, make_settings


def content_for(topic: str) -> dict:
    return {
        "slide_title": topic,
        "bullet_points": [f"{topic} point one", f"{topic} point two", f"{topic} point three"],
        "speaker_notes": f"Teaching notes for {topic}.",
    }


def build_pipeline(responses, research_transport=None, **overrides):
    settings = make_settings(**overrides)
    llm_client = httpx.AsyncClient(transport=FakeLLMTransport(responses))
    llm = LLMService(settings, client=llm_client)

    if research_transport is None:
        research = ResearchService(settings)
    else:
        research_client = httpx.AsyncClient(transport=research_transport)
        research = ResearchService(settings, client=research_client)

    return Pipeline(settings, llm=llm, research=research)


@pytest.mark.asyncio
async def test_happy_path_three_topics():
    responses = [llm_response(content_for(f"Topic {i}")) for i in range(1, 4)]
    pipeline = build_pipeline(responses)
    title, slides, diag = await pipeline.generate(
        "1. Topic 1\n2. Topic 2\n3. Topic 3", depth=Depth.HIGH_LEVEL
    )
    assert title == "Course Presentation"
    assert len(slides) == 3
    assert diag.slides_generated == 3
    assert diag.degraded_slides == 0
    assert diag.llm_calls == 3
    assert [s.slide_title for s in slides] == ["Topic 1", "Topic 2", "Topic 3"]


@pytest.mark.asyncio
async def test_whitespace_only_deck_title_falls_back_to_the_default():
    """A title of spaces is an empty title, not a blank title slide."""

    pipeline = build_pipeline([llm_response(content_for("Topic 1"))])
    title, _, _ = await pipeline.generate(
        "1. Topic 1", depth=Depth.HIGH_LEVEL, deck_title="   "
    )
    assert title == "Course Presentation"


@pytest.mark.asyncio
async def test_blank_model_title_falls_back_to_the_topic():
    """A whitespace-only `slide_title` must not ship a blank-titled slide.

    `SlideContent` strips the title, so "   " validates as an empty string. The
    content slide then had an empty title box, the topic name disappeared from
    the deck, and diagnostics still reported zero degraded slides.
    """

    blank = {
        "slide_title": "   ",
        "bullet_points": ["Chlorophyll absorbs light energy.", "The Calvin cycle fixes carbon."],
        "speaker_notes": "Ask what plants need from sunlight before naming the two stages.",
    }
    pipeline = build_pipeline([llm_response(blank)])
    _, slides, diag = await pipeline.generate("1. Photosynthesis", depth=Depth.HIGH_LEVEL)

    assert slides[0].slide_title == "Photosynthesis"
    assert slides[0].degraded is False
    assert diag.degraded_slides == 0

    deck = Presentation(io.BytesIO(build_presentation(slides, deck_title="Deck")))
    content_slide = deck.slides[1]
    assert content_slide.shapes[0].text_frame.text.strip() == "Photosynthesis"


@pytest.mark.asyncio
async def test_empty_input_raises_pipeline_error():
    pipeline = build_pipeline([llm_response(content_for("x"))])
    with pytest.raises(PipelineError):
        await pipeline.generate("   \n  ", depth=Depth.HIGH_LEVEL)


@pytest.mark.asyncio
async def test_one_failing_topic_degrades_to_placeholder():
    responses = [
        llm_response(content_for("Topic 1")),
        httpx.Response(500, text="upstream down"),
        llm_response(content_for("Topic 3")),
    ]
    pipeline = build_pipeline(responses, max_topic_attempts=1)
    _, slides, diag = await pipeline.generate(
        "1. Topic 1\n2. Topic 2\n3. Topic 3", depth=Depth.HIGH_LEVEL
    )
    assert len(slides) == 3
    assert diag.degraded_slides == 1
    assert diag.failed_topics == ["Topic 2"]
    assert slides[1].degraded is True
    assert slides[1].grounding is Grounding.PLACEHOLDER
    assert slides[0].degraded is False
    assert slides[2].degraded is False


@pytest.mark.asyncio
async def test_non_json_provider_response_degrades_to_placeholder():
    # A 200 response with a non-JSON body (a gateway HTML error page) must
    # degrade the topic, not abort the run. "A deck always finishes" applies to
    # every provider failure, not just HTTP error codes.
    responses = [
        llm_response(content_for("Topic 1")),
        httpx.Response(200, text="<html>502 Bad Gateway</html>"),
        llm_response(content_for("Topic 3")),
    ]
    pipeline = build_pipeline(responses, max_topic_attempts=1)
    _, slides, diag = await pipeline.generate(
        "1. Topic 1\n2. Topic 2\n3. Topic 3", depth=Depth.HIGH_LEVEL
    )
    assert len(slides) == 3
    assert diag.degraded_slides == 1
    assert slides[1].grounding is Grounding.PLACEHOLDER


@pytest.mark.asyncio
async def test_research_grounding_is_recorded():
    class SearchTransport(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request):
            return httpx.Response(
                200,
                json={
                    "answer": "A grounded fact.",
                    "results": [{"content": "More detail.", "url": "https://example.org/a"}],
                },
                request=request,
            )

    responses = [llm_response(content_for("Topic 1"))]
    pipeline = build_pipeline(responses, research_transport=SearchTransport(), tavily_api_key="tk")
    _, slides, diag = await pipeline.generate("1. Topic 1", depth=Depth.HIGH_LEVEL)
    assert diag.research_used is True
    assert slides[0].grounding is Grounding.RESEARCH
    assert slides[0].sources == ["https://example.org/a"]


@pytest.mark.asyncio
async def test_research_failure_degrades_but_still_generates():
    class FailingSearch(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request):
            return httpx.Response(429, text="rate limited", request=request)

    responses = [llm_response(content_for("Topic 1"))]
    pipeline = build_pipeline(responses, research_transport=FailingSearch(), tavily_api_key="tk")
    _, slides, diag = await pipeline.generate("1. Topic 1", depth=Depth.HIGH_LEVEL)
    assert len(slides) == 1
    assert slides[0].grounding is Grounding.MODEL_KNOWLEDGE
    assert diag.research_used is False
    assert any("Web research is disabled" in w or "research" in w.lower() for w in diag.warnings)


@pytest.mark.asyncio
async def test_progress_callback_receives_all_stages():
    responses = [llm_response(content_for("Topic 1")), llm_response(content_for("Topic 2"))]
    pipeline = build_pipeline(responses)
    events: list[tuple[str, int, int]] = []

    async def on_progress(stage, message, completed, total):
        events.append((stage, completed, total))

    await pipeline.generate("1. Topic 1\n2. Topic 2", depth=Depth.HIGH_LEVEL, on_progress=on_progress)
    stages = [e[0] for e in events]
    assert "parsing" in stages
    assert "researching" in stages
    assert "drafting" in stages
    assert stages[-1] == "compiling"


@pytest.mark.asyncio
async def test_topic_cap_truncates_and_warns():
    responses = [llm_response(content_for(f"T{i}")) for i in range(1, 6)]
    pipeline = build_pipeline(responses, max_topics=3)
    _, slides, diag = await pipeline.generate(
        "\n".join(f"{i}. T{i}" for i in range(1, 6)), depth=Depth.HIGH_LEVEL
    )
    assert len(slides) == 3
    assert any("only the first 3" in w for w in diag.warnings)


@pytest.mark.asyncio
async def test_unconfigured_llm_raises_clear_error():
    pipeline = build_pipeline([llm_response(content_for("x"))], openrouter_api_key="")
    with pytest.raises(PipelineError) as exc:
        await pipeline.generate("1. Topic 1", depth=Depth.HIGH_LEVEL)
    assert "OPENROUTER_API_KEY" in str(exc.value)


@pytest.mark.asyncio
async def test_generated_deck_is_valid_pptx():
    responses = [llm_response(content_for(f"Topic {i}")) for i in range(1, 4)]
    pipeline = build_pipeline(responses)
    title, slides, _ = await pipeline.generate(
        "1. Topic 1\n2. Topic 2\n3. Topic 3", depth=Depth.IN_DEPTH
    )
    deck = build_presentation(slides, deck_title=title)

    from pptx import Presentation
    from io import BytesIO

    assert deck[:2] == b"PK"
    prs = Presentation(BytesIO(deck))
    # Title slide + 3 content slides + sources slide.
    assert len(prs.slides.__iter__.__self__._sldIdLst) == 5
    texts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                texts.append(shape.text_frame.text)
    joined = "\n".join(texts)
    assert "Topic 1" in joined
    assert "Sources & Method" in joined


@pytest.mark.asyncio
async def test_sources_slide_always_keeps_the_review_disclaimer():
    """A web-researched deck must carry the review warning, however many sources.

    The sources slide caps its body at a fixed number of lines. The disclaimer
    used to be appended before that cap, so once the source listing was long
    enough -- four or more web-researched topics -- the cap cut the warning off
    the slide. It is the one line the deck must always show, so it is now kept
    outside the cap.
    """
    from io import BytesIO

    from pptx import Presentation

    slides = [
        Slide(
            topic=f"Topic {i}",
            slide_number=i,
            slide_title=f"Topic {i}",
            bullet_points=["A point."],
            grounding=Grounding.RESEARCH,
            sources=[f"https://example.org/{i}/a", f"https://example.org/{i}/b"],
        )
        for i in range(1, 8)
    ]
    prs = Presentation(BytesIO(build_presentation(slides, deck_title="T")))
    sources_body = [
        shape.text_frame.text for shape in prs.slides[-1].shapes if shape.has_text_frame
    ][-1]
    assert "Review before teaching" in sources_body


def _sources_body(slides: list[Slide]) -> str:
    from io import BytesIO

    from pptx import Presentation

    prs = Presentation(BytesIO(build_presentation(slides, deck_title="T")))
    return [
        shape.text_frame.text for shape in prs.slides[-1].shapes if shape.has_text_frame
    ][-1]


def _researched_slides(count: int) -> list[Slide]:
    return [
        Slide(
            topic=f"Topic {i}",
            slide_number=i,
            slide_title=f"Topic {i}",
            bullet_points=["A point."],
            grounding=Grounding.RESEARCH,
            sources=[f"https://example.org/{i}/a", f"https://example.org/{i}/b"],
        )
        for i in range(1, count + 1)
    ]


def test_sources_slide_counts_the_lines_it_had_to_drop():
    """A capped listing must say how much it left out.

    The sources slide is the only place a deck names its sources, so a listing
    cut to fit the slide silently reads as "these topics had no sources". Seven
    researched topics overflow the cap; the slide must state how many lines it
    omitted.
    """

    body = _sources_body(_researched_slides(7))
    assert "Topic 7" not in body
    assert "8 more lines not shown" in body
    assert "Review before teaching" in body


def test_sources_slide_does_not_claim_omission_when_nothing_was_dropped():
    body = _sources_body(_researched_slides(1))
    assert "not shown" not in body
    assert "Review before teaching" in body


def _slide_with_grounding(grounding: Grounding, sources: list[str] | None = None) -> Slide:
    return Slide(
        topic="Photosynthesis",
        slide_number=1,
        slide_title="Photosynthesis",
        bullet_points=["A point."],
        grounding=grounding,
        sources=sources or [],
    )


def test_sources_slide_reports_research_when_no_urls_were_recorded():
    """Research with no result links is still research.

    The search provider can return an answer with snippets but no result URLs,
    so the slide is tagged `research` while `sources` is empty. The sources
    slide used to read only the URL list and claim research was not used.
    """

    body = _sources_body([_slide_with_grounding(Grounding.RESEARCH)])
    assert "Web research was not used" not in body
    assert "no source URLs were recorded" in body
    assert "Review before teaching" in body


def test_sources_slide_says_research_was_not_used_when_no_slide_was_researched():
    body = _sources_body([_slide_with_grounding(Grounding.MODEL_KNOWLEDGE)])
    assert "Web research was not used for this deck." in body
    assert "Review before teaching" in body
