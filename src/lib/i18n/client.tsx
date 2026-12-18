"use client";

import { createContext, useCallback, useContext, type ReactNode } from "react";
import { DEFAULT_LANG, t, type DictKey, type Lang } from "./index";

const LangContext = createContext<Lang>(DEFAULT_LANG);

/** Gives client components the language read from the cookie on the server. */
export function LangProvider({ lang, children }: { lang: Lang; children: ReactNode }) {
  return <LangContext.Provider value={lang}>{children}</LangContext.Provider>;
}

/** The current interface language. English outside a LangProvider. */
export function useLang(): Lang {
  return useContext(LangContext);
}

/** A t() bound to the current language. */
export function useT(): (key: DictKey) => string {
  const lang = useLang();
  return useCallback((key: DictKey) => t(lang, key), [lang]);
}
