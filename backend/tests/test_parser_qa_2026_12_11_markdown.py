"""Regression tests for Markdown decoration in pasted syllabi.

QA run 2026-12-11. Kept in its own module so a daily run never has to edit the
shared `test_parser.py` and conflict with another branch doing the same.
"""

from __future__ import annotations

from app.services.parser import parse_topics


def test_markdown_heading_parses_like_plain_text():
    # A syllabus pasted from Markdown must parse the same as the same syllabus
    # in plain text: "## Week 1: Foundations" reached the deck as a slide title
    # with the hashes still in it.
    markdown = "## Week 1: Foundations\n- What is RAG?\n- Chunking strategies"
    plain = "Week 1: Foundations\n- What is RAG?\n- Chunking strategies"
    assert parse_topics(markdown) == parse_topics(plain)
    assert parse_topics(markdown) == ["Foundations", "What is RAG?", "Chunking strategies"]


def test_markdown_bold_is_unwrapped():
    assert parse_topics("**Chunking strategies**") == ["Chunking strategies"]
    assert parse_topics("1. **Chunking strategies**") == ["Chunking strategies"]


def test_keeps_hash_and_unbalanced_asterisks_inside_topic():
    # "C#" and "**kwargs" are part of the topic; only heading markers and a
    # balanced bold pair are decoration.
    assert parse_topics("1. C# basics") == ["C# basics"]
    assert parse_topics("1. **kwargs unpacking") == ["**kwargs unpacking"]
