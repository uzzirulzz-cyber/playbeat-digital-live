import { NextResponse } from "next/server";
import crmSnapshot from "@/data/crm.json";

// CRM pipeline snapshot (build-time, generated from download/playbeat-sales-crm.csv
// by scripts/dashboard_snapshot.py). Public-safe: notes are tail-truncated, no
// credentials, no secrets. Read-only.
export async function GET() {
  return NextResponse.json(crmSnapshot);
}
