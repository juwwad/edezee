"""Regression tests for invisible zero-width characters in a pasted syllabus.

QA run 2026-12-18. Kept in its own module so a daily run never edits the shared
`test_parser.py`.

A syllabus pasted from a web page or document can carry zero-width spaces
(U+200B) or word joiners (U+2060). They are invisible but are not whitespace, so
they blocked the leading-enumerator match and let visually identical topics
survive de-duplication.
"""

from __future__ import annotations

from app.services.parser import parse_topics


def test_zero_width_space_after_enumerator_does_not_break_stripping():
    # "1.\u200b Mitosis": the invisible character sat between the dot and the
    # space, so the enumerator regex never matched and the topic kept both the
    # number and the hidden character.
    assert parse_topics("1.\u200b Mitosis") == ["Mitosis"]


def test_leading_zero_width_space_does_not_block_enumerator():
    assert parse_topics("\u200b1. Mitosis") == ["Mitosis"]


def test_zero_width_variants_dedupe_to_one_topic():
    # The two lines look identical; without stripping, the hidden character
    # made them distinct keys and the deck shipped the same slide twice.
    assert parse_topics("1. Mitosis\n2. Mit\u200bosis") == ["Mitosis"]


def test_word_joiner_is_removed():
    assert parse_topics("1. Mit\u2060osis") == ["Mitosis"]


def test_bom_is_still_removed():
    assert parse_topics("\ufeff1. Mitosis") == ["Mitosis"]


def test_zero_width_only_paste_is_rejected():
    assert parse_topics("\u200b\u2060\ufeff") == []


def test_zwj_and_zwnj_are_preserved():
    # U+200D joins emoji and U+200C is meaningful in several scripts, so they
    # must survive: only the genuinely content-free characters are stripped.
    emoji = parse_topics("\U0001f468\u200d\U0001f469\u200d\U0001f467 family")
    assert emoji[0].count("\u200d") == 2
    assert parse_topics("\u0645\u06cc\u200c\u062e\u0648\u0627\u0647\u0645") == [
        "\u0645\u06cc\u200c\u062e\u0648\u0627\u0647\u0645"
    ]
