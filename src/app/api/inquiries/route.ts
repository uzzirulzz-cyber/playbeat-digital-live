import { NextRequest, NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export const dynamic = 'force-dynamic';

const STORE_FILE = path.join(process.cwd(), 'data', 'inquiries.json');

const VALID_STATUSES = ['New', 'Contacted', 'Quoted', 'Won', 'Lost'] as const;
type InquiryStatus = (typeof VALID_STATUSES)[number];

interface Inquiry {
  id: string;
  name: string;
  contact: string;
  serviceId: string | null;
  serviceName: string;
  packageLevel: string | null;
  message: string;
  status: InquiryStatus;
  createdAt: string;
}

function loadInquiries(): Inquiry[] {
  try {
    if (fs.existsSync(STORE_FILE)) {
      const parsed = JSON.parse(fs.readFileSync(STORE_FILE, 'utf8'));
      return Array.isArray(parsed) ? (parsed as Inquiry[]) : [];
    }
  } catch {
    /* corrupted file — start fresh */
  }
  return [];
}

function saveInquiries(list: Inquiry[]): void {
  const dir = path.dirname(STORE_FILE);
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(STORE_FILE, JSON.stringify(list, null, 1), 'utf8');
}

export async function GET() {
  const list = loadInquiries().sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1));
  return NextResponse.json({ inquiries: list, total: list.length });
}

export async function POST(req: NextRequest) {
  let body: Record<string, unknown>;
  try {
    body = (await req.json()) as Record<string, unknown>;
  } catch {
    return NextResponse.json({ error: 'Invalid JSON body.' }, { status: 400 });
  }

  const name = String(body.name || '').trim();
  const contact = String(body.contact || '').trim();
  const serviceName = String(body.serviceName || 'General inquiry').trim();
  const message = String(body.message || '').trim();

  if (!name || !contact) {
    return NextResponse.json({ error: 'Name and contact are required.' }, { status: 400 });
  }
  if (name.length > 120 || contact.length > 160 || message.length > 2000) {
    return NextResponse.json({ error: 'Field length exceeds limits.' }, { status: 400 });
  }

  const inquiry: Inquiry = {
    id: `inq-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 7)}`,
    name,
    contact,
    serviceId: body.serviceId ? String(body.serviceId) : null,
    serviceName,
    packageLevel: body.packageLevel ? String(body.packageLevel) : null,
    message,
    status: 'New',
    createdAt: new Date().toISOString(),
  };

  const list = loadInquiries();
  list.push(inquiry);
  saveInquiries(list);

  return NextResponse.json({ ok: true, inquiry }, { status: 201 });
}

export async function PATCH(req: NextRequest) {
  let body: Record<string, unknown>;
  try {
    body = (await req.json()) as Record<string, unknown>;
  } catch {
    return NextResponse.json({ error: 'Invalid JSON body.' }, { status: 400 });
  }

  const id = String(body.id || '');
  const status = String(body.status || '') as InquiryStatus;
  if (!id || !VALID_STATUSES.includes(status)) {
    return NextResponse.json(
      { error: `id and a valid status (${VALID_STATUSES.join(', ')}) are required.` },
      { status: 400 },
    );
  }

  const list = loadInquiries();
  const idx = list.findIndex((i) => i.id === id);
  if (idx === -1) {
    return NextResponse.json({ error: 'Inquiry not found.' }, { status: 404 });
  }
  list[idx].status = status;
  saveInquiries(list);
  return NextResponse.json({ ok: true, inquiry: list[idx] });
}
