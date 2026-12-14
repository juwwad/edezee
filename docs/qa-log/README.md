# QA log entries

One file per daily run: `YYYY-MM-DD-<slug>.md`. Create a new file; never edit an
existing entry or the frozen `docs/qa-log.md`. Two branches that add separate
files never conflict.

Keep the same shape every run:

```markdown
# YYYY-MM-DD — <one-line scope>

- Baseline: `make test` <n> backend + <n> harness passed, `make mock-eval` 12/12, build/typecheck exit codes
- QA: <n> checks run, <n> passed, <n> failed
- Found: <one line per defect, with the repro command>
- Fixed: <one line, or "none">
- Could not verify: <one line, or "none">
```

Under 15 lines. Facts and commands only; no narrative.
