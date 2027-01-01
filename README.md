# Edezee

[![CI](https://github.com/juwwad/edezee/actions/workflows/python-app.yml/badge.svg)](https://github.com/juwwad/edezee/actions/workflows/python-app.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](backend/requirements.txt)
[![Next.js 16](https://img.shields.io/badge/Next.js-16-000000.svg)](frontend/package.json)
[![Evaluation gate](https://img.shields.io/badge/evaluation%20gate-12%2F12-brightgreen.svg)](evaluation/cases/test_cases.json)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

**Turn a course syllabus into a researched, ready-to-teach PowerPoint deck.**

Paste your topics. Edezee researches each one, drafts slide content with speaker
notes, and hands back a `.pptx` file you can open in PowerPoint, Keynote, or
Google Slides. No design work, no prompt engineering, no copy-paste between a
chat window and a slide editor.

```
Syllabus topics  ->  research  ->  draft per topic  ->  .pptx with speaker notes
```

![The Edezee workspace: a deck title, four syllabus topics and a depth toggle above the Generate presentation button](docs/assets/screenshot-input.png)

---

## Contents

- [Who this is for](#who-this-is-for)
- [The problem it removes](#the-problem-it-removes)
- [How it works](#how-it-works)
- [Run it in three steps](#run-it-in-three-steps)
- [What you get](#what-you-get)
- [How to tell whether to trust a slide](#how-to-tell-whether-to-trust-a-slide)
- [Quality gate](#quality-gate)
- [Project layout](#project-layout)
- [Configuration](#configuration)
- [Deploy](#deploy)
- [Verify it works](#verify-it-works)
- [Status and roadmap](#status-and-roadmap)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Limits](#limits)
- [License](#license)

## Who this is for

A teacher or instructional designer who has to produce a slide deck for a course
they did not write, or who is rebuilding an old deck for a new term. They know
their subject. They do not want to spend an afternoon on formatting.

## The problem it removes

Producing a 12-topic deck by hand means roughly: read the syllabus, research each
topic, decide what belongs on a slide, write bullets, write speaker notes, then
format everything consistently. That is the work Edezee does. The teacher keeps
the judgement: reviewing content, correcting emphasis, and deciding what to teach.

## How it works

Six stages, and only one of them talks to a model per slide:

| Stage | What happens | Where |
| --- | --- | --- |
| 1. Parse | Syllabus text becomes an ordered topic list. Numbering, bullets, week headers and Markdown markers are all understood. | `backend/app/services/parser.py` |
| 2. Research *(optional)* | Each topic gets one Tavily search; the snippets and URLs are attached to that topic. With no key this stage is skipped and slides are marked `model-knowledge`. | `backend/app/services/research.py` |
| 3. Draft | **One model call per topic.** The reply must satisfy a JSON contract; malformed JSON is repaired, then retried. | `backend/app/services/llm.py` |
| 4. Validate | Bullets are trimmed to five, the title must be non-empty, speaker notes must exist. Overflow is trimmed, never rejected. | `backend/app/services/pipeline.py` |
| 5. Assemble | Structured slides become a 16:9 `.pptx` in memory, with speaker notes on every slide and a sources slide. | `backend/app/services/pptx_service.py` |
| 6. Report | Stage events stream to the browser over SSE; the `.pptx` then arrives base64-encoded. Per-slide grounding, model and warnings are in the run report. | `backend/app/main.py` |

Four behaviour promises follow from that design, and the test suite enforces them:

- **A deck always finishes.** A topic that fails every retry becomes a flagged
  placeholder slide. It never aborts the run.
- **Research is optional.** Clearing `TAVILY_API_KEY` leaves the product working.
- **Provenance is recorded per slide.** `grounding` is `research`,
  `model-knowledge` or `placeholder`, and it is always set.
- **Batching is refused on purpose.** One prompt for a whole syllabus is measurably
  worse; `evaluation/baseline.py` is the evidence, and it is reproducible.

## Run it in three steps

You need Python 3.10+, Node.js 18+, and an OpenRouter API key
(https://openrouter.ai/keys). A Tavily key (https://tavily.com) is optional and
improves grounding.

### 1. Start the backend

```bash
cd backend
cp .env.example .env          # then edit .env and set OPENROUTER_API_KEY
./run.sh                      # creates a venv, installs deps, serves on :8000
```

On Windows, `run.sh` is a bash script and `python3` may not exist. Use the
PowerShell equivalent instead — it does the same thing with the Windows venv
layout (`Scripts\`):

```powershell
cd backend
Copy-Item .env.example .env   # then edit .env and set OPENROUTER_API_KEY
.\run.ps1                     # creates a venv, installs deps, serves on :8000
```

### 2. Start the frontend

In a second terminal:

```bash
cd frontend
cp .env.example .env.local    # defaults already point at http://localhost:8000
npm install
npm run dev                   # serves on :3000
```

### 3. Open it

Go to http://localhost:3000, paste your topics, and press **Generate presentation**.
When the deck is ready, press **Download .pptx**.

> First run of `./run.sh` takes a minute while it installs dependencies. After
> that it starts in about two seconds.

### One-command start (optional)

```bash
make dev        # starts both services; Ctrl-C stops both
```

`make` is not installed by default on Windows. There, start the two services in
separate terminals (`.\run.ps1` and `npm run dev`), or use Docker
(`docker compose up --build`).

---

## What you get

![A finished run: the download button, the provenance legend, and slide one with its speaker notes](docs/assets/screenshot-result.png)

| Output | Detail |
| --- | --- |
| Title slide | Deck title, 44pt, plus the depth you chose |
| Content slides | One per topic, 3–5 bullets, 24pt minimum body text |
| Speaker notes | 2–4 sentences of teaching guidance per slide |
| Sources slide | Links for every web-researched slide |
| Run report | Slides generated, degraded slides, latency, warnings |

Slide geometry is fixed at 16:9 with Arial and a 24pt floor for body text so the
deck is readable in a lecture hall. Layout options are deliberately not exposed —
one reliable template beats a settings panel nobody wants to learn.

## How to tell whether to trust a slide

Every slide in the web UI is tagged:

| Tag | Meaning |
| --- | --- |
| **Web-researched** | Content came from live search results. Sources are listed. |
| **Model knowledge** | No search was used or it failed. Content is the model's own. |
| **Needs review** | Generation failed for that topic. The slide is a flagged placeholder. |

A deck always finishes. If one topic fails, you get a placeholder slide and a
warning — not a failed run.

## Quality gate

The same checks run locally, through `make test` / `make mock-eval`, and on every
pull request:

| Check | Command | Current state |
| --- | --- | --- |
| Backend suite | `cd backend && ./.venv/bin/python -m pytest` | green |
| Harness suite | `backend/.venv/bin/python -m pytest evaluation/harness_tests` | green |
| Evaluation gate | `backend/.venv/bin/python evaluation/run_eval.py --mode mock` | 12/12 cases, no API key needed |
| Frontend | `cd frontend && npm run build && ./node_modules/.bin/tsc --noEmit` | clean build, clean typecheck |

Exact test counts are deliberately not quoted: they drift with every test change,
and a stale number in a document is itself a bug. The gate that has to hold is a
green suite and 12/12, not a particular number.

The mock evaluation is the quality gate: twelve real syllabus shapes replayed
through the pipeline with a scripted provider, so reliability is reproducible
offline. `--mode live` runs the same twelve cases against a real model; the last
live run passed 10/10 scored cases at a 30.7 s median and 47.2 s p95, with two
cases deliberately skipped (one would spend 40 model calls, one needs a scripted
provider outage). Recorded in `evaluation/results/eval_results_live.json`.

### Why not one big prompt?

`evaluation/baseline.py` runs the honest comparison against the naive workflow —
paste the whole syllabus into one chat prompt — and scores both sides with the
same rubric. Means over three syllabi of 3, 6 and 12 topics:

| Measure | One-prompt baseline | Edezee |
| --- | --- | --- |
| Every topic got a slide | 0.974 | **1.000** |
| Topic anchoring | **0.910** | 0.890 |
| Specific (no filler) | 0.889 | 0.889 |
| Usable speaker notes | 1.000 | 1.000 |
| Prompt-injection leaks | 1 of 3 runs | **0 of 3 runs** |
| Model calls | **1** | 8 |
| Wall clock | **28 s** | 82 s |

Read it as a trade rather than a win on every row. Batching is faster; per-topic
drafting covers every topic, cannot leak an injected instruction into a deck, and
tells you where each slide came from. The full analysis is in
[`docs/evaluation.md`](docs/evaluation.md) and
[`docs/case-study.md`](docs/case-study.md).

---

## Project layout

```text
edezee/
├── backend/                 FastAPI service: research, drafting, PPTX assembly
│   ├── app/
│   │   ├── config.py        Every tunable, read from the environment
│   │   ├── models.py        Pydantic contracts for each boundary
│   │   ├── main.py          HTTP routes (file, JSON plan, SSE progress)
│   │   └── services/
│   │       ├── parser.py    Syllabus text -> ordered topic list
│   │       ├── research.py  Tavily search with graceful degradation
│   │       ├── llm.py       Drafting with JSON repair and retries
│   │       ├── pipeline.py  Stage orchestration and diagnostics
│   │       └── pptx_service.py  Structured slides -> .pptx bytes
│   ├── run.sh               Start the API (macOS/Linux)
│   ├── run.ps1              Start the API (Windows / PowerShell)
│   └── tests/               backend suite: unit, pipeline, HTTP contract
├── frontend/                Next.js UI: input form, live progress, review
├── evaluation/              12 test cases, harness, baseline comparison
├── docs/                    Architecture, runbook, case study, ADR, QA logs
├── AGENTS.md                Invariants and where-to-change-what
└── Makefile                 `make help` lists every task
```

## Configuration

All configuration is environment-driven. Nothing is hardcoded and `.env` files
are gitignored. See `backend/.env.example` for the full list.

| Variable | Required | Purpose |
| --- | --- | --- |
| `OPENROUTER_API_KEY` | Yes | Model access |
| `OPENROUTER_MODEL` | Yes | Any OpenRouter model id |
| `TAVILY_API_KEY` | No | Enables web research; without it slides use model knowledge |
| `MAX_TOPIC_ATTEMPTS` | No | Retries per topic (default 3) |
| `MAX_TOPICS` | No | Hard cap per request (default 40) |
| `ALLOWED_ORIGINS` | No | CORS allowlist for the frontend |
| `DEMO_MODE` | No | `true` serves sample slides with no API key (demos only) |

### Demo mode

A reviewer who just cloned the repo can press **Generate presentation** and see
the whole product — progress, slide review, the `.pptx` download — without an API
key:

```bash
cd backend && DEMO_MODE=true ./run.sh
```

On Windows (PowerShell):

```powershell
cd backend
$env:DEMO_MODE = "true"
.\run.ps1
```

Demo mode swaps the model call for deterministic sample content and labels every
run with a warning. Content comes from a curated library covering the bundled
sample syllabus and common AI and web-development topics, and it honours the
depth toggle, so High-level and In-depth produce visibly different decks. A topic
outside the library falls back to topic-anchored text rather than filler. Leave
it unset for anything real. The screenshots above were captured in demo mode,
which is why the run panel in the second one says so.

## Deploy

The fastest path is Docker Compose:

```bash
DEMO_MODE=true docker compose up --build   # then open http://localhost:3000
```

Or deploy the two images separately. The one rule that matters: the URL the
browser uses (`NEXT_PUBLIC_API_BASE_URL`) and the API's `ALLOWED_ORIGINS` must
name the same origin, or every request is blocked by CORS.

| Service | Build | Runtime env |
| --- | --- | --- |
| Backend (`backend/Dockerfile`) | — | `OPENROUTER_API_KEY`, `TAVILY_API_KEY` (optional), `ALLOWED_ORIGINS`, `PORT` |
| Frontend (`frontend/Dockerfile`) | `--build-arg NEXT_PUBLIC_API_BASE_URL=<api url>` | `PORT` |

`NEXT_PUBLIC_API_BASE_URL` is baked in at build time, so changing the API URL
requires a frontend rebuild. On a managed host (Render, Fly, Railway, Vercel),
set the same variables in the dashboard and point `ALLOWED_ORIGINS` at the UI's
public URL.

Both images are hardened: they install dependencies from a lock file with
integrity checks (`backend/requirements.lock`, `package-lock.json`), refuse
package install scripts, and run as a non-root user. To bump a backend
dependency, edit `backend/requirements.txt` and regenerate the lock:

```bash
cd backend
pip install pip-tools
pip-compile --generate-hashes --strip-extras -o requirements.lock requirements.txt
```

## Verify it works

Run the backend suite from `backend/`, then the evaluation harnesses from the
repository root (the harness imports `backend/app`, so it must run from the root):

```bash
(cd backend && ./.venv/bin/python -m pytest)      # backend suite
backend/.venv/bin/python evaluation/run_eval.py --mode mock   # 12 cases, no API key needed
backend/.venv/bin/python evaluation/run_eval.py --mode live   # 12 cases against a running server
```

`make test` and `make mock-eval` wrap the first two correctly.

## Status and roadmap

v1 is complete and shipped: one request in, one reviewed deck out. v2 is moving
toward a public beta with a chat-first workspace, accounts, persistence and
bring-your-own model. That scope change is decided in
[`docs/adr/0001-v2-workspace-scope.md`](docs/adr/0001-v2-workspace-scope.md), which
supersedes the v1 non-goals. The v2 non-goals still rule out a general chatbot, a
theme editor, LMS integration, real-time collaboration and billing.

Tracked work sits under three epics:

| Epic | What it covers |
| --- | --- |
| [#54](https://github.com/juwwad/edezee/issues/54) | Chat-first workspace redesign |
| [#55](https://github.com/juwwad/edezee/issues/55) | Public beta launch readiness |
| [#56](https://github.com/juwwad/edezee/issues/56) | Model connectivity (BYO provider, API, MCP) |

## Documentation

| Document | Read it when |
| --- | --- |
| [`docs/README.md`](docs/README.md) | You want the documentation index |
| [`docs/architecture.md`](docs/architecture.md) | You want the data flow, contracts, and trade-offs |
| [`docs/runbook.md`](docs/runbook.md) | You are operating or debugging the system |
| [`docs/case-study.md`](docs/case-study.md) | You want the problem, results, and limitations |
| [`docs/evaluation.md`](docs/evaluation.md) | You want the test set, rubric, and failure analysis |
| [`docs/ai-collaboration.md`](docs/ai-collaboration.md) | You want to know what AI did and what I verified |
| [`docs/adr/`](docs/adr/) | You want the decision behind a scope change |
| [`AGENTS.md`](AGENTS.md) | You are changing code and want the invariants first |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | You want to send a pull request |
| [`SECURITY.md`](SECURITY.md) | You found a vulnerability, or you are handling keys |

Sprint state and per-run QA notes live in `memory.md` and `docs/qa-log/`; the
original specification is `proposal.md`, `requirements.md`, `design.md`,
`architecture.md` and `rules.md` at the repository root.

## Contributing

Issues and pull requests are welcome. The short version: read
[`AGENTS.md`](AGENTS.md), keep the evaluation gate at 12/12, use semantic commit
messages (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`), and never commit a
secret. [`CONTRIBUTING.md`](CONTRIBUTING.md) has the full workflow.

```bash
make install     # backend venv + frontend node_modules
make test        # backend suite + harness suite
make mock-eval   # the 12-case gate, offline
```

## Limits

- Generated content can be wrong. Review before teaching; the tags tell you where
  to look first.
- One deck per request, held in memory. There is no history and no accounts.
- A 12-topic deck takes roughly 1.5–3 minutes and 12–20 model calls.
- The pipeline is sequential by design. Parallel drafting is faster but measurably
  less specific, and speed was not the bottleneck being removed.

## License

[MIT](LICENSE) © 2027 Juwwad.
