"use client";

import React from "react";

interface RichTextProps {
  text: string;
  className?: string;
}

/**
 * Lightweight inline formatter rendering `code` and **bold** spans safely without external Markdown deps.
 */
export function RichText({ text, className }: RichTextProps) {
  const lines = text.split("\n");

  const renderInline = (line: string) => {
    const tokens = line.split(/(`[^`]+`|\*\*[^*]+\*\*)/g);
    return tokens.map((tok, idx) => {
      if (tok.startsWith("`") && tok.endsWith("`") && tok.length >= 2) {
        return (
          <code
            key={idx}
            className="rounded border border-zinc-700/80 bg-zinc-900 px-1.5 py-0.5 font-mono text-[0.9em] text-emerald-300"
          >
            {tok.slice(1, -1)}
          </code>
        );
      }
      if (tok.startsWith("**") && tok.endsWith("**") && tok.length >= 4) {
        return (
          <strong key={idx} className="font-semibold text-zinc-50">
            {tok.slice(2, -2)}
          </strong>
        );
      }
      return <React.Fragment key={idx}>{tok}</React.Fragment>;
    });
  };

  return (
    <div className={className}>
      {lines.map((line, i) => (
        <React.Fragment key={i}>
          {renderInline(line)}
          {i < lines.length - 1 && <br />}
        </React.Fragment>
      ))}
    </div>
  );
}
