# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-13):** 189 backend + 76 harness tests,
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
1. ADR 0001 (#57) is merged; child `roadmap` issues are unblocked.
2. Five Sonar PRs from earlier runs are still open as drafts: #91, #92, #93,
   #94, #95. Check them before opening another #59 slice - merge or close them
   rather than adding a sixth.
3. Remaining unfixed Sonar backlog after #96: `evaluation/baseline.py` S3776 x2,
   `run_eval.py:426` S3776, `pipeline.py:64` S3776 (32), `main.py:49` S3776 (23),
   `test_llm.py` S9073 x2, `run_eval.py:188` S117, and three frontend
   (`api.ts` S3776/S7758, `page.tsx` S7718). #60 (workflow pinning) is human-only.
4. #44 is verified fixed on `main` (comment posted); it just needs closing by its owner.

## Last run (2026-12-13)
Fixed four Sonar findings on `backend/app/main.py` (`S8409` x2 redundant
`response_model`, `S8415` x2 undocumented 422) and opened PR #96 with
`Part of #59`. New test module
`backend/tests/test_openapi_qa_2026_12_13_response_docs.py`; the 422-description
test fails before the change and passes after. Gates: 189 backend + 76 harness,
mock 12/12, build/tsc untouched and green. Sonar PR query returned 0 issues and
CI was green. Also verified #44's repro now prints "Web research was used for
this deck, but no source URLs were recorded."

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
