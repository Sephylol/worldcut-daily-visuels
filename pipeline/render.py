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
    # titre-choc (champ "hook") en couverture s'il existe, sinon le titre ; taille réduite si plus de 3 lignes
    head = (b.get("hook") or b["title"]).upper(); fs = 92
    while fs > 66 and len(wrap(d, head, font("bi", fs), W - 2 * M)) > 3: fs -= 6
    y = para(d, (M, 350), head, font("bi", fs), TXT, W - 2 * M, int(fs * 1.07))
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


def render_video_slide(it, i, total, credit, out):
    """Calque 1080x1920 (PNG transparent en haut) posé sur une vidéo/photo d'illustration (zone 0-960)."""
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # dégradé du média vers le fond noir
    for y in range(560, 960):
        a = int(255 * ((y - 560) / 400) ** 1.4); d.line([(0, y), (1080, y)], fill=(10, 10, 10, a))
    d.rectangle([0, 960, 1080, 1920], fill=BG)
    d.rectangle([0, 0, 1080, 190], fill=(10, 10, 10, 150))
    logo(d, 300, 72, 44)
    d.text((M, 760), f"{i:02d}", font=font("bi", 170), fill=RED)
    tagbox(d, M, 975, it["tag"].upper())
    y = para(d, (M, 1055), it["headline"], font("eb", 62), TXT, 1080 - 2 * M, 72)
    para(d, (M, y + 36), it["body"], font("r", 37), SUB, 1080 - 2 * M, 54)
    d.line([(M, 1790), (1080 - M, 1790)], fill="#262626", width=2)
    d.text((M, 1812), "SOURCE", font=font("sb", 24), fill=RED)
    d.text((M + 118, 1810), it["source"], font=font("m", 28), fill=SUB)
    t = f"{i + 1}/{total}"; d.text((1080 - M - d.textlength(t, font=font("m", 28)), 1810), t, font=font("m", 28), fill=MUTE)
    if credit:
        c = f"Image : {credit}"; f = font("r", 22)
        d.text((1080 - M - d.textlength(c, font=f), 925), c, font=f, fill=(220, 220, 220, 200))
    im.save(out)


def render_hook_card(b, out):
    """Écran d'accroche 1080x1920 (1re seconde du Reel / TikTok / Short) : le titre-choc en très gros, lisible sans le son."""
    im = Image.new("RGB", (1080, 1920), BG); d = ImageDraw.Draw(im)
    d.polygon([(1080 - 360, 0), (1080 - 200, 0), (1080 - 620, 1920), (1080 - 780, 1920)], fill=DRED)
    logo(d, 300, 120, 44)
    hook = (b.get("hook") or b["title"]).upper()
    size = 150
    while size > 80:
        f = font("bi", size); lines = wrap(d, hook, f, 1080 - 2 * M)
        if len(lines) <= 5 and max(d.textlength(l, font=f) for l in lines) <= 1080 - 2 * M: break
        size -= 6
    lh = int(size * 1.06); blockh = lh * len(lines)
    y0 = 960 - blockh // 2
    tagbox(d, M, y0 - 110, b["kicker"].upper(), 34)
    y = para(d, (M, y0), hook, f, TXT, 1080 - 2 * M, lh)
    d.rectangle([M, y + 30, M + 180, y + 42], fill=RED)
    n = len(b["items"])
    sub = b.get("hook_sub") or ("Le chiffre à retenir ↓" if "chiffre" in b["kicker"].lower() else f"{n} infos à retenir ↓")
    d.text((M, y + 80), sub, font=font("sb", 44), fill=SUB)
    spaced(d, (262, 1720), "THE WORLD. IN SECONDS.", font("ebi", 30), TXT, 5)
    im.save(out)


def render_summary_card(b, out):
    """Écran « Au programme » 1080x1920 : le sommaire des infos qui suivent (après l'accroche de la vidéo)."""
    im = Image.new("RGB", (1080, 1920), BG); d = ImageDraw.Draw(im)
    d.polygon([(1080 - 300, 0), (1080 - 180, 0), (1080 - 560, 1920), (1080 - 680, 1920)], fill="#160204")
    logo(d, 300, 120, 44)
    items = b["items"]; n = len(items)
    f = font("eb", 58 if n <= 4 else 50); lh = 68 if n <= 4 else 60
    blocks = [wrap(d, it["short"], f, 1080 - 2 * M - 130) for it in items]
    h = sum(len(l) * lh + 70 for l in blocks)
    y = max(420, 1000 - h // 2)
    tagbox(d, M, y - 190, b["kicker"].upper(), 34)
    d.text((M, y - 120), "AU PROGRAMME", font=font("bi", 84), fill=TXT)
    y += 20
    for i, lines in enumerate(blocks, 1):
        d.text((M, y - 8), f"{i:02d}", font=font("bi", 76), fill=RED)
        for l in lines:
            d.text((M + 130, y), l, font=f, fill=TXT); y += lh
        y += 70
    spaced(d, (262, 1720), "THE WORLD. IN SECONDS.", font("ebi", 30), TXT, 5)
    im.save(out)
