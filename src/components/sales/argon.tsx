"use client";

// Argon-style shell (sidebar + topbar) and primitives for the PlayBeat sales console.
// Design tokens from the Argon Dashboard system (user-selected theme), see globals.css.

import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  Users,
  Wallet,
  MessageCircle,
  Send,
  Rocket,
  ExternalLink,
  Menu,
  LogIn,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { getToken, setToken, clearToken } from "@/lib/admin-api";
import {
  Sheet,
  SheetContent,
  SheetTitle,
} from "@/components/ui/sheet";

export type SalesTab =
  | "overview"
  | "crm"
  | "payments"
  | "whatsapp"
  | "outreach";

const NAV: Array<{ id: SalesTab; label: string; icon: React.ComponentType<{ className?: string }> }> = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "crm", label: "CRM Pipeline", icon: Users },
  { id: "payments", label: "Payments · USDT", icon: Wallet },
  { id: "whatsapp", label: "WhatsApp Rail", icon: MessageCircle },
  { id: "outreach", label: "Outreach Log", icon: Send },
];

function SidebarContent({
  tab,
  onNavigate,
}: {
  tab: SalesTab;
  onNavigate: (t: SalesTab) => void;
}) {
  return (
    <div className="flex h-full flex-col bg-[#1e1e2d] text-white">
      <div className="flex items-center gap-3 px-6 py-6">
        <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[var(--argon-primary)] shadow-lg">
          <Rocket className="h-5 w-5" />
        </span>
        <div>
          <p className="text-sm font-bold tracking-wide">PlayBeat Admin</p>
          <p className="text-[11px] text-white/50">Sales Operations</p>
        </div>
      </div>
      <nav className="mt-2 flex-1 space-y-1 px-3">
        {NAV.map((item) => {
          const active = item.id === tab;
          const Icon = item.icon;
          return (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              className={`flex w-full items-center gap-3 rounded-lg px-4 py-3 text-sm font-semibold transition-all ${
                active
                  ? "bg-[var(--argon-primary)] text-white shadow-[0_4px_10px_rgba(94,114,228,0.4)]"
                  : "text-white/60 hover:bg-white/5 hover:text-white"
              }`}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </button>
          );
        })}
      </nav>
      <div className="border-t border-white/10 px-6 py-4">
        <a
          href="https://playbeat.digital"
          target="_blank"
          rel="noreferrer"
          className="flex items-center gap-2 text-xs text-white/50 transition-colors hover:text-white"
        >
          playbeat.digital <ExternalLink className="h-3 w-3" />
        </a>
        <p className="mt-2 text-[10px] leading-relaxed text-white/30">
          Revenue counts only after on-chain USDT TRC-20 verification (15+ confirmations).
        </p>
      </div>
    </div>
  );
}

export function ArgonShell({
  tab,
  onNavigate,
  title,
  subtitle,
  children,
}: {
  tab: SalesTab;
  onNavigate: (t: SalesTab) => void;
  title: string;
  subtitle: string;
  children: React.ReactNode;
}) {
  const [open, setOpen] = useState(false);
  return (
    <div className="argon-surface min-h-screen">
      {/* Desktop sidebar */}
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 lg:block">
        <SidebarContent tab={tab} onNavigate={onNavigate} />
      </aside>

      {/* Mobile sidebar */}
      <Sheet open={open} onOpenChange={setOpen}>
        <SheetContent side="left" className="w-64 border-0 p-0">
          <SheetTitle className="sr-only">Navigation</SheetTitle>
          <SidebarContent
            tab={tab}
            onNavigate={(t) => {
              setOpen(false);
              onNavigate(t);
            }}
          />
        </SheetContent>
      </Sheet>

      <div className="flex min-h-screen flex-col lg:pl-64">
        {/* Topbar */}
        <header className="sticky top-0 z-30 border-b border-[#e9ecef] bg-white/95 backdrop-blur">
          <div className="flex items-center gap-3 px-4 py-3 sm:px-6">
            <Button
              variant="ghost"
              size="icon"
              className="lg:hidden"
              onClick={() => setOpen(true)}
              aria-label="Open navigation"
            >
              <Menu className="h-5 w-5" />
            </Button>
            <div className="min-w-0 flex-1">
              <h1 className="truncate text-lg font-bold text-[var(--argon-default)]">{title}</h1>
              <p className="truncate text-xs text-[var(--argon-muted)]">{subtitle}</p>
            </div>
            <ConnectChip />
          </div>
        </header>

        <main className="mx-auto w-full max-w-[1200px] flex-1 px-4 py-6 sm:px-6">{children}</main>

        <footer className="mt-auto pb-6 text-center text-[11px] text-[var(--argon-muted)]">
          PlayBeat Digital · sales@playbeat.digital · Verified revenue = on-chain USDT TRC-20
          matched to an issued invoice · Explorer hash is the only proof
        </footer>
      </div>
    </div>
  );
}

// Small topbar chip: shows worker connection state, opens inline connect dialog.
export function ConnectChip() {
  const [connected, setConnected] = useState<boolean | null>(null);
  const [open, setOpen] = useState(false);
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [okMsg, setOkMsg] = useState("");

  useEffect(() => {
    const id = setInterval(() => {
      setConnected(!!getToken());
    }, 800);
    return () => clearInterval(id);
  }, []);

  async function connect() {
    setBusy(true);
    setError("");
    setOkMsg("");
    try {
      const res = await fetch("/api/sales/whatsapp", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action: "login", password }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data?.error || "Login rejected.");
      const token = data?.data?.token || data?.data?.sessionToken || data?.data?.session?.token;
      if (!token) throw new Error("Worker response carried no session token.");
      setToken(token);
      setOkMsg("Worker session connected (valid 12h).");
      setPassword("");
      setConnected(true);
      window.dispatchEvent(new Event("pb-token-changed"));
      setTimeout(() => setOpen(false), 900);
    } catch (e: any) {
      setError(e?.message || "Connection failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      {connected ? (
        <button
          onClick={() => {
            clearToken();
            setConnected(false);
            window.dispatchEvent(new Event("pb-token-changed"));
          }}
          className="argon-pill flex items-center gap-1.5 bg-[rgba(45,206,137,0.12)] px-3 py-1.5 text-[var(--argon-success)]"
          title="Click to disconnect"
        >
          <span className="h-2 w-2 rounded-full bg-[var(--argon-success)]" /> Worker connected
        </button>
      ) : (
        <button
          onClick={() => setOpen(true)}
          className="argon-pill flex items-center gap-1.5 bg-[rgba(94,114,228,0.1)] px-3 py-1.5 text-[var(--argon-primary)]"
        >
          <LogIn className="h-3 w-3" /> Connect worker
        </button>
      )}

      {open && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 px-4"
          onClick={() => !busy && setOpen(false)}
        >
          <div
            className="argon-card w-full max-w-sm p-6"
            onClick={(e) => e.stopPropagation()}
          >
            <p className="text-base font-bold text-[var(--argon-default)]">Connect PlayBeat worker</p>
            <p className="mt-1 text-xs text-[var(--argon-muted)]">
              Posts your admin password to playbeat.digital /api/admin/login via this
              app&apos;s server proxy; the 12h session token never leaves your browser
              storage. Needed for the WhatsApp rail status and sends.
            </p>
            <Input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && connect()}
              placeholder="Admin password"
              className="mt-4"
              autoFocus
            />
            {error && <p className="mt-2 text-xs font-semibold text-[var(--argon-danger)]">{error}</p>}
            {okMsg && <p className="mt-2 text-xs font-semibold text-[var(--argon-success)]">{okMsg}</p>}
            <div className="mt-4 flex justify-end gap-2">
              <Button variant="ghost" size="sm" onClick={() => setOpen(false)}>
                Cancel
              </Button>
              <Button
                size="sm"
                onClick={connect}
                disabled={busy || !password}
                className="bg-[var(--argon-primary)] text-white hover:bg-[#465cd8]"
              >
                {busy ? "Connecting…" : "Connect"}
              </Button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

export function StatCard({
  label,
  value,
  sub,
  icon,
  gradient,
}: {
  label: string;
  value: React.ReactNode;
  sub?: React.ReactNode;
  icon: React.ReactNode;
  gradient: string;
}) {
  return (
    <div className="argon-card flex items-start justify-between p-5">
      <div className="min-w-0">
        <p className="argon-card-title">{label}</p>
        <p className="mt-2 truncate text-2xl font-bold text-[var(--argon-default)]">{value}</p>
        {sub && <p className="mt-1 text-xs text-[var(--argon-muted)]">{sub}</p>}
      </div>
      <span className="argon-stat-icon shrink-0" style={{ background: gradient }}>
        {icon}
      </span>
    </div>
  );
}

export function StatusPill({ status }: { status: string }) {
  const color =
    status === "Qualified"
      ? "var(--argon-success)"
      : status === "Contacted"
        ? "var(--argon-info)"
        : status === "Researched"
          ? "var(--argon-muted)"
          : status === "offered"
            ? "var(--argon-warning)"
            : status === "paid-verified"
              ? "var(--argon-success)"
              : "var(--argon-default)";
  return (
    <span
      className="argon-pill inline-block px-2.5 py-1"
      style={{ background: `color-mix(in srgb, ${color} 12%, white)`, color }}
    >
      {status}
    </span>
  );
}

export function Banner({
  tone,
  children,
}: {
  tone: "info" | "success" | "warning" | "danger";
  children: React.ReactNode;
}) {
  const map = {
    info: { bg: "rgba(17,205,239,0.1)", fg: "#0e7c90" },
    success: { bg: "rgba(45,206,137,0.12)", fg: "#15794f" },
    warning: { bg: "rgba(251,99,64,0.12)", fg: "#a8401f" },
    danger: { bg: "rgba(245,54,92,0.1)", fg: "#a11d3a" },
  } as const;
  const s = map[tone];
  return (
    <div
      className="rounded-md px-4 py-3 text-sm font-medium"
      style={{ background: s.bg, color: s.fg }}
    >
      {children}
    </div>
  );
}
