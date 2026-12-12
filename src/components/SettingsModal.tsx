"use client";

import React, { useState } from "react";
import { Calendar, ShieldCheck, X } from "lucide-react";
import { UserProfile } from "@/types/learning";

interface SettingsModalProps {
  open: boolean;
  onClose: () => void;
  profile: UserProfile;
  onSaveProfile: (p: UserProfile) => void;
}

export function SettingsModal({ open, onClose, profile, onSaveProfile }: SettingsModalProps) {
  if (!open) return null;
  return <SettingsDialog onClose={onClose} profile={profile} onSaveProfile={onSaveProfile} />;
}

function SettingsDialog({
  onClose,
  profile,
  onSaveProfile,
}: Omit<SettingsModalProps, "open">) {
  const [draftProfile, setDraftProfile] = useState<UserProfile>(profile);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    onSaveProfile(draftProfile);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm">
      <div className="w-full max-w-xl rounded-2xl border border-zinc-800 bg-zinc-900 shadow-2xl">
        <div className="flex items-center justify-between border-b border-zinc-800 px-5 py-4">
          <div>
            <h2 className="text-base font-semibold text-zinc-100">
              Study Timeline & Learning Path Preferences
            </h2>
            <p className="text-xs text-zinc-400">
              AI Coach provider & keys are managed strictly on the server via environment variables.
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

          <div className="flex items-start gap-2 rounded-lg border border-zinc-800 bg-zinc-950/70 p-3 text-[11px] text-zinc-400">
            <ShieldCheck className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
            <span>
              In <strong>Proving Ground</strong> mode, all AI coaching, hints, and approach selectors are locked out.
            </span>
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
