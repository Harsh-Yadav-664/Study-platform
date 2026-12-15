"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import type { PathId } from "@/content/schema";
import { authClient } from "@/lib/auth-client";
import { saveSetup } from "@/server/actions";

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
      setMsg(r.ok ? "Plan saved." : r.error);
      router.refresh();
    });

  const saveAccount = () =>
    start(async () => {
      setMsg(null);
      const r = await authClient.signUp.email({ name: form.name || "Learner", email: form.email, password: form.password });
      if (r.error) return setMsg(r.error.message ?? "Couldn't save your account.");
      setMsg("Saved. Your progress is now on this email.");
      router.refresh();
    });

  return (
    <div className="mx-auto max-w-[760px] px-5 md:px-12 py-10 space-y-12">
      <section>
        <p className="kicker">Account</p>
        {isGuest ? (
          <>
            <h1 className="display text-[36px] mt-2">
              You&apos;re a guest. <em>Keep your progress.</em>
            </h1>
            <p className="mt-2 text-ink-2">Add an email and password. Everything you&apos;ve done moves with you.</p>
            <form
              className="mt-5 grid gap-3 max-w-[420px]"
              onSubmit={(e) => {
                e.preventDefault();
                saveAccount();
              }}
            >
              <input className="field" placeholder="Your name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} aria-label="Name" />
              <input className="field" type="email" required placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} aria-label="Email" />
              <input
                className="field"
                type="password"
                required
                minLength={8}
                placeholder="Password (8+ characters)"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                aria-label="Password"
              />
              <button className="btn justify-self-start" disabled={pending}>
                Save my progress
              </button>
            </form>
            {google && (
              <button
                className="btn btn-paper mt-4"
                disabled={pending}
                onClick={() => start(async () => void (await authClient.signIn.social({ provider: "google", callbackURL: "/today" })))}
              >
                Or continue with Google
              </button>
            )}
          </>
        ) : (
          <>
            <h1 className="display text-[36px] mt-2">Settings</h1>
            <p className="mt-2 text-ink-2">Signed in as {email}.</p>
          </>
        )}
      </section>

      <section>
        <p className="kicker">Your plan</p>
        <div className="mt-4 grid gap-4 max-w-[420px]">
          <label className="block">
            <span className="text-[15px] font-medium">Goal</span>
            <select className="field mt-1" value={pathId} onChange={(e) => setPathId(e.target.value as PathId)}>
              {paths.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="text-[15px] font-medium">Minutes a day</span>
            <input className="field mt-1" type="number" min={10} max={180} value={minutes} onChange={(e) => setMinutes(Number(e.target.value))} />
          </label>
          <label className="block">
            <span className="text-[15px] font-medium">Target date (optional)</span>
            <input className="field mt-1" type="date" value={date} onChange={(e) => setDate(e.target.value)} />
          </label>
          <button className="btn btn-ink justify-self-start" onClick={savePlan} disabled={pending}>
            Save plan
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
          {isGuest ? "Leave (guest progress is lost)" : "Sign out"}
        </button>
      </section>
    </div>
  );
}
