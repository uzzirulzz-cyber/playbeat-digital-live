#!/usr/bin/env python3
"""Build the PlayBeat Digital storefront (single-file static HTML) + product link index.

Data source (single source of truth, never invented):
  /home/z/my-project/download/PlayBeat-Commercial-Catalog.xlsx -> 'Commercial Catalog' sheet
  extracted to /home/z/my-project/scripts/catalog_products.json

Outputs (public-safe — internal floors / discount caps are NOT published):
  download/storefront/index.html
  download/storefront/product-links.md
  download/storefront/product-links.csv
  download/storefront/README.md
"""
import csv
import html
import json
import os
import urllib.parse
from datetime import date

ROOT = '/home/z/my-project'
SRC = f'{ROOT}/scripts/catalog_products.json'
OUTDIR = f'{ROOT}/download/storefront'
CANON_BASE = 'https://playbeat.digital/services/'
SALES_EMAIL = 'sales@playbeat.digital'
TODAY = date.today().isoformat()

with open(SRC, encoding='utf-8') as f:
    raw = json.load(f)

# Keep genuine product rows only (SKU always starts with PB-)
products = [p for p in raw if p['SKU'].startswith('PB-')]
assert len(products) == 44, f'expected 44 products, got {len(products)}'

def money(v):
    if v in (None, '', '—', '-'):
        return None
    try:
        return '${:,.0f}'.format(float(v))
    except (TypeError, ValueError):
        return str(v)

def feats(p):
    return [s.strip() for s in str(p['Main features']).split('·') if s.strip()]

def price_view(p):
    lst = money(p['Storefront list USD'])
    intl = money(p['Intl price USD'])
    if lst:
        return {'big': lst, 'sub': 'storefront list · USD', 'type': 'storefront list',
                'display': lst}
    return {'big': 'Custom quote', 'sub': f'intl licence list {intl} · USD',
            'type': 'custom quote', 'display': f'Custom quote (intl licence list {intl})'}

def slug(s):
    return ''.join(c if c.isalnum() else '-' for c in s.lower()).strip('-')

# Ordered categories as in the catalog
cats = []
for p in products:
    if p['Category'] not in cats:
        cats.append(p['Category'])

n_web = sum(1 for p in products if p['Category'] != 'Platform License')
n_wl = len(products) - n_web

# ---------------------------------------------------------------- mailto links
def mailto(p):
    pv = price_view(p)
    subject = f'Quote request — {p["SKU"]} — {p["Product"]}'
    body = (f'Hello PlayBeat Digital,\n\n'
            f'I would like a quotation for this storefront product:\n\n'
            f'Product: {p["Product"]}\n'
            f'SKU: {p["SKU"]}\n'
            f'List price shown on storefront: {pv["display"]}\n\n'
            f'Name / Company: \n'
            f'Country / City: \n'
            f'Timeline or notes: \n\n'
            f'Thank you,')
    q = urllib.parse.quote
    return f'mailto:{SALES_EMAIL}?subject={q(subject, safe="")}&body={q(body, safe="")}'

# ---------------------------------------------------------------- public JSON
pub = []
for p in products:
    pub.append({
        'sku': p['SKU'],
        'name': p['Product'],
        'cat': p['Category'],
        'tier': p['Tier'],
        'desc': p['Business outcome (description)'],
        'feats': feats(p),
        'fixes': p['Problems solved'],
        'industry': p['Target industry'],
        'ideal': p['Ideal customer'],
        'deploy': p['Deployment model'],
        'delivery': p['Delivery'],
        'support': p['Support'],
        'buy': p['Purchase instructions'],
        'price': price_view(p),
    })
products_json = json.dumps(pub, ensure_ascii=False).replace('</', '<\\/')

# ---------------------------------------------------------------- card markup
TIER_CLASS = {'Basic': 't-basic', 'Professional': 't-pro', 'Enterprise': 't-ent'}

def card(p):
    pv = price_view(p)
    m = mailto(p)
    search = html.escape(f'{p["SKU"]} {p["Product"]} {p["Category"]} {p["Tier"]}'.lower(), quote=True)
    feat_lis = '\n'.join(f'<li>{html.escape(x)}</li>' for x in feats(p)[:3])
    price_html = (f'<div class="price"><strong>{html.escape(pv["big"])}</strong>'
                  f'<span>{html.escape(pv["sub"])}</span></div>')
    return f'''<article class="card" id="{p['SKU']}" data-search="{search}">
  <div class="ctop"><span class="tier {TIER_CLASS[p['Tier']]}">{html.escape(p['Tier'])}</span><span class="ccat">{html.escape(p['Category'])}</span></div>
  <h3>{html.escape(p['Product'])}</h3>
  <div class="sku">{p['SKU']}</div>
  {price_html}
  <p class="outcome">{html.escape(p['Business outcome (description)'])}</p>
  <ul class="feats">
{feat_lis}
  </ul>
  <div class="meta"><span>Delivery: {html.escape(p['Delivery'])}</span></div>
  <div class="actions">
    <button class="btn ghost" type="button" onclick="openModal('{p['SKU']}')">Details</button>
    <a class="btn accent" href="{m}">Request quote</a>
    <button class="btn link" type="button" onclick="copyLink('{p['SKU']}')" title="Copy product link">Copy link</button>
  </div>
</article>'''

sections = []
for cat in cats:
    group = [p for p in products if p['Category'] == cat]
    cards = '\n'.join(card(p) for p in group)
    sections.append(f'''<section class="catsec" id="sec-{slug(cat)}">
  <div class="shead"><h2>{html.escape(cat)}</h2><span class="count">{len(group)} products</span></div>
  <div class="grid">
{cards}
  </div>
</section>''')
sections_html = '\n'.join(sections)

nav_chips = '\n'.join(
    f'<a class="chip" href="#sec-{slug(c)}">{html.escape(c)}</a>' for c in cats)

# ---------------------------------------------------------------- page template
PAGE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PlayBeat Digital — Product Storefront</title>
<meta name="description" content="PlayBeat Digital B2B product storefront: business websites, e-commerce, CRM, lead generation, real estate, education, fintech dashboards, admin systems, automation, custom development and white-label platform licences. Quotation-based ordering with USDT TRC-20 settlement per invoice.">
<style>
:root{
  --bg:#0b1020; --bg2:#0d1226; --surface:#121a30; --surface2:#16203a;
  --border:rgba(148,163,199,.16); --border2:rgba(148,163,199,.30);
  --text:#e8ecf8; --muted:#94a0be; --accent:#6d5ef2; --accent2:#2dd4bf;
  --gold:#f0b429; --radius:14px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:linear-gradient(180deg,var(--bg) 0%,var(--bg2) 100%);color:var(--text);
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue",Arial,sans-serif;
  line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}

nav{position:sticky;top:0;z-index:50;background:rgba(11,16,32,.86);backdrop-filter:blur(10px);
  border-bottom:1px solid var(--border)}
.nrow{display:flex;align-items:center;gap:14px;padding:12px 0}
.brand{display:flex;align-items:baseline;gap:9px;font-weight:800;letter-spacing:.2px;white-space:nowrap}
.brand .dot{width:10px;height:10px;border-radius:50%;background:linear-gradient(135deg,var(--accent),var(--accent2));align-self:center}
.brand small{color:var(--muted);font-weight:600}
.nspacer{flex:1}
.nsearch{background:var(--surface);border:1px solid var(--border);color:var(--text);border-radius:10px;
  padding:8px 12px;min-width:210px;font-size:.9rem;outline:none}
.nsearch:focus{border-color:var(--accent)}
.chips{display:flex;gap:8px;overflow-x:auto;padding:0 0 12px;scrollbar-width:thin}
.chip{border:1px solid var(--border);color:var(--muted);border-radius:999px;padding:5px 12px;font-size:.82rem;white-space:nowrap}
.chip:hover{color:var(--text);border-color:var(--border2)}

.hero{padding:64px 0 34px}
.hero h1{font-size:2.35rem;line-height:1.15;margin:0 0 14px;max-width:820px}
.hero h1 em{font-style:normal;background:linear-gradient(90deg,var(--accent),var(--accent2));
  -webkit-background-clip:text;background-clip:text;color:transparent}
.hero p.lead{color:var(--muted);max-width:760px;margin:0 0 22px;font-size:1.04rem}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 26px}
.stat{background:var(--surface);border:1px solid var(--border);border-radius:999px;padding:7px 14px;font-size:.86rem;color:var(--muted)}
.stat b{color:var(--text)}
.cta{display:flex;gap:12px;flex-wrap:wrap}

.btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;border-radius:10px;
  padding:9px 16px;font-size:.9rem;font-weight:600;border:1px solid transparent;cursor:pointer;font-family:inherit}
.btn.accent{background:linear-gradient(135deg,var(--accent),#8b5cf6);color:#fff}
.btn.accent:hover{filter:brightness(1.1)}
.btn.ghost{background:transparent;border-color:var(--border2);color:var(--text)}
.btn.ghost:hover{border-color:var(--accent)}
.btn.link{background:transparent;border-color:transparent;color:var(--muted);padding:9px 8px}
.btn.link:hover{color:var(--accent2)}

.how{background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:26px;margin:26px 0 8px}
.how h2{margin:0 0 6px;font-size:1.25rem}
.how p.note{color:var(--muted);margin:0 0 18px;font-size:.92rem}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.step{background:var(--surface2);border:1px solid var(--border);border-radius:var(--radius);padding:16px}
.step .n{display:inline-flex;width:26px;height:26px;border-radius:50%;align-items:center;justify-content:center;
  background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;font-weight:700;font-size:.85rem;margin-bottom:9px}
.step h3{margin:0 0 6px;font-size:.98rem}
.step p{margin:0;color:var(--muted);font-size:.87rem}
.rails{margin-top:16px;color:var(--muted);font-size:.86rem;border-top:1px dashed var(--border);padding-top:13px}
.rails code{color:var(--text);background:var(--bg);border:1px solid var(--border);border-radius:6px;padding:1px 7px;font-size:.82rem}

main{padding:10px 0 40px}
.catsec{margin-top:42px}
.shead{display:flex;align-items:center;gap:12px;border-bottom:1px solid var(--border);padding-bottom:10px;margin-bottom:18px}
.shead h2{margin:0;font-size:1.3rem}
.count{color:var(--muted);font-size:.85rem;background:var(--surface);border:1px solid var(--border);border-radius:999px;padding:3px 11px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px;
  display:flex;flex-direction:column;gap:9px;transition:transform .15s,border-color .15s}
.card:hover{transform:translateY(-2px);border-color:var(--accent)}
.ctop{display:flex;align-items:center;justify-content:space-between;gap:8px}
.tier{border-radius:999px;padding:2px 10px;font-size:.72rem;font-weight:700;letter-spacing:.4px;text-transform:uppercase}
.t-basic{color:#7dd3fc;border:1px solid rgba(125,211,252,.4)}
.t-pro{color:#a5b4fc;border:1px solid rgba(165,180,252,.45)}
.t-ent{color:var(--gold);border:1px solid rgba(240,180,41,.45)}
.ccat{color:var(--muted);font-size:.78rem}
.card h3{margin:0;font-size:1.06rem;line-height:1.3}
.sku{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.76rem;color:var(--accent2);letter-spacing:.4px}
.price{display:flex;align-items:baseline;gap:9px}
.price strong{font-size:1.45rem}
.price span{color:var(--muted);font-size:.78rem}
.outcome{color:var(--muted);font-size:.88rem;margin:0}
.feats{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:4px}
.feats li{color:var(--text);font-size:.85rem;padding-left:16px;position:relative}
.feats li::before{content:"›";position:absolute;left:0;color:var(--accent2);font-weight:700}
.meta{color:var(--muted);font-size:.8rem}
.actions{display:flex;gap:8px;align-items:center;margin-top:auto;flex-wrap:wrap}
.actions .accent{padding:8px 13px;font-size:.85rem}
.actions .ghost{padding:8px 13px;font-size:.85rem}

footer{border-top:1px solid var(--border);margin-top:50px;padding:26px 0 40px;color:var(--muted);font-size:.88rem}
footer .fcols{display:flex;flex-wrap:wrap;gap:26px;justify-content:space-between}
footer a{color:var(--accent2)}
.fnote{margin-top:14px;font-size:.8rem;color:#6f7a95}

.modal{position:fixed;inset:0;z-index:100;display:none}
.modal.open{display:block}
.mback{position:absolute;inset:0;background:rgba(4,8,20,.72)}
.mpanel{position:relative;max-width:780px;margin:46px auto;background:var(--bg2);border:1px solid var(--border2);
  border-radius:18px;padding:26px 28px;max-height:calc(100vh - 92px);overflow-y:auto}
.mclose{position:absolute;top:14px;right:16px;background:var(--surface);border:1px solid var(--border2);color:var(--text);
  border-radius:8px;width:32px;height:32px;font-size:1rem;cursor:pointer}
.mpanel h3{margin:4px 0 2px;font-size:1.3rem}
.mpanel .ctop{padding-right:44px}
.msku{color:var(--accent2);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.82rem}
.mprice{display:flex;align-items:baseline;gap:10px;margin:14px 0}
.mprice strong{font-size:1.6rem}
.mprice span{color:var(--muted);font-size:.82rem}
.mdesc{color:var(--text);margin:0 0 14px}
.mgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin:0 0 14px}
.mcell{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:10px 12px}
.mcell .k{color:var(--muted);font-size:.72rem;text-transform:uppercase;letter-spacing:.5px;margin-bottom:3px}
.mcell .v{font-size:.9rem}
.msec{margin:12px 0}
.msec .k{color:var(--muted);font-size:.78rem;text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px}
.msec ul{list-style:none;margin:0;padding:0}
.msec li{padding-left:16px;position:relative;font-size:.9rem;margin-bottom:4px}
.msec li::before{content:"›";position:absolute;left:0;color:var(--accent2);font-weight:700}
.macts{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
.mnote{margin-top:14px;color:var(--muted);font-size:.8rem;border-top:1px dashed var(--border);padding-top:12px}
#nores{display:none;color:var(--muted);padding:30px 0;text-align:center}
@media (max-width:640px){
  .hero h1{font-size:1.7rem}
  .nsearch{min-width:130px;flex:1}
  .mpanel{margin:14px;padding:20px}
}
</style>
</head>
<body>

<nav>
  <div class="wrap">
    <div class="nrow">
      <a class="brand" href="#top"><span class="dot"></span>PlayBeat Digital <small>product storefront</small></a>
      <span class="nspacer"></span>
      <input id="q" class="nsearch" type="search" placeholder="Search products, SKUs, categories" aria-label="Search products">
      <a class="btn ghost" href="#ordering">Ordering &amp; payment</a>
    </div>
    <div class="chips">
      __NAV_CHIPS__
    </div>
  </div>
</nav>

<header class="hero wrap" id="top">
  <h1>B2B web products &amp; platforms, <em>delivered as managed builds</em></h1>
  <p class="lead">A single catalog of production-ready business websites, e-commerce builds, CRM and operations
  systems, lead-generation platforms, LMS and education portals, fintech dashboards, admin panels, automation
  suites and white-label platform licences — scoped, priced and delivered by PlayBeat Digital.</p>
  <div class="stats">
    <span class="stat"><b>__N_ALL__</b> products</span>
    <span class="stat"><b>__N_CATS__</b> product families</span>
    <span class="stat"><b>__N_WEB__</b> ready-to-deploy builds</span>
    <span class="stat"><b>__N_WL__</b> white-label platform licences</span>
    <span class="stat">USD pricing · <b>USDT TRC-20</b> settlement per invoice</span>
  </div>
  <div class="cta">
    <a class="btn accent" href="#sec-__CAT0__">Browse products</a>
    <a class="btn ghost" href="mailto:__SALES__?subject=PlayBeat%20Digital%20—%20quote%20request">Email __SALES__</a>
  </div>
</header>

<section class="wrap how" id="ordering">
  <h2>How ordering works</h2>
  <p class="note">Quotation-based ordering — every order is invoiced with a unique PlayBeat reference before any payment is made.</p>
  <div class="steps">
    <div class="step"><span class="n">1</span><h3>Pick your product</h3>
      <p>Browse the catalog, open <b>Details</b> for scope, delivery window and support terms.</p></div>
    <div class="step"><span class="n">2</span><h3>Request your quote</h3>
      <p>Use <b>Request quote</b> on any card or email __SALES__. You receive a written quotation and an invoice with a unique reference (PB-YYYYMMDD-NNN).</p></div>
    <div class="step"><span class="n">3</span><h3>Pay per invoice</h3>
      <p>Settle in <b>USDT (TRC-20)</b> — or PayPal / bank transfer where your invoice allows it. The paid amount must match the invoice to the cent.</p></div>
    <div class="step"><span class="n">4</span><h3>Delivery starts on verification</h3>
      <p>Your payment is verified on-chain (15+ TRON confirmations) and matched to your invoice reference — then the delivery clock starts per the product card.</p></div>
  </div>
  <div class="rails">Settlement rails (per invoice): <code>USDT TRC-20</code> · <code>PayPal</code> · <code>Bank transfer</code>
  &nbsp;—&nbsp; we never collect ad-hoc transfers without an invoice reference; the official receiving wallet is stated on your invoice.</div>
</section>

<main class="wrap" id="catalog">
  <div id="nores">No products match your search.</div>
  __SECTIONS__
</main>

<footer>
  <div class="wrap">
    <div class="fcols">
      <div>
        <div class="brand" style="margin-bottom:8px"><span class="dot"></span>PlayBeat Digital</div>
        Sales &amp; quotations: <a href="mailto:__SALES__">__SALES__</a><br>
        Ordering terms: <a href="#ordering">Ordering &amp; payment</a>
      </div>
      <div>
        <b style="color:var(--text)">Product families</b><br>
        __FOOT_CHIPS__
      </div>
    </div>
    <div class="fnote">All prices in USD from the PlayBeat commercial catalog (storefront list prices; white-label licences quoted per project).
    Product links follow the pattern <code>playbeat.digital/services/#SKU</code> — every product card is deep-linkable.
    Storefront generated __TODAY__.</div>
  </div>
</footer>

<div class="modal" id="modal" role="dialog" aria-modal="true">
  <div class="mback" onclick="closeModal()"></div>
  <div class="mpanel">
    <button class="mclose" type="button" onclick="closeModal()" aria-label="Close">✕</button>
    <div id="mbody"></div>
  </div>
</div>

<script>
var PRODUCTS = __PRODUCTS_JSON__;
var CANON_BASE = '__CANON_BASE__';
function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function findP(sku){for(var i=0;i<PRODUCTS.length;i++){if(PRODUCTS[i].sku===sku)return PRODUCTS[i];}return null;}
function openModal(sku){
  var p=findP(sku); if(!p)return;
  var feats=(p.feats||[]).map(function(x){return '<li>'+esc(x)+'</li>';}).join('');
  document.getElementById('mbody').innerHTML =
    '<div class="ctop"><span class="tier">'+esc(p.tier)+'</span><span class="ccat">'+esc(p.cat)+'</span></div>'
    +'<h3>'+esc(p.name)+'</h3>'
    +'<div class="msku">'+esc(p.sku)+'</div>'
    +'<div class="mprice"><strong>'+esc(p.price.big)+'</strong><span>'+esc(p.price.sub)+'</span></div>'
    +'<p class="mdesc">'+esc(p.desc)+'</p>'
    +'<div class="mgrid">'
    +'<div class="mcell"><div class="k">Delivery</div><div class="v">'+esc(p.delivery)+'</div></div>'
    +'<div class="mcell"><div class="k">Support</div><div class="v">'+esc(p.support)+'</div></div>'
    +'<div class="mcell"><div class="k">Deployment</div><div class="v">'+esc(p.deploy)+'</div></div>'
    +'<div class="mcell"><div class="k">Target industry</div><div class="v">'+esc(p.industry)+'</div></div>'
    +'<div class="mcell"><div class="k">Ideal customer</div><div class="v">'+esc(p.ideal)+'</div></div>'
    +'<div class="mcell"><div class="k">What it fixes</div><div class="v">'+esc(p.fixes)+'</div></div>'
    +'</div>'
    +'<div class="msec"><div class="k">What is included</div><ul>'+feats+'</ul></div>'
    +'<div class="msec"><div class="k">How to buy</div><div style="font-size:.9rem;color:var(--muted)">'+esc(p.buy)+'</div></div>'
    +'<div class="macts">'
    +'<button class="btn ghost" type="button" onclick="copyLink(\''+p.sku+'\')">Copy product link</button>'
    +'<button class="btn ghost" type="button" onclick="closeModal()">Back to catalog</button>'
    +'</div>'
    +'<div class="mnote">Ordering is quotation-based: you receive an invoice with a unique reference (PB-YYYYMMDD-NNN) before payment; USDT TRC-20 amounts must match the invoice to the cent; delivery starts after on-chain verification (15+ TRON confirmations).</div>';
  document.getElementById('modal').classList.add('open');
  document.body.style.overflow='hidden';
}
function closeModal(){
  document.getElementById('modal').classList.remove('open');
  document.body.style.overflow='';
}
function productUrl(sku){
  if(location.protocol==='http:'||location.protocol==='https:'){
    return location.href.split('#')[0]+'#'+sku;
  }
  return CANON_BASE+'#'+sku;
}
function copyLink(sku){
  var url=productUrl(sku);
  function done(){var b=event.target&&event.target; if(b){var t=b.textContent;b.textContent='Copied';setTimeout(function(){b.textContent=t;},1400);}}
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText(url).then(function(){done();},function(){fallback();});
  }else{fallback();}
  function fallback(){
    var ta=document.createElement('textarea');ta.value=url;document.body.appendChild(ta);
    ta.select();try{document.execCommand('copy');done();}catch(e){window.prompt('Copy this product link:',url);}
    document.body.removeChild(ta);
  }
}
function filterCards(){
  var qv=document.getElementById('q').value.trim().toLowerCase();
  var cards=document.querySelectorAll('.card');
  var shown=0;
  cards.forEach(function(c){
    var hit=!qv||c.getAttribute('data-search').indexOf(qv)!==-1;
    c.style.display=hit?'':'none';
    if(hit)shown++;
  });
  document.getElementById('nores').style.display=shown?'none':'block';
}
document.getElementById('q').addEventListener('input',filterCards);
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeModal();});
function openFromHash(){
  var h=decodeURIComponent((location.hash||'').replace(/^#/,''));
  if(h&&findP(h))openModal(h);
}
window.addEventListener('hashchange',openFromHash);
window.addEventListener('load',openFromHash);
</script>
</body>
</html>
'''

page = (PAGE
        .replace('__NAV_CHIPS__', nav_chips)
        .replace('__SECTIONS__', sections_html)
        .replace('__PRODUCTS_JSON__', products_json)
        .replace('__CANON_BASE__', CANON_BASE)
        .replace('__N_ALL__', str(len(products)))
        .replace('__N_CATS__', str(len(cats)))
        .replace('__N_WEB__', str(n_web))
        .replace('__N_WL__', str(n_wl))
        .replace('__CAT0__', slug(cats[0]))
        .replace('__SALES__', SALES_EMAIL)
        .replace('__FOOT_CHIPS__', ' · '.join(html.escape(c) for c in cats))
        .replace('__TODAY__', TODAY))

os.makedirs(OUTDIR, exist_ok=True)
with open(f'{OUTDIR}/index.html', 'w', encoding='utf-8') as f:
    f.write(page)

# ---------------------------------------------------------------- links index
with open(f'{OUTDIR}/product-links.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['sku', 'product', 'category', 'tier', 'price_display', 'delivery', 'product_link', 'quote_request_mailto_subject'])
    for p in products:
        pv = price_view(p)
        w.writerow([p['SKU'], p['Product'], p['Category'], p['Tier'], pv['display'],
                    p['Delivery'], f'{CANON_BASE}#{p["SKU"]}',
                    f'Quote request — {p["SKU"]} — {p["Product"]}'])

md = [f'# PlayBeat Digital — product links (all {len(products)} products)', '',
      f'Generated {TODAY} from `download/PlayBeat-Commercial-Catalog.xlsx` (Commercial Catalog sheet). '
      f'Every product card in `download/storefront/index.html` is deep-linkable via its SKU anchor.', '',
      f'Canonical link base: `{CANON_BASE}` — if you host the storefront at a different URL, replace the base and keep the `#SKU` anchor. '
      'Anchors also work on a local copy: `index.html#SKU`.', '',
      'Price column shows the public storefront display price (storefront list for builds; custom quote with the international licence list for white-label platforms). '
      'Internal floors and discount caps are intentionally NOT listed here.', '']
for cat in cats:
    group = [p for p in products if p['Category'] == cat]
    md.append(f'## {cat} ({len(group)})')
    md.append('')
    md.append('| SKU | Product | Price shown | Delivery | Product link |')
    md.append('| --- | --- | --- | --- | --- |')
    for p in group:
        pv = price_view(p)
        md.append(f'| {p["SKU"]} | {p["Product"]} | {pv["display"]} | {p["Delivery"]} '
                  f'| `{CANON_BASE}#{p["SKU"]}` |')
    md.append('')
with open(f'{OUTDIR}/product-links.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

readme = f'''# PlayBeat Digital storefront — build notes

Generated {TODAY} by `scripts/build_storefront_1202.py` from the Commercial Catalog sheet of
`download/PlayBeat-Commercial-Catalog.xlsx` (44 products, 11 families). No product, price or term was invented —
every value traces to that catalog.

## Files
- `index.html` — the storefront. Single self-contained file (no external assets): all 44 products, category
  navigation, live search, per-product detail dialogs, per-product deep links (`#SKU`), and a
  "Request quote" mailto on every card.
- `product-links.md` — every product link as a table (canonical base `{CANON_BASE}`).
- `product-links.csv` — machine-readable: sku, product, category, tier, price shown, delivery, product link,
  mailto subject.

## Publishing
1. Host `index.html` anywhere static (Cloudflare Pages / Vercel / Nginx). Recommended: mount it as the
   `/services` page of playbeat.digital so the canonical links in `product-links.md` resolve as-is.
2. If hosted at another URL, keep the `#SKU` anchors and update the link base in `product-links.md` / `.csv`.
3. Nothing needs to be configured server-side; ordering flows into {SALES_EMAIL}.

## Ordering flow (truth rules baked into the page)
- Quotation-based ordering only: storefront cards never collect payment directly.
- Each order is quoted and invoiced with a unique reference `PB-YYYYMMDD-NNN`, registered in
  `download/usdt-invoice-ledger.json` at the moment the invoice is issued. The storefront does NOT
  pre-allocate references.
- Payment per invoice: USDT TRC-20 (official wallet stated on the invoice, contract
  `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`), exact amount match to the cent, or PayPal / bank transfer where the
  invoice allows it (as per each product's catalog purchase instructions).
- Delivery starts only after on-chain verification: 15+ TRON confirmations matched to the invoice reference;
  explorer hash is the only proof. Official delivery go signal remains the worker's
  `POST /api/payments/usdt/verify`.

## Internal pricing guardrails (NOT published on the storefront)
- Negotiation floors (`Min acceptable USD`) and discount caps stay in the catalog / Outreach Playbook. The
  storefront and link files show public display prices only.
- White-label licences (PB-WL-*) have no storefront list price in the catalog, so they display
  "Custom quote" with the international licence list price as reference.
'''
with open(f'{OUTDIR}/README.md', 'w', encoding='utf-8') as f:
    f.write(readme)

print('BUILD OK')
print(f'  products: {len(products)}  categories: {len(cats)}')
print(f'  index.html bytes: {os.path.getsize(f"{OUTDIR}/index.html")}')
print(f'  product-links.csv rows: {len(products)} + header')
print(f'  product-links.md lines: {len(md)}')
