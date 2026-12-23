"use client";

import { useT } from "@/lib/i18n/client";

export function PrintButton() {
  const t = useT();
  return (
    <button type="button" className="btn btn-sm btn-paper" onClick={() => window.print()}>
      {t("cards.print")}
    </button>
  );
}
