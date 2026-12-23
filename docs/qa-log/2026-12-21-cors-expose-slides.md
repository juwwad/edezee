# QA log — 2026-12-21 — CORS drops `X-Edezee-Slides`

## Defect

`POST /api/v1/generate` sets three custom response headers and declared its own
`Access-Control-Expose-Headers` listing all three. Starlette's `CORSMiddleware`
builds that header from its `expose_headers` argument and **overwrites** the
route's value, so on any request that carries an `Origin` — that is, every
browser request from the UI — `X-Edezee-Slides` was missing from the expose
list and `response.headers.get("X-Edezee-Slides")` returned `null`.

The exposed-header list was defined twice and the route's copy silently lost.

## Evidence (before, real server, `DEMO_MODE=true`)

```
$ curl -s -o /dev/null -D - -X POST http://127.0.0.1:8124/api/v1/generate \
    -H 'Content-Type: application/json' -H 'Origin: http://localhost:3000' \
    -d '{"syllabus_text":"1. Mitosis\n2. Meiosis"}'
x-edezee-slides: 2
access-control-expose-headers: Content-Disposition, X-Edezee-Diagnostics
```

The header is on the wire but not exposed, so browser JavaScript cannot read it.

## Fix

Add `X-Edezee-Slides` to `expose_headers` in `create_app` and delete the
route-level `Access-Control-Expose-Headers`. One source of truth.

## Evidence (after, same command against the fixed tree)

```
x-edezee-slides: 2
access-control-expose-headers: Content-Disposition, X-Edezee-Diagnostics, X-Edezee-Slides
```

## Verification

- `make test` → **214 passed** (211 baseline + 3 new).
- New module `test_api_qa_2026_12_21_cors_expose.py`: the two `Origin` tests
  fail on the pre-fix `main.py` and pass after; the no-`Origin` guard test
  passes both ways.
- `make mock-eval` → **12/12**.
- Frontend untouched; `npm run build` and `tsc --noEmit` both exited 0 on this
  tree earlier in the run.

## Not verified

A real browser fetch from `localhost:3000`. The evidence is the response header
a browser enforces CORS on, not a DOM read; no browser was driven this run.
