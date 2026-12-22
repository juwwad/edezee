"""Regression tests for the sources slide when the listing is truncated.

The sources slide is the only place a deck names its sources. A research-grounded
slide that recorded no URL must always be called out, even when the source list
is long enough to be capped. Before the fix the no-URL note was appended to the
listing and therefore dropped by the cap, so a truncated deck silently lost the
one warning that explains a research slide with no source link.

These tests drive the real PPTX writer, not a mock.
"""

from __future__ import annotations

import io

from pptx import Presentation

from app.models import Grounding, Slide
from app.services.pptx_service import _MAX_SOURCES_LINES, build_presentation


def _sources_lines(slides: list[Slide]) -> list[str]:
    deck = Presentation(io.BytesIO(build_presentation(slides, deck_title="T")))
    text = [shape.text_frame.text for shape in deck.slides[-1].shapes if shape.has_text_frame][-1]
    return text.split("\n")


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


def test_truncated_listing_still_names_the_research_slide_without_a_url() -> None:
    # Four research slides with three sources each push the listing past the
    # 16-line slide budget; the fifth research slide recorded no URL.
    slides = [_slide(i, Grounding.RESEARCH, [f"https://e.com/{i}/{j}" for j in range(3)]) for i in range(1, 5)]
    slides.append(_slide(9, Grounding.RESEARCH, []))

    lines = _sources_lines(slides)
    joined = "\n".join(lines)

    assert "1 research-grounded slide recorded no source URL." in joined
    assert "more line" in joined  # the listing really was capped
    assert len(lines) <= _MAX_SOURCES_LINES


def test_two_research_slides_without_urls_are_counted_in_a_truncated_deck() -> None:
    slides = [_slide(i, Grounding.RESEARCH, [f"https://e.com/{i}/{j}" for j in range(3)]) for i in range(1, 5)]
    slides.append(_slide(9, Grounding.RESEARCH, []))
    slides.append(_slide(10, Grounding.RESEARCH, []))

    joined = "\n".join(_sources_lines(slides))

    assert "2 research-grounded slides recorded no source URL." in joined


def test_short_listing_still_names_the_research_slide_without_a_url() -> None:
    # Regression guard: the common, untruncated case must keep working.
    slides = [
        _slide(1, Grounding.RESEARCH, ["https://e.com/a"]),
        _slide(2, Grounding.RESEARCH, []),
    ]

    joined = "\n".join(_sources_lines(slides))

    assert "1 research-grounded slide recorded no source URL." in joined


def test_no_note_when_every_research_slide_has_a_url() -> None:
    slides = [
        _slide(1, Grounding.RESEARCH, ["https://e.com/a"]),
        _slide(2, Grounding.RESEARCH, ["https://e.com/b"]),
    ]

    joined = "\n".join(_sources_lines(slides))

    assert "recorded no source URL." not in joined
