# 2026-12-31 — mobile drawer stays reachable when closed

- Baseline: 227 backend + 92 harness tests passed, `make mock-eval` 12/12, `npm run build` exit 0, `tsc --noEmit` exit 0, `npm run lint` exit 0
- QA: 7 checks in `backend/tests/test_frontend_drawer_qa_2026_12_31_inert.py`, 7 passed after the fix, 6 failed before it
- Found: at 390px the closed drawer is `-translate-x-full` but still tabbable and announced — `chromium --headless --window-size=390,844 --dump-dom http://localhost:3100/ | grep '<aside'` gave `<aside id="app-sidebar" aria-hidden="false" ... inert absent>`, so a keyboard user tabbing off the header "Toggle sidebar" button lands on the invisible "New deck"
- Fixed: `frontend/components/AppShell.tsx` sets `inert` + `aria-hidden` on `#app-sidebar` whenever the viewport is below `lg` (1024px) and the drawer is closed; the responsive flag comes from `matchMedia("(min-width: 1024px)")` with a `change` listener and starts `null`, so the first client render matches the server's
- Verified in a browser: same command at 390px now gives `inert=""` and `aria-hidden="true"`; at 1400x900 no `inert` and `aria-hidden="false"`
- After: 234 backend + 92 harness tests passed, 12/12 mock eval, build/tsc/lint exit 0
- Could not verify: real Tab-key traversal and a screen-reader pass — only `chromium --headless --dump-dom` is available here, no Playwright/CDP; focus is not yet moved into the drawer when it opens, and the page behind an open drawer is still tabbable (both left for #68)
