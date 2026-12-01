import base64
import json
import os
import re
import urllib.parse
import urllib.request
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAMES_FILE = os.path.join(BASE_DIR, "games.json")

STEAM_APP_IDS = {
    "left-4-dead-2": 550,
    "gta-v": 271590,
    "the-forest": 242760,
    "counter-strike-2": 730,
    "cyberpunk-2077": 1091500,
    "witcher-3": 292030,
    "red-dead-redemption-2": 1174180,
    "god-of-war-2018": 1593500,
    "far-cry-3": 220240,
    "dying-light": 239140,
    "metro-exodus": 412020,
    "rust": 252490,
    "elden-ring": 1245620,
    "resident-evil-4": 2050650,
    "phasmophobia": 739630,
    "lethal-company": 1966720,
    "terraria": 105600,
    "skyrim": 489830,
    "outlast": 238320,
    "subnautica": 264710,
    "days-gone": 1259420,
    "ready-or-not": 1144200
}

TAG_SEARCH_TERMS = {
    "multiplayer": ["multiplayer", "online pvp", "mmo"],
    "co-op": ["co-op", "cooperative"],
    "3d": ["3d action", "3d adventure"],
    "open-world": ["open world", "sandbox"],
    "action": ["action", "shooter"],
    "story": ["story rich", "adventure"],
    "survival": ["survival", "crafting"],
    "horror": ["horror", "zombie"],
    "rpg": ["rpg", "action rpg"]
}

STEAM_DETAILS_CACHE = {}
LINKS_CACHE = {}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,ru;q=0.8"
}


def fetch_text(url, timeout=6):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def fetch_json(url, timeout=5):
    return json.loads(fetch_text(url, timeout=timeout))


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text.strip("-")


def slugify_underscore(text):
    return slugify(text).replace("-", "_")


def decode_bing_url(raw_link):
    """Bing redirect (bing.com/ck/a?...&u=a1...) bo'lsa ichidagi haqiqiy URL ni chiqaradi."""
    if "bing.com/ck/a" in raw_link:
        parsed = urllib.parse.urlparse(raw_link)
        qs = urllib.parse.parse_qs(parsed.query)
        u_vals = qs.get("u", [])
        if u_vals:
            val = u_vals[0]
            if val.startswith("a1"):
                b64 = val[2:]
                b64 += "=" * ((4 - len(b64) % 4) % 4)
                try:
                    return base64.urlsafe_b64decode(b64).decode("utf-8", errors="ignore")
                except Exception:
                    pass
    return raw_link


def search_web_for_domain(domain_filter, title):
    """Istalgan saytdan aynan shu o'yinning to'g'ridan-to'g'ri maqola havolasini topadi."""
    query = urllib.parse.quote(f'site:{domain_filter} "{title}"')
    found_urls = []

    # 1. Bing RSS orqali
    try:
        rss_url = f"https://www.bing.com/search?q={query}&format=rss"
        xml = fetch_text(rss_url, timeout=5)
        for raw_link in re.findall(r"<link>([^<]+)</link>", xml):
            clean = decode_bing_url(raw_link.strip())
            if domain_filter in clean:
                found_urls.append(clean)
    except Exception:
        pass

    # 2. DuckDuckGo HTML orqali (agar Bing bo'sh qaytarsa)
    if not found_urls:
        try:
            ddg_url = f"https://html.duckduckgo.com/html/?q={query}"
            html = fetch_text(ddg_url, timeout=5)
            for enc_u in re.findall(r"uddg=([^&\"']+)", html):
                decoded = urllib.parse.unquote(enc_u)
                if domain_filter in decoded:
                    found_urls.append(decoded)
        except Exception:
            pass

    return found_urls


def find_byxatab_direct_url(title):
    """byXatab saytidan har qanday o'yinning ID raqamli ichki sahifasini topadi."""
    # 1. Qidiruv indeksi orqali aniq o'yin sahifasi (/games/torrent_igry/.../2009-5-1-0-3571)
    urls = search_web_for_domain("byxatab.com/games/torrent_igry", title)
    for u in urls:
        if re.search(r"/games/torrent_igry/[^/]+/[^/]+/[\d-]+", u):
            return u

    # 2. To'g'ridan-to'g'ri byxatab.com ichki qidiruvidan nisbiy va to'liq havolalarni olish
    encoded = urllib.parse.quote(title)
    search_url = f"https://byxatab.com/index.php?do=search&subaction=search&story={encoded}"
    try:
        html = fetch_text(search_url, timeout=5)
        rel_matches = re.findall(r'href="((?:https?://byxatab\.com)?/games/torrent_igry/[^"]+/[\d-]+)"', html)
        if rel_matches:
            first = rel_matches[0]
            return first if first.startswith("http") else f"https://byxatab.com{first}"
    except Exception:
        pass

    # 3. Google orqali to'g'ridan-to'g'ri birinchi natijaga o'tish (hech qachon xato sahifa chiqmaydi)
    q_lucky = urllib.parse.quote(f"site:byxatab.com/games/torrent_igry {title}")
    return f"https://www.google.com/search?btnI=1&q={q_lucky}"


def find_fitgirl_direct_url(title):
    """FitGirl Repacks saytidan har qanday o'yinning to'g'ridan-to'g'ri yuklash sahifasini topadi."""
    slug = slugify(title)
    urls = search_web_for_domain("fitgirl-repacks.site", title)
    for u in urls:
        clean = u.strip()
        if (
            clean not in ("https://fitgirl-repacks.site", "https://fitgirl-repacks.site/")
            and "/tag/" not in clean
            and "/category/" not in clean
            and "/page/" not in clean
            and "?s=" not in clean
        ):
            return clean

    # Agar indeksda topilmasa, to'g'ridan-to'g'ri o'yinning slug sahifasini qaytaramiz (?s= emas!)
    return f"https://fitgirl-repacks.site/{slug}/" if slug else "https://fitgirl-repacks.site/"


def search_steam_items(query, limit=15):
    encoded = urllib.parse.quote(query)
    url = f"https://store.steampowered.com/api/storesearch/?term={encoded}&l=english&cc=US"
    try:
        data = fetch_json(url, timeout=5)
        return data.get("items", [])[:limit]
    except Exception:
        return []


def fetch_steam_app_details(app_id):
    if app_id in STEAM_DETAILS_CACHE:
        return STEAM_DETAILS_CACHE[app_id]
    url = f"https://store.steampowered.com/api/appdetails?appids={app_id}&l=english"
    try:
        data = fetch_json(url, timeout=6)
        app_block = data.get(str(app_id), {})
        if app_block.get("success"):
            STEAM_DETAILS_CACHE[app_id] = app_block.get("data")
            return STEAM_DETAILS_CACHE[app_id]
    except Exception:
        pass
    STEAM_DETAILS_CACHE[app_id] = None
    return None


def resolve_all_links(title, steam_app_id=None):
    cache_key = f"{title.lower()}::{steam_app_id}"
    if cache_key in LINKS_CACHE:
        return LINKS_CACHE[cache_key]

    slug_under = slugify_underscore(title)
    if steam_app_id:
        steam_url = f"https://store.steampowered.com/app/{steam_app_id}/{slug_under}/"
    else:
        steam_url = f"https://store.steampowered.com/search/?term={urllib.parse.quote(title)}"

    fitgirl_url = find_fitgirl_direct_url(title)
    byxatab_url = find_byxatab_direct_url(title)

    links = [
        {"label": "Steam", "url": steam_url},
        {"label": "FitGirl Repacks", "url": fitgirl_url},
        {"label": "byXatab", "url": byxatab_url}
    ]
    LINKS_CACHE[cache_key] = links
    return links


def steam_item_to_game(item, tags=None):
    app_id = item.get("id")
    real_title = item.get("name") or "O'yin"
    cover = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{app_id}/header.jpg" if app_id else (item.get("tiny_image") or "")

    return {
        "id": slugify(real_title) or f"steam-{app_id}",
        "steam_app_id": app_id,
        "title": real_title,
        "description": f"{real_title} — o'yin haqida ma'lumot va yuklab olish sahifalari.",
        "release_date": "—",
        "size": "Manbaga qarab",
        "rating": "9.0",
        "is_popular": False,
        "is_new": False,
        "cover": cover,
        "screenshots": [],
        "tags": tags or ["action"],
        "min_specs": {
            "cpu": "Intel Core i3 / AMD Ryzen 3",
            "gpu": "NVIDIA GTX 750 Ti / AMD RX 550",
            "ram": "8 GB"
        },
        "max_specs": {
            "cpu": "Intel Core i5 / AMD Ryzen 5",
            "gpu": "NVIDIA GTX 1060 / AMD RX 580",
            "ram": "16 GB"
        },
        "links": []
    }


def enrich_full_game(game):
    gid = game.get("id", "")
    title = game.get("title", "")
    app_id = game.get("steam_app_id") or STEAM_APP_IDS.get(gid)

    if not app_id and game.get("cover"):
        m = re.search(r"/apps/(\d+)/", game["cover"])
        if m:
            app_id = int(m.group(1))

    if not app_id and title:
        items = search_steam_items(title, limit=1)
        if items:
            app_id = items[0].get("id")

    if app_id:
        details = fetch_steam_app_details(app_id)
        if details:
            if details.get("header_image"):
                game["cover"] = details["header_image"]
            short_desc = details.get("short_description") or ""
            if short_desc:
                game["description"] = re.sub(r"<[^<]+?>", "", short_desc).strip()
            rel = details.get("release_date", {})
            if rel.get("date"):
                game["release_date"] = rel.get("date")
            raw_shots = details.get("screenshots", [])[:5]
            shots = [
                s.get("path_thumbnail") or s.get("path_full")
                for s in raw_shots
                if s.get("path_thumbnail") or s.get("path_full")
            ]
            if shots:
                game["screenshots"] = shots

    game["links"] = resolve_all_links(title, steam_app_id=app_id)
    return game


def load_raw_games():
    if not os.path.exists(GAMES_FILE):
        return []
    with open(GAMES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/games")
def api_games():
    return jsonify(load_raw_games())


@app.route("/api/game-details")
def api_game_details():
    title = request.args.get("title", "").strip()
    gid = request.args.get("id", "").strip()
    app_id = request.args.get("app_id", "").strip()

    for g in load_raw_games():
        if (gid and g.get("id") == gid) or (title and g.get("title", "").lower() == title.lower()):
            return jsonify(enrich_full_game(g))

    base = {
        "id": gid or slugify(title),
        "steam_app_id": int(app_id) if app_id.isdigit() else None,
        "title": title,
        "description": f"{title} — yuklab olish sahifalari.",
        "release_date": "—",
        "size": "Manbaga qarab",
        "rating": "9.0",
        "cover": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{app_id}/header.jpg" if app_id.isdigit() else "",
        "screenshots": [],
        "tags": ["action"],
        "min_specs": {"cpu": "Intel Core i3 / AMD Ryzen 3", "gpu": "NVIDIA GTX 750 Ti", "ram": "8 GB"},
        "max_specs": {"cpu": "Intel Core i5 / AMD Ryzen 5", "gpu": "NVIDIA GTX 1060", "ram": "16 GB"},
        "links": []
    }
    return jsonify(enrich_full_game(base))


@app.route("/api/filter")
def api_filter():
    raw_tags = request.args.get("tags", "").strip()
    if not raw_tags:
        return jsonify(load_raw_games())

    tags = [t.strip().lower() for t in raw_tags.split(",") if t.strip()]
    results = []
    seen = set()

    queries = []
    for t in tags:
        queries.extend(TAG_SEARCH_TERMS.get(t, [t]))
    if len(tags) > 1:
        queries.insert(0, " ".join(TAG_SEARCH_TERMS.get(t, [t])[0] for t in tags))

    for q_term in queries:
        for item in search_steam_items(q_term, limit=15):
            title = item.get("name", "").strip()
            if title and title.lower() not in seen:
                results.append(steam_item_to_game(item, tags=tags))
                seen.add(title.lower())
            if len(results) >= 24:
                break
        if len(results) >= 24:
            break

    return jsonify(results)


@app.route("/api/suggest")
def api_suggest():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])

    q_lower = q.lower()
    suggestions = []
    seen_titles = set()

    for g in load_raw_games():
        title = g.get("title", "")
        if q_lower in title.lower() and title.lower() not in seen_titles:
            suggestions.append({
                "id": g.get("id"),
                "title": title,
                "cover": g.get("cover", ""),
                "app_id": STEAM_APP_IDS.get(g.get("id"), "")
            })
            seen_titles.add(title.lower())

    if len(suggestions) < 7:
        for item in search_steam_items(q, limit=7):
            title = item.get("name", "").strip()
            if title and title.lower() not in seen_titles:
                suggestions.append({
                    "id": slugify(title),
                    "title": title,
                    "cover": item.get("tiny_image", ""),
                    "app_id": item.get("id", "")
                })
                seen_titles.add(title.lower())
            if len(suggestions) >= 7:
                break

    return jsonify(suggestions)


@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify(load_raw_games())

    q_lower = q.lower()
    results = []
    seen = set()

    for g in load_raw_games():
        if q_lower in g.get("title", "").lower() or any(q_lower in t.lower() for t in g.get("tags", [])):
            results.append(g)
            seen.add(g.get("title", "").lower())

    for item in search_steam_items(q, limit=12):
        title = item.get("name", "").strip()
        if title and title.lower() not in seen:
            results.append(steam_item_to_game(item))
            seen.add(title.lower())

    if not results:
        results.append({
            "id": slugify(q),
            "title": q,
            "description": f"{q} — to'g'ridan-to'g'ri yuklab olish sahifalari.",
            "release_date": "—",
            "size": "Manbaga qarab",
            "rating": "—",
            "cover": "",
            "screenshots": [],
            "tags": ["action"],
            "min_specs": {"cpu": "Manbada ko'rsatilgan", "gpu": "Manbada ko'rsatilgan", "ram": "Manbada ko'rsatilgan"},
            "max_specs": {"cpu": "Manbada ko'rsatilgan", "gpu": "Manbada ko'rsatilgan", "ram": "Manbada ko'rsatilgan"},
            "links": []
        })

    return jsonify(results)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
