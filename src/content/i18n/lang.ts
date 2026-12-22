import { AsyncLocalStorage } from "node:async_hooks";
import type { Lang } from "@/lib/i18n";

/**
 * The language teaching content is served in for the current request.
 * Pages and server actions run their work inside withLang(); the content accessors
 * (getTopic, getSkill, getItem…) read it and return Hindi when it is "hi".
 * Outside any request (build scripts, tests, module start-up) it is English.
 */
const store = new AsyncLocalStorage<Lang>();

export function withLang<T>(lang: Lang, fn: () => T): T {
  return store.run(lang, fn);
}

export function contentLang(): Lang {
  return store.getStore() ?? "en";
}

/** Run with English content whatever the request language: matching, indexing, grading by text. */
export function inEnglish<T>(fn: () => T): T {
  return store.run("en", fn);
}
