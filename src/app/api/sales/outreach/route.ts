import { NextResponse } from "next/server";
import outreachSnapshot from "@/data/outreach.json";

// Outreach log snapshot (build-time, parsed from download/outreach-drafts/
// sent-log-2026-11-29.md and sent-log-2026-11-30.md). Read-only, truthful:
// every SENT row is an actual SMTP-accepted send; draft-only items are marked as such.
export async function GET() {
  return NextResponse.json(outreachSnapshot);
}
