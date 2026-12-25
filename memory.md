# Edezee - Project State & Memory

## Status
- **Phase:** v2 - public beta. v1 is complete and shipped.
- **Scope:** v2 adds a chat-first workspace, accounts, persistence and
  bring-your-own model. Decision + non-goals: `docs/adr/0001-v2-workspace-scope.md` (#57).
- **Quality gate (green, 2026-12-25):** 220 backend + harness tests,
  `make mock-eval` 12/12, frontend build OK, `tsc --noEmit` OK, `npm run lint` OK.

## Roadmap (epics)
- **#54** Chat-first workspace (UI). **#55** Public beta launch readiness.
  **#56** Model connectivity (BYO provider, API, MCP).
- Children #58-#82 are unblocked (ADR #57 merged); respect each Dependencies section.

## Invariants
- Unchanged: one model call per topic; a deck always finishes; research optional;
  `grounding` always set; HTTP clients pooled; bullets trimmed, never rejected.
- v2: per-user isolation; BYO keys encrypted at rest and revocable; every slide
  names its producing model alongside `grounding`.
- v1 basics: sequential pipeline, 12-case eval harness, baseline comparison.

## Next Immediate Steps
1. **#61 shell in progress.** Tokens (#111) + frame (#119) + Cmd/Ctrl+K palette
   (this run) are on `main`. Still open: sidebar nav once #63/#64/#67 exist;
   slide-preview right rail (needs #65); sidebar-state persistence (needs a
   hydration-safe store); screenshots at 4 widths + Lighthouse/axe.
2. `#68` keyboard/ARIA polish may run alongside UI issues.
3. Sonar `main` has only the two `githubactions:*` findings on
   `.github/workflows/python-app.yml`, tracked on #60 (workflow edits = human).
4. Keep `make mock-eval` at 12/12.

## Authoritative docs
`requirements.md` §5, `design.md` §5-§6, `architecture.md`, `rules.md`,
`docs/adr/0001-v2-workspace-scope.md`.

## Open threads (2026-12-25)
- `main` has no open PRs (all merged through #119); worktree is clean.
- #44 is **already fixed on `main`** (via #117); #6 = managed-proxy/team config
  (HTTP 403) and #60 = workflow edits - both human, not code fixes.

## Last run (2026-12-25)
Baseline green (220 tests, mock-eval 12/12, build/tsc/lint 0). No actionable
defect issue, so shipped the #61 command-palette slice:
`frontend/components/CommandPalette.tsx` (accessible combobox dialog, filter,
Arrow/Home/End/Enter/Esc, aria-activedescendant, focus restore) rendered by
`AppShell.tsx`; Cmd/Ctrl+K toggles it, header "Commands ⌘K" button opens it.
Commands come from AppShell props (`onNewDeck`, `onDownload`, `onCancel`) so the
React-Compiler lint does not trace refs; `page.tsx` passes them.
Verified in a real production build (`next start`) with the browser: trigger
opens the palette, typing filters, running "Focus syllabus input" closes it and
focuses the textarea. Cmd/Ctrl+K keypress itself not exercised (no key tool).
Branch `feat/61-command-palette`.
