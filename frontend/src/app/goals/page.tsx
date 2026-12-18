"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";

interface CareerGoal {
  id: number;
  target_title: string;
  preferred_industries: string[];
  preferred_locations: string[];
  work_mode: string;
  experience_level: string;
  preferred_technologies: string[];
  min_salary?: number;
  max_salary?: number;
  is_primary: boolean;
}

interface GoalComparison {
  goal_id: number;
  target_title: string;
  matched_technologies: string[];
  missing_technologies: string[];
  technology_coverage: number;
  location_match: boolean;
  experience_gap_summary: string;
}

export default function CareerGoalsPage() {
  const [goals, setGoals] = useState<CareerGoal[]>([]);
  const [comparisons, setComparisons] = useState<Record<number, GoalComparison>>({});
  const [title, setTitle] = useState("");
  const [techs, setTechs] = useState("");
  const [workMode, setWorkMode] = useState("hybrid");
  const [level, setLevel] = useState("intern");
  const [creating, setCreating] = useState(false);

  const load = async () => {
    const list = await api.request<CareerGoal[]>("/api/goals");
    setGoals(list);
    const entries = await Promise.all(
      list.map(async (g) => [g.id, await api.request<GoalComparison>(`/api/goals/${g.id}/compare`)] as const)
    );
    setComparisons(Object.fromEntries(entries));
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    setCreating(true);
    try {
      await api.request("/api/goals", {
        method: "POST",
        body: JSON.stringify({
          target_title: title.trim(),
          work_mode: workMode,
          experience_level: level,
          preferred_technologies: techs
            .split(",")
            .map((t) => t.trim())
            .filter(Boolean),
          is_primary: goals.length === 0,
        }),
      });
      setTitle("");
      setTechs("");
      await load();
    } finally {
      setCreating(false);
    }
  };

  return (
    <AppShell title="Career Goals" description="Define target roles and compare them with your current profile">
      <div className="max-w-5xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-semibold text-zinc-100">Career Goals &amp; Target Roles</h1>
          <p className="text-sm text-zinc-400">
            Define target roles and compare them against your current Career Profile.
          </p>
        </div>

        <form onSubmit={handleCreate} className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Target Role (e.g., Backend Engineer)"
              className="rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
              required
            />
            <select
              value={workMode}
              onChange={(e) => setWorkMode(e.target.value)}
              className="rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
            >
              <option value="remote">Remote</option>
              <option value="hybrid">Hybrid</option>
              <option value="onsite">Onsite</option>
            </select>
            <select
              value={level}
              onChange={(e) => setLevel(e.target.value)}
              className="rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
            >
              <option value="intern">Intern</option>
              <option value="entry">Entry</option>
              <option value="mid">Mid</option>
              <option value="senior">Senior</option>
            </select>
          </div>
          <input
            value={techs}
            onChange={(e) => setTechs(e.target.value)}
            placeholder="Preferred technologies (comma-separated: Python, FastAPI, PostgreSQL, Redis)"
            className="w-full rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
          />
          <button
            type="submit"
            disabled={creating}
            className="rounded-lg bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
          >
            {creating ? "Adding..." : "Add Target Role"}
          </button>
        </form>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {goals.map((g) => {
            const cmp = comparisons[g.id];
            return (
              <div key={g.id} className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <h2 className="font-semibold text-zinc-100">{g.target_title}</h2>
                  <span className="text-xs px-2 py-0.5 rounded bg-zinc-800 text-zinc-300">
                    {g.experience_level} · {g.work_mode}
                  </span>
                </div>
                {cmp && (
                  <div className="space-y-2 text-xs">
                    <div className="flex justify-between text-zinc-300">
                      <span>Tech coverage</span>
                      <span className="font-medium">{Math.round(cmp.technology_coverage * 100)}%</span>
                    </div>
                    <p className="text-zinc-400">{cmp.experience_gap_summary}</p>
                    {cmp.missing_technologies.length > 0 && (
                      <div className="flex flex-wrap gap-1 pt-1">
                        {cmp.missing_technologies.map((t) => (
                          <span key={t} className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-300 border border-amber-500/20">
                            Missing: {t}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </AppShell>
  );
}
