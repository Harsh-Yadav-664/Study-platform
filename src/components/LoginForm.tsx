"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { authClient } from "@/lib/auth-client";
import { useT } from "@/lib/i18n/client";

export function LoginForm({ google, canReset = false }: { google: boolean; canReset?: boolean }) {
  const tr = useT();
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  const [pending, start] = useTransition();
  return (
    <main className="mx-auto max-w-[460px] px-5 py-16">
      <h1 className="display text-[40px]">
        {tr("li.welcome")} <em>{tr("li.back")}</em>
      </h1>
      <form
        className="mt-6 grid gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          start(async () => {
            const r = await authClient.signIn.email({ email, password });
            if (r.error) return setMsg(r.error.message ?? tr("li.fail"));
            router.push("/today");
            router.refresh();
          });
        }}
      >
        <input className="field" type="email" required placeholder={tr("set.email")} value={email} onChange={(e) => setEmail(e.target.value)} aria-label={tr("set.email")} />
        <input className="field" type="password" required placeholder={tr("set.password")} value={password} onChange={(e) => setPassword(e.target.value)} aria-label={tr("set.password")} />
        <div className="flex flex-wrap items-center gap-4 mt-2">
          <button className="btn" disabled={pending}>
            {pending ? tr("li.signingIn") : tr("pw.signIn")}
          </button>
          {canReset && (
            <Link href="/forgot-password" className="link-quiet text-[15px]">
              {tr("li.forgot")}
            </Link>
          )}
        </div>
      </form>
      {google && (
        <button
          className="btn btn-paper mt-4"
          onClick={() => start(async () => void (await authClient.signIn.social({ provider: "google", callbackURL: "/today" })))}
        >
          {tr("li.google")}
        </button>
      )}
      {msg && <p className="mt-4 border-l-4 border-red pl-3">{msg}</p>}
      <p className="mt-8 text-[15px] text-ink-3">
        {tr("li.newHere")}{" "}
        <Link href="/start" className="link-quiet">
          {tr("li.noAccount")}
        </Link>
        .
      </p>
    </main>
  );
}
