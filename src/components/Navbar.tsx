"use client";

import React from "react";
import {
  Award,
  BookOpen,
  Code2,
  Compass,
  Cpu,
  Flame,
  GitBranch,
  LogIn,
  LogOut,
  Settings,
  ShieldAlert,
} from "lucide-react";
import { authClient } from "@/lib/auth-client";
import { RuntimeStatus } from "@/lib/pyodideClient";

export type AppView = "today" | "placement" | "hub" | "practice" | "proving" | "report";

export interface SessionUser {
  id: string;
  name: string;
  email: string;
  image?: string | null;
}

interface NavbarProps {
  activeView: AppView;
  onChangeView: (view: AppView) => void;
  soloConfidenceScore: number;
  solvedSoloCount: number;
  totalChallenges: number;
  runtimeStatus: RuntimeStatus;
  user: SessionUser | null;
  authConfigured: boolean;
  onOpenSettings: () => void;
}

export function Navbar({
  activeView,
  onChangeView,
  soloConfidenceScore,
  solvedSoloCount,
  totalChallenges,
  runtimeStatus,
  user,
  authConfigured,
  onOpenSettings,
}: NavbarProps) {
  const navItems: { id: AppView; label: string; icon: React.ReactNode; badge?: string }[] = [
    { id: "today", label: "Today & Map", icon: <GitBranch className="h-3.5 w-3.5 shrink-0" /> },
    { id: "placement", label: "Placement", icon: <Compass className="h-3.5 w-3.5 shrink-0" /> },
    { id: "hub", label: "Builds", icon: <BookOpen className="h-3.5 w-3.5 shrink-0" /> },
    { id: "practice", label: "Practice", icon: <Code2 className="h-3.5 w-3.5 shrink-0" /> },
    {
      id: "proving",
      label: "Proving Ground",
      icon: <ShieldAlert className="h-3.5 w-3.5 shrink-0" />,
      badge: "No AI",
    },
    { id: "report", label: "Report", icon: <Award className="h-3.5 w-3.5 shrink-0" /> },
  ];

  const statusConfig: Record<RuntimeStatus, { dot: string; text: string }> = {
    idle: { dot: "bg-zinc-500", text: "Python Ready on Run" },
    "loading-runtime": { dot: "bg-amber-400 animate-pulse", text: "Booting Python 3.13..." },
    "loading-numpy": { dot: "bg-violet-400 animate-pulse", text: "Loading NumPy..." },
    ready: { dot: "bg-emerald-400", text: "Python 3.13 Sandbox Live" },
    error: { dot: "bg-rose-500", text: "Sandbox Error" },
  };

  const st = statusConfig[runtimeStatus];

  return (
    <header className="sticky top-0 z-30 border-b border-zinc-800/80 bg-zinc-950/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-[1600px] items-center justify-between gap-2 px-4 py-2.5">
        <div className="flex min-w-0 items-center gap-3">
          <button
            type="button"
            onClick={() => onChangeView("today")}
            className="flex shrink-0 items-center gap-2 text-left transition hover:opacity-90"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600 text-zinc-950 shadow-sm shadow-emerald-500/20">
              <Cpu className="h-4 w-4 stroke-[2.5]" />
            </div>
            <div>
              <div className="flex items-center gap-1.5 text-sm font-bold tracking-tight text-zinc-100">
                LogicForge
                <span className="rounded bg-emerald-500/15 px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider text-emerald-400">
                  v1
                </span>
              </div>
              <p className="hidden text-[11px] text-zinc-400 xl:block">
                Code without the AI crutch
              </p>
            </div>
          </button>

          <nav className="flex items-center gap-1 overflow-x-auto rounded-lg border border-zinc-800/80 bg-zinc-900/70 p-1">
            {navItems.map((item) => {
              const active = activeView === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => onChangeView(item.id)}
                  className={`flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-md px-2.5 py-1.5 text-xs font-medium transition ${
                    active
                      ? item.id === "proving"
                        ? "bg-rose-500/20 text-rose-200 ring-1 ring-rose-500/40"
                        : "bg-zinc-800 text-zinc-100 shadow-sm"
                      : "text-zinc-400 hover:bg-zinc-800/50 hover:text-zinc-200"
                  }`}
                >
                  {item.icon}
                  <span>{item.label}</span>
                  {item.badge && (
                    <span className="hidden rounded bg-rose-500/20 px-1.5 py-0.5 text-[10px] font-semibold text-rose-300 xl:inline">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>
        </div>

        <div className="flex shrink-0 items-center gap-2">
          <div className="hidden items-center gap-2 rounded-full border border-zinc-800 bg-zinc-900/80 px-3 py-1 text-xs text-zinc-300 xl:flex">
            <span className={`h-2 w-2 rounded-full ${st.dot}`} />
            <span>{st.text}</span>
          </div>

          <div
            className="hidden items-center gap-2 rounded-full border border-zinc-800 bg-zinc-900/80 px-3 py-1 text-xs md:flex"
            title="Solo Verified Progress (solved without hints or solution peeks)"
          >
            <Flame className="h-3.5 w-3.5 text-amber-400" />
            <span className="text-zinc-400">Solo:</span>
            <span className="font-semibold text-zinc-100">
              {solvedSoloCount}/{totalChallenges}
            </span>
            <span className="text-zinc-600">|</span>
            <span className="font-semibold text-emerald-400">{soloConfidenceScore}%</span>
          </div>

          <button
            type="button"
            onClick={onOpenSettings}
            className="flex items-center gap-1.5 rounded-lg border border-zinc-800 bg-zinc-900 px-2.5 py-1.5 text-xs font-medium text-zinc-300 transition hover:border-zinc-700 hover:bg-zinc-800 hover:text-white"
            title="Study Timeline"
          >
            <Settings className="h-3.5 w-3.5" />
            <span className="hidden xl:inline">Sprint</span>
          </button>

          {user ? (
            <div className="flex items-center gap-2">
              <span className="hidden rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-300 lg:inline">
                {user.name.split(" ")[0]}
              </span>
              <button
                type="button"
                onClick={async () => {
                  await authClient.signOut();
                  window.location.reload();
                }}
                className="inline-flex items-center gap-1 rounded-lg border border-zinc-800 bg-zinc-900 px-2.5 py-1.5 text-xs font-medium text-zinc-300 hover:border-zinc-700 hover:text-white"
              >
                <LogOut className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">Sign Out</span>
              </button>
            </div>
          ) : (
            <button
              type="button"
              disabled={!authConfigured}
              title={
                authConfigured
                  ? "Sign in with Google to persist learning state in Postgres"
                  : "Set DATABASE_URL, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET & BETTER_AUTH_SECRET to enable Google sign-in"
              }
              onClick={() =>
                authClient.signIn.social({
                  provider: "google",
                  callbackURL: "/",
                })
              }
              className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-500 px-3 py-1.5 text-xs font-semibold text-zinc-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:bg-zinc-800 disabled:text-zinc-400"
            >
              <LogIn className="h-3.5 w-3.5" />
              <span>{authConfigured ? "Sign in" : "Auth Setup Needed"}</span>
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
