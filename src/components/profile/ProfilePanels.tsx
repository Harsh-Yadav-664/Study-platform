import type { CSSProperties, ReactNode } from "react";
import { t, type Lang } from "@/lib/i18n";
import type { LoadedPanel, PanelDataMap, PanelId } from "@/server/profile/types";
import { AccountPanel } from "./AccountPanel";
import { ActivityPanel } from "./ActivityPanel";
import { HabitPanel } from "./HabitPanel";
import { ReadinessPanel } from "./ReadinessPanel";
import { MistakesPanel } from "./MistakesPanel";
import { NextStepsPanel } from "./NextStepsPanel";
import type { PanelProps } from "./parts";
import { RevisePanel } from "./RevisePanel";
import { StrengthsPanel } from "./StrengthsPanel";
import { SummaryPanel } from "./SummaryPanel";

type PanelView<K extends PanelId> = (props: PanelProps<PanelDataMap[K]>) => ReactNode;

/** One component per panel id. A new PanelId without a component here is a type error. */
const VIEWS: { [K in PanelId]: PanelView<K> } = {
  summary: SummaryPanel,
  "next-steps": NextStepsPanel,
  habit: HabitPanel,
  readiness: ReadinessPanel,
  activity: ActivityPanel,
  revise: RevisePanel,
  strengths: StrengthsPanel,
  mistakes: MistakesPanel,
  account: AccountPanel,
};

function PanelBody<K extends PanelId>({ id, data, lang }: { id: K; data: PanelDataMap[K]; lang: Lang }) {
  const View: PanelView<K> = VIEWS[id];
  return <View data={data} lang={lang} />;
}

/** The profile's panels in a grid: wide ones span both columns on desktop; one column on a phone. */
export function ProfilePanels({ panels, lang }: { panels: LoadedPanel[]; lang: Lang }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-5 stagger">
      {panels.map((p, i) => (
        <section
          key={p.id}
          aria-labelledby={`panel-${p.id}`}
          className={`sheet p-5 md:p-6 min-w-0 ${p.wide ? "md:col-span-2" : ""}`}
          style={{ ["--i" as string]: i } as CSSProperties}
        >
          <header className="mb-4">
            <h2 id={`panel-${p.id}`} className="display text-[24px]">
              {p.title}
            </h2>
            <p className="mt-0.5 text-[14.5px] text-ink-3">{p.description}</p>
          </header>
          {p.status === "ok" ? (
            <PanelBody id={p.id} data={p.data} lang={lang} />
          ) : (
            <p className="dashed p-4 text-[15px] text-ink-2" role="status">
              {t(lang, "profile.panelError")}
            </p>
          )}
        </section>
      ))}
    </div>
  );
}
