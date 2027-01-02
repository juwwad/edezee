"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import CommandPalette, { type Command } from "@/components/CommandPalette";

interface AppShellProps {
  children: React.ReactNode;
  /** Disables the "New deck" action while a generation is in flight. */
  busy: boolean;
  /** `null` until the health check resolves, so the chip stays hidden. */
  modelReady: boolean | null;
  onNewDeck: () => void;
  /** Offered in the command palette only while a deck can be saved. */
  onDownload?: () => void;
  /** Offered in the command palette only while a run is in flight. */
  onCancel?: () => void;
}

function MenuIcon() {
  return (
    <svg aria-hidden="true" viewBox="0 0 20 20" className="h-5 w-5" fill="currentColor">
      <path d="M3 5.5A1.5 1.5 0 0 1 4.5 4h11a1.5 1.5 0 0 1 0 3h-11A1.5 1.5 0 0 1 3 5.5Zm0 4.5A1.5 1.5 0 0 1 4.5 8.5h11a1.5 1.5 0 0 1 0 3h-11A1.5 1.5 0 0 1 3 10Zm1.5 3A1.5 1.5 0 0 0 3 14.5 1.5 1.5 0 0 0 4.5 16h11a1.5 1.5 0 0 0 0-3h-11Z" />
    </svg>
  );
}

function CloseIcon() {
  return (
    <svg aria-hidden="true" viewBox="0 0 20 20" className="h-5 w-5" fill="currentColor">
      <path d="M5.3 4.3a1 1 0 0 1 1.4 0L10 7.6l3.3-3.3a1 1 0 1 1 1.4 1.4L11.4 9l3.3 3.3a1 1 0 0 1-1.4 1.4L10 10.4l-3.3 3.3a1 1 0 0 1-1.4-1.4L8.6 9 5.3 5.7a1 1 0 0 1 0-1.4Z" />
    </svg>
  );
}

function PanelIcon() {
  return (
    <svg aria-hidden="true" viewBox="0 0 20 20" className="h-5 w-5" fill="currentColor">
      <path d="M3 4.5A1.5 1.5 0 0 1 4.5 3h11A1.5 1.5 0 0 1 17 4.5v11a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 3 15.5v-11ZM9 5H5v10h4V5Z" />
    </svg>
  );
}

/**
 * The v2 workspace frame (design.md §6): a collapsible left sidebar, a top bar
 * and the main pane. It is presentational - it holds no pipeline state - so the
 * page keeps ownership of generation and passes only its chrome flags in.
 */
export default function AppShell({
  children,
  busy,
  modelReady,
  onNewDeck,
  onDownload,
  onCancel,
}: Readonly<AppShellProps>) {
  const [collapsed, setCollapsed] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [desktop, setDesktop] = useState<boolean | null>(null);
  const drawerRef = useRef<HTMLElement>(null);
  const drawerToggleRef = useRef<HTMLButtonElement>(null);
  const drawerWasOpen = useRef(false);

  useEffect(() => {
    const query = window.matchMedia("(min-width: 1024px)");
    const sync = () => setDesktop(query.matches);
    sync();
    query.addEventListener("change", sync);
    return () => query.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "b") {
        event.preventDefault();
        if (window.matchMedia("(min-width: 1024px)").matches) {
          setCollapsed((value) => !value);
        } else {
          setDrawerOpen((value) => !value);
        }
      } else if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setPaletteOpen((value) => !value);
      } else if (event.key === "Escape") {
        setDrawerOpen(false);
        setPaletteOpen(false);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  // A phone drawer covers the header button that opened it, so focus has to
  // move inside the drawer and come back to that button when it closes. Below
  // `lg` only: on a desktop the sidebar is part of the layout, not an overlay.
  useEffect(() => {
    if (desktop === null) return;
    const wasOpen = drawerWasOpen.current;
    const isOpen = desktop === false && drawerOpen;
    drawerWasOpen.current = isOpen;
    if (isOpen) {
      // Skip a disabled "New deck" while a generation is in flight.
      drawerRef.current?.querySelector<HTMLElement>("button:not([disabled])")?.focus();
    } else if (wasOpen && !drawerOpen) {
      drawerToggleRef.current?.focus();
    }
  }, [drawerOpen, desktop]);

  const handleNewDeck = useCallback(() => {
    setDrawerOpen(false);
    onNewDeck();
  }, [onNewDeck]);

  const commands: Command[] = [
    ...(busy && onCancel
      ? [{ id: "cancel-generation", label: "Cancel generation", hint: "Stop now", run: onCancel }]
      : []),
    ...(onDownload
      ? [
          {
            id: "download-deck",
            label: "Download deck (.pptx)",
            hint: "Save file",
            keywords: "export save powerpoint",
            run: onDownload,
          },
        ]
      : []),
    {
      id: "new-deck",
      label: "New deck",
      hint: "Start over",
      keywords: "reset clear form",
      run: handleNewDeck,
    },
    {
      id: "focus-syllabus",
      label: "Focus syllabus input",
      hint: "Paste topics",
      keywords: "form textarea paste",
      run: () => document.getElementById("syllabus")?.focus(),
    },
  ];

  // Below 1024px the drawer is translated off-canvas, which hides it visually
  // but leaves it in the tab order and the accessibility tree. `inert` takes it
  // out of both. `desktop` is `null` until the media query resolves so the first
  // client render matches the server's.
  const drawerHidden = desktop === false && !drawerOpen;
  // While the drawer is open it behaves like a modal: the page behind it must
  // not be reachable by keyboard or a screen reader.
  const pageBehindInert = desktop === false && drawerOpen;

  return (
    <div className="min-h-screen bg-canvas lg:flex">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-control focus:bg-surface focus:px-4 focus:py-2 focus:text-sm focus:font-semibold focus:text-fg focus:shadow-raised focus:outline-none focus:ring-2 focus:ring-focus"
      >
        Skip to content
      </a>

      {drawerOpen && (
        <button
          type="button"
          aria-hidden="true"
          tabIndex={-1}
          onClick={() => setDrawerOpen(false)}
          className="fixed inset-0 z-30 bg-fg/40 lg:hidden"
        />
      )}

      <aside
        id="app-sidebar"
        ref={drawerRef}
        inert={drawerHidden}
        aria-hidden={drawerHidden}
        aria-label="Workspace navigation"
        className={`fixed inset-y-0 left-0 z-40 flex w-72 max-w-[85vw] flex-col border-r border-edge bg-surface px-4 py-5 shadow-raised transition-transform duration-200 ease-out motion-reduce:transition-none lg:static lg:z-auto lg:translate-x-0 lg:shadow-none ${
          drawerOpen ? "translate-x-0" : "-translate-x-full"
        } ${collapsed ? "lg:hidden" : ""}`}
      >
        <div className="flex items-start justify-between gap-2 px-2">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest text-accent">Edezee</p>
            <p className="mt-1 text-lg font-bold tracking-tight text-fg">Workspace</p>
          </div>
          {/* The header toggle sits behind an open drawer, so the drawer needs
              its own visible way out. */}
          <button
            type="button"
            onClick={() => setDrawerOpen(false)}
            aria-label="Close sidebar"
            className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-control text-fg-muted transition hover:bg-surface-muted focus:outline-none focus-visible:ring-2 focus-visible:ring-focus focus-visible:ring-offset-2 lg:hidden"
          >
            <CloseIcon />
          </button>
        </div>

        <nav aria-label="Workspace" className="mt-6">
          <button
            type="button"
            onClick={handleNewDeck}
            disabled={busy}
            className="flex w-full items-center gap-2 rounded-control bg-accent px-3 py-2 text-sm font-semibold text-on-accent transition hover:bg-accent-hover focus:outline-none focus-visible:ring-2 focus-visible:ring-focus focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
          >
            New deck
          </button>
        </nav>

        <p className="mt-auto px-2 text-xs leading-relaxed text-fg-faint">
          Saved decks, conversation history and settings will appear here as the workspace
          grows.
        </p>
      </aside>

      <div
        inert={pageBehindInert}
        aria-hidden={pageBehindInert}
        className="flex min-w-0 flex-1 flex-col"
      >
        <header className="sticky top-0 z-20 flex items-center gap-3 border-b border-edge bg-canvas px-4 py-3 lg:px-6">
          <button
            type="button"
            ref={drawerToggleRef}
            onClick={() => setDrawerOpen((value) => !value)}
            aria-expanded={drawerOpen}
            aria-controls="app-sidebar"
            aria-label="Toggle sidebar"
            className="inline-flex h-10 w-10 items-center justify-center rounded-control text-fg-muted transition hover:bg-surface-muted focus:outline-none focus-visible:ring-2 focus-visible:ring-focus focus-visible:ring-offset-2 lg:hidden"
          >
            <MenuIcon />
          </button>
          <button
            type="button"
            onClick={() => setCollapsed((value) => !value)}
            aria-pressed={collapsed}
            aria-controls="app-sidebar"
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            className="hidden h-10 w-10 items-center justify-center rounded-control text-fg-muted transition hover:bg-surface-muted focus:outline-none focus-visible:ring-2 focus-visible:ring-focus focus-visible:ring-offset-2 lg:inline-flex"
          >
            <PanelIcon />
          </button>

          <p className="min-w-0 flex-1 truncate text-sm font-semibold text-fg">Generate deck</p>

          <button
            type="button"
            onClick={() => setPaletteOpen(true)}
            aria-label="Open command palette"
            aria-keyshortcuts="Control+K Meta+K"
            className="hidden items-center gap-1.5 rounded-control border border-edge bg-surface px-2.5 py-1.5 text-xs font-medium text-fg-subtle transition hover:bg-surface-muted focus:outline-none focus-visible:ring-2 focus-visible:ring-focus focus-visible:ring-offset-2 sm:inline-flex"
          >
            <span>Commands</span>
            <kbd
              aria-hidden="true"
              className="rounded border border-edge bg-surface-muted px-1 font-sans text-[10px] text-fg-faint"
            >
              ⌘K
            </kbd>
          </button>

          {modelReady !== null && (
            <span
              className={`hidden shrink-0 rounded-control px-2 py-1 text-xs font-semibold sm:inline ${
                modelReady
                  ? "bg-success-surface text-success"
                  : "bg-danger-surface text-danger"
              }`}
            >
              {modelReady ? "Model ready" : "Model not configured"}
            </span>
          )}
        </header>

        <main id="main" className="min-w-0 flex-1">
          {children}
        </main>
      </div>

      <CommandPalette open={paletteOpen} commands={commands} onClose={() => setPaletteOpen(false)} />
    </div>
  );
}
