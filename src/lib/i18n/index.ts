import { en, type DictKey } from "./en";
import { hi } from "./hi";

/**
 * Interface language. English is the default. In Hindi the shell comes from ./hi.ts and the teaching
 * content (lessons, checks, hints) from the Hindi store in src/content/i18n.
 * Pure and safe to import from client and server code. The cookie reader is in ./server.
 */
export type Lang = "en" | "hi";
export type { DictKey };

export const LANGS: readonly Lang[] = ["en", "hi"];
export const DEFAULT_LANG: Lang = "en";
export const LANG_COOKIE = "lf_lang";
/** One year, in seconds. */
export const LANG_COOKIE_MAX_AGE = 60 * 60 * 24 * 365;

export const DICTIONARIES: Record<Lang, Record<DictKey, string>> = { en, hi };

export function isLang(value: unknown): value is Lang {
  return value === "en" || value === "hi";
}

/** A cookie value (or anything else) to a language, English when unknown. */
export function toLang(value: unknown): Lang {
  return isLang(value) ? value : DEFAULT_LANG;
}

/** The string for a key, falling back to English for an unknown language or a missing string. */
export function t(lang: string, key: DictKey): string {
  const dict = isLang(lang) ? DICTIONARIES[lang] : en;
  return dict[key] || en[key];
}

/** t() with {name} placeholders filled in. */
export function tf(lang: string, key: DictKey, vars: Record<string, string | number>): string {
  return t(lang, key).replace(/\{(\w+)\}/g, (whole, name: string) => (name in vars ? String(vars[name]) : whole));
}

/** BCP 47 tag for the html lang attribute. */
export function htmlLang(lang: Lang): string {
  return lang === "hi" ? "hi-IN" : "en-IN";
}
