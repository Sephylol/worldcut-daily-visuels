"""Format « Flash » : UNE info = UNE vidéo verticale 1080x1920 de 20 à 40 s, codes des médias d'actu courts.
- 0 s : accroche plein écran sur photo (titre-choc géant), la voix démarre tout de suite ;
- puis photos plein cadre qui changent à chaque phrase (fondu court 0,25 s, sans zoom) ;
- sous-titres incrustés mot à mot (groupes de 3 mots, chiffres en rouge) : lisible sans le son ;
- bandeau permanent : logo, rubrique, « SOURCE : … », crédit de chaque photo ;
- voix off Gemini TTS (pipeline/voix.py, secours Piper), musique originale entraînante baissée sous la voix ;
- écran final : sources + « Abonne-toi ».
Coût : UNE requête Gemini TTS par vidéo.
Usage : python3 -I pipeline/flash.py <flash.json> <sortie.mp4> [seed]
JSON : {"tag": "Climat", "hook": "50 milliards pour vivre à +4 °C", "source": "franceinfo / Le Parisien",
        "phrases": ["phrase dite 1 (= l'accroche à l'oral)", "phrase 2", ...],   # 4 à 7 phrases courtes, ≤ 20 mots chacune
        "visuals": ["mots-clés anglais 1", "mots-clés 2"],                         # recherche auto ; absent (et pas de "photos") = pas de photo
        "photos": [pageid, ...],                                                   # OU photos Commons choisies (une par phrase, dans l'ordre)
        "exclure": [pageid, ...], "voix_fin": "..." (optionnel)}
Formats (champ "format", nouvelle formule du 10/12/2026) :
- absent ou "flash" : comme ci-dessus ;
- "focus" : même chose avec l'étiquette FOCUS et la couleur de la rubrique ("rubrique" au lieu de "tag"), 8 à 10 phrases (~45 s) ;
- "journal" : le Journal en vidéo (~60 s), UN seul JSON pour le carrousel et la vidéo (voir pipeline/exemple-journal.json) :
  "accroche_dite" (1re phrase dite pendant l'accroche), puis pour chaque item (une rubrique) 1 ou 2 "phrases" et
  "photos" (pageids Commons, une par phrase ; absent = fond DA, obligatoire sur un sujet sensible). Écran de passage à chaque rubrique.
Écrit aussi <sortie>-voix.wav/.txt (cache de la voix : ne pas committer) et <sortie>-planche.png (photos retenues + pageid) : la regarder, écarter toute image hors sujet via "exclure"."""
import sys, os, json, re, subprocess, tempfile, wave, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import music, render, commons, voix
from render import font, logo, wrap, RED, BG
W, H, FPS, SR = 1080, 1920, 30, music.SR
src, out = sys.argv[1], sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
B = json.load(open(src)); tmp = tempfile.mkdtemp()
B["hook"] = B["hook"].replace(" °", "°").replace(" %", "\u202f%")
FMT = B.get("format", "flash")
if FMT == "journal":
    ITEMS = render.ordonner(B["items"]); NIT = len(ITEMS)
    phrases = [B.get("accroche_dite") or f"Le Journal de WorldCut Daily, {B['date'].lower()}."]; meta = [None]
    phrases.append(render.sommaire_dit(B)); meta.append("som")  # écran « Au sommaire » (Yohann, 11/12/2026)
    for k, it in enumerate(ITEMS):
        for p in it["phrases"]:
            if p.strip(): phrases.append(p.strip()); meta.append(k)
else:
    ITEMS = []; phrases = [p.strip() for p in B["phrases"] if p.strip()]; meta = [None] * len(phrases)
    if FMT == "focus": B["tag"] = render._norm_rub(B["rubrique"])
TAGCOL = render.couleur(B["tag"]) if FMT == "focus" else RED
# Formule « 20 secondes » (21/12/2026) : plus d'écran de fin ni d'outro sur le Flash et le Focus (≈ 6 s sans info où les gens partaient).
# La dernière phrase dite (voix_fin) passe sur la dernière photo avec un bandeau ABONNE-TOI. Le Journal garde l'ancien déroulé.
COURT = FMT in ("flash", "focus")
v_end = B.get("voix_fin") or ("Abonne-toi pour l'actu en 20 secondes." if COURT else "Abonne-toi à WorldCut Daily pour ne rien rater de l'actu.")

# --- voix : UNE seule synthèse pour tout le texte (quota gratuit Gemini ~10 requêtes/jour/modèle),
#     puis découpage aux pauses pour caler chaque phrase (changement de photo + sous-titres) ---
allp = phrases + [v_end]
# cache : relancer le rendu (ex. après changement de photos) ne redemande pas la voix si le texte n'a pas changé
texte = "v2 sans consigne|" + " ".join(allp); cache_w = os.path.splitext(out)[0] + "-voix.wav"; cache_t = os.path.splitext(out)[0] + "-voix.txt"
if os.path.exists(cache_w) and os.path.exists(cache_t) and open(cache_t).read() == texte: raw = cache_w
else:
    raw = os.path.join(tmp, "voix.wav"); voix.say(" ".join(allp), raw)
    import shutil; shutil.copy(raw, cache_w); open(cache_t, "w").write(texte)
vw = os.path.join(tmp, "voix_sr.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                "silenceremove=start_periods=1:start_threshold=-45dB,areverse" + (",atempo=1.08" if COURT else ""), "-ar", str(SR), "-ac", "1", vw], check=True)
with wave.open(vw) as w: VO = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32767
fr = int(0.02 * SR); en = np.array([np.sqrt(np.mean(VO[i:i + fr] ** 2)) for i in range(0, len(VO) - fr, fr)])
quiet = en < max(en) * 0.06; gaps = []; i = 0  # pauses >= 0,14 s : (début, fin) en s
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        if (j - i) * 0.02 >= 0.14: gaps.append((i * 0.02, j * 0.02))
        i = j
    else: i += 1
dur_vo = len(VO) / SR
pause_ends = [b for a, b in gaps]

def nombre_fr(n):
    u = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize".split()
    d = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante", 7: "soixante", 8: "quatre-vingt", 9: "quatre-vingt"}
    if n < 17: return u[n]
    if n < 20: return "dix-" + u[n - 10]
    if n < 100:
        t, r = divmod(n, 10)
        if t in (7, 9): return d[t] + "-" + nombre_fr(10 + r)
        return d[t] + ("" if r == 0 else "-et-un" if r == 1 and t < 8 else "-" + u[r])
    if n < 1000:
        c, r = divmod(n, 100); return ("cent" if c == 1 else u[c] + " cent") + ("" if r == 0 else " " + nombre_fr(r))
    if n < 10 ** 6:
        m, r = divmod(n, 1000); return ("mille" if m == 1 else nombre_fr(m) + " mille") + ("" if r == 0 else " " + nombre_fr(r))
    m, r = divmod(n, 10 ** 6); return nombre_fr(m) + " millions" + ("" if r == 0 else " " + nombre_fr(r))
def syllabes(t):
    """Nombre de syllabes (approché) d'un texte lu en français, nombres compris."""
    t = re.sub(r"(\d)[\s\u202f\xa0](?=\d{3}\b)", r"\1", t)
    t = re.sub(r"\d+", lambda m: " " + nombre_fr(int(m.group())) + " " if len(m.group()) < 10 else m.group(), t).lower()
    t = re.sub(r"%", " pour cent ", t)
    n = 0
    for w in re.findall(r"[a-zàâäçéèêëîïôöùûüœ]+", t):
        v = len(re.findall(r"[aeiouyàâäéèêëîïôöùûüœ]+", w))
        if len(w) > 2 and re.search(r"[^aeiouyé]es?$|[^aeiouyé]ent$", w) and v > 1: v -= 1  # e muet final
        n += max(1, v)
    return max(1, n)

def aligner(segs, n_par_phrase, gaps, dur):
    """Instant de début de chaque groupe de sous-titre, calculé sur l'audio lui-même (aucun service extérieur).
    1. La voix parle à débit à peu près constant : on place les groupes au prorata des syllabes sur le temps de PAROLE
       (silences retirés). 2. Les fins de phrase et les virgules tombent sur des silences : programmation dynamique
       qui associe ces points d'ancrage aux silences les plus plausibles. 3. Entre deux ancres, prorata des syllabes."""
    sy = [syllabes(x) for x in segs]; N = len(segs)
    runs = []; t0 = 0.0
    for g0, g1 in gaps:
        if g0 > t0 + 0.02: runs.append((t0, g0))
        t0 = g1
    if dur > t0 + 0.02: runs.append((t0, dur))
    def sp(t):  # temps réel -> temps de parole
        return sum(max(0.0, min(t, r1) - r0) for r0, r1 in runs)
    def real(x, after=0.0):  # temps de parole -> temps réel (premier instant >= after)
        for r0, r1 in runs:
            if r1 <= after: continue
            r0 = max(r0, after); avail = r1 - r0
            if x <= avail: return r0 + x
            x -= avail
        return dur
    S = sum(sy); P = sp(dur); cum = [0]
    for n in sy: cum.append(cum[-1] + n)
    E = [P * cum[j] / S for j in range(N)]
    starts_ph = set(); i = 0
    for n in n_par_phrase: starts_ph.add(i); i += n
    anc = [j for j in range(1, N) if j in starts_ph or re.search(r"[,.:;!?]$", segs[j - 1])]
    strong = {j for j in anc if j in starts_ph or re.search(r"[.!?:]$", segs[j - 1])}
    G = [(sp(g0), g1, g1 - g0) for g0, g1 in gaps if g0 > 0.05 and g1 < dur - 0.05]
    # ancres virtuelles : début (temps 0) et fin (fin de la voix) ; chaque ancre réelle va sur un silence ou est sautée.
    # Coût d'un appariement = écart entre la durée de parole mesurée depuis l'ancre précédente et celle attendue
    # d'après les syllabes (débit local constant), plus des pénalités pour les ancres et les silences sautés.
    r = P / S; AN = [0] + anc + [N]; GT = [(0.0, 0.0, 0.0)] + G + [(P, dur, 0.0)]
    pen_a = [0.0] + [1.2 if j in strong else 0.35 for j in anc] + [0.0]
    pen_g = [0.0] + [max(0.0, g[2] - 0.12) * 2.0 for g in G] + [0.0]
    ca = [0.0]; cg = [0.0]
    for x in pen_a: ca.append(ca[-1] + x)
    for x in pen_g: cg.append(cg[-1] + x)
    INF = 1e9; best = {(0, 0): (0.0, None)}; KA, KG = len(AN), len(GT)
    for k in range(1, KA):
        for m in range(1, KG):
            if (k == KA - 1) != (m == KG - 1): continue
            bc, bp = INF, None
            for (k0, m0), (c0, _) in best.items():
                if k0 >= k or m0 >= m: continue
                d = abs((GT[m][0] - GT[k0 and m0 and 0 or 0][0] if False else GT[m][0] - GT[m0][0]) - r * (cum[AN[k]] - cum[AN[k0]]))
                v = c0 + d + (ca[k] - ca[k0 + 1]) + (cg[m] - cg[m0 + 1])
                if v < bc: bc, bp = v, (k0, m0)
            if bp is not None: best[(k, m)] = (bc, bp)
    fixed = {0: 0.0}; st = best[(KA - 1, KG - 1)][1]
    while st and st != (0, 0):
        fixed[AN[st[0]]] = GT[st[1]][1]; st = best[st][1]
    ts = [0.0] * N; keys = sorted(fixed) + [N]
    for a, b in zip(keys, keys[1:]):
        ta = fixed[a]; tb = fixed[b] if b < N else dur
        span = sp(tb) - sp(ta); tot = cum[b] - cum[a]
        for j in range(a, b): ts[j] = ta if j == a else real(span * (cum[j] - cum[a]) / tot, ta)
    return ts

# --- sous-titres : groupes de ≤ 3 mots ; chaque groupe est calé sur l'instant où il est prononcé ---
groups_of = []
for p in allp:
    words = [w for w in re.sub(r"[«»“”\"]", "", re.sub(r"(\d) (?=\d{3}\b)", "\\1\u00a0", re.sub(r" ([:;!?])", "\u00a0\\1", p))).replace(" °", "°").split(" ") if re.search(r"\w", w)]; groups = []; cur = []
    for w in words:  # « 343 000 » reste d'un seul tenant (espace insécable)
        cur.append(w)
        if len(cur) == 3 or len(" ".join(cur)) > 16 or re.search(r"[,.:;!?]$", w): groups.append(cur); cur = []
    if cur: groups.append(cur)
    groups_of.append([" ".join(g) for g in groups])
segs = [g for gs in groups_of for g in gs]
ts = aligner(segs, [len(g) for g in groups_of], gaps, dur_vo)
first = []; i = 0
for gs in groups_of: first.append(i); i += len(gs)
bounds = [ts[i] for i in first] + [dur_vo]
LEAD = 0.1
starts = [LEAD + b for b in bounds[:-2]]; spans = [(LEAD + bounds[k], LEAD + bounds[k + 1]) for k in range(len(phrases))]
t_end = LEAD + bounds[-2]; total = LEAD + dur_vo + (0.5 if COURT else 1.0)
voices = [None] * len(phrases)
caps = []  # (début, fin, texte)
for k in range(len(phrases)):
    for j in range(first[k], first[k] + len(groups_of[k])):
        nxt = ts[j + 1] if j + 1 < len(ts) else dur_vo
        caps.append((LEAD + ts[j], LEAD + nxt, segs[j]))

if os.environ.get('WCD_CAPS'): json.dump(caps, open(os.environ['WCD_CAPS'], 'w'), ensure_ascii=False)  # contrôle du calage

# --- photos (Wikimedia Commons, libres, créditées) ---
photos = []; planche = []; ph_of = None
if FMT == "journal":
    ph_of = [None] * len(phrases)
    ids = list(dict.fromkeys(str(x) for it in ITEMS for x in it.get("photos") or []))  # UNE requête Commons pour tout le Journal (sinon 429)
    for essai in range(3):
        try: got = {pid: (p, cr) for p, cr, pid in commons.fetch_ids(ids, os.path.join(tmp, "ph"))} if ids else {}; break
        except Exception as e: print("commons:", e, "- nouvel essai dans 60 s", file=sys.stderr); time.sleep(60)
    else: raise SystemExit("Wikimedia Commons ne répond pas (429) : relancer dans quelques minutes.")
    for pid, (p, cr) in got.items(): planche.append((p, pid))
    for k, it in enumerate(ITEMS):
        mine = [got[str(x)] for x in it.get("photos") or [] if str(x) in got]
        for j, i in enumerate([i for i, m in enumerate(meta) if m == k]):
            if mine: ph_of[i] = mine[j % len(mine)]
    # photo de l'écran d'accroche : celle de l'info du hook (l'item dont le titre partage le plus de mots avec le hook)
    mots = lambda t: {m for m in re.findall(r"\w{3,}", t.lower())}
    cands = [k for k, it in enumerate(ITEMS) if it.get("photos")]
    if cands:
        k0 = max(cands, key=lambda k: len(mots(B["hook"]) & mots(ITEMS[k]["short"] + " " + ITEMS[k]["headline"])))
        ph_of[0] = ph_of[meta.index(k0)]
elif B.get("photos"):  # pageids choisis à la main (recommandé : repérer avec "visuals", vérifier la planche, puis figer ici)
    for p, cr, pid in commons.fetch_ids(B["photos"], os.path.join(tmp, "id")): photos.append((p, cr, pid)); planche.append((p, pid))
elif B.get("visuals"):
    used = {str(x) for x in B.get("exclure", [])}; need = max(1, len(phrases) - 1)
    per = -(-need // len(B["visuals"]))
    for k, q in enumerate(B["visuals"]):
        got = commons.fetch_many(q, os.path.join(tmp, f"c{k}"), used, per)
        if not got: time.sleep(40); got = commons.fetch_many(q, os.path.join(tmp, f"c{k}"), used, per)
        for p, cr, pid in got: used.add(pid); photos.append((p, cr, pid)); planche.append((p, pid))
        time.sleep(6)

def cover(im, w, h):
    r = max(w / im.width, h / im.height); im = im.resize((round(im.width * r + .5), round(im.height * r + .5)), Image.LANCZOS)
    return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
def backdrop(k):
    """Fond d'une phrase : photo plein cadre (zone haute nette, bas fondu au noir) ou fond DA si pas de photo."""
    im = Image.new("RGB", (W, H), BG); credit = None
    sel = ph_of[k] if ph_of is not None else (photos[k % len(photos)][:2] if photos else None)
    if sel:
        p, credit = sel; ph = Image.open(p).convert("RGB")
        im.paste(cover(ph, W, H).filter(ImageFilter.GaussianBlur(40)).point(lambda v: v * 0.35), (0, 0))
        im.paste(cover(ph, W, 1300), (0, 0))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for y in range(0, 260): d.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * (1 - y / 260))))
        for y in range(850, 1300): d.line([(0, y), (W, y)], fill=(10, 10, 10, int(255 * ((y - 850) / 450) ** 1.3)))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    else:
        d = ImageDraw.Draw(im)
        d.polygon([(W - 360, 0), (W - 200, 0), (W - 620, H), (W - 780, H)], fill="#2A0306")
    return im, credit
def chrome(d, credit, k=0):
    logo(d, 64, 96, 40)
    it = ITEMS[meta[k]] if FMT == "journal" and isinstance(meta[k], int) else None
    if it: tg, col, band, srcs = it["rubrique"].upper(), render.couleur(it["rubrique"]), it["short"], it["source"]
    else: tg, col, band, srcs = B["tag"].upper(), TAGCOL, B["hook"], B["source"]
    f = font("eb", 30); tw = d.textlength(tg, font=f)
    d.rectangle([W - 64 - tw - 36, 96, W - 64, 146], fill=col); d.text((W - 64 - tw - 18, 103), tg, font=f, fill="#FFFFFF" if col == RED else "#0A0A0A")
    if it:  # où on en est dans le Journal
        seg = (W - 128 - 12 * (NIT - 1)) / NIT
        for j in range(NIT):
            x = 64 + j * (seg + 12); d.rectangle([x, 172, x + seg, 180], fill=render.couleur(ITEMS[j]["rubrique"]) if j <= meta[k] else (60, 60, 60))
    f = font("bi", 58); lines = wrap(d, band.upper(), f, W - 150)[:2]; y = 1352
    d.rectangle([64, y - 12, 72, y + 66 * len(lines) - 8], fill=col)
    for l in lines: d.text((96, y), l, font=f, fill="#FFFFFF"); y += 66
    d.text((96, y + 26), "SOURCE", font=font("sb", 26), fill=RED); d.text((222, y + 23), srcs, font=font("m", 30), fill="#D2D2D2")
    if credit:
        c = f"Photo : {credit}"; f = font("r", 21); d.text((W - 64 - d.textlength(c, font=f), 1262), c, font=f, fill=(215, 215, 215))
def caption(d, text):
    f = font("b", 92); lines = [l.replace("§", "\u00a0") for l in wrap(d, text.replace("\u00a0", "§"), f, W - 140)]  # « 343 000 » jamais coupé
    y = 1130 - (len(lines) - 1) * 104
    for l in lines:
        x = (W - d.textlength(l, font=f)) / 2
        for wd in l.split(" "):
            col = "#FF2D37" if re.search(r"\d", wd) else "#FFFFFF"
            d.text((x, y), wd, font=f, fill=col, stroke_width=8, stroke_fill="#000000"); x += d.textlength(wd + " ", font=f)
        y += 104
HOOK_STEPS = 4  # images par ligne du titre-choc qui entre (Flash/Focus) : du mouvement dès la 1re image
def hook_card(bg, shown=None):
    im = bg.copy().point(lambda v: v * 0.55); d = ImageDraw.Draw(im)
    logo(d, 64, 96, 40)
    hk = B["hook"].upper(); size = 150
    while size > 80:
        f = font("bi", size); lines = wrap(d, hk, f, W - 168)
        if len(lines) <= 4 and all(d.textlength(l, font=f) <= W - 168 for l in lines): break  # un mot trop long déborde aussi
        size -= 6
    lh = int(size * 1.08); y = 860 - lh * len(lines) // 2
    f2 = font("eb", 34); lab = B.get("kicker", "Le Journal").upper() if FMT == "journal" else ("FOCUS · " + B["tag"].upper() if FMT == "focus" else "FLASH INFO")
    d.rectangle([84, y - 92, 84 + d.textlength(lab, font=f2) + 36, y - 38], fill=RED)
    d.text((102, y - 87), lab, font=f2, fill="#FFFFFF")
    if shown is None: shown = (len(lines), HOOK_STEPS)
    for j, l in enumerate(lines):
        if j >= shown[0]: break
        a = 1.0 if j < shown[0] - 1 else shown[1] / HOOK_STEPS; off = int((1 - a) * 160)
        col = tuple(int(255 * (0.25 + 0.75 * a)) for _ in range(3))
        d.text((84 + off, y), l, font=f, fill=col, stroke_width=4, stroke_fill="#000000"); y += lh
    d.rectangle([84, y + 24, 84 + int(180 * min(1, shown[0] / len(lines))), 36 + y], fill=RED)
    return im
def n_hook_lines():
    d = ImageDraw.Draw(Image.new("RGB", (W, 10))); hk = B["hook"].upper(); size = 150
    while size > 80:
        f = font("bi", size); lines = wrap(d, hk, f, W - 168)
        if len(lines) <= 4 and all(d.textlength(l, font=f) <= W - 168 for l in lines): break
        size -= 6
    return len(lines)
def cta_card(k):
    """Dernière phrase (Flash/Focus) : dernière photo, bandeau ABONNE-TOI + @worldcut_daily, sources en petit."""
    im = bgs[k][0].copy(); d = ImageDraw.Draw(im); chrome(d, bgs[k][1], k)
    f = font("bi", 64); tw = d.textlength("ABONNE-TOI", font=f)
    d.rectangle([(W - tw - 50) / 2, 560, (W + tw + 50) / 2, 660], fill=RED); d.text(((W - tw) / 2, 570), "ABONNE-TOI", font=f, fill="#FFFFFF")
    h = "@worldcut_daily"; fh = font("eb", 46); d.text(((W - d.textlength(h, font=fh)) / 2, 680), h, font=fh, fill="#FFFFFF", stroke_width=3, stroke_fill="#000000")
    return im
def rub_card(k):
    """Écran de passage d'une rubrique dans le Journal (1 s, la voix continue)."""
    it = ITEMS[k]; col = render.couleur(it["rubrique"])
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.polygon([(W - 360, 0), (W - 200, 0), (W - 620, H), (W - 780, H)], fill="#160204")
    logo(d, 300, 120, 44)
    d.text((84, 640), f"{k + 1:02d}", font=font("bi", 260), fill=col)
    d.text((84 + d.textlength(f"{k + 1:02d}", font=font("bi", 260)) + 30, 760), f"/{NIT:02d}", font=font("bi", 90), fill=(58, 58, 58))
    render.pill(d, 84, 980, it["rubrique"].upper(), col, 64)
    y = 1110
    for l in wrap(d, it["short"], font("eb", 70), W - 168)[:2]: d.text((84, y), l, font=font("eb", 70), fill="#FFFFFF"); y += 82
    seg = (W - 168 - 16 * (NIT - 1)) / NIT
    for j in range(NIT):
        x = 84 + j * (seg + 16); d.rectangle([x, 1500, x + seg, 1510], fill=render.couleur(ITEMS[j]["rubrique"]) if j <= k else (42, 42, 42))
    return im
def end_card():
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.polygon([(W - 360, 0), (W - 200, 0), (W - 620, H), (W - 780, H)], fill="#2A0306")
    logo(d, 250, 640, 64)
    d.text((84, 880), "SOURCES", font=font("sb", 34), fill=RED)
    y = 930
    srcs = " · ".join(dict.fromkeys(s.strip() for it in ITEMS for s in it["source"].split("/"))) if ITEMS else B["source"]
    for l in wrap(d, srcs, font("eb", 52 if len(srcs) < 60 else 40), W - 168): d.text((84, y), l, font=font("eb", 52), fill="#FFFFFF"); y += 64
    d.text((84, y + 60), "Liens complets en légende", font=font("m", 36), fill="#D2D2D2")
    f = font("bi", 64); d.rectangle([84, 1330, 84 + d.textlength("ABONNE-TOI", font=f) + 50, 1430], fill=RED)
    d.text((109, 1340), "ABONNE-TOI", font=f, fill="#FFFFFF")
    d.text((84, 1460), "L'actu qui compte, en quelques secondes.", font=font("m", 38), fill="#D2D2D2")
    return im

# --- frise des écrans : (début, image) ---
bgs = [backdrop(k) for k in range(len(phrases))]
HOOK_T = min(starts[1] if len(starts) > 1 else 2.5, 3.2)
if FMT == "journal": HOOK_T = starts[1]  # l'accroche dite couvre tout l'écran d'accroche  # l'accroche reste à l'écran pendant la 1re phrase
cache = {}
RUB_T = 1.0  # durée de l'écran de passage de rubrique (Journal)
rub_starts = [(starts[meta.index(k)], k) for k in range(len(ITEMS))]
LISTE = B.get("liste") if FMT == "focus" else None  # {"phrases": [i, ...], "titre": "...", "items": ["...", ...]}
LIST_STEPS = 6  # images de l'animation d'entrée d'une ligne (glissé + fondu)
def list_card(n, step):
    k0 = LISTE["phrases"][0]
    im = bgs[k0][0].copy().point(lambda v: v * 0.28); d = ImageDraw.Draw(im); chrome(d, bgs[k0][1], k0)
    f_t = font("bi", 66); d.text((64, 232), LISTE["titre"].upper(), font=f_t, fill="#FFFFFF")
    d.rectangle([64, 318, 244, 330], fill=TAGCOL)
    f = font("eb", 48); fn = font("bi", 44); y0, dy = 360, 82
    for j, txt in enumerate(LISTE["items"][:n]):
        a = 1.0 if j < n - 1 else step / LIST_STEPS; off = int((1 - a) * 90); y = y0 + j * dy
        col = tuple(int(10 + (c - 10) * a) for c in (255, 255, 255)); rc = tuple(int(10 + (c - 10) * a) for c in (229, 9, 20))
        d.rectangle([64 + off, y, 64 + off + 86, y + 64], fill=rc)
        num = f"{j + 1:02d}"; d.text((64 + off + 43 - d.textlength(num, font=fn) / 2, y + 6), num, font=fn, fill=col)
        d.text((176 + off, y + 6), txt, font=f, fill=col)
    return im
SOM_K = meta.index("som") if "som" in meta else None  # phrase du sommaire (Journal)
SOM_STEPS = 6
def som_card(n, step):
    """Écran « Au sommaire » : les rubriques du jour apparaissent une à une, à leur couleur."""
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.polygon([(W - 360, 0), (W - 200, 0), (W - 620, H), (W - 780, H)], fill="#160204")
    logo(d, 64, 96, 40)
    f2 = font("eb", 34); lab = B.get("kicker", "Le Journal").upper()
    d.rectangle([84, 330, 84 + d.textlength(lab, font=f2) + 36, 384], fill=RED); d.text((102, 335), lab, font=f2, fill="#FFFFFF")
    d.text((84, 410), "AU SOMMAIRE", font=font("bi", 120), fill="#FFFFFF")
    d.text((88, 556), B["date"], font=font("m", 38), fill=(200, 200, 200))
    d.rectangle([84, 620, 264, 632], fill=RED)
    y0 = 720; dy = min(190, (1800 - y0) // max(1, NIT))
    fr, fn = font("ebi", 32), font("bi", 72)
    for j, it in enumerate(ITEMS[:n]):
        a = 1.0 if j < n - 1 else step / SOM_STEPS; off = int((1 - a) * 120); y = y0 + j * dy
        mix = lambda c: tuple(int(10 + (v - 10) * a) for v in c)
        col = mix(Image.new("RGB", (1, 1), render.couleur(it["rubrique"])).getpixel((0, 0))); wh = mix((255, 255, 255))
        num = f"{j + 1:02d}"; d.text((84 + off, y + 18), num, font=fn, fill=col)
        x = 84 + off + 150; d.text((x, y + 8), it["rubrique"].upper(), font=fr, fill=col)
        sz = 56  # le titre court tient sur UNE ligne : on réduit la taille si besoin
        while sz > 38 and d.textlength(it["short"], font=font("eb", sz)) > W - 84 - 150 - 60: sz -= 2
        d.text((x, y + 52), it["short"], font=font("eb", sz), fill=wh)
    return im
CHIFFRES = B.get("chiffres", {}) if FMT == "focus" else {}  # {"<n° de phrase>": {"valeur": "47", "unite": "millions", "label": "..."}}
NUM_STEPS = 24  # 0,8 s de compteur
def num_card(k, step):
    c = CHIFFRES[str(k)]; im = bgs[k][0].copy().point(lambda v: v * 0.3); d = ImageDraw.Draw(im); chrome(d, bgs[k][1], k)
    val = int(c["valeur"]); a = 1 - (1 - step / NUM_STEPS) ** 3; shown = str(round(val * a))
    f = font("bi", 300); unit = c.get("unite", "")
    tw = d.textlength(shown, font=f); d.text(((W - tw) / 2, 300), shown, font=f, fill=TAGCOL if TAGCOL != RED else "#FF2D37")
    y = 650
    if unit:
        fu = font("bi", 96); d.text(((W - d.textlength(unit.upper(), font=fu)) / 2, y), unit.upper(), font=fu, fill="#FFFFFF"); y += 120
    fl = font("eb", 50)
    for l in wrap(d, c["label"], fl, W - 200)[:2]: d.text(((W - d.textlength(l, font=fl)) / 2, y), l, font=fl, fill=(220, 220, 220)); y += 62
    return im
NHL = n_hook_lines()
def frame_at(tt):
    if tt >= t_end: return ("cta",) if COURT else ("end",)
    if tt < HOOK_T:
        if not COURT: return ("hook",)
        n = min(NHL, int(tt * FPS) // HOOK_STEPS + 1); step = min(HOOK_STEPS, int(tt * FPS) - (n - 1) * HOOK_STEPS + 1)
        return ("hook", n, step) if n < NHL or step < HOOK_STEPS else ("hook",)
    if SOM_K is not None and tt < starts[SOM_K + 1]:  # sommaire : une ligne par rubrique, réparties sur la phrase dite
        l0, l1 = spans[SOM_K]; per = max(0.25, (l1 - l0 - 0.5) * 0.85 / NIT); x = (tt - l0 - 0.4) / per
        n = max(0, min(NIT, int(x) + 1)) if x >= 0 else 0
        step = min(SOM_STEPS, int((x - (n - 1)) * per * FPS)) if 0 < n and x < NIT else SOM_STEPS
        return ("som", n, step)
    for s0, k in rub_starts:
        if s0 <= tt < s0 + RUB_T: return ("rub", k)
    k = max(i for i, s in enumerate(starts) if s <= tt + 1e-6)
    cap = next((c for c in reversed(caps) if c[0] <= tt and c[0] >= starts[k] - 0.01), None)
    if LISTE and k in LISTE["phrases"]:  # liste animée : les lignes apparaissent une à une
        l0, l1 = spans[LISTE["phrases"][0]][0], spans[LISTE["phrases"][-1]][1]
        n_it = len(LISTE["items"]); per = max(0.25, (l1 - l0 - 0.6) * 0.8 / n_it); x = (tt - l0 - 0.3) / per
        n = max(0, min(n_it, int(x) + 1)) if x >= 0 else 0
        step = min(LIST_STEPS, int((x - (n - 1)) * per * FPS)) if 0 < n and x < n_it else LIST_STEPS
        return ("list", n, step, cap[2] if cap else "")
    if str(k) in CHIFFRES:  # chiffre clé animé (compteur)
        step = min(NUM_STEPS, int((tt - starts[k]) * FPS))
        return ("num", k, step, cap[2] if cap else "")
    return ("ph", k, cap[2] if cap else "")
def draw(key):
    if key in cache: return cache[key]
    if key[0] == "hook": im = hook_card(bgs[0][0], key[1:] or None)
    elif key[0] == "end": im = end_card()
    elif key[0] == "cta": im = cta_card(len(phrases) - 1)
    elif key[0] == "rub": im = rub_card(key[1])
    elif key[0] == "list": im = list_card(key[1], key[2])
    elif key[0] == "som": im = som_card(key[1], key[2])
    elif key[0] == "num": im = num_card(key[1], key[2])
    else:
        im = bgs[key[1]][0].copy(); d = ImageDraw.Draw(im); chrome(d, bgs[key[1]][1], key[1])
    arr = np.asarray(im, dtype=np.uint8); cache[key] = arr; return arr

# --- audio : voix + musique baissée ---
n = int(total * SR); vo = np.zeros(n); st = int(LEAD * SR); vo[st:st + len(VO)] = VO[: n - st]
vo /= max(1e-6, np.max(np.abs(vo))) / 0.92
env = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
mus, style = music.piste(total, seed, B.get("musique")); mus = mus[:n]; print(f"[musique] {style}", file=sys.stderr)
fade = np.minimum(1, (n - np.arange(n)) / (1.2 * SR))[:, None]
mix = mus * (0.42 * (1 - 0.65 * np.clip(env * 3, 0, 1)))[:, None] * fade + vo[:, None]
mix /= max(1.0, np.max(np.abs(mix)) / 0.97)
wav = os.path.join(tmp, "mix.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())

# --- vidéo : images calculées et envoyées à ffmpeg (fondu 0,25 s quand le fond change, coupe sèche pour les sous-titres) ---
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                         "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
XF = 0.25; nf = int(total * FPS); bar = np.array([229, 9, 20], np.uint8)
keys = [frame_at(i / FPS) for i in range(nf)]; last_change = 0; before = keys[0]
bgk = lambda key: key[:-1] if key[0] in ("ph", "list", "num") else key  # image de fond, sans le sous-titre
grp = lambda key: (key[0],) if key[0] in ("list", "som", "hook") else key[:2]  # un changement de groupe déclenche le fondu
for i in range(nf):
    key = keys[i]
    if i and grp(key) != grp(keys[i - 1]): last_change = i; before = bgk(keys[i - 1])  # le fond change : fondu
    fr = draw(bgk(key))  # ("rub", k) : écran de passage, sans sous-titre
    a = (i - last_change + 1) / (XF * FPS)
    if last_change and a < 1: fr = (draw(before) * (1 - a) + fr * a).astype(np.uint8)
    if key[0] == "cta": key = key + (v_end,)
    if key[0] in ("ph", "list", "num", "cta") and key[-1]:  # sous-titre posé APRÈS le fondu : toujours net
        ck = ("cap", key[-1])
        if ck not in cache:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); caption(ImageDraw.Draw(ov), key[-1]); cache[ck] = ov
        im = Image.fromarray(fr); im.paste(cache[ck], (0, 0), cache[ck]); fr = np.asarray(im)
    fr = fr.copy(); fr[H - 10:, : int(W * i / nf)] = bar  # barre de progression
    proc.stdin.write(fr.tobytes())
proc.stdin.close(); proc.wait()
# --- outro WorldCut Daily (pipeline/outro.mp4, 3,5 s) collée à la fin ; WCD_SANS_OUTRO=1 pour s'en passer ---
OUTRO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outro.mp4")
if os.path.exists(OUTRO) and not os.environ.get("WCD_SANS_OUTRO") and (not COURT or B.get("outro")):
    corps = os.path.join(tmp, "corps.mp4"); os.replace(out, corps)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", corps, "-i", OUTRO, "-filter_complex",
                    "[0:v]fps=30,setsar=1[a];[1:v]fps=30,setsar=1[b];[0:a]aresample=48000,aformat=channel_layouts=stereo[x];"
                    "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.6[y];[a][x][b][y]concat=n=2:v=1:a=1[v][au]",
                    "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    total += 3.5
if planche:
    pl = Image.new("RGB", (3 * 360, -(-len(planche) // 3) * 350), BG); dp = ImageDraw.Draw(pl)
    for i, (p, pid) in enumerate(planche):
        x, y = (i % 3) * 360, (i // 3) * 350; pl.paste(cover(Image.open(p).convert("RGB"), 360, 320), (x, y))
        dp.text((x + 6, y + 324), f"pageid {pid}", font=font("m", 18), fill="#FFFFFF")
    pl.save(os.path.splitext(out)[0] + "-planche.png")
print(out, f"{total:.1f}s", "; ".join(c for _, c, _ in photos))
