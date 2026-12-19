"""Regression tests for the sources slide when a deck mixes provenance.

A research-grounded slide that recorded no URL must not read as "not
researched" just because another slide in the same deck did record one. The
all-empty case (issue #44) is covered as a guard so the fix cannot regress it.
These tests drive the real PPTX writer.
"""

from __future__ import annotations

import io

from pptx import Presentation

from app.models import Grounding, Slide
from app.services.pptx_service import build_presentation


def _sources_text(slides: list[Slide]) -> str:
    deck = Presentation(io.BytesIO(build_presentation(slides, deck_title="T")))
    return [shape.text_frame.text for shape in deck.slides[-1].shapes if shape.has_text_frame][-1]


def _slide(number: int, grounding: Grounding, sources: list[str]) -> Slide:
    return Slide(
        topic=f"Topic {number}",
        slide_number=number,
        slide_title=f"Slide {number}",
        bullet_points=["A point."],
        speaker_notes="n",
        grounding=grounding,
        sources=sources,
    )


def test_mixed_deck_notes_research_slide_without_url() -> None:
    text = _sources_text(
        [
            _slide(1, Grounding.RESEARCH, ["https://example.com/a"]),
            _slide(2, Grounding.RESEARCH, []),
        ]
    )
    assert "https://example.com/a" in text
    assert "1 research-grounded slide recorded no source URL." in text


def test_mixed_deck_pluralises_multiple_url_less_slides() -> None:
    text = _sources_text(
        [
            _slide(1, Grounding.RESEARCH, ["https://example.com/a"]),
            _slide(2, Grounding.RESEARCH, []),
            _slide(3, Grounding.RESEARCH, []),
        ]
    )
    assert "2 research-grounded slides recorded no source URL." in text


def test_all_research_without_urls_still_reports_research_was_used() -> None:
    text = _sources_text([_slide(1, Grounding.RESEARCH, [])])
    assert "Web research was used for this deck" in text
    assert "recorded no source URL." not in text


def test_model_knowledge_deck_reports_research_not_used() -> None:
    text = _sources_text(
        [
            _slide(1, Grounding.MODEL_KNOWLEDGE, []),
            _slide(2, Grounding.MODEL_KNOWLEDGE, []),
        ]
    )
    assert "Web research was not used for this deck." in text
    assert "recorded no source URL." not in text
