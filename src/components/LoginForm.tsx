"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { authClient } from "@/lib/auth-client";

export function LoginForm({ google }: { google: boolean }) {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  const [pending, start] = useTransition();
  return (
    <main className="mx-auto max-w-[460px] px-5 py-16">
      <h1 className="display text-[40px]">
        Welcome <em>back.</em>
      </h1>
      <form
        className="mt-6 grid gap-3"
        onSubmit={(e) => {
          e.preventDefault();
          start(async () => {
            const r = await authClient.signIn.email({ email, password });
            if (r.error) return setMsg(r.error.message ?? "Couldn't sign in.");
            router.push("/today");
            router.refresh();
          });
        }}
      >
        <input className="field" type="email" required placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} aria-label="Email" />
        <input className="field" type="password" required placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} aria-label="Password" />
        <button className="btn justify-self-start mt-2" disabled={pending}>
          {pending ? "Signing in…" : "Sign in"}
        </button>
      </form>
      {google && (
        <button
          className="btn btn-paper mt-4"
          onClick={() => start(async () => void (await authClient.signIn.social({ provider: "google", callbackURL: "/today" })))}
        >
          Continue with Google
        </button>
      )}
      {msg && <p className="mt-4 border-l-4 border-red pl-3">{msg}</p>}
      <p className="mt-8 text-[15px] text-ink-3">
        New here? <Link href="/start" className="link-quiet">Start without an account</Link>.
      </p>
    </main>
  );
}
