"use client";

import type { Diagnostics, Grounding, Slide } from "@/lib/api";
import { countLabel } from "@/lib/text";

interface ResultPanelProps {
  slides: Slide[];
  diagnostics: Diagnostics;
  onDownload: () => void;
}

const GROUNDING_ORDER: Grounding[] = ["research", "model-knowledge", "placeholder"];

const GROUNDING_LABEL: Record<Grounding, string> = {
  research: "Web-researched",
  "model-knowledge": "Model knowledge",
  placeholder: "Needs review",
};

const GROUNDING_STYLE: Record<Grounding, string> = {
  research: "bg-success-surface text-success",
  "model-knowledge": "bg-surface-muted text-fg-subtle",
  placeholder: "bg-danger-surface text-danger",
};

// Each badge carries a one-line meaning so a reader knows how far to trust the
// slide. It is visible as a legend (keyboard and touch users) and repeated as a
// `title` on every badge (pointer users), never hover-only.
const GROUNDING_HELP: Record<Grounding, string> = {
  research: "Researched on the web; sources are listed on the slide.",
  "model-knowledge": "Written from the model's own knowledge, with no web research.",
  placeholder: "Generation failed after retries; add content before you teach it.",
};

export default function ResultPanel({
  slides,
  diagnostics,
  onDownload,
}: Readonly<ResultPanelProps>) {
  const reviewCount = diagnostics.degraded_slides;

  return (
    <section className="space-y-5">
      <div className="rounded-panel border border-edge bg-surface p-6 shadow-card">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="text-lg font-bold tracking-tight text-fg">
              Your presentation is ready
            </h2>
            <p className="mt-1 text-sm text-fg-subtle">
              {countLabel(diagnostics.slides_generated, "slide")} ·{" "}
              {(diagnostics.total_latency_ms / 1000).toFixed(1)}s ·{" "}
              {diagnostics.research_used ? "web research on" : "model knowledge only"}
            </p>
          </div>
          <button
            type="button"
            onClick={onDownload}
            className="rounded-control bg-accent px-5 py-2.5 text-sm font-semibold text-on-accent shadow-card transition hover:bg-accent-hover focus:outline-none focus:ring-2 focus:ring-focus focus:ring-offset-2"
          >
            Download .pptx
          </button>
        </div>

        {reviewCount > 0 && (
          <output className="mt-4 block rounded-control bg-danger-surface px-4 py-3 text-sm text-danger">
            {countLabel(reviewCount, "slide")} could not be generated and{" "}
            {reviewCount === 1 ? "needs" : "need"} review before you teach:{" "}
            <span className="font-medium">{diagnostics.failed_topics.join(", ")}</span>
          </output>
        )}

        {diagnostics.warnings.length > 0 && (
          <ul className="mt-4 space-y-1 text-xs text-fg-faint">
            {diagnostics.warnings.map((warning) => (
              <li key={warning}>· {warning}</li>
            ))}
          </ul>
        )}
      </div>

      <ul
        aria-label="What the slide badges mean"
        className="grid gap-3 rounded-panel border border-edge bg-surface-muted px-4 py-3 text-xs text-fg-subtle sm:grid-cols-3"
      >
        {GROUNDING_ORDER.map((grounding) => (
          <li key={grounding}>
            <span
              className={`rounded-full px-2 py-0.5 font-medium ${GROUNDING_STYLE[grounding]}`}
            >
              {GROUNDING_LABEL[grounding]}
            </span>
            <span className="mt-1 block leading-relaxed">{GROUNDING_HELP[grounding]}</span>
          </li>
        ))}
      </ul>

      <div className="space-y-4">
        {slides.map((slide) => (
          <article
            key={`${slide.slide_number}-${slide.topic}`}
            className="rounded-panel border border-edge bg-surface p-6 shadow-card"
          >
            <header className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-baseline gap-3">
                <span className="text-xs font-semibold tabular-nums text-fg-faint">
                  {String(slide.slide_number).padStart(2, "0")}
                </span>
                <h3 className="text-base font-semibold text-fg">{slide.slide_title}</h3>
              </div>
              <span
                title={GROUNDING_HELP[slide.grounding]}
                className={`rounded-full px-2.5 py-1 text-xs font-medium ${GROUNDING_STYLE[slide.grounding]}`}
              >
                {GROUNDING_LABEL[slide.grounding]}
              </span>
            </header>

            <ul className="mt-4 space-y-2">
              {slide.bullet_points.map((bullet) => (
                <li key={bullet} className="flex gap-3 text-sm leading-relaxed text-fg-muted">
                  <span aria-hidden="true" className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
                  <span>{bullet}</span>
                </li>
              ))}
            </ul>

            {slide.speaker_notes && (
              <details className="mt-4 rounded-control bg-surface-muted px-4 py-3">
                <summary className="cursor-pointer text-xs font-semibold uppercase tracking-wide text-fg-faint">
                  Speaker notes
                </summary>
                <p className="mt-2 text-sm leading-relaxed text-fg-subtle">{slide.speaker_notes}</p>
              </details>
            )}

            {slide.error && (
              <p className="mt-3 text-xs text-danger">Reason: {slide.error}</p>
            )}

            {slide.sources.length > 0 && (
              <ul className="mt-3 space-y-1">
                {slide.sources.slice(0, 3).map((source) => (
                  <li key={source} className="truncate text-xs text-fg-faint">
                    <a
                      href={source}
                      target="_blank"
                      rel="noreferrer noopener"
                      className="underline-offset-2 hover:text-fg-subtle hover:underline"
                    >
                      {source}
                    </a>
                  </li>
                ))}
              </ul>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}
