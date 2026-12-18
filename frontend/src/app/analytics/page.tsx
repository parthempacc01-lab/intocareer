"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { AnalyticsDashboard } from "@/lib/types";

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsDashboard | null>(null);

  useEffect(() => {
    const token = localStorage.getItem("intocareer_token") || "";
    apiFetch<AnalyticsDashboard>("/api/analytics/dashboard?days=90", {}, token).then(setData);
  }, []);

  return (
    <AppShell title="Analytics" description="Conversion rates, weekly activity, and skill gaps derived from ApplicationEvents">
      {!data ? (
        <div className="h-40 rounded-xl bg-slate-900/60 border border-slate-800 animate-pulse" />
      ) : (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div className="p-4 rounded-xl bg-[#0E1320] border border-slate-800">
              <div className="text-slate-400">Interview Conversion Rate</div>
              <div className="text-2xl font-bold mt-1">{data.interview_conversion_rate}%</div>
            </div>
            <div className="p-4 rounded-xl bg-[#0E1320] border border-slate-800">
              <div className="text-slate-400">Offer Conversion Rate</div>
              <div className="text-2xl font-bold mt-1">{data.application_success_rate}%</div>
            </div>
            <div className="p-4 rounded-xl bg-[#0E1320] border border-slate-800">
              <div className="text-slate-400">Response Rate</div>
              <div className="text-2xl font-bold mt-1">{data.response_rate}%</div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 text-xs">
            <div className="p-5 rounded-xl bg-[#0E1320] border border-slate-800">
              <h2 className="text-sm font-semibold mb-3">Top Missing Skills</h2>
              {data.top_missing_skills.length === 0 ? (
                <p className="text-slate-500">Run AI Resume Matcher to track missing skills.</p>
              ) : (
                <div className="space-y-2">
                  {data.top_missing_skills.map((item) => (
                    <div key={item.skill} className="flex justify-between p-2 rounded bg-slate-900">
                      <span>{item.skill}</span>
                      <span className="text-amber-400 font-medium">{item.count}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="p-5 rounded-xl bg-[#0E1320] border border-slate-800">
              <h2 className="text-sm font-semibold mb-3">Weekly Application Activity</h2>
              {data.weekly_activity.length === 0 ? (
                <p className="text-slate-500">No weekly activity recorded yet.</p>
              ) : (
                <div className="space-y-2">
                  {data.weekly_activity.map((w) => (
                    <div key={w.week} className="flex justify-between p-2 rounded bg-slate-900">
                      <span>{w.week}</span>
                      <span className="text-indigo-400 font-medium">{w.applications} apps</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
