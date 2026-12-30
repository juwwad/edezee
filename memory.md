# Edezee - Project State & Memory

## Status
- **Phase:** v2 - public beta. v1 is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. Decision + non-goals: `docs/adr/0001-v2-workspace-scope.md` (#57).
- **Quality gate (green, 2026-12-30):** 224 backend + harness tests,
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
2. `#68` keyboard/ARIA polish may run alongside UI issues. PR #123 (open)
   associates the syllabus validation error with the textarea (`aria-invalid`,
   `aria-describedby`, focus move). Next slice: the mobile sidebar drawer stays
   tabbable/off-screen when closed (needs a hydration-safe responsive `inert`).
3. Sonar `main` has only the two `githubactions:*` findings on
   `.github/workflows/python-app.yml`, tracked on #60 (workflow edits = human).
   PR #123 Sonar = 0 issues.
4. Keep `make mock-eval` at 12/12.

## Authoritative docs
`requirements.md` §5, `design.md` §5-§6, `architecture.md`, `rules.md`,
`docs/adr/0001-v2-workspace-scope.md`.

## Open threads (2026-12-30)
- Open PRs: #122 (grounding-badge help, part of #66), #123 (form error a11y).
  Both fixed the two visible UI defects; review/merge is human.
- #44 is **already fixed on `main`** (via #117); #6 = managed-proxy/team config
  (HTTP 403) and #60 = workflow edits - both human, not code fixes.

## Last run (2026-12-30)
Baseline green (224 tests, mock-eval 12/12, build/tsc/lint 0). No small Sonar
code item left (main has only the 2 `githubactions` findings) and roadmap
features are large/blocked, so shipped a #68 slice: `SyllabusForm.tsx` now sets
`aria-invalid` + `aria-describedby` (incl. `#syllabus-error`) and moves focus to
the textarea on a failed submit. Verified in a real `next build`+`next start`
over a raw CDP client (clicked submit empty): `{"invalid":"true",
"describedby":"syllabus-help syllabus-error","activeId":"syllabus"}`. PR #123;
Sonar 0 issues; QA log `docs/qa-log/2026-12-30-form-error-association.md`.
Prior (2026-12-25): #61 command palette on `feat/61-command-palette`.
