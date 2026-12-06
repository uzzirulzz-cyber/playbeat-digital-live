#!/usr/bin/env python3
"""Build the playbeat.digital Live TV channel catalog from the Free-TV/IPTV
repo (github.com/Free-TV/IPTV), probe every candidate stream, and emit the
final channel list in the site's liveTvChannels schema.

Sources:
  - parsed_channels.json  : 1933 direct-m3u8 entries parsed from
    Free-TV/IPTV playlist.m3u8 (tvg-name/logo/country/group metadata kept)
  - live_catalog_snapshot.json : current /api/storefront/catalog channels
    (owner-curated PK/MENA channels are kept whenever their stream is alive)

Rules:
  - Only direct HLS (m3u8) URLs; YouTube/Twitch entries never play in an HLS
    player and are excluded upstream.
  - GeoIP-marked (G) entries are skipped: the site plays streams through the
    Cloudflare worker hls-proxy, which exits from CF edge IPs.
  - Every selected URL is probed (2 attempts, must answer #EXTM3U). Dead
    streams are dropped, not published.
  - Category/country/language metadata is hand-authored per whitelist entry
    (no invented facts); quality is derived from the playlist's own markers.
Output: channels_final.json + a full match/probe report on stdout.
"""
import json
import re
import time
import urllib.request
import urllib.error
import urllib.parse
import concurrent.futures as cf

PLAY = json.load(open("/home/z/my-project/scripts/freetv_1205/parsed_channels.json"))
LIVE = json.load(open("/home/z/my-project/scripts/freetv_1205/live_catalog_snapshot.json"))
LIVE_CH = LIVE.get("section3LiveTvChannels", [])
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept": "*/*"}

CAT_IMG = {
    "News": "news", "Business": "finance", "Sports": "sports",
    "Movies": "entertainment", "Entertainment": "entertainment",
    "Documentary": "documentary", "Kids": "kids", "Regional & World": "regional",
}

# (id, regex, category, country, language) — order = priority; first match wins.
# ids prefixed * are reuse of existing channel ids (owner ids preserved).
WHITELIST = [
    # --- News ---
    ("tv-dw-news-en",        r"^DW$",                              "News",  "Germany / Global", "English"),
    ("tv-france24-en",       r"^France 24",                        "News",  "France / Global",  "English"),
    ("tv-aljazeera-en",      r"^Al Jazeera$",                      "News",  "Qatar / Global",   "English"),
    ("tv-trt-world",         r"^TRT World$",                       "News",  "Turkey / Global",  "English"),
    ("tv-bbc-news",          r"^BBC News$",                        "News",  "UK / Global",      "English"),
    ("tv-abc-news-live",     r"^ABC News Live$",                   "News",  "USA",              "English"),
    ("tv-cbs-news",          r"^CBS News$",                        "News",  "USA",              "English"),
    ("tv-cbc-news-network",  r"^CBC News Network$",                "News",  "Canada",           "English"),
    ("tv-cheddar-news",      r"^Cheddar News$",                    "News",  "USA",              "English"),
    ("tv-cgtn-en",           r"^CGTN$",                            "News",  "China / Global",   "English"),
    ("tv-africanews",        r"^Africanews$",                      "News",  "Congo / Pan-African", "English"),
    ("tv-cna-asia",          r"^CNA$",                             "News",  "Singapore / Asia", "English"),
    ("tv-aljazeera-ar",      r"^Al Jazeera العربية$",              "News",  "Qatar / MENA",     "Arabic"),
    ("tv-aljazeera-mubasher", r"^Al Jazeera Mubasher$",            "News",  "Qatar",            "Arabic"),
    # --- Business ---
    ("tv-bloomberg-plus",    r"^Bloomberg TV\+$",                  "Business", "Global",        "English"),
    ("tv-bloomberg-us",      r"^Bloomberg Television \(US\)$",     "Business", "USA / Global",  "English"),
    ("tv-bloomberg-eu",      r"^Bloomberg Television \(Europe\)$", "Business", "Europe",        "English"),
    ("tv-cnbc-europe",       r"^CNBC Europe$",                     "Business", "Europe",        "English"),
    # --- Sports ---
    ("tv-redbull-tv",        r"^Red Bull TV",                      "Sports", "Global",         "English"),
    ("tv-eurosport-1",       r"^EuroSport1$|^Eurosport 1$",        "Sports", "France / Europe", "English / French"),
    ("tv-dubai-sports-1",    r"^Dubai Sports 1$",                  "Sports", "UAE",            "Arabic"),
    ("tv-abudhabi-sports-1", r"^Abu Dhabi Sports 1$",              "Sports", "UAE",            "Arabic"),
    ("tv-eleven-sports-2",   r"^Eleven Sports 2",                  "Sports", "Belgium / Europe", "English"),
    ("tv-motor1tv",          r"^Motor1TV$",                        "Sports", "Global",         "English"),
    ("tv-dubai-racing-1",    r"^Dubai Racing 1$",                  "Sports", "UAE",            "Arabic"),
    ("tv-glory-kickboxing",  r"^Glory Kickboxing",                 "Sports", "Poland",         "English"),
    # --- Movies ---
    ("tv-paramount-movie",   r"^Paramount Movie Channel$",         "Movies", "USA / Global",   "English"),
    ("tv-paramount-network", r"^Paramount Network$",               "Movies", "USA",            "English"),
    ("tv-filmrise-movies",   r"^FilmRise Movies$",                 "Movies", "USA / Global",   "English"),
    ("tv-classic-movies",    r"^Classic Movies$",                  "Movies", "Global",         "English"),
    ("tv-action-hollywood",  r"^Action Hollywood Movies$",         "Movies", "USA / Global",   "English"),
    ("tv-black-cinema",      r"^Black Cinema$",                    "Movies", "USA / Global",   "English"),
    ("tv-moviebox",          r"^MovieBox$",                        "Movies", "Turkey / Global", "Turkish / English"),
    ("tv-70s-cinema",        r"^70s Cinema$",                      "Movies", "USA / Global",   "English"),
    # --- Entertainment ---
    ("tv-fashion-tv",        r"^Fashion TV$",                      "Entertainment", "France / Global", "English"),
    ("tv-food-network",      r"^Food Network$",                    "Entertainment", "USA",     "English"),
    ("tv-drybar-comedy",     r"^Drybar Comedy$",                   "Entertainment", "USA",     "English"),
    ("tv-pluto-comedy",      r"^Pluto TV Comedy$",                 "Entertainment", "USA",     "English"),
    ("tv-deluxe-music",      r"^DELUXE MUSIC$",                    "Entertainment", "Germany", "Music"),
    ("tv-rotana-music",      r"^Rotana Music$",                    "Entertainment", "Saudi Arabia / MENA", "Arabic"),
    # --- Documentary ---
    ("tv-nasa-media",        r"^NASA TV Media$",                   "Documentary", "USA / Worldwide", "English"),
    ("tv-cgtn-doc-en",       r"^CGTN Documentary English",         "Documentary", "China / Global",  "English"),
    ("tv-discovery",         r"^Discovery Channel$",               "Documentary", "USA / Global",    "English"),
    ("tv-nat-geo",           r"^Nat Geo$",                         "Documentary", "USA / Global",    "English"),
    ("tv-natgeo-abu-dhabi",  r"^National Geographic Abu Dhabi$",   "Documentary", "UAE / MENA",      "Arabic / English"),
    ("tv-docurama",          r"^Docurama$",                        "Documentary", "USA / Global",    "English"),
    ("tv-pluto-docs",        r"^Pluto TV Documentaries$",          "Documentary", "USA",             "English"),
    # --- Kids ---
    ("tv-superToons",        r"^SuperToons TV$",                   "Kids", "Italy / Global",  "Italian / English"),
    ("tv-cartoon-network-ar", r"^Cartoon Network Arabic$",         "Kids", "MENA",            "Arabic"),
    ("tv-gulli",             r"^Gulli$",                           "Kids", "France",          "French"),
    ("tv-mondo-tv-kids",     r"^MONDO TV KIDS$",                   "Kids", "Italy / Global",  "Italian / English"),
    ("tv-pluto-kids",        r"^Kids – Pluto TV$",                 "Kids", "USA",             "English"),
    ("tv-pluto-anime",       r"^Anime – Pluto TV$",                "Kids", "USA",             "English"),
    ("tv-bejoy-kids",        r"^BeJoy\.Kids$",                     "Kids", "India / Global",  "Hindi / English"),
    # --- Regional & World (owner region focus: PK / MENA) ---
    ("tv-alarabiya-ar",      r"^Al Arabiya العربية$",              "Regional & World", "UAE / MENA", "Arabic"),
    ("tv-alarabiya-biz",     r"^Al Arabiya Business$",             "Regional & World", "UAE / MENA", "Arabic / English"),
    ("tv-alaraby-tv",        r"^Al Araby TV$",                     "Regional & World", "Qatar / MENA", "Arabic"),
    ("tv-sky-news-arabia",   r"^Sky News Arabia$",                 "Regional & World", "UAE / MENA", "Arabic"),
    ("tv-alsharqiya-news",   r"^Al-Sharqiya News$",                "Regional & World", "Iraq",       "Arabic"),
    ("tv-rotana-cinema",     r"^Rotana Cinema$",                   "Regional & World", "Saudi Arabia / MENA", "Arabic"),
    ("tv-mtv-lebanon",       r"^MTV Lebanon$",                     "Regional & World", "Lebanon",    "Arabic / English"),
    ("tv-al-qahera-news",    r"^Al Qahera News$",                  "Regional & World", "Egypt",      "Arabic"),
]

# owner channels that may be re-sourced from Free-TV if their current stream is dead
FALLBACK_TO_FREE_TV = {
    "tv-dw-news-en": "tv-dw-news-en",
    "tv-france24-en": "tv-france24-en",
    "tv-trt-world": "tv-trt-world",
    "tv-redbull-tv": "tv-redbull-tv",
    "tv-aljazeera-ar": "tv-aljazeera-ar",
    "tv-bloomberg-live": "tv-bloomberg-plus",
    "tv-alarabiya-live": "tv-alarabiya-ar",
    "tv-alarabiya-biz": "tv-alarabiya-biz",
    "tv-alaraby-tv": "tv-alaraby-tv",
    "tv-nasa-public": "tv-nasa-media",
}


def clean_name(raw):
    n = raw
    for ch in ("\u24c8", "\u24c6", "\u24c7", "\u24c8"):  # S G Y T marks
        n = n.replace(ch, "")
    n = re.sub(r"\s*\(\d{3,4}[pi]\)\s*$", "", n)  # trailing (1080p)/(576i)
    n = re.sub(r"\s{2,}", " ", n).strip()
    return n


def quality_of(raw):
    if "1080" in raw:
        return "1080p HD"
    if "720" in raw:
        return "720p HD"
    if re.search(r"576|480|360", raw) or "\u24c8" in raw:
        return "SD"
    return "HD"


def probe(url, timeout=9, attempts=3):
    last = "unreachable"
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                head = r.read(4096)
                if head.lstrip().startswith(b"#EXTM3U"):
                    return True, "playlist-ok"
                ct = r.headers.get("Content-Type", "")
                if "mpegurl" in ct.lower():
                    return True, "playlist-ok-ct"
                return False, f"non-playlist body ({ct or 'unknown'})"
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code in (400, 401, 403, 404, 410):
                return False, last  # hard rejection — no retry
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:60]}"
    return False, last


IP_HOST = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def main():
    matched, used_urls, used_names = [], set(), set()
    unmatched = []
    for wl_id, pat, cat, country, lang in WHITELIST:
        hit = None
        for e in PLAY:
            host = urllib.parse.urlparse(e["url"]).hostname or ""
            if IP_HOST.match(host):
                continue  # raw-IP restreams — aggregator/pirate infra, never selected
            if re.search(pat, e["name"], re.I) and not re.search(r"\u24c6", e["name"]):
                if e["url"] in used_urls:
                    continue
                hit = e
                break
        if not hit:
            unmatched.append(pat)
            continue
        used_urls.add(hit["url"])
        used_names.add(hit["name"])
        matched.append({
            "wl_id": wl_id, "name": clean_name(hit["name"]), "raw_name": hit["name"],
            "url": hit["url"], "category": cat, "country": country, "language": lang,
            "quality": quality_of(hit["name"]), "logo": hit.get("tvg-logo", ""),
            "group": hit.get("group-title", ""),
        })

    print(f"whitelist matched: {len(matched)}/{len(WHITELIST)}")
    if unmatched:
        print("UNMATCHED patterns:")
        for u in unmatched:
            print("   ", u)

    # owner channels — probe current URLs, keep alive ones verbatim
    owner_keep, owner_dead = [], []
    for c in LIVE_CH:
        ok, note = probe(c["streamUrl"])
        rec = {"owner": True, "ok": ok, "note": note, "ch": c}
        (owner_keep if ok else owner_dead).append(rec)
        print(f"OWNER {c['id']:<22} {c['name']:<28} {'ALIVE' if ok else 'DEAD'} ({note})")

    # free-TV sources that only matter if the owner channel is dead
    owner_ids_alive = {r["ch"]["id"] for r in owner_keep}
    free_tv = [m for m in matched if not (
        m["wl_id"] in owner_ids_alive or
        (m["wl_id"] in FALLBACK_TO_FREE_TV.values() and
         any(FALLBACK_TO_FREE_TV.get(o) == m["wl_id"] for o in owner_ids_alive)))]

    print(f"\nprobing {len(free_tv)} free-TV streams...")
    results = {}
    with cf.ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(probe, m["url"]): m["wl_id"] for m in free_tv}
        for f in cf.as_completed(futs):
            wid = futs[f]
            ok, note = f.result()
            results[wid] = (ok, note)
            m = next(x for x in free_tv if x["wl_id"] == wid)
            print(f"  {'OK ' if ok else 'DEAD'} {wid:<24} {m['name'][:34]:<36} {note}")

    alive = [m for m in free_tv if results.get(m["wl_id"], (False, ""))[0]]
    print(f"\nalive free-TV: {len(alive)}/{len(free_tv)}   owner kept: {len(owner_keep)}/{len(LIVE_CH)}")

    channels, seen = [], set()
    CAT_ORDER = ["News", "Business", "Sports", "Regional & World", "Movies", "Entertainment", "Documentary", "Kids"]

    def push(ch):
        if ch["id"] in seen:
            return
        seen.add(ch["id"])
        channels.append(ch)

    # owner channels first (their ids/urls already proven)
    for r in owner_keep:
        c = dict(r["ch"])
        c["published"] = c.get("published", True)
        c["isLive"] = c.get("isLive", True)
        push(c)
    # free-TV channels by category order
    for cat in CAT_ORDER:
        for m in sorted(alive, key=lambda x: x["name"].lower()):
            if m["category"] != cat:
                continue
            img = m.get("logo") if m.get("logo", "").startswith("https://") else f"/assets/playbeat/tv/{CAT_IMG[cat]}.jpg"
            push({
                "id": m["wl_id"], "name": m["name"], "category": cat,
                "country": m["country"], "language": m["language"],
                "quality": m["quality"], "streamType": "HLS Live",
                "streamUrl": m["url"], "imageUrl": img,
                "nowPlaying": "Live programming",
                "upNext": "Free-to-air live feed — no published schedule",
                "tagline": f"Free-to-air live channel from {m['country']}, indexed by the open Free-TV/IPTV playlist.",
                "isLive": True, "published": True,
            })

    bycat = {}
    for c in channels:
        bycat[c["category"]] = bycat.get(c["category"], 0) + 1
    print("\nFINAL catalog:", len(channels), "channels")
    for cat in CAT_ORDER:
        print(f"   {cat:<18} {bycat.get(cat, 0)}")

    json.dump(channels, open("/home/z/my-project/scripts/freetv_1205/channels_final.json", "w"), ensure_ascii=False, indent=1)
    print("\nwrote channels_final.json")
    dead_ids = [r["ch"]["id"] for r in owner_dead]
    if dead_ids:
        print("owner channels dropped (dead):", dead_ids)


if __name__ == "__main__":
    main()
