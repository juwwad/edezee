# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-19):** 211 backend + harness tests,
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

## Last run (2026-12-19)
Roadmap still blocked (UI needs #61; persistence #70; model #77; #58 multi-part;
#59 Sonar backlog cleared — only 2 `githubactions:*` remain, tracked on #60).
Verified #44's exact repro is already fixed on `main` (prints "Web research was
used … no source URLs were recorded"). Found a residual in the same function:
`_sources_listing` silently dropped a research-grounded slide with no URL when
another slide in the deck had one. Fixed: append "N research-grounded slide(s)
recorded no source URL." (branch `fix/sources-mixed-provenance`). 4 new tests in
`test_pptx_qa_2026_12_19_sources_mixed.py` (2 fail pre-fix). After: 211 backend,
mock 12/12, tsc 0, build OK. qa-log written.
Next: slice #61 (tokens + shell first); #58 public-scale eval case is a possible
small slice but bumping the 12-case gate count needs a doc decision.

## Last run (2026-12-17)
Roadmap features still blocked (UI needs #61, which is large; persistence #70;
model #77). Took the Sonar fallback, #59: PR #107 splits `evaluation/baseline.py`
`main()` (S3776, complexity 35) into `_topics_for`, `_build_syllabi`,
`_naive_result`, `_edezee_result`, `_summarise`, `_print_report`. Added 7
characterization tests (`test_baseline_qa_2026_12_17_s3776.py`). Sonar 0 issues
on the PR; CI build + SonarCloud pass; mergeable. After: 195 backend, 92 harness,
mock 12/12, flake8 0, tsc 0. No qa-log: refactor, no user defect.
Next: review #105/#106 if time; else slice #61 (tokens + shell first).

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
