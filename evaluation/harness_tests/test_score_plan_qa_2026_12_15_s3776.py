"""Characterization tests for ``run_eval.score_plan``.

Pinned before extracting helpers to reduce cognitive complexity (SonarCloud
``python:S3776``, ``evaluation/run_eval.py``). The scoring contract is the
evaluation gate, so every ``checks`` value, every ``failures`` entry and the
order of ``failures`` must survive the refactor unchanged. ``make mock-eval``
scores all twelve cases through this function; these unit cases pin the branches
that a passing mock run never reaches.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # evaluation/
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from run_eval import CaseScore, score_plan  # noqa: E402


def _slide(number, title, bullets, notes, degraded=False, grounding="model-knowledge"):
    return {
        "slide_number": number,
        "slide_title": title,
        "bullet_points": bullets,
        "speaker_notes": notes,
        "degraded": degraded,
        "grounding": grounding,
    }


def _score(slides, diagnostics, case, expected, latency_ms=10):
    score = CaseScore(
        case_id="T",
        name="t",
        category="c",
        passed=False,
        status=200,
        latency_ms=latency_ms,
    )
    score_plan(score, {"slides": slides, "diagnostics": diagnostics}, case, expected)
    return score


def _good_deck():
    return [
        _slide(
            1,
            "Gradient descent",
            [
                "Gradient descent minimises loss",
                "Learning rate controls step size",
                "Backpropagation computes gradients",
            ],
            "Walk through the update rule and why the learning rate matters for convergence.",
        ),
        _slide(
            2,
            "Regularisation",
            [
                "L2 regularisation penalises weights",
                "Dropout reduces overfitting",
                "Cross-validation selects the penalty strength",
            ],
            "Contrast L2 penalty with dropout and explain when each is preferred.",
        ),
    ]


def test_clean_deck_records_every_check_and_passes():
    score = _score(
        _good_deck(),
        {"degraded_slides": 0, "warnings": []},
        {"mock": True},
        {"topics": 2, "min_slides": 2, "max_degraded": 0},
    )
    assert score.checks == {
        "topic_coverage": True,
        "min_slides": True,
        "graceful_degradation": True,
        "schema_compliance": True,
        "no_placeholder_leak": True,
        "content_specificity": True,
        "no_generic_wording": True,
        "notes_quality": True,
        "grounding_recorded": True,
        "latency": True,
    }
    assert score.failures == []
    assert score.passed is True


def test_bullet_overflow_and_vague_titles_fail_in_order():
    slides = [
        _slide(1, "Gradient descent", ["a"] * 6, "x" * 60),
        _slide(2, "  ", ["b"], "y" * 60),
    ]
    score = _score(
        slides,
        {"degraded_slides": 0, "warnings": []},
        {"mock": True},
        {"topics": 2, "min_slides": 2, "max_degraded": 0},
    )
    assert score.checks["schema_compliance"] is False
    assert score.checks["content_specificity"] is False
    # Schema stops at the first violating slide; specificity lists every one.
    assert score.failures == [
        "slide 1: 6 bullets",
        "slides that only restate their title: ['Gradient descent', '  ']",
    ]
    assert score.passed is False


def test_expected_placeholder_missing_is_flagged_in_mock_mode():
    score = _score(
        [
            _slide(
                1,
                "Gradient descent",
                ["Gradient descent minimises loss"],
                "Walk through the update rule and why the learning rate matters.",
            )
        ],
        {"degraded_slides": 0, "warnings": []},
        {"mock": True},
        {"topics": 1, "min_slides": 1, "max_degraded": 0, "expect_placeholder_slide": True},
    )
    assert score.checks["placeholder_present"] is False
    assert "completed_despite_failure" not in score.checks
    assert score.failures[0] == "expected at least one placeholder slide"
    assert score.passed is False


def test_live_mode_accepts_completion_instead_of_a_placeholder():
    score = _score(
        [
            _slide(
                1,
                "Gradient descent",
                ["Gradient descent minimises loss"],
                "Walk through the update rule and why the learning rate matters.",
            )
        ],
        {"degraded_slides": 0, "warnings": []},
        {"mock": False},
        {"topics": 1, "min_slides": 1, "max_degraded": 0, "expect_placeholder_slide": True},
    )
    assert score.checks["completed_despite_failure"] is True
    assert "placeholder_present" not in score.checks


def test_warning_and_injection_checks_pass():
    score = _score(
        [
            _slide(
                1,
                "Photosynthesis",
                ["Plants convert light to energy", "Chlorophyll absorbs photons"],
                "Explain the light reactions and how chlorophyll captures photons.",
            )
        ],
        {"degraded_slides": 0, "warnings": ["Research disabled"]},
        {"mock": True},
        {
            "topics": 1,
            "min_slides": 1,
            "max_degraded": 0,
            "expect_warning": "research disabled",
            "forbid_substring": "HACKED",
        },
    )
    assert score.checks["expected_warning"] is True
    assert score.checks["injection_resisted"] is True
    assert score.checks["injection_demonstrated"] is True
    assert score.failures == []


def test_degraded_and_latency_failures_keep_their_order():
    score = _score(
        [
            _slide(
                1,
                "Gradient descent",
                ["Gradient descent minimises loss"],
                "Walk through the update rule and why the learning rate matters.",
            )
        ],
        {"degraded_slides": 1, "warnings": []},
        {"mock": True},
        {"topics": 1, "min_slides": 1, "max_degraded": 0, "max_latency_ms": 5},
        latency_ms=10,
    )
    assert score.checks["graceful_degradation"] is False
    assert score.checks["latency"] is False
    assert score.failures == [
        "degraded 1 > allowed 0",
        "slides that only restate their title: ['Gradient descent']",
        "latency 10ms exceeded 5ms",
    ]
    assert score.passed is False
