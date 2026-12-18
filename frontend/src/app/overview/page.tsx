"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { AnalyticsDashboard, Job, PaginatedJobs } from "@/lib/types";
import { Briefcase, CalendarClock, Award, TrendingUp } from "lucide-react";

export default function OverviewPage() {
  const [analytics, setAnalytics] = useState<AnalyticsDashboard | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("intocareer_token") || "";
    Promise.all([
      apiFetch<AnalyticsDashboard>("/api/analytics/dashboard?days=90", {}, token),
      apiFetch<PaginatedJobs>("/api/jobs?sort_by=newest&page_size=20", {}, token),
    ])
      .then(([a, j]) => {
        setAnalytics(a);
        setJobs(j.items);
      })
      .finally(() => setLoading(false));
  }, []);

  const upcomingInterviews = jobs.filter((j) => j.interview_date).slice(0, 4);
  const upcomingDeadlines = jobs.filter((j) => j.deadline).slice(0, 4);

  const kpis = [
    { label: "Total Applications", value: analytics?.total_applications ?? 0, icon: Briefcase },
    { label: "Interviews Scheduled", value: analytics?.interviews_scheduled ?? 0, icon: CalendarClock },
    { label: "Offers Received", value: analytics?.offers_received ?? 0, icon: Award },
    { label: "Response Rate", value: `${analytics?.response_rate ?? 0}%`, icon: TrendingUp },
  ];

  return (
    <AppShell title="Overview" description="Live snapshot of your internship & job search">
      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-24 rounded-xl bg-slate-900/60 border border-slate-800 animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="space-y-6">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {kpis.map((k) => {
              const Icon = k.icon;
              return (
                <div key={k.label} className="p-4 rounded-xl bg-[#0E1320] border border-slate-800/80 flex items-center justify-between">
                  <div>
                    <div className="text-xs text-slate-400">{k.label}</div>
                    <div className="text-2xl font-semibold mt-1">{k.value}</div>
                  </div>
                  <div className="p-2.5 rounded-lg bg-indigo-500/10 text-indigo-400">
                    <Icon className="w-5 h-5" />
                  </div>
                </div>
              );
            })}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="p-5 rounded-xl bg-[#0E1320] border border-slate-800/80">
              <h2 className="text-sm font-semibold mb-4">Status Distribution</h2>
              {Object.keys(analytics?.status_breakdown || {}).length === 0 ? (
                <p className="text-xs text-slate-500">No applications yet. Add your first job in Applications.</p>
              ) : (
                <div className="space-y-2.5">
                  {Object.entries(analytics?.status_breakdown || {}).map(([status, count]) => (
                    <div key={status} className="flex items-center justify-between text-xs">
                      <span className="text-slate-300">{status}</span>
                      <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-200 font-medium">{count}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div className="p-5 rounded-xl bg-[#0E1320] border border-slate-800/80">
              <h2 className="text-sm font-semibold mb-4">Upcoming Interviews & Deadlines</h2>
              {upcomingInterviews.length === 0 && upcomingDeadlines.length === 0 ? (
                <p className="text-xs text-slate-500">No upcoming dates recorded.</p>
              ) : (
                <div className="space-y-2">
                  {upcomingInterviews.map((j) => (
                    <div key={`int-${j.id}`} className="text-xs flex justify-between p-2 rounded-lg bg-slate-900/70 border border-slate-800">
                      <span>Interview: {j.company} — {j.role}</span>
                      <span className="text-indigo-400">{new Date(j.interview_date!).toLocaleDateString()}</span>
                    </div>
                  ))}
                  {upcomingDeadlines.map((j) => (
                    <div key={`dl-${j.id}`} className="text-xs flex justify-between p-2 rounded-lg bg-slate-900/70 border border-slate-800">
                      <span>Deadline: {j.company} — {j.role}</span>
                      <span className="text-amber-400">{new Date(j.deadline!).toLocaleDateString()}</span>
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
