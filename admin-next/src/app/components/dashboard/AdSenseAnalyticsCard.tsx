'use client'

import { useCallback, useEffect, useState } from 'react'
import Link from 'next/link'
import CardBox from '../shared/CardBox'
import { Icon } from '@iconify/react/dist/iconify.js'
import { api, fmtUsd } from '@/lib/admin-api'

/* ────────────────────────────────────────────────────────────────────
   AdSense analytics — embedded on the dashboard home (owner instruction
   2026-12-06: "embed in dashboard adsense analytics"). Pulls the same
   /api/admin/adsense/analytics endpoint the Analytics page uses; when
   AdSense is not connected it offers the Integrations connect flow.
   Honest-by-design: numbers render only from real AdSense Management
   API v2 reports — nothing is estimated locally.
   ──────────────────────────────────────────────────────────────────── */

type AdRow = {
  date?: string
  name?: string
  earnings: number
  pageViews?: number
  impressions: number
  clicks: number
}
type AdTotals = {
  earnings: number
  pageViews: number
  impressions: number
  clicks: number
  rpm: number
  ctr: number
}
type AdSenseData = {
  ok: boolean
  connected: boolean
  error?: string
  currency?: string
  label?: string
  accountName?: string
  totals?: AdTotals
  series?: AdRow[]
}

const RANGES = [
  { v: 'today', label: 'Today' },
  { v: 'yesterday', label: 'Yesterday' },
  { v: '7', label: '7 days' },
  { v: '28', label: '28 days' },
  { v: 'mtd', label: 'MTD' },
]

const fmtNum = (n: number | undefined | null) =>
  typeof n === 'number' && isFinite(n) ? n.toLocaleString('en-US') : '—'

export const AdSenseAnalyticsCard = () => {
  const [range, setRange] = useState('7')
  const [data, setData] = useState<AdSenseData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(async (r: string) => {
    setLoading(true)
    setError('')
    try {
      const res = await api<AdSenseData>('/api/admin/adsense/analytics?range=' + r)
      setData(res)
    } catch (err: any) {
      setError(err?.message || 'Failed to load AdSense analytics.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    load(range)
  }, [range, load])

  const t = data?.totals
  const connected = !!(data && data.ok !== false && data.connected !== false)

  return (
    <CardBox>
      <div className='flex items-center justify-between gap-2 mb-4'>
        <div className='flex items-center gap-2'>
          <span
            className={`inline-block h-2 w-2 rounded-full ${
              connected ? 'bg-success' : 'bg-error'
            }`}
          />
          <h5 className='text-sm font-semibold text-foreground'>
            AdSense analytics
          </h5>
          {data?.accountName ? (
            <span className='font-mono text-[11px] text-muted-foreground truncate max-w-[140px]'>
              {data.accountName}
            </span>
          ) : null}
        </div>
        <div className='flex items-center gap-1.5'>
          <select
            aria-label='AdSense range'
            value={range}
            onChange={(e) => setRange(e.target.value)}
            className='rounded-md border border-border bg-card px-2 py-1 text-[11px] text-foreground cursor-pointer'
          >
            {RANGES.map((r) => (
              <option key={r.v} value={r.v}>
                {r.label}
              </option>
            ))}
          </select>
          <button
            type='button'
            disabled={loading}
            onClick={() => load(range)}
            title='Refresh'
            className='rounded-md border border-border bg-card p-1.5 text-muted-foreground hover:text-primary disabled:opacity-50 cursor-pointer'
          >
            <Icon
              icon='solar:refresh-linear'
              className={loading ? 'animate-spin' : ''}
              width={14}
              height={14}
            />
          </button>
        </div>
      </div>

      {!connected ? (
        <div className='rounded-lg bg-lighterror/60 border border-error/30 p-4'>
          <p className='text-xs text-error leading-relaxed'>
            {(data && data.error) || error ||
              'AdSense API is not connected yet.'}
          </p>
          <p className='mt-1 text-xs text-muted-foreground'>
            Connect with Google on the Integrations page to embed live
            earnings, page views, impressions and clicks here.
          </p>
          <Link
            href='/integrations/'
            className='mt-3 inline-flex items-center gap-1.5 rounded-md bg-primary px-3 h-8 text-[11.5px] font-bold text-primary-foreground'
          >
            Connect Google AdSense
            <Icon icon='solar:arrow-right-linear' width={13} height={13} />
          </Link>
        </div>
      ) : (
        <>
          <div className='grid grid-cols-2 gap-3'>
            <div className='rounded-xl bg-lightprimary p-3'>
              <p className='text-[10.5px] font-semibold uppercase tracking-wider text-muted-foreground'>
                Est. earnings
              </p>
              <p className='mt-0.5 text-lg font-bold text-primary'>
                {fmtUsd(t?.earnings)}
              </p>
              <p className='text-[10.5px] text-muted-foreground'>
                RPM {fmtUsd(t?.rpm)} · CTR{' '}
                {t ? (t.ctr || 0).toFixed(2) : '—'}%
              </p>
            </div>
            <div className='rounded-xl bg-lightsuccess p-3'>
              <p className='text-[10.5px] font-semibold uppercase tracking-wider text-muted-foreground'>
                Page views
              </p>
              <p className='mt-0.5 text-lg font-bold text-success'>
                {fmtNum(t?.pageViews)}
              </p>
              <p className='text-[10.5px] text-muted-foreground'>
                {data?.label || range}
              </p>
            </div>
            <div className='rounded-xl bg-lightinfo p-3'>
              <p className='text-[10.5px] font-semibold uppercase tracking-wider text-muted-foreground'>
                Ad impressions
              </p>
              <p className='mt-0.5 text-lg font-bold text-info'>
                {fmtNum(t?.impressions)}
              </p>
              <p className='text-[10.5px] text-muted-foreground'>
                {data?.series?.length || 0} day(s) reported
              </p>
            </div>
            <div className='rounded-xl bg-lightwarning p-3'>
              <p className='text-[10.5px] font-semibold uppercase tracking-wider text-muted-foreground'>
                Ad clicks
              </p>
              <p className='mt-0.5 text-lg font-bold text-warning'>
                {fmtNum(t?.clicks)}
              </p>
              <p className='text-[10.5px] text-muted-foreground'>
                currency {data?.currency || 'USD'}
              </p>
            </div>
          </div>

          <div className='mt-3 flex items-center justify-between gap-2'>
            <p className='text-[10.5px] text-muted-foreground leading-snug'>
              Live from the Google AdSense Management API v2 — verified
              earnings only, no local estimates.
            </p>
            <Link
              href='/analytics/'
              className='shrink-0 inline-flex items-center gap-1 text-[11px] font-semibold text-primary hover:underline'
            >
              Full analytics
              <Icon icon='solar:arrow-right-up-linear' width={13} height={13} />
            </Link>
          </div>
        </>
      )}
    </CardBox>
  )
}
