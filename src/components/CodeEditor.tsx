"use client";

import dynamic from "next/dynamic";
import { useEffect, useState } from "react";

const Monaco = dynamic(() => import("@monaco-editor/react").then((m) => m.default), { ssr: false });

/**
 * Monaco with a paper theme. If the editor can't load (offline, blocked CDN),
 * a plain textarea takes over after a few seconds so the learner is never stuck.
 */
export function CodeEditor({
  value,
  onChange,
  readOnly = false,
  height = 280,
  ariaLabel = "Code editor",
}: {
  value: string;
  onChange?: (v: string) => void;
  readOnly?: boolean;
  height?: number;
  ariaLabel?: string;
}) {
  const [mounted, setMounted] = useState(false);
  const [fallback, setFallback] = useState(false);

  useEffect(() => {
    if (mounted) return;
    const t = setTimeout(() => setFallback(true), 8000);
    return () => clearTimeout(t);
  }, [mounted]);

  if (fallback && !mounted) {
    return (
      <textarea
        aria-label={ariaLabel}
        className="field font-mono text-[14px] leading-6"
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
    <div className="border-[1.5px] border-ink bg-white" style={{ height }}>
      <Monaco
        height={height - 3}
        defaultLanguage="python"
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
        }}
        onMount={() => setMounted(true)}
        theme="lf-paper"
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
