# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-18):** 202 backend + harness tests,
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
2. Sonar backlog (#59) is down to 4 non-workflow issues after PR #101:
   `python:S3776` on `baseline.py:256` (35), `run_eval.py:264` (28) and
   `main.py:49` (23), plus `python:S117` on `run_eval.py:188`. The `main.py:49`
   one is `create_app` — highest value (product code) but largest/riskiest.
   Two `githubactions:*` remain tracked on #60; do not edit workflows.
3. Keep `make mock-eval` at 12/12. Baseline 2026-12-18: 202 backend, mock 12/12,
   `tsc` OK, lint OK, build OK.

## Last run (2026-12-18)
Roadmap features still blocked (#61/#69/#70/#77 unmerged); the two remaining
non-workflow Sonar issues are in open PRs #106/#107 and defect #103 is in PR
#105. Fixed an audit-found defect: the parser kept zero-width spaces (U+200B)
and word joiners (U+2060) in topic titles and failed to de-duplicate visually
identical topics. PR #<fill-in> strips them in `parse_topics` (ZWJ/ZWNJ
preserved). Baseline 202 backend (195 + 7 new), mock 12/12, tsc/build 0. QA log
`docs/qa-log/2026-12-18-parser-zero-width.md`. Next: slice #61 (tokens+shell)
when a run has budget; review PRs #105/#106/#107.

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
