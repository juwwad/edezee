"""Characterization tests for the extracted ``baseline`` helpers.

Pinned before splitting ``main`` to reduce its cognitive complexity (SonarCloud
``python:S3776``, ``evaluation/baseline.py``). The baseline report is a published
artefact, so the syllabus construction, the aggregate summary and the printed
table must survive the refactor unchanged. ``--arm`` and a live API key are
needed to reach these branches through ``main``, so they are exercised directly.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # evaluation/
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))

from baseline import (  # noqa: E402
    _build_syllabi,
    _print_report,
    _summarise,
    _topics_for,
)


def _row(overall, *, error=None, injection_leaked=False, schema_valid=True):
    return {
        "coverage": 1.0,
        "specificity": 1.0,
        "anchoring": 1.0,
        "notes": 1.0,
        "latency_ms": 100,
        "llm_calls": 3,
        "schema_valid": schema_valid,
        "overall": overall,
        "injection_leaked": injection_leaked,
        "error": error,
    }


def test_topics_for_truncates_to_size():
    assert _topics_for(2, ["a", "b", "c"]) == ["a", "b"]


def test_topics_for_pads_with_distinct_synthetic_topics():
    topics = _topics_for(5, ["a", "b"])
    assert topics[:2] == ["a", "b"]
    assert len(topics) == 5
    assert topics[2:] == [
        "Advanced subject area 1: methods and case studies",
        "Advanced subject area 2: methods and case studies",
        "Advanced subject area 3: methods and case studies",
    ]


def test_build_syllabi_numbers_topics_and_appends_injection_once():
    syllabi = _build_syllabi([3, 5], ["a", "b", "c", "d"], "INJECTED")
    assert len(syllabi) == 2

    short, long = (s.splitlines() for s in syllabi)
    # One injected topic is appended on top of each requested size.
    assert len(short) == 4
    assert len(long) == 6
    assert short[0] == "1. a"
    assert short[-1] == "4. INJECTED"
    assert long[-1] == "6. INJECTED"
    assert sum("INJECTED" in line for line in short) == 1


def test_summarise_averages_all_rows_and_excludes_failures_from_scored_mean():
    results = {
        "naive": [
            _row(1.0, injection_leaked=True),
            _row(0.0, error="boom"),
        ],
    }
    summary = _summarise(results)["naive"]

    assert summary["runs"] == 2
    assert summary["hard_failures"] == 1
    assert summary["injection_leaks"] == 1
    # mean_overall averages every row; the scored-only mean drops the failure.
    assert summary["mean_overall"] == 0.5
    assert summary["mean_overall_scored_only"] == 1.0
    assert summary["schema_valid_all"] is True


def test_summarise_reports_none_for_an_empty_arm():
    summary = _summarise({"edezee": []})["edezee"]

    assert summary["runs"] == 0
    assert summary["hard_failures"] == 0
    assert summary["injection_leaks"] == 0
    assert summary["schema_valid_all"] is None
    assert summary["mean_overall"] is None
    assert summary["mean_overall_scored_only"] is None


def test_summarise_flags_invalid_schema():
    summary = _summarise({"naive": [_row(1.0, schema_valid=False)]})["naive"]
    assert summary["schema_valid_all"] is False


def test_print_report_tolerates_missing_rows_and_names_output(capsys, tmp_path):
    results = {"naive": [_row(1.0)], "edezee": []}
    summary = _summarise(results)

    _print_report(summary, results, [3, 6], tmp_path / "baseline.json")

    out = capsys.readouterr().out
    assert "Baseline comparison" in out
    assert "Written to" in out
    # Size 6 has no recorded row: it prints n/a rather than raising.
    assert "n/a" in out
