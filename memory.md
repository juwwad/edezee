# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-20):** 211 backend + harness tests,
  `make mock-eval` 12/12, frontend build OK, `tsc --noEmit` OK.

## Roadmap (epics)
- **#54** Chat-first workspace redesign (UI).
- **#55** Public beta launch readiness (infra, auth, persistence, quotas, legal).
- **#56** Model connectivity - BYO provider, API and MCP.
- Child `roadmap` issues #58-#82 hang off these. ADR #57 unblocks all of them.

## v1 - completed
- Sequential pipeline: one model call per topic, per-topic placeholder fallback,
  optional research, per-slide `grounding`. All architecture invariants still
  hold (see `AGENTS.md`).
- Evaluation harness (12 cases) and baseline comparison are in `evaluation/`.

## Invariants that did NOT change in v2
One model call per topic; a deck always finishes; research is optional;
`grounding` is always set; HTTP clients are pooled; bullets are trimmed, never
rejected.

## New v2 invariants
Per-user isolation; BYO keys encrypted at rest and revocable; every slide names
its producing model alongside `grounding`.

## Next Immediate Steps
1. **#61 token layer is done** (PR #111). Next #61 slice is the shell — sidebar,
   top bar, right rail, mobile drawer, Cmd/Ctrl+K — built on the token utilities
   in `globals.css`. Do not reintroduce raw palette classes.
2. ADR 0001 is merged, so the child `roadmap` issues are unblocked. Dependency
   order: UI after #61 (slice it), persistence after #70, model after #77, #58
   last (multi-part). #68 keyboard/ARIA work may run alongside UI issues.
3. Sonar backlog (#59) is clear: `main` reports only the two `githubactions:*`
   findings on `.github/workflows/python-app.yml`, tracked on #60.
4. Keep `make mock-eval` at 12/12. Baseline 2026-12-20: 211 backend, mock 12/12,
   `tsc` OK, eslint OK, build OK.

## Last run (2026-12-20)
First slice of #61, the blocker for every other UI issue: the token layer.
`frontend/app/globals.css` now defines the palette (canvas/surface/edge,
four text levels, accent+status, `on-accent`, `focus`), 8pt/12pt radii
(`rounded-control`/`rounded-panel`), `shadow-card`/`shadow-raised` and
`--duration-fast|base`, plus a `prefers-color-scheme: dark` override and
`color-scheme: dark`. All five UI files now use token utilities only; no
hardcoded `slate/blue/red/emerald` classes remain. Branch
`feat/61-design-tokens-dark-theme`, PR #111, Sonar 0 issues on the PR.
Baseline == after: 211 tests, mock 12/12, build/tsc/eslint 0. No qa-log
(feature). No browser here, so the render is unverified; the evidence is the
compiled stylesheet.
Next: the rest of #61 (sidebar, top bar, right rail, drawer, Cmd/Ctrl+K) on top
of these tokens; then #68 keyboard/ARIA polish (its dependency note allows it
alongside UI work). `main` Sonar is down to the 2 `githubactions:*` findings on
#60. #44/#6 stay open, unlabelled, not mine to close.

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
