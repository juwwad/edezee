# 2026-12-15 — Daily QA and PR review

- Baseline on `main` @ 13298fc: `make test` 195 backend + 85 harness passed; `make mock-eval` 12/12; frontend `npm run build` + `tsc --noEmit` exit 0; `flake8` (CI pin 7.1.2, `--select=E9,F63,F7,F82`) 0.
- Demo-mode QA on :8021: 9/9 passed — happy path (200, real ZIP, 4 slides), speaker notes on both content slides, diagnostics agree (topic_count 2 / slides 2 / degraded 0), 422 for empty / whitespace / missing / structural-noise / invalid-depth, topic cap 60 -> 40, duplicates 3 -> 2, inert injection (200, topic_count 2, degraded 0), SSE 6 progress + exactly 1 done carrying `slide_plan` (len 2), no `event:` lines.
- SonarCloud: PR #101 and #99 both 0 unresolved issues. `main` had 9 unresolved (2 `githubactions:*` left alone per #60).
- Opened PR #102: `python:S3776` on `run_eval.score_plan` (28) and `python:S117` (`FakeLLMTransport`). Pure refactor, proven by identical `make mock-eval` per-case output before/after. Added `evaluation/harness_tests/test_score_plan_qa_2026_12_15_s3776.py` (6 cases).
- Reviewed #101 (sound: extraction is behaviour-preserving; `codePointAt` is safe because `atob` output is latin1, so the `?? 0` is dead) and #99 (docs-only, honest).
- Filed #103: `parse_topics` leaves literal `**` when a line has two bold spans (`**Intro** and **Body**` -> `['Intro** and **Body']`). Reproduced on `main`; cosmetic.
- Not verified: workspace UI (no sidebar/chat/library components on `main`), live-mode eval (no `OPENROUTER_API_KEY`), Sonar analysis of PR #102 (async, pending at report time).
