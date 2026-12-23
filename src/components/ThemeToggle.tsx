"use client";

import { useLang } from "@/lib/i18n/client";
import { useEffect, useSyncExternalStore } from "react";
import { Monitor, Moon, Sun } from "lucide-react";

export type ThemeMode = "system" | "light" | "dark";
export type ResolvedTheme = "light" | "dark";

/** localStorage key, read before paint by the inline script in src/app/layout.tsx. */
export const THEME_KEY = "lf_theme";
/** Window event fired with the resolved theme (CustomEvent<ResolvedTheme>) whenever it is applied. */
export const THEME_EVENT = "lf-theme";

const MODE_EVENT = "lf-theme-mode";
const DARK_QUERY = "(prefers-color-scheme: dark)";
/* Same as --color-paper in each theme (globals.css) and viewport.themeColor (layout.tsx). */
const THEME_COLOR: Record<ResolvedTheme, string> = { light: "#f3eee3", dark: "#1c1a16" };
const NEXT: Record<ThemeMode, ThemeMode> = { system: "light", light: "dark", dark: "system" };
const NAME: Record<ThemeMode, string> = { system: "system (follows your device)", light: "light", dark: "dark" };
const NAME_HI: Record<ThemeMode, string> = { system: "system (आपके device जैसा)", light: "light", dark: "dark" };

/* Used only when localStorage is blocked (some private modes), so the toggle still works for the visit. */
let memoryMode: ThemeMode = "system";

function readMode(): ThemeMode {
  try {
    const v = localStorage.getItem(THEME_KEY);
    return v === "light" || v === "dark" ? v : "system";
  } catch {
    return memoryMode;
  }
}

function saveMode(mode: ThemeMode) {
  memoryMode = mode;
  try {
    localStorage.setItem(THEME_KEY, mode);
  } catch {
    /* blocked storage: memoryMode keeps it for this visit */
  }
}

function resolve(mode: ThemeMode): ResolvedTheme {
  if (mode !== "system") return mode;
  return window.matchMedia(DARK_QUERY).matches ? "dark" : "light";
}

/** The theme on the page right now (html[data-theme]). "light" on the server. */
export function currentTheme(): ResolvedTheme {
  if (typeof document === "undefined") return "light";
  return document.documentElement.dataset.theme === "dark" ? "dark" : "light";
}

function apply(mode: ThemeMode) {
  const theme = resolve(mode);
  const root = document.documentElement;
  if (root.dataset.theme !== theme) {
    // Flip every colour at once instead of letting each element's colour transition fade on its own.
    root.classList.add("theme-switching");
    root.dataset.theme = theme;
    requestAnimationFrame(() => requestAnimationFrame(() => root.classList.remove("theme-switching")));
  }
  document.querySelectorAll('meta[name="theme-color"]').forEach((m) => m.setAttribute("content", THEME_COLOR[theme]));
  window.dispatchEvent(new CustomEvent<ResolvedTheme>(THEME_EVENT, { detail: theme }));
}

function subscribe(onChange: () => void) {
  window.addEventListener(MODE_EVENT, onChange);
  window.addEventListener("storage", onChange);
  return () => {
    window.removeEventListener(MODE_EVENT, onChange);
    window.removeEventListener("storage", onChange);
  };
}

const serverMode = (): ThemeMode => "system";

/** Small button that cycles System → Light → Dark and remembers the choice on this device. */
export function ThemeToggle({ className = "" }: { className?: string }) {
  const lang = useLang();
  const mode = useSyncExternalStore(subscribe, readMode, serverMode);

  useEffect(() => {
    // Read storage here, not `mode`: on hydration `mode` is still the server's "system".
    const current = readMode();
    apply(current);
    if (current !== "system") return;
    const mq = window.matchMedia(DARK_QUERY);
    const onDeviceChange = () => apply("system");
    mq.addEventListener("change", onDeviceChange);
    return () => mq.removeEventListener("change", onDeviceChange);
  }, [mode]);

  const next = NEXT[mode];
  const icon = { size: 18, strokeWidth: 1.75, "aria-hidden": true } as const;
  const label = lang === "hi" ? `Theme: ${NAME_HI[mode]}। ${NAME_HI[next]} पर बदलें` : `Theme: ${NAME[mode]}. Switch to ${NAME[next]}`;

  return (
    <button
      type="button"
      onClick={() => {
        saveMode(NEXT[readMode()]);
        window.dispatchEvent(new Event(MODE_EVENT));
      }}
      aria-label={label}
      title={label}
      className={`inline-grid place-items-center w-9 h-9 shrink-0 border-[1.5px] border-ink bg-paper-2 text-ink hover:bg-card hover:text-red transition-colors ${className}`}
    >
      {mode === "dark" ? <Moon {...icon} /> : mode === "light" ? <Sun {...icon} /> : <Monitor {...icon} />}
    </button>
  );
}
