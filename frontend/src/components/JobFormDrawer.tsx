"use client";

import { useState, useEffect } from "react";
import { X } from "lucide-react";
import { Job, JobStatus } from "@/lib/types";

const STATUSES: JobStatus[] = ["Saved", "Applied", "OA", "Interview", "Offer", "Rejected"];

export function JobFormDrawer({
  open,
  initialJob,
  onClose,
  onSave,
}: {
  open: boolean;
  initialJob?: Job | null;
  onClose: () => void;
  onSave: (data: Partial<Job>) => Promise<void>;
}) {
  const [company, setCompany] = useState("");
  const [role, setRole] = useState("");
  const [location, setLocation] = useState("Remote");
  const [employmentType, setEmploymentType] = useState("Internship");
  const [salaryRange, setSalaryRange] = useState("");
  const [jobUrl, setJobUrl] = useState("");
  const [status, setStatus] = useState<JobStatus>("Saved");
  const [description, setDescription] = useState("");
  const [deadline, setDeadline] = useState("");
  const [notes, setNotes] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (initialJob) {
      setCompany(initialJob.company);
      setRole(initialJob.role);
      setLocation(initialJob.location || "Remote");
      setEmploymentType(initialJob.employment_type || "Internship");
      setSalaryRange(initialJob.salary_range || "");
      setJobUrl(initialJob.job_url || "");
      setStatus(initialJob.status);
      setDescription(initialJob.description || "");
      setDeadline(initialJob.deadline ? initialJob.deadline.slice(0, 10) : "");
      setNotes(initialJob.notes || "");
    } else {
      setCompany("");
      setRole("");
      setLocation("Remote");
      setEmploymentType("Internship");
      setSalaryRange("");
      setJobUrl("");
      setStatus("Saved");
      setDescription("");
      setDeadline("");
      setNotes("");
    }
    setError("");
  }, [initialJob, open]);

  if (!open) return null;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!company.trim() || !role.trim()) {
      setError("Company and role are required.");
      return;
    }
    setSaving(true);
    setError("");
    try {
      await onSave({
        company: company.trim(),
        role: role.trim(),
        location: location.trim(),
        employment_type: employmentType,
        salary_range: salaryRange.trim(),
        job_url: jobUrl.trim(),
        status,
        description,
        deadline: deadline ? new Date(deadline).toISOString() : null,
        notes,
      });
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save job");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/60">
      <div className="w-full max-w-lg bg-[#0E1320] border-l border-slate-800 h-full overflow-y-auto p-6">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-base font-semibold">{initialJob ? "Edit Application" : "Add Job Application"}</h2>
          <button onClick={onClose} className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800">
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4 text-xs">
          {error && <div className="p-2.5 rounded-lg bg-red-950/60 border border-red-800 text-red-200">{error}</div>}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-400 mb-1">Company *</label>
              <input value={company} onChange={(e) => setCompany(e.target.value)} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" required />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Job Title *</label>
              <input value={role} onChange={(e) => setRole(e.target.value)} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" required />
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-slate-400 mb-1">Location</label>
              <input value={location} onChange={(e) => setLocation(e.target.value)} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Type</label>
              <select value={employmentType} onChange={(e) => setEmploymentType(e.target.value)} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800">
                <option>Internship</option>
                <option>Full-time</option>
                <option>Co-op</option>
                <option>Contract</option>
              </select>
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Status</label>
              <select value={status} onChange={(e) => setStatus(e.target.value as JobStatus)} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800">
                {STATUSES.map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-400 mb-1">Salary Range (optional)</label>
              <input value={salaryRange} onChange={(e) => setSalaryRange(e.target.value)} placeholder="e.g. $50/hr" className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" />
            </div>
            <div>
              <label className="block text-slate-400 mb-1">Deadline</label>
              <input type="date" value={deadline} onChange={(e) => setDeadline(e.target.value)} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" />
            </div>
          </div>

          <div>
            <label className="block text-slate-400 mb-1">Job URL</label>
            <input value={jobUrl} onChange={(e) => setJobUrl(e.target.value)} placeholder="https://..." className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" />
          </div>

          <div>
            <label className="block text-slate-400 mb-1">Job Description</label>
            <textarea rows={4} value={description} onChange={(e) => setDescription(e.target.value)} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" />
          </div>

          <div>
            <label className="block text-slate-400 mb-1">Notes</label>
            <textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800" />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={onClose} className="px-4 py-2 rounded-lg border border-slate-700 text-slate-300">Cancel</button>
            <button disabled={saving} className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 font-medium">
              {saving ? "Saving..." : initialJob ? "Save Changes" : "Create Job"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
