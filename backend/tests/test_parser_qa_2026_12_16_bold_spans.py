"""Regression tests for multiple bold spans in a pasted syllabus.

QA run 2026-12-16, fixing issue #103. Kept in its own module so a daily run
never has to edit the shared `test_parser.py`.
"""

from __future__ import annotations

from app.services.parser import parse_topics


def test_two_bold_spans_lose_their_asterisks():
    # Issue #103: the greedy whole-line pattern matched from the first "**" to
    # the last, so "**Intro** and **Body**" came out as "Intro** and **Body"
    # and the slide title rendered with literal asterisks.
    assert parse_topics("**Intro** and **Body**") == ["Intro and Body"]
    assert parse_topics("**Bold** title with **two spans**") == [
        "Bold title with two spans"
    ]


def test_bold_span_starting_mid_line_is_unwrapped():
    assert parse_topics("C++ **templates** and **mixins**") == [
        "C++ templates and mixins"
    ]


def test_unpaired_asterisks_are_still_kept():
    # The fix must not start eating the "**kwargs" idiom: a delimiter glued to
    # a word character is not a delimiter.
    assert parse_topics("1. **kwargs unpacking") == ["**kwargs unpacking"]
    assert parse_topics("**kwargs") == ["**kwargs"]


def test_bold_span_beside_unpaired_asterisks_unwraps_only_the_span():
    assert parse_topics("**kwargs and **args**") == ["**kwargs and args"]


def test_no_asterisks_survive_in_a_two_span_topic():
    # The user-visible symptom: no literal "**" in any slide title.
    topics = parse_topics("**A** **B** **C**\n2. **Week 1**: Foundations")
    assert topics == ["A B C", "Week 1: Foundations"]
    assert not any("**" in topic for topic in topics)
