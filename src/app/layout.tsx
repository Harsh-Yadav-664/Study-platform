import type { Metadata, Viewport } from "next";
import "@fontsource/fraunces/400.css";
import "@fontsource/fraunces/400-italic.css";
import "@fontsource/fraunces/600.css";
import "@fontsource/fraunces/700.css";
import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/500.css";
import "@fontsource/ibm-plex-sans/600.css";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/ibm-plex-mono/600.css";
import "./globals.css";
import { htmlLang } from "@/lib/i18n";
import { LangProvider } from "@/lib/i18n/client";
import { getLang } from "@/lib/i18n/server";

export const metadata: Metadata = {
  title: "LogicForge: Python that fits you and your time",
  description:
    "Python from zero to interview level and beyond, fitted to what you know and the time you have. Find your gaps in 5 minutes, skip what you know, and prove the rest alone.",
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f3eee3" },
    { media: "(prefers-color-scheme: dark)", color: "#1c1a16" },
  ],
};

/* Runs before first paint: lf_theme ("light" | "dark" | "system", default "system") → html[data-theme].
   Keep in step with src/components/ThemeToggle.tsx. */
const THEME_SCRIPT = `(function(){try{var t=localStorage.getItem("lf_theme");if(t!=="light"&&t!=="dark"){t=window.matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"}document.documentElement.dataset.theme=t}catch(e){}})();`;

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const lang = await getLang();
  return (
    <html lang={htmlLang(lang)} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      <body className="min-h-screen antialiased">
        <LangProvider lang={lang}>{children}</LangProvider>
      </body>
    </html>
  );
}
