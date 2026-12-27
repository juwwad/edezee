"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import AppShell from "@/components/AppShell";
import ProgressPanel from "@/components/ProgressPanel";
import ResultPanel from "@/components/ResultPanel";
import SyllabusForm from "@/components/SyllabusForm";
import {
  ApiError,
  checkHealth,
  downloadBlob,
  generateDeckStream,
  type Depth,
  type Diagnostics,
  type HealthResponse,
  type ProgressEvent,
  type Slide,
} from "@/lib/api";

type Phase = "idle" | "running" | "done" | "error" | "cancelled";

interface RunState {
  slides: Slide[];
  diagnostics: Diagnostics | null;
  blob: Blob | null;
  filename: string;
}

const EMPTY_RUN: RunState = { slides: [], diagnostics: null, blob: null, filename: "" };

export default function HomePage() {
  const [phase, setPhase] = useState<Phase>("idle");
  const [events, setEvents] = useState<ProgressEvent[]>([]);
  const [elapsed, setElapsed] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [run, setRun] = useState<RunState>(EMPTY_RUN);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  // The form unmounts while a run is in flight, so its input lives here to
  // survive a failure: a user who hits a validation error keeps their paste.
  const [syllabusText, setSyllabusText] = useState("");
  const [deckTitle, setDeckTitle] = useState("");
  const [depth, setDepth] = useState<Depth>("High-Level");

  const abortRef = useRef<AbortController | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    checkHealth(controller.signal)
      .then(setHealth)
      .catch(() => setHealth(null));
    return () => controller.abort();
  }, []);

  const stopTimer = useCallback(() => {
    if (timerRef.current !== null) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
  }, []);

  useEffect(() => stopTimer, [stopTimer]);

  const handleSubmit = useCallback(
    async (values: { syllabusText: string; depth: Depth; deckTitle: string }) => {
      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      setPhase("running");
      setEvents([]);
      setElapsed(0);
      setError(null);
      setRun(EMPTY_RUN);

      timerRef.current = setInterval(() => setElapsed((value) => value + 1), 1000);

      try {
        const result = await generateDeckStream({
          ...values,
          signal: controller.signal,
          onProgress: (event) => setEvents((previous) => [...previous, event]),
        });
        setRun({
          slides: result.slides,
          diagnostics: result.diagnostics,
          blob: result.blob,
          filename: result.filename,
        });
        setPhase("done");
      } catch (error_) {
        if (controller.signal.aborted) {
          // A new-deck reset has already moved on; only a live run becomes
          // "cancelled".
          setPhase((current) => (current === "running" ? "cancelled" : current));
        } else {
          setPhase("error");
          setError(
            error_ instanceof ApiError
              ? error_.message
              : "Something went wrong while generating the deck. Please try again.",
          );
        }
      } finally {
        stopTimer();
      }
    },
    [stopTimer],
  );

  const handleCancel = useCallback(() => {
    abortRef.current?.abort();
    stopTimer();
  }, [stopTimer]);

  const handleDownload = useCallback(() => {
    if (run.blob) {
      downloadBlob(run.blob, run.filename);
    }
  }, [run]);

  const resetToForm = useCallback(() => {
    abortRef.current?.abort();
    stopTimer();
    setPhase("idle");
    setRun(EMPTY_RUN);
    setError(null);
  }, [stopTimer]);

  const busy = phase === "running";
  const ready = health?.llm_configured === true;

  return (
    <AppShell
      busy={busy}
      modelReady={health ? ready : null}
      onNewDeck={resetToForm}
      onDownload={phase === "done" && run.blob ? handleDownload : undefined}
      onCancel={busy ? handleCancel : undefined}
    >
      <div className="mx-auto max-w-2xl px-6 py-12">
      <header className="mb-10">
        <p className="text-xs font-semibold uppercase tracking-widest text-accent">Edezee</p>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-fg">
          Syllabus in, slides out
        </h1>
        <p className="mt-3 text-base leading-relaxed text-fg-subtle">
          Paste your course topics. Edezee researches each one, drafts the slide content, and
          returns a PowerPoint file with speaker notes — ready to teach.
        </p>
      </header>

      {health && !ready && (
        <p role="alert" className="mb-6 rounded-control bg-danger-surface px-4 py-3 text-sm text-danger">
          The slide generator is not configured on the server. Ask your administrator to set the
          model API key, then reload this page.
        </p>
      )}

      {/* Always mounted so a change to its text is announced. Progress and
          completion are otherwise silent to a screen reader: the panel that
          carried them unmounts. */}
      <p role="status" className="sr-only">
        {phase === "done" && run.diagnostics
          ? `Deck ready: ${run.diagnostics.slides_generated} slides. The download button is next.`
          : ""}
      </p>

      {phase === "cancelled" && (
        <p
          role="status"
          className="mb-6 rounded-control border border-edge bg-surface-muted px-4 py-3 text-sm text-fg-muted"
        >
          Generation cancelled. Nothing was downloaded, and your syllabus is still in the form.
        </p>
      )}

      {phase === "error" && error && (
        <p role="alert" className="mb-6 rounded-control bg-danger-surface px-4 py-3 text-sm text-danger">
          {error}
        </p>
      )}

      {phase === "done" && run.diagnostics && (
        <ResultPanel slides={run.slides} diagnostics={run.diagnostics} onDownload={handleDownload} />
      )}

      {busy && <ProgressPanel events={events} elapsedSeconds={elapsed} onCancel={handleCancel} />}

      {phase !== "done" && phase !== "running" && (
        <section className="rounded-panel border border-edge bg-surface p-6 shadow-card">
          <SyllabusForm
            busy={busy}
            syllabusText={syllabusText}
            deckTitle={deckTitle}
            depth={depth}
            onSyllabusTextChange={setSyllabusText}
            onDeckTitleChange={setDeckTitle}
            onDepthChange={setDepth}
            onSubmit={handleSubmit}
          />
        </section>
      )}

      {phase === "done" && (
        <button
          type="button"
          onClick={resetToForm}
          className="mt-8 w-full rounded-control border border-edge-strong bg-surface px-6 py-3 text-sm font-semibold text-fg-muted transition hover:bg-surface-muted focus:outline-none focus:ring-2 focus:ring-focus focus:ring-offset-2"
        >
          Generate another deck
        </button>
      )}

      <footer className="mt-12 border-t border-edge pt-6 text-xs leading-relaxed text-fg-faint">
        <p>
          Always review generated slides before teaching. Each slide shows whether its content was
          web-researched, drawn from model knowledge, or flagged for review.
        </p>
      </footer>
      </div>
    </AppShell>
  );
}
