# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57).
- **Quality gate (green as of 2026-12-24):** 218 backend + harness tests,
  `make mock-eval` 12/12, frontend build OK, `tsc --noEmit` OK, `npm run lint` OK.

## Roadmap (epics)
- **#54** Chat-first workspace redesign (UI).
- **#55** Public beta launch readiness (infra, auth, persistence, quotas, legal).
- **#56** Model connectivity - BYO provider, API and MCP.
- Child `roadmap` issues #58-#82 hang off these. ADR #57 is merged, so they are
  unblocked; respect each issue's Dependencies section.

## v1 - completed
Sequential pipeline (one model call per topic, per-topic placeholder fallback,
optional research, per-slide `grounding`), 12-case evaluation harness, baseline
comparison. All v1 invariants still hold (see `AGENTS.md`).

## Invariants that did NOT change in v2
One model call per topic; a deck always finishes; research is optional;
`grounding` always set; HTTP clients pooled; bullets trimmed, never rejected.

## New v2 invariants
Per-user isolation; BYO keys encrypted at rest and revocable; every slide names
its producing model alongside `grounding`.

## Next Immediate Steps
1. **#61 shell in progress.** Token layer merged (#111). This run adds the shell
   frame (PR #119): top bar, collapsible sidebar, mobile drawer, Cmd/Ctrl+B /
   Esc, skip link. Still open in #61: sidebar nav once #63 (conversations),
   #64 (library) and #67 (settings) exist; slide-preview right rail; Cmd/Ctrl+K
   command palette; sidebar state persistence (needs a hydration-safe store, not
   a naive localStorage-in-effect); screenshots at 4 widths + Lighthouse/axe.
2. `#68` keyboard/ARIA polish may run alongside UI issues.
3. Sonar `main` is down to the two `githubactions:*` findings on
   `.github/workflows/python-app.yml`, tracked on #60 (workflow edits need a
   human; do not edit workflows from the automation).
4. Keep `make mock-eval` at 12/12.

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, `docs/adr/0001-v2-workspace-scope.md`.

## Open PRs / open threads (2026-12-24)
- #118 fixes an invisible bullet dot (`bg-accent-surface0` is not a token);
  awaiting merge. #115 is the 2026-12-21 QA log; awaiting merge.
- #119 (this run) is the #61 shell frame.
- #44 (sources slide provenance) is **already fixed on `main`**: the repro now
  prints "Web research was used for this deck, but no source URLs were
  recorded." It is fixed by #117; leave it open, it is not mine to close.
- #6 is managed-proxy/team policy config (HTTP 403), not a code fix - human.

## Last run (2026-12-24)
Baseline green (218 tests, mock 12/12, build/tsc/lint 0). No small backend
defect was actionable (#44 already fixed, #6 is proxy config). Shipped the next
#61 slice: `frontend/components/AppShell.tsx` (presentational top bar +
collapsible sidebar + main pane, responsive overlay drawer, Cmd/Ctrl+B / Esc,
skip link, labelled icons) wired into `app/page.tsx` via one `resetToForm`.
Branch `feat/61-app-shell-frame`, PR #119, Sonar 0 issues on the PR. Render
unverified (no browser); persistence of sidebar state deferred.
