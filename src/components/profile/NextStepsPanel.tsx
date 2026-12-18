import Link from "next/link";
import type { NextStepsData } from "@/server/profile/types";
import type { PanelProps } from "./parts";

export function NextStepsPanel({ data }: PanelProps<NextStepsData>) {
  return (
    <ol className="space-y-3">
      {data.steps.map((s, i) => (
        <li key={s.href}>
          <Link href={s.href} className="sheet-soft lift p-4 flex items-start gap-3">
            <span className="font-display italic text-red text-[26px] leading-none">{i + 1}</span>
            <span className="flex-1 min-w-0">
              <span className="block font-semibold text-[16px]">{s.title}</span>
              <span className="block mt-0.5 text-[14.5px] text-ink-2">{s.why}</span>
            </span>
            <span aria-hidden className="text-red font-semibold">
              →
            </span>
          </Link>
        </li>
      ))}
    </ol>
  );
}
