# ADR 0001 - v2 workspace scope: chat, accounts and persistence

- **Status:** Accepted
- **Date:** 2026-12-09
- **Supersedes:** `requirements.md` §5 non-goals ("not a chatbot", "no accounts",
  "no cloud storage") and the `AGENTS.md` rule "No new scope".

## Context

Edezee v1 was a five-day sprint: one form, one syllabus, one downloaded deck.
`requirements.md` §5 and the original `AGENTS.md` deliberately ruled out a chat
interface, user accounts and storage of past decks. That kept the sprint small
and is why v1 shipped on time.

The v2 roadmap (epics #54, #55, #56) changes the product from a local demo into a
public, multi-tenant service. A stranger must be able to sign in, generate a
deck, come back to it, connect the model they already pay for, and be protected
from other users and from runaway cost. Every one of those goals is forbidden by
the v1 non-goals. If the rules are not updated first, the repository's own
documents would reject the first feature PR.

## Decision

Adopt a v2 scope that adds three capabilities and keeps the v1 reliability
guarantees unchanged.

**In scope for v2:**

1. **Chat-first workspace.** A persistent shell (sidebar, main pane, slide
   preview) where generation reads as a conversation and a deck can be
   reopened, inspected and regenerated per slide before export. The exported
   `.pptx` geometry and fonts do not change - `design.md` §5 stays authoritative.
2. **Accounts and per-user isolation.** Google sign-in and email magic links.
   Every conversation, deck and stored key belongs to exactly one user and is
   never readable by another.
3. **Persistence.** Decks and conversations survive restarts and deploys. Model
   connections (bring-your-own provider keys) are stored encrypted at rest,
   never returned to the browser, and revocable.

**Explicitly out of scope for the beta** (the new non-goals):

- No slide theme editor or free-form layout editing; the master template is
  fixed to keep output stable and accessible.
- No LMS integration (Canvas, Moodle, Blackboard) for the beta.
- No real-time collaboration or multi-user editing of a deck.
- No general-purpose chatbot. The assistant exists to produce and refine decks,
  not to answer arbitrary questions.
- No billing or paid plans; the free tier and spend caps are rate limits, not
  commerce.

## Consequences

**What stays invariant.** The v1 reliability rules are untouched and still
govern every v2 change:

1. One model call per topic. Per-slide regeneration is one call for that slide.
2. A deck always finishes; a topic that fails all retries becomes a flagged
   placeholder slide.
3. Research is optional; clearing `TAVILY_API_KEY` leaves the product working
   with slides tagged `model-knowledge`.
4. Provenance is recorded per slide: `grounding` is `research`,
   `model-knowledge` or `placeholder`, and is always set. v2 adds which model
   produced the slide, alongside `grounding`, not instead of it.
5. HTTP clients are pooled.
6. Bullets are trimmed, never rejected.

**New invariants for v2.**

- Per-user isolation: every record is scoped to a user; no query returns another
  user's data.
- Encrypted at rest: BYO provider keys are encrypted, never logged, never sent to
  the browser, and revocable.
- Secrets live in the platform secret store, never in the repo or the client
  bundle.

**Cost of this decision.** Multi-tenancy, auth and persistence are the largest
part of the v2 build and introduce a security surface v1 did not have. That work
is tracked in epics #54, #55 and #56 and their child issues, and gated on this
ADR. The `run_eval.py --mode mock` gate stays green throughout.

## Alternatives considered

- **Stay v1-only.** Rejected: the product goal is a public beta that strangers
  can use and return to, which a stateless form cannot serve.
- **Add chat without accounts/persistence.** Rejected: a public multi-user
  service without isolation leaks one user's decks to another. Auth and
  persistence must land with, or before, public access.
- **Keep the v1 non-goals and add features anyway.** Rejected: it would leave the
  repository's own rules contradicting its roadmap, exactly the problem this ADR
  resolves.

## References

- Epics: #54 (chat-first workspace), #55 (public beta launch), #56 (model
  connectivity).
- This ADR: #57.
- v1 specification: `requirements.md`, `design.md`, `architecture.md`, `rules.md`.
