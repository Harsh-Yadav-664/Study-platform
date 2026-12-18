"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { authClient } from "@/lib/auth-client";

/** Step 1: ask for a reset link. Says the same thing whether or not the email has an account. */
export function ForgotPasswordForm() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [pending, start] = useTransition();
  return (
    <main className="mx-auto max-w-[460px] px-5 py-16">
      <h1 className="display text-[40px]">
        Forgot your <em>password?</em>
      </h1>
      {sent ? (
        <p className="mt-6 text-[17px] text-ink-2">
          If that email has an account, a reset link is on its way. It works for 1 hour. Check spam if you don&apos;t see it.
        </p>
      ) : (
        <form
          className="mt-6 grid gap-3"
          onSubmit={(e) => {
            e.preventDefault();
            start(async () => {
              const r = await authClient.requestPasswordReset({ email, redirectTo: "/reset-password" });
              if (r.error && r.error.status !== 404) return setMsg(r.error.message ?? "Couldn't send the link. Try again.");
              setSent(true);
            });
          }}
        >
          <p className="text-[16px] text-ink-2">Type your account email and we&apos;ll send a link to set a new password.</p>
          <input className="field" type="email" required placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} aria-label="Email" />
          <button className="btn justify-self-start mt-2" disabled={pending}>
            {pending ? "Sending…" : "Send reset link"}
          </button>
        </form>
      )}
      {msg && <p className="mt-4 border-l-4 border-red pl-3">{msg}</p>}
      <p className="mt-8 text-[15px] text-ink-3">
        <Link href="/login" className="link-quiet">Back to sign in</Link>
      </p>
    </main>
  );
}

/** Step 2: the link from the mail lands here with ?token=... (or ?error=INVALID_TOKEN). */
export function ResetPasswordForm({ token, invalid }: { token: string | null; invalid: boolean }) {
  const router = useRouter();
  const [password, setPassword] = useState("");
  const [again, setAgain] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const [pending, start] = useTransition();

  if (invalid || !token) {
    return (
      <main className="mx-auto max-w-[460px] px-5 py-16">
        <h1 className="display text-[40px]">
          This link <em>expired.</em>
        </h1>
        <p className="mt-6 text-[17px] text-ink-2">Reset links work once, for 1 hour. Ask for a new one.</p>
        <Link href="/forgot-password" className="btn mt-6 inline-block">
          Get a new link
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-[460px] px-5 py-16">
      <h1 className="display text-[40px]">
        Set a new <em>password.</em>
      </h1>
      {done ? (
        <>
          <p className="mt-6 text-[17px] text-ink-2">Done. Sign in with your new password.</p>
          <button className="btn mt-6" onClick={() => router.push("/login")}>
            Sign in
          </button>
        </>
      ) : (
        <form
          className="mt-6 grid gap-3"
          onSubmit={(e) => {
            e.preventDefault();
            if (password !== again) return setMsg("The two passwords don't match.");
            if (password.length < 8) return setMsg("Use at least 8 characters.");
            start(async () => {
              const r = await authClient.resetPassword({ newPassword: password, token });
              if (r.error) return setMsg(r.error.message ?? "Couldn't change the password. Ask for a new link.");
              setDone(true);
            });
          }}
        >
          <input className="field" type="password" required minLength={8} placeholder="New password" value={password} onChange={(e) => setPassword(e.target.value)} aria-label="New password" autoComplete="new-password" />
          <input className="field" type="password" required minLength={8} placeholder="Same password again" value={again} onChange={(e) => setAgain(e.target.value)} aria-label="Repeat new password" autoComplete="new-password" />
          <button className="btn justify-self-start mt-2" disabled={pending}>
            {pending ? "Saving…" : "Save password"}
          </button>
        </form>
      )}
      {msg && <p className="mt-4 border-l-4 border-red pl-3">{msg}</p>}
    </main>
  );
}
