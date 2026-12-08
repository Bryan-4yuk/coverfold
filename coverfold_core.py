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
import csv, ctypes, hashlib, io, json, os, re, shutil, sys, time, urllib.parse, urllib.request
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


_MEDIA = "id format episodes seasonYear countryOfOrigin title{english romaji} synonyms siteUrl coverImage{extraLarge large}"
_SERIES_FORMATS = ("TV", "TV_SHORT", "ONA")


def _anilist(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    return json.loads(_get("https://graphql.anilist.co", body, {"Content-Type": "application/json", "Accept": "application/json"}))["data"]


def _anilist_result(m):
    img = m["coverImage"]["extraLarge"] or m["coverImage"]["large"]
    fmt = (m["format"] or "").replace("_", " ").title().replace("Tv", "TV").replace("Ova", "OVA").replace("Ona", "ONA")
    kind = {"CN": "Donghua", "KR": "Korean animation"}.get(m["countryOfOrigin"], "Anime")
    return {"source": "AniList", "id": str(m["id"]),
            "title": m["title"]["english"] or m["title"]["romaji"], "alt": m["title"]["romaji"],
            "year": m["seasonYear"], "type": f"{kind} {fmt}".strip() + (f" · {m['episodes']} ep" if m["episodes"] else ""),
            "page": m["siteUrl"], "thumb": img, "full": img}


def anilist_season(query, n):
    """Season n (>= 2) of a show, found the way a fan would: take the first season, then follow its
    SEQUEL links (TV/ONA seasons count; a film in between is stepped over). Works when season 2 has its
    own name, e.g. SNAFU -> 'SNAFU TOO!'. Returns a result marked seq=n, or None."""
    qn = re.sub(r"[^a-z0-9]", "", query.lower())
    d = _anilist("""query($s:String){ Page(perPage:6){ media(search:$s, type:ANIME, sort:SEARCH_MATCH,
                 format_in:[TV,TV_SHORT,ONA]){ %s } } }""" % _MEDIA, {"s": query})
    cands = d["Page"]["media"]
    if not cands:
        return None
    norm = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
    base = next((m for m in cands if qn in {norm(m["title"]["english"]), norm(m["title"]["romaji"])}
                 | {norm(x) for x in m.get("synonyms") or []}), None)
    if not base:
        return None
    cur, season, hops = base, 1, 0
    while season < n and hops < 12:
        hops += 1
        rel = _anilist("""query($id:Int){ Media(id:$id){ relations{ edges{ relationType node{ %s } } } } }""" % _MEDIA,
                       {"id": int(cur["id"])})["Media"]["relations"]["edges"]
        seqs = [e["node"] for e in rel if e["relationType"] == "SEQUEL"]
        if not seqs:
            return None
        tv = [s for s in seqs if s["format"] in _SERIES_FORMATS]
        cur = tv[0] if tv else seqs[0]
        if cur["format"] in _SERIES_FORMATS:
            season += 1
    if season != n or not (cur["coverImage"]["extraLarge"] or cur["coverImage"]["large"]):
        return None
    r = _anilist_result(cur)
    named = {_season_of(r["title"]), _season_of(r.get("alt"))} - {1}
    if named and n not in named:     # the chain went through split cours ('Part 2'): don't trust it
        return None
    r["seq"] = n
    return r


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


# ---------------------------------------------------------------- free fallbacks (no keys, no sign-in)
def search_tvmaze(query, limit=6):
    """TVmaze: TV series posters. Open API, no key."""
    d = json.loads(_get(f"https://api.tvmaze.com/search/shows?q={urllib.parse.quote(query)}"))
    out = []
    for it in d[:limit]:
        s = it["show"]; img = (s.get("image") or {})
        if not img.get("original"):
            continue
        out.append({"source": "TVmaze", "id": str(s["id"]), "title": s["name"], "alt": "",
                    "year": int(s["premiered"][:4]) if s.get("premiered") else None,
                    "type": "Series" + (f" · {s['type']}" if s.get("type") and s["type"] != "Scripted" else ""),
                    "page": s["url"], "thumb": img.get("medium") or img["original"], "full": img["original"]})
    return out


def search_kitsu(query, limit=6):
    """Kitsu: a second anime database. Open API, no key."""
    d = json.loads(_get(f"https://kitsu.io/api/edge/anime?filter%5Btext%5D={urllib.parse.quote(query)}&page%5Blimit%5D={limit}",
                        headers={"Accept": "application/vnd.api+json"}))
    out = []
    for it in d.get("data", []):
        a = it["attributes"]; img = a.get("posterImage") or {}
        if not img.get("original"):
            continue
        titles = a.get("titles") or {}
        sub = {"TV": "TV", "movie": "Movie", "OVA": "OVA", "ONA": "ONA", "special": "Special"}.get(a.get("subtype"), a.get("subtype") or "")
        out.append({"source": "Kitsu", "id": it["id"], "title": titles.get("en") or a["canonicalTitle"],
                    "alt": titles.get("en_jp") or a["canonicalTitle"],
                    "year": int(a["startDate"][:4]) if a.get("startDate") else None,
                    "type": f"Anime {sub}".strip() + (f" · {a['episodeCount']} ep" if a.get("episodeCount") else ""),
                    "page": f"https://kitsu.app/anime/{a['slug']}", "thumb": img.get("medium") or img["original"],
                    "full": img.get("original")})
    return out


def search_wikipedia(query, limit=5):
    """Wikipedia: the poster in the article's infobox. Open API, no key. Small images, so a last resort."""
    d = json.loads(_get("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": query, "gsrlimit": limit,
        "prop": "pageimages|description", "piprop": "original|thumbnail", "pithumbsize": 300, "pilicense": "any"})))
    out = []
    for pg in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 99)):
        o = pg.get("original") or {}
        if not o.get("source") or o.get("height", 0) < o.get("width", 1) * 1.2:   # posters only, not logos/maps
            continue
        desc = pg.get("description", "")
        if not re.search(r"\b(film|movie|series|anime|season|miniseries|sitcom|show|television|documentary|OVA|cartoon|animated)\b", desc, re.I):
            continue   # people, places, bands... are not covers
        y = re.search(r"\b(19\d\d|20\d\d)\b", desc)
        out.append({"source": "Wikipedia", "id": str(pg["pageid"]), "title": re.sub(r"\s*\((?:\d{4} )?(?:film|TV series|miniseries|anime)\)$", "", pg["title"]),
                    "alt": pg["title"], "year": int(y.group(1)) if y else None, "type": desc[:60] or "Poster",
                    "page": "https://en.wikipedia.org/?curid=" + str(pg["pageid"]),
                    "thumb": (pg.get("thumbnail") or o)["source"], "full": o["source"]})
    return out


# ---------------------------------------------------------------- built-in covers (shipped inside the app)
COVERS_DIR = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "ui", "covers")
_covers = None


def builtin_covers():
    global _covers
    if _covers is None:
        try:
            _covers = json.load(open(os.path.join(COVERS_DIR, "covers.json"), encoding="utf-8"))
        except Exception:
            _covers = []
    return _covers


def builtin_match(name, everything=False):
    """Our own nature covers for personal folders ('Grandma 70th Birthday Videos' -> Birthdays, Family, Videos).
    Matching ones first; with everything=True the rest follow."""
    words = set(re.findall(r"[a-z0-9]+", name.lower()))
    joined = name.lower()
    scored = []
    for i, c in enumerate(builtin_covers()):
        hits = sum(1 for k in c["keywords"] if (k in words) or ("-" in k and k.replace("-", " ") in joined)
                   or (len(k) > 4 and k.endswith("s") and k[:-1] in words))
        if hits or everything:
            scored.append((-hits, i, c))
    out = []
    for neg, i, c in sorted(scored):
        out.append({"source": "Coverfold", "id": c["id"], "title": c["label"], "alt": "", "year": None,
                    "type": "Built-in cover · nature photo", "page": c["page"], "builtin": True, "hits": -neg,
                    "thumb": f"covers/{c['id']}.jpg", "full": "builtin:" + c["id"],
                    "credit": f"{c['photo']} by {c['author']} ({c['license']})"})
    return out


def detect_season(name):
    """'Frieren - Season 2 [1080p]' -> 2, 'Show S03' -> 3, 'Scandal S01-S07' -> None (a range)."""
    if re.search(r"\bS\d{1,2}\s*-\s*S?\d{1,2}\b", name, re.I):
        return None
    m = re.search(r"\b(?:season|saison)\s*(\d{1,2})\b|\bS(\d{1,2})(?!\d)(?:E\d+)?\b|\b(\d)(?:st|nd|rd|th)\s+season\b", name, re.I)
    n = next((int(g) for g in (m.groups() if m else ()) if g), None)
    return n if n and n > 1 else None


_ROMAN = {"ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8}


def _season_of(title):
    t = (title or "").lower()
    rm = re.search(r"\b(ii|iii|iv|vi|vii|viii)\b(?=\s*(?:$|:|-))", t)
    if rm:
        return _ROMAN[rm.group(1)]
    m = re.search(r"season\s*(\d{1,2})|(\d{1,2})(?:st|nd|rd|th)\s+season|\bpart\s*(\d)\b|\b(?:s)(\d{1,2})\b", t)
    return next((int(g) for g in (m.groups() if m else ()) if g), 1)


def rank(results, query, year=None, season=None, kind=None):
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
        if season and r.get("seq") == season:   # found through the show's own sequel chain
            s = max(s, 100) + 120
        if year and r.get("year") and str(r["year"]) == str(year):
            s += 60
        if season:
            seasons = {_season_of(r["title"]), _season_of(r.get("alt"))}
            if season in seasons and r.get("seq") != season:
                s += 120
            if (r.get("source") == "IMDb" and r.get("type") in ("Series", "Mini-series")):
                s += 30   # the show's own poster is a fair fallback for any season
        typ = (r.get("type") or "").lower()
        if kind == "ova":   # a real OVA beats a special, which beats a web short (ONA)
            s += 120 if "ova" in typ else 110 if "special" in typ else 70 if "ona" in typ else 0
        if re.search(r"\b(cm|pv|trailer|teaser|commercial|recap|music video|picture drama)\b", (r["title"] or "").lower()):
            s -= 200   # promos are never the cover you want
        if kind == "movie" and any(k in typ for k in ("movie", "film")):
            s += 120
        if kind == "series":   # the folder has season sub-folders, so it is a show, not a film
            if any(k in typ for k in ("tv", "series", "ona")):
                s += 60
            elif any(k in typ for k in ("movie", "film")):
                s -= 60
        return -s
    for r in results:
        r["score"] = -score(r)
    return sorted(results, key=lambda r: -r["score"])


def confidence(results, year=None, season=None, kind=None):
    """'sure' when the top result is an exact title match that also fits the year/season we know, else 'check'.
    'suggest' when the best we have is one of our own built-in covers (never applied without the user)."""
    if not results:
        return "none"
    if results[0].get("builtin"):
        return "suggest"
    s = results[0].get("score", 0)
    need = (160 if season or kind in ('ova', 'movie') else 160 if kind == 'series' else 100) + (60 if year else 0)   # '<title> Season N' / '<title> OVA' is the right hit
    if s < need:
        return "check"
    if not year and not kind:  # same exact title from different years (remakes, other films) -> let the user look
        years = {r.get("year") for r in results if r.get("score", 0) >= need and r.get("year")}
        if len(years) > 1 and not season:
            return "check"
    return "sure"


def search(query, year=None, mode="all", limit=6, season=None, kind=None):
    """mode: all | anime | film | ours. Returns (results, errors).
    AniList + IMDb first; when neither has the exact title, free fallbacks (TVmaze, Kitsu, Wikipedia) are asked;
    folders that sound personal (birthday, family, photos...) also get our built-in covers."""
    if mode == "ours":
        return builtin_match(query, everything=True), []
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
    if season and mode in ("all", "anime") and kind != "ova":
        try:
            hit = anilist_season(query, season)
        except Exception:
            hit = None
        if hit:
            results = [r for r in results if not (r["source"] == "AniList" and r["id"] == hit["id"])] + [hit]
    ranked = rank(results, query, year, season, kind)
    if not ranked or ranked[0]["score"] < 100:          # no exact title: ask the free fallbacks
        extra = []
        for name, fn, ok in (("TVmaze", search_tvmaze, mode in ("all", "film") and kind != "ova"),
                             ("Kitsu", search_kitsu, mode in ("all", "anime")),
                             ("Wikipedia", search_wikipedia, True)):
            if ok:
                try:
                    extra += fn(query)
                except Exception as e:
                    errors.append(f"{name}: {e}")
        stop = {"the", "and", "of", "a", "an", "in", "on", "to", "season", "part", "videos", "video", "photos", "movie", "film"}
        qw = {w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) > 2 and w not in stop}
        extra = [r for r in extra if qw & set(re.findall(r"[a-z0-9]+", ((r["title"] or "") + " " + (r.get("alt") or "")).lower()))]
        seen = {(r["title"] or "").lower() + str(r.get("year")) for r in results}
        results += [r for r in extra if (r["title"] or "").lower() + str(r.get("year")) not in seen]
        ranked = rank(results, query, year, season, kind)
    ranked = ranked[: max(limit, 1) * (2 if mode == "all" else 1)]
    ours = builtin_match(query)
    weak = not ranked or ranked[0]["score"] < 100 or (year and str(ranked[0].get("year")) != str(year))
    if ours and weak:
        ranked = ours[:4] + ranked                       # sounds personal and no real title: our covers first
    elif not ranked:
        ranked = builtin_match(query, everything=True)[:8]
    if ranked and all(r.get("builtin") for r in ranked):   # only our covers: show the whole set, best fits first
        ranked = builtin_match(query, everything=True)
    elif ours:
        ranked = ranked + ours[:2]
    return ranked, errors


def fetch_image(url):
    if url.startswith("builtin:"):
        return Image.open(os.path.join(COVERS_DIR, url[8:] + ".jpg")).convert("RGB")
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


SUBFOLDER_RX = re.compile(r"^(S\d{1,2}|Season\s*\d{1,2}|Saison\s*\d{1,2}|OVAs?|ONAs?|Specials?|Extras?|Movies?|Films?|"
                          r"Movies? & Specials|S\d{1,2}\s+OVA)$", re.I)


def has_cover(folder):
    """True only when Explorer will really show a custom icon: desktop.ini names an icon file that exists.
    A stray folder.ico without desktop.ini (or a broken ini) does not count."""
    ini = os.path.join(folder, "desktop.ini")
    if not os.path.isfile(ini):
        return False
    raw = open(ini, "rb").read()
    for enc in ("utf-16", "utf-8-sig", "mbcs"):
        try:
            text = raw.decode(enc)
            if "[" in text:
                break
        except Exception:
            continue
    else:
        return False
    m = re.search(r"^\s*(?:IconResource|IconFile)\s*=\s*([^,\r\n]+)", text, re.I | re.M)
    if not m:
        return False
    icon = os.path.expandvars(m.group(1).strip().strip('"'))
    return os.path.isfile(icon if os.path.isabs(icon) else os.path.join(folder, icon))


def season_subfolders(folder):
    try:
        return [os.path.join(folder, d) for d in sorted(os.listdir(folder))
                if os.path.isdir(os.path.join(folder, d)) and SUBFOLDER_RX.match(d.strip())]
    except OSError:
        return []


def subfolder_role(name):
    """How a sub-folder of a title should get its cover:
    ('season', n) own search for season n (n >= 2) | ('ova', None) own search for the OVA/Special |
    ('inherit', None) same cover as the title (S1, Movies, Extras...)"""
    n = name.strip()
    m = re.match(r"^(?:S|Season\s*|Saison\s*)(\d{1,2})$", n, re.I)
    if m:
        k = int(m.group(1))
        return ("season", k) if k >= 2 else ("inherit", None)
    if re.match(r"^(S\d{1,2}\s+)?(OVAs?|ONAs?|Specials?)$", n, re.I):
        sm = re.match(r"^S(\d{1,2})", n, re.I)
        return ("ova", int(sm.group(1)) if sm and int(sm.group(1)) >= 2 else None)
    return ("inherit", None)


def list_library(root):
    """Title folders directly inside `root` (skips hidden, system and tool folders)."""
    out = []
    for d in sorted(os.listdir(root), key=str.lower):
        p = os.path.join(root, d)
        if not os.path.isdir(p) or d.startswith((".", "_", "$")) or d.lower() in ("system volume information", "recycler"):
            continue
        a = _attrs(p) or 0
        if a & _HIDDEN:
            continue
        name, year = clean_name(d)
        out.append({"path": p, "name": d, "query": name, "year": year, "season": detect_season(d),
                    "has_cover": has_cover(p),
                    "subs": [{"path": s, "name": os.path.basename(s), "role": subfolder_role(os.path.basename(s))[0],
                              "season": subfolder_role(os.path.basename(s))[1],
                              "has_cover": has_cover(s)}
                             for s in season_subfolders(p)]})
    return out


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
    if result.get("builtin"):
        tip = f"{result['title']} - Coverfold built-in cover (photo: {result.get('credit', '')})"
    else:
        tip = f"{result['title']}{' (%s)' % result['year'] if result.get('year') else ''} - cover from {result['source']} via Coverfold"
    text = ("[.ShellClassInfo]\r\nIconResource=folder.ico,0\r\nIconFile=folder.ico\r\nIconIndex=0\r\n"
            f"InfoTip={tip}\r\n"
            f"[ViewState]\r\nMode=\r\nVid=\r\nFolderType={'Generic' if result.get('builtin') else 'Videos'}\r\n")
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