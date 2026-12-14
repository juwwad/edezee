# AGENTS.md

Guidance for any agent working in this repository. Read this before changing code.

## What this is

Edezee turns a course syllabus into a PowerPoint deck. FastAPI backend in
`backend/`, Next.js frontend in `frontend/`, evaluation harness in `evaluation/`.

The project was built in a five-day sprint. `memory.md` in the repo root holds the
current sprint state. `proposal.md`, `requirements.md`, `architecture.md`,
`design.md`, and `rules.md` are the original specification and are authoritative
on intent. `docs/` holds the as-built documentation. Scope is versioned: the v2
scope change is decided in `docs/adr/0001-v2-workspace-scope.md`, which
supersedes the v1 non-goals (chat, accounts, persistence are now in scope).

## Commands

```bash
# Backend
cd backend
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
./.venv/bin/python -m pytest              # must stay green
./run.sh                                  # serve on :8000 (Windows: .\run.ps1)

# Frontend
cd frontend
npm install
npx tsc --noEmit                          # typecheck
npm run build                             # production build
npm run dev                               # serve on :3000

# Evaluation (run from the repo root)
backend/.venv/bin/python evaluation/run_eval.py --mode mock    # 12/12, no API key
backend/.venv/bin/python evaluation/run_eval.py --mode live    # needs a running server
backend/.venv/bin/python evaluation/baseline.py                # needs OPENROUTER_API_KEY
```

`make help` lists the same tasks.

## Rules that are not negotiable

- **Secrets.** Never commit `.env`, `.env.local`, or any real key. Configuration is
  environment-only. `.env.example` files ship with empty values.
- **No silent failures.** If a step fails, it must be counted and surfaced. A
  failure the user cannot see is a bug, not a fallback.
- **Tests exercise real code.** Do not mock the pipeline, the parser, the
  validator, or the PPTX writer. Scripted HTTP transports are the only acceptable
  mock, and only at the network boundary.
- **Scope is versioned.** `docs/adr/0001-v2-workspace-scope.md` decides what is
  in and out of scope. Do not add work outside the current ADR and the open
  `roadmap` issues. The v2 non-goals (`requirements.md` §5) still rule out a
  general chatbot, a theme editor, LMS integration, real-time collaboration and
  billing.
- **Semantic commits.** `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`.

## Architecture invariants

Breaking any of these silently degrades quality, and the tests may still pass.

1. **One model call per topic.** Never batch a whole syllabus into one prompt. The
   baseline comparison in `evaluation/baseline.py` is the evidence for why.
2. **A deck always finishes.** A topic that fails all retries becomes a flagged
   placeholder slide. It never aborts the run.
3. **Research is optional.** Clearing `TAVILY_API_KEY` must leave the product
   working, with slides tagged `model-knowledge`.
4. **Provenance is recorded per slide.** `grounding` is `research`,
   `model-knowledge`, or `placeholder`, and it is always set.
5. **HTTP clients are pooled.** `LLMService._http()` and `ResearchService._http()`
   reuse one client. Creating a client per call adds a TLS handshake per topic.
6. **Bullets are trimmed, never rejected.** Overflow past 5 bullets is trimmed by a
   validator. Do not reintroduce `max_length` on `bullet_points`.

### v2 invariants (from ADR 0001)

7. **Per-user isolation.** Every conversation, deck and stored key is scoped to
   one user; no query may return another user's data.
8. **Keys are encrypted at rest.** A BYO provider key is encrypted, never logged,
   never returned to the browser, and revocable. Secrets live in the platform
   secret store, never in the repo or the client bundle.
9. **Every slide names its model.** v2 adds which model produced a slide,
   alongside the existing `grounding` value - never instead of it.

## Daily-run conventions (append-only)

Daily automation runs used to collide on shared files. Two rules keep merges clean:

- **QA logs are one file per run.** Write `docs/qa-log/YYYY-MM-DD-<slug>.md`.
  Never edit `docs/qa-log.md` (frozen) or another run's entry.
- **Regression tests are one module per run.** Add
  `backend/tests/test_<area>_qa_<YYYY_MM_DD>_<slug>.py` instead of appending to
  a shared file such as `test_parser.py`. `test_parser.py` stays for the
  long-lived parser cases only.

Before opening a PR, merge `origin/main` and confirm the PR reports
`mergeable: clean`.

## Where to make a change

| Change | File |
| --- | --- |
| New syllabus format (numbering, headers) | `backend/app/services/parser.py` + a new `tests/test_parser_qa_<date>_<slug>.py` |
| Prompt or JSON contract | `backend/app/services/llm.py` + `tests/test_llm.py` |
| Retry, fallback, or degradation policy | `backend/app/services/pipeline.py` |
| Slide layout, fonts, geometry | `backend/app/services/pptx_service.py` |
| HTTP contract or status codes | `backend/app/main.py` + `tests/test_api.py` |
| UI copy, states, or layout | `frontend/components/` |
| API client or types | `frontend/lib/api.ts` |
| Test cases or rubric | `evaluation/cases/test_cases.json` + `evaluation/run_eval.py` |

## Before you claim something works

1. Run the command and read the raw output, including the exit code.
2. Confirm the artifact exists. "The deck generated" means the file opens and its
   slide text was printed, not that a request returned 200.
3. Ask what would make your claim false, then test that.

`evaluation/run_eval.py --mode mock` is the quality gate. It needs no API key and
must pass 12/12. If it fails, treat that as the top priority.

## Known environment quirks

- `next-env.d.ts` is gitignored and generated by `next build`. `npx tsc --noEmit`
  can fail before the first build. Expected, not a regression.
- `--mode live` needs `OPENROUTER_API_KEY` and network access. Without it, use
  `--mode mock` and say so rather than reporting a failure.
- The frontend reads `NEXT_PUBLIC_API_BASE_URL` and builds fine without a running
  backend.
- There is no CI. Local checks are the only gate, so run them properly.
