import json
import os
import re
import urllib.parse
import urllib.request
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GAMES_FILE = os.path.join(BASE_DIR, "games.json")


def load_games():
    if not os.path.exists(GAMES_FILE):
        return []
    with open(GAMES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text.strip("-")


def slugify_underscore(text):
    return slugify(text).replace("-", "_")


def fetch_json(url, timeout=5):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def search_steam_items(query, limit=6):
    encoded = urllib.parse.quote(query)
    url = f"https://store.steampowered.com/api/storesearch/?term={encoded}&l=english&cc=US"
    try:
        data = fetch_json(url, timeout=4)
        return data.get("items", [])[:limit]
    except Exception:
        return []


def fetch_steam_app_details(app_id):
    url = f"https://store.steampowered.com/api/appdetails?appids={app_id}&l=english"
    try:
        data = fetch_json(url, timeout=5)
        app_block = data.get(str(app_id), {})
        if not app_block.get("success"):
            return None
        return app_block.get("data")
    except Exception:
        return None


def build_direct_links(title, steam_app_id=None):
    slug_dash = slugify(title)
    slug_under = slugify_underscore(title)
    if steam_app_id:
        steam_url = f"https://store.steampowered.com/app/{steam_app_id}/{slug_under}/"
    else:
        steam_url = f"https://store.steampowered.com/search/?term={urllib.parse.quote(title)}"

    return [
        {
            "label": "Steam",
            "url": steam_url
        },
        {
            "label": "FitGirl Repacks",
            "url": f"https://fitgirl-repacks.site/{slug_dash}/"
        },
        {
            "label": "byXatab",
            "url": f"https://byxatab.com/games/torrent_igry/action/{slug_under}/"
        }
    ]


def build_dynamic_game(query_title):
    clean_title = query_title.strip()
    steam_items = search_steam_items(clean_title, limit=1)

    if steam_items:
        item = steam_items[0]
        app_id = item.get("id")
        real_title = item.get("name") or clean_title
        cover = item.get("tiny_image") or ""
        screenshots = []
        description = f"{real_title} — o'yin sahifasi va yuklab olish manbalari."
        release_date = "2020"
        tags = ["3d", "action"]

        details = fetch_steam_app_details(app_id)
        if details:
            real_title = details.get("name") or real_title
            cover = details.get("header_image") or cover
            short_desc = details.get("short_description") or ""
            if short_desc:
                description = re.sub(r"<[^<]+?>", "", short_desc).strip()
            rel = details.get("release_date", {})
            if rel.get("date"):
                release_date = rel.get("date")
            raw_shots = details.get("screenshots", [])[:5]
            screenshots = [
                s.get("path_thumbnail") or s.get("path_full")
                for s in raw_shots
                if s.get("path_thumbnail") or s.get("path_full")
            ]
            genres = [g.get("description", "").lower() for g in details.get("genres", [])]
            if any("multiplayer" in g or "massively" in g for g in genres):
                tags.append("multiplayer")
            if any("rpg" in g for g in genres):
                tags.append("rpg")
            if any("adventure" in g for g in genres):
                tags.append("story")

        return {
            "id": slugify(real_title) or f"steam-{app_id}",
            "title": real_title,
            "description": description,
            "release_date": release_date,
            "size": "Manbaga qarab",
            "rating": "9.0",
            "is_popular": False,
            "is_new": False,
            "cover": cover,
            "screenshots": screenshots[:5],
            "tags": list(dict.fromkeys(tags)),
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
            "links": build_direct_links(real_title, steam_app_id=app_id)
        }

    # Agar Steam bazasidan ham rasm topilmasa — begona rasm qo'yilmaydi!
    return {
        "id": slugify(clean_title) or "custom-game",
        "title": clean_title,
        "description": f"{clean_title} — to'g'ridan-to'g'ri yuklab olish sahifalari.",
        "release_date": "—",
        "size": "Manbaga qarab",
        "rating": "—",
        "is_popular": False,
        "is_new": False,
        "cover": "",
        "screenshots": [],
        "tags": ["action"],
        "min_specs": {
            "cpu": "Manbada ko'rsatilgan",
            "gpu": "Manbada ko'rsatilgan",
            "ram": "Manbada ko'rsatilgan"
        },
        "max_specs": {
            "cpu": "Manbada ko'rsatilgan",
            "gpu": "Manbada ko'rsatilgan",
            "ram": "Manbada ko'rsatilgan"
        },
        "links": build_direct_links(clean_title, steam_app_id=None)
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/games")
def api_games():
    return jsonify(load_games())


@app.route("/api/suggest")
def api_suggest():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])

    q_lower = q.lower()
    games = load_games()
    suggestions = []
    seen_titles = set()

    for g in games:
        title = g.get("title", "")
        if q_lower in title.lower() and title.lower() not in seen_titles:
            suggestions.append({
                "id": g.get("id"),
                "title": title,
                "cover": g.get("cover", ""),
                "source": "local"
            })
            seen_titles.add(title.lower())

    if len(suggestions) < 6:
        steam_items = search_steam_items(q, limit=6)
        for item in steam_items:
            title = item.get("name", "").strip()
            if title and title.lower() not in seen_titles:
                suggestions.append({
                    "id": slugify(title),
                    "title": title,
                    "cover": item.get("tiny_image", ""),
                    "source": "steam"
                })
                seen_titles.add(title.lower())
            if len(suggestions) >= 6:
                break

    return jsonify(suggestions)


@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify(load_games())

    q_lower = q.lower()
    games = load_games()
    matched = [
        g for g in games
        if q_lower in g.get("title", "").lower()
        or any(q_lower in t.lower() for t in g.get("tags", []))
    ]

    exact_found = any(g.get("title", "").lower() == q_lower for g in matched)
    if not matched or not exact_found:
        dynamic_game = build_dynamic_game(q)
        if not any(g.get("title", "").lower() == dynamic_game["title"].lower() for g in matched):
            matched.insert(0, dynamic_game)

    return jsonify(matched)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
