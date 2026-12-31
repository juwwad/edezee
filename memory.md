# Edezee - Project State & Memory

## Status
- **Phase:** v2 - public beta. v1 is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. Decision + non-goals: `docs/adr/0001-v2-workspace-scope.md` (#57).
- **Quality gate (green, 2026-12-31):** 234 backend + 92 harness tests,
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
2. `#68` keyboard/ARIA polish runs alongside UI issues. #123 (merged) bound the
   syllabus error to the textarea; PR #124 closes the closed-drawer tab stop
   (`inert` + `aria-hidden` below `lg`, from `matchMedia`, state starts `null`).
   Next slices: move focus into the drawer when it opens; make the page behind an
   open drawer inert; then contrast/zoom/44px targets and an axe pass.
3. Sonar `main` has only the two `githubactions:*` findings on
   `.github/workflows/python-app.yml`, tracked on #60 (workflow edits = human).
   PR #123 Sonar = 0 issues.
4. Keep `make mock-eval` at 12/12.

## Authoritative docs
`requirements.md` §5, `design.md` §5-§6, `architecture.md`, `rules.md`,
`docs/adr/0001-v2-workspace-scope.md`.

## Open threads (2026-12-31)
- `main` @ 83052bd (PR #123 merged); no PR open except #124 (this run).
- #44 is **already fixed on `main`** (via #117); #6 = managed-proxy/team config
  (HTTP 403) and #60 = workflow edits - both human, not code fixes.

## Last run (2026-12-31)
Baseline green (227 backend + 92 harness, 12/12 mock eval, build/tsc/lint 0).
Fixed a real a11y defect under #68: at 390px the closed sidebar drawer was
`-translate-x-full` yet still tabbable and announced, so Tab off the header
"Toggle sidebar" landed on an invisible "New deck". `AppShell.tsx` now sets
`inert` + `aria-hidden` on `#app-sidebar` when the viewport is below `lg` and the
drawer is closed; the flag comes from `matchMedia("(min-width: 1024px)")` with a
`change` listener and starts `null` so hydration cannot mismatch. Verified in
headless Chromium: 390px gives `inert=""`/`aria-hidden="true"`, 1400x900 gives
neither. New test `backend/tests/test_frontend_drawer_qa_2026_12_31_inert.py`
(7 checks, 6 fail on the old component). After: 234 backend + 92 harness,
12/12, build/tsc/lint 0. QA log `docs/qa-log/2026-12-31-mobile-drawer-inert.md`.
