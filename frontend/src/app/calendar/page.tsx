"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

interface ReminderItem {
  id: number;
  title: string;
  due_at: string;
  reminder_type?: string;
  is_completed: boolean;
  job_id?: number | null;
}

export default function CalendarPage() {
  const [reminders, setReminders] = useState<ReminderItem[]>([]);
  const [title, setTitle] = useState("");
  const [dueDate, setDueDate] = useState("");
  const [dueTime, setDueTime] = useState("09:00");
  const [reminderType, setReminderType] = useState("deadline");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadReminders() {
    setLoading(true);
    setError("");
    try {
      const data = await apiFetch<ReminderItem[]>("/api/reminders");
      setReminders(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load reminders");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadReminders();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim() || !dueDate || !dueTime) return;
    try {
      await apiFetch("/api/reminders", {
        method: "POST",
        body: JSON.stringify({
          title: title.trim(),
          due_at: new Date(`${dueDate}T${dueTime}`).toISOString(),
          reminder_type: reminderType,
        }),
      });
      setTitle("");
      setDueDate("");
      setDueTime("09:00");
      await loadReminders();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create reminder");
    }
  }

  async function toggleComplete(item: ReminderItem) {
    try {
      await apiFetch(`/api/reminders/${item.id}`, {
        method: "PATCH",
        body: JSON.stringify({ is_completed: !item.is_completed }),
      });
      await loadReminders();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update reminder");
    }
  }

  return (
    <AppShell
      title="Calendar & Reminders"
      description="Track application deadlines, interviews, assessments, and follow-ups."
    >
      <div className="space-y-6">
        <form
          onSubmit={handleCreate}
          className="grid grid-cols-1 md:grid-cols-5 gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4"
        >
          <input
            type="text"
            placeholder="Reminder title (e.g. Stripe OA, Follow up with recruiter)"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
            required
          />
          <input
            type="date"
            aria-label="Reminder date"
            value={dueDate}
            onChange={(e) => setDueDate(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
            required
          />
          <input
            type="time"
            aria-label="Reminder time"
            value={dueTime}
            onChange={(e) => setDueTime(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
            required
          />
          <select
            value={reminderType}
            onChange={(e) => setReminderType(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
          >
            <option value="deadline">Deadline</option>
            <option value="interview">Interview</option>
            <option value="assessment">Assessment</option>
            <option value="follow_up">Follow-up</option>
          </select>
          <button
            type="submit"
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500"
          >
            Add Reminder
          </button>
        </form>

        {error && (
          <div className="rounded-lg border border-rose-500/40 bg-rose-950/30 p-3 text-sm text-rose-200">
            {error}
          </div>
        )}

        {loading ? (
          <p className="text-sm text-slate-400">Loading reminders...</p>
        ) : reminders.length === 0 ? (
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-6 text-center text-sm text-slate-400">
            No reminders yet. Add deadlines, interviews, assessments, or follow-ups above.
          </div>
        ) : (
          <div className="space-y-2">
            {reminders.map((item) => (
              <div
                key={item.id}
                className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-900/60 p-4"
              >
                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    checked={item.is_completed}
                    onChange={() => toggleComplete(item)}
                    className="h-4 w-4 accent-indigo-500"
                  />
                  <div>
                    <p
                      className={`text-sm font-medium ${
                        item.is_completed ? "line-through text-slate-500" : "text-slate-100"
                      }`}
                    >
                      {item.title}
                    </p>
                    <p className="text-xs text-slate-400">
                      {item.reminder_type || "reminder"} · {new Date(item.due_at).toLocaleString()}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
