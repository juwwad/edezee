"""Every grounding badge on a slide explains what it means.

The result panel showed a bare badge ("Web-researched", "Model knowledge",
"Needs review") with no explanation, so a first-time teacher could not tell how
far to trust a slide, and a screen reader heard one word with no context. Issue
#66 asks for tooltips on the three grounding badges.

A hover-only ``title`` would leave keyboard and touch users behind, so the
component ships a visible legend as well. These tests read the real component
source and fail if a grounding value loses its meaning, if the legend stops
rendering it, or if the badge loses its ``title``.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULT_PANEL = REPO_ROOT / "frontend" / "components" / "ResultPanel.tsx"

GROUNDING_VALUES = {"research", "model-knowledge", "placeholder"}

_BLOCK = re.compile(
    r"const\s+GROUNDING_HELP\s*:\s*Record<[^>]*>\s*=\s*\{(?P<body>.*?)\n\};",
    re.DOTALL,
)
_ENTRY = re.compile(r'^\s*"?([\w-]+)"?\s*:\s*"(?P<text>[^"]+)"\s*,\s*$', re.MULTILINE)


def _source() -> str:
    return RESULT_PANEL.read_text(encoding="utf-8")


def _help_entries() -> dict[str, str]:
    match = _BLOCK.search(_source())
    assert match, "GROUNDING_HELP block not found in ResultPanel.tsx"
    return {key: text for key, text in _ENTRY.findall(match.group("body"))}


def test_every_grounding_value_has_a_meaning() -> None:
    entries = _help_entries()
    assert set(entries) == GROUNDING_VALUES, (
        "GROUNDING_HELP must define every grounding value; "
        f"missing {GROUNDING_VALUES - set(entries)}, extra {set(entries) - GROUNDING_VALUES}"
    )
    for key, text in entries.items():
        assert len(text.strip()) >= 20, f"{key} help is too short to explain the badge: {text!r}"


def test_grounding_help_texts_are_distinct() -> None:
    entries = _help_entries()
    assert len(set(entries.values())) == len(entries), "two grounding badges share the same help text"


def test_badge_and_legend_wire_every_grounding_value() -> None:
    source = _source()

    # The per-slide badge exposes the meaning to pointer users.
    assert "title={GROUNDING_HELP[slide.grounding]}" in source, (
        "each slide badge must carry its grounding help as a title tooltip"
    )

    # The legend renders the same help visibly, so keyboard/touch users get it
    # too, and it must not be hidden from assistive tech.
    legend = re.search(
        r"<ul\b[^>]*aria-label=\"What the slide badges mean\"(?P<attrs>[^>]*)>(?P<body>.*?)</ul>",
        source,
        re.DOTALL,
    )
    assert legend, "expected a visible legend <ul aria-label=\"What the slide badges mean\">"
    assert "aria-hidden" not in legend.group("attrs"), "the grounding legend must not be aria-hidden"

    body = legend.group("body")
    assert "GROUNDING_ORDER.map" in body, "the legend must iterate GROUNDING_ORDER"
    assert "GROUNDING_HELP[grounding]" in body, "the legend must render each grounding's help text"
    assert "GROUNDING_LABEL[grounding]" in body, "the legend must render each grounding's label"

    order_block = re.search(
        r"const\s+GROUNDING_ORDER\s*:[^=]*=\s*\[(?P<body>[^\]]*)\]", source
    )
    assert order_block, "GROUNDING_ORDER not found"
    ordered = {value.strip().strip('"') for value in order_block.group("body").split(",") if value.strip()}
    assert ordered == GROUNDING_VALUES, f"GROUNDING_ORDER must list every grounding value, got {ordered}"
