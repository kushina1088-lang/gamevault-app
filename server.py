import json
import urllib.parse
from datetime import datetime
from pathlib import Path
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
GAMES_FILE = BASE_DIR / "games.json"
HISTORY_FILE = BASE_DIR / "download_history.json"

app = Flask(__name__, template_folder=str(BASE_DIR / "templates"))


def load_games():
    if not GAMES_FILE.exists():
        return []
    with GAMES_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, list) else []


def load_history():
    if not HISTORY_FILE.exists():
        return []
    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_history(items):
    with HISTORY_FILE.open("w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def build_dynamic_game(query: str):
    clean_title = " ".join(query.strip().split())
    encoded = urllib.parse.quote_plus(clean_title)
    slug = "-".join(clean_title.lower().split())
    return {
        "id": f"custom-{slug}",
        "title": clean_title.title(),
        "description": f"{clean_title.title()} — qidiruv bo'yicha topilgan o'yin. Quyida taxminiy tizim talablari va rasmiy/repack manbalardan to'g'ridan-to'g'ri yuklab olish havolalari keltirilgan.",
        "release_date": "PC versiya",
        "size": "Manbaga qarab",
        "rating": "9.0",
        "is_popular": False,
        "is_new": True,
        "is_dynamic": True,
        "cover": "https://images.unsplash.com/photo-1538481199705-c710c4e965fc?auto=format&fit=crop&w=900&q=80",
        "tags": ["3d", "action", "story", "solo"],
        "min_specs": {
            "cpu": "Intel Core i5-4460 / AMD Ryzen 3 1200",
            "gpu": "NVIDIA GTX 750 Ti / AMD Radeon R7 260X",
            "ram": "8 GB"
        },
        "max_specs": {
            "cpu": "Intel Core i5-10400F / AMD Ryzen 5 3600",
            "gpu": "NVIDIA GTX 1060 6GB / AMD RX 580 8GB",
            "ram": "16 GB"
        },
        "links": [
            {
                "label": f"FitGirl Repacks ({clean_title.title()})",
                "url": f"https://fitgirl-repacks.site/?s={encoded}"
            },
            {
                "label": f"ByXatab ({clean_title.title()})",
                "url": f"https://byxatab.com/index.php?do=search&subaction=search&story={encoded}"
            },
            {
                "label": f"Steam ({clean_title.title()})",
                "url": f"https://store.steampowered.com/search/?term={encoded}"
            }
        ]
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/games")
def api_games():
    return jsonify(load_games())


@app.route("/api/search")
def api_search():
    q = str(request.args.get("q", "")).strip()
    games = load_games()
    if not q:
        return jsonify({"results": games, "dynamic": None})

    q_lower = q.lower()
    matched = [
        g for g in games
        if q_lower in str(g.get("title", "")).lower()
        or any(q_lower in str(t).lower() for t in g.get("tags", []))
    ]

    exact_exists = any(str(g.get("title", "")).strip().lower() == q_lower for g in matched)
    dynamic_item = None if exact_exists else build_dynamic_game(q)

    return jsonify({
        "results": matched,
        "dynamic": dynamic_item
    })


@app.route("/api/history", methods=["GET"])
def api_get_history():
    user_id = str(request.args.get("user_id", "")).strip()
    history = load_history()
    if user_id:
        filtered = [item for item in history if str(item.get("user_id", "")) == user_id]
        return jsonify(filtered)
    return jsonify(history)


@app.route("/api/history/click", methods=["POST"])
def api_log_click():
    payload = request.get_json(silent=True) or {}
    game_id = str(payload.get("game_id", "")).strip()
    game_title = str(payload.get("game_title", "")).strip()
    link_label = str(payload.get("link_label", "")).strip()
    link_url = str(payload.get("link_url", "")).strip()
    user_id = str(payload.get("user_id", "guest")).strip() or "guest"
    user_name = str(payload.get("user_name", "Foydalanuvchi")).strip() or "Foydalanuvchi"

    if not game_title and not link_url:
        return jsonify({"ok": False, "error": "Ma'lumot yetarli emas"}), 400

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = {
        "id": f"{int(datetime.now().timestamp() * 1000)}",
        "user_id": user_id,
        "user_name": user_name,
        "game_id": game_id,
        "game_title": game_title or "Noma'lum o'yin",
        "link_label": link_label or "Yuklab olish havolasi",
        "link_url": link_url,
        "clicked_at": now_str,
    }

    history = load_history()
    history.insert(0, entry)
    history = history[:500]
    save_history(history)

    return jsonify({"ok": True, "item": entry})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)