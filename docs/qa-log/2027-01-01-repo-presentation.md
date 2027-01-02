# 2027-01-01 — repository presentation: description, license, contribution route

- Baseline: `cd backend && ./.venv/bin/python -m pytest` all passed, `pytest evaluation/harness_tests` all passed, `make mock-eval` 12/12, `npm run build` and `tsc --noEmit` exit 0 (run before and after the change)
- QA: 8 checks run, 8 passed, 0 failed
- Checked: every relative link and heading anchor in README, docs/README, CONTRIBUTING, SECURITY and CODE_OF_CONDUCT resolves (script over the markdown, not by eye); the six badge URLs return 200; the two README screenshots serve at the right byte size from `raw.githubusercontent.com` after push; the issue-form YAML parses and uses valid block types; the rendered GitHub page embeds both images; every factual claim added to the README was re-verified in the source (`models.py` `MAX_BULLETS_PER_SLIDE`, `pptx_service` 16:9 + notes, `main.py` SSE + base64, `baseline.json`, `eval_results_live.json`)
- Found: the repo had no description, no topics, no license and no community files, so GitHub showed an empty About panel and "no license"
- Found: `README` had no screenshot and no contribution route; test counts were deliberately unquoted after e1cfbcb, so the new text does not quote them
- Fixed: README restructured (badges, screenshots, contents, how it works, quality gate, roadmap, doc map); added `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `.github/ISSUE_TEMPLATE/*`, `.github/PULL_REQUEST_TEMPLATE.md`, `docs/README.md`, `docs/assets/screenshot-{input,result}.png`
- Could not verify: repository description, topics and social preview need `administration: write`; the available GitHub App and PAT tokens return `403 Resource not accessible by integration`, so those stay a manual step
