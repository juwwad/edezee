# Edezee - Project State & Memory

## Current Status
- **Phase:** v2 - public beta. The v1 build is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. The decision and its non-goals live in
  `docs/adr/0001-v2-workspace-scope.md` (ADR 0001, issue #57). It supersedes the
  v1 non-goals ("not a chatbot", "no accounts", "no cloud storage").
- **Quality gate (green as of 2026-12-21):** 214 backend + harness tests,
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
ADR 0001 is merged, so feature work is unblocked in dependency order: UI follows
#61, persistence #70, model #77. #58 needs conversational endpoints plus
persistence. #59's non-workflow backlog is cleared; the two `githubactions:*`
findings are tracked on #60 (do not edit workflows).
## Last run (2026-12-21)
Roadmap still blocked (all UI issues need #61; #111 is the open tokens slice and
#112 its QA log; persistence #70, model #77, #58, #59 has only the 2
`githubactions:*` items tracked on #60). Took the defect path. Found that
`POST /api/v1/generate` set its own `Access-Control-Expose-Headers` listing
`X-Edezee-Slides`, but `CORSMiddleware(expose_headers=...)` overwrites it, so the
header was unreadable from the browser while curl showed it. Fixed in
`backend/app/main.py` (add the header to `expose_headers`, drop the route-level
header); filed #113, branch `fix/cors-expose-slides`, 3 tests in
`test_api_qa_2026_12_21_cors_expose.py` (2 fail pre-fix). After: 214 backend,
mock 12/12, tsc 0, build OK. qa-log written. Skipped PR review for time.
Next: merge-ready slices of #61 that do not touch `page.tsx`/`layout.tsx` (both
are in #111) — otherwise keep auditing; a browser-level check of the CORS fix is
still unverified.

## Earlier runs
- **2026-12-19:** fixed mixed-provenance Sources slide (`_sources_listing`), PR #110.
- **2026-12-17:** #59 Sonar fallback, split `baseline.py` `main()`, PR #107.
- **2026-12-15/16:** parser zero-width fix; Sonar S3776 score plan.

## Authoritative docs
`requirements.md` §5 (v2 non-goals), `design.md` §5 (PPTX geometry) and §6
(workspace), `architecture.md`, `rules.md`, and `docs/adr/0001-v2-workspace-scope.md`.
