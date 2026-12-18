"use client";

import { useEffect, useState } from "react";
import { useT } from "@/lib/i18n/client";
import { translateTopic } from "@/server/actions/translate";
import { Markdown } from "../Markdown";
import { ReadAloud } from "../ReadAloud";

type Depth = "brief" | "deep";

/**
 * "Read in Hindi" for the tab being read: an AI translation made on request, code left as it is.
 * While it's open, switching Brief / In depth fetches that tab's Hindi too (each is fetched once).
 */
export function TopicTranslate({ topicId, depth }: { topicId: string; depth: Depth }) {
  const t = useT();
  const [open, setOpen] = useState(false);
  const [done, setDone] = useState<Partial<Record<Depth, string>>>({});
  const [errors, setErrors] = useState<Partial<Record<Depth, string>>>({});
  const hindi = done[depth];
  const error = errors[depth];
  const loading = open && !hindi && !error;

  useEffect(() => {
    if (!loading) return;
    let live = true;
    translateTopic({ topicId, depth })
      .then((res) => {
        if (!live) return;
        if (res.ok) setDone((d) => ({ ...d, [depth]: res.data.markdown }));
        else setErrors((e) => ({ ...e, [depth]: res.error }));
      })
      .catch(() => {
        if (live) setErrors((e) => ({ ...e, [depth]: t("speech.translateFailed") }));
      });
    return () => {
      live = false;
    };
  }, [loading, topicId, depth, t]);

  if (!open) {
    return (
      <button type="button" className="link-quiet text-[13.5px]" onClick={() => setOpen(true)}>
        {t("translate.button")}
      </button>
    );
  }

  return (
    <div className="basis-full min-w-0">
      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className="link-quiet text-[13.5px]" onClick={() => setOpen(false)}>
          {t("translate.hide")}
        </button>
        {loading && (
          <span className="text-[13.5px] text-ink-3" role="status">
            {t("translate.loading")}
          </span>
        )}
      </div>
      {error && (
        <div className="dashed mt-3 p-3 flex flex-wrap items-center gap-3 text-[14.5px]" role="alert">
          <p className="flex-1 min-w-[200px] text-ink-2">{error}</p>
          <button type="button" className="btn btn-sm btn-paper" onClick={() => setErrors((e) => ({ ...e, [depth]: undefined }))}>
            {t("translate.again")}
          </button>
        </div>
      )}
      {hindi && (
        <div className="sheet-soft enter mt-3 p-4 md:p-5" lang="hi">
          <p className="text-[13px] text-ink-3 mb-3">{t("translate.label")}</p>
          <div className="mb-4">
            <ReadAloud text={hindi} lang="hi" />
          </div>
          <Markdown text={hindi} className="text-[17px] leading-relaxed" />
        </div>
      )}
    </div>
  );
}
