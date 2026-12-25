"use client";

import { useEffect, useMemo, useRef, useState } from "react";

export interface Command {
  id: string;
  label: string;
  /** Shown to the right of the label; conveys what the action does. */
  hint?: string;
  /** Extra words the search box should match, beyond the label. */
  keywords?: string;
  run: () => void;
}

interface CommandPaletteProps {
  open: boolean;
  commands: Command[];
  onClose: () => void;
}

/**
 * Cmd/Ctrl+K palette (design.md §6). Rendered in a native <dialog> opened with
 * showModal(), so the browser supplies the focus trap, inert background and
 * top-layer stacking. The dialog mounts fresh each time it opens, so its query
 * and selection need no reset effect.
 */
export default function CommandPalette({ open, commands, onClose }: Readonly<CommandPaletteProps>) {
  if (!open) {
    return null;
  }
  return <PaletteDialog commands={commands} onClose={onClose} />;
}

function PaletteDialog({ commands, onClose }: Readonly<Omit<CommandPaletteProps, "open">>) {
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const dialogRef = useRef<HTMLDialogElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const returnFocusTo = useRef<HTMLElement | null>(null);

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    if (!needle) return commands;
    return commands.filter((command) =>
      `${command.label} ${command.keywords ?? ""}`.toLowerCase().includes(needle),
    );
  }, [commands, query]);

  useEffect(() => {
    const dialog = dialogRef.current;
    returnFocusTo.current = document.activeElement as HTMLElement | null;
    dialog?.showModal();
    inputRef.current?.focus();
    const target = returnFocusTo.current;
    return () => {
      dialog?.close();
      // Restore focus to the opener only if the closing action did not move it
      // somewhere deliberate (e.g. "Focus syllabus" focuses the textarea).
      const current = document.activeElement;
      if (target && (current === document.body || current === null)) {
        target.focus?.();
      }
    };
  }, []);

  const runAt = (index: number) => {
    const command = filtered[index];
    if (!command) return;
    command.run();
    onClose();
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    switch (event.key) {
      case "ArrowDown":
        event.preventDefault();
        setActive((value) => Math.min(value + 1, Math.max(filtered.length - 1, 0)));
        break;
      case "ArrowUp":
        event.preventDefault();
        setActive((value) => Math.max(value - 1, 0));
        break;
      case "Home":
        event.preventDefault();
        setActive(0);
        break;
      case "End":
        event.preventDefault();
        setActive(Math.max(filtered.length - 1, 0));
        break;
      case "Enter":
        event.preventDefault();
        runAt(active);
        break;
      case "Escape":
        event.preventDefault();
        onClose();
        break;
      case "Tab":
        event.preventDefault();
        break;
      default:
        break;
    }
  };

  return (
    <dialog
      ref={dialogRef}
      aria-label="Command palette"
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      className="palette-dialog w-[calc(100%-2rem)] max-w-lg overflow-hidden rounded-panel border border-edge bg-surface p-0 text-fg shadow-raised"
    >
      <div className="flex items-center gap-2 border-b border-edge pl-4 pr-2">
        <svg
          aria-hidden="true"
          viewBox="0 0 20 20"
          className="h-4 w-4 shrink-0 text-fg-faint"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.8"
        >
          <circle cx="9" cy="9" r="6" />
          <path d="m14 14 4 4" strokeLinecap="round" />
        </svg>
        <input
          ref={inputRef}
          type="text"
          role="combobox"
          aria-expanded="true"
          aria-controls="command-list"
          aria-autocomplete="list"
          aria-activedescendant={filtered[active] ? `command-${filtered[active].id}` : undefined}
          aria-label="Search commands"
          placeholder="Type a command…"
          value={query}
          onChange={(event) => {
            setQuery(event.target.value);
            setActive(0);
          }}
          onKeyDown={handleKeyDown}
          className="h-12 w-full bg-transparent text-sm text-fg outline-none placeholder:text-fg-faint"
        />
        <button
          type="button"
          onClick={onClose}
          aria-label="Close command palette"
          className="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-control text-fg-faint transition hover:bg-surface-muted focus:outline-none focus-visible:ring-2 focus-visible:ring-focus"
        >
          <svg aria-hidden="true" viewBox="0 0 20 20" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="1.8">
            <path d="m5 5 10 10M15 5 5 15" strokeLinecap="round" />
          </svg>
        </button>
      </div>

      <ul id="command-list" role="listbox" aria-label="Commands" className="max-h-72 overflow-y-auto p-2">
        {filtered.length === 0 && (
          <li className="px-3 py-6 text-center text-sm text-fg-faint">No matching commands</li>
        )}
        {filtered.map((command, index) => (
          <li key={command.id} role="none">
            <button
              type="button"
              id={`command-${command.id}`}
              role="option"
              aria-selected={index === active}
              onMouseEnter={() => setActive(index)}
              onClick={() => runAt(index)}
              className={`flex w-full items-center justify-between gap-4 rounded-control px-3 py-2 text-left text-sm transition-colors ${
                index === active ? "bg-accent-surface text-fg" : "text-fg-muted"
              }`}
            >
              <span className="truncate">{command.label}</span>
              {command.hint && <span className="shrink-0 text-xs text-fg-faint">{command.hint}</span>}
            </button>
          </li>
        ))}
      </ul>
    </dialog>
  );
}
