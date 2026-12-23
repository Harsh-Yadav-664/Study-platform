import { contentLang } from "@/content/i18n/lang";
import { t, tf, type DictKey, type Lang } from "./index";

/** Strings for a server page, in the request's language. Call inside a page body (run via inLang). */
export function pageT(): { lang: Lang; T: (k: DictKey) => string; F: (k: DictKey, vars: Record<string, string | number>) => string } {
  const lang = contentLang();
  return { lang, T: (k) => t(lang, k), F: (k, vars) => tf(lang, k, vars) };
}
