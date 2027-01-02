"""The result panel must show every source the API recorded for a slide.

`tavily_max_results` defaults to 4 and `ResearchService._normalise` keeps every
distinct result URL, so a research-grounded slide can carry four sources. The
review panel rendered only the first three with no "and N more" hint, so the
teacher deciding whether to trust a slide saw less provenance than the API
returned - a silent truncation, which `AGENTS.md` rules out.

These tests check the real research code path to establish how many sources can
arrive, then assert the component that renders them applies no cap below that.
"""

from __future__ import annotations

import re
from pathlib import Path

from app.config import Settings
from app.services.research import ResearchService

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULT_PANEL = REPO_ROOT / "frontend" / "components" / "ResultPanel.tsx"

# The JSX expression that renders a slide's source list, with an optional cap.
SOURCES_MAP = re.compile(
    r"slide\.sources(?:\.slice\(\s*0\s*,\s*(\d+)\s*\))?\s*\.map\("
)


def _backend_source_ceiling() -> int:
    """How many sources a slide can carry: the configured search result count."""
    return Settings().tavily_max_results


def test_research_returns_every_distinct_result_url() -> None:
    """Four results in means four sources out, not three."""
    ceiling = _backend_source_ceiling()
    results = [{"url": f"https://example.test/{index}", "content": "text"} for index in range(4)]
    bundle = ResearchService._normalise({"answer": "an answer", "results": results})

    assert bundle.ok is True
    assert len(bundle.sources) == 4, (
        f"the search result set ({ceiling} results) must reach the slide intact, "
        f"got {bundle.sources}"
    )


def test_result_panel_renders_the_slide_sources() -> None:
    source = RESULT_PANEL.read_text(encoding="utf-8")
    matches = SOURCES_MAP.findall(source)

    assert matches, "ResultPanel.tsx no longer maps over slide.sources"


def test_result_panel_does_not_silently_drop_sources() -> None:
    """A cap below what the API delivers hides provenance the user is shown nowhere else."""
    source = RESULT_PANEL.read_text(encoding="utf-8")
    caps = [match for match in SOURCES_MAP.findall(source)]
    applied = [int(cap) for cap in caps if cap]

    ceiling = _backend_source_ceiling()
    assert all(cap >= ceiling for cap in applied), (
        f"the result panel caps the source list at {applied} while a slide can carry "
        f"{ceiling} sources; show them all, or label the hidden count"
    )
