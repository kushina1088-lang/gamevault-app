import json
import os
import re
import urllib.parse
import urllib.request
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# (app_id, title, size_gb, real_rating, tags)
CURATED_100_GAMES = [
    (271590, "Grand Theft Auto V", "115 GB", "9.6", ["story", "multiplayer", "gun", "3d", "open-world", "action"]),
    (550, "Left 4 Dead 2", "13 GB", "9.5", ["multiplayer", "co-op", "3d", "gun", "horror", "action"]),
    (242760, "The Forest", "5 GB", "9.2", ["survival", "multiplayer", "co-op", "3d", "horror", "story", "open-world"]),
    (1326470, "Sons Of The Forest", "20 GB", "8.7", ["survival", "multiplayer", "co-op", "3d", "horror", "open-world"]),
    (730, "Counter-Strike 2", "85 GB", "8.4", ["multiplayer", "gun", "3d", "action"]),
    (1174180, "Red Dead Redemption 2", "150 GB", "9.8", ["story", "multiplayer", "gun", "3d", "open-world", "action"]),
    (1091500, "Cyberpunk 2077", "70 GB", "9.1", ["story", "gun", "3d", "rpg", "open-world", "action"]),
    (292030, "The Witcher 3: Wild Hunt", "50 GB", "9.8", ["story", "3d", "rpg", "open-world", "action"]),
    (1593500, "God of War", "70 GB", "9.7", ["story", "3d", "action", "rpg"]),
    (2322010, "God of War Ragnarök", "190 GB", "9.5", ["story", "3d", "action", "rpg"]),
    (1245620, "ELDEN RING", "60 GB", "9.6", ["story", "co-op", "multiplayer", "3d", "rpg", "open-world", "action"]),
    (252490, "Rust", "35 GB", "8.9", ["survival", "multiplayer", "gun", "3d", "open-world", "action"]),
    (239140, "Dying Light", "40 GB", "9.3", ["survival", "co-op", "multiplayer", "3d", "horror", "open-world", "action"]),
    (534380, "Dying Light 2 Stay Human", "60 GB", "8.2", ["survival", "co-op", "multiplayer", "3d", "horror", "open-world", "action"]),
    (220240, "Far Cry 3", "15 GB", "9.3", ["story", "co-op", "gun", "3d", "open-world", "action"]),
    (298110, "Far Cry 4", "30 GB", "8.6", ["story", "co-op", "gun", "3d", "open-world", "action"]),
    (552520, "Far Cry 5", "40 GB", "8.3", ["story", "co-op", "gun", "3d", "open-world", "action"]),
    (2369390, "Far Cry 6", "60 GB", "7.8", ["story", "co-op", "gun", "3d", "open-world", "action"]),
    (412020, "Metro Exodus", "59 GB", "9.0", ["story", "gun", "3d", "survival", "horror", "action"]),
    (286690, "Metro 2033 Redux", "10 GB", "8.9", ["story", "gun", "3d", "survival", "horror", "action"]),
    (287390, "Metro: Last Light Redux", "10 GB", "9.0", ["story", "gun", "3d", "survival", "horror", "action"]),
    (2050650, "Resident Evil 4", "67 GB", "9.7", ["story", "gun", "3d", "survival", "horror", "action"]),
    (883710, "Resident Evil 2", "26 GB", "9.6", ["story", "gun", "3d", "survival", "horror", "action"]),
    (952060, "Resident Evil 3", "45 GB", "8.0", ["story", "gun", "3d", "survival", "horror", "action"]),
    (1196590, "Resident Evil Village", "35 GB", "9.2", ["story", "gun", "3d", "survival", "horror", "action"]),
    (418370, "Resident Evil 7 Biohazard", "24 GB", "9.1", ["story", "gun", "3d", "survival", "horror"]),
    (739630, "Phasmophobia", "21 GB", "9.1", ["co-op", "multiplayer", "3d", "horror"]),
    (1966720, "Lethal Company", "1 GB", "9.4", ["co-op", "multiplayer", "3d", "horror", "survival"]),
    (1144200, "Ready or Not", "60 GB", "9.2", ["co-op", "multiplayer", "gun", "3d", "action"]),
    (489830, "The Elder Scrolls V: Skyrim Special Edition", "12 GB", "9.5", ["story", "3d", "rpg", "open-world", "action"]),
    (238320, "Outlast", "5 GB", "9.0", ["story", "3d", "horror", "survival"]),
    (414700, "Outlast 2", "30 GB", "8.5", ["story", "3d", "horror", "survival"]),
    (1304930, "The Outlast Trials", "40 GB", "8.9", ["co-op", "multiplayer", "3d", "horror", "survival"]),
    (264710, "Subnautica", "20 GB", "9.6", ["survival", "3d", "horror", "open-world", "story"]),
    (848450, "Subnautica: Below Zero", "15 GB", "8.6", ["survival", "3d", "open-world", "story"]),
    (1259420, "Days Gone", "70 GB", "9.0", ["story", "gun", "3d", "open-world", "survival", "action"]),
    (105600, "Terraria", "0.5 GB", "9.7", ["2d", "survival", "multiplayer", "co-op", "action", "rpg"]),
    (1817070, "Marvel's Spider-Man Remastered", "75 GB", "9.5", ["story", "3d", "open-world", "action"]),
    (1817190, "Marvel's Spider-Man: Miles Morales", "75 GB", "9.0", ["story", "3d", "open-world", "action"]),
    (2215430, "Ghost of Tsushima DIRECTOR'S CUT", "75 GB", "9.6", ["story", "multiplayer", "3d", "open-world", "action"]),
    (1151640, "Horizon Zero Dawn Complete Edition", "100 GB", "8.8", ["story", "3d", "rpg", "open-world", "action"]),
    (2420110, "Horizon Forbidden West Complete Edition", "150 GB", "9.0", ["story", "3d", "rpg", "open-world", "action"]),
    (1888930, "The Last of Us Part I", "100 GB", "8.9", ["story", "gun", "3d", "survival", "horror", "action"]),
    (1659420, "UNCHARTED: Legacy of Thieves Collection", "126 GB", "9.1", ["story", "gun", "3d", "action"]),
    (2358720, "Black Myth: Wukong", "130 GB", "9.5", ["story", "3d", "rpg", "action"]),
    (1086940, "Baldur's Gate 3", "150 GB", "9.8", ["story", "co-op", "multiplayer", "3d", "rpg"]),
    (814380, "Sekiro: Shadows Die Twice", "25 GB", "9.6", ["story", "3d", "action", "rpg"]),
    (374320, "DARK SOULS III", "25 GB", "9.5", ["story", "co-op", "multiplayer", "3d", "rpg", "action"]),
    (570940, "DARK SOULS: REMASTERED", "8 GB", "9.0", ["story", "co-op", "3d", "rpg", "action"]),
    (1627720, "Lies of P", "50 GB", "9.1", ["story", "3d", "rpg", "action"]),
    (1551360, "Forza Horizon 5", "110 GB", "9.1", ["multiplayer", "3d", "open-world", "action"]),
    (1293830, "Forza Horizon 4", "80 GB", "9.2", ["multiplayer", "3d", "open-world", "action"]),
    (1222670, "The Sims 4", "26 GB", "8.4", ["3d", "open-world"]),
    (377160, "Fallout 4", "30 GB", "8.7", ["story", "gun", "3d", "rpg", "open-world", "survival"]),
    (22380, "Fallout: New Vegas", "10 GB", "9.5", ["story", "gun", "3d", "rpg", "open-world"]),
    (381210, "Dead by Daylight", "50 GB", "8.1", ["multiplayer", "co-op", "3d", "horror", "survival"]),
    (578080, "PUBG: BATTLEGROUNDS", "40 GB", "7.7", ["multiplayer", "gun", "3d", "survival", "action"]),
    (1172470, "Apex Legends", "75 GB", "8.3", ["multiplayer", "gun", "3d", "action"]),
    (1938090, "Call of Duty", "102 GB", "7.5", ["multiplayer", "gun", "3d", "action"]),
    (7940, "Call of Duty 4: Modern Warfare", "8 GB", "9.4", ["story", "multiplayer", "gun", "3d", "action"]),
    (10180, "Call of Duty: Modern Warfare 2", "12 GB", "9.3", ["story", "multiplayer", "gun", "3d", "action"]),
    (42680, "Call of Duty: Modern Warfare 3", "16 GB", "8.5", ["story", "multiplayer", "gun", "3d", "action"]),
    (202970, "Call of Duty: Black Ops II", "16 GB", "9.2", ["story", "multiplayer", "gun", "3d", "action"]),
    (311210, "Call of Duty: Black Ops III", "100 GB", "8.4", ["story", "co-op", "multiplayer", "gun", "3d", "action"]),
    (1238840, "Battlefield 1", "50 GB", "9.2", ["story", "multiplayer", "gun", "3d", "action"]),
    (1238810, "Battlefield V", "50 GB", "8.2", ["story", "multiplayer", "gun", "3d", "action"]),
    (1517290, "Battlefield 2042", "100 GB", "7.2", ["multiplayer", "gun", "3d", "action"]),
    (359550, "Tom Clancy's Rainbow Six Siege", "61 GB", "8.5", ["multiplayer", "gun", "3d", "action"]),
    (225540, "Just Cause 3", "54 GB", "8.6", ["gun", "3d", "open-world", "action"]),
    (517630, "Just Cause 4", "59 GB", "7.4", ["gun", "3d", "open-world", "action"]),
    (243470, "Watch_Dogs", "25 GB", "8.1", ["story", "gun", "3d", "open-world", "action"]),
    (447040, "Watch_Dogs 2", "50 GB", "8.8", ["story", "co-op", "gun", "3d", "open-world", "action"]),
    (2239550, "Watch Dogs: Legion", "80 GB", "7.5", ["story", "co-op", "gun", "3d", "open-world", "action"]),
    (812140, "Assassin's Creed Odyssey", "46 GB", "8.8", ["story", "3d", "rpg", "open-world", "action"]),
    (582160, "Assassin's Creed Origins", "42 GB", "8.7", ["story", "3d", "rpg", "open-world", "action"]),
    (2208920, "Assassin's Creed Valhalla", "160 GB", "8.2", ["story", "3d", "rpg", "open-world", "action"]),
    (242050, "Assassin's Creed IV Black Flag", "30 GB", "9.2", ["story", "3d", "open-world", "action"]),
    (203160, "Tomb Raider", "12 GB", "9.2", ["story", "gun", "3d", "survival", "action"]),
    (391220, "Rise of the Tomb Raider", "25 GB", "9.1", ["story", "gun", "3d", "survival", "action"]),
    (750920, "Shadow of the Tomb Raider", "40 GB", "8.4", ["story", "gun", "3d", "survival", "action"]),
    (1659040, "HITMAN World of Assassination", "75 GB", "9.2", ["story", "gun", "3d", "action"]),
    (204100, "Max Payne 3", "35 GB", "9.1", ["story", "gun", "3d", "action"]),
    (12210, "Grand Theft Auto IV: The Complete Edition", "22 GB", "8.9", ["story", "gun", "3d", "open-world", "action"]),
    (1547000, "Grand Theft Auto: San Andreas – The Definitive Edition", "19 GB", "7.6", ["story", "gun", "3d", "open-world", "action"]),
    (1030840, "Mafia: Definitive Edition", "50 GB", "9.1", ["story", "gun", "3d", "open-world", "action"]),
    (1030830, "Mafia II: Definitive Edition", "44 GB", "8.3", ["story", "gun", "3d", "open-world", "action"]),
    (234140, "Mad Max", "32 GB", "9.0", ["story", "3d", "open-world", "survival", "action"]),
    (241930, "Middle-earth: Shadow of Mordor", "44 GB", "9.0", ["story", "3d", "rpg", "open-world", "action"]),
    (356190, "Middle-earth: Shadow of War", "70 GB", "8.7", ["story", "3d", "rpg", "open-world", "action"]),
    (208650, "Batman: Arkham Knight", "45 GB", "9.1", ["story", "3d", "open-world", "action"]),
    (200260, "Batman: Arkham City - Game of the Year Edition", "17 GB", "9.6", ["story", "3d", "open-world", "action"]),
    (601150, "Devil May Cry 5", "35 GB", "9.4", ["story", "3d", "action"]),
    (782330, "DOOM Eternal", "80 GB", "9.3", ["story", "gun", "3d", "action"]),
    (379720, "DOOM", "55 GB", "9.4", ["story", "gun", "3d", "action"]),
    (612880, "Wolfenstein II: The New Colossus", "55 GB", "8.5", ["story", "gun", "3d", "action"]),
    (346110, "ARK: Survival Evolved", "60 GB", "8.4", ["survival", "multiplayer", "co-op", "3d", "open-world"]),
    (892970, "Valheim", "2 GB", "9.3", ["survival", "multiplayer", "co-op", "3d", "open-world", "rpg"]),
    (275850, "No Man's Sky", "15 GB", "8.6", ["survival", "multiplayer", "co-op", "3d", "open-world"]),
    (1623730, "Palworld", "40 GB", "9.1", ["survival", "multiplayer", "co-op", "3d", "open-world", "rpg"]),
    (548430, "Deep Rock Galactic", "3 GB", "9.6", ["co-op", "multiplayer", "gun", "3d", "action"])
]

FALLBACK_PREMIERES = [
    {"steam_app_id": 2246340, "title": "Monster Hunter Wilds", "badge": "PREMYERA", "subtitle": "Steam’da yangi premyera", "cover": "https://cdn.cloudflare.steamstatic.com/steam/apps/2246340/capsule_616x353.jpg"},
    {"steam_app_id": 1771300, "title": "Kingdom Come: Deliverance II", "badge": "PREMYERA", "subtitle": "Steam’da yangi reliz", "cover": "https://cdn.cloudflare.steamstatic.com/steam/apps/1771300/capsule_616x353.jpg"},
    {"steam_app_id": 2358720, "title": "Black Myth: Wukong", "badge": "PREMYERA", "subtitle": "Top Action RPG", "cover": "https://cdn.cloudflare.steamstatic.com/steam/apps/2358720/capsule_616x353.jpg"},
    {"steam_app_id": 2183900, "title": "Warhammer 40,000: Space Marine 2", "badge": "PREMYERA", "subtitle": "Aksion & Co-op", "cover": "https://cdn.cloudflare.steamstatic.com/steam/apps/2183900/capsule_616x353.jpg"},
    {"steam_app_id": 1643320, "title": "S.T.A.L.K.E.R. 2: Heart of Chornobyl", "badge": "PREMYERA", "subtitle": "Ochiq dunyo Survival", "cover": "https://cdn.cloudflare.steamstatic.com/steam/apps/1643320/capsule_616x353.jpg"},
    {"steam_app_id": 2215430, "title": "Ghost of Tsushima DIRECTOR'S CUT", "badge": "PREMYERA", "subtitle": "PC reliz", "cover": "https://cdn.cloudflare.steamstatic.com/steam/apps/2215430/capsule_616x353.jpg"}
]

TAG_SEARCH_TERMS = {
    "multiplayer": ["multiplayer", "online pvp", "mmo", "multiplayer action", "online co-op"],
    "co-op": ["co-op", "cooperative", "online co-op", "local co-op", "multiplayer co-op"],
    "3d": ["3d action", "3d adventure", "3d shooter", "3d platformer", "3d"],
    "open-world": ["open world", "sandbox", "open world survival", "open world rpg", "exploration"],
    "action": ["action", "shooter", "fps", "hack and slash", "action adventure"],
    "story": ["story rich", "narrative", "adventure", "visual novel", "singleplayer"],
    "survival": ["survival", "crafting", "survival horror", "open world survival", "base building"],
    "horror": ["horror", "zombie", "psychological horror", "survival horror", "dark"],
    "rpg": ["rpg", "action rpg", "jrpg", "party-based rpg", "fantasy rpg"]
}

NON_GAME_PATTERNS = re.compile(
    r"\b(soundtrack|ost|original soundtrack|artbook|demo|playtest|dedicated server|sdk|tool|wallpaper|season pass|expansion pack)\b",
    flags=re.I
)

SKIP_URL_PARTS = (
    "/feed",
    "/comments",
    "/wp-json",
    "/wp-content",
    "/tag/",
    "/category/",
    "/author/",
    "/page/",
    ".xml",
    "#",
    "?",
)

STEAM_DETAILS_CACHE = {}
STEAM_REVIEWS_CACHE = {}
LINKS_CACHE = {}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,ru;q=0.8"
}


def is_likely_game_title(title):
    if not title:
        return False
    if re.search(r"[^\x00-\x7F]", title) and not re.search(r"[a-zA-Z0-9]{3,}", title):
        return False
    return not bool(NON_GAME_PATTERNS.search(title))


def is_valid_game_page_url(url, base_domain):
    u = (url or "").strip().lower()
    if not u.startswith("http") or base_domain not in u:
        return False
    path = u.split(base_domain, 1)[1].strip("/")
    if not path or len(path) < 4:
        return False
    return not any(bad in u for bad in SKIP_URL_PARTS)


def normalize_repack_query(title):
    t = (title or "").strip()
    low = t.lower()
    if low == "grand theft auto v":
        return "GTA V"
    if low == "grand theft auto: san andreas" or "san andreas" in low:
        return "San Andreas"
    return t


def fetch_text(url, timeout=5):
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


def clean_req_line(raw_html):
    txt = re.sub(r"<[^>]+>", " ", raw_html or "")
    txt = re.sub(r"&[a-z0-9#]+;", " ", txt, flags=re.I)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def parse_steam_specs_and_size(pc_req_block, fallback_size="Hali e'lon qilinmagan"):
    default_min = {"cpu": "Intel Core i3 / AMD Ryzen 3", "gpu": "NVIDIA GTX 750 Ti / AMD RX 550", "ram": "8 GB"}
    default_rec = {"cpu": "Intel Core i5 / AMD Ryzen 5", "gpu": "NVIDIA GTX 1060 / AMD RX 580", "ram": "16 GB"}
    if not isinstance(pc_req_block, dict):
        return default_min, default_rec, fallback_size

    def extract_one(html_str, fallback):
        clean = clean_req_line(html_str)
        if not clean:
            return fallback
        cpu_m = re.search(
            r"(?:Processor|CPU)\s*:?\s*([^.;\n]+?)(?=\s*(?:Memory|RAM|Graphics|Video Card|GPU|DirectX|Storage|Hard Drive|$))",
            clean, flags=re.I
        )
        gpu_m = re.search(
            r"(?:Graphics|Video Card|GPU)\s*:?\s*([^.;\n]+?)(?=\s*(?:DirectX|Network|Storage|Hard Drive|Sound Card|Additional Notes|$))",
            clean, flags=re.I
        )
        ram_m = re.search(
            r"(?:Memory|RAM)\s*:?\s*([^.;\n]+?)(?=\s*(?:Graphics|Video Card|GPU|DirectX|Storage|Hard Drive|$))",
            clean, flags=re.I
        )
        cpu_val = cpu_m.group(1).strip() if cpu_m else fallback["cpu"]
        gpu_val = gpu_m.group(1).strip() if gpu_m else fallback["gpu"]
        ram_val = ram_m.group(1).strip() if ram_m else fallback["ram"]

        if re.search(r"\bTBD\b", cpu_val, flags=re.I):
            cpu_val = fallback["cpu"]
        if re.search(r"\bTBD\b", gpu_val, flags=re.I):
            gpu_val = fallback["gpu"]
        if re.search(r"\bTBD\b", ram_val, flags=re.I):
            ram_val = fallback["ram"]

        return {"cpu": cpu_val, "gpu": gpu_val, "ram": ram_val}

    min_s = extract_one(pc_req_block.get("minimum"), default_min)
    rec_s = extract_one(pc_req_block.get("recommended"), default_rec)

    combined_clean = clean_req_line((pc_req_block.get("recommended") or "") + " " + (pc_req_block.get("minimum") or ""))
    size_m = re.search(r"(?:Storage|Hard Drive|Disk Space)\s*:?\s*(\d+(?:[.,]\d+)?\s*(?:GB|MB))", combined_clean, flags=re.I)
    if not size_m:
        size_m = re.search(r"(\d+(?:[.,]\d+)?\s*(?:GB|MB))\s*(?:available|free|HD|hard|storage)", combined_clean, flags=re.I)
    extracted_size = size_m.group(1).upper() if size_m else fallback_size

    return min_s, rec_s, extracted_size


def fetch_steam_real_rating(app_id, details=None):
    if app_id in STEAM_REVIEWS_CACHE:
        return STEAM_REVIEWS_CACHE[app_id]

    if isinstance(details, dict):
        mc = details.get("metacritic", {})
        if isinstance(mc, dict) and isinstance(mc.get("score"), (int, float)):
            score_10 = round(float(mc["score"]) / 10.0, 1)
            STEAM_REVIEWS_CACHE[app_id] = f"{score_10:.1f}"
            return STEAM_REVIEWS_CACHE[app_id]

    url = f"https://store.steampowered.com/appreviews/{app_id}?json=1&language=all&purchase_type=all&num_per_page=0"
    try:
        data = fetch_json(url, timeout=5)
        summary = data.get("query_summary", {})
        pos = summary.get("total_positive", 0)
        neg = summary.get("total_negative", 0)
        total = pos + neg
        if total >= 20:
            pct = (pos / total) * 100.0
            score_10 = round((pct / 100.0) * 10.0, 1)
            STEAM_REVIEWS_CACHE[app_id] = f"{score_10:.1f}"
            return STEAM_REVIEWS_CACHE[app_id]
    except Exception:
        pass

    STEAM_REVIEWS_CACHE[app_id] = "—"
    return "—"


def find_igruha_direct_url(title):
    query_str = normalize_repack_query(title)
    encoded = urllib.parse.quote_plus(query_str)
    search_url = f"https://itorrents-igruha.org/search/{encoded}/"
    try:
        html = fetch_text(search_url, timeout=4)
        matches = re.findall(r'href="((?:https?://itorrents-igruha\.org)?/[0-9]+-[^"#?]+\.html)"', html, re.I)
        for m in matches:
            full = m if m.startswith("http") else f"https://itorrents-igruha.org{m}"
            if is_valid_game_page_url(full, "itorrents-igruha.org"):
                return full
    except Exception:
        pass
    return search_url


def find_byrutgame_direct_url(title):
    query_str = normalize_repack_query(title)
    encoded = urllib.parse.quote_plus(query_str)
    search_url = f"https://byrutgame.org/index.php?do=search&subaction=search&story={encoded}"
    try:
        html = fetch_text(search_url, timeout=4)
        matches = re.findall(r'href="((?:https?://byrutgame\.org)?/[0-9]+-[^"#?]+\.html)"', html, re.I)
        for m in matches:
            full = m if m.startswith("http") else f"https://byrutgame.org{m}"
            if is_valid_game_page_url(full, "byrutgame.org"):
                return full
    except Exception:
        pass
    return search_url


def find_byxatab_direct_url(title):
    query_str = normalize_repack_query(title)
    encoded = urllib.parse.quote(query_str)
    search_url = f"https://byxatab.com/index.php?do=search&subaction=search&story={encoded}"
    try:
        html = fetch_text(search_url, timeout=4)
        rel_matches = re.findall(r'href="((?:https?://byxatab\.com)?/games/torrent_igry/[^"#?]+)"', html, re.I)
        for m in rel_matches:
            full = m if m.startswith("http") else f"https://byxatab.com{m}"
            if is_valid_game_page_url(full, "byxatab.com"):
                return full
    except Exception:
        pass
    return search_url


def find_fitgirl_direct_url(title):
    query_str = normalize_repack_query(title)
    encoded = urllib.parse.quote(query_str)
    search_url = f"https://fitgirl-repacks.site/?s={encoded}"
    try:
        html = fetch_text(search_url, timeout=4)
        for u in re.findall(r'href="(https://fitgirl-repacks\.site/[a-z0-9\-]+/)"', html, re.I):
            if is_valid_game_page_url(u, "fitgirl-repacks.site"):
                return u
    except Exception:
        pass
    return search_url


def find_dodi_direct_url(title):
    query_str = normalize_repack_query(title)
    encoded = urllib.parse.quote(query_str)
    search_url = f"https://dodi-repacks.site/?s={encoded}"
    try:
        html = fetch_text(search_url, timeout=4)
        for u in re.findall(r'href="(https://dodi-repacks\.site/[a-z0-9\-]+/)"', html, re.I):
            if is_valid_game_page_url(u, "dodi-repacks.site"):
                return u
    except Exception:
        pass
    return search_url


def find_rutracker_direct_url(title):
    encoded = urllib.parse.quote(title)
    return f"https://rutracker.org/forum/tracker.php?nm={encoded}"


def search_steam_items(query, limit=25):
    encoded = urllib.parse.quote(query)
    url = f"https://store.steampowered.com/api/storesearch/?term={encoded}&l=english&cc=US"
    try:
        data = fetch_json(url, timeout=5)
        raw_items = data.get("items", [])
        filtered = [it for it in raw_items if is_likely_game_title(it.get("name", ""))]
        return filtered[:limit]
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

    links = [
        {"label": "Steam", "url": steam_url},
        {"label": "FitGirl Repacks", "url": find_fitgirl_direct_url(title)},
        {"label": "DODI Repacks", "url": find_dodi_direct_url(title)},
        {"label": "Torrent Igruha", "url": find_igruha_direct_url(title)},
        {"label": "ByRutgame", "url": find_byrutgame_direct_url(title)},
        {"label": "byXatab", "url": find_byxatab_direct_url(title)},
        {"label": "RuTracker", "url": find_rutracker_direct_url(title)}
    ]
    LINKS_CACHE[cache_key] = links
    return links


def build_hundred_catalog():
    catalog = []
    seen = set()
    for app_id, title, size_gb, real_rating, tags in CURATED_100_GAMES[:100]:
        key = title.lower()
        if key in seen:
            continue
        seen.add(key)
        catalog.append({
            "id": slugify(title) or f"steam-{app_id}",
            "steam_app_id": app_id,
            "title": title,
            "description": f"{title} — o'yin haqida ma'lumot, kadrlar va yuklab olish sahifalari.",
            "release_date": "—",
            "size": size_gb,
            "rating": real_rating,
            "is_popular": True,
            "is_new": False,
            "cover": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{app_id}/header.jpg",
            "screenshots": [],
            "tags": tags,
            "min_specs": {"cpu": "Intel Core i3 / AMD Ryzen 3", "gpu": "NVIDIA GTX 750 Ti / AMD RX 550", "ram": "8 GB"},
            "max_specs": {"cpu": "Intel Core i5 / AMD Ryzen 5", "gpu": "NVIDIA GTX 1060 / AMD RX 580", "ram": "16 GB"},
            "links": []
        })
    return catalog


HUNDRED_CATALOG = build_hundred_catalog()
KNOWN_SIZE_MAP = {g["title"].lower(): g["size"] for g in HUNDRED_CATALOG}
KNOWN_RATING_MAP = {g["title"].lower(): g["rating"] for g in HUNDRED_CATALOG}


def steam_item_to_game(item, tags=None):
    app_id = item.get("id")
    real_title = item.get("name") or "O'yin"
    cover = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{app_id}/header.jpg" if app_id else (item.get("tiny_image") or "")
    known_size = KNOWN_SIZE_MAP.get(real_title.lower(), "Ochib ko'ring")
    known_rating = KNOWN_RATING_MAP.get(real_title.lower(), "—")

    return {
        "id": slugify(real_title) or f"steam-{app_id}",
        "steam_app_id": app_id,
        "title": real_title,
        "description": f"{real_title} — o'yin haqida ma'lumot va yuklab olish sahifalari.",
        "release_date": "—",
        "size": known_size,
        "rating": known_rating,
        "is_popular": False,
        "is_new": False,
        "cover": cover,
        "screenshots": [],
        "tags": tags or ["action"],
        "min_specs": {"cpu": "Intel Core i3 / AMD Ryzen 3", "gpu": "NVIDIA GTX 750 Ti / AMD RX 550", "ram": "8 GB"},
        "max_specs": {"cpu": "Intel Core i5 / AMD Ryzen 5", "gpu": "NVIDIA GTX 1060 / AMD RX 580", "ram": "16 GB"},
        "links": []
    }


def enrich_full_game(game):
    title = game.get("title", "")
    app_id = game.get("steam_app_id")

    if not app_id and game.get("cover"):
        m = re.search(r"/apps/(\d+)/", game["cover"])
        if m:
            app_id = int(m.group(1))

    if not app_id and title:
        items = search_steam_items(title, limit=1)
        if items:
            app_id = items[0].get("id")
            if app_id and not game.get("cover"):
                game["cover"] = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{app_id}/header.jpg"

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

            current_sz = game.get("size") or "Hali e'lon qilinmagan"
            min_s, rec_s, parsed_sz = parse_steam_specs_and_size(details.get("pc_requirements"), fallback_size=current_sz)
            game["min_specs"] = min_s
            game["max_specs"] = rec_s
            if "GB" in parsed_sz or "MB" in parsed_sz:
                game["size"] = parsed_sz

        if not game.get("rating") or game.get("rating") == "—":
            real_r = fetch_steam_real_rating(app_id, details=details)
            if real_r != "—":
                game["rating"] = real_r

    game["links"] = resolve_all_links(title, steam_app_id=app_id)
    return game


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/premieres")
def api_premieres():
    premieres = []
    seen = set()
    try:
        data = fetch_json("https://store.steampowered.com/api/featuredcategories/?l=english&cc=US", timeout=5)
        for cat_key in ("top_sellers", "new_releases", "coming_soon"):
            items = data.get(cat_key, {}).get("items", [])
            for it in items:
                aid = it.get("id")
                name = (it.get("name") or "").strip()
                if not aid or not name or not is_likely_game_title(name):
                    continue
                if name.lower() in seen:
                    continue
                seen.add(name.lower())
                badge = "TEZ KUNDA" if cat_key == "coming_soon" else "PREMYERA"
                premieres.append({
                    "id": slugify(name) or f"steam-{aid}",
                    "steam_app_id": aid,
                    "title": name,
                    "badge": badge,
                    "subtitle": "Steam’da yangi premyera",
                    "cover": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{aid}/capsule_616x353.jpg"
                })
                if len(premieres) >= 6:
                    break
            if len(premieres) >= 6:
                break
    except Exception:
        pass

    if len(premieres) < 6:
        for fb in FALLBACK_PREMIERES:
            if fb["title"].lower() not in seen:
                premieres.append({
                    "id": slugify(fb["title"]),
                    "steam_app_id": fb["steam_app_id"],
                    "title": fb["title"],
                    "badge": fb["badge"],
                    "subtitle": fb["subtitle"],
                    "cover": fb["cover"]
                })
                seen.add(fb["title"].lower())
            if len(premieres) >= 6:
                break

    return jsonify(premieres[:6])


@app.route("/api/games")
def api_games():
    return jsonify(HUNDRED_CATALOG)


@app.route("/api/game-details")
def api_game_details():
    title = request.args.get("title", "").strip()
    gid = request.args.get("id", "").strip()
    app_id = request.args.get("app_id", "").strip()

    for g in HUNDRED_CATALOG:
        if (gid and g.get("id") == gid) or (title and g.get("title", "").lower() == title.lower()):
            return jsonify(enrich_full_game(dict(g)))

    base = {
        "id": gid or slugify(title),
        "steam_app_id": int(app_id) if app_id.isdigit() else None,
        "title": title,
        "description": f"{title} — o'yin haqida ma'lumot va yuklab olish sahifalari.",
        "release_date": "—",
        "size": KNOWN_SIZE_MAP.get(title.lower(), "Hali e'lon qilinmagan"),
        "rating": KNOWN_RATING_MAP.get(title.lower(), "—"),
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
        return jsonify(HUNDRED_CATALOG)

    tags = [t.strip().lower() for t in raw_tags.split(",") if t.strip()]
    results = []
    seen = set()

    queries = []
    for t in tags:
        queries.extend(TAG_SEARCH_TERMS.get(t, [t]))

    for q_term in queries:
        for item in search_steam_items(q_term, limit=25):
            title = item.get("name", "").strip()
            if title and title.lower() not in seen:
                results.append(steam_item_to_game(item, tags=tags))
                seen.add(title.lower())
            if len(results) >= 100:
                break
        if len(results) >= 100:
            break

    if len(results) < 100:
        for g in HUNDRED_CATALOG:
            if any(t in [x.lower() for x in g.get("tags", [])] for t in tags):
                if g["title"].lower() not in seen:
                    results.append(g)
                    seen.add(g["title"].lower())
                if len(results) >= 100:
                    break

    return jsonify(results[:100])


@app.route("/api/suggest")
def api_suggest():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])

    q_lower = q.lower()
    suggestions = []
    seen = set()

    for g in HUNDRED_CATALOG:
        title = g.get("title", "")
        if q_lower in title.lower() and title.lower() not in seen:
            suggestions.append({
                "id": g.get("id"),
                "title": title,
                "cover": g.get("cover", ""),
                "app_id": g.get("steam_app_id", "")
            })
            seen.add(title.lower())
        if len(suggestions) >= 5:
            break

    if len(suggestions) < 8:
        for item in search_steam_items(q, limit=8):
            title = item.get("name", "").strip()
            if title and title.lower() not in seen:
                suggestions.append({
                    "id": slugify(title),
                    "title": title,
                    "cover": item.get("tiny_image", ""),
                    "app_id": item.get("id", "")
                })
                seen.add(title.lower())
            if len(suggestions) >= 8:
                break

    return jsonify(suggestions)


@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify(HUNDRED_CATALOG)

    q_lower = q.lower()
    results = []
    seen = set()

    for g in HUNDRED_CATALOG:
        if q_lower in g.get("title", "").lower():
            results.append(g)
            seen.add(g.get("title", "").lower())

    for item in search_steam_items(q, limit=20):
        title = item.get("name", "").strip()
        if title and title.lower() not in seen:
            results.append(steam_item_to_game(item))
            seen.add(title.lower())

    if not results:
        results.append({
            "id": slugify(q),
            "title": q,
            "description": f"{q} — o'yin haqida ma'lumot va yuklab olish sahifalari.",
            "release_date": "—",
            "size": "Hali e'lon qilinmagan",
            "rating": "—",
            "cover": "",
            "screenshots": [],
            "tags": ["action"],
            "min_specs": {"cpu": "Intel Core i3 / AMD Ryzen 3", "gpu": "NVIDIA GTX 750 Ti", "ram": "8 GB"},
            "max_specs": {"cpu": "Intel Core i5 / AMD Ryzen 5", "gpu": "NVIDIA GTX 1060", "ram": "16 GB"},
            "links": []
        })

    return jsonify(results)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
