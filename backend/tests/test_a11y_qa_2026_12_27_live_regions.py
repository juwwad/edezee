"""Live regions around generation progress, cancellation and completion.

A screen reader learns about progress only through a live region, and it speaks
a region's whole text whenever any part of it changes. The progress panel used
to put ``aria-live`` on its outer ``<section>``, which also contained the
elapsed timer, so every one-second tick re-announced the heading, the message
and the stage list. The page also dropped its cancellation message: the abort
path set ``phase`` back to ``"idle"`` while the message was only rendered for
``phase === "error"``, so cancelling produced no feedback at all and completion
was never announced because the panel carrying the live region unmounted.

These tests read the real component sources and walk their JSX elements, so a
live region that swallows a ticking value, or a status message that no state
can reveal, fails here instead of in a screen reader.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FRONTEND = REPO_ROOT / "frontend"
PROGRESS_PANEL = FRONTEND / "components" / "ProgressPanel.tsx"
HOME_PAGE = FRONTEND / "app" / "page.tsx"

# `<output>` has an implicit `status` role, so it is a live region without any
# ARIA attribute (Sonar `S6819` prefers it over `role="status"`).
LIVE_REGION = re.compile(r'aria-live\s*=|\brole\s*=\s*"status"')
LIVE_TAGS = {"output"}
OPEN_TAG = re.compile(r"<([A-Za-z][\w.]*)(?=[\s/>])")


def _tag_end(source: str, start: int) -> int:
    """Index just past the ``>`` that closes the tag opening at ``start``.

    Quotes and JSX expression braces are tracked so a ``>`` inside ``{a > b}``,
    an arrow function or a string literal does not end the tag early.
    """
    depth = 0
    quote = ""
    for index in range(start, len(source)):
        character = source[index]
        if quote:
            if character == quote:
                quote = ""
        elif character in "\"'`":
            quote = character
        elif character == "{":
            depth += 1
        elif character == "}":
            depth -= 1
        elif character == ">" and depth == 0:
            return index + 1
    raise AssertionError(f"unterminated tag at offset {start}")


def _tag_inner(source: str, name: str, end: int) -> str:
    """Text between the opening tag that ends at ``end`` and its matching close."""
    close = re.compile(rf"</{re.escape(name)}\s*>")
    reopen = re.compile(rf"<{re.escape(name)}(?=[\s/>])")
    depth = 1
    position = end
    while True:
        next_close = close.search(source, position)
        next_open = reopen.search(source, position)
        if next_open and (next_close is None or next_open.start() < next_close.start()):
            tag_end = _tag_end(source, next_open.start())
            if source[tag_end - 2] == "/":
                position = tag_end
                continue
            depth += 1
            position = tag_end
        elif next_close is not None:
            depth -= 1
            if depth == 0:
                return source[end : next_close.start()]
            position = next_close.end()
        else:
            return ""


def _live_regions(path: Path) -> list[tuple[int, str, str]]:
    """Every live region: ``<output>`` or an explicit ``aria-live``/``role``.

    Returns ``(line, attributes, inner_text)`` tuples.
    """
    source = path.read_text(encoding="utf-8")
    regions: list[tuple[int, str, str]] = []
    for match in OPEN_TAG.finditer(source):
        end = _tag_end(source, match.start())
        name = match.group(1)
        attributes = source[match.start() + 1 + len(name) : end - 1]
        if name not in LIVE_TAGS and not LIVE_REGION.search(attributes):
            continue
        line = source.count("\n", 0, match.start()) + 1
        inner = "" if source[end - 2] == "/" else _tag_inner(source, name, end)
        regions.append((line, attributes, inner))
    return regions


def test_progress_live_region_does_not_contain_the_elapsed_timer() -> None:
    regions = _live_regions(PROGRESS_PANEL)
    assert regions, "ProgressPanel exposes no live region; progress would be silent"

    offenders = [
        f"{PROGRESS_PANEL.name}:{line}: live region contains the ticking timer"
        for line, _attributes, inner in regions
        if "elapsedSeconds" in inner
    ]
    assert not offenders, "\n".join(offenders)


def test_progress_live_region_announces_stage_and_topic_counts() -> None:
    regions = _live_regions(PROGRESS_PANEL)
    assert len(regions) == 1, (
        "expected exactly one live region in ProgressPanel, found "
        f"{len(regions)}; a second region double-announces every update"
    )
    _line, attributes, inner = regions[0]
    assert "aria-atomic" in attributes, (
        "the progress region must be atomic so the whole sentence is spoken once"
    )
    assert "statusText" in inner, (
        "the live region must render the composed status text (stage + counts)"
    )
    assert "topics processed" in PROGRESS_PANEL.read_text(encoding="utf-8"), (
        "the announcement must carry the processed-topic count"
    )


def test_cancelling_reaches_a_phase_that_renders_feedback() -> None:
    source = HOME_PAGE.read_text(encoding="utf-8")
    phase_union = re.search(r"type Phase = ([^;]+);", source)
    assert phase_union, "page.tsx no longer declares the Phase union"
    assert '"cancelled"' in phase_union.group(1), (
        "an abort must move the page to a phase of its own; reusing \"idle\" hides the message"
    )

    regions = _live_regions(HOME_PAGE)
    rendered = [inner for _line, _attributes, inner in regions if "Generation cancelled" in inner]
    assert rendered, "no live region renders the cancellation message"
    assert "phase === \"cancelled\"" in source, (
        "the cancellation notice must render from the cancelled phase"
    )


def test_completion_is_announced_from_a_region_that_stays_mounted() -> None:
    regions = _live_regions(HOME_PAGE)
    completion = [
        (line, attributes, inner)
        for line, attributes, inner in regions
        if "Deck ready" in inner
    ]
    assert completion, "no live region announces the finished deck"

    _line, attributes, inner = completion[0]
    assert "sr-only" in attributes, (
        "the completion region is heard, not seen; it must be visually hidden"
    )
    assert "run.diagnostics" in inner, (
        "the deck-ready text must be the region's content"
    )
    assert "run.diagnostics" not in attributes, (
        "the deck-ready text must be the region's changing content, not a condition on the "
        "region itself - a region inserted with its text is not announced reliably"
    )
