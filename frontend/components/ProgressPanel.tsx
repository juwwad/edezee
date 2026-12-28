"use client";

import type { ProgressEvent } from "@/lib/api";

interface ProgressPanelProps {
  events: ProgressEvent[];
  elapsedSeconds: number;
  onCancel: () => void;
}

/**
 * Long-running pipelines cause users to abandon a tool they think is broken.
 * This panel shows the current stage, a determinate bar across topics, and a
 * live elapsed timer so waiting feels bounded.
 */
export default function ProgressPanel({
  events,
  elapsedSeconds,
  onCancel,
}: Readonly<ProgressPanelProps>) {
  const latest = events.at(-1);
  const total = latest?.total ?? 0;
  const completed = latest?.completed ?? 0;
  const percent = total > 0 ? Math.round((completed / total) * 100) : 0;
  const stage = latest?.message ?? "Starting the pipeline…";
  // One live region, on the visible message, and the elapsed timer sits outside
  // it. A live region that wrapped the timer spoke the whole panel once per
  // second and drowned the real progress message.
  const statusText =
    total > 0 ? `${stage} — ${completed} of ${total} topics processed` : stage;

  return (
    <section
      aria-busy="true"
      className="rounded-panel border border-edge bg-surface p-6 shadow-card"
    >
      <div className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-base font-semibold text-fg">Generating your deck</h2>
          <output aria-atomic="true" className="mt-1 block text-sm text-fg-subtle">
            {statusText}
          </output>
        </div>
        <span className="shrink-0 rounded-full bg-surface-muted px-3 py-1 text-xs font-medium tabular-nums text-fg-subtle">
          <span className="sr-only">Elapsed: </span>
          {elapsedSeconds}s
        </span>
      </div>

      <progress
        className="progress-bar mt-4 w-full"
        value={percent}
        max={100}
        aria-label="Generation progress"
      />

      <ol className="mt-5 space-y-2">
        {events.slice(-4).map((event, index, visible) => (
          <li
            key={`${event.stage}-${index}`}
            className={`flex items-center gap-2 text-sm ${
              index === visible.length - 1 ? "step-active text-fg" : "text-fg-faint"
            }`}
          >
            <span
              aria-hidden="true"
              className={`h-1.5 w-1.5 rounded-full ${
                index === visible.length - 1 ? "bg-accent" : "bg-edge-strong"
              }`}
            />
            <span className="truncate">{event.message}</span>
          </li>
        ))}
      </ol>

      <button
        type="button"
        onClick={onCancel}
        className="mt-5 text-sm font-medium text-fg-faint underline-offset-2 hover:text-fg-muted hover:underline focus:outline-none focus:ring-2 focus:ring-focus focus:ring-offset-2"
      >
        Cancel generation
      </button>
    </section>
  );
}
