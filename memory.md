# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-22):** 215 backend + harness tests,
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
1. **ADR 0001 is merged** (`docs/adr/0001-v2-workspace-scope.md` on `main`), so
   feature work is unblocked. Implement child `roadmap` issues in dependency
   order: UI follows #61 (app shell), persistence follows #70, model follows #77.
   #58 depends on conversational endpoints + persistence; most UI issues depend
   on #61, which is large — slice it (tokens + shell first) rather than one PR.
2. Sonar backlog (#59): after PR #107 (baseline.py `main` S3776) only one
   non-workflow issue remains on `main` — `frontend/lib/api.ts:151`
   `typescript:S3776`, addressed by open PR #106. The two `githubactions:*`
   findings are tracked on #60; do not edit workflows.
3. Keep `make mock-eval` at 12/12. Baseline 2026-12-15: 195 backend, mock 12/12,
   `tsc` OK, lint OK, build OK.

## Last run (2026-12-22)
Roadmap UI still coupled to the in-flight PR #111 (tokens slice of #61 rewrites
`page.tsx`, components and `globals.css`), so a shell slice would conflict and
ship inconsistent styling — left #61 for the run after #111 merges. Baseline
green (215 tests, mock 12/12, build OK, tsc 0). Fixed a residual of #44: when the
sources listing is capped, the "N research-grounded slide(s) recorded no source
URL" note was appended inside the listing and dropped by the cap, losing the one
warning that explains a research slide with no link. The note is now reserved
outside the cap (branch `fix/44-sources-truncated-note`). 4 new tests in
`test_pptx_qa_2026_12_22_sources_truncated_note.py` (2 fail pre-fix). qa-log written.
Next: after #111 merges, build the shell (sidebar + top bar + responsive main
pane) as the next #61 slice; then review #114 (CORS, fixes #113) when it lands.

## Earlier runs
- 2026-12-19: fixed #44 mixed-provenance residual (PR #110, `fix/sources-mixed-provenance`).
- 2026-12-17: Sonar #59, split `baseline.py` `main()` (PR #107, 7 tests).

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
