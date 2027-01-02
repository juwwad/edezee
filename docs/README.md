# Edezee documentation

Start with the [README](../README.md) if you have not run the project yet. This
page is the map for everything else.

## Read by task

| I want to… | Read |
| --- | --- |
| Run the app locally, in Docker, or on a host | [README § Run it in three steps](../README.md#run-it-in-three-steps), [README § Deploy](../README.md#deploy) |
| Understand how a request becomes a deck | [architecture.md](architecture.md) |
| Operate or debug a stuck run | [runbook.md](runbook.md) |
| Change code without breaking quality | [AGENTS.md](../AGENTS.md), [CONTRIBUTING.md](../CONTRIBUTING.md) |
| See the evaluation set, rubric and failure analysis | [evaluation.md](evaluation.md) |
| See the problem, the results and the limitations | [case-study.md](case-study.md) |
| Know what the AI built and what was verified by hand | [ai-collaboration.md](ai-collaboration.md) |
| Know why a scope decision was made | [adr/](adr/) |
| Read the per-run QA notes | [qa-log/](qa-log/), frozen history in [qa-log.md](qa-log.md) |

## Architecture at a glance

```text
Next.js UI (:3000)  --SSE-->  FastAPI (:8000)  -->  parser -> research -> draft -> validate -> pptx
```

One model call per topic, research optional, `grounding` recorded per slide, and a
deck that always finishes. The reasons behind each rule are in
[architecture.md](architecture.md) and [AGENTS.md](../AGENTS.md).

## Source of truth

Documents disagree occasionally, on purpose or by drift. When they do, this is the
order that wins:

1. [adr/0001-v2-workspace-scope.md](adr/0001-v2-workspace-scope.md) for what is in
   scope in v2.
2. `requirements.md` §5 for the non-goals.
3. `AGENTS.md` for the invariants a change must respect.
4. `architecture.md` in this directory for the as-built system.
5. `docs/qa-log/` for what was true on a given day.

The original specification — `proposal.md`, `requirements.md`, `design.md`,
`architecture.md`, `rules.md`, `phases.md` — lives at the repository root and is
authoritative on intent, not on current behaviour.

## Documentation rules

- One file per daily QA run: `qa-log/YYYY-MM-DD-<slug>.md`. Never edit
  `qa-log.md` or another run's entry.
- Screenshots live in [`assets/`](assets/) and are referenced from the README.
- A scope change needs an ADR in `adr/` before the code.
