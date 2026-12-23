"""Regression tests for misspelled design-token utilities in the components.

Tailwind generates a utility only when the token it names exists in the
``@theme`` block of ``app/globals.css``. A near miss such as
``bg-accent-surface0`` therefore emits no CSS rule at all: the element keeps its
default background and an accent-coloured bullet renders invisible. Nothing in
the build or the typecheck flags it, so these tests read the real component
sources and the real theme block.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
FRONTEND = REPO_ROOT / "frontend"
THEME_CSS = FRONTEND / "app" / "globals.css"

COLOR_PREFIXES = (
    "bg",
    "text",
    "border",
    "ring",
    "fill",
    "stroke",
    "from",
    "via",
    "to",
    "outline",
    "decoration",
    "divide",
    "placeholder",
)
RADIUS_PREFIX = "rounded"
SHADOW_PREFIX = "shadow"

# `dark:bg-surface` and `hover:ring-accent` style variants are stripped before
# the utility is read, so only the utility itself is checked.
_VARIANT = re.compile(r"^[a-z0-9-]+:")
_UTILITY = re.compile(r"^(?P<prefix>[a-z]+)-(?P<token>[a-z][a-z0-9-]*)$")


def _theme_tokens(css: str, kind: str) -> set[str]:
    return set(re.findall(rf"--{kind}-([a-z0-9-]+)\s*:", css))


def _component_files() -> list[Path]:
    return sorted(
        path
        for directory in (FRONTEND / "app", FRONTEND / "components")
        for path in directory.rglob("*.tsx")
    )


def _class_tokens(path: Path) -> list[tuple[int, str]]:
    """Every utility-looking hyphenated class name in a component, with its line."""
    found: list[tuple[int, str]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        for raw in re.findall(r"[\w:!-]+", line):
            word = raw.strip("!")
            while _VARIANT.match(word):
                word = _VARIANT.sub("", word, count=1)
            found.append((number, word))
    return found


def _undefined_tokens(path: Path, tokens: set[str], prefixes: tuple[str, ...]) -> list[str]:
    """Tokens that near-miss a defined token and prefix, i.e. look like a typo."""
    problems: list[str] = []
    for number, word in _class_tokens(path):
        match = _UTILITY.match(word)
        if not match or match["prefix"] not in prefixes:
            continue
        candidate = match["token"]
        if candidate in tokens:
            continue
        near = sorted(t for t in tokens if candidate.startswith(t) or t.startswith(candidate))
        if near:
            problems.append(
                f"{path.relative_to(REPO_ROOT)}:{number}: {word} names no token; did you mean "
                f"{match['prefix']}-{near[0]}?"
            )
    return problems


def test_every_colour_utility_names_a_theme_token() -> None:
    css = THEME_CSS.read_text(encoding="utf-8")
    tokens = _theme_tokens(css, "color")
    assert "accent-surface" in tokens, "theme block did not parse; expected --color-accent-surface"

    problems = [p for path in _component_files() for p in _undefined_tokens(path, tokens, COLOR_PREFIXES)]
    assert not problems, "misspelled colour tokens:\n" + "\n".join(problems)


def test_every_radius_and_shadow_utility_names_a_theme_token() -> None:
    css = THEME_CSS.read_text(encoding="utf-8")

    problems = [
        p
        for path in _component_files()
        for p in _undefined_tokens(path, _theme_tokens(css, "radius"), (RADIUS_PREFIX,))
    ]
    problems += [
        p
        for path in _component_files()
        for p in _undefined_tokens(path, _theme_tokens(css, "shadow"), (SHADOW_PREFIX,))
    ]
    assert not problems, "misspelled radius or shadow tokens:\n" + "\n".join(problems)
