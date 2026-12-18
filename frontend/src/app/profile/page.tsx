"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";

interface ProfileSkill {
  id: number;
  skill_name: string;
  category: string;
  proficiency: string;
  is_user_confirmed: boolean;
  confidence: number;
}

interface Experience {
  id: number;
  company: string;
  title: string;
  start_date?: string;
  end_date?: string;
  description?: string;
  is_user_confirmed: boolean;
  confidence: number;
}

interface Education {
  id: number;
  institution: string;
  degree?: string;
  field_of_study?: string;
  is_user_confirmed: boolean;
  confidence: number;
}

interface Project {
  id: number;
  name: string;
  description?: string;
  technologies: string[];
  is_user_confirmed: boolean;
  confidence: number;
}

interface CareerProfile {
  id: number;
  headline?: string;
  summary?: string;
  location?: string;
  years_of_experience: number;
  certifications: string[];
  achievements: string[];
  confidence_scores: Record<string, number>;
  confirmed_fields: string[];
  experiences: Experience[];
  educations: Education[];
  projects: Project[];
  skills: ProfileSkill[];
}

export default function CareerProfilePage() {
  const [profile, setProfile] = useState<CareerProfile | null>(null);
  const [resumes, setResumes] = useState<{ id: number; title: string }[]>([]);
  const [headline, setHeadline] = useState("");
  const [summary, setSummary] = useState("");
  const [location, setLocation] = useState("");
  const [saving, setSaving] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    try {
      const [p, r] = await Promise.all([
        api.request<CareerProfile>("/api/profile"),
        api.request<{ id: number; title: string }[]>("/api/resumes"),
      ]);
      setProfile(p);
      setHeadline(p.headline || "");
      setSummary(p.summary || "");
      setLocation(p.location || "");
      setResumes(r);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to load career profile");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const handleSave = async () => {
    setSaving(true);
    setError(null);
    try {
      const updated = await api.request<CareerProfile>("/api/profile", {
        method: "PATCH",
        body: JSON.stringify({ headline, summary, location }),
      });
      setProfile(updated);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to save profile");
    } finally {
      setSaving(false);
    }
  };

  const handleSyncResume = async (resumeId: number) => {
    setSyncing(true);
    setError(null);
    try {
      const updated = await api.request<CareerProfile>(`/api/profile/sync-resume/${resumeId}`, {
        method: "POST",
      });
      setProfile(updated);
      setHeadline(updated.headline || "");
      setSummary(updated.summary || "");
      setLocation(updated.location || "");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to sync resume");
    } finally {
      setSyncing(false);
    }
  };

  return (
    <AppShell title="Career Profile" description="Your structured professional profile and resume insights">
      <div className="max-w-5xl mx-auto space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-semibold text-zinc-100">Career Profile</h1>
            <p className="text-sm text-zinc-400">
              Structured profile with AI extraction confidence &amp; user-confirmed protection.
            </p>
          </div>
          {resumes.length > 0 && (
            <div className="flex items-center gap-2">
              <select
                aria-label="Select resume to sync"
                onChange={(e) => e.target.value && handleSyncResume(Number(e.target.value))}
                disabled={syncing}
                defaultValue=""
                className="rounded-lg bg-zinc-900 border border-zinc-700 px-3 py-2 text-sm text-zinc-200"
              >
                <option value="" disabled>
                  {syncing ? "Syncing..." : "Sync from Resume..."}
                </option>
                {resumes.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.title}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        {error && (
          <div className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
            {error}
          </div>
        )}

        {!profile ? (
          <div className="h-48 rounded-xl bg-zinc-900/60 animate-pulse border border-zinc-800" />
        ) : (
          <>
            <section className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-medium text-zinc-300 uppercase tracking-wider">
                  Core Identity
                </h2>
                {profile.confidence_scores?.summary !== undefined && (
                  <span className="text-xs text-zinc-400">
                    Extraction confidence: {Math.round(profile.confidence_scores.summary * 100)}%
                  </span>
                )}
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <input
                  value={headline}
                  onChange={(e) => setHeadline(e.target.value)}
                  placeholder="Headline (e.g., Backend Engineer | Python & FastAPI)"
                  className="rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
                />
                <input
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="Location (e.g., San Francisco, CA / Remote)"
                  className="rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
                />
              </div>
              <textarea
                value={summary}
                onChange={(e) => setSummary(e.target.value)}
                rows={3}
                placeholder="Professional summary..."
                className="w-full rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
              />
              <button
                onClick={handleSave}
                disabled={saving}
                className="rounded-lg bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
              >
                {saving ? "Saving..." : "Save & Confirm"}
              </button>
            </section>

            <section className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-3">
              <h2 className="text-sm font-medium text-zinc-300 uppercase tracking-wider">
                Normalized Skills ({profile.skills.length})
              </h2>
              <div className="flex flex-wrap gap-2">
                {profile.skills.map((s) => (
                  <span
                    key={s.id}
                    className="inline-flex items-center gap-1.5 rounded-full border border-zinc-700 bg-zinc-950 px-3 py-1 text-xs text-zinc-200"
                  >
                    <span>{s.skill_name}</span>
                    <span className="text-zinc-500">({s.category})</span>
                    {s.is_user_confirmed && <span className="text-emerald-400">✓</span>}
                  </span>
                ))}
                {profile.skills.length === 0 && (
                  <p className="text-sm text-zinc-500">No skills extracted yet. Sync a resume to populate.</p>
                )}
              </div>
            </section>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <section className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-3">
                <h2 className="text-sm font-medium text-zinc-300 uppercase tracking-wider">
                  Experience ({profile.experiences.length})
                </h2>
                {profile.experiences.map((exp) => (
                  <div key={exp.id} className="rounded-lg border border-zinc-800 bg-zinc-950 p-3 space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-medium text-sm text-zinc-100">{exp.title}</span>
                      <span className="text-xs text-zinc-500">{Math.round(exp.confidence * 100)}% conf</span>
                    </div>
                    <p className="text-xs text-zinc-400">{exp.company}</p>
                  </div>
                ))}
              </section>

              <section className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-3">
                <h2 className="text-sm font-medium text-zinc-300 uppercase tracking-wider">
                  Projects ({profile.projects.length})
                </h2>
                {profile.projects.map((proj) => (
                  <div key={proj.id} className="rounded-lg border border-zinc-800 bg-zinc-950 p-3 space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-medium text-sm text-zinc-100">{proj.name}</span>
                      <span className="text-xs text-zinc-500">{Math.round(proj.confidence * 100)}% conf</span>
                    </div>
                    <div className="flex flex-wrap gap-1 pt-1">
                      {proj.technologies.map((t) => (
                        <span key={t} className="text-[11px] bg-zinc-800 text-zinc-300 px-1.5 py-0.5 rounded">
                          {t}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </section>
            </div>
          </>
        )}
      </div>
    </AppShell>
  );
}
