# Edezee - Project State & Memory

## Current Status
- **Phase:** 6 (Handoff) complete for v1; v2 roadmap tracked in epics #54 (chat-first
  UI), #55 (public beta), #56 (model connectivity).
- **State:** the v1 system runs end to end. 178 backend tests, 76 evaluation-harness
  tests, the offline gate at 12/12, frontend build and typecheck green.

## Completed
- Requirements, architecture, design, rules, phases (v1 docs in the repo root).
- Phases 1-6: scaffolding, LLM pipeline with a strict JSON contract, PPTX compiler
  (16:9, Arial, 24pt floor, max 5 bullets), SSE UI, hardening with per-topic
  fallback and provenance tags, docs.
- Evaluation package: 12 cases, baseline comparison, failure analysis
  (`docs/evaluation.md`); the baseline harness records hard failures and injection
  leaks at several syllabus sizes.

## Measured Results (2026-10-27)

`evaluation/results/baseline.json`, same model and syllabi, one injected topic:

| Metric | Naive one prompt | Edezee |
| --- | --- | --- |
| Mean overall | 0.9462 | 0.9504 |
| Mean coverage | 0.9744 | 1.0000 |
| Mean latency | 28.3 s | 81.7 s |
| Mean model calls | 1 | 8 |
| Injection leaks (3 runs) | 1 | 0 |

- Quality is roughly tied at small sizes; the naive prompt scored higher at 6
  topics on anchoring. The claim is structural reliability and bounded failure,
  never better content - both arms use the same model.

## Latest automation run (2026-12-10)
- **Feature work is blocked:** the v2 scope ADR (#57) is still in open PR #83.
  Do not start a roadmap feature until #83 merges.
- Shipped the security slice of #59: new `evaluation/arg_safety.py` confines `--out`
  to `evaluation/results` (opt-in via `EVAL_OUTPUT_ROOT`) and `--base-url` to a
  loopback host (opt-in via `EVAL_ALLOWED_HOSTS`). Clears Sonar
  `pythonsecurity:S8707` x2 and `S8703`. The harness self-test that writes to a
  temp dir now sets `EVAL_OUTPUT_ROOT`.
- Next for #59: S3776 complexity (7), S8786 super-linear regex (4), S8409/S8415
  (4), frontend TS rules (9). S7632 is done in PR #84; `githubactions:*` belongs
  to #60 and needs a human.
- Issue #44 is already fixed on `main` (PR #48) but still open - leave it.
  Issue #6 is external (managed proxy 403), not a repo change.

## Active Context & Hand-off Notes
- **Core Directive:** Edezee is a sequential pipeline, NOT a chatbot. Do not build
  chat UI elements in v1 code paths.
- **Architectural Boundary:** the Next.js frontend owns state and UX; the FastAPI
  backend owns LLM orchestration and file generation.
- **Agent Instruction:** update this file when a phase or a roadmap slice lands, so
  context survives hand-offs.
- **Authoritative docs:** `requirements.md` §5 (non-goals), `design.md` (slide
  geometry and fonts), `AGENTS.md` (invariants and verification commands).
