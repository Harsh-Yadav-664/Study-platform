import { cookies } from "next/headers";
import { LANG_COOKIE, toLang, type Lang } from "./index";

/** The learner's interface language, from the lf_lang cookie. Server components and actions only. */
export async function getLang(): Promise<Lang> {
  return toLang((await cookies()).get(LANG_COOKIE)?.value);
}
