# QA log — 2026-12-19 — sources slide, mixed provenance

## Defect

`_sources_listing` in `backend/app/services/pptx_service.py` decides what the
Sources & Method slide says from each slide's `sources` list. When **at least
one** slide had a URL, it listed only those slides and silently dropped any
research-grounded slide that recorded no URL. A reader saw `Slide 1: <url>`
and concluded the deck's other research slide was not researched, while that
slide's badge still said `research`.

The all-empty case was already fixed (issue #44): a deck whose research slides
all lack URLs prints "Web research was used … but no source URLs were
recorded." The mixed case fell through that branch because `grounded` was
non-empty.

## Evidence (before)

```
Slide1:
    http://a
Review before teaching: ...
```
Slide 2 was `Grounding.RESEARCH` with `sources=[]` and was not mentioned.

## Fix

After listing the slides that have URLs, append one line when research-grounded
slides recorded no URL:

> `N research-grounded slide(s) recorded no source URL.`

The all-empty and model-knowledge branches are unchanged.

## Verification

- `make test` → **211 passed** (207 baseline + 4 new).
- New module `test_pptx_qa_2026_12_19_sources_mixed.py`: the two mixed-case
  tests fail on the pre-fix code and pass after; the two guard tests (#44
  all-empty, model-knowledge) pass both ways.
- `make mock-eval` → **12/12**.

## Not verified

Live mode (needs `OPENROUTER_API_KEY` and network). Not exercised this run.
