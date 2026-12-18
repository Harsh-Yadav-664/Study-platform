import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Logo } from "@/components/Logo";
import { ResetPasswordForm } from "@/components/PasswordReset";
import { isEmailConfigured } from "@/server/email";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Set a new password", robots: { index: false }, referrer: "no-referrer" };

export default async function ResetPasswordPage({ searchParams }: { searchParams: Promise<{ token?: string; error?: string }> }) {
  if (!isEmailConfigured()) notFound();
  const { token, error } = await searchParams;
  const clean = typeof token === "string" && /^[A-Za-z0-9_-]{8,200}$/.test(token) ? token : null;
  return (
    <div className="min-h-screen">
      <header className="border-b-[1.5px] border-ink bg-paper">
        <div className="mx-auto max-w-[1000px] px-5 md:px-8 h-16 flex items-center">
          <Logo />
        </div>
      </header>
      <ResetPasswordForm token={clean} invalid={Boolean(error)} />
    </div>
  );
}
