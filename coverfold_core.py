"""Coverfold engine: search official covers, build a Windows folder icon, apply it portably.

Sources (no account or key needed):
  AniList  - anime (official key visual / cover)   https://anilist.co
  IMDb     - films and series (primary poster)     https://www.imdb.com

How a folder gets its cover (same format as the E:\\BRYAN library):
  <folder>\\folder.ico   hidden+system, every size 16..256 px
  <folder>\\desktop.ini  hidden+system, IconResource=folder.ico,0  (relative: works on any PC / drive letter)
  <folder>               read-only flag on (that is what tells Explorer to read desktop.ini)
Videos are never opened, moved or changed.
"""
import csv, ctypes, hashlib, io, json, os, re, shutil, time, urllib.parse, urllib.request
from datetime import datetime
from PIL import Image, ImageDraw, ImageFilter

UA = {"User-Agent": "Mozilla/5.0 Coverfold/1.0"}
SIZES = [256, 128, 96, 64, 48, 40, 32, 24, 20, 16]

# ---------------------------------------------------------------- folder name -> search text
_TAGS = r"""(2160p|1080p|720p|480p|360p|4k|uhd|hdr|web[- ]?rip|web[- ]?dl|webrip|blu[- ]?ray|brrip|bdrip|dvdrip|hdtv|tvrip|
x264|x265|h264|h265|hevc|aac|ac3|ddp?5\.1|10bit|nf|amzn|dsnp|hmax|yify|yts|galaxytv|tgx|rarbg|complete|vostfr|multi|dual audio|
re-webrip|re-tvrip|re-blurip|proper|repack|extended|remastered|subbed|dubbed|eng|english)"""
_TAG_RX = re.compile(r"\b" + _TAGS + r"\b", re.I | re.X)


def clean_name(name: str):
    """'Breach (2026) [720p] [WEBRip] [YTS.GG]' -> ('Breach', '2026')."""
    s = re.sub(r"\[[^\]]*\]|\{[^}]*\}", " ", name)
    year = None
    m = re.search(r"(?<!\d)(19[3-9]\d|20[0-4]\d)(?!\d)", s)
    if m:
        year = m.group(1)
    s = re.sub(r"\((?:[^)]*)\)", " ", s)                       # (2026), (2012-), (360p ...)
    s = re.sub(r"\bS\d{1,2}(?:\s*-\s*S?\d{1,2})?(?:E\d{1,3})?\b", " ", s, flags=re.I)   # S01, S01-S07, S01E02
    s = re.sub(r"\b(season|saison|part)\s*\d+\b", " ", s, flags=re.I)
    if year:
        s = re.sub(r"(?<!\d)" + year + r"(?!\d)", " ", s)
    s = s.replace(".", " ").replace("_", " ")
    s = _TAG_RX.sub(" ", s)
    s = re.sub(r"\s+-\s*$|^\s*-\s+", " ", s)
    s = re.sub(r"\s{2,}", " ", s).strip(" -")
    return s, year


# ---------------------------------------------------------------- web
def _get(url, data=None, headers=None, timeout=25):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def search_anilist(query, limit=8):
    q = """query($s:String,$n:Int){ Page(perPage:$n){ media(search:$s, type:ANIME, sort:SEARCH_MATCH){
      id format episodes seasonYear countryOfOrigin title{english romaji} siteUrl coverImage{extraLarge large} } } }"""
    body = json.dumps({"query": q, "variables": {"s": query, "n": limit}}).encode()
    d = json.loads(_get("https://graphql.anilist.co", body, {"Content-Type": "application/json", "Accept": "application/json"}))
    out = []
    for m in d["data"]["Page"]["media"]:
        img = m["coverImage"]["extraLarge"] or m["coverImage"]["large"]
        if not img:
            continue
        fmt = (m["format"] or "").replace("_", " ").title().replace("Tv", "TV").replace("Ova", "OVA").replace("Ona", "ONA")
        kind = {"CN": "Donghua", "KR": "Korean animation"}.get(m["countryOfOrigin"], "Anime")
        out.append({
            "source": "AniList", "id": str(m["id"]),
            "title": m["title"]["english"] or m["title"]["romaji"], "alt": m["title"]["romaji"],
            "year": m["seasonYear"], "type": f"{kind} {fmt}".strip() + (f" · {m['episodes']} ep" if m["episodes"] else ""),
            "page": m["siteUrl"], "thumb": img, "full": img,
        })
    return out


_IMDB_KINDS = {"movie": "Film", "tvMovie": "TV film", "tvSeries": "Series", "tvMiniSeries": "Mini-series",
               "video": "Video", "tvSpecial": "TV special", "short": "Short"}


def _imdb_resize(url, width):
    return re.sub(r"\._V1_.*?\.(jpg|png)$", rf"._V1_SX{width}.\1", url) if "._V1_" in url else url


def search_imdb(query, limit=8):
    q = query.lower().strip()
    d = json.loads(_get(f"https://v3.sg.media-imdb.com/suggestion/x/{urllib.parse.quote(q)}.json"))
    out = []
    for it in d.get("d", []):
        if not str(it.get("id", "")).startswith("tt") or "i" not in it:
            continue
        kind = _IMDB_KINDS.get(it.get("qid"), it.get("q") or "Title")
        if it.get("qid") in ("videoGame", "podcastSeries", "podcastEpisode", "musicVideo"):
            continue
        url = it["i"]["imageUrl"]
        out.append({
            "source": "IMDb", "id": it["id"], "title": it.get("l"), "alt": it.get("s", ""),
            "year": it.get("y"), "type": kind, "page": f"https://www.imdb.com/title/{it['id']}/",
            "thumb": _imdb_resize(url, 300), "full": _imdb_resize(url, 1000),
        })
        if len(out) >= limit:
            break
    return out


def detect_season(name):
    """'Frieren - Season 2 [1080p]' -> 2, 'Show S03' -> 3, 'Scandal S01-S07' -> None (a range)."""
    if re.search(r"\bS\d{1,2}\s*-\s*S?\d{1,2}\b", name, re.I):
        return None
    m = re.search(r"\b(?:season|saison)\s*(\d{1,2})\b|\bS(\d{1,2})(?!\d)(?:E\d+)?\b|\b(\d)(?:st|nd|rd|th)\s+season\b", name, re.I)
    n = next((int(g) for g in (m.groups() if m else ()) if g), None)
    return n if n and n > 1 else None


def _season_of(title):
    t = (title or "").lower()
    m = re.search(r"season\s*(\d{1,2})|(\d{1,2})(?:st|nd|rd|th)\s+season|\bpart\s*(\d)\b|\b(?:s)(\d{1,2})\b", t)
    return next((int(g) for g in (m.groups() if m else ()) if g), 1)


def rank(results, query, year=None, season=None):
    """Best guess first: exact title, then season (from the folder name), then year match, then source order."""
    qn = re.sub(r"[^a-z0-9]", "", query.lower())

    def score(r):
        s = 0
        for t in (r["title"], r.get("alt")):
            tn = re.sub(r"[^a-z0-9]", "", (t or "").lower())
            if tn == qn:
                s = max(s, 100)
            elif qn and (tn.startswith(qn) or qn in tn):
                s = max(s, 40)
        if year and r.get("year") and str(r["year"]) == str(year):
            s += 60
        if season:
            seasons = {_season_of(r["title"]), _season_of(r.get("alt"))}
            if season in seasons:
                s += 120
            if (r.get("source") == "IMDb" and r.get("type") in ("Series", "Mini-series")):
                s += 30   # the show's own poster is a fair fallback for any season
        return -s
    return sorted(results, key=score)


def search(query, year=None, mode="all", limit=6, season=None):
    """mode: all | anime | film. Returns (results, errors)."""
    results, errors = [], []
    jobs = []
    if mode in ("all", "anime"):
        jobs.append(("AniList", search_anilist))
    if mode in ("all", "film"):
        jobs.append(("IMDb", search_imdb))
    for name, fn in jobs:
        try:
            results += fn(query, 8)
        except Exception as e:  # keep the other source working
            errors.append(f"{name}: {e}")
    return rank(results, query, year, season)[: max(limit, 1) * (2 if mode == "all" else 1)], errors


def fetch_image(url):
    return Image.open(io.BytesIO(_get(url, timeout=40))).convert("RGB")


# ---------------------------------------------------------------- icon
def _render(poster, size):
    work = size * 4
    canvas = Image.new("RGBA", (work, work), (0, 0, 0, 0))
    pad = int(work * (0.02 if size >= 48 else 0.0))
    shadow = int(work * 0.02) if size >= 48 else 0
    box = work - 2 * pad - shadow
    scale = min(box / poster.width, box / poster.height)
    w, h = max(1, round(poster.width * scale)), max(1, round(poster.height * scale))
    img = poster.resize((w, h), Image.LANCZOS).convert("RGBA")
    x, y = (work - w) // 2 - shadow // 2, (work - h) // 2 - shadow // 2
    radius = int(min(w, h) * 0.06)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    if shadow:
        sh = Image.new("RGBA", (work, work), (0, 0, 0, 0))
        sm = Image.new("L", (w, h), 0)
        ImageDraw.Draw(sm).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=110)
        sh.paste((0, 0, 0, 255), (x + shadow, y + shadow), sm)
        canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(work * 0.012)))
    canvas.paste(img, (x, y), mask)
    out = canvas.resize((size, size), Image.LANCZOS)
    if size <= 48:
        out = out.filter(ImageFilter.UnsharpMask(radius=0.6, percent=60, threshold=2))
    return out


def build_icon(poster, dst):
    frames = [_render(poster, s) for s in SIZES]
    frames[0].save(dst, format="ICO", sizes=[(s, s) for s in SIZES], append_images=frames[1:])


# ---------------------------------------------------------------- apply to a folder
_HIDDEN, _SYSTEM, _READONLY, _NORMAL = 0x2, 0x4, 0x1, 0x80
_k32 = ctypes.windll.kernel32 if os.name == "nt" else None


def _attrs(path):
    a = _k32.GetFileAttributesW(str(path))
    return None if a == 0xFFFFFFFF else a


def _set_attrs(path, value):
    if not _k32.SetFileAttributesW(str(path), value):
        raise OSError(f"Windows refused to change attributes of {path} (error {ctypes.GetLastError()})")


def _unlock_file(path):
    if os.path.exists(path):
        _set_attrs(path, _NORMAL)


def _safe_name(s):
    return re.sub(r'[<>:"/\\|?*]+', " ", s).strip()[:80] or "cover"


def refresh_explorer(folder):
    """Make Explorer redraw the folder now (also beats a stale thumbnail cache)."""
    try:
        os.utime(folder, None)
    except OSError:
        pass
    if os.name == "nt":
        sh = ctypes.windll.shell32
        sh.SHChangeNotify(0x00002000, 0x0005, ctypes.c_wchar_p(folder), None)                 # UPDATEITEM
        sh.SHChangeNotify(0x00001000, 0x0005, ctypes.c_wchar_p(os.path.dirname(folder)), None)  # UPDATEDIR parent
        sh.SHChangeNotify(0x08000000, 0x0000, None, None)                                       # ASSOCCHANGED


def apply_cover(folder, result, poster, library=None):
    """Give `folder` the cover. `library` (optional) keeps master copies + a log. Returns a summary dict."""
    folder = os.path.abspath(folder)
    if not os.path.isdir(folder):
        raise FileNotFoundError(f"Folder not found: {folder}")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    ini, ico = os.path.join(folder, "desktop.ini"), os.path.join(folder, "folder.ico")
    key = f"{result['source'].lower()}-{result['id']}"

    # 1. back up whatever customisation was there (never lose the old one)
    backups = []
    if library:
        tag = hashlib.sha1(folder.lower().encode("utf-8")).hexdigest()[:8]
        bdir = os.path.join(library, "backup", "desktop-ini", f"{_safe_name(os.path.basename(folder))[:60]} [{tag}]")
    for p in (ini, ico):
        if os.path.exists(p):
            dst_dir = bdir if library else folder
            os.makedirs(dst_dir, exist_ok=True)
            b = os.path.join(dst_dir, f"{os.path.basename(p)}.{stamp}.bak")
            shutil.copy2(p, b)
            if not library:
                _set_attrs(b, _HIDDEN | _SYSTEM)
            backups.append(b)

    # 2. icon file
    tmp_ico = os.path.join(folder, f".coverfold-{stamp}.ico")
    build_icon(poster, tmp_ico)
    _unlock_file(ico)
    os.replace(tmp_ico, ico)

    # 3. desktop.ini (UTF-16, relative path only)
    _unlock_file(ini)
    text = ("[.ShellClassInfo]\r\nIconResource=folder.ico,0\r\nIconFile=folder.ico\r\nIconIndex=0\r\n"
            f"InfoTip={result['title']} ({result.get('year') or ''}) - cover from {result['source']} via Coverfold\r\n"
            "[ViewState]\r\nMode=\r\nVid=\r\nFolderType=Videos\r\n")
    with open(ini, "w", encoding="utf-16") as f:
        f.write(text)

    # 4. attributes
    _set_attrs(ini, _HIDDEN | _SYSTEM)
    _set_attrs(ico, _HIDDEN | _SYSTEM)
    fa = _attrs(folder) or 0x10
    _set_attrs(folder, fa | _READONLY)

    # 5. master copies + log in the Library Tools folder
    if library:
        for sub in ("artwork", "icons", "logs"):
            os.makedirs(os.path.join(library, sub), exist_ok=True)
        art = os.path.join(library, "artwork", f"{key}.jpg")
        if not os.path.exists(art):
            poster.save(art, quality=95)
        shutil.copy2(ico, os.path.join(library, "icons", f"{key}.ico"))
        _set_attrs(os.path.join(library, "icons", f"{key}.ico"), _NORMAL)
        log = os.path.join(library, "logs", "coverfold-log.csv")
        new = not os.path.exists(log)
        with open(log, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["time", "folder", "source", "id", "title", "year", "page", "image_url", "image_px", "backups"])
            w.writerow([datetime.now().isoformat(timespec="seconds"), folder, result["source"], result["id"],
                        result["title"], result.get("year") or "", result["page"], result["full"],
                        f"{poster.width}x{poster.height}", ";".join(backups)])

    refresh_explorer(folder)
    return {"folder": folder, "icon": ico, "backups": backups, "key": key}


# ---------------------------------------------------------------- where to keep the master copies
def suggest_library(folder):
    """Recommend a place for master copies + log.
    - an existing _LibraryTools / _Coverfold folder above the chosen folder (keeps one library per drive)
    - otherwise <drive>:\\_Coverfold on external / non-system drives (travels with the drive)
    - otherwise Pictures\\Coverfold on the PC's own drive"""
    folder = os.path.abspath(folder)
    p = folder
    while True:
        for name in ("_LibraryTools", "_Coverfold"):
            cand = os.path.join(p, name)
            if os.path.isdir(cand):
                return cand, "Found your existing library folder"
        parent = os.path.dirname(p)
        if parent == p:
            break
        p = parent
    drive = os.path.splitdrive(folder)[0]
    system = os.path.splitdrive(os.environ.get("SystemRoot", "C:\\Windows"))[0]
    if drive and drive.upper() != system.upper():
        return drive + "\\_Coverfold", "On the same drive, so covers travel with it"
    return os.path.join(os.path.expanduser("~"), "Pictures", "Coverfold"), "In your Pictures folder"


def remove_cover(folder):
    """Take the cover off (moves folder.ico/desktop.ini to hidden .bak files; videos untouched)."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for n in ("desktop.ini", "folder.ico"):
        p = os.path.join(folder, n)
        if os.path.exists(p):
            _unlock_file(p)
            b = os.path.join(folder, f"{n}.{stamp}.bak")
            os.replace(p, b)
            _set_attrs(b, _HIDDEN | _SYSTEM)
    a = _attrs(folder)
    if a is not None:
        _set_attrs(folder, a & ~_READONLY)
    refresh_explorer(folder)