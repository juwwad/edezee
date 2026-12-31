"""A closed mobile drawer is not reachable by keyboard or screen reader.

On a phone the sidebar is a drawer that starts closed: the ``<aside>`` is
translated off-canvas with ``-translate-x-full``, which hides it visually but
leaves it in the tab order and in the accessibility tree. A keyboard user
tabbing from the header's "Toggle sidebar" button landed on an invisible "New
deck" button, and a screen reader announced a panel that was not on screen.
Issue #68 asks for a logical tab order.

The fix marks the drawer ``inert`` (and ``aria-hidden``) whenever it is closed
below the ``lg`` breakpoint, while leaving it interactive on a desktop where it
is part of the static layout. These tests read the real component source: they
fail if the drawer loses the guard, if the guard stops tracking the ``lg``
breakpoint, or if the first client render stops matching the server's.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
APP_SHELL = REPO_ROOT / "frontend" / "components" / "AppShell.tsx"

# The drawer is static (in the flow, always visible) only from `lg` up.
LG_MEDIA_QUERY = '(min-width: 1024px)'


def _source() -> str:
    return APP_SHELL.read_text(encoding="utf-8")


def _opening_tag(selector: str) -> str:
    """Return the source of the JSX opening tag that carries ``id="<selector>"``."""
    match = re.search(
        rf"<[A-Za-z]+(?P<attrs>[^<>]*?id=\"{selector}\"[^<>]*?)>",
        _source(),
        re.DOTALL,
    )
    assert match, f'no JSX element with id="{selector}" found in AppShell.tsx'
    return match.group(0)


def test_closed_drawer_is_inert() -> None:
    aside = _opening_tag("app-sidebar")
    assert re.search(r"\binert=\{", aside), (
        "the drawer must be `inert` so a closed drawer is out of the tab order"
    )


def test_closed_drawer_is_hidden_from_assistive_technology() -> None:
    aside = _opening_tag("app-sidebar")
    assert re.search(r"aria-hidden=\{", aside), (
        "a closed drawer must be aria-hidden so screen readers skip it"
    )


def test_both_guards_share_one_flag() -> None:
    """`inert` and `aria-hidden` must not drift apart."""
    aside = _opening_tag("app-sidebar")
    inert = re.search(r"\binert=\{([^}]+)\}", aside)
    hidden = re.search(r"aria-hidden=\{([^}]+)\}", aside)
    assert inert, "the drawer has no `inert` attribute"
    assert hidden, "the drawer has no `aria-hidden` attribute"
    assert inert.group(1).strip() == hidden.group(1).strip(), (
        "inert and aria-hidden must be bound to the same condition"
    )


def test_guard_only_applies_below_the_lg_breakpoint() -> None:
    """The drawer is part of the layout on a desktop, so it must stay usable."""
    aside = _opening_tag("app-sidebar")
    flag = re.search(r"\binert=\{([^}]+)\}", aside).group(1).strip()
    assert re.fullmatch(r"[A-Za-z_$][\w$]*", flag), (
        f"expected a named flag on the drawer, got {flag!r}"
    )

    source = _source()
    assignment = re.search(rf"const\s+{re.escape(flag)}\s*=\s*(?P<expr>[^;]+);", source)
    assert assignment, f"no `const {flag} = ...` in AppShell.tsx"
    expr = assignment.group("expr")

    assert "desktop" in expr, "the guard must depend on the responsive layout state"
    assert "drawerOpen" in expr, "the guard must lift while the drawer is open"
    assert re.search(r"desktop\s*===\s*false|!\s*desktop\b", expr), (
        "the guard must be off on a desktop and while the viewport is unresolved"
    )


def test_responsive_state_tracks_the_lg_breakpoint() -> None:
    source = _source()
    assert f'"{LG_MEDIA_QUERY}"' in source, (
        f"the drawer's layout state must come from {LG_MEDIA_QUERY}"
    )
    assert re.search(r"""addEventListener\(\s*["']change["']""", source), (
        "the media query needs a change listener, or rotating a phone leaves a stale guard"
    )
    assert re.search(r"""removeEventListener\(\s*["']change["']""", source), (
        "the media query listener must be removed on unmount"
    )


def test_breakpoints_agree_between_css_and_js() -> None:
    """`lg:` in the classes and the media query in JS must mean the same width."""
    aside = _opening_tag("app-sidebar")
    assert "lg:static" in aside, (
        "the drawer should be in the layout from the `lg` breakpoint; without it "
        "the JS guard and the CSS layout would disagree about the drawer's state"
    )
    theme = (REPO_ROOT / "frontend" / "app" / "globals.css").read_text(encoding="utf-8")
    assert "--breakpoint-lg" not in theme, (
        "AppShell hardcodes 1024px for `lg`; a theme override would silently "
        "move the CSS breakpoint away from the media query"
    )
    width = LG_MEDIA_QUERY.split(":")[1].strip().rstrip(")")
    assert width == "1024px"  # Tailwind's default `lg`


def test_first_render_matches_the_server() -> None:
    """The responsive state starts unknown so hydration cannot mismatch."""
    source = _source()
    match = re.search(r"const\s*\[\s*desktop\s*,\s*setDesktop\s*\]\s*=\s*useState<([^>]+)>\(\s*([^)]*)\)", source)
    assert match, "no `desktop` responsive state in AppShell.tsx"
    kind, initial = match.group(1).strip(), match.group(2).strip()
    assert "null" in kind, (
        f"the responsive state must allow `null` (unknown), not just {kind!r}"
    )
    assert initial == "null", (
        "the responsive state must start as `null` (unknown): a `false` or `true` "
        "initial value desynchronises the first client render from the server's"
    )
