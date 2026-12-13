# Edezee - Project Requirements

## 1. Product Overview
Edezee is a dedicated, single-purpose application designed to eliminate the manual bottleneck of converting a raw educational syllabus into a structured, ready-to-teach slide deck. It prevents LLM generalization and token-limit truncation by processing syllabus topics sequentially through a controlled research and drafting pipeline.

## 2. Target User
- **Primary Persona:** Non-developer educators and teachers.
- **Key Pain Point:** Spending hours researching specific definitions for syllabus topics and formatting them into presentation software.
- **UX Expectation:** A streamlined interface with zero requirement for presentation design skills.

### v2 personas (public beta)
- **Returning teacher:** Generates decks repeatedly and wants to reopen, refine
  and re-export yesterday's work instead of starting over.
- **Bring-your-own-model user:** Already pays for OpenRouter, OpenAI, Anthropic
  or Gemini and wants Edezee to run on that key.
- **Anonymous first-time visitor:** Tries one deck before committing to an
  account; needs a clear, low-friction sign-in path.

## 3. Core Features

### v1 - 5-Day Sprint Scope
- **Syllabus Input Interface:** A simple text area where users paste syllabus topics line-by-line.
- **Depth Configuration:** A toggle to select the required depth of the slides (e.g., High-Level Overview vs. In-Depth Technical Definitions).
- **Sequential Processing Engine:** The system parses the syllabus into discrete topics, researching and drafting content for one topic at a time to maintain high factual density.
- **Presentation Compiler:** Programmatic assembly of the researched content into standardized slide layouts (Title, Content Bullet Points, Speaker Notes).
- **Direct Export:** A single-click download of a `.pptx` file.

### v2 - Public Beta Scope
See `docs/adr/0001-v2-workspace-scope.md` for the decision and rationale.
- **Chat-first workspace:** a persistent shell (sidebar, main pane, slide
  preview) where generation reads as a conversation and a deck can be reopened
  and refined before export. The exported `.pptx` geometry and fonts do not
  change.
- **Accounts and per-user isolation:** Google sign-in and email magic links.
  Every conversation, deck and stored key belongs to exactly one user.
- **Persistence:** decks and conversations survive restarts and deploys.
- **Bring-your-own provider:** connect an OpenRouter, OpenAI, Anthropic or Gemini
  key in Settings, validate it, and choose it as the default. Keys are encrypted
  at rest, never returned to the browser, and revocable.
- **Per-slide provenance:** each slide records which model produced it,
  alongside the existing `grounding` value.

## 4. Error Handling & Validation
- **Input Validation:** Reject empty inputs or formats that cannot be parsed into a list of topics.
- **Timeout Management:** Provide live loading states (e.g., "Researching topic 2 of 5...") to prevent user abandonment during the generation pipeline.
- **Graceful Fallbacks:** If a specific topic fails the research phase, the slide is generated with a placeholder and an error log is returned to the user interface.

## 5. Explicit Non-Goals
Scope is versioned. The v1 non-goals (chat, accounts, cloud storage) were
superseded for v2 by `docs/adr/0001-v2-workspace-scope.md`. The current
non-goals, which apply to v2 and later until a new ADR says otherwise:

- No general-purpose AI chatbot. The assistant exists to produce and refine
  decks, not to answer arbitrary questions.
- No slide theme editor or free-form layout editing; Edezee relies on a single,
  clean master template to guarantee formatting stability and accessibility.
- No LMS integration (Canvas, Moodle, Blackboard) for the beta.
- No real-time collaboration or multi-user editing of a deck.
- No billing or paid plans; the free tier and spend caps are rate limits, not
  commerce.