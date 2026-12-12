"use client";

import React, { useEffect, useState } from "react";
import { Bot, Calendar, ShieldCheck, X } from "lucide-react";
import { AiSettings, UserProfile } from "@/types/learning";

interface SettingsModalProps {
  open: boolean;
  onClose: () => void;
  profile: UserProfile;
  aiSettings: AiSettings;
  onSaveProfile: (p: UserProfile) => void;
  onSaveAi: (a: AiSettings) => void;
}

const PROVIDER_DEFAULTS: Record<AiSettings["provider"], string> = {
  "built-in": "ast-watchdog-v1",
  gemini: "gemini-2.5-flash",
  openai: "gpt-4o-mini",
  groq: "llama-3.3-70b-versatile",
  ollama: "qwen2.5-coder:7b",
};

export function SettingsModal({
  open,
  onClose,
  profile,
  aiSettings,
  onSaveProfile,
  onSaveAi,
}: SettingsModalProps) {
  const [draftProfile, setDraftProfile] = useState<UserProfile>(profile);
  const [draftAi, setDraftAi] = useState<AiSettings>(aiSettings);

  useEffect(() => {
    if (open) {
      setDraftProfile(profile);
      setDraftAi(aiSettings);
    }
  }, [open, profile, aiSettings]);

  if (!open) return null;

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    onSaveProfile(draftProfile);
    onSaveAi(draftAi);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm">
      <div className="w-full max-w-xl rounded-2xl border border-zinc-800 bg-zinc-900 shadow-2xl">
        <div className="flex items-center justify-between border-b border-zinc-800 px-5 py-4">
          <div>
            <h2 className="text-base font-semibold text-zinc-100">
              Study Timeline & Mentor Configuration
            </h2>
            <p className="text-xs text-zinc-400">
              Saved locally in your browser. Built-in AST Watchdog works 100% free with zero keys.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSave} className="space-y-6 p-5">
          {/* Study Goal & Timeline */}
          <div className="space-y-3">
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-400">
              <Calendar className="h-3.5 w-3.5" />
              <span>Goal & Sprint Timeline</span>
            </div>
            <div className="grid gap-3 sm:grid-cols-3">
              <label className="space-y-1 text-xs">
                <span className="text-zinc-400">Target Role</span>
                <select
                  value={draftProfile.targetRole}
                  onChange={(e) =>
                    setDraftProfile({
                      ...draftProfile,
                      targetRole: e.target.value as UserProfile["targetRole"],
                    })
                  }
                  className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-2.5 py-2 text-zinc-100 outline-none focus:border-emerald-500"
                >
                  <option value="AI/ML Engineer">AI/ML Engineer</option>
                  <option value="Python Backend Dev">Python Backend Dev</option>
                  <option value="Full-Stack + DSA">Full-Stack + DSA</option>
                </select>
              </label>

              <label className="space-y-1 text-xs">
                <span className="text-zinc-400">Sprint Length</span>
                <select
                  value={draftProfile.timelineDays}
                  onChange={(e) =>
                    setDraftProfile({
                      ...draftProfile,
                      timelineDays: Number(e.target.value) as 7 | 14 | 30,
                    })
                  }
                  className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-2.5 py-2 text-zinc-100 outline-none focus:border-emerald-500"
                >
                  <option value={7}>7-Day Crash Sprint</option>
                  <option value={14}>14-Day Job Prep</option>
                  <option value={30}>30-Day Mastery</option>
                </select>
              </label>

              <label className="space-y-1 text-xs">
                <span className="text-zinc-400">Daily Target (min)</span>
                <input
                  type="number"
                  min={15}
                  max={240}
                  step={15}
                  value={draftProfile.dailyMinutes}
                  onChange={(e) =>
                    setDraftProfile({
                      ...draftProfile,
                      dailyMinutes: Math.max(15, Number(e.target.value) || 45),
                    })
                  }
                  className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-2.5 py-2 text-zinc-100 outline-none focus:border-emerald-500"
                />
              </label>
            </div>
          </div>

          {/* Optional Socratic LLM Mentor */}
          <div className="space-y-3 border-t border-zinc-800 pt-4">
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-violet-400">
              <Bot className="h-3.5 w-3.5" />
              <span>Mentor Engine (Always Socratic—Never Spoils Answers)</span>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <label className="space-y-1 text-xs">
                <span className="text-zinc-400">Mentor Provider</span>
                <select
                  value={draftAi.provider}
                  onChange={(e) => {
                    const provider = e.target.value as AiSettings["provider"];
                    setDraftAi({
                      ...draftAi,
                      provider,
                      model: PROVIDER_DEFAULTS[provider],
                    });
                  }}
                  className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-2.5 py-2 text-zinc-100 outline-none focus:border-violet-500"
                >
                  <option value="built-in">Built-in AST + Friendly Traceback (Free)</option>
                  <option value="gemini">Google Gemini (BYOK / .env)</option>
                  <option value="groq">Groq Llama 3.3 (BYOK / .env)</option>
                  <option value="openai">OpenAI GPT-4o-mini (BYOK / .env)</option>
                  <option value="ollama">Local Ollama</option>
                </select>
              </label>

              <label className="space-y-1 text-xs">
                <span className="text-zinc-400">Model ID</span>
                <input
                  type="text"
                  disabled={draftAi.provider === "built-in"}
                  value={draftAi.model}
                  onChange={(e) => setDraftAi({ ...draftAi, model: e.target.value })}
                  placeholder="gemini-2.5-flash"
                  className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-2.5 py-2 text-zinc-100 outline-none focus:border-violet-500 disabled:opacity-50"
                />
              </label>
            </div>

            {draftAi.provider !== "built-in" && draftAi.provider !== "ollama" && (
              <label className="block space-y-1 text-xs">
                <span className="text-zinc-400">
                  API Key (optional if set in server `.env`, stays in browser localStorage)
                </span>
                <input
                  type="password"
                  value={draftAi.apiKey}
                  onChange={(e) => setDraftAi({ ...draftAi, apiKey: e.target.value })}
                  placeholder="Paste API key or leave blank to use server .env"
                  className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-2.5 py-2 text-zinc-100 outline-none focus:border-violet-500"
                />
              </label>
            )}

            {draftAi.provider === "ollama" && (
              <label className="block space-y-1 text-xs">
                <span className="text-zinc-400">Ollama Base URL</span>
                <input
                  type="text"
                  value={draftAi.ollamaUrl}
                  onChange={(e) => setDraftAi({ ...draftAi, ollamaUrl: e.target.value })}
                  placeholder="http://localhost:11434"
                  className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-2.5 py-2 text-zinc-100 outline-none focus:border-violet-500"
                />
              </label>
            )}

            <div className="flex items-start gap-2 rounded-lg border border-zinc-800 bg-zinc-950/70 p-2.5 text-[11px] text-zinc-400">
              <ShieldCheck className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
              <span>
                In <strong>Proving Ground</strong> mode, all AI coaching, hints, and approach selectors are strictly disabled regardless of provider.
              </span>
            </div>
          </div>

          <div className="flex items-center justify-end gap-2 border-t border-zinc-800 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg border border-zinc-700 px-3.5 py-2 text-xs font-medium text-zinc-300 hover:bg-zinc-800"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="rounded-lg bg-emerald-500 px-4 py-2 text-xs font-semibold text-zinc-950 hover:bg-emerald-400"
            >
              Save Preferences
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
