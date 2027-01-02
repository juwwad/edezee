# Contributing to Edezee

Thanks for looking. This project has a small set of rules that keep deck quality
from silently degrading, and every one of them is checkable locally. Read
[`AGENTS.md`](AGENTS.md) before your first change: it is the short version of
everything below.

## Set up

```bash
# Backend
cd backend
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
./.venv/bin/python -m pytest          # backend suite, no API key needed

# Frontend (second terminal)
cd frontend
npm install
npm run build && ./node_modules/.bin/tsc --noEmit
```

`make install` does both. A `.env` is only needed to run the app against a real
model; the test suite and the mock evaluation need no keys.

## Before you open a pull request

Run the gates and read the output, not just the exit code:

```bash
make test        # backend suite + evaluation harness suite
make mock-eval   # 12/12. If this fails, nothing else matters
cd frontend && npm run build && ./node_modules/.bin/tsc --noEmit
```

- **`make mock-eval` must stay at 12/12.** Treat a failure as the top priority.
- **Tests exercise real code.** Do not mock the pipeline, the parser, the
  validator or the PPTX writer. A scripted HTTP transport is the only acceptable
  mock, and only at the network boundary.
- **No silent failures.** If a step fails it must be counted and surfaced. A
  failure the user cannot see is a bug.
- **Never commit a secret.** Configuration is environment-only; `.env` files are
  gitignored and `.env.example` files ship with empty values. See
  [`SECURITY.md`](SECURITY.md).

## Architecture invariants

Breaking one of these degrades quality even when the tests still pass:

1. One model call per topic. Never batch a whole syllabus into one prompt.
2. A deck always finishes: a topic that fails all retries becomes a flagged
   placeholder slide.
3. Research is optional. Clearing `TAVILY_API_KEY` must leave the product working.
4. `grounding` is recorded on every slide: `research`, `model-knowledge` or
   `placeholder`.
5. HTTP clients are pooled (`LLMService._http()`, `ResearchService._http()`).
6. Bullets are trimmed to five, never rejected. Do not reintroduce `max_length`
   on `bullet_points`.

## Where a change goes

| Change | Files |
| --- | --- |
| New syllabus format (numbering, headers) | `backend/app/services/parser.py` plus a new parser test module |
| Prompt or JSON contract | `backend/app/services/llm.py` and `backend/tests/test_llm.py` |
| Retry, fallback or degradation policy | `backend/app/services/pipeline.py` |
| Slide layout, fonts, geometry | `backend/app/services/pptx_service.py` |
| HTTP contract or status codes | `backend/app/main.py` and `backend/tests/test_api.py` |
| UI copy, states or layout | `frontend/components/` |
| API client or types | `frontend/lib/api.ts` |
| Test cases or rubric | `evaluation/cases/test_cases.json` and `evaluation/run_eval.py` |

## Commits and branches

Semantic commit messages: `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`. One
logical change per commit.

New regression tests go in their own module rather than at the end of a shared
file, so parallel branches do not conflict:

- Backend: `backend/tests/test_<area>_qa_<YYYY_MM_DD>_<slug>.py`
- QA notes: `docs/qa-log/YYYY-MM-DD-<slug>.md` (one file per run; never edit
  `docs/qa-log.md` or another run's entry)

Before opening a pull request, merge `origin/main` into your branch and confirm
the pull request reports `mergeable: clean`.

## Scope

What is in scope is decided by
[`docs/adr/0001-v2-workspace-scope.md`](docs/adr/0001-v2-workspace-scope.md) and
the open issues. The v2 non-goals still rule out a general chatbot, a theme
editor, LMS integration, real-time collaboration and billing. If a feature needs
a new decision, write an ADR in `docs/adr/` first.

## Reporting a bug

Open an issue with the syllabus shape that triggered it (redact anything private),
the depth setting, and whether research was on. `Demo mode` steps plus the exact
command reproduce most reports without an API key:

```bash
cd backend && DEMO_MODE=true ./run.sh
```

## Code style

Python: PEP 8, type hints on public functions, no new dependency without a reason.
TypeScript: strict mode, no `any`, extend the types in `frontend/lib/api.ts`
rather than casting. Comments explain intent and constraints; they do not narrate
the diff.

## License

Contributions are accepted under the [MIT license](LICENSE).
