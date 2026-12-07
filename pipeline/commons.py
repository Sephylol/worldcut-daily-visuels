"""Images d'illustration libres de droits depuis Wikimedia Commons (aucune clé nécessaire).
Licences retenues : domaine public, CC0, CC BY, CC BY-SA (crédit auteur + licence affiché à l'écran).
Usage: python3 commons.py "<mots-clés anglais>" <sortie_sans_extension>"""
import sys, re, time, json, html, urllib.request, urllib.error, urllib.parse
UA = {"User-Agent": "WorldcutDailyBot/1.0 (https://github.com/Sephylol/worldcut-daily-visuels) python-urllib"}
OK = re.compile(r"^(public domain|pd|cc0|cc by(-sa)? ?[0-9.]*)", re.I)
def _get(url, tries=3):
    import time
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1: raise
            time.sleep(15 * (k + 1))  # Wikimedia limite le débit : on patiente
def fetch(query, out_base, used=()):
    r = fetch_many(query, out_base, used, 1)
    return r[0] if r else (None, None, None)
def fetch_many(query, out_base, used=(), n=3):
    """Jusqu'à n images (une seule recherche) : liste de (chemin, crédit, pageid)."""
    res = []
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6", "gsrlimit": "25",
              "gsrsearch": f"{query} filetype:bitmap", "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": "1280"}
    try:
        pages = json.loads(_get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)))["query"]["pages"]
    except Exception as e:
        print("commons:", e, file=sys.stderr); return res
    for pg in sorted(pages.values(), key=lambda p: p.get("index", 99)):
        if str(pg["pageid"]) in used or not pg.get("imageinfo"): continue
        ii = pg["imageinfo"][0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        # pertinence : au moins la moitié des mots-clés dans le titre ou la description (la recherche Commons ratisse large)
        txt = (pg["title"] + " " + re.sub("<[^>]+>", " ", md.get("ImageDescription", {}).get("value", ""))).lower()
        words = [w for w in query.lower().split() if len(w) > 2]
        if words and sum(w.rstrip("s") in txt for w in words) * 2 < len(words): continue
        if re.search(r"portrait|headshot|official photo|president|minister|\bmaps?\b|atlas|diagram|karte|\bcarte\b|chart|logo|drawing|engraving", txt): continue  # pas de personnes identifiables
        if not OK.match(lic.strip()) or ii.get("mime") not in ("image/jpeg", "image/png"): continue
        if ii["width"] < 1200 or not (1.0 <= ii["width"] / ii["height"] <= 2.0): continue
        artist = re.sub("<[^>]+>", "", html.unescape(md.get("Artist", {}).get("value", "auteur inconnu"))).strip()
        artist = re.sub(r"\s+", " ", artist)
        if not artist or "unknown" in artist.lower(): artist = "auteur inconnu"
        artist = artist[:40]
        if ii.get("size", 0) > 15_000_000: continue
        p = f"{out_base}_{len(res)}.jpg"
        try:
            open(p, "wb").write(_get(ii["thumburl"]))  # miniature standard 1280 px (exigé par Wikimedia)
            from PIL import Image
            im = Image.open(p).convert("RGB"); im.thumbnail((1800, 1800)); im.save(p, quality=90)
        except Exception as e:
            print("commons download:", e, file=sys.stderr)
            if "429" in str(e): return res  # ne pas insister
            continue
        res.append((p, f"{artist} / Wikimedia Commons ({lic})", str(pg["pageid"])))
        if len(res) >= n: return res
        time.sleep(2)
    return res
if __name__ == "__main__":
    print(fetch(sys.argv[1], sys.argv[2]))
