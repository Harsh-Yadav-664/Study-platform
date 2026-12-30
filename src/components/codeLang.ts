import type { CodeLang } from "@/content/roadmap/schema";

/** Shared by server and client components (CodeTabs is client-only, Markdown renders on both). */
export const LANG_LABEL: Record<CodeLang, string> = { python: "Python", cpp: "C++", java: "Java" };

/** Markdown fence info ("cpp", "c++", "java", "py"...) to a language we know, or null. */
export function fenceLang(info: string): CodeLang | null {
  const x = info.trim().toLowerCase();
  if (x === "python" || x === "py" || x === "python3") return "python";
  if (x === "cpp" || x === "c++" || x === "cc" || x === "cxx") return "cpp";
  if (x === "java") return "java";
  return null;
}
