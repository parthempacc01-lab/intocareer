"use client";

import { useEffect, useState } from "react";
import { X, Trash2, Edit2, ExternalLink } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { ApplicationEvent, Job } from "@/lib/types";

export function JobDetailDrawer({
  job,
  onClose,
  onEdit,
  onDelete,
}: {
  job: Job | null;
  onClose: () => void;
  onEdit: (job: Job) => void;
  onDelete: (id: number) => void;
}) {
  const [events, setEvents] = useState<ApplicationEvent[]>([]);

  useEffect(() => {
    if (!job) return;
    const token = localStorage.getItem("intocareer_token") || "";
    apiFetch<ApplicationEvent[]>(`/api/jobs/${job.id}/events`, {}, token)
      .then(setEvents)
      .catch(() => setEvents([]));
  }, [job]);

  if (!job) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/60">
      <div className="w-full max-w-lg bg-[#0E1320] border-l border-slate-800 h-full overflow-y-auto p-6 space-y-5">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="text-lg font-semibold">{job.company}</h2>
            <p className="text-sm text-slate-400">{job.role} · {job.location}</p>
          </div>
          <div className="flex items-center gap-1.5">
            <button onClick={() => onEdit(job)} className="p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 hover:text-white" title="Edit">
              <Edit2 className="w-3.5 h-3.5" />
            </button>
            <button onClick={() => onDelete(job.id)} className="p-2 rounded-lg bg-slate-900 border border-slate-800 text-red-400 hover:bg-red-950/50" title="Delete">
              <Trash2 className="w-3.5 h-3.5" />
            </button>
            <button onClick={onClose} className="p-2 rounded-lg text-slate-400 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        <div className="flex flex-wrap gap-2 text-xs">
          <span className="px-2.5 py-1 rounded-md bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">{job.status}</span>
          <span className="px-2.5 py-1 rounded-md bg-slate-900 border border-slate-800 text-slate-300">{job.employment_type || "Internship"}</span>
          {job.salary_range && <span className="px-2.5 py-1 rounded-md bg-slate-900 border border-slate-800 text-slate-300">{job.salary_range}</span>}
          {job.job_url && (
            <a href={job.job_url} target="_blank" rel="noreferrer" className="px-2.5 py-1 rounded-md bg-slate-900 border border-slate-800 text-indigo-400 flex items-center gap-1">
              Posting <ExternalLink className="w-3 h-3" />
            </a>
          )}
        </div>

        {job.description && (
          <div>
            <h3 className="text-xs font-semibold uppercase text-slate-400 mb-1.5">Description</h3>
            <p className="text-xs text-slate-300 whitespace-pre-wrap leading-relaxed bg-slate-900/60 p-3 rounded-lg border border-slate-800">
              {job.description}
            </p>
          </div>
        )}

        {job.notes && (
          <div>
            <h3 className="text-xs font-semibold uppercase text-slate-400 mb-1.5">Notes</h3>
            <p className="text-xs text-slate-300 whitespace-pre-wrap bg-slate-900/60 p-3 rounded-lg border border-slate-800">{job.notes}</p>
          </div>
        )}

        <div>
          <h3 className="text-xs font-semibold uppercase text-slate-400 mb-2">Activity Timeline</h3>
          {events.length === 0 ? (
            <p className="text-xs text-slate-500">No events recorded yet.</p>
          ) : (
            <div className="space-y-2">
              {events.map((ev) => (
                <div key={ev.id} className="text-xs p-2.5 rounded-lg bg-slate-900/60 border border-slate-800 flex justify-between gap-2">
                  <span className="text-slate-200">{ev.summary}</span>
                  <span className="text-slate-500 shrink-0">{new Date(ev.created_at).toLocaleDateString()}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
