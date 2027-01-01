<!--
Thanks for the pull request. Keep this short: what changed, how you checked it.
-->

## What this changes

<!-- One paragraph. What behaviour is different after this PR? -->

## Why

<!-- Link the issue: Closes #123. Or explain the problem if there is no issue. -->

## How it was checked

<!-- Paste the real commands and their results. "Tests pass" is not a result. -->

```text
$ make test
$ make mock-eval
$ cd frontend && npm run build && ./node_modules/.bin/tsc --noEmit
```

## Invariants

Tick anything that touches a non-negotiable rule (see `AGENTS.md`):

- [ ] One model call per topic is preserved
- [ ] A deck still finishes when a topic fails (placeholder, not abort)
- [ ] Web research is still optional; slides degrade to `model-knowledge`
- [ ] `grounding` is set on every slide
- [ ] HTTP clients stay pooled
- [ ] Bullets are trimmed, not rejected
- [ ] No secret, key or `.env` content is included

## Notes for the reviewer

<!-- Optional: what you are unsure about, what you deliberately did not do. -->
