import { cookies } from "next/headers";
import { withLang } from "@/content/i18n/lang";
import { LANG_COOKIE, toLang, type Lang } from "./index";

/** The learner's interface language, from the lf_lang cookie. Server components and actions only. */
export async function getLang(): Promise<Lang> {
  return toLang((await cookies()).get(LANG_COOKIE)?.value);
}

/**
 * Run server work with teaching content in the learner's language: inside `fn`, getTopic, getSkill,
 * getItem and the rest return Hindi when the learner reads in Hindi. Every page and action uses it.
 */
export async function inLang<T>(fn: () => T | Promise<T>): Promise<T> {
  const lang = await getLang();
  return withLang(lang, async () => await fn());
}
