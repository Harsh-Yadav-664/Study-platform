import type { Metadata, Viewport } from "next";
import "@fontsource/fraunces/400.css";
import "@fontsource/fraunces/400-italic.css";
import "@fontsource/fraunces/600.css";
import "@fontsource/fraunces/700.css";
import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/500.css";
import "@fontsource/ibm-plex-sans/600.css";
import "@fontsource/ibm-plex-sans-devanagari/400.css";
import "@fontsource/ibm-plex-sans-devanagari/500.css";
import "@fontsource/ibm-plex-sans-devanagari/600.css";
import "@fontsource/ibm-plex-mono/400.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/ibm-plex-mono/600.css";
import "./globals.css";
import { htmlLang } from "@/lib/i18n";
import { LangProvider } from "@/lib/i18n/client";
import { getLang } from "@/lib/i18n/server";

const META = {
  en: {
    title: "LogicForge: coding, from zero to interview, fitted to you",
    description:
      "Python, AI and ML, DSA, C++, Java and competitive coding, from zero to interview level, in English or Hindi. Fitted to what you know and the time you have: find your gaps in 5 minutes, skip what you know, and prove the rest alone.",
  },
  hi: {
    title: "LogicForge: coding, शुरू से interview तक, आपके हिसाब से",
    description:
      "Python, AI और ML, DSA, C++, Java और competitive coding, शुरू से interview level तक, हिंदी या English में, आपकी जानकारी और आपके समय के हिसाब से। 5 मिनट में अपनी कमियाँ पहचानें, जो आता है उसे छोड़ें, और बाकी खुद हल करके साबित करें।",
  },
} as const;

export async function generateMetadata(): Promise<Metadata> {
  return META[await getLang()];
}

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
