"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";

interface OpportunityAnalysis {
  id: number;
  job_title: string;
  company_name: string;
  overall_score: number;
  skill_score: number;
  experience_score: number;
  project_score: number;
  education_score: number;
  location_score: number;
  methodology: string;
  strong_matches: string[];
  missing_skills: string[];
  project_evidence: string[];
  improvement_areas: string[];
}

export default function IntelligencePage() {
  const [analyses, setAnalyses] = useState<OpportunityAnalysis[]>([]);

  useEffect(() => {
    api
      .request<OpportunityAnalysis[]>("/api/intelligence/opportunities")
      .then(setAnalyses)
      .catch(() => {});
  }, []);

  return (
    <AppShell title="Opportunity Intelligence" description="Explainable profile-to-opportunity alignment and skill-gap analysis">
      <div className="max-w-5xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-semibold text-zinc-100">Opportunity Intelligence</h1>
          <p className="text-sm text-zinc-400">
            Explainable profile-to-opportunity alignment scores and gap analysis.
          </p>
        </div>

        {analyses.length === 0 ? (
          <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-8 text-center text-sm text-zinc-400">
            No opportunity analyses yet. Save a job in Discover and run an Opportunity Score.
          </div>
        ) : (
          <div className="space-y-4">
            {analyses.map((a) => (
              <div key={a.id} className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <h2 className="font-semibold text-zinc-100">
                      {a.job_title} · <span className="text-zinc-400 font-normal">{a.company_name}</span>
                    </h2>
                    <p className="text-xs text-zinc-500">{a.methodology}</p>
                  </div>
                  <div className="text-2xl font-bold text-indigo-400">{a.overall_score}%</div>
                </div>
                <div className="grid grid-cols-2 md:grid-cols-5 gap-2 text-xs text-zinc-300">
                  <div className="bg-zinc-950 p-2 rounded border border-zinc-800">Skills: {a.skill_score}%</div>
                  <div className="bg-zinc-950 p-2 rounded border border-zinc-800">Exp: {a.experience_score}%</div>
                  <div className="bg-zinc-950 p-2 rounded border border-zinc-800">Projects: {a.project_score}%</div>
                  <div className="bg-zinc-950 p-2 rounded border border-zinc-800">Edu: {a.education_score}%</div>
                  <div className="bg-zinc-950 p-2 rounded border border-zinc-800">Loc: {a.location_score}%</div>
                </div>
                {a.missing_skills.length > 0 && (
                  <div className="flex flex-wrap gap-1.5">
                    {a.missing_skills.map((s) => (
                      <span key={s} className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-300 text-xs border border-amber-500/20">
                        Missing: {s}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
