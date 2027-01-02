# 2027-01-02 - result panel dropped sources past the third

## Defect

`frontend/components/ResultPanel.tsx` rendered `slide.sources.slice(0, 3)` with
no "and N more" hint. A slide can carry four sources, so the review screen -
the place a teacher decides whether to trust a slide - showed less provenance
than the API returned.

## Evidence the API delivers more than three

```
$ backend/.venv/bin/python -c "from app.config import Settings; print(Settings().tavily_max_results)"
4
$ backend/.venv/bin/python -c "from app.services.research import ResearchService as R; print(len(R._normalise({'answer':'a','results':[{'url':'u%d'%i,'content':'c'} for i in range(4)]}).sources))"
4
```

`research.py` keeps every distinct result URL, `pipeline.py:264` copies the whole
bundle onto the slide, and the client type (`lib/api.ts`) exposes `sources:
string[]` in full. Only the component truncated, silently.

## Fix

`slide.sources.map(...)` - render every source. No backend, contract or deck
change. `pptx_service.py:165` still caps the deck's sources page at three; that
is a 16-line layout budget (`_MAX_SOURCES_LINES`), not a review surface, and
`design.md` §5 keeps deck geometry fixed.

## Verification

- New `backend/tests/test_frontend_qa_2027_01_02_result_sources.py`: three
  checks. The cap check fails on the previous component
  (`caps the source list at [3] while a slide can carry 4 sources`) and passes
  after. The other two pin the contract: `ResearchService._normalise` keeps four
  distinct URLs, and the component still maps over `slide.sources`.
- Gates after the change: `make test` 246 backend + `make mock-eval` 12/12,
  `npm run build`, `tsc --noEmit`, `npm run lint` all exit 0. Baseline before
  the change was the same, minus the three new tests.

## Not verified

No browser run: comparing the rendered list against the API payload needs a
running backend with `TAVILY_API_KEY`, which this environment does not have.
