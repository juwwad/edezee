"use client";

import { useRef, useState } from "react";
import type { Depth } from "@/lib/api";

interface SyllabusFormProps {
  busy: boolean;
  syllabusText: string;
  deckTitle: string;
  depth: Depth;
  onSyllabusTextChange: (value: string) => void;
  onDeckTitleChange: (value: string) => void;
  onDepthChange: (value: Depth) => void;
  onSubmit: (values: { syllabusText: string; depth: Depth; deckTitle: string }) => void;
}

const DEPTH_OPTIONS: Array<{
  value: Depth;
  label: string;
  hint: string;
}> = [
  {
    value: "High-Level",
    label: "High-level overview",
    hint: "Plain-language definitions for a first-time learner.",
  },
  {
    value: "In-Depth",
    label: "In-depth technical",
    hint: "Precise terminology and mechanism-level detail.",
  },
];

const SAMPLE_SYLLABUS = `1. What is retrieval-augmented generation (RAG)?
2. Vector embeddings and similarity search
3. Chunking strategies for documents
4. Evaluating answer faithfulness`;

export default function SyllabusForm({
  busy,
  syllabusText,
  deckTitle,
  depth,
  onSyllabusTextChange,
  onDeckTitleChange,
  onDepthChange,
  onSubmit,
}: Readonly<SyllabusFormProps>) {
  const [localError, setLocalError] = useState<string | null>(null);
  const syllabusRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!syllabusText.trim()) {
      setLocalError("Add at least one syllabus topic before generating.");
      // Move focus to the invalid field so a keyboard or screen-reader user
      // lands on the problem instead of hearing an alert with no way to it.
      syllabusRef.current?.focus();
      return;
    }
    setLocalError(null);
    onSubmit({ syllabusText, depth, deckTitle: deckTitle.trim() });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6" noValidate>
      <div>
        <label htmlFor="deck-title" className="block text-sm font-medium text-fg-muted">
          Deck title <span className="font-normal text-fg-faint">(optional)</span>
        </label>
        <input
          id="deck-title"
          type="text"
          value={deckTitle}
          onChange={(event) => onDeckTitleChange(event.target.value)}
          disabled={busy}
          maxLength={200}
          placeholder="Introduction to Retrieval-Augmented Generation"
          className="mt-2 w-full rounded-control border border-edge-strong bg-surface px-4 py-2.5 text-fg placeholder:text-fg-faint focus:border-accent focus:outline-none focus:ring-2 focus:ring-focus disabled:bg-surface-muted disabled:text-fg-faint"
        />
      </div>

      <div>
        <label htmlFor="syllabus" className="block text-sm font-medium text-fg-muted">
          Syllabus topics
        </label>
        <p className="mt-1 text-sm text-fg-faint">
          Paste one topic per line. Numbering, bullets and week headers are all fine.
        </p>
        <textarea
          id="syllabus"
          ref={syllabusRef}
          rows={10}
          value={syllabusText}
          onChange={(event) => onSyllabusTextChange(event.target.value)}
          disabled={busy}
          aria-invalid={localError ? true : undefined}
          aria-describedby={localError ? "syllabus-help syllabus-error" : "syllabus-help"}
          placeholder={"1. What is Next.js?\n2. Server vs. client components\n3. Data fetching strategies"}
          className="mt-2 w-full resize-y rounded-control border border-edge-strong bg-surface px-4 py-3 font-mono text-sm leading-relaxed text-fg placeholder:text-fg-faint focus:border-accent focus:outline-none focus:ring-2 focus:ring-focus disabled:bg-surface-muted disabled:text-fg-faint"
        />
        <div className="mt-2 flex items-center justify-between">
          <span id="syllabus-help" className="text-xs text-fg-faint">
            Up to 40 topics per deck.
          </span>
          <button
            type="button"
            onClick={() => onSyllabusTextChange(SAMPLE_SYLLABUS)}
            disabled={busy}
            className="text-xs font-medium text-accent underline-offset-2 hover:underline focus:outline-none focus:ring-2 focus:ring-focus focus:ring-offset-2 disabled:text-fg-faint"
          >
            Use a sample syllabus
          </button>
        </div>
      </div>

      <fieldset disabled={busy} className="space-y-3">
        <legend className="text-sm font-medium text-fg-muted">Depth</legend>
        <div className="grid gap-3 sm:grid-cols-2">
          {DEPTH_OPTIONS.map((option) => {
            const selected = depth === option.value;
            return (
              <label
                key={option.value}
                className={`cursor-pointer rounded-panel border p-4 transition ${
                  selected
                    ? "border-accent bg-accent-surface ring-1 ring-accent"
                    : "border-edge bg-surface hover:border-edge-strong"
                } ${busy ? "cursor-not-allowed opacity-70" : ""}`}
              >
                <span className="flex items-center gap-3">
                  <input
                    type="radio"
                    name="depth"
                    value={option.value}
                    checked={selected}
                    onChange={() => onDepthChange(option.value)}
                    className="h-4 w-4 text-accent focus:ring-focus"
                  />
                  <span className="text-sm font-semibold text-fg">{option.label}</span>
                </span>
                <span className="mt-2 block text-xs leading-relaxed text-fg-faint">
                  {option.hint}
                </span>
              </label>
            );
          })}
        </div>
      </fieldset>

      {localError && (
        <p
          id="syllabus-error"
          role="alert"
          className="rounded-control bg-danger-surface px-4 py-3 text-sm text-danger"
        >
          {localError}
        </p>
      )}

      <button
        type="submit"
        disabled={busy}
        className="w-full rounded-control bg-accent px-6 py-3 text-base font-semibold text-on-accent shadow-card transition hover:bg-accent-hover focus:outline-none focus:ring-2 focus:ring-focus focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-fg-faint"
      >
        {busy ? "Generating presentation…" : "Generate presentation"}
      </button>
    </form>
  );
}
