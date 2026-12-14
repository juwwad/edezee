# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-14):** 186 backend + 76 harness tests,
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
1. ADR 0001 is merged; the child `roadmap` issues are unblocked. Implement in
   dependency order: UI follows #61, persistence follows #70, model work
   follows #77. Epics (#54/#55/#56) are containers, never implement directly.
2. Sonar backlog #59 is the safe fallback. Remaining uncovered items include
   `backend/app/main.py` S3776 (23), `evaluation/baseline.py` `main` S3776 (35),
   `evaluation/run_eval.py` S3776 (one of 264/426), `test_llm.py` S9073,
   `run_eval.py` S117, and 3 frontend issues tied to the UI redesign.
3. Keep `make mock-eval` at 12/12 on every PR. Baseline on 2026-12-14:
   186 backend + 76 harness, mock 12/12, `tsc` OK, build OK.

## Last run (2026-12-14)
Baseline green: 186 backend + 76 harness, mock 12/12, build + tsc OK.
Refactored `Pipeline.generate` (Sonar S3776, 32 -> under 15) into helpers with
two accumulator dataclasses; added characterization tests. Opened PR #98
(Part of #59). Sonar PR gate OK, 0 unresolved issues. Issue #44 was re-checked:
already fixed on `main` (has an evidence comment), no action needed.

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
