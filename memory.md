# Edezee - Project State & Memory

## Status
- **Phase:** v2 - public beta. v1 is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. Decision + non-goals: `docs/adr/0001-v2-workspace-scope.md` (#57).
- **Quality gate (green, 2027-01-01):** 240 backend + 92 harness tests,
  `make mock-eval` 12/12, frontend build OK, `tsc --noEmit` OK, `npm run lint` OK.

## Roadmap (epics)
- **#54** Chat-first workspace (UI). **#55** Public beta launch readiness.
  **#56** Model connectivity (BYO provider, API, MCP).
- Children #58-#82 are unblocked (ADR #57 merged); respect each Dependencies section.

## Invariants
- Unchanged: one model call per topic; a deck always finishes; research optional;
  `grounding` always set; HTTP clients pooled; bullets trimmed, never rejected.
- v2: per-user isolation; BYO keys encrypted at rest and revocable; every slide
  names its producing model alongside `grounding`.
- v1 basics: sequential pipeline, 12-case eval harness, baseline comparison.

## Next Immediate Steps
1. **#61 shell in progress.** Tokens (#111) + frame (#119) + Cmd/Ctrl+K palette
   (this run) are on `main`. Still open: sidebar nav once #63/#64/#67 exist;
   slide-preview right rail (needs #65); sidebar-state persistence (needs a
   hydration-safe store); screenshots at 4 widths + Lighthouse/axe.
2. `#68` keyboard/ARIA polish runs alongside UI issues. Done and on `main`:
   syllabus error bound to the textarea (#123), closed-drawer tab stop (#124),
   drawer focus/background (this run). Next slices: live region for generation
   progress and errors, contrast and 200%/320px zoom, 44px targets, axe pass.
3. Sonar `main` has only the two `githubactions:*` findings on
   `.github/workflows/python-app.yml`, tracked on #60 (workflow edits = human).
   PR #123 Sonar = 0 issues.
4. Keep `make mock-eval` at 12/12.

## Authoritative docs
`requirements.md` §5, `design.md` §5-§6, `architecture.md`, `rules.md`,
`docs/adr/0001-v2-workspace-scope.md`.

## Open threads (2027-01-01)
- `main` @ 6014db0 (PR #125 merged). Open PR #126 (draft, docs: README front
  page, licence, contributing) - not a roadmap issue, left alone. This run's PR
  is the mobile-drawer focus fix under #68.
- #44 is **already fixed on `main`** (via #117); #6 = managed-proxy/team config
  (HTTP 403) and #60 = workflow edits - both human, not code fixes.

## Last run (2027-01-01)
Baseline green (234 backend + 92 harness, 12/12 mock eval, build/tsc/lint 0).
Fixed the next #68 slice: on a phone the drawer covered the button that opened
it, so focus stayed on a hidden target and Tab walked the page behind it.
`AppShell.tsx` now moves focus to the drawer's first enabled control on open,
returns it to the header toggle on close, marks the header+main `inert` +
`aria-hidden` while the drawer is open (`pageBehindInert`), and the drawer owns
a `lg:hidden` "Close sidebar" button. Verified in headless Chromium at 390px by
clicking the real controls (closed/open/button/Esc transitions all correct).
New `backend/tests/test_frontend_qa_2027_01_01_drawer_focus.py` (6 checks, all 6
fail on the old component). After: 240 backend + 92 harness, 12/12,
build/tsc/lint 0. QA log `docs/qa-log/2027-01-01-mobile-drawer-focus.md`.
