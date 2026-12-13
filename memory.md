# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-09):** 178 backend + 56 harness tests,
  `make mock-eval` 12/12, frontend build OK on retry, `tsc --noEmit` OK.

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
1. **ADR is in PR #83 (`docs/57-v2-scope-adr`), open, CI green, not yet
   merged.** Until #83 merges, `main` still has the v1 "no new scope" rules, so
   the next feature run must first check whether #83 merged; if not, it should
   not start feature work (or should merge-main into its branch and confirm the
   ADR is present).
2. Once #83 is merged, implement the child `roadmap` issues in dependency order
   (UI follows #61, persistence follows #70, model work follows #77).
3. Keep `make mock-eval` at 12/12 on every PR. Baseline on 2026-12-09:
   178 backend + 56 harness, mock 12/12, `tsc` OK, build OK on retry (first run
   stops on the Next.js security nudge — PR #53 bumps Next to 16.4.6 to fix it).

## Last run (2026-12-09)
Wrote ADR 0001 and updated the scope docs; opened PR #83 (Closes #57).
Reviewed PRs #52 (stale test counts) and #53 (Next 16.4.6) — both green, no
blocking issues. No new defect filed (the only doc drift seen is already fixed
by #52).

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
