import type { MasteryStatus } from "@/types/learning";

export const STATUS_LABEL: Record<MasteryStatus, string> = {
  known: "proven",
  shaky: "shaky",
  not_learned: "to learn",
};

const STATUS_LABEL_HI: Record<MasteryStatus, string> = {
  known: "साबित",
  shaky: "कच्चा",
  not_learned: "सीखना है",
};

export function statusLabel(lang: "en" | "hi", status: MasteryStatus): string {
  return (lang === "hi" ? STATUS_LABEL_HI : STATUS_LABEL)[status];
}

export function Swatch({ status, lang = "en" }: { status: MasteryStatus; lang?: "en" | "hi" }) {
  return <span className={`sw sw-${status}`} aria-label={statusLabel(lang, status)} />;
}

export function MapMeter({ known, shaky, total, lang = "en" }: { known: number; shaky: number; total: number; lang?: "en" | "hi" }) {
  const k = total ? (known / total) * 100 : 0;
  const s = total ? (shaky / total) * 100 : 0;
  return (
    <div className="meter" role="img" aria-label={lang === "hi" ? `${total} में से ${known} साबित, ${shaky} कच्चे` : `${known} proven, ${shaky} shaky, out of ${total}`}>
      <i style={{ width: `${k}%` }} />
      <i style={{ left: `${k}%`, width: `${s}%`, background: "var(--color-mustard)" }} />
    </div>
  );
}

export function JudgeNotice({ judge, lang = "en" }: { judge: "judge0" | "local" | "off"; lang?: "en" | "hi" }) {
  if (judge !== "off") return null;
  if (lang === "hi")
    return (
      <div className="dashed p-4 text-[15px]">
        <b>इस server पर code check करना बंद है।</b> Multiple-choice, क्रम लगाने और समझाने वाले steps चलते हैं। Code लिखने के लिए code
        checker चाहिए: locally <code className="font-mono">npm run demo</code> चलाएँ, या production में <code className="font-mono">JUDGE0_URL</code> सेट करें।
      </div>
    );
  return (
    <div className="dashed p-4 text-[15px]">
      <b>Code checking is off on this server.</b> Multiple-choice, ordering and explain steps work. Writing code needs a
      code checker: run <code className="font-mono">npm run demo</code> locally, or set <code className="font-mono">JUDGE0_URL</code> in production.
    </div>
  );
}
