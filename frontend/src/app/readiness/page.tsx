"use client";

import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { apiFetch } from "@/lib/api";

interface EligibilityResult {
  status: string;
  reasons: string[];
  disclaimer: string;
}

interface PrepItem {
  id: number;
  category: string;
  title: string;
  progress_percent: number;
  is_completed: boolean;
}

interface OfferItem {
  id: number;
  company: string;
  role: string;
  salary_or_stipend: string;
  location: string;
  work_mode: string;
  duration: string;
  decision_status: string;
}

export default function ReadinessPage() {
  const [tab, setTab] = useState<"eligibility" | "prep" | "offers">("eligibility");
  const [minCgpa, setMinCgpa] = useState("7.5");
  const [eligResult, setEligResult] = useState<EligibilityResult | null>(null);
  const [prepItems, setPrepItems] = useState<PrepItem[]>([]);
  const [prepTitle, setPrepTitle] = useState("");
  const [prepCategory, setPrepCategory] = useState("DSA");
  const [offers, setOffers] = useState<OfferItem[]>([]);
  const [offerCompany, setOfferCompany] = useState("");
  const [offerRole, setOfferRole] = useState("");
  const [offerSalary, setOfferSalary] = useState("");
  const [error, setError] = useState("");

  async function loadAll() {
    try {
      const [p, o] = await Promise.all([
        apiFetch<PrepItem[]>("/api/readiness/prep"),
        apiFetch<OfferItem[]>("/api/readiness/offers"),
      ]);
      setPrepItems(p);
      setOffers(o);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load readiness data");
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

  async function runEligibilityCheck(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    try {
      const res = await apiFetch<EligibilityResult>("/api/readiness/eligibility/check", {
        method: "POST",
        body: JSON.stringify({ min_cgpa_or_percentage: parseFloat(minCgpa) || 0 }),
      });
      setEligResult(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Eligibility check failed");
    }
  }

  async function addPrepItem(e: React.FormEvent) {
    e.preventDefault();
    if (!prepTitle.trim()) return;
    await apiFetch("/api/readiness/prep", {
      method: "POST",
      body: JSON.stringify({ category: prepCategory, title: prepTitle.trim(), progress_percent: 0 }),
    });
    setPrepTitle("");
    await loadAll();
  }

  async function addOffer(e: React.FormEvent) {
    e.preventDefault();
    if (!offerCompany.trim() || !offerRole.trim()) return;
    await apiFetch("/api/readiness/offers", {
      method: "POST",
      body: JSON.stringify({
        company: offerCompany.trim(),
        role: offerRole.trim(),
        salary_or_stipend: offerSalary.trim(),
      }),
    });
    setOfferCompany("");
    setOfferRole("");
    setOfferSalary("");
    await loadAll();
  }

  return (
    <AppShell
      title="Placement Readiness"
      description="Eligibility checks, placement prep, company plans, checklists, and offer comparison."
    >
      <div className="space-y-6">
        <div className="flex flex-wrap gap-2">
          {(["eligibility", "prep", "offers"] as const).map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`rounded-lg px-4 py-2 text-sm font-medium capitalize ${
                tab === t ? "bg-indigo-600 text-white" : "bg-slate-800 text-slate-300 hover:bg-slate-700"
              }`}
            >
              {t === "eligibility" ? "Eligibility Checker" : t === "prep" ? "Placement Prep" : "Offer Comparison"}
            </button>
          ))}
        </div>

        {error && (
          <div className="rounded-lg border border-rose-500/40 bg-rose-950/30 p-3 text-sm text-rose-200">
            {error}
          </div>
        )}

        {tab === "eligibility" && (
          <div className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <form onSubmit={runEligibilityCheck} className="flex flex-wrap items-end gap-3">
              <div>
                <label className="block text-xs text-slate-400 mb-1">Minimum CGPA / Percentage</label>
                <input
                  type="number"
                  step="0.1"
                  value={minCgpa}
                  onChange={(e) => setMinCgpa(e.target.value)}
                  className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
                />
              </div>
              <button
                type="submit"
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-500"
              >
                Check Eligibility
              </button>
            </form>
            {eligResult && (
              <div className="rounded-lg border border-slate-700 bg-slate-950 p-4 space-y-2">
                <p className="text-sm font-semibold text-indigo-300">{eligResult.status}</p>
                <ul className="list-disc pl-5 text-xs text-slate-300 space-y-1">
                  {eligResult.reasons.map((r, i) => (
                    <li key={i}>{r}</li>
                  ))}
                </ul>
                <p className="text-[11px] text-slate-400 italic">{eligResult.disclaimer}</p>
              </div>
            )}
          </div>
        )}

        {tab === "prep" && (
          <div className="space-y-4">
            <form onSubmit={addPrepItem} className="flex flex-wrap gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4">
              <select
                value={prepCategory}
                onChange={(e) => setPrepCategory(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
              >
                <option value="DSA">DSA</option>
                <option value="Core CS">Core CS</option>
                <option value="Aptitude">Aptitude</option>
                <option value="Communication">Communication</option>
                <option value="Projects">Projects</option>
              </select>
              <input
                type="text"
                placeholder="Topic or milestone"
                value={prepTitle}
                onChange={(e) => setPrepTitle(e.target.value)}
                className="flex-1 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
                required
              />
              <button type="submit" className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">
                Add Prep Item
              </button>
            </form>
            <div className="space-y-2">
              {prepItems.map((item) => (
                <div key={item.id} className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-900/60 p-3">
                  <div>
                    <span className="text-xs font-medium text-indigo-400 mr-2">[{item.category}]</span>
                    <span className="text-sm text-slate-100">{item.title}</span>
                  </div>
                  <span className="text-xs text-slate-400">{item.progress_percent}%</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {tab === "offers" && (
          <div className="space-y-4">
            <form onSubmit={addOffer} className="grid grid-cols-1 md:grid-cols-4 gap-3 rounded-xl border border-slate-800 bg-slate-900/60 p-4">
              <input
                type="text"
                placeholder="Company"
                value={offerCompany}
                onChange={(e) => setOfferCompany(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
                required
              />
              <input
                type="text"
                placeholder="Role"
                value={offerRole}
                onChange={(e) => setOfferRole(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
                required
              />
              <input
                type="text"
                placeholder="Salary / Stipend"
                value={offerSalary}
                onChange={(e) => setOfferSalary(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
              />
              <button type="submit" className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white">
                Add Offer
              </button>
            </form>
            <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60">
              <table className="w-full text-left text-sm text-slate-200">
                <thead className="border-b border-slate-800 text-xs text-slate-400">
                  <tr>
                    <th className="p-3">Company</th>
                    <th className="p-3">Role</th>
                    <th className="p-3">Salary / Stipend</th>
                    <th className="p-3">Work Mode</th>
                    <th className="p-3">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {offers.map((o) => (
                    <tr key={o.id} className="border-b border-slate-800/60">
                      <td className="p-3 font-medium">{o.company}</td>
                      <td className="p-3">{o.role}</td>
                      <td className="p-3">{o.salary_or_stipend || "—"}</td>
                      <td className="p-3">{o.work_mode}</td>
                      <td className="p-3 capitalize">{o.decision_status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
