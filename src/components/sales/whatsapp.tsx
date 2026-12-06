"use client";

// WhatsApp Rail: live worker status, token-fix checklist, send tool, wa.me handoff.

import { useCallback, useEffect, useState } from "react";
import { RefreshCw, Loader2, Send } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { getToken } from "@/lib/admin-api";
import { Banner } from "./argon";

interface RailStatus {
  upstreamStatus: number;
  data: Record<string, any>;
}

const FIX_STEPS = [
  "Business Settings → Users → System users: create/select a system user, generate a token with whatsapp_business_messaging + business_management scopes (never expires if assets assigned).",
  "Accounts → WhatsApp accounts: assign the WABA to that system user.",
  "WhatsApp Manager → API Setup: copy the Phone Number ID.",
  "PlayBeat admin panel → Integrations > Meta: paste the token and Phone Number ID (or PATCH /api/admin/meta/config). The worker's /api/admin/meta/whatsapp/send goes live immediately.",
];

export function WhatsappSection() {
  const [status, setStatus] = useState<RailStatus | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [hasToken, setHasToken] = useState(false);

  const [to, setTo] = useState("+966548656146");
  const [text, setText] = useState(
    "Dear Mr. Ehsan, PlayBeat Digital here (sales@playbeat.digital). Following up on the formal quotation: Package A gated client portal USD 6,400 (ref PB-20261129-001) and Package B company website + admin CMS USD 3,100 (ref PB-20261129-002). Happy to walk you through the portal live for 15 minutes this week. Thank you. playbeat.digital"
  );
  const [sendBusy, setSendBusy] = useState(false);
  const [sendResult, setSendResult] = useState<string>("");

  const load = useCallback(async () => {
    if (!getToken()) {
      setError("Connect the worker first (top-right chip) — the rail status needs an admin session.");
      setStatus(null);
      setHasToken(false);
      return;
    }
    setHasToken(true);
    setLoading(true);
    setError("");
    try {
      const res = await fetch("/api/sales/whatsapp", {
        headers: { Authorization: "Bearer " + getToken() },
        cache: "no-store",
      });
      const data = await res.json();
      setStatus({ upstreamStatus: res.status, data });
    } catch (e: any) {
      setError(e?.message || "Status check failed.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
    const handler = () => load();
    window.addEventListener("pb-token-changed", handler);
    return () => window.removeEventListener("pb-token-changed", handler);
  }, [load]);

  async function send() {
    setSendBusy(true);
    setSendResult("");
    try {
      const res = await fetch("/api/sales/whatsapp", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: "Bearer " + getToken(),
        },
        body: JSON.stringify({ action: "send", to, text }),
      });
      const data = await res.json();
      setSendResult(JSON.stringify(data, null, 2));
    } catch (e: any) {
      setSendResult(JSON.stringify({ error: e?.message }, null, 2));
    } finally {
      setSendBusy(false);
    }
  }

  const connected =
    status?.data?.connected ??
    status?.data?.status?.connected ??
    (status?.data?.data?.connected !== undefined ? status.data.data.connected : null);

  return (
    <div className="space-y-6">
      <div className="argon-card p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p className="argon-card-title" style={{ color: "var(--argon-default)" }}>
              Meta WhatsApp Cloud API rail · live status
            </p>
            <p className="mt-1 text-xs text-[var(--argon-muted)]">
              Proxy: GET playbeat.digital /api/admin/meta/whatsapp on your admin session.
            </p>
          </div>
          <button
            onClick={load}
            className="flex items-center gap-1.5 text-xs font-semibold text-[var(--argon-primary)] hover:underline"
          >
            <RefreshCw className={"h-3.5 w-3.5" + (loading ? " animate-spin" : "")} /> Refresh
          </button>
        </div>

        {!hasToken && !status && (
          <div className="mt-4">
            <Banner tone="info">
              Not connected yet — click <strong>Connect worker</strong> (top-right) and enter
              your admin password to read the live rail status.
            </Banner>
          </div>
        )}

        {error && status === null && (
          <div className="mt-4">
            <Banner tone="danger">{error}</Banner>
          </div>
        )}

        {status && (
          <div className="mt-4 space-y-3">
            <Banner tone={connected === false ? "danger" : connected === true ? "success" : "warning"}>
              {connected === false
                ? "Rail DOWN · connected: false — no WABA / Phone Number ID configured. Autonomous sends are impossible until the owner completes the token fix below."
                : connected === true
                  ? "Rail UP · connected: true — sends available."
                  : "Worker responded; connected state unknown."}
            </Banner>
            <pre className="max-h-64 overflow-auto rounded-md bg-[#f8f9fe] p-3 text-[11px] leading-relaxed text-[var(--argon-default)] modernize-scroll">
              {JSON.stringify(status.data, null, 2)}
            </pre>
          </div>
        )}
      </div>

      {/* Fix checklist */}
      <div className="argon-card p-5">
        <p className="argon-card-title" style={{ color: "var(--argon-default)" }}>
          Owner fix · re-enable the API rail (~5 min in Meta Business Suite)
        </p>
        <ol className="mt-3 space-y-2">
          {FIX_STEPS.map((s, i) => (
            <li key={i} className="flex gap-3 text-sm text-[var(--argon-default)]">
              <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-[var(--argon-primary)] text-xs font-bold text-white">
                {i + 1}
              </span>
              <span className="leading-relaxed">{s}</span>
            </li>
          ))}
        </ol>
      </div>

      {/* Send tool + handoff */}
      <div className="argon-card p-5">
        <p className="argon-card-title" style={{ color: "var(--argon-default)" }}>
          Send tool (rail up only) · one-click handoff (rail down)
        </p>
        <div className="mt-3 grid gap-4 lg:grid-cols-2">
          <div className="space-y-2">
            <Input value={to} onChange={(e) => setTo(e.target.value)} placeholder="+966…" aria-label="Recipient" />
            <Textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              rows={6}
              aria-label="Message"
              className="text-xs"
            />
            <Button
              onClick={send}
              disabled={sendBusy || !hasToken}
              className="w-full bg-[var(--argon-primary)] text-white hover:bg-[#465cd8]"
            >
              {sendBusy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
              Send via worker rail
            </Button>
            {sendResult && (
              <pre className="max-h-48 overflow-auto rounded-md bg-[#f8f9fe] p-3 text-[11px] modernize-scroll">
                {sendResult}
              </pre>
            )}
          </div>
          <div className="rounded-md bg-[#f8f9fe] p-4">
            <p className="argon-card-title">Fallback: one-click WhatsApp handoff</p>
            <p className="mt-2 text-xs leading-relaxed text-[var(--argon-default)]">
              While the API rail is down, open the pre-filled chat to Ehsan (+966 548 656146)
              from your own WhatsApp Business number. The approved message covers the
              quotation refs, the 15-minute walkthrough and the white-label/retainer option.
            </p>
            <a
              href="https://wa.me/966548656146?text=Dear%20Mr.%20Ehsan%2C%20PlayBeat%20Digital%20here%20%28sales%40playbeat.digital%29.%20Following%20up%20on%20the%20formal%20quotation%20we%20emailed%20you%20earlier%20today%3A%20Package%20A%20gated%20client%20portal%20USD%206%2C400%20%28ref%20PB-20261129-001%29%20and%20Package%20B%20company%20website%20%2B%20admin%20CMS%20USD%203%2C100%20%28ref%20PB-20261129-002%29.%20Happy%20to%20walk%20you%20through%20the%20portal%20live%20for%2015%20minutes%20this%20week.%20And%20if%20a%20per-client%20white-label%20or%20monthly-retainer%20structure%20fits%20your%20vendor%20panel%20better%20than%20the%20one-time%20licenses%2C%20we%20can%20scope%20that%20on%20the%20same%20call.%20Thank%20you.%20playbeat.digital"
              target="_blank"
              rel="noreferrer"
              className="mt-3 inline-block rounded-md bg-[#25D366] px-4 py-2 text-sm font-semibold text-white shadow hover:opacity-90"
            >
              Open WhatsApp chat →
            </a>
            <p className="mt-3 text-[11px] text-[var(--argon-muted)]">
              Honest logging: handoff messages count as SENT only after you send them and
              confirm; the API send tool records the worker response verbatim.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
