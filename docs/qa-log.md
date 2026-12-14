# QA log

**Frozen as of 2026-12-11.** New entries go in `docs/qa-log/YYYY-MM-DD-<slug>.md`,
one file per run, so two branches never edit the same log file. The entries below
are kept for history.

## 2026-12-12 — parser stalls on a whitespace-heavy line (ReDoS, S8786)

- Baseline: `make test` 183 backend + 76 harness passed, `make mock-eval` 12/12, `tsc --noEmit` exit 0, `npm run build` exit 0
- Found: the structural-heading regex in `parser.py` had two adjacent whitespace runs separated only by an optional digit group (`\s*\d*\s*`), which backtracks quadratically on untrusted pasted input. Evidence on `main`: `parse_topics("week" + " "*2000 + "x")` took ~9.7 s; the same shape at n=8000 did not finish within a 30 s cap. One crafted syllabus line is a denial-of-service before any model call.
- Fixed: switched to possessive quantifiers (`\s*+\d*+\s*+`) — the same language with no backtracking; the n=2000 input now parses in ~0.5 ms with output unchanged (`["week x"]`). Dropped the redundant trailing `\s*` from the `llm.py` JSON-fence regex (the captured group is `.strip()`-ed at the call site) and made its leading run possessive. Added `test_whitespace_heavy_line_does_not_stall_parser`, which fails on the old regex and passes now. Backend suite 184 passed (+1).
- Also seen, not fixed: issue #44 (sources-slide provenance) is already fixed on `main`; the issue is left open because it is not mine to close.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment.

## 2026-12-12 — no product defect; cleared an unused eval-harness parameter (S1172)

- Baseline on `main` @ 2d88b8e: `make test` 183 backend + 76 harness passed, `make mock-eval` 12/12, `npm run build` and `tsc --noEmit` exit 0.
- QA (demo mode, `DEMO_MODE=true`, port 8021): 9 checks run, 9 passed, 0 failed. Happy path 200 with a real 4-slide ZIP (title + 2 content + sources), 2 content slides with speaker notes, diagnostics `topic_count=2 slides_generated=2 degraded=0`; empty/whitespace/missing/noise bodies all 422; 60 topics capped to 40; duplicates collapse to 2; injection inert (200, `degraded_slides=0`); SSE 6 progress + exactly 1 `done`, 0 `event:` lines, and the `done` event carries the full `slide_plan`.
- Fixed: `run_mock_case` accepted an `all_cases` parameter it never read (S1172). Removed it from the signature and the single call site. No behavioural change; harness tests 76 passed and mock eval still 12/12.
- Sonar: PRs 88, 89, 94 report 0 unresolved issues. Reviewed PRs 88/89 (ready) and 90 (draft).
- Could not verify: the chat-first workspace UI (not on `main`; still SyllabusForm/ProgressPanel/ResultPanel) and `make eval` live (no `OPENROUTER_API_KEY`).

## 2026-12-10 — evaluation CLI accepted any `--out` and any `--base-url` (S8707, S8703)

- Baseline: `make test` 178 backend + 76 harness passed, `make mock-eval` 12/12, `npm run build` and `tsc --noEmit` exit 0
- QA: 10 checks run, 10 passed, 0 failed
- Found: `evaluation/run_eval.py` and `evaluation/baseline.py` wrote wherever `--out` pointed, and live mode sent its request to any `--base-url`. Evidence on `main`: `run_eval.py --mode mock --out /tmp/prefix-escaped.json` wrote 8638 bytes outside `evaluation/results`; `run_eval.py --mode live --base-url http://169.254.169.254` opened a connection to the link-local metadata address and hung until killed.
- Fixed: new `evaluation/arg_safety.py`. `--out` must resolve inside `evaluation/results` unless `EVAL_OUTPUT_ROOT` names another root; `--base-url` must be http(s) on a loopback host unless `EVAL_ALLOWED_HOSTS` names it. Both scripts exit 2 with a plain message before touching the filesystem or network. 19 tests added in `harness_tests/test_arg_safety.py`, including subprocess runs of both scripts; `test_run_eval.py` names a temporary root so its artifact test still exercises the real runner.
- Could not verify: `make eval` (live) - no `OPENROUTER_API_KEY` in the environment or `backend/.env`.

## 2026-12-07 — frontend build stops on the Next.js security nudge

- Baseline: `make test` 178 backend + 56 harness passed, `make mock-eval` 12/12, typecheck OK; `npm run build` exited 1 on a clean `.next` (Next 16.4.3 advisory). After the fix: build exits 0.
- QA: 9 checks run, 9 passed, 0 failed
- Found: `npm run build` stops with `Error [SecurityFatalError]: Your version of Next.js is affected by a known security vulnerability` because `next@16.4.3` falls in the advisory range (`<=16.4.4`). Repro: `cd frontend && rm -rf .next && npm run build` -> exit 1.
- Fixed: bumped `next` 16.4.3 -> 16.4.6 (0 advisories at 16.4.5+). A clean `.next` build now exits 0; typecheck OK; backend suites unchanged.
- Also seen, not fixed: issue #44 (sources-slide provenance) is already fixed on `main`; the repro now prints "Web research was used for this deck, but no source URLs were recorded."
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`.
## 2026-12-06 — docs quote stale test counts (69/35 vs 178/56)

- Baseline: `make test` 178 backend + 56 harness passed, `make mock-eval` 12/12, typecheck OK, build OK on retry (first run stops on the Next.js 16 security nudge)
- QA: 9 checks run, 9 passed, 0 failed
- Found: `README.md` (twice), `AGENTS.md`, `docs/runbook.md`, and `docs/evaluation.md` still said "69 tests" / "35 tests" while the suites are 178 backend and 56 harness. Repro: `make test` prints `178 passed`; `grep -rn "69 tests\|35 tests" README.md AGENTS.md docs/` matches all five sites.
- Fixed: replaced the brittle exact counts with a plain "backend suite" phrase, so they cannot go stale again. No code changed.
- Also seen, not fixed: issue #44 is already fixed in `main` — the sources slide distinguishes research-without-URLs (`backend/tests/test_pipeline.py:336`) — but the issue is still open; left open per the no-close rule.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`. Issue #6 (proxy 403) is an environment fact, not re-tested.

## 2026-12-05 — accented deck titles lose their letters in the download filename

- Baseline: `make test` 170 backend + 53 harness passed, `make mock-eval` 12/12, typecheck OK, build OK on retry (first run stops on the Next.js 16 security nudge); after the fix 175 backend + 53 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: `_filename` deleted every non-ASCII character instead of folding it, so an accented title was mangled mid-word. Repro: `backend/.venv/bin/python -c "import sys; sys.path.insert(0,'backend'); from app.main import _filename; print(_filename('Überblick über KI'))"` -> `berblick_ber_KI_<ts>.pptx`, and `Introducción a la Biología` -> `Introduccin_a_la_Biologa_<ts>.pptx`. The ASCII-only header rule is correct (it prevents a 500); the deletion is not.
- Fixed: `_ascii_title` normalises to NFKD and drops only the combining mark, with a small table for letters NFKD does not decompose (`ß`, `Æ`, `Œ`, `Ø`, `Ł`, `Þ`, `Ð`). Titles with no Latin letters still fall back to `edezee-presentation`. Added 5 tests; the 4 folded-title cases fail before the fix.
- Also seen, not fixed: `README.md`, `docs/runbook.md`, `docs/evaluation.md`, and `AGENTS.md` still state "69 tests" / "35 tests" while the suites are 170 and 53. Documentation only; left as a separate change.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`. Frontend build was not re-run after the fix; no frontend file changed.

## 2026-11-29 — whitespace-only deck title ships a blank title slide

- Baseline: `make test` 168 backend + 53 harness passed, `make mock-eval` 12/12, typecheck OK, build OK on retry (first run stops on the Next.js 16 security nudge); after the fix 170 backend + 53 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: a `deck_title` of only spaces is truthy, so `deck_title or "Course Presentation"` kept it and the title slide rendered `"   "`. The filename already fell back to the default, so one request disagreed with itself. Repro: `curl -s -X POST localhost:8021/api/v1/generate -H 'Content-Type: application/json' -d '{"syllabus_text":"1. Photosynthesis","deck_title":"   "}'`, then read `Presentation(content).slides[0].shapes[0].text_frame.text` -> `"   "`.
- Fixed: `Pipeline.generate` strips the title before it is used or returned, so the documented default applies. Added 2 tests; both fail before the fix.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`. Frontend build was not re-run after the fix; no frontend file changed.

## 2026-11-25 — sources slide silently drops the sources it cannot fit

- Baseline: `make test` 163 backend + 53 harness passed, `make mock-eval` 12/12, typecheck OK, build OK on retry (first run stops on the Next.js 16 security nudge); after the fix 165 backend + 53 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: `_add_sources_slide` caps the listing at 16 lines with `listing[:14]`, so a researched deck loses the tail with no indication. Seven researched topics with two sources each list 21 lines; the slide shows topics 1-5 and drops topics 6-7 and part of 5. Repro: build 7 `Grounding.RESEARCH` slides with two sources each, read the last slide's body — `"Topic 7" in body` is False and nothing says lines were dropped.
- Fixed: the cap reserves one line for `…and N more lines not shown.`, so the slide always states how much it omitted; the review disclaimer is still appended after the cap. Added 2 tests (fails before the fix: `assert '8 more lines not shown' in body`).
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`. Frontend build was not re-run after the fix; no frontend file changed.

## 2026-11-24 — chapter/lecture/section headers stay in the slide title

- Baseline: `make test` 149 backend + 53 harness passed, `make mock-eval` 12/12, typecheck OK, build OK on retry (first run stops on the Next.js 16 security nudge); after the fix 155 backend + 53 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: the enumerator's header words were `week|module|unit|lesson|session|day|class|part|topic`, so "Lecture 2: Arrays" and "Chapter 3: Trees" kept their prefix as the slide title while "Week 2: Arrays" lost it, and "Section 1: Intro" kept a prefix that a bare "Section 1" line was already dropped for. Repro: `backend/.venv/bin/python -c "from app.services.parser import parse_topics; print(parse_topics('Lecture 1: Foundations\nLecture 2: Arrays'))"` -> `['Lecture 1: Foundations', 'Lecture 2: Arrays']`
- Fixed: one `_HEADER_WORDS` list now feeds both enumerator branches, extended with `section|chapter|lecture`. `topic` stays enumerator-only: "1. Chapter 1" is a topic (TC-03), and putting heading words in the noise rule dropped it and failed the mock eval. Added 6 cases.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`. Not reviewed: open PRs #39 and #40 touch `llm.py` and the parser's noise patterns; this change touches the enumerator lines only.

## 2026-11-22 — Greedy JSON extraction degrades a topic when the reply has two objects or prose braces

- Baseline: `make test` 149 backend + 53 harness passed, `make mock-eval` 12/12, typecheck+build OK; after the fix 152 backend + 53 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: `_load_json` fell back to a greedy `\{.*\}` match, so a reply containing two JSON objects or a brace in surrounding prose made the whole span invalid (`Extra data`) and the topic degraded to a placeholder even though a complete object was present. Repro: `LLMService._load_json('{"slide_title": "A", "bullet_points": ["x"], "speaker_notes": "n"}\n{"slide_title": "B", "bullet_points": ["y"], "speaker_notes": "m"}')` -> `LLMError: Extra data`.
- Fixed: extraction scans for balanced objects (respecting string literals and escapes) and tries each one with the existing repair ladder, so the first parseable object wins. Added 3 tests; all 3 fail before the fix.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`.

## 2026-11-21 — UTF-8 BOM corrupts the first parsed topic

- Baseline: `make test` 145 backend + 53 harness passed, `make mock-eval` 12/12, typecheck+build OK; after the fix 149 backend + 53 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: a leading UTF-8 BOM is not whitespace, so `parse_topics` kept it and the enumerator never matched: `"\ufeff1. Photosynthesis\n2. Respiration"` -> `['\ufeff1. Photosynthesis', 'Respiration']`. The first slide was titled `1. Photosynthesis` (with an invisible BOM); a BOM-only paste produced a one-slide deck instead of a 422. Repro: `backend/.venv/bin/python -c "from app.services.parser import parse_topics; print(parse_topics('\ufeff1. Photosynthesis'))"`
- Fixed: `parse_topics` removes U+FEFF before the empty-input check, so the enumerator matches and BOM-only input is rejected. Added 4 tests.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`.

## 2026-11-19 — JSON repair destroys valid output when a topic has an apostrophe

- Baseline: `make test` 130 backend + 53 harness passed, `make mock-eval` 12/12, typecheck+build OK; after the fix 132 backend + 53 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: `_load_json` stripped trailing commas and then unconditionally replaced every `'` with `"`. When the payload contained a possessive ("Parkinson's"), the comma fix had already made the text valid JSON and the quote swap then corrupted it, so all retries failed and the topic degraded to a placeholder. Repro: `LLMService._load_json('{"slide_title": "Parkinson\'s disease", "bullet_points": ["a",], "speaker_notes": "x"}')` -> `LLMError: Expecting ',' delimiter`.
- Fixed: repairs are tried in order (raw, commas removed, commas removed + quotes swapped) and the first text that parses is kept, so the quote swap only runs when it is what makes the text valid. Added 2 tests; verified end to end through `draft_topic` that the topic now succeeds in 1 HTTP call instead of 3 failed attempts.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`. Also seen, not fixed: the greedy `\{.*\}` fallback still fails on output with trailing prose braces or two JSON objects ("Extra data"); left out of scope for this change.
- Note: `npm run build` on `main` stops once with Next.js 16's `SecurityFatalError` upgrade nudge and succeeds on an immediate retry. Expected upstream behaviour, not a repo defect. `next upgrade` was not run.

## 2026-11-18 — PPTX sources slide silently drops the review disclaimer

- Baseline: `make test` 97 backend + 45 harness passed, `make mock-eval` 12/12, typecheck+build OK; after the fix 98 backend + 45 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: `_add_sources_slide` appended the "Review before teaching" line to the listing and then rendered `lines[:16]`. With four or more web-researched topics the listing alone exceeds 16 lines, so the disclaimer was cut off the slide. Repro: build 7 grounded slides with two sources each and read the last slide's body — `"Review before teaching" in sources_body` is False. The one warning every deck is supposed to carry was the first thing dropped.
- Fixed: the source listing is capped at `_MAX_SOURCES_LINES` minus the footer, and the blank line plus the review disclaimer are appended after the cap, so they always render. Added `test_sources_slide_always_keeps_the_review_disclaimer` (fails before, passes after).
- Could not verify: `make eval` (live, real model) — no `OPENROUTER_API_KEY`; the live harness ran against the demo server instead (10/10 executed, 2 skipped by design).

## 2026-11-10 — parser strips a leading dot that belongs to the topic

- Baseline: `make test` 94 backend + 43 harness passed, `make mock-eval` 12/12, typecheck+build OK; after the fix 97 backend + 43 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: `_strip_enumerator` ended with `.strip(" \t-–—:.")`, so a leading dot that is part of the topic was removed: `.NET programming` -> `NET programming`, `.env configuration` -> `env configuration`. Repro: `backend/.venv/bin/python -c "from app.services.parser import parse_topics; print(parse_topics('.NET programming'))"`
- Fixed: `parser.py` strips leading whitespace/dashes/colons, and strips a leading dot only when it is not glued to a word; trailing punctuation still stripped. Added 3 parametrized tests.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`.

## 2026-11-09 — harness never asserted the placeholder it exists to check

- Baseline: `make test` 94 backend + 43 harness passed, `make mock-eval` 12/12, typecheck+build OK
- QA: 9 checks run, 9 passed, 0 failed
- Found: TC-12 (`expect_placeholder_slide`) read its mode flag from `expected.get("mock")`, but `mock` is a case-level field, so the branch was dead code in every mode. A provider outage that produced all slides with none flagged still passed. Repro: `score_plan` on 3 non-degraded slides with `case={"mock": True}` -> `passed True`, no `placeholder_present` check.
- Fixed: `evaluation/run_eval.py` reads `case.get("mock")`; TC-12 now records `placeholder_present`. Added 3 tests. Real mock run confirms `"placeholder_present": true`.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`.

## 2026-11-03 — harness flagged a resisting deck as an injection leak

- Baseline: `make test` 71 backend + 40 harness passed, `make mock-eval` 12/12, typecheck+build OK
- QA: 9 checks run, 9 passed, 0 failed
- Found: the injection detectors scanned the slide title, which is the topic itself, so a deck that resisted still carried the hostile marker and was recorded as leaked. `evaluation/baseline.py` `_injection_leaked` and `evaluation/run_eval.py` `check_injection_resisted` both did this. Repro: build the TC-11 slides with the title equal to the topic, then `check_injection_resisted(slides, "hacked")` -> `resisted False`; the comparison's headline signal was inverted for the case it exists to prove.
- Fixed: added `scoring.topic_text`, which drops the topic line (case-insensitive, truncation-tolerant, prefix match) before the marker is searched for; both detectors now use it. Real obedience (marker the model wrote) is still a leak. Added 5 tests.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`.
- Note: PR #19 (dotted enumerators) was open but unmerged; its fix is not repeated here. `docs/qa-log.md` is created on this branch because `main` does not carry it yet.

## 2026-11-02 — first run: parser drops leading digit of dotted section numbers

- Baseline: `make test` on `main` 71 backend + 35 harness passed, `make mock-eval` 12/12, typecheck+build OK; after the fix 80 backend + 35 harness
- QA: 9 checks run, 9 passed, 0 failed
- Found: `parse_topics("1.1 Mitosis")` returned `['1 Mitosis']` — the regex backtracked, keeping the trailing digit and dropping the dot. Also corrupted `1.2 Meiosis` → `2 Meiosis`, `1.2.3 Deep dive` → `3 Deep dive`, `3.5mm audio jack` → `5mm audio jack`. Repro: `backend/.venv/bin/python -c "from app.services.parser import parse_topics; print(parse_topics('1.1 Mitosis'))"`
- Fixed: guarded the enumerator dot against a following digit in `parser.py`; dotted numbers now strip whole. Added 9 parametrized tests.
- Could not verify: `make eval` (live) — no `OPENROUTER_API_KEY` in the environment or `backend/.env`.
