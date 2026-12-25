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
 * Cmd/Ctrl+K palette (design.md §6). The dialog mounts fresh each time it opens,
 * so its query and selection need no reset effect. The only focusable control is
 * the search box, so keeping Tab on it is a complete focus trap; the active
 * option is exposed with aria-activedescendant rather than moving focus.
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
    returnFocusTo.current = document.activeElement as HTMLElement | null;
    inputRef.current?.focus();
    const target = returnFocusTo.current;
    return () => {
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
    <div
      className="fixed inset-0 z-50 flex items-start justify-center px-4 pt-[15vh]"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div className="absolute inset-0 bg-fg/40" aria-hidden="true" />
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Command palette"
        className="relative w-full max-w-lg overflow-hidden rounded-panel border border-edge bg-surface shadow-raised"
      >
        <div className="flex items-center gap-2 border-b border-edge px-4">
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
        </div>

        <ul id="command-list" role="listbox" aria-label="Commands" className="max-h-72 overflow-y-auto p-2">
          {filtered.length === 0 && (
            <li className="px-3 py-6 text-center text-sm text-fg-faint">No matching commands</li>
          )}
          {filtered.map((command, index) => (
            <li
              key={command.id}
              id={`command-${command.id}`}
              role="option"
              aria-selected={index === active}
              onMouseEnter={() => setActive(index)}
              onMouseDown={(event) => event.preventDefault()}
              onClick={() => runAt(index)}
              className={`flex cursor-pointer items-center justify-between gap-4 rounded-control px-3 py-2 text-sm transition-colors ${
                index === active ? "bg-accent-surface text-fg" : "text-fg-muted"
              }`}
            >
              <span className="truncate">{command.label}</span>
              {command.hint && (
                <span className="shrink-0 text-xs text-fg-faint">{command.hint}</span>
              )}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
