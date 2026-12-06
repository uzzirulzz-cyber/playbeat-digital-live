#!/usr/bin/env python3
"""Embed playbeat.live's live-TV data into playbeat.digital — 2026-12-06.

Source: 72 free-to-air HLS channels extracted from the playbeat.live SPA bundle
(scripts/livetv_from_live_1206.json).

Why: the storefront Live TV section (Section 3) embeds an iframe of
https://stream.playbeattv.buzz which currently returns HTTP 403 (Cloudflare
block) — so live TV at playbeat.digital is broken.

Fix (3 parts):
  1. Build a self-contained /live-tv page (dark PlayBeat theme, HLS player via
     vendored /assets/hls.min.js, category chips, search, channel grid).
  2. Patch pbwork/worker.final.js: add `var LIVE_TV_HTML = …` constant and a
     /live-tv route using the existing legalPageResponse pattern (pixels kept).
  3. Patch the SPA bundle: iframe src + "Open Live TV" href now point to
     /live-tv (same-origin, no 403).

Backups: *.bak-livetv-20261206 next to each patched file.
"""
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

BASE = Path('/home/z/my-project/pbwork')
SRC_JSON = Path('/home/z/my-project/scripts/livetv_from_live_1206.json')
OUT_HTML_PREVIEW = Path('/home/z/my-project/scripts/live_tv_page_preview.html')
BAK = '.bak-livetv-20261206'

KEEP_FIELDS = ('id', 'number', 'name', 'short', 'category', 'hue', 'country',
               'countryName', 'quality', 'stream', 'logo', 'description',
               'trueLive', 'premium')

TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PlayBeat Live TV · Free Live Channels</title>
<meta name="description" content="Watch 72 free live television channels on PlayBeat Digital — news, sports, movies, kids, music, documentary and more. Free-to-air HLS streams, no subscription required.">
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#020614">
<meta name="google-adsense-account" content="ca-pub-8299018145418498">
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:#020614;color:#e3e8f2;font:15px/1.6 Inter,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
a{color:#38bdf8;text-decoration:none}
.wrap{max-width:1440px;margin:0 auto;padding:0 16px}
.topbar{position:sticky;top:0;z-index:30;background:rgba(2,6,20,.92);backdrop-filter:blur(10px);border-bottom:1px solid rgba(255,255,255,.08)}
.topbar .wrap{display:flex;align-items:center;justify-content:space-between;height:60px;gap:12px}
.brand{font-weight:800;font-size:17px;color:#fff;letter-spacing:.2px}
.brand b{color:#1ea0ff}
.topbar a.store{font-size:12px;font-weight:700;color:#0b1224;background:#ffc928;border-radius:999px;padding:8px 16px}
.hero{padding:22px 0 10px}
.kicker{color:#ffc928;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;margin:0}
h1{font-size:clamp(1.7rem,4.5vw,2.4rem);font-weight:800;margin:4px 0 4px;color:#fff}
h1 b{color:#1ea0ff}
.sub{color:#c8d3ea;font-size:14px;margin:0}
.player-panel{background:#030a1f;border:1px solid rgba(255,255,255,.09);border-radius:18px;overflow:hidden;margin:16px 0 8px}
.player-head{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 16px;border-bottom:1px solid rgba(255,255,255,.08)}
.player-head .t{font-weight:700;color:#fff;font-size:15px}
.player-head .m{color:#8fa0c0;font-size:12px}
.player-head .live-dot{display:inline-flex;align-items:center;gap:6px;color:#fca5a5;font-size:11px;font-weight:800;letter-spacing:.08em}
.live-dot::before{content:"";width:8px;height:8px;border-radius:50%;background:#ef4444;animation:pulse 1.6s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
video{display:block;width:100%;height:min(60vh,560px);min-height:300px;background:#000}
.player-note{padding:10px 16px;color:#8fa0c0;font-size:12.5px;border-top:1px solid rgba(255,255,255,.06)}
.toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:14px 0 4px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{border:1px solid rgba(255,255,255,.14);background:#051239;color:#c8d3ea;border-radius:999px;padding:7px 14px;font-size:12.5px;font-weight:600;cursor:pointer}
.chip:hover{border-color:#1ea0ff;color:#fff}
.chip.on{background:#0b2a8a;border-color:#1ea0ff;color:#fff}
.count{color:#8fa0c0;font-size:12.5px;margin-left:auto}
input.search{background:#051239;border:1px solid rgba(255,255,255,.14);border-radius:999px;color:#e3e8f2;padding:9px 16px;font-size:13px;min-width:230px;outline:none}
input.search:focus{border-color:#1ea0ff}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;padding:12px 0 26px}
.card{position:relative;background:#030a1f;border:1px solid rgba(255,255,255,.09);border-radius:14px;padding:12px;cursor:pointer;display:flex;gap:12px;align-items:center;transition:transform .12s ease,border-color .12s ease}
.card:hover{transform:translateY(-2px);border-color:#1ea0ff}
.card.active{border-color:#ffc928;box-shadow:0 0 0 1px #ffc92855}
.avatar{width:52px;height:52px;border-radius:12px;flex:0 0 auto;overflow:hidden;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:18px;color:#fff}
.avatar img{width:100%;height:100%;object-fit:cover}
.card .n{font-weight:700;color:#fff;font-size:13.5px;line-height:1.3}
.card .d{color:#8fa0c0;font-size:11.5px;margin-top:2px}
.badges{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.badge{font-size:10px;font-weight:700;letter-spacing:.06em;border-radius:6px;padding:2px 7px;border:1px solid}
.b-live{color:#fca5a5;border-color:#ef444455;background:#ef44441a}
.b-cat{color:#ffd958;border-color:#ffd95844;background:#ffd9581a}
.b-q{color:#7dd3fc;border-color:#7dd3fc44;background:#7dd3fc1a}
.num{position:absolute;top:8px;right:10px;color:#5b6a8c;font-size:10.5px;font-weight:700}
.err{display:none;background:#2a0a0a;border:1px solid #ef444455;color:#fca5a5;border-radius:10px;padding:10px 14px;font-size:13px;margin:10px 0}
footer{border-top:1px solid rgba(255,255,255,.08);padding:18px 0 34px;color:#7f8dab;font-size:12.5px}
footer .wrap{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between}
</style>
</head>
<body>
<header class="topbar">
  <div class="wrap">
    <a class="brand" href="/">PlayBeat<b>Digital</b></a>
    <a class="store" href="/">Back to Store</a>
  </div>
</header>
<main class="wrap">
  <section class="hero">
    <p class="kicker">PlayBeat Digital · Live TV</p>
    <h1>Watch <b>__TOTAL__ free channels</b>, live</h1>
    <p class="sub">Free-to-air public HLS streams — news, sports, movies, kids, music and more. Channel data mirrored from PlayBeat.live.</p>
  </section>
  <div class="player-panel">
    <div class="player-head">
      <div>
        <div class="t" id="pTitle">Select a channel to start watching</div>
        <div class="m" id="pMeta">72 channels available · no sign-in required</div>
      </div>
      <div class="live-dot">LIVE</div>
    </div>
    <video id="v" controls playsinline autoplay muted></video>
    <div class="player-note" id="pNote">Tip: click a channel card below. If a stream stalls, some free feeds rotate URLs — try another channel or reload.</div>
  </div>
  <div class="err" id="err"></div>
  <div class="toolbar">
    <div class="chips" id="chips"></div>
    <input class="search" id="q" type="search" placeholder="Search channel or country…" autocomplete="off">
    <span class="count" id="count"></span>
  </div>
  <div class="grid" id="grid"></div>
</main>
<footer>
  <div class="wrap">
    <span>Playbeat Digital · <a href="/">playbeat.digital</a> · <a href="/terms">Terms</a> · <a href="/privacy">Privacy</a></span>
    <span>Free-to-air streams · data mirrored from <a href="https://playbeat.live" rel="noopener">playbeat.live</a></span>
  </div>
</footer>
<script src="/assets/hls.min.js"></script>
<script>
var CHANNELS = __CHANNELS_JSON__;
var CAT_ORDER = [];
CHANNELS.forEach(function(c){ if (CAT_ORDER.indexOf(c.category) === -1) CAT_ORDER.push(c.category); });
var state = { cat: "All", q: "", active: null, hls: null };
var v = document.getElementById("v");

function esc(s){ return String(s == null ? "" : s).replace(/[&<>"']/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]; }); }
function hueColor(h){ var x = (typeof h === "number" ? h : 210) % 360; return "hsl(" + x + ",62%,42%)"; }

function renderChips(){
  var wrap = document.getElementById("chips");
  var cats = ["All"].concat(CAT_ORDER);
  var counts = {}; CHANNELS.forEach(function(c){ counts[c.category] = (counts[c.category] || 0) + 1; });
  wrap.innerHTML = cats.map(function(c){
    var n = c === "All" ? CHANNELS.length : (counts[c] || 0);
    return '<button class="chip' + (state.cat === c ? " on" : "") + '" data-cat="' + esc(c) + '">' + esc(c) + " · " + n + "</button>";
  }).join("");
  wrap.querySelectorAll(".chip").forEach(function(b){
    b.addEventListener("click", function(){ state.cat = b.getAttribute("data-cat"); renderChips(); renderGrid(); });
  });
}

function filtered(){
  var q = state.q.trim().toLowerCase();
  return CHANNELS.filter(function(c){
    if (state.cat !== "All" && c.category !== state.cat) return false;
    if (!q) return true;
    return (c.name + " " + (c.countryName || c.country || "") + " " + c.category).toLowerCase().indexOf(q) !== -1;
  });
}

function renderGrid(){
  var list = filtered().sort(function(a, b){ return (a.number || 0) - (b.number || 0); });
  document.getElementById("count").textContent = list.length + " of " + CHANNELS.length + " channels";
  document.getElementById("grid").innerHTML = list.map(function(c){
    var init = (c.short || c.name || "?").trim().charAt(0).toUpperCase();
    var logo = c.logo ? '<img src="' + esc(c.logo) + '" alt="" loading="lazy" onerror="this.remove()">' : "";
    var badges = '<span class="badge b-live">LIVE</span>' +
      '<span class="badge b-cat">' + esc(c.category) + "</span>" +
      (c.quality ? '<span class="badge b-q">' + esc(c.quality) + "</span>" : "");
    return '<div class="card' + (state.active === c.id ? " active" : "") + '" data-id="' + esc(c.id) + '">' +
      '<div class="avatar" style="background:' + hueColor(c.hue) + '">' + logo + (logo ? "" : init) + "</div>" +
      '<div style="min-width:0"><div class="n">' + esc(c.name) + '</div><div class="d">' + esc(c.countryName || c.country || "") + "</div>" +
      '<div class="badges">' + badges + "</div></div>" +
      '<span class="num">' + esc(c.number || "") + "</span></div>";
  }).join("");
  document.getElementById("grid").querySelectorAll(".card").forEach(function(card){
    card.addEventListener("click", function(){
      var c = CHANNELS.filter(function(x){ return x.id === card.getAttribute("data-id"); })[0];
      if (c) play(c);
    });
  });
}

function showErr(msg){
  var e = document.getElementById("err");
  if (!msg) { e.style.display = "none"; return; }
  e.textContent = msg; e.style.display = "block";
}

function play(c){
  state.active = c.id;
  document.getElementById("pTitle").textContent = c.name + (c.countryName ? " · " + c.countryName : "");
  document.getElementById("pMeta").textContent = (c.quality || "HLS") + " stream · " + c.category;
  document.getElementById("pNote").textContent = "Source: " + c.stream;
  showErr("");
  renderGrid();
  if (state.hls) { state.hls.destroy(); state.hls = null; }
  v.innerHTML = "";
  var isHls = /\.m3u8(\?|$)/i.test(c.stream);
  try {
    if (isHls && window.Hls && window.Hls.isSupported()) {
      state.hls = new Hls({ maxBufferLength: 20, manifestLoadingTimeOut: 12000 });
      state.hls.loadSource(c.stream);
      state.hls.attachMedia(v);
      state.hls.on(Hls.Events.ERROR, function(evt, data){
        if (data && data.fatal) {
          showErr("This feed did not load (" + (data.details || "network error") + "). Free public streams occasionally rotate — please try another channel.");
        }
      });
    } else if (v.canPlayType("application/vnd.apple.mpegurl") || !isHls) {
      v.src = c.stream;
    } else {
      showErr("HLS playback is not supported in this browser.");
      return;
    }
    var pr = v.play();
    if (pr && pr.catch) pr.catch(function(){ /* autoplay blocked until user interacts */ });
  } catch (e) {
    showErr("Playback error: " + e.message);
  }
}

document.getElementById("q").addEventListener("input", function(e){ state.q = e.target.value; renderGrid(); });
renderChips();
renderGrid();
/* auto-start the first channel, muted (browser policy safe) */
if (CHANNELS.length) play(CHANNELS.slice().sort(function(a,b){ return (a.number||0)-(b.number||0); })[0]);
</script>
</body>
</html>
"""

def main():
    ch = json.load(open(SRC_JSON, encoding='utf-8'))
    keep = []
    for c in ch:
        d = {k: c.get(k) for k in KEEP_FIELDS if c.get(k) is not None}
        keep.append(d)
    keep.sort(key=lambda x: x.get('number') or 0)
    ch_json = json.dumps(keep, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = (TEMPLATE
            .replace('__CHANNELS_JSON__', ch_json)
            .replace('__TOTAL__', str(len(keep))))
    OUT_HTML_PREVIEW.write_text(html, encoding='utf-8')
    print('page built:', OUT_HTML_PREVIEW, f'({len(html):,} bytes)')

    # --- patch worker.final.js ---
    wf = BASE / 'worker.final.js'
    s = wf.read_text(encoding='utf-8')
    if 'var LIVE_TV_HTML' in s:
        print('worker: LIVE_TV_HTML already present — skipping const insert')
    else:
        bak = wf.with_name(wf.name + BAK)
        if not bak.exists():
            shutil.copy2(wf, bak)
        const = 'var LIVE_TV_HTML = ' + json.dumps(html) + ';\n'
        anchor = 'function legalPageResponse(html, pixelHtml) {'
        assert anchor in s, 'legalPageResponse anchor missing'
        s = s.replace(anchor, const + '\n' + anchor, 1)
        route_anchor = ('    if (path === "/terms" && method === "GET") {\n'
                        '      return legalPageResponse(TERMS_HTML, await storefrontPixelHtml(env));\n'
                        '    }\n')
        assert route_anchor in s, '/terms route anchor missing'
        route_add = route_anchor + ('    if (path === "/live-tv" && method === "GET") {\n'
                                    '      return legalPageResponse(LIVE_TV_HTML, await storefrontPixelHtml(env));\n'
                                    '    }\n')
        s = s.replace(route_anchor, route_add, 1)
        wf.write_text(s, encoding='utf-8')
        print('worker: const + /live-tv route inserted (backup', bak.name + ')')

    # --- patch SPA bundle iframe/button URLs ---
    bf = BASE / 'dist/assets/index-CB80RdSZ.js'
    b = bf.read_text(encoding='utf-8')
    n = b.count('https://stream.playbeattv.buzz')
    if n == 0:
        print('bundle: no stream.playbeattv.buzz references — nothing to patch')
    else:
        bak = bf.with_name(bf.name + BAK)
        if not bak.exists():
            shutil.copy2(bf, bak)
        b = b.replace('https://stream.playbeattv.buzz', '/live-tv')
        bf.write_text(b, encoding='utf-8')
        print(f'bundle: {n} x stream.playbeattv.buzz -> /live-tv (backup {bak.name})')

    print('\nverification:')
    s = (BASE / 'worker.final.js').read_text(encoding='utf-8')
    print('  worker LIVE_TV_HTML:', s.count('var LIVE_TV_HTML'),
          '| /live-tv route:', s.count('path === "/live-tv"'))
    b = (BASE / 'dist/assets/index-CB80RdSZ.js').read_text(encoding='utf-8')
    print('  bundle /live-tv refs:', b.count('"/live-tv"'),
          '| stale stream refs:', b.count('https://stream.playbeattv.buzz'))
    print('  dist/assets/hls.min.js:', (BASE / 'dist/assets/hls.min.js').stat().st_size, 'bytes')

if __name__ == '__main__':
    main()
