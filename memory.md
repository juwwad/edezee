# Edezee - Project State & Memory

## Status
- **Phase:** v2 - public beta. v1 is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. Decision + non-goals: `docs/adr/0001-v2-workspace-scope.md` (#57).
- **Quality gate (green, 2027-01-02):** 246 backend + 92 harness tests,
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
1. **#61 shell** is on `main` (tokens #111, frame #119, palette). Still open:
   sidebar nav (needs #63/#64/#67), slide-preview rail (needs #65), sidebar-state
   persistence, screenshots at 4 widths + Lighthouse.
2. **#68** slices left: 320px/200% zoom audit, axe pass, 44px target sweep.
3. Keep `make mock-eval` at 12/12; Sonar `main` clean apart from #60 (human).

## Authoritative docs
`requirements.md` §5, `design.md` §5-§6, `architecture.md`, `rules.md`,
`docs/adr/0001-v2-workspace-scope.md`.

## Open threads (2027-01-02)
- `main` @ 067ded2 (PR #129 merged). No open PRs. Issue #130 (result panel
  dropped sources past the third) is fixed by this run's open PR.
- Accessibility (#68) done on `main`: live regions, drawer focus/inert, contrast
  (all token pairs checked: worst 4.68 light, 5.94 dark - AA), reduced motion,
  skip link, 44px-ish targets. Remaining slices: 320px/200% zoom audit, axe pass
  on the exported app, `44px` sweep for the 32px palette close button.
- Known cosmetic bug, not yet fixed: `ResultPanel.tsx` renders
  `{slides_generated} slides` and `{n} slide{s} ... and need review`, so a
  one-topic syllabus says "1 slides". Good first slice for a future run.
- #44 fixed on `main` (#117); #6 = managed-proxy/team config (HTTP 403) and #60 =
  workflow edits - both human. Sonar `main` = only the 2 `githubactions:*` on
  `.github/workflows/python-app.yml` (#60).

## Last run (2027-01-02)
Baseline green (243 backend + 92 harness, 12/12 mock eval, build/tsc/lint 0).
No roadmap issue fit the budget (every open `roadmap` child needs auth,
persistence or model work first; #59 Sonar backlog is empty apart from the
workflow findings), so the run fixed one verified defect: the review panel
sliced each slide's sources to three with no "and N more" hint. `tavily_max_results`
defaults to 4, `research.py` keeps every distinct URL and `pipeline.py:264`
copies them all, so the API returns four and the UI showed three. Dropped
`.slice(0, 3)`; deck layout untouched (`pptx_service.py` caps for a 16-line
sources page by design). New `backend/tests/test_frontend_qa_2027_01_02_result_sources.py`
(3 checks; the cap check fails on the old component). Issue #130, QA log
`docs/qa-log/2027-01-02-result-sources.md`. After: 246 backend + 92 harness,
12/12, build/tsc/lint 0.
