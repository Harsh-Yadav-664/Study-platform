import { PageIntro } from "@/components/PageIntro";
import { CodeVisualiser } from "@/components/visualise/CodeVisualiser";
import { t } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { requirePageUser } from "@/server/page-auth";

const SAMPLES = [
  { key: "vis.sample.alias", code: "a = [1, 2]\nb = a\nc = a.copy()\nb.append(3)\nprint(a, c)\n" },
  { key: "vis.sample.recursion", code: "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n - 1)\n\nprint(fact(4))\n" },
  { key: "vis.sample.default", code: "def add(item, box=[]):\n    box.append(item)\n    return box\n\nfirst = add(1)\nsecond = add(2)\nprint(first, second)\n" },
  { key: "vis.sample.loop", code: "nums = [4, 8, 15, 16]\ntotal = 0\nfor n in nums:\n    if n % 2 == 0:\n        total += n\nprint(total)\n" },
  { key: "vis.sample.twoSum", code: "def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return seen[target - x], i\n        seen[x] = i\n\nprint(two_sum([2, 7, 11, 15], 9))\n" },
] as const;

async function VisualiseBody() {
  await requirePageUser();
  const lang = await getLang();
  return (
    <div className="mx-auto max-w-[1300px] px-5 md:px-12 py-10">
      <p className="kicker">{t(lang, "vis.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "vis.heading")} <em>{t(lang, "vis.headingEm")}</em>
      </h1>
      <PageIntro page="visualise" className="mt-5" />
      <div className="mt-7">
        <CodeVisualiser initial={SAMPLES[0].code} samples={SAMPLES.map((s) => ({ label: t(lang, s.key), code: s.code }))} />
      </div>
    </div>
  );
}

export default async function VisualisePage() {
  return inLang(() => VisualiseBody());
}
