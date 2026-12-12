import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "LogicForge — Practical Python, AI/ML Engineering & Solo Skill Proving Ground",
  description:
    "Break the AI coding crutch. Revise practical Python & AI/ML engineering with real-time AST diagnostics, Socratic coaching, and zero-help benchmark exams.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-zinc-950 text-zinc-100 antialiased selection:bg-emerald-500/30 selection:text-emerald-200">
        {children}
      </body>
    </html>
  );
}
