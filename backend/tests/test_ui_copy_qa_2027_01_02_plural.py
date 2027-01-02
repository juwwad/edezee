"""The result summary must say "1 slide", not "1 slides".

`/api/v1/generate` reports `slides_generated: 1` for a one-topic syllabus (one
content slide; the title and sources slides are not counted), and the result
panel printed that count next to a hardcoded plural. The review banner had the
same fault in its verb: "1 slide could not be generated and need review".

These tests run the real `countLabel` module through Node's type stripping, so
the assertion is on the string the component renders, not on its source text.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
TEXT_MODULE = REPO_ROOT / "frontend" / "lib" / "text.ts"


def _run_count_label(counts: list[int]) -> list[str]:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed; the frontend copy test needs it")
    script = (
        f'import {{ countLabel }} from {json.dumps(TEXT_MODULE.as_uri())};\n'
        f"console.log(JSON.stringify({counts}.map((n) => countLabel(n, 'slide'))));\n"
    )
    completed = subprocess.run(
        [node, "--experimental-strip-types", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert completed.returncode == 0, completed.stderr
    return json.loads(completed.stdout)


def test_one_slide_is_singular() -> None:
    assert _run_count_label([1]) == ["1 slide"]


def test_several_slides_are_plural() -> None:
    assert _run_count_label([0, 2, 40]) == ["0 slides", "2 slides", "40 slides"]


def test_result_panel_uses_the_shared_label_for_both_counts() -> None:
    """Both counts in the panel - generated and needing review - come from it."""
    source = (REPO_ROOT / "frontend" / "components" / "ResultPanel.tsx").read_text(encoding="utf-8")

    assert source.count("countLabel(") == 2, (
        "the panel should import countLabel and use it for the generated count and the "
        "review count, with no hardcoded plural left behind"
    )
    assert "slides ·" not in source, "the summary still hardcodes the plural 'slides'"
    assert "and need review" not in source, "the review banner still says 'need' for one slide"
