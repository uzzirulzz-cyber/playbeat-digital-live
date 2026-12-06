#!/usr/bin/env python3
"""Build PlayBeat homepage redesign from owner-provided HTML design.
- Extract embedded base64 art -> dist/home-*.jpg
- Wire all links to real store routes; products come from /api/storefront/catalog
- Patch SPA bundle: digital-store section now lives at /store
- Patch worker.final.js: serve new homepage at "/" (non-admin host), keep everything else
Idempotent: safe to re-run.
"""
import json, re, os, hashlib

ROOT = "/home/z/my-project"
UPLOAD = f"{ROOT}/upload/Pasted Content_1795666146162.txt"
DIST = f"{ROOT}/pbwork/dist"
WORKER = f"{ROOT}/pbwork/worker.final.js"
BUNDLE = f"{DIST}/assets/index-CB80RdSZ.js"
HOME_OUT = f"{ROOT}/pbwork/home-page.html"

html = open(UPLOAD, encoding="utf-8").read()

# ---------- 1) extract base64 images (in order) ----------
matches = list(re.finditer(r'data:image/(jpeg|png|webp);base64,([A-Za-z0-9+/=]+)', html))
print(f"data URIs found: {len(matches)}")

def save(idx, name):
    ext, b64 = matches[idx].group(1), matches[idx].group(2)
    raw = __import__("base64").b64decode(b64)
    path = f"{DIST}/home-{name}.{ 'png' if ext=='png' else 'jpg' }"
    with open(path, "wb") as f:
        f.write(raw)
    print(f"  saved {path} ({len(raw):,} bytes)")
    return f"/home-{name}." + ("png" if ext == "png" else "jpg")

# order: 0=soc strip (CSS), 1=hlogo header, 2=logoimg hero brand, 3=premimg, 4=devimg, 5=flogo, 6..=product art (dropped)
soc_uri  = "data:image/" + matches[0].group(1) + ";base64," + matches[0].group(2)
import base64 as _b64
with open(f"{DIST}/home-social.jpg", "wb") as f:
    f.write(_b64.b64decode(matches[0].group(2)))
print(f"  saved {DIST}/home-social.jpg")
img = {}
img["hlogo"]   = save(1, "logo-head")
img["logoimg"] = save(2, "logo-brand")
img["premimg"] = save(3, "premium")
img["devimg"]  = save(4, "devices")
img["flogo"]   = save(5, "logo-footer")
h = lambda p: hashlib.md5(open(f"{DIST}{p}", "rb").read()).hexdigest()
same_logo = h(img["hlogo"]) == h(img["flogo"])
print("header/footer logos identical:", same_logo)

# ---------- 2) transform markup ----------
out = html
# 2a. replace the 5 markup images with file paths (only first 6 occurrences: skip soc CSS + product imgs handled below)
pairs = [
    (matches[1].group(0), img["hlogo"]),
    (matches[2].group(0), img["logoimg"]),
    (matches[3].group(0), img["premimg"]),
    (matches[4].group(0), img["devimg"]),
    (matches[5].group(0), img["flogo"]),
]
for uri, path in pairs:
    assert out.count(uri) == 1, f"uri not unique: {uri[:40]}"
    out = out.replace(uri, path)
# product art URIs (6..) are inside the script block which we replace wholesale later — neutralize now to keep file small
for m in matches[6:]:
    out = out.replace(m.group(0), "data:image/gif;base64,R0lGODlhAQABAAAAACw=")
# 2b. soc CSS background
assert soc_uri in out
out = out.replace(soc_uri, "/home-social.jpg")

# 2c. head meta
out = out.replace(
    "<title>Playbeat Digital – Your World of Digital Possibilities</title>",
    """<title>Playbeat Digital – Your World of Digital Possibilities</title>
<meta name="description" content="Playbeat Digital — movies, streaming, software, games and gadgets, all in one place. Genuine products, instant delivery, best rates.">
<meta property="og:title" content="Playbeat Digital – Your World of Digital Possibilities">
<meta property="og:description" content="Genuine digital products with instant delivery — streaming, software, games, gift cards and more.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://www.playbeat.digital/">
<meta name="theme-color" content="#030a1f">
<link rel="canonical" href="https://www.playbeat.digital/">""",
)

# 2d. header + footer logo links
out = out.replace('<a class="logo" href="#" aria-label="Playbeat Digital"><img class="hlogo"', '<a class="logo" href="/" aria-label="Playbeat Digital"><img class="hlogo"')
out = out.replace('<a class="logo" href="#" aria-label="Playbeat Digital"><img class="flogo"', '<a class="logo" href="/" aria-label="Playbeat Digital"><img class="flogo"')
# 2e. nav Home
out = out.replace('<nav><a href="#">Home</a>', '<nav><a href="/">Home</a>')
# 2f. account + cart icons
out = out.replace('<a href="#" aria-label="Account">', '<a href="/account" aria-label="Account">')
out = out.replace('<a class="cart" href="#" aria-label="Cart">', '<a class="cart" href="/store" aria-label="Cart">')

# 2g. category tiles -> real destinations (icons kept, two labels aligned to real catalog)
old_cats = """<nav class="cats" id="cats" aria-label="Categories" style="margin-left:0">
  <a href="#"><svg class="ico"><use href="#i-play"/></svg>Streaming<br>Products</a>
  <a href="#"><svg class="ico"><use href="#i-chip"/></svg>AI Tools</a>
  <a href="#"><svg class="ico"><use href="#i-lap"/></svg>Software</a>
  <a href="#"><svg class="ico"><use href="#i-pad"/></svg>Games &amp; Credits</a>
  <a href="#"><svg class="ico"><use href="#i-dev"/></svg>Gadgets &amp; Devices</a>
  <a href="#"><svg class="ico"><use href="#i-shield"/></svg>Security &amp; VPN</a>
  <a href="#"><svg class="ico"><use href="#i-rocket"/></svg>Productivity</a>
  <a href="#"><svg class="ico"><use href="#i-grid"/></svg>All Products</a>
</nav>"""
new_cats = """<nav class="cats" id="cats" aria-label="Categories" style="margin-left:0">
  <a href="/live-tv"><svg class="ico"><use href="#i-play"/></svg>Streaming<br>Products</a>
  <a href="/ai"><svg class="ico"><use href="#i-chip"/></svg>AI Tools</a>
  <a href="/store"><svg class="ico"><use href="#i-lap"/></svg>Software</a>
  <a href="/store"><svg class="ico"><use href="#i-pad"/></svg>Games &amp; Credits</a>
  <a href="/store"><svg class="ico"><use href="#i-tag"/></svg>Gift Cards</a>
  <a href="/store"><svg class="ico"><use href="#i-shield"/></svg>Security &amp; VPN</a>
  <a href="/services"><svg class="ico"><use href="#i-rocket"/></svg>Business<br>Services</a>
  <a href="/store"><svg class="ico"><use href="#i-grid"/></svg>All Products</a>
</nav>"""
assert old_cats in out
out = out.replace(old_cats, new_cats)

# 2h. view-all + CTA links
out = out.replace('<a href="#">View All Products →</a>', '<a href="/store">View All Products →</a>')
out = out.replace(
    'endless possibilities.</p></div>\n  <a class="btn gold" href="#picks">Get Started Now →</a>',
    'endless possibilities.</p></div>\n  <a class="btn gold" href="/store">Get Started Now →</a>',
)

# 2i. footer help links
out = out.replace(
    '<li><a href="#">FAQs</a></li><li><a href="#">Terms &amp; Conditions</a></li><li><a href="#">Privacy Policy</a></li><li><a href="#">Refund Policy</a></li><li><a href="#">Shipping Policy</a></li>',
    '<li><a href="/terms">FAQs</a></li><li><a href="/terms">Terms &amp; Conditions</a></li><li><a href="/privacy">Privacy Policy</a></li><li><a href="/terms">Refund Policy</a></li><li><a href="/terms">Shipping Policy</a></li>',
)

# 2j. replace script block with real catalog-driven script
script_start = out.find("<script>\n// Swap this array")
script_end = out.find("</script>", script_start) + len("</script>")
assert script_start > 0 and script_end > script_start
NEW_SCRIPT = """<script>
(function(){
var grid=document.getElementById('grid'),count=document.getElementById('count');var n=0;
var CATALOG=[],TVPLANS=[];
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c];});}
function card(p){
 var sku=p.sku||p.publicCode||p.id||'';
 var c=p.c||'#2f7bff';
 var art=(p.img||p.imageUrl)?'<img src="'+esc(p.img||p.imageUrl)+'" alt="'+esc(p.name)+'" loading="lazy">':'<div class="mark" style="background:linear-gradient(160deg,'+c+',#0b1535)">'+esc((p.m||(p.name||'?').charAt(0)))+'</div>';
 var price=(p.priceUsd!=null&&p.priceUsd!=='')?('$ '+Number(p.priceUsd).toFixed(2)):'';
 var orig=(p.originalPriceUsd&&p.priceUsd&&Number(p.originalPriceUsd)>Number(p.priceUsd))?('<s style="color:#8fa0c0;font-weight:400;margin-right:6px">$ '+Number(p.originalPriceUsd).toFixed(2)+'</s>'):'';
 return '<article class="pick" style="--ac:'+c+'66"><div class="art">'+art+'</div><h3>'+esc(p.name)+'</h3><p>'+esc(p.tag||p.category||'')+'</p><div class="price">'+orig+price+'</div><a class="btn gold" href="/product/'+encodeURIComponent(sku)+'"><svg class="ico" style="width:14px;height:14px"><use href="#i-cart"/></svg>Buy Now</a></article>';
}
function tvItem(){var t=(TVPLANS||[]).find(function(x){return x.featured;})||TVPLANS[0];if(!t)return null;
 return {name:t.name,tag:'Live TV \u00b7 '+t.channelsCount,priceUsd:t.priceUsd,originalPriceUsd:t.originalPriceUsd,img:null,c:'#7a35ff',m:'TV',sku:t.sku||t.id};}
function defaults(){var seen={},out=[];function add(p){if(!p)return;var k=p.sku||p.publicCode||p.id||p.name;if(seen[k])return;seen[k]=1;out.push(p);}
 add(tvItem());
 CATALOG.filter(function(p){return p.featured;}).slice(0,4).forEach(add);
 CATALOG.filter(function(p){return p.category==='Gift Cards';}).sort(function(a,b){return (b.discountPercent||0)-(a.discountPercent||0);}).slice(0,4).forEach(add);
 CATALOG.filter(function(p){return p.category==='Console Subscriptions';}).slice(0,2).forEach(add);
 return out.slice(0,7);}
function render(list){grid.innerHTML=list.map(card).join('');}
function loading(msg){grid.innerHTML='<p style="color:#9fb2d9;font-size:13px;grid-column:1/-1">'+esc(msg)+'</p>';}
loading('Loading catalog\u2026');
fetch('/api/storefront/catalog').then(function(r){return r.ok?r.json():null;}).then(function(j){
 if(j){CATALOG=(j.section1DigitalProducts||[]).filter(function(p){return p&&p.name&&p.published!==false;});TVPLANS=j.section3LiveTvPlans||[];}
 render(defaults().length?defaults():[]);
 if(!CATALOG.length)loading('Catalog is warming up \u2014 open the full store for the complete catalog.');
}).catch(function(){loading('Could not load the catalog \u2014 open the full store.');});
grid.addEventListener('click',function(e){if(e.target.closest('a.btn')){count.textContent=++n;}});
document.getElementById('q').addEventListener('input',function(e){
 var v=e.target.value.toLowerCase().trim();
 if(!v){render(defaults());return;}
 var hits=CATALOG.filter(function(p){return((p.name||'')+' '+(p.category||'')+' '+(p.platform||'')).toLowerCase().indexOf(v)>=0;}).slice(0,12);
 if(hits.length)render(hits);else grid.innerHTML='<p style="color:#9fb2d9;font-size:13px;grid-column:1/-1">No matches here \u2014 browse the full store for 6,500+ SKUs.</p>';
});
})();
</script>"""
out = out[:script_start] + NEW_SCRIPT + out[script_end:]

open(HOME_OUT, "w", encoding="utf-8").write(out)
print(f"homepage written: {HOME_OUT} ({len(out):,} chars; base64-free: {'data:image/jpeg;base64' not in out})")

# ---------- 3) patch SPA bundle: digital-store default path / -> /store ----------
bundle = open(BUNDLE, encoding="utf-8").read()
OLD = "case`admin`:return`/admin`;default:return`/`"
NEW = "case`admin`:return`/admin`;default:return`/store`"
if OLD in bundle:
    bundle = bundle.replace(OLD, NEW)
    open(BUNDLE, "w", encoding="utf-8").write(bundle)
    print("SPA bundle patched: fE default -> /store")
elif NEW in bundle:
    print("SPA bundle already patched")
else:
    raise SystemExit("bundle patch anchor NOT FOUND — abort")
# also map /store in uE() for popstate safety (currently default branch already yields digital-store)
assert bundle.count("default:return`/store`") == 1

# ---------- 4) patch worker.final.js ----------
w = open(WORKER, encoding="utf-8").read()
changed = False
home_js_new = json.dumps(open(HOME_OUT, encoding="utf-8").read())
if "var HOME_PAGE_HTML" not in w:
    anchor = "var worker_src_default = {"
    assert anchor in w
    w = w.replace(anchor, "var HOME_PAGE_HTML = " + home_js_new + ";\n\n" + anchor, 1)
    changed = True
    print("worker: HOME_PAGE_HTML inserted")
else:
    w = re.sub(r'var HOME_PAGE_HTML = ".*?";(\n\nvar worker_src_default)', lambda m: 'var HOME_PAGE_HTML = ' + home_js_new + ";" + m.group(1), w, count=1, flags=re.S)
    changed = True
    print("worker: HOME_PAGE_HTML refreshed")
if "function homePageResponse" not in w:
    helper = '''async function homePageResponse(env) {
  let html = HOME_PAGE_HTML;
  try {
    const pixelHtml = await storefrontPixelHtml(env, html);
    if (pixelHtml && html.includes("</head>")) {
      html = html.replace("</head>", pixelHtml + "\\n</head>");
    }
  } catch {
  }
  if (html.includes("</body>")) {
    html = html.replace("</body>", SIGNIN_CHIP_HTML + "\\n</body>");
  }
  return new Response(html, {
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=300" }
  });
}
__name(homePageResponse, "homePageResponse");
'''
    anchor2 = '__name(storefrontPixelHtml, "storefrontPixelHtml");\n'
    assert anchor2 in w
    w = w.replace(anchor2, anchor2 + helper, 1)
    changed = True
    print("worker: homePageResponse inserted")
ROUTE_ANCHOR = 'if (path === "/" && method === "GET" && url.hostname !== "admin.playbeat.digital") {'
if ROUTE_ANCHOR not in w:
    ROUTE = '''    ''' + ROUTE_ANCHOR + '''
      return homePageResponse(env);
    }
'''
    anchor3 = "    if (!path.startsWith(\"/api/\")) {"
    assert anchor3 in w
    w = w.replace(anchor3, ROUTE + anchor3, 1)
    changed = True
    print("worker: / route inserted")
if changed:
    open(WORKER, "w", encoding="utf-8").write(w)
    print(f"worker.final.js saved ({len(w):,} chars)")

# ---------- 5) sanity ----------
final = open(WORKER, encoding="utf-8").read()
for token in ["var HOME_PAGE_HTML", "function homePageResponse", 'path === "/" && method === "GET"']:
    assert token in final, token
b = open(BUNDLE, encoding="utf-8").read()
print("bundle check /store:", "default:return`/store`" in b)
print("ALL BUILD STEPS COMPLETE")
