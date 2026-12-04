"""Rendu des carrousels WorldCut Daily (1080x1350), DA noir/rouge. Usage: python3 render.py brief.json outdir"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
W, H, M = 1080, 1350, 84
BG, RED, DRED, TXT, SUB, MUTE = "#0A0A0A", "#E50914", "#2A0306", "#FFFFFF", "#D2D2D2", "#8C8C8C"
F = "/usr/share/fonts/opentype/inter/"
FILES = {"bi": "InterDisplay-BlackItalic.otf", "b": "InterDisplay-Black.otf", "eb": "InterDisplay-ExtraBold.otf",
         "ebi": "Inter-ExtraBoldItalic.otf", "r": "Inter-Regular.otf", "m": "Inter-Medium.otf", "sb": "Inter-SemiBold.otf"}
def font(w, s): return ImageFont.truetype(F + FILES[w], s)
def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def para(d, xy, text, f, fill, maxw, lh):
    x, y = xy
    for l in wrap(d, text, f, maxw):
        d.text((x, y), l, font=f, fill=fill); y += lh
    return y
def spaced(d, xy, text, f, fill, sp):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill); x += d.textlength(ch, font=f) + sp
    return x
def logo(d, x, y, s=30):
    fw = font("bi", s)
    d.text((x, y), "WORLDCUT", font=fw, fill=TXT)
    x2 = x + d.textlength("WORLDCUT", font=fw) + 10
    tw = d.textlength("DAILY", font=fw)
    d.polygon([(x2 + 6, y + 2), (x2 + tw + 34, y + 2), (x2 + tw + 26, y + s + 8), (x2 - 2, y + s + 8)], fill=RED)
    d.text((x2 + 10, y), "DAILY", font=fw, fill="#000000")
    r = s // 7; cx = x2 + tw + 16; cy = y + s - 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TXT)
def stripes(d):
    d.polygon([(W - 330, 0), (W - 190, 0), (W - 470, H), (W - 610, H)], fill=DRED)
    d.polygon([(W - 120, 0), (W - 60, 0), (W - 340, H), (W - 400, H)], fill="#160204")
def base(n, total, source=None, deco=False):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    if deco: stripes(d)
    d.rectangle([22, 22, W - 23, H - 23], outline="#5A0A0E", width=2)
    logo(d, M, 84)
    d.line([(M, H - 136), (W - M, H - 136)], fill="#262626", width=2)
    if source:
        d.text((M, H - 112), "SOURCE", font=font("sb", 24), fill=RED)
        d.text((M + 118, H - 114), source, font=font("m", 28), fill=SUB)
    t = f"{n}/{total}"; d.text((W - M - d.textlength(t, font=font("m", 28)), H - 114), t, font=font("m", 28), fill=MUTE)
    return im, d
def tagbox(d, x, y, text, s=28):
    f = font("ebi", s); tw = d.textlength(text, font=f)
    d.polygon([(x + 8, y), (x + tw + 40, y), (x + tw + 32, y + s + 20), (x, y + s + 20)], fill=RED)
    d.text((x + 20, y + 7), text, font=f, fill=TXT)
def render(b, out):
    os.makedirs(out, exist_ok=True)
    items = b["items"]; total = len(items) + 2; paths = []
    # Couverture
    im, d = base(1, total, deco=True)
    tagbox(d, M, 270, b["kicker"].upper(), 30)
    y = para(d, (M, 350), b["title"].upper(), font("bi", 92), TXT, W - 2 * M, 98)
    d.rectangle([M, y + 36, M + 140, y + 46], fill=RED)
    y = para(d, (M, y + 80), b["date"], font("m", 38), SUB, W - 2 * M, 50) + 30
    for i, it in enumerate(items, 1):
        d.text((M, y), f"{i:02d}", font=font("ebi", 34), fill=RED)
        y = para(d, (M + 70, y), it["short"], font("sb", 34), TXT, W - 2 * M - 70, 46) + 10
    spaced(d, (M, H - 112), "GLISSE →", font("ebi", 28), RED, 4)
    paths.append(f"{out}/01.png"); im.save(paths[-1])
    # Brèves
    for i, it in enumerate(items, 1):
        im, d = base(i + 1, total, it["source"])
        d.text((M, 190), f"{i:02d}", font=font("bi", 170), fill=RED)
        tagbox(d, M, 420, it["tag"].upper())
        y = para(d, (M, 500), it["headline"], font("eb", 64), TXT, W - 2 * M, 74)
        para(d, (M, y + 40), it["body"], font("r", 37), SUB, W - 2 * M, 54)
        paths.append(f"{out}/{i+1:02d}.png"); im.save(paths[-1])
    # Sources
    im, d = base(total, total, deco=True)
    d.text((M, 240), "SOURCES", font=font("bi", 96), fill=TXT)
    d.rectangle([M, 360, M + 140, 370], fill=RED)
    y = 420
    for i, it in enumerate(items, 1):
        d.text((M, y), f"{i:02d}", font=font("ebi", 34), fill=RED)
        y = para(d, (M + 70, y), f"{it['source']} — {it['source_title']}", font("r", 32), SUB, W - 2 * M - 70, 44) + 32
    spaced(d, (M, H - 300), "THE WORLD. IN SECONDS.", font("ebi", 30), TXT, 5)
    para(d, (M, H - 245), "Liens complets en légende. Suis @worldcut_daily : l'actu à 8h et 18h.", font("m", 30), SUB, W - 2 * M, 42)
    paths.append(f"{out}/{total:02d}.png"); im.save(paths[-1])
    return paths
if __name__ == "__main__":
    print("\n".join(render(json.load(open(sys.argv[1])), sys.argv[2])))
