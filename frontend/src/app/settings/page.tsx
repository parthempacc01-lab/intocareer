"use client";

import { AppShell } from "@/components/AppShell";

export default function SettingsPage() {
  return (
    <AppShell title="Settings" description="Account and workspace preferences">
      <div className="max-w-xl p-5 rounded-xl bg-[#0E1320] border border-slate-800 text-xs space-y-2">
        <h2 className="text-sm font-semibold">IntoCareer Workspace</h2>
        <p className="text-slate-400">
          All application data, resumes, reminders, and analytics are isolated to your authenticated account.
        </p>
      </div>
    </AppShell>
  );
}
