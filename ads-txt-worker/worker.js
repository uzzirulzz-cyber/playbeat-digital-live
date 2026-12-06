// ads-txt worker v2 — 2026-12-06
// Serves /ads.txt for playbeat.digital (zone route). Currently shadowed by the
// playbeat-digital custom domain, but kept correct as a safety net.
// Content mirrors the storefront worker logic: KV pb:adsense:config:v1 ->
// publisherId (+ adsTxtExtra lines), env.ADSENSE_PUBLISHER_ID fallback, then
// the owner publisher default (pub-8299018145418498, set 2026-12-06).
const DEFAULT_PUB_DIGITS = "8299018145418498";
const CERT_AUTHORITY_ID = "f08c47fec0942fa0";
const CONFIG_KEY = "pb:adsense:config:v1";
const CACHE_MS = 10 * 60 * 1000;

let cache = null;

function digitsOnly(v) {
  const d = String(v || "").replace(/[^0-9]/g, "");
  return d;
}

async function getConfig(env) {
  if (cache && Date.now() - cache.at < CACHE_MS) return cache.value;
  let cfg = {};
  try {
    const raw = await env.PLAYBEAT_KV.get(CONFIG_KEY);
    if (raw) cfg = JSON.parse(raw);
  } catch {
    cfg = {};
  }
  cache = { value: cfg, at: Date.now() };
  return cfg;
}

function adsTxt(cfg, env) {
  const pub =
    digitsOnly(cfg && cfg.publisherId) ||
    digitsOnly(env && env.ADSENSE_PUBLISHER_ID) ||
    DEFAULT_PUB_DIGITS;
  const lines = [`google.com, pub-${pub}, DIRECT, ${CERT_AUTHORITY_ID}`];
  const extra = String((cfg && cfg.adsTxtExtra) || "").split("\n");
  for (const line of extra) {
    const t = line.trim();
    if (t) lines.push(t);
  }
  return lines.join("\n") + "\n";
}

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === "/ads.txt") {
      const cfg = await getConfig(env);
      return new Response(adsTxt(cfg, env), {
        headers: {
          "content-type": "text/plain; charset=utf-8",
          "cache-control": "public, max-age=300",
        },
      });
    }
    return new Response("Not found", { status: 404 });
  },
};
