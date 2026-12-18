"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";

interface JobPosting {
  id: number;
  company_name: string;
  title: string;
  location?: string;
  work_mode: string;
  employment_type: string;
  experience_level?: string;
  required_skills: string[];
  preferred_skills: string[];
  source_name: string;
  retrieved_at: string;
}

export default function DiscoverPage() {
  const [postings, setPostings] = useState<JobPosting[]>([]);
  const [company, setCompany] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [saving, setSaving] = useState(false);

  const load = async () => {
    const data = await api.request<JobPosting[]>("/api/discover/postings");
    setPostings(data);
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const handleSaveManual = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.request("/api/discover/postings", {
        method: "POST",
        body: JSON.stringify({
          company_name: company,
          title,
          description,
          source_name: "manual_paste",
        }),
      });
      setCompany("");
      setTitle("");
      setDescription("");
      await load();
    } finally {
      setSaving(false);
    }
  };

  const handleImport = async (id: number) => {
    await api.request(`/api/discover/postings/${id}/import`, { method: "POST" });
    alert("Imported to Applications tracker!");
  };

  return (
    <AppShell title="Job Discovery" description="Analyze job descriptions and add opportunities to your tracker">
      <div className="max-w-5xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-semibold text-zinc-100">Job Discovery &amp; Intelligence</h1>
          <p className="text-sm text-zinc-400">
            Paste or save job descriptions to extract required skills, experience level, and import to your tracker.
          </p>
        </div>

        <form onSubmit={handleSaveManual} className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <input
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              placeholder="Company Name"
              className="rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
              required
            />
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Role Title"
              className="rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
              required
            />
          </div>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={4}
            placeholder="Paste full job description..."
            className="w-full rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
            required
          />
          <button
            type="submit"
            disabled={saving}
            className="rounded-lg bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
          >
            {saving ? "Analyzing..." : "Analyze & Save Opportunity"}
          </button>
        </form>

        <div className="space-y-3">
          {postings.map((p) => (
            <div key={p.id} className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <h2 className="font-semibold text-zinc-100">
                    {p.title} · <span className="text-zinc-400 font-normal">{p.company_name}</span>
                  </h2>
                  <p className="text-xs text-zinc-500">
                    {p.employment_type} · {p.work_mode} · {p.experience_level} · Source: {p.source_name}
                  </p>
                </div>
                <button
                  onClick={() => handleImport(p.id)}
                  className="rounded-lg border border-zinc-700 hover:bg-zinc-800 px-3 py-1.5 text-xs text-zinc-200"
                >
                  Import to Tracker
                </button>
              </div>
              <div className="flex flex-wrap gap-1.5 pt-1">
                {p.required_skills.map((s) => (
                  <span key={s} className="px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-300 text-xs border border-indigo-500/20">
                    {s}
                  </span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
