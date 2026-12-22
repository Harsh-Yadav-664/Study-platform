"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import type { PathId } from "@/content/schema";
import { authClient } from "@/lib/auth-client";
import { saveSetup } from "@/server/actions";
import { useLang, useT } from "@/lib/i18n/client";
import { tf, type DictKey } from "@/lib/i18n";

export function SettingsPanel({
  isGuest,
  email,
  google,
  paths,
  current,
}: {
  isGuest: boolean;
  email: string | null;
  google: boolean;
  paths: { id: PathId; title: string }[];
  current: { pathId: string; dailyMinutes: number; targetDate: string };
}) {
  const tr = useT();
  const lang = useLang();
  const router = useRouter();
  const [pending, start] = useTransition();
  const [msg, setMsg] = useState<string | null>(null);
  const [pathId, setPathId] = useState(current.pathId as PathId);
  const [minutes, setMinutes] = useState(current.dailyMinutes);
  const [date, setDate] = useState(current.targetDate);
  const [form, setForm] = useState({ name: "", email: "", password: "" });

  const savePlan = () =>
    start(async () => {
      const r = await saveSetup({ pathId, dailyMinutes: minutes, targetDate: date || null });
      setMsg(r.ok ? tr("set.planSaved") : r.error);
      router.refresh();
    });

  const saveAccount = () =>
    start(async () => {
      setMsg(null);
      const r = await authClient.signUp.email({ name: form.name || "Learner", email: form.email, password: form.password });
      if (r.error) return setMsg(r.error.message ?? tr("set.accountFail"));
      setMsg(tr("set.accountSaved"));
      router.refresh();
    });

  return (
    <div className="mx-auto max-w-[760px] px-5 md:px-12 py-10 space-y-12">
      <section>
        <p className="kicker">{tr("set.account")}</p>
        {isGuest ? (
          <>
            <h1 className="display text-[36px] mt-2">
              {tr("set.guest")} <em>{tr("set.keep")}</em>
            </h1>
            <p className="mt-2 text-ink-2">{tr("set.addEmail")}</p>
            <form
              className="mt-5 grid gap-3 max-w-[420px]"
              onSubmit={(e) => {
                e.preventDefault();
                saveAccount();
              }}
            >
              <input className="field" placeholder={tr("set.yourName")} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} aria-label={tr("set.name")} />
              <input className="field" type="email" required placeholder={tr("set.email")} value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} aria-label={tr("set.email")} />
              <input
                className="field"
                type="password"
                required
                minLength={8}
                placeholder={tr("set.pw8")}
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                aria-label={tr("set.password")}
              />
              <button className="btn justify-self-start" disabled={pending}>
                {tr("set.saveProgress")}
              </button>
            </form>
            {google && (
              <button
                className="btn btn-paper mt-4"
                disabled={pending}
                onClick={() => start(async () => void (await authClient.signIn.social({ provider: "google", callbackURL: "/today" })))}
              >
                {tr("set.google")}
              </button>
            )}
          </>
        ) : (
          <>
            <h1 className="display text-[36px] mt-2">{tr("header.settings")}</h1>
            <p className="mt-2 text-ink-2">{tf(lang, "set.signedInAs", { email: email ?? "" })}</p>
          </>
        )}
      </section>

      <section>
        <p className="kicker">{tr("set.yourPlan")}</p>
        <div className="mt-4 grid gap-4 max-w-[420px]">
          <label className="block">
            <span className="text-[15px] font-medium">{tr("ps.goal")}</span>
            <select className="field mt-1" value={pathId} onChange={(e) => setPathId(e.target.value as PathId)}>
              {paths.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="text-[15px] font-medium">{tr("ps.minutes")}</span>
            <input className="field mt-1" type="number" min={10} max={180} value={minutes} onChange={(e) => setMinutes(Number(e.target.value))} />
          </label>
          <label className="block">
            <span className="text-[15px] font-medium">{tr("set.target")}</span>
            <input className="field mt-1" type="date" value={date} onChange={(e) => setDate(e.target.value)} />
          </label>
          <button className="btn btn-ink justify-self-start" onClick={savePlan} disabled={pending}>
            {tr("set.savePlan")}
          </button>
        </div>
      </section>

      {msg && <p className="border-l-4 border-red pl-3">{msg}</p>}

      <section>
        <button
          className="link-quiet"
          onClick={() =>
            start(async () => {
              await authClient.signOut();
              router.push("/");
              router.refresh();
            })
          }
        >
          {isGuest ? tr("set.leave") : tr("set.signOut")}
        </button>
      </section>
    </div>
  );
}
