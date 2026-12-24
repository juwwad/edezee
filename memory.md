# Edezee - Project State & Memory

## Status
- **Phase:** v2 - public beta. v1 is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. Decision + non-goals: `docs/adr/0001-v2-workspace-scope.md` (#57).
- **Quality gate (green, 2026-12-24):** 218 backend + harness tests,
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
1. **#61 shell in progress.** Tokens merged (#111). This run adds the frame
   (PR #119). Still open: sidebar nav once #63/#64/#67 exist; slide-preview right
   rail; Cmd/Ctrl+K palette; sidebar persistence (needs hydration-safe store);
   screenshots at 4 widths + Lighthouse/axe.
2. `#68` keyboard/ARIA polish may run alongside UI issues.
3. Sonar `main` has only the two `githubactions:*` findings on
   `.github/workflows/python-app.yml`, tracked on #60 (workflow edits = human).
4. Keep `make mock-eval` at 12/12.

## Authoritative docs
`requirements.md` §5, `design.md` §5-§6, `architecture.md`, `rules.md`,
`docs/adr/0001-v2-workspace-scope.md`.

## Open threads (2026-12-24)
- #118 (invisible bullet dot: `bg-accent-surface0` is not a token) and #115
  (2026-12-21 QA log) await merge; #119 is this run's #61 shell frame.
- #44 is **already fixed on `main`** (repro now prints "Web research was used
  for this deck, but no source URLs were recorded.", via #117); leave it open.
- #6 is managed-proxy/team policy config (HTTP 403), not a code fix - human.

## Last run (2026-12-24)
Baseline green. No small backend defect actionable (#44 fixed, #6 = proxy
config), so shipped the next #61 slice: `frontend/components/AppShell.tsx`
(presentational top bar + collapsible sidebar + main pane, responsive drawer,
Cmd/Ctrl+B / Esc, skip link, labelled icons) wired into `app/page.tsx` via one
`resetToForm`. Branch `feat/61-app-shell-frame`, PR #119, Sonar 0. Render
unverified (no browser); sidebar-state persistence deferred.
