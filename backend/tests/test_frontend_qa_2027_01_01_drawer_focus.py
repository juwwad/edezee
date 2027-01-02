"""The mobile drawer owns focus while it is open.

The phone sidebar is an overlay: it slides over the header button that opened
it. Before this change the focus stayed on that covered button, so a keyboard
user pressed "Toggle sidebar" and then had no visible focus at all (WCAG 2.4.7),
and Tab from there walked the page *behind* the drawer. Issue #68 asks for a
logical tab order and no traps.

The fix gives the drawer two behaviours below the ``lg`` breakpoint:

* when it opens, focus moves to its first enabled control;
* when it closes, focus returns to the header toggle that opened it;
* while it is open the page behind it is ``inert`` and ``aria-hidden``.

A drawer that covers its own trigger also needs its own visible way out, so it
carries a "Close sidebar" button that is hidden on a desktop. These tests read
the real component source: they fail if the focus move, the focus restore, the
background guard or the close control disappears or stops tracking a phone.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
APP_SHELL = REPO_ROOT / "frontend" / "components" / "AppShell.tsx"

LG_MEDIA_QUERY = "(min-width: 1024px)"


def _source() -> str:
    return APP_SHELL.read_text(encoding="utf-8")


def _jsx() -> str:
    """Source with arrow functions flattened, so `=>` cannot terminate a tag."""
    return _source().replace("=>", "→")


def _opening_tag(selector: str) -> str:
    """Return the source of the JSX opening tag that carries ``id="<selector>"``."""
    match = re.search(
        rf"<[A-Za-z]+(?P<attrs>[^<>]*?id=\"{selector}\"[^<>]*?)>",
        _jsx(),
        re.DOTALL,
    )
    assert match, f'no JSX element with id="{selector}" found in AppShell.tsx'
    return match.group(0)


def _focus_effect() -> str:
    """Return the body of the effect that calls ``.focus()`` on the drawer."""
    for match in re.finditer(r"useEffect\(\(\)\s*=>\s*\{(?P<body>.*?)\n  \}, \[(?P<deps>[^\]]*)\]\);", _source(), re.DOTALL):
        if ".focus()" in match.group("body"):
            return match.group(0)
    raise AssertionError("AppShell.tsx has no effect that moves focus")


def test_the_drawer_is_addressable_from_code() -> None:
    aside = _opening_tag("app-sidebar")
    assert re.search(r"\bref=\{", aside), (
        "the drawer needs a ref, otherwise focus cannot be moved into it"
    )


def test_opening_the_drawer_moves_focus_inside_it() -> None:
    effect = _focus_effect()
    body = effect.split("}, [")[0]
    assert re.search(r"querySelector<[^>]*>\(|querySelector\(", body), (
        "the drawer must find its first control to focus"
    )
    assert ":not([disabled])" in body, (
        'the "New deck" button is disabled during a generation; focusing a '
        "disabled control leaves focus on the covered header button again"
    )
    assert re.search(r"\.focus\(\)", body), "the effect never calls .focus()"


def test_closing_the_drawer_returns_focus_to_the_toggle() -> None:
    source = _jsx()
    toggle = re.search(
        r"<button(?P<attrs>[^<>]*?aria-label=\"Toggle sidebar\"[^<>]*?)>", source, re.DOTALL
    )
    assert toggle, "the header toggle button is gone"
    assert "ref={" in toggle.group("attrs"), (
        "the toggle needs a ref so a closed drawer can hand focus back to it"
    )
    consumer = re.search(
        r"(?P<name>[A-Za-z_$][\w$]*)\.current\?\.focus\(\)", _focus_effect()
    )
    assert consumer, "the focus effect never restores focus"
    ref_name = consumer.group("name")
    assert re.search(rf"const\s+{re.escape(ref_name)}\s*=", source), (
        f"{ref_name} is used but never declared"
    )
    toggle_ref = re.search(r"ref=\{([A-Za-z_$][\w$]*)\}", toggle.group("attrs")).group(1)
    assert toggle_ref == ref_name, (
        "focus must return to the header toggle, not to some other element"
    )


def test_the_page_behind_an_open_drawer_is_inert() -> None:
    """Tab and a screen reader must not reach the covered page."""
    source = _source()
    flag_match = re.search(r"const\s+pageBehindInert\s*=\s*(?P<expr>[^;]+);", source)
    assert flag_match, "no `pageBehindInert` flag in AppShell.tsx"
    expr = flag_match.group("expr")
    assert re.search(r"desktop\s*===\s*false|!\s*desktop\b", expr), (
        "the guard must be off on a desktop, where the sidebar is page furniture"
    )
    assert "drawerOpen" in expr, "the guard must follow the drawer state"

    host = re.search(
        r"<div\s+inert=\{pageBehindInert\}\s+aria-hidden=\{pageBehindInert\}", source
    )
    assert host, (
        "the header and main pane must be `inert` and `aria-hidden` while the "
        "drawer covers them"
    )
    main_index = source.index('id="main"')
    assert source.index(host.group(0)) < main_index, (
        "the guard must wrap the main pane, not sit next to it"
    )


def test_the_drawer_has_its_own_way_out() -> None:
    aside = _opening_tag("app-sidebar")
    jsx = _jsx()
    close = re.search(r'<button[^<>]*?aria-label="Close sidebar"[^<>]*?>', jsx, re.DOTALL)
    assert close, (
        "with the page behind inert and the header toggle covered, the drawer "
        "needs a visible close control"
    )
    aside_start = jsx.index(aside)
    aside_end = jsx.index("</aside>", aside_start)
    assert aside_start < jsx.index(close.group(0)) < aside_end, (
        "the close control belongs inside the drawer"
    )
    assert re.search(r"lg:hidden", close.group(0)), (
        "the close control is a drawer affordance; the static desktop sidebar "
        "must not show it"
    )
    assert re.search(r"\bset[A-Z][A-Za-z]*\(false\)", close.group(0)), (
        "the close control must actually close the drawer"
    )


def test_focus_is_not_stolen_before_the_viewport_is_known() -> None:
    """The responsive state starts `null`; the effect must wait for it."""
    effect = _focus_effect()
    assert re.search(r"if\s*\(\s*desktop\s*===\s*null\s*\)\s*return", effect), (
        "moving focus before the media query resolves would fire on a desktop "
        "page load and on the server-rendered markup"
    )
    assert re.search(r"\[[^\]]*desktop", effect), (
        "the effect must re-run when the breakpoint changes"
    )
    assert LG_MEDIA_QUERY in _source(), (
        f"the responsive state must come from {LG_MEDIA_QUERY}"
    )
