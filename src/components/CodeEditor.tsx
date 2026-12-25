"use client";

import dynamic from "next/dynamic";
import { useEffect, useState, useSyncExternalStore } from "react";
import { currentTheme, THEME_EVENT } from "./ThemeToggle";

const Monaco = dynamic(() => import("@monaco-editor/react").then((m) => m.default), { ssr: false });

/** Follows html[data-theme]: the toggle's event, plus any other change to the attribute. */
function subscribeTheme(onChange: () => void) {
  window.addEventListener(THEME_EVENT, onChange);
  const obs = new MutationObserver(onChange);
  obs.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  return () => {
    window.removeEventListener(THEME_EVENT, onChange);
    obs.disconnect();
  };
}
const serverTheme = () => "light" as const;

/**
 * Monaco with a paper theme (and a night one for dark mode). If the editor can't load (offline, blocked CDN),
 * a plain textarea takes over after a few seconds so the learner is never stuck.
 */
export function CodeEditor({
  value,
  onChange,
  readOnly = false,
  height = 280,
  ariaLabel = "Code editor",
  language = "python",
}: {
  value: string;
  onChange?: (v: string) => void;
  readOnly?: boolean;
  height?: number;
  ariaLabel?: string;
  /** Monaco language id: python, cpp or java */
  language?: string;
}) {
  const [mounted, setMounted] = useState(false);
  const [fallback, setFallback] = useState(false);
  const theme = useSyncExternalStore(subscribeTheme, currentTheme, serverTheme);

  useEffect(() => {
    if (mounted) return;
    const t = setTimeout(() => setFallback(true), 8000);
    return () => clearTimeout(t);
  }, [mounted]);

  if (fallback && !mounted) {
    return (
      <textarea
        aria-label={ariaLabel}
        className="field font-mono text-[15px] leading-6"
        style={{ height, tabSize: 4, whiteSpace: "pre" }}
        spellCheck={false}
        readOnly={readOnly}
        value={value}
        onChange={(e) => onChange?.(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Tab" && !readOnly) {
            e.preventDefault();
            const el = e.currentTarget;
            const { selectionStart: s, selectionEnd: end } = el;
            const next = value.slice(0, s) + "    " + value.slice(end);
            onChange?.(next);
            requestAnimationFrame(() => el.setSelectionRange(s + 4, s + 4));
          }
        }}
      />
    );
  }

  return (
    <div className="border-[1.5px] border-ink bg-card" style={{ height }}>
      <Monaco
        height={height - 3}
        language={language}
        value={value}
        onChange={(v) => onChange?.(v ?? "")}
        beforeMount={(monaco) => {
          monaco.editor.defineTheme("lf-paper", {
            base: "vs",
            inherit: true,
            rules: [
              { token: "keyword", foreground: "C2410C" },
              { token: "string", foreground: "3F6B4E" },
              { token: "number", foreground: "9A5B00" },
              { token: "comment", foreground: "8A8374", fontStyle: "italic" },
            ],
            colors: {
              "editor.background": "#FFFFFF",
              "editor.lineHighlightBackground": "#F3EEE3",
              "editorLineNumber.foreground": "#B7AE9A",
              "editorCursor.foreground": "#C2410C",
            },
          });
          // Night notebook: same roles as globals.css [data-theme="dark"] (card, ink, red, moss, mustard).
          monaco.editor.defineTheme("lf-night", {
            base: "vs-dark",
            inherit: true,
            rules: [
              { token: "", foreground: "ECE5D6" },
              { token: "keyword", foreground: "F0804D" },
              { token: "string", foreground: "86B996" },
              { token: "number", foreground: "E3B65C" },
              { token: "comment", foreground: "9A9282", fontStyle: "italic" },
            ],
            colors: {
              "editor.background": "#2D2A24",
              "editor.foreground": "#ECE5D6",
              "editor.lineHighlightBackground": "#36322B",
              "editor.selectionBackground": "#5A4A26",
              "editor.inactiveSelectionBackground": "#43392A",
              "editorLineNumber.foreground": "#77705F",
              "editorLineNumber.activeForeground": "#CDC5B4",
              "editorCursor.foreground": "#F0804D",
              "editorIndentGuide.background1": "#3A362F",
              "editorWidget.background": "#23201B",
              "editorWidget.border": "#4A443A",
            },
          });
        }}
        onMount={() => setMounted(true)}
        theme={theme === "dark" ? "lf-night" : "lf-paper"}
        options={{
          readOnly,
          fontFamily: "IBM Plex Mono, monospace",
          fontSize: 14,
          lineHeight: 22,
          minimap: { enabled: false },
          scrollBeyondLastLine: false,
          tabSize: 4,
          renderLineHighlight: "line",
          padding: { top: 10, bottom: 10 },
          wordWrap: "on",
          quickSuggestions: false,
          suggestOnTriggerCharacters: false,
          parameterHints: { enabled: false },
          inlineSuggest: { enabled: false },
          ariaLabel,
        }}
      />
    </div>
  );
}
