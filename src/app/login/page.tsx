import { Logo } from "@/components/Logo";
import { LoginForm } from "@/components/LoginForm";
import { isGoogleOAuthConfigured } from "@/server/auth";
import { isEmailConfigured } from "@/server/email";

export const dynamic = "force-dynamic";

export default function LoginPage() {
  return (
    <div className="min-h-screen">
      <header className="border-b-[1.5px] border-ink bg-paper">
        <div className="mx-auto max-w-[1000px] px-5 md:px-8 h-16 flex items-center">
          <Logo />
        </div>
      </header>
      <LoginForm google={isGoogleOAuthConfigured()} canReset={isEmailConfigured()} />
    </div>
  );
}
