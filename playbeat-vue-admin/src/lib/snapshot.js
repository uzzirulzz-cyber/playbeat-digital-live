// PlayBeat snapshot data — generated from the sales CRM / reports on
// 2026-11-30. This is the same dataset the MoonShine panel seeds from.
import leadsJson from '../data/leads.json'
import invoicesJson from '../data/invoices.json'
import outreachJson from '../data/outreach.json'

export const snapshotDate = '2026-11-30'

export const snapshotLeads = leadsJson
export const snapshotInvoices = invoicesJson
export const snapshotOutreach = outreachJson

// Monthly target from the 2026-11-30 report: 3 sales / $1,000 revenue.
export const MONTHLY_TARGET = { sales: 3, revenueUsd: 1000 }

// Deal-watch: MFD Solution Services (PB-L-0051), $9,500 offered across two
// invoices, no reply and no payment yet, next follow-up 2026-12-02.
export const MFD = {
  leadId: 'PB-L-0051',
  company: 'MFD Solution Services',
  amountUsd: '9500.00',
  nextFollowUp: '2026-12-02',
  contact: 'ehsan@finsoulnetwork.com',
}

// Outreach discipline: daily send cap and the no-auto-send rule.
export const OUTREACH_CAP = '40–60'
export const SNAPSHOT_STATS = (() => {
  const leads = snapshotLeads
  const ev = leads.reduce((s, l) => s + (parseFloat(l.expected_value_usd) || 0), 0)
  const qualified = leads.filter((l) => (l.score || 0) >= 60).length
  const stages = {}
  for (const l of leads) stages[l.status] = (stages[l.status] || 0) + 1
  const sent = snapshotOutreach.filter((o) => o.result === 'SENT').length
  const bounced = snapshotOutreach.filter((o) => o.result === 'BOUNCED').length
  const openInvoices = snapshotInvoices.filter((i) => ['offered', 'accepted'].includes(i.status))
  const offered = openInvoices.reduce((s, i) => s + parseFloat(i.amount_usd), 0)
  return {
    leadCount: leads.length,
    pipelineEv: ev,
    scoreGE60: qualified,
    stages,
    outreachTotal: snapshotOutreach.length,
    sent,
    bounced,
    offeredUsd: offered,
    offeredCount: openInvoices.length,
  }
})()
