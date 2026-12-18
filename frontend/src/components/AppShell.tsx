"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  LayoutDashboard,
  Kanban,
  Sparkles,
  MessageSquareCode,
  BarChart3,
  CalendarDays,
  CheckCircle2,
  Settings,
  Bell,
  Plus,
  Search,
  PanelLeftClose,
  PanelLeftOpen,
  LogOut,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { NotificationItem, User } from "@/lib/types";

const NAV_ITEMS = [
  { href: "/overview", label: "Overview", icon: LayoutDashboard },
  { href: "/applications", label: "Applications", icon: Kanban },
  { href: "/matcher", label: "AI Resume Matcher", icon: Sparkles },
  { href: "/interviews", label: "Interview Prep", icon: MessageSquareCode },
  { href: "/calendar", label: "Calendar", icon: CalendarDays },
  { href: "/readiness", label: "Readiness", icon: CheckCircle2 },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function AppShell({
  title,
  description,
  onAddJob,
  searchQuery,
  onSearchChange,
  children,
}: {
  title: string;
  description?: string;
  onAddJob?: () => void;
  searchQuery?: string;
  onSearchChange?: (val: string) => void;
  children: React.ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const [collapsed, setCollapsed] = useState(false);
  const [user, setUser] = useState<User | null>(null);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [showNotifs, setShowNotifs] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("intocareer_token");
    if (!token) {
      router.push("/");
      return;
    }
    apiFetch<User>("/api/auth/me", {}, token).then(setUser).catch(() => router.push("/"));
    apiFetch<NotificationItem[]>("/api/notifications", {}, token).then(setNotifications).catch(() => {});
  }, [router]);

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  async function markAllRead() {
    const token = localStorage.getItem("intocareer_token") || "";
    await apiFetch("/api/notifications/read-all", { method: "POST" }, token);
    setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
  }

  function handleLogout() {
    localStorage.removeItem("intocareer_token");
    router.push("/");
  }

  return (
    <div className="min-h-screen flex bg-[#0B0F19] text-slate-100">
      <aside
        className={`${
          collapsed ? "w-16" : "w-60"
        } border-r border-slate-800/80 bg-[#0E1320] flex flex-col transition-all duration-200 shrink-0`}
      >
        <div className="h-14 px-4 flex items-center justify-between border-b border-slate-800/80">
          {!collapsed && (
            <span className="font-semibold tracking-tight text-slate-100 flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-indigo-500" />
              IntoCareer
            </span>
          )}
          <button
            onClick={() => setCollapsed(!collapsed)}
            aria-label="Toggle sidebar"
            className="p-1.5 rounded-md text-slate-400 hover:text-slate-100 hover:bg-slate-800/60"
          >
            {collapsed ? <PanelLeftOpen className="w-4 h-4" /> : <PanelLeftClose className="w-4 h-4" />}
          </button>
        </div>

        <nav className="flex-1 p-2 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                  active
                    ? "bg-indigo-500/15 text-indigo-300 border border-indigo-500/30"
                    : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/50"
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                {!collapsed && <span>{item.label}</span>}
              </Link>
            );
          })}
        </nav>

        <div className="p-3 border-t border-slate-800/80 flex items-center justify-between gap-2">
          {!collapsed && (
            <div className="min-w-0">
              <div className="text-xs font-medium truncate">{user?.full_name || "Loading..."}</div>
              <div className="text-[11px] text-slate-500 truncate">{user?.email || ""}</div>
            </div>
          )}
          <button
            onClick={handleLogout}
            title="Sign out"
            className="p-1.5 rounded-md text-slate-400 hover:text-red-400 hover:bg-slate-800/60"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 px-6 border-b border-slate-800/80 bg-[#0E1320]/80 flex items-center justify-between gap-4">
          <div>
            <h1 className="text-base font-semibold">{title}</h1>
            {description && <p className="text-xs text-slate-400 hidden sm:block">{description}</p>}
          </div>

          <div className="flex items-center gap-3">
            {onSearchChange && (
              <div className="relative hidden md:block">
                <Search className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  value={searchQuery || ""}
                  onChange={(e) => onSearchChange(e.target.value)}
                  placeholder="Search company or role..."
                  className="pl-8 pr-3 py-1.5 text-xs rounded-lg bg-slate-900 border border-slate-800 focus:outline-none focus:border-indigo-500 w-56"
                />
              </div>
            )}

            <div className="relative">
              <button
                onClick={() => setShowNotifs(!showNotifs)}
                aria-label="Notifications"
                className="p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 hover:text-white relative"
              >
                <Bell className="w-4 h-4" />
                {unreadCount > 0 && (
                  <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-indigo-500 text-[10px] flex items-center justify-center font-semibold">
                    {unreadCount}
                  </span>
                )}
              </button>
              {showNotifs && (
                <div className="absolute right-0 mt-2 w-80 bg-slate-900 border border-slate-800 rounded-xl shadow-xl p-3 z-50">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-xs font-semibold">Notifications</span>
                    <button onClick={markAllRead} className="text-[11px] text-indigo-400 hover:underline">
                      Mark all read
                    </button>
                  </div>
                  <div className="space-y-2 max-h-64 overflow-y-auto">
                    {notifications.length === 0 ? (
                      <p className="text-xs text-slate-500 py-4 text-center">No notifications yet</p>
                    ) : (
                      notifications.map((n) => (
                        <div
                          key={n.id}
                          className={`p-2 rounded-lg border text-xs ${
                            n.is_read ? "border-slate-800 text-slate-400" : "border-indigo-500/40 bg-indigo-500/10 text-slate-200"
                          }`}
                        >
                          <div className="font-medium">{n.title}</div>
                          <div className="text-[11px] text-slate-400 mt-0.5">{n.message}</div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {onAddJob && (
              <button
                onClick={onAddJob}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs font-medium"
              >
                <Plus className="w-3.5 h-3.5" />
                Add Job
              </button>
            )}
          </div>
        </header>

        <main className="flex-1 p-6 overflow-x-hidden">{children}</main>
      </div>
    </div>
  );
}
