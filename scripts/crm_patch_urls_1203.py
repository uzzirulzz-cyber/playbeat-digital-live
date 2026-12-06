#!/usr/bin/env python3
"""Patch CRM notes for PB-L-0085..0097: ensure explicit https:// source URLs (auditability)."""
import csv

P = '/home/z/my-project/download/playbeat-sales-crm.csv'

REPL = {
    'PB-L-0085': [('Source: telezer.com/contact-center-bpo-uae',
                   'Source: https://www.telezer.com/contact-center-bpo-uae')],
    'PB-L-0086': [('Source: realproperty.pk/all-locations-pakistan-houses-sale.html',
                   'Source: https://www.realproperty.pk/all-locations-pakistan-houses-sale.html')],
    'PB-L-0087': [('Sources: retailo.co (B2B marketplace', 'Sources: https://retailo.co (B2B marketplace'),
                  ('menabytes.com/retailo-seed', 'https://menabytes.com/retailo-seed'),
                  ('agfundernews.com/retailo-raises-36m-series-a', 'https://agfundernews.com/retailo-raises-36m-series-a'),
                  ('cbinsights.com (founded', 'https://www.cbinsights.com/company/retailo-1 (founded')],
    'PB-L-0088': [('Source: corporatetraininghub.com/courses/leadership/change-management.html',
                   'Source: https://www.corporatetraininghub.com/courses/leadership/change-management.html')],
    'PB-L-0089': [('Sources: fichtelegal.com + /contact-us',
                   'Sources: https://fichtelegal.com + https://fichtelegal.com/contact-us'),
                  ('legal500.com firm profile', 'Legal 500 firm profile https://www.legal500.com/firms/14356-fichte-co/global/about'),
                  ('iclg.com (practice areas', 'https://iclg.com/firms/fichte-co (practice areas')],
    'PB-L-0090': [('Sources: novafinance.pk (EWA product', 'Sources: https://novafinance.pk (EWA product'),
                  ('facebook.com Pakistan Fintech Network membership post',
                   'https://www.facebook.com/pakistanfintechnetwork (Pakistan Fintech Network membership post'),
                  ('LinkedIn post by Fintech News Pakistan on Salary On Time payroll-financing launch',
                   'LinkedIn post by Fintech News Pakistan https://www.linkedin.com/posts/fintechnewspakistan_fintechnewspakistan-novafinance-salaryontime-activity-7457323095125581824-7FPG (Salary On Time payroll-financing launch)')],
    'PB-L-0091': [('Source: apextuitionaustralia.com/our-tutors/high-school-tutors',
                   'Source: https://www.apextuitionaustralia.com/our-tutors/high-school-tutors')],
    'PB-L-0092': [('Source: primearz.com', 'Source: https://primearz.com')],
    'PB-L-0093': [('Source: responserecruitment.co.uk', 'Source: https://responserecruitment.co.uk')],
    'PB-L-0094': [('Source: eplace.com.au', 'Source: https://www.eplace.com.au')],
    'PB-L-0095': [('Source: lovesuccess.co.uk', 'Source: https://lovesuccess.co.uk')],
    'PB-L-0096': [('Source: blueoceanacademy.com leadership-training pages (search 2026-12-03):',
                   'Source: https://www.blueoceanacademy.com/the-art-of-leadership/ (leadership training page, search 2026-12-03):')],
    'PB-L-0097': [('Source: rubixlearning.com.au/high-school-tutoring-melbourne',
                   'Source: https://rubixlearning.com.au/high-school-tutoring-melbourne')],
}

with open(P, encoding='utf-8-sig') as f:
    rdr = csv.DictReader(f)
    fields = rdr.fieldnames
    rows = list(rdr)

lid = fields[0]
missing = []
for r in rows:
    if r[lid] in REPL:
        for old, new in REPL[r[lid]]:
            if old in r['notes']:
                r['notes'] = r['notes'].replace(old, new)
            else:
                missing.append((r[lid], old))
            if 'https://' not in r['notes']:
                missing.append((r[lid], 'STILL NO URL'))

with open(P, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)

print('patched; unresolved:', missing if missing else 'none')

# final verification
rows2 = list(csv.DictReader(open(P, encoding='utf-8-sig')))
new = [r for r in rows2 if r[lid] >= 'PB-L-0085']
bad = [(r[lid], k) for r in new for k in ('status', 'nextFollowUp', 'lastContacted')
       if {'status': 'Researched', 'nextFollowUp': '2026-12-03', 'lastContacted': ''}[k] != r[k]]
bad += [(r[lid], 'no-url') for r in new if 'https://' not in r['notes']]
print('rows:', len(rows2), '| unique:', len({r[lid] for r in rows2}),
      '| new:', len(new), '| violations:', bad if bad else 'none')
print('sample URL in 0085:', 'https://www.telezer.com/contact-center-bpo-uae' in new[0]['notes'])
