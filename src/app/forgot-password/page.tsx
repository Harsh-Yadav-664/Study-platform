import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Logo } from "@/components/Logo";
import { ForgotPasswordForm } from "@/components/PasswordReset";
import { isEmailConfigured } from "@/server/email";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Forgot password", robots: { index: false } };

/** Only exists when email is set up (RESEND_API_KEY and EMAIL_FROM). */
export default function ForgotPasswordPage() {
  if (!isEmailConfigured()) notFound();
  return (
    <div className="min-h-screen">
      <header className="border-b-[1.5px] border-ink bg-paper">
        <div className="mx-auto max-w-[1000px] px-5 md:px-8 h-16 flex items-center">
          <Logo />
        </div>
      </header>
      <ForgotPasswordForm />
    </div>
  );
}
