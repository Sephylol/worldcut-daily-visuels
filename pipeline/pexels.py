"""Cherche une vidéo (ou à défaut une photo) libre de droits sur Pexels et la télécharge.
La clé est injectée par le proxy (Network secret sur api.pexels.com, en-tête Authorization)
ou lue dans la variable PEXELS_API_KEY.
Usage: python3 pexels.py "<mots-clés en anglais>" <sortie_sans_extension>  -> affiche le chemin + le crédit"""
import sys, os, json, urllib.request, urllib.parse
def _get(url):
    h = {"User-Agent": "worldcut-daily-pipeline"}
    if os.environ.get("PEXELS_API_KEY"): h["Authorization"] = os.environ["PEXELS_API_KEY"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r: return r.read()
def fetch(query, out_base, used=()):
    q = urllib.parse.quote(query)
    try:
        vids = json.loads(_get(f"https://api.pexels.com/videos/search?query={q}&per_page=10&size=medium"))["videos"]
    except Exception as e:
        print("pexels videos:", e, file=sys.stderr); vids = []
    for v in vids:
        if str(v["id"]) in used or v.get("duration", 0) < 6: continue
        files = [f for f in v["video_files"] if f.get("file_type") == "video/mp4" and f.get("width") and 720 <= max(f["width"], f["height"]) <= 2160]
        if not files: continue
        f = sorted(files, key=lambda f: abs(max(f["width"], f["height"]) - 1280))[0]
        p = out_base + ".mp4"; open(p, "wb").write(_get(f["link"]))
        return p, f"Pexels / {v['user']['name']}", str(v["id"])
    try:
        ph = json.loads(_get(f"https://api.pexels.com/v1/search?query={q}&per_page=10"))["photos"]
    except Exception as e:
        print("pexels photos:", e, file=sys.stderr); ph = []
    for x in ph:
        if str(x["id"]) in used: continue
        p = out_base + ".jpg"; open(p, "wb").write(_get(x["src"]["large2x"]))
        return p, f"Pexels / {x['photographer']}", str(x["id"])
    return None, None, None
if __name__ == "__main__":
    print(fetch(sys.argv[1], sys.argv[2]))
