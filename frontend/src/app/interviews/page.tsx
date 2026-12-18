"use client";

import { useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";
import { InterviewSession } from "@/lib/types";

export default function InterviewsPage() {
  const [jd, setJd] = useState("");
  const [session, setSession] = useState<InterviewSession | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);

  async function handleGenerate(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      const token = localStorage.getItem("intocareer_token") || "";
      const s = await apiFetch<InterviewSession>(
        "/api/interviews/generate",
        { method: "POST", body: JSON.stringify({ job_description: jd }) },
        token
      );
      setSession(s);
    } finally {
      setLoading(false);
    }
  }

  async function handleEvaluate(questionId: string) {
    if (!session || !answers[questionId]) return;
    const token = localStorage.getItem("intocareer_token") || "";
    const updated = await apiFetch<InterviewSession>(
      "/api/interviews/evaluate",
      { method: "POST", body: JSON.stringify({ session_id: session.id, question_id: questionId, answer: answers[questionId] }) },
      token
    );
    setSession(updated);
  }

  return (
    <AppShell title="Interview Preparation" description="Generate role-specific questions and evaluate answers against a rubric">
      <div className="space-y-6 max-w-4xl">
        <form onSubmit={handleGenerate} className="p-5 rounded-xl bg-[#0E1320] border border-slate-800 space-y-3 text-xs">
          <textarea
            rows={3}
            value={jd}
            onChange={(e) => setJd(e.target.value)}
            placeholder="Paste a job description to generate tailored technical, system design, and behavioral questions..."
            className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800"
          />
          <button disabled={loading || !jd.trim()} className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 font-medium">
            {loading ? "Generating..." : "Generate Interview Session"}
          </button>
        </form>

        {session && (
          <div className="space-y-4">
            {session.questions.map((q) => {
              const ev = session.evaluations.find((e) => e.question_id === q.id);
              return (
                <div key={q.id} className="p-5 rounded-xl bg-[#0E1320] border border-slate-800 space-y-3 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">{q.category}</span>
                    {ev && <span className="font-semibold text-emerald-400">Score: {ev.score}%</span>}
                  </div>
                  <p className="text-sm font-medium text-slate-100">{q.question}</p>
                  <textarea
                    rows={3}
                    value={answers[q.id] || ""}
                    onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                    placeholder="Write your answer (min 10 chars)..."
                    className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800"
                  />
                  <button onClick={() => handleEvaluate(q.id)} className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700">
                    Evaluate Answer
                  </button>
                  {ev && (
                    <div className="p-3 rounded-lg bg-slate-900/70 border border-slate-800 space-y-1">
                      <div className="text-emerald-300">Strengths: {ev.strengths.join("; ")}</div>
                      <div className="text-amber-300">Improvements: {ev.improvements.join("; ")}</div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>
    </AppShell>
  );
}
