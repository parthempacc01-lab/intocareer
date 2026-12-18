"use client";

import { useCallback, useEffect, useState } from "react";
import {
  DndContext,
  DragEndEvent,
  KeyboardSensor,
  PointerSensor,
  TouchSensor,
  useDroppable,
  useSensor,
  useSensors,
} from "@dnd-kit/core";
import { useDraggable } from "@dnd-kit/core";
import { LayoutGrid, List } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { JobFormDrawer } from "@/components/JobFormDrawer";
import { JobDetailDrawer } from "@/components/JobDetailDrawer";
import { apiFetch } from "@/lib/api";
import { Job, JobStatus, PaginatedJobs } from "@/lib/types";

const STATUSES: JobStatus[] = ["Saved", "Applied", "OA", "Interview", "Offer", "Rejected"];

function DraggableJobCard({
  job,
  onSelect,
  onStatusChange,
}: {
  job: Job;
  onSelect: (j: Job) => void;
  onStatusChange: (id: number, s: JobStatus) => void;
}) {
  const { attributes, listeners, setNodeRef, transform, isDragging } = useDraggable({
    id: `job-${job.id}`,
    data: { job },
  });

  const style = transform
    ? { transform: `translate3d(${transform.x}px, ${transform.y}px, 0)` }
    : undefined;

  return (
    <div
      ref={setNodeRef}
      style={style}
      className={`bg-[#0E1320] border border-slate-800 rounded-xl p-3 space-y-2 hover:border-indigo-500/40 transition-colors ${
        isDragging ? "opacity-60 ring-2 ring-indigo-500" : ""
      }`}
    >
      <div className="flex items-start justify-between gap-2">
        <button onClick={() => onSelect(job)} className="text-left min-w-0 flex-1">
          <div className="font-medium text-sm truncate">{job.company}</div>
          <div className="text-xs text-slate-400 truncate">{job.role}</div>
        </button>
        <button
          {...listeners}
          {...attributes}
          aria-label={`Drag ${job.company}`}
          className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-400 cursor-grab active:cursor-grabbing"
        >
          ⋮⋮
        </button>
      </div>

      <div className="flex items-center justify-between text-[11px] text-slate-500">
        <span>{job.location}</span>
        {job.deadline && <span className="text-amber-400">Due {new Date(job.deadline).toLocaleDateString()}</span>}
      </div>

      <select
        aria-label={`Status for ${job.company}`}
        value={job.status}
        onChange={(e) => onStatusChange(job.id, e.target.value as JobStatus)}
        className="w-full text-xs bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 text-slate-200"
      >
        {STATUSES.map((s) => (
          <option key={s} value={s}>{s}</option>
        ))}
      </select>
    </div>
  );
}

function DroppableColumn({
  status,
  jobs,
  onSelect,
  onStatusChange,
}: {
  status: JobStatus;
  jobs: Job[];
  onSelect: (j: Job) => void;
  onStatusChange: (id: number, s: JobStatus) => void;
}) {
  const { setNodeRef, isOver } = useDroppable({ id: status });

  return (
    <div
      ref={setNodeRef}
      className={`bg-[#0E1320]/60 border rounded-xl p-3 min-h-[380px] flex flex-col ${
        isOver ? "border-indigo-500 bg-indigo-500/5" : "border-slate-800/80"
      }`}
    >
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-300">{status}</h2>
        <span className="text-[11px] px-2 py-0.5 rounded-full bg-slate-800 text-slate-300">{jobs.length}</span>
      </div>
      <div className="space-y-2.5 flex-1">
        {jobs.length === 0 ? (
          <div className="h-24 border border-dashed border-slate-800 rounded-lg flex items-center justify-center text-[11px] text-slate-600">
            Drop here
          </div>
        ) : (
          jobs.map((j) => (
            <DraggableJobCard key={j.id} job={j} onSelect={onSelect} onStatusChange={onStatusChange} />
          ))
        )}
      </div>
    </div>
  );
}

export default function ApplicationsPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [search, setSearch] = useState("");
  const [sortBy, setSortBy] = useState<"position" | "newest" | "deadline">("position");
  const [viewMode, setViewMode] = useState<"board" | "list">("board");
  const [formOpen, setFormOpen] = useState(false);
  const [editingJob, setEditingJob] = useState<Job | null>(null);
  const [selectedJob, setSelectedJob] = useState<Job | null>(null);

  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 5 } }),
    useSensor(TouchSensor),
    useSensor(KeyboardSensor)
  );

  const fetchJobs = useCallback(async () => {
    const token = localStorage.getItem("intocareer_token") || "";
    const params = new URLSearchParams({ sort_by: sortBy, page_size: "100" });
    if (search.trim()) params.set("search", search.trim());
    const res = await apiFetch<PaginatedJobs>(`/api/jobs?${params.toString()}`, {}, token);
    setJobs(res.items);
  }, [search, sortBy]);

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  async function handleStatusChange(id: number, newStatus: JobStatus) {
    const prev = jobs;
    setJobs((curr) => curr.map((j) => (j.id === id ? { ...j, status: newStatus } : j)));
    try {
      const token = localStorage.getItem("intocareer_token") || "";
      await apiFetch(`/api/jobs/${id}`, { method: "PATCH", body: JSON.stringify({ status: newStatus }) }, token);
    } catch {
      setJobs(prev);
    }
  }

  function handleDragEnd(event: DragEndEvent) {
    const { active, over } = event;
    if (!over) return;
    const jobId = Number(String(active.id).replace("job-", ""));
    const newStatus = over.id as JobStatus;
    const current = jobs.find((j) => j.id === jobId);
    if (current && current.status !== newStatus && STATUSES.includes(newStatus)) {
      handleStatusChange(jobId, newStatus);
    }
  }

  async function handleSaveJob(data: Partial<Job>) {
    const token = localStorage.getItem("intocareer_token") || "";
    if (editingJob) {
      await apiFetch(`/api/jobs/${editingJob.id}`, { method: "PATCH", body: JSON.stringify(data) }, token);
    } else {
      await apiFetch("/api/jobs", { method: "POST", body: JSON.stringify(data) }, token);
    }
    setEditingJob(null);
    await fetchJobs();
  }

  async function handleDeleteJob(id: number) {
    if (!confirm("Delete this application?")) return;
    const token = localStorage.getItem("intocareer_token") || "";
    await apiFetch(`/api/jobs/${id}`, { method: "DELETE" }, token);
    setSelectedJob(null);
    await fetchJobs();
  }

  return (
    <AppShell
      title="Applications"
      description="Drag cards across stages or switch to list view"
      searchQuery={search}
      onSearchChange={setSearch}
      onAddJob={() => { setEditingJob(null); setFormOpen(true); }}
    >
      <div className="flex flex-wrap items-center justify-between gap-3 mb-5">
        <div className="flex items-center gap-2 text-xs">
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as "position" | "newest" | "deadline")}
            className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800"
          >
            <option value="position">Sort: Board Order</option>
            <option value="newest">Sort: Newest</option>
            <option value="deadline">Sort: Upcoming Deadline</option>
          </select>
        </div>

        <div className="flex items-center gap-1 bg-slate-900 border border-slate-800 rounded-lg p-1">
          <button
            onClick={() => setViewMode("board")}
            className={`px-2.5 py-1 rounded text-xs flex items-center gap-1 ${viewMode === "board" ? "bg-indigo-600 text-white" : "text-slate-400"}`}
          >
            <LayoutGrid className="w-3.5 h-3.5" /> Board
          </button>
          <button
            onClick={() => setViewMode("list")}
            className={`px-2.5 py-1 rounded text-xs flex items-center gap-1 ${viewMode === "list" ? "bg-indigo-600 text-white" : "text-slate-400"}`}
          >
            <List className="w-3.5 h-3.5" /> List
          </button>
        </div>
      </div>

      {viewMode === "board" ? (
        <DndContext sensors={sensors} onDragEnd={handleDragEnd}>
          <div className="grid grid-cols-1 md:grid-cols-3 xl:grid-cols-6 gap-4">
            {STATUSES.map((s) => (
              <DroppableColumn
                key={s}
                status={s}
                jobs={jobs.filter((j) => j.status === s)}
                onSelect={setSelectedJob}
                onStatusChange={handleStatusChange}
              />
            ))}
          </div>
        </DndContext>
      ) : (
        <div className="bg-[#0E1320] border border-slate-800 rounded-xl overflow-hidden">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-900/80 text-slate-400 border-b border-slate-800">
              <tr>
                <th className="p-3">Company</th>
                <th className="p-3">Role</th>
                <th className="p-3">Location</th>
                <th className="p-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {jobs.map((j) => (
                <tr key={j.id} onClick={() => setSelectedJob(j)} className="border-b border-slate-800/60 hover:bg-slate-900/40 cursor-pointer">
                  <td className="p-3 font-medium">{j.company}</td>
                  <td className="p-3 text-slate-300">{j.role}</td>
                  <td className="p-3 text-slate-400">{j.location}</td>
                  <td className="p-3">{j.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <JobFormDrawer open={formOpen} initialJob={editingJob} onClose={() => setFormOpen(false)} onSave={handleSaveJob} />
      <JobDetailDrawer
        job={selectedJob}
        onClose={() => setSelectedJob(null)}
        onEdit={(j) => { setSelectedJob(null); setEditingJob(j); setFormOpen(true); }}
        onDelete={handleDeleteJob}
      />
    </AppShell>
  );
}
