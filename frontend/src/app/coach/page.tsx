"use client";

import { useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";

interface CoachMessage {
  role: "user" | "assistant";
  content: string;
  evidence?: string[];
  uncertainty_notes?: string[];
}

export default function CoachPage() {
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [messages, setMessages] = useState<CoachMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;
    const q = question.trim();
    setQuestion("");
    setMessages((prev) => [...prev, { role: "user", content: q }]);
    setLoading(true);
    try {
      const res = await api.request<{ conversation_id: number; message: CoachMessage }>("/api/coach/ask", {
        method: "POST",
        body: JSON.stringify({ question: q, conversation_id: conversationId }),
      });
      setConversationId(res.conversation_id);
      setMessages((prev) => [...prev, res.message]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell title="AI Career Coach" description="Context-aware guidance based on your profile, goals, and applications">
      <div className="max-w-4xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-semibold text-zinc-100">AI Career Coach</h1>
          <p className="text-sm text-zinc-400">
            Context-aware guidance grounded in your Career Profile, Goals, and Application history.
          </p>
        </div>

        <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-5 space-y-4 min-h-[360px]">
          {messages.length === 0 && (
            <p className="text-sm text-zinc-500">
              Ask something like: &ldquo;Which skills am I missing for backend internships?&rdquo;
            </p>
          )}
          {messages.map((m, idx) => (
            <div key={idx} className={`rounded-lg p-3 text-sm ${m.role === "user" ? "bg-indigo-600/20 text-zinc-100 ml-12" : "bg-zinc-950 border border-zinc-800 text-zinc-200 mr-12"}`}>
              <p>{m.content}</p>
              {m.evidence && m.evidence.length > 0 && (
                <div className="mt-2 text-xs text-zinc-400">
                  <span className="font-medium text-zinc-300">Evidence:</span> {m.evidence.join(" · ")}
                </div>
              )}
              {m.uncertainty_notes && m.uncertainty_notes.length > 0 && (
                <div className="mt-1 text-xs text-amber-300">
                  Note: {m.uncertainty_notes.join(" ")}
                </div>
              )}
            </div>
          ))}
        </div>

        <form onSubmit={handleAsk} className="flex gap-2">
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask your AI Career Coach..."
            className="flex-1 rounded-lg bg-zinc-950 border border-zinc-800 px-3 py-2 text-sm text-zinc-100"
          />
          <button
            type="submit"
            disabled={loading}
            className="rounded-lg bg-indigo-600 hover:bg-indigo-500 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
          >
            {loading ? "Thinking..." : "Ask"}
          </button>
        </form>
      </div>
    </AppShell>
  );
}
