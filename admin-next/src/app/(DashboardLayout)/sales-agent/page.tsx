'use client'

// Sales Agent — Daily Activity (playbeat-sales-agent worker)
// Data: GET /api/sales-agent/activity — served by the playbeat-digital
// worker reading the playbeat-sales-agent D1 database directly
// (reports / events / leads / outreach / replies / quotes / payments /
// sales). Admin-session gated; the admin worker proxies /api/* through.
//
// Honest-by-design: a sale is only "verified" when the USDT TRC-20
// payment to the official wallet solidifies at >= 15 confirmations and
// matches an issued invoice to the cent. Until then verified revenue
// is $0.00 — displayed as such.

import { useCallback, useEffect, useState } from 'react'
import { api, fmtDate } from '@/lib/admin-api'
import { ErrorBanner } from '@/components/admin/ui'
import CardBox from '../../components/shared/CardBox'
import { Footer } from '../../components/dashboard/Footer'

type AgentTask = {
  block: string
  key: string
  title: string
  target: number
  actual: number
  level: number
  note?: string
}

type AgentTarget = {
  name: string
  target: number
  actual: number
  unit: string
  level: number
}

type AgentEvent = {
  ts: string
  day: string
  type: string
  ref: string | null
  detail: string | null
}

type Activity = {
  ok: boolean
  generatedAt: string
  agent: {
    name: string
    site: string
    schedule: string
  }
  report: {
    day: string
    taskScore: number
    tasks: AgentTask[]
    targets: AgentTarget[]
    createdAt: string
    markdown: string
  } | null
  events: AgentEvent[]
  pipeline: {
    leadsTotal: number
    leadsNew7d: number
    leadsByStage: Record<string, number>
    outreachTotal: number
    outreachByStatus: Record<string, number>
    repliesTotal: number
    repliesUnhandled: number
    quotesTotal: number
    quotesToday: number
    paymentsTotal: number
    paymentsPending: number
    paymentsVerified: number
    salesCount: number
    salesRevenue: number
  }
}

const LEVEL_MAX = 3

function levelDots(level: number) {
  const filled = Math.max(0, Math.min(LEVEL_MAX, level))
  return (
    <span className='inline-flex items-center gap-1' aria-hidden='true'>
      {[1, 2, 3].map((i) => (
        <span
          key={i}
          className='h-1.5 w-1.5 rounded-full'
          style={{
            background:
              i <= filled
                ? 'var(--primary)'
                : 'color-mix(in oklab, var(--primary) 22%, transparent)',
          }}
        />
      ))}
    </span>
  )
}

function pct(actual: number, target: number): number {
  if (!target) return actual > 0 ? 100 : 0
  return Math.max(0, Math.min(100, Math.round((actual / target) * 100)))
}

function money(n: number): string {
  return '$' + Number(n || 0).toLocaleString('en-US', { maximumFractionDigits: 2 })
}

const EVENT_COLORS: Record<string, string> = {
  cycle_morning: 'var(--success)',
  cycle_evening: 'var(--info)',
  queue_built: 'var(--warning)',
  site_check: 'var(--primary)',
}

// Human-friendly one-line summary for a cycle event detail (raw JSON from
// the worker); falls back to a truncated raw string.
function cycleInfo(e: AgentEvent | undefined): string {
  if (!e) return ''
  const raw = String(e.detail || '')
  try {
    const j = JSON.parse(raw)
    const q = j.queue || {}
    const s = j.send || {}
    const parts: string[] = []
    if (j.site !== undefined) parts.push(`site HTTP ${j.site}`)
    if (q.drafted !== undefined) parts.push(`queue drafted ${q.drafted}`)
    if (s.sent !== undefined) parts.push(`send ${s.sent} sent / ${s.failed || 0} failed`)
    if (j.payments_checked !== undefined) parts.push(`payments checked ${j.payments_checked}`)
    if (j.reason) parts.push(String(j.reason))
    return parts.length ? parts.join(' · ') : raw.slice(0, 160)
  } catch {
    return raw.length > 160 ? raw.slice(0, 160) + '…' : raw
  }
}

const page = () => {
  const [data, setData] = useState<Activity | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const load = useCallback(async () => {
    setBusy(true)
    setError('')
    try {
      const d = await api<Activity>('/api/sales-agent/activity', { cache: 'no-store' })
      setData(d)
    } catch (err: any) {
      setError(err?.message || 'Failed to load sales agent activity.')
    } finally {
      setBusy(false)
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const r = data?.report
  const p = data?.pipeline

  const targetTiles = (r?.targets || []).map((t) => ({
    name: t.name,
    actual: t.actual,
    target: t.target,
    unit: t.unit,
    progress: pct(t.actual, t.target),
  }))

  const blocks = ['Morning', 'Midday', 'Afternoon', 'Evening']

  const stageRows = Object.entries(p?.leadsByStage || {}).sort((a, b) => b[1] - a[1])
  const outreachRows = Object.entries(p?.outreachByStatus || {}).sort((a, b) => b[1] - a[1])

  const morning = (data?.events || []).find((e) => e.type === 'cycle_morning')
  const evening = (data?.events || []).find((e) => e.type === 'cycle_evening')

  return (
    <>
      {/* page header */}
      <div className='flex flex-wrap items-center justify-between gap-4 mb-6'>
        <div>
          <h5 className='text-xl font-semibold text-foreground dark:text-foreground'>
            Sales Agent — Daily Activity
          </h5>
          <p className='text-sm text-muted-foreground mt-1'>
            playbeat-sales-agent worker · morning cycle 04:00 UTC · evening cycle 15:00 UTC ·
            live read from the agent D1 database
          </p>
        </div>
        <button
          type='button'
          onClick={load}
          disabled={busy}
          className='bg-primary text-white h-10 px-4 rounded-md text-sm font-medium disabled:opacity-60 cursor-pointer'>
          {busy ? 'Refreshing…' : 'Refresh'}
        </button>
      </div>

      {error ? <ErrorBanner message={error} /> : null}

      {!data && !error ? (
        <CardBox className='p-6 text-sm text-muted-foreground'>Loading agent activity…</CardBox>
      ) : null}

      {data ? (
        <div className='space-y-6'>
          {/* cycle status */}
          <div className='grid grid-cols-1 lg:grid-cols-2 gap-6'>
            <CardBox className='p-5 min-w-0 overflow-hidden'>
              <div className='flex items-center justify-between mb-3'>
                <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground'>
                  Last morning cycle (04:00 UTC)
                </p>
                {levelDots(morning ? 3 : 0)}
              </div>
              <p className='text-sm text-foreground font-medium'>
                {morning ? fmtDate(morning.ts) : 'no cycle recorded yet'}
              </p>
              <p className='text-xs text-muted-foreground mt-1 break-words'>
                {morning
                  ? `site check ${String(morning.ref || '')} — ${cycleInfo(morning)}`
                  : 'the worker posts here after every 04:00 UTC run'}
              </p>
            </CardBox>
            <CardBox className='p-5 min-w-0 overflow-hidden'>
              <div className='flex items-center justify-between mb-3'>
                <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground'>
                  Last evening cycle (15:00 UTC)
                </p>
                {levelDots(evening ? 3 : 0)}
              </div>
              <p className='text-sm text-foreground font-medium'>
                {evening ? fmtDate(evening.ts) : 'no cycle recorded yet'}
              </p>
              <p className='text-xs text-muted-foreground mt-1 break-words'>
                {evening
                  ? `payments checked on-chain · report generated for ${r?.day || ''} — ${cycleInfo(evening)}`
                  : 'the worker posts here after every 15:00 UTC run'}
              </p>
            </CardBox>
          </div>

          {/* targets vs actual */}
          {r ? (
            <CardBox className='p-5'>
              <div className='flex items-center justify-between mb-4'>
                <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground'>
                  Targets — working day {r.day}
                </p>
                <span className='text-xs text-muted-foreground'>
                  task score <span className='text-foreground font-semibold'>{r.taskScore}</span>/100
                </span>
              </div>
              <div className='grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4'>
                {targetTiles.map((t) => (
                  <div key={t.name} className='rounded-lg border border-border p-4'>
                    <p className='text-[11px] text-muted-foreground leading-snug mb-2'>{t.name}</p>
                    <p className='text-lg font-semibold text-foreground tabular-nums'>
                      {t.unit === 'USDT' ? money(t.actual) : t.actual}
                      <span className='text-xs text-muted-foreground font-normal'>
                        {' '}
                        / {t.unit === 'USDT' ? money(t.target) : t.target} {t.unit === 'USDT' ? '' : t.unit}
                      </span>
                    </p>
                    <div className='h-1.5 rounded-full bg-muted mt-2 overflow-hidden'>
                      <div
                        className='h-full rounded-full'
                        style={{
                          width: `${t.progress}%`,
                          background:
                            'linear-gradient(90deg, oklch(82% 0.13 82) 0%, oklch(58% 0.2 22) 100%)',
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
              <p className='text-[11px] text-muted-foreground mt-4'>
                Verified revenue counts only USDT TRC-20 payments to the official wallet
                (≥15 confirmations, exact invoice match). Owner wallet deposits are never
                counted. Until a payment verifies on-chain, verified revenue is $0.00.
              </p>
            </CardBox>
          ) : null}

          {/* task blocks */}
          {r ? (
            <CardBox className='p-5'>
              <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground mb-4'>
                Daily task blocks — {r.day}
              </p>
              <div className='grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4'>
                {blocks.map((block) => {
                  const tasks = (r.tasks || []).filter((t) => t.block === block)
                  return (
                    <div key={block} className='rounded-lg border border-border p-4'>
                      <p className='text-xs font-semibold text-foreground mb-3'>{block}</p>
                      <div className='space-y-3'>
                        {tasks.length === 0 ? (
                          <p className='text-xs text-muted-foreground'>No tasks in this block.</p>
                        ) : (
                          tasks.map((t) => (
                            <div key={t.key}>
                              <div className='flex items-start justify-between gap-2'>
                                <p className='text-xs text-foreground leading-snug'>{t.title}</p>
                                {levelDots(t.level)}
                              </div>
                              <p className='text-[11px] text-muted-foreground mt-0.5 tabular-nums'>
                                {t.target > 0 || t.actual > 0
                                  ? `actual ${t.actual} · target ${t.target}`
                                  : 'no target today'}
                                {t.note ? ` — ${t.note}` : ''}
                              </p>
                            </div>
                          ))
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>
            </CardBox>
          ) : null}

          {/* pipeline snapshot */}
          {p ? (
            <div className='grid grid-cols-1 lg:grid-cols-3 gap-6'>
              <CardBox className='p-5'>
                <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground mb-3'>
                  Leads — {p.leadsTotal} total · {p.leadsNew7d} new (7d)
                </p>
                <table className='w-full text-left text-xs'>
                  <thead>
                    <tr className='border-b border-border'>
                      <th className='py-1.5 font-medium text-muted-foreground'>Stage</th>
                      <th className='py-1.5 font-medium text-muted-foreground text-right'>Leads</th>
                    </tr>
                  </thead>
                  <tbody>
                    {stageRows.map(([stage, n]) => (
                      <tr key={stage} className='border-b border-border last:border-0'>
                        <td className='py-1.5 text-foreground'>{stage}</td>
                        <td className='py-1.5 text-right text-foreground tabular-nums font-semibold'>
                          {n}
                        </td>
                      </tr>
                    ))}
                    {stageRows.length === 0 ? (
                      <tr>
                        <td className='py-2 text-muted-foreground' colSpan={2}>
                          No leads in the agent database yet.
                        </td>
                      </tr>
                    ) : null}
                  </tbody>
                </table>
              </CardBox>

              <CardBox className='p-5'>
                <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground mb-3'>
                  Outreach — {p.outreachTotal} entries · replies {p.repliesTotal} ({p.repliesUnhandled} unhandled)
                </p>
                <table className='w-full text-left text-xs'>
                  <thead>
                    <tr className='border-b border-border'>
                      <th className='py-1.5 font-medium text-muted-foreground'>Status</th>
                      <th className='py-1.5 font-medium text-muted-foreground text-right'>Count</th>
                    </tr>
                  </thead>
                  <tbody>
                    {outreachRows.map(([status, n]) => (
                      <tr key={status} className='border-b border-border last:border-0'>
                        <td className='py-1.5 text-foreground capitalize'>{status}</td>
                        <td className='py-1.5 text-right text-foreground tabular-nums font-semibold'>
                          {n}
                        </td>
                      </tr>
                    ))}
                    {outreachRows.length === 0 ? (
                      <tr>
                        <td className='py-2 text-muted-foreground' colSpan={2}>
                          No outreach recorded yet.
                        </td>
                      </tr>
                    ) : null}
                  </tbody>
                </table>
                <p className='text-[11px] text-muted-foreground mt-3'>
                  Daily outbound cap 40–60 · drafts never auto-sent — sends need owner-approved slots.
                </p>
              </CardBox>

              <CardBox className='p-5'>
                <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground mb-3'>
                  Quotes · payments · sales
                </p>
                <div className='space-y-2 text-xs'>
                  <div className='flex justify-between'>
                    <span className='text-muted-foreground'>Quotations issued</span>
                    <span className='text-foreground font-semibold tabular-nums'>{p.quotesTotal}</span>
                  </div>
                  <div className='flex justify-between'>
                    <span className='text-muted-foreground'>Quotations today</span>
                    <span className='text-foreground font-semibold tabular-nums'>{p.quotesToday}</span>
                  </div>
                  <div className='flex justify-between'>
                    <span className='text-muted-foreground'>USDT payments pending</span>
                    <span className='text-foreground font-semibold tabular-nums'>{p.paymentsPending}</span>
                  </div>
                  <div className='flex justify-between'>
                    <span className='text-muted-foreground'>USDT payments verified</span>
                    <span className='text-foreground font-semibold tabular-nums'>{p.paymentsVerified}</span>
                  </div>
                  <div className='flex justify-between border-t border-border pt-2'>
                    <span className='text-muted-foreground'>Verified sales (all time)</span>
                    <span className='text-foreground font-semibold tabular-nums'>{p.salesCount}</span>
                  </div>
                  <div className='flex justify-between'>
                    <span className='text-muted-foreground'>Verified revenue (all time)</span>
                    <span className='text-foreground font-semibold tabular-nums'>
                      {money(p.salesRevenue)}
                    </span>
                  </div>
                </div>
                <p className='text-[11px] text-muted-foreground mt-3'>
                  Truth rule: a verified sale is a real client USDT TRC-20 transfer to the
                  official wallet with ≥15 confirmations and an exact invoice match — the
                  on-chain hash is the only proof.
                </p>
              </CardBox>
            </div>
          ) : null}

          {/* activity timeline */}
          {data.events?.length ? (
            <CardBox className='p-5'>
              <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground mb-4'>
                Worker event log — latest {data.events.length}
              </p>
              <div className='space-y-2'>
                {data.events.map((e, i) => (
                  <div key={`${e.ts}-${i}`} className='flex items-start gap-3'>
                    <span
                      className='mt-1.5 h-2 w-2 shrink-0 rounded-full'
                      style={{ background: EVENT_COLORS[e.type] || 'var(--muted-foreground)' }}
                      aria-hidden='true'
                    />
                    <div className='min-w-0'>
                      <p className='text-xs text-foreground'>
                        <span className='font-semibold'>{e.type.replace(/_/g, ' ')}</span>
                        <span className='text-muted-foreground font-normal'> · {fmtDate(e.ts)}</span>
                        {e.ref ? (
                          <span className='text-muted-foreground font-normal'> · {e.ref}</span>
                        ) : null}
                      </p>
                      {e.detail ? (
                        <p className='text-[11px] text-muted-foreground break-words leading-snug'>
                          {e.detail.length > 220 ? e.detail.slice(0, 220) + '…' : e.detail}
                        </p>
                      ) : null}
                    </div>
                  </div>
                ))}
              </div>
            </CardBox>
          ) : null}

          {/* raw daily report */}
          {r?.markdown ? (
            <details className='rounded-lg border border-border bg-card'>
              <summary className='cursor-pointer px-5 py-3 text-sm font-medium text-foreground'>
                Daily report markdown — {r.day}
              </summary>
              <pre className='px-5 pb-5 text-[11px] leading-relaxed text-muted-foreground whitespace-pre-wrap break-words font-mono'>
                {r.markdown}
              </pre>
            </details>
          ) : null}

          <Footer />
        </div>
      ) : null}
    </>
  )
}

export default page
