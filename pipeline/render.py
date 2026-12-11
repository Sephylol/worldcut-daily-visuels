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


# ======================= Nouvelle formule (10/12/2026) : rubriques fixes =======================
# Ordre fixe et couleurs validés par Yohann le 10/12/2026. Le rouge maison reste celui du logo, des titres et du Focus.
RUBRIQUES = [("Société", "#FF7A2F"), ("Politique", "#E50914"), ("Monde", "#3D8BFF"),
             ("Sport", "#2BD47D"), ("Divertissement", "#9B6BFF"), ("Vu sur le web", "#FFC53D")]
COULEUR = {r.lower(): c for r, c in RUBRIQUES}
def _norm_rub(r):
    k = r.strip().lower().replace("societe", "société")
    if k not in COULEUR: raise SystemExit(f"Rubrique inconnue : {r!r} (attendu : {', '.join(r for r, _ in RUBRIQUES)})")
    return next(n for n, _ in RUBRIQUES if n.lower() == k)
def couleur(r): return COULEUR[_norm_rub(r).lower()]
def ordonner(items):
    """Remet les items dans l'ordre fixe des rubriques (une seule info par rubrique, rubrique vide = sautée)."""
    ordre = [n for n, _ in RUBRIQUES]; vus = set()
    for it in items:
        it["rubrique"] = _norm_rub(it["rubrique"])
        if it["rubrique"] in vus: raise SystemExit(f"Deux infos dans la rubrique {it['rubrique']} : une seule par rubrique.")
        vus.add(it["rubrique"])
    return sorted(items, key=lambda it: ordre.index(it["rubrique"]))
def sommaire_dit(B):
    """Phrase dite pendant l'écran « Au sommaire » du Journal (après l'accroche). Champ "sommaire_dit" du JSON,
    sinon construite à partir des "short". Partagée par flash.py et le contrôle de voix (voix.py --verifier)."""
    if B.get("sommaire_dit"): return B["sommaire_dit"].strip()
    sh = [it["short"].rstrip(".") for it in ordonner(B["items"])]
    return "Au sommaire : " + ", ".join(sh[:-1]) + " et " + sh[-1] + "."
def pill(d, x, y, text, col, s=28):
    f = font("ebi", s); tw = d.textlength(text, font=f)
    d.polygon([(x + 8, y), (x + tw + 40, y), (x + tw + 32, y + s + 20), (x, y + s + 20)], fill=col)
    d.text((x + 20, y + 7), text, font=f, fill=TXT if col == RED else "#0A0A0A")
    return x + tw + 40
def logo_sur_rouge(d, x, y, s=30):
    fw = font("bi", s); d.text((x, y), "WORLDCUT", font=fw, fill=TXT)
    x2 = x + d.textlength("WORLDCUT", font=fw) + 10; tw = d.textlength("DAILY", font=fw)
    d.polygon([(x2 + 6, y + 2), (x2 + tw + 34, y + 2), (x2 + tw + 26, y + s + 8), (x2 - 2, y + s + 8)], fill="#0A0A0A")
    d.text((x2 + 10, y), "DAILY", font=fw, fill=RED)
    r = s // 7; cx = x2 + tw + 16; cy = y + s - 2; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=TXT)
def _fit(d, text, weight, size, mins, maxw, maxl):
    while size > mins and len(wrap(d, text, font(weight, size), maxw)) > maxl: size -= 4
    return size
def sources_slide(items, n, total, out, labels=None):
    im, d = base(n, total, deco=True)
    d.text((M, 240), "SOURCES", font=font("bi", 96), fill=TXT); d.rectangle([M, 360, M + 140, 370], fill=RED)
    y = 420
    for i, it in enumerate(items, 1):
        lab = labels[i - 1] if labels else f"{i:02d}"
        col = couleur(it["rubrique"]) if it.get("rubrique") else RED
        d.text((M, y), lab, font=font("ebi", 30), fill=col)
        y = para(d, (M + 70, y), f"{it['source']} — {it['source_title']}", font("r", 30), SUB, W - 2 * M - 70, 40) + 24
    spaced(d, (M, H - 300), "THE WORLD. IN SECONDS.", font("ebi", 30), TXT, 5)
    para(d, (M, H - 245), "Liens complets en légende. Suis @worldcut_daily : le Journal à 8h et 18h.", font("m", 30), SUB, W - 2 * M, 42)
    im.save(out)

def render_journal(b, out):
    """Le Journal (8h, 18h) et L'hebdo (week-end) : couverture-sommaire + 1 slide par rubrique + sources."""
    os.makedirs(out, exist_ok=True)
    items = ordonner(b["items"]); n = len(items); total = n + 2; paths = []
    im, d = base(1, total, deco=True)
    tagbox(d, M, 230, b["kicker"].upper(), 30)
    head = (b.get("hook") or b["title"]).upper()
    fs = _fit(d, head, "bi", 84, 60, W - 2 * M, 2 if n >= 6 else 3)
    y = para(d, (M, 310), head, font("bi", fs), TXT, W - 2 * M, int(fs * 1.07))
    d.rectangle([M, y + 26, M + 140, y + 36], fill=RED)
    y = para(d, (M, y + 60), b["date"], font("m", 36), SUB, W - 2 * M, 48) + 26
    pas = min(92, (H - 170 - y) // max(1, n))
    for it in items:
        c = couleur(it["rubrique"])
        d.rectangle([M, y + 6, M + 8, y + pas - 22], fill=c)
        d.text((M + 30, y), it["rubrique"].upper(), font=font("ebi", 24), fill=c)
        d.text((M + 30, y + 30), it["short"], font=font("sb", 34), fill=TXT)
        y += pas
    spaced(d, (M, H - 112), "GLISSE →", font("ebi", 28), RED, 4)
    paths.append(f"{out}/01.png"); im.save(paths[-1])
    for i, it in enumerate(items):
        c = couleur(it["rubrique"])
        im, d = base(i + 2, total, it["source"])
        d.rectangle([22, 180, 34, 1190], fill=c)
        d.text((M, 200), f"{i + 1:02d}", font=font("bi", 150), fill=c)
        d.text((M + 230, 250), f"/{n:02d}", font=font("bi", 60), fill="#3A3A3A")
        pill(d, M, 400, it["rubrique"].upper(), c, 34)
        fs = _fit(d, it["headline"], "eb", 64, 52, W - 2 * M, 3)
        y = para(d, (M, 490), it["headline"], font("eb", fs), TXT, W - 2 * M, int(fs * 1.16))
        para(d, (M, y + 40), it["body"], font("r", 37), SUB, W - 2 * M, 54)
        x = M; seg = (W - 2 * M - 16 * (n - 1)) // n
        for k, it2 in enumerate(items):
            d.rectangle([x, H - 200, x + seg, H - 192], fill=c if k == i else "#2A2A2A"); x += seg + 16
        paths.append(f"{out}/{i + 2:02d}.png"); im.save(paths[-1])
    paths.append(f"{out}/{total:02d}.png"); sources_slide(items, total, total, paths[-1])
    return paths

FOCUS_LABELS = ["Ce qui s'est passé", "Pourquoi c'est important", "Et maintenant ?"]
def render_focus(b, out):
    """Focus (grosse actu, 12h30 ou hors planning) : couverture rouge + 3 slides (passé / pourquoi / et après) + sources."""
    os.makedirs(out, exist_ok=True)
    items = b["items"]; c = couleur(b["rubrique"]); total = len(items) + 2; paths = []
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (W, 0), (W, 520), (0, 640)], fill=RED)
    logo_sur_rouge(d, M, 84)
    d.text((M, 200), "FOCUS", font=font("bi", 210), fill="#0A0A0A")
    d.text((M + 8, 440), "UN SUJET. TOUT CE QU'IL FAUT SAVOIR.", font=font("ebi", 30), fill="#0A0A0A")
    pill(d, M, 690, b["rubrique"].upper(), c, 28)
    head = b["hook"].upper(); fs = _fit(d, head, "bi", 78, 58, W - 2 * M, 3)
    y = para(d, (M, 770), head, font("bi", fs), TXT, W - 2 * M, int(fs * 1.08))
    for k, it in enumerate(items):
        d.text((M, y + 40 + k * 56), f"{k + 1:02d}", font=font("ebi", 32), fill=RED)
        d.text((M + 70, y + 40 + k * 56), it.get("label") or FOCUS_LABELS[k], font=font("sb", 34), fill=SUB)
    d.line([(M, H - 136), (W - M, H - 136)], fill="#262626", width=2)
    spaced(d, (M, H - 112), "GLISSE →", font("ebi", 28), RED, 4)
    t = f"1/{total}"; d.text((W - M - d.textlength(t, font=font("m", 28)), H - 114), t, font=font("m", 28), fill=MUTE)
    d.rectangle([22, 22, W - 23, H - 23], outline="#5A0A0E", width=2)
    paths.append(f"{out}/01.png"); im.save(paths[-1])
    for i, it in enumerate(items):
        im, d = base(i + 2, total, it["source"])
        d.rectangle([22, 180, 34, 1190], fill=RED)
        d.text((M, 200), f"{i + 1:02d}", font=font("bi", 150), fill=RED)
        pill(d, M, 400, (it.get("label") or FOCUS_LABELS[i]).upper(), RED, 34)
        fs = _fit(d, it["headline"], "eb", 64, 52, W - 2 * M, 3)
        y = para(d, (M, 490), it["headline"], font("eb", fs), TXT, W - 2 * M, int(fs * 1.16))
        para(d, (M, y + 40), it["body"], font("r", 37), SUB, W - 2 * M, 54)
        paths.append(f"{out}/{i + 2:02d}.png"); im.save(paths[-1])
    paths.append(f"{out}/{total:02d}.png")
    sources_slide([dict(it, rubrique=None) for it in items], total, total, paths[-1])
    return paths

def rendre(b, out):
    f = b.get("format")
    if f == "journal": return render_journal(b, out)
    if f == "focus": return render_focus(b, out)
    return render(b, out)

if __name__ == "__main__":
    print("\n".join(rendre(json.load(open(sys.argv[1])), sys.argv[2])))
