# 2026-12-20 — daily QA on main @ b9b9f6a, review of PR #111

- Baseline: `make test` 211 backend + 92 harness passed, `make mock-eval` 12/12 (78 slides, 1 degraded), `next build` exit 0, `tsc --noEmit` exit 0.
- QA: 9 checks run on demo mode (`:8021`), 9 passed, 0 failed. Happy path 200 / 37,840 B deck / 4 slides / 2 with notes; diagnostics `topic_count 2, slides 2, degraded 0`; validation 5/5 422 (empty, `{}`, `""`, whitespace, `Syllabus\n---\n===`); 60 topics -> 200 in 0.20 s, `topic_count 40` with warning `Input contained 60 topics; only the first 40 were processed.`; duplicates 3 -> 2; injection 200 / `topic_count 2` / `degraded 0`; SSE 6 `progress` + 1 `done`, 0 `event:` lines, `done` carries `slide_plan`.
- Found: PR #111 (`feat/61-design-tokens-dark-theme`, draft) renders the `ResultPanel` bullet dot invisible. `git show pr111:frontend/components/ResultPanel.tsx | sed -n 390p` -> `bg-accent-surface0`; no `--color-accent-surface0` token exists, so Tailwind emits no rule for it (`main` had `bg-blue-500`).
- Fixed: none on `main` — the defect is inside the open PR, so it was reported on that PR (`pullrequestreview-6430588018`) with the fix `bg-accent`.
- Could not verify: the workspace UI (only route is `frontend/app/page.tsx`), so sign-in / chat / library flows are not testable; dark palette contrast was not measured, only that every token utility resolves.
