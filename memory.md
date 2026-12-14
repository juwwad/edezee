# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-12):** 184 backend + 76 harness tests,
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
2. Open PRs at 2026-12-12: #93 (this run, ReDoS), #88/#89/#90/#92 (Sonar fixes),
   #91 (parser markdown markers, draft). Several Sonar items are in flight; check
   before picking a #59 item to avoid duplicate work.
3. Keep `make mock-eval` at 12/12. Baseline 2026-12-12: 184 backend + 76
   harness, mock 12/12, `tsc` OK, build OK.

## Last run (2026-12-12)
Fixed a real ReDoS (issue #59, `python:S8786`): the structural-heading regex in
`parser.py` stalled `parse_topics` ~9.7 s on one line of 2000 spaces; switched to
possessive quantifiers (~0.5 ms, same behaviour). Also hardened the `llm.py`
JSON-fence regex. Opened PR #93. Baseline 184/76, mock 12/12, tsc 0.
Issue #44 (sources-slide provenance) is already fixed on `main` — left open,
not mine to close.

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
