"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/lib/api";

export default function AuthPage() {
  const router = useRouter();
  const [isSignup, setIsSignup] = useState(false);
  const [fullName, setFullName] = useState("Alex Chen");
  const [email, setEmail] = useState("student@intocareer.dev");
  const [password, setPassword] = useState("password123");
  const [authError, setAuthError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem("intocareer_token");
    if (saved) {
      router.push("/overview");
    }
  }, [router]);

  async function handleAuth(e: React.FormEvent) {
    e.preventDefault();
    setAuthError("");
    setLoading(true);
    try {
      const endpoint = isSignup ? "/api/auth/signup" : "/api/auth/login";
      const body = isSignup ? { email, full_name: fullName, password } : { email, password };
      const res = await apiFetch<{ access_token: string }>(endpoint, {
        method: "POST",
        body: JSON.stringify(body),
      });
      localStorage.setItem("intocareer_token", res.access_token);
      router.push("/overview");
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : "Authentication failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen flex items-center justify-center bg-[#0B0F19] text-slate-100 p-6">
      <form
        onSubmit={handleAuth}
        className="w-full max-w-md bg-[#0E1320] p-8 rounded-2xl border border-slate-800 space-y-4 shadow-2xl"
      >
        <div className="flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full bg-indigo-500" />
          <h1 className="text-2xl font-bold tracking-tight">IntoCareer</h1>
        </div>
        <p className="text-sm text-slate-400">
          Intelligent Job & Internship Management Platform
        </p>

        {authError && (
          <div className="p-3 rounded-lg bg-red-950/60 border border-red-800 text-red-200 text-sm">
            {authError}
          </div>
        )}

        {isSignup && (
          <input
            className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800 focus:outline-none focus:border-indigo-500 text-sm"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            placeholder="Full Name"
            required
          />
        )}
        <input
          type="email"
          className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800 focus:outline-none focus:border-indigo-500 text-sm"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Email"
          required
        />
        <input
          type="password"
          className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-800 focus:outline-none focus:border-indigo-500 text-sm"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Password (min 6 chars)"
          required
        />
        <button
          disabled={loading}
          className="w-full py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 font-medium text-sm transition-colors"
        >
          {loading ? "Please wait..." : isSignup ? "Create Account" : "Sign In"}
        </button>
        <button
          type="button"
          onClick={() => {
            setIsSignup(!isSignup);
            setAuthError("");
          }}
          className="w-full text-xs text-slate-400 hover:text-slate-200"
        >
          {isSignup ? "Already have an account? Sign In" : "New here? Create an account"}
        </button>
      </form>
    </main>
  );
}
