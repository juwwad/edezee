"""Characterization tests for ``baseline.score_deck``.

Pinned before extracting helpers to reduce cognitive complexity (SonarCloud
``python:S3776``). Every value and the order of ``notes_detail`` entries must
survive the refactor unchanged.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # evaluation/
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from baseline import score_deck  # noqa: E402


def test_full_marks_for_a_covering_specific_deck():
    slides = [
        {
            "slide_title": "Gradient descent",
            "bullet_points": [
                "Gradient descent minimises loss",
                "Learning rate controls step size",
                "Backpropagation computes gradients",
            ],
            "speaker_notes": "Walk through the update rule and why the learning rate matters for convergence.",
        },
        {
            "slide_title": "Regularisation",
            "bullet_points": [
                "L2 regularisation penalises weights",
                "Dropout reduces overfitting",
                "Cross-validation selects the penalty strength",
            ],
            "speaker_notes": "Contrast L2 penalty with dropout and explain when each is preferred.",
        },
    ]

    score = score_deck(slides, ["Gradient descent", "Regularisation"], 1000, 2)

    assert score.coverage == 1.0
    assert score.specificity == 1.0
    assert score.anchoring == 1.0
    assert score.notes == 1.0
    assert score.slides == 2
    assert score.topics == 2
    assert score.schema_valid is True
    assert score.overall == 1.0
    assert score.notes_detail == []


def test_partial_deck_records_coverage_filler_and_notes():
    slides = [
        {
            "slide_title": "Gradient descent",
            "bullet_points": ["This topic is important", "TBD", "Learning rate controls step size"],
            "speaker_notes": "Short.",
        },
    ]

    score = score_deck(slides, ["Gradient descent", "Regularisation"], 1000, 2)

    assert score.coverage == 0.5
    assert score.specificity == 0.3333
    assert score.anchoring == 1.0
    assert score.notes == 0.0
    assert score.schema_valid is True
    assert score.overall == 0.4917
    assert score.notes_detail == [
        "coverage: 1 slides for 2 topics",
        "generic filler: ['tbd', 'this topic']",
        "notes: 0/1 slides",
    ]


def test_schema_violation_and_vague_title_are_both_reported():
    slides = [
        {"slide_title": "   ", "bullet_points": ["a", "b", "c", "d", "e", "f"], "speaker_notes": ""},
    ]

    score = score_deck(slides, ["Loops"], 10, 1)

    assert score.coverage == 1.0
    assert score.specificity == 0.0
    assert score.anchoring == 0.0
    assert score.notes == 0.0
    assert score.schema_valid is False
    assert score.overall == 0.35
    assert score.notes_detail == [
        "slide 1: 6 bullets",
        "slide 1: empty title",
        "slides that only restate their title: ['   ']",
        "notes: 0/1 slides",
    ]
