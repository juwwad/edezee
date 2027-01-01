"""Regression tests for control characters reaching the deck as OOXML escapes.

XML 1.0 cannot carry most C0 control characters, so ``python-pptx`` writes each
one back as a literal ``_x0000_`` escape. A syllabus line that picked up a NUL
byte - pasted out of a broken PDF or a half-written Word export - produced a
deck whose slide title and every bullet read ``Photo_x0000_synthesis``. The
request still answered HTTP 200, so nothing told the user their deck was
corrupted.

These tests drive the real PPTX writer and the real API pipeline, not a mock.
"""

from __future__ import annotations

import io

import httpx
from fastapi.testclient import TestClient
from pptx import Presentation

from app.main import create_app
from app.models import Slide
from app.services.llm import LLMService
from app.services.pipeline import Pipeline
from app.services.pptx_service import build_presentation
from app.services.research import ResearchService
from tests.conftest import FakeLLMTransport, llm_response, make_settings

# Every C0 control character except tab, newline and carriage return, which are
# legal XML and separate lines rather than corrupt them.
_ILLEGAL = [chr(code) for code in range(0x00, 0x20) if code not in (0x09, 0x0A, 0x0D)]


def _slide(number: int, *, title: str, bullets: list[str], notes: str = "notes") -> Slide:
    return Slide(
        topic=title,
        slide_number=number,
        slide_title=title,
        bullet_points=bullets,
        speaker_notes=notes,
        grounding="model-knowledge",
    )


def _deck_text(deck_bytes: bytes) -> list[str]:
    deck = Presentation(io.BytesIO(deck_bytes))
    text: list[str] = []
    for slide in deck.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                text.append(shape.text_frame.text)
        if slide.has_notes_slide:
            text.append(slide.notes_slide.notes_text_frame.text)
    return text


def test_control_characters_never_reach_the_slide_text() -> None:
    deck = build_presentation(
        [
            _slide(
                1,
                title=f"Photo{_ILLEGAL[0]}synthesis",
                bullets=[f"Chlorophyll{_ILLEGAL[7]} captures light."],
                notes=f"Ask about the{_ILLEGAL[-1]} leaf.",
            )
        ],
        deck_title=f"Biology{_ILLEGAL[1]} basics",
    )
    joined = "\n".join(_deck_text(deck))

    assert "_x00" not in joined
    assert not [char for char in joined if char in _ILLEGAL]
    # The visible text survives the strip, only the control character is gone.
    assert "Photosynthesis" in joined
    assert "Biology basics" in joined


def test_printable_non_ascii_text_is_untouched() -> None:
    deck = build_presentation(
        [_slide(1, title="光合作用 😀", bullets=["Café crème — naïve"])],
        deck_title="Biología",
    )
    joined = "\n".join(_deck_text(deck))

    assert "光合作用 😀" in joined
    assert "Café crème — naïve" in joined


def test_generated_deck_with_a_nul_byte_in_the_syllabus_is_readable() -> None:
    settings = make_settings()
    responses = [
        llm_response(
            {
                "slide_title": "Photo\x00synthesis",
                "bullet_points": ["Chlorophyll\x07 absorbs light."],
                "speaker_notes": "Ask about the\x1b leaf.",
            }
        )
    ]
    llm = LLMService(settings, client=httpx.AsyncClient(transport=FakeLLMTransport(responses)))
    app = create_app(settings)
    app.state.pipeline = Pipeline(settings, llm=llm, research=ResearchService(settings))

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/generate",
            json={
                "syllabus_text": "1. Photo\x00synthesis\n2. Calvin cycle",
                "deck_title": "Bio\x00logy",
                "depth": "High-Level",
            },
        )

    assert response.status_code == 200
    joined = "\n".join(_deck_text(response.content))
    assert "_x00" not in joined
    assert not [char for char in joined if char in _ILLEGAL]
    assert "Photosynthesis" in joined
    assert "Chlorophyll absorbs light." in joined
    assert "Biology" in joined
