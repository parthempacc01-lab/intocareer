"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { MatchResult, Resume } from "@/lib/types";

export default function MatcherPage() {
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [selectedResumeId, setSelectedResumeId] = useState<number | "">("");
  const [title, setTitle] = useState("My Resume");
  const [file, setFile] = useState<File | null>(null);
  const [jd, setJd] = useState("");
  const [result, setResult] = useState<MatchResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("intocareer_token") || "";
    apiFetch<Resume[]>("/api/resumes", {}, token).then((list) => {
      setResumes(list);
      if (list.length > 0) setSelectedResumeId(list[0].id);
    });
  }, []);

  async function handleUpload(e: React.FormEvent) {
    e.preventDefault();
    if (!file) return;
    setError("");
    const token = localStorage.getItem("intocareer_token") || "";
    const form = new FormData();
    form.append("title", title);
    form.append("file", file);
    try {
      const uploaded = await apiFetch<Resume>("/api/resumes/upload", { method: "POST", body: form }, token);
      setResumes((prev) => [uploaded, ...prev]);
      setSelectedResumeId(uploaded.id);
      setFile(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    }
  }

  async function handleMatch(e: React.FormEvent) {
    e.preventDefault();
    if (!selectedResumeId || !jd.trim()) return;
    setLoading(true);
    setError("");
    try {
      const token = localStorage.getItem("intocareer_token") || "";
      const res = await apiFetch<MatchResult>(
        "/api/match",
        { method: "POST", body: JSON.stringify({ resume_id: Number(selectedResumeId), job_description: jd }) },
        token
      );
      setResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Matching failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <AppShell title="AI Resume Matcher" description="Explainable skill-gap and semantic similarity analysis">
      {error && <div className="mb-4 p-3 rounded-lg bg-red-950/60 border border-red-800 text-red-200 text-xs">{error}</div>}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="space-y-4">
          <form onSubmit={handleUpload} className="p-5 rounded-xl bg-[#0E1320] border border-slate-800 space-y-3 text-xs">
            <h2 className="text-sm font-semibold">1. Upload Resume (PDF / TXT / MD, max 5MB)</h2>
            <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Resume title" className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" />
            <input type="file" accept=".pdf,.txt,.md" onChange={(e) => setFile(e.target.files?.[0] || null)} className="w-full text-slate-400" />
            <button disabled={!file} className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-50">Upload Resume</button>
          </form>

          <form onSubmit={handleMatch} className="p-5 rounded-xl bg-[#0E1320] border border-slate-800 space-y-3 text-xs">
            <h2 className="text-sm font-semibold">2. Match Against Job Description</h2>
            <select value={selectedResumeId} onChange={(e) => setSelectedResumeId(Number(e.target.value))} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800">
              <option value="">Select a resume...</option>
              {resumes.map((r) => (
                <option key={r.id} value={r.id}>{r.title} ({r.extracted_skills.length} skills)</option>
              ))}
            </select>
            <textarea rows={7} value={jd} onChange={(e) => setJd(e.target.value)} placeholder="Paste the job description here..." className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" />
            <button disabled={loading || !selectedResumeId || !jd.trim()} className="w-full py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 font-medium">
              {loading ? "Analyzing..." : "Run Explainable Match"}
            </button>
          </form>
        </div>

        <div className="p-5 rounded-xl bg-[#0E1320] border border-slate-800 space-y-4">
          <h2 className="text-sm font-semibold">Match Analysis & Evidence</h2>
          {!result ? (
            <p className="text-xs text-slate-500">Upload a resume and paste a job description to see skill coverage, semantic similarity, and evidence snippets.</p>
          ) : (
            <div className="space-y-4 text-xs">
              <div className="grid grid-cols-3 gap-3">
                <div className="p-3 rounded-lg bg-slate-900 border border-slate-800">
                  <div className="text-slate-400">Overall Score</div>
                  <div className="text-xl font-bold text-indigo-400">{result.overall_score}%</div>
                </div>
                <div className="p-3 rounded-lg bg-slate-900 border border-slate-800">
                  <div className="text-slate-400">Skill Coverage</div>
                  <div className="text-xl font-bold">{result.skill_coverage}%</div>
                </div>
                <div className="p-3 rounded-lg bg-slate-900 border border-slate-800">
                  <div className="text-slate-400">Semantic Sim.</div>
                  <div className="text-xl font-bold">{result.semantic_similarity}%</div>
                </div>
              </div>

              <div>
                <div className="text-slate-400 mb-1">Matched Skills</div>
                <div className="flex flex-wrap gap-1.5">
                  {result.matched_skills.map((s) => (
                    <span key={s} className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">{s}</span>
                  ))}
                </div>
              </div>

              <div>
                <div className="text-slate-400 mb-1">Missing Skills</div>
                <div className="flex flex-wrap gap-1.5">
                  {result.missing_skills.map((s) => (
                    <span key={s} className="px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 border border-amber-500/30">{s}</span>
                  ))}
                </div>
              </div>

              <div>
                <div className="text-slate-400 mb-1">Recommendations</div>
                <ul className="list-disc pl-4 space-y-1 text-slate-300">
                  {result.recommendations.map((rec, i) => <li key={i}>{rec}</li>)}
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
}
