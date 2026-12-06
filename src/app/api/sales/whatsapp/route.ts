import { NextResponse } from "next/server";
import { WORKER_BASE } from "@/lib/sales-rail";

export const dynamic = "force-dynamic";

// Server-side proxy to the PlayBeat worker admin endpoints (avoids CORS and keeps
// the session token out of third-party browser contexts). The client sends the
// admin session token from /login via Authorization header; we forward it as-is.

function bearer(req: Request): string | null {
  const h = req.headers.get("authorization") ?? "";
  const m = h.match(/^Bearer\s+(.+)$/i);
  return m ? m[1].trim() : null;
}

// GET -> worker GET /api/admin/meta/whatsapp (rail status, WABA + templates)
export async function GET(req: Request) {
  const token = bearer(req);
  if (!token) {
    return NextResponse.json(
      { error: "Admin sign-in required (no bearer token)." },
      { status: 401 }
    );
  }
  try {
    const res = await fetch(`${WORKER_BASE}/api/admin/meta/whatsapp`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
      signal: AbortSignal.timeout(30000),
    });
    const data = await res.json().catch(() => ({}));
    return NextResponse.json(
      { upstreamStatus: res.status, data },
      { status: res.status === 401 ? 401 : 200 }
    );
  } catch (e: any) {
    return NextResponse.json(
      { error: "Worker unreachable: " + (e?.message ?? "fetch failed") },
      { status: 502 }
    );
  }
}

// POST { action: "login", password }  -> worker /api/admin/login (returns session token)
// POST { action: "send", to, text }   -> worker /api/admin/meta/whatsapp/send
export async function POST(req: Request) {
  let body: { action?: string; password?: string; to?: string; text?: string };
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body." }, { status: 400 });
  }

  if (body.action === "login") {
    const password = (body.password ?? "").trim();
    if (!password) {
      return NextResponse.json({ error: "Password required." }, { status: 400 });
    }
    try {
      const res = await fetch(`${WORKER_BASE}/api/admin/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password }),
        cache: "no-store",
        signal: AbortSignal.timeout(30000),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        return NextResponse.json(
          { error: "Worker rejected login.", upstreamStatus: res.status, data },
          { status: 401 }
        );
      }
      return NextResponse.json({ ok: true, data });
    } catch (e: any) {
      return NextResponse.json(
        { error: "Worker unreachable: " + (e?.message ?? "fetch failed") },
        { status: 502 }
      );
    }
  }

  if (body.action === "send") {
    const token = bearer(req);
    if (!token) {
      return NextResponse.json({ error: "Admin sign-in required." }, { status: 401 });
    }
    const to = (body.to ?? "").trim();
    const text = (body.text ?? "").trim();
    if (!to || !text) {
      return NextResponse.json({ error: "to and text are required." }, { status: 400 });
    }
    try {
      const res = await fetch(`${WORKER_BASE}/api/admin/meta/whatsapp/send`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ to, text }),
        cache: "no-store",
        signal: AbortSignal.timeout(30000),
      });
      const data = await res.json().catch(() => ({}));
      return NextResponse.json({ upstreamStatus: res.status, data });
    } catch (e: any) {
      return NextResponse.json(
        { error: "Worker unreachable: " + (e?.message ?? "fetch failed") },
        { status: 502 }
      );
    }
  }

  return NextResponse.json({ error: "Unknown action." }, { status: 400 });
}
