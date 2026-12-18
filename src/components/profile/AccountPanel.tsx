import Link from "next/link";
import { t, tf } from "@/lib/i18n";
import type { AccountData } from "@/server/profile/types";
import type { PanelProps } from "./parts";

export function AccountPanel({ data, lang }: PanelProps<AccountData>) {
  return (
    <div className="space-y-5">
      {data.isGuest ? (
        <div className="sheet-soft border-l-[3px] border-l-mustard p-3.5">
          <p className="text-[15.5px]">{t(lang, "profile.account.guest")}</p>
          <Link href="/settings" className="btn btn-sm mt-3">
            {t(lang, "profile.account.saveProgress")}
          </Link>
        </div>
      ) : (
        <p className="text-[15.5px]">
          {t(lang, "profile.account.signedIn")} <b className="break-all">{data.email ?? ""}</b>
        </p>
      )}

      <div>
        <p className="kicker">{t(lang, "profile.account.plans")}</p>
        {data.plans.length === 0 ? (
          <p className="mt-2 text-[15px] text-ink-2">
            {t(lang, "profile.account.noPlans")}{" "}
            <Link href="/plan" className="link-quiet">
              {t(lang, "profile.account.makePlan")}
            </Link>
          </p>
        ) : (
          <ul className="mt-2 divide-y divide-rule border-y border-rule">
            {data.plans.map((p) => (
              <li key={p.key}>
                <Link href={p.href} className="py-2.5 flex items-baseline justify-between gap-3 group">
                  <span className="font-semibold text-[15.5px] group-hover:text-red transition-colors">{p.title}</span>
                  <span className="font-mono text-[13px] text-ink-3">
                    {tf(lang, p.daysLeft === 1 ? "profile.account.daysLeft.one" : "profile.account.daysLeft.other", { n: p.daysLeft })}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>

      <Link href="/settings" className="link-quiet text-[14px] inline-block">
        {t(lang, "profile.account.settings")}
      </Link>
    </div>
  );
}
