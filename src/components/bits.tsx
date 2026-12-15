import type { MasteryStatus } from "@/types/learning";

export const STATUS_LABEL: Record<MasteryStatus, string> = {
  known: "proven",
  shaky: "shaky",
  not_learned: "to learn",
};

export function Swatch({ status }: { status: MasteryStatus }) {
  return <span className={`sw sw-${status}`} aria-label={STATUS_LABEL[status]} />;
}

export function MapMeter({ known, shaky, total }: { known: number; shaky: number; total: number }) {
  const k = total ? (known / total) * 100 : 0;
  const s = total ? (shaky / total) * 100 : 0;
  return (
    <div className="meter" role="img" aria-label={`${known} proven, ${shaky} shaky, out of ${total}`}>
      <i style={{ width: `${k}%` }} />
      <i style={{ left: `${k}%`, width: `${s}%`, background: "var(--color-mustard)" }} />
    </div>
  );
}

export function JudgeNotice({ judge }: { judge: "judge0" | "local" | "off" }) {
  if (judge !== "off") return null;
  return (
    <div className="dashed p-4 text-[15px]">
      <b>Code checking is off on this server.</b> Multiple-choice, ordering and explain steps work. Writing code needs a
      code checker: run <code className="font-mono">npm run demo</code> locally, or set <code className="font-mono">JUDGE0_URL</code> in production.
    </div>
  );
}
