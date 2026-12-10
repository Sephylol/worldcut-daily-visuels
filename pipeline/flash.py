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
    for k, it in enumerate(ITEMS):
        for p in it["phrases"]:
            if p.strip(): phrases.append(p.strip()); meta.append(k)
else:
    ITEMS = []; phrases = [p.strip() for p in B["phrases"] if p.strip()]; meta = [None] * len(phrases)
    if FMT == "focus": B["tag"] = render._norm_rub(B["rubrique"])
TAGCOL = render.couleur(B["tag"]) if FMT == "focus" else RED
v_end = B.get("voix_fin") or "Abonne-toi à WorldCut Daily pour ne rien rater de l'actu."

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
                "silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", str(SR), "-ac", "1", vw], check=True)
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
L = [len(p) + 4 for p in allp]; dur_vo = len(VO) / SR; bounds = [0.0]; acc = 0
for k in range(len(allp) - 1):  # frontière de phrase = la pause la plus proche de l'estimation proportionnelle
    acc += L[k]; est = dur_vo * acc / sum(L)
    cand = [g for g in gaps if g[0] > bounds[-1] + 0.5]
    g = min(cand, key=lambda g: abs((g[0] + g[1]) / 2 - est)) if cand else (est, est)
    if abs((g[0] + g[1]) / 2 - est) > 2.5: g = (est, est)
    bounds.append((g[0] + g[1]) / 2)
bounds.append(dur_vo)
LEAD = 0.1
starts = [LEAD + b for b in bounds[:-2]]; spans = [(LEAD + bounds[k], LEAD + bounds[k + 1]) for k in range(len(phrases))]
t_end = LEAD + bounds[-2]; total = LEAD + dur_vo + 1.0
voices = [None] * len(phrases)

# --- sous-titres : groupes de ≤ 3 mots, durée proportionnelle aux lettres (pauses aux virgules) ---
caps = []  # (début, fin, texte)
for i, p in enumerate(phrases):
    words = [w for w in re.sub(r"[«»“”\"]", "", p).replace(" °", "°").split() if re.search(r"\w", w)]; groups = []; cur = []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or len(" ".join(cur)) > 16 or re.search(r"[,.:;!?]$", w): groups.append(cur); cur = []
    if cur: groups.append(cur)
    wts = [sum(len(x) for x in g) + 2 + (3 if re.search(r"[,.:;!?]$", g[-1]) else 0) for g in groups]
    d0 = spans[i][0]; dur = spans[i][1] - spans[i][0] - 0.12; acc = 0
    for g, wt in zip(groups, wts):
        a = d0 + dur * acc / sum(wts); acc += wt; caps.append((a, d0 + dur * acc / sum(wts), " ".join(g)))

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
    it = ITEMS[meta[k]] if FMT == "journal" and meta[k] is not None else None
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
    f = font("b", 92); lines = wrap(d, text, f, W - 140); y = 1130 - (len(lines) - 1) * 104
    for l in lines:
        x = (W - d.textlength(l, font=f)) / 2
        for wd in l.split(" "):
            col = "#FF2D37" if re.search(r"\d", wd) else "#FFFFFF"
            d.text((x, y), wd, font=f, fill=col, stroke_width=8, stroke_fill="#000000"); x += d.textlength(wd + " ", font=f)
        y += 104
def hook_card(bg):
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
    for l in lines:
        d.text((84, y), l, font=f, fill="#FFFFFF", stroke_width=4, stroke_fill="#000000"); y += lh
    d.rectangle([84, y + 24, 264, 36 + y], fill=RED)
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
def frame_at(tt):
    if tt >= t_end: return ("end",)
    if tt < HOOK_T: return ("hook",)
    for s0, k in rub_starts:
        if s0 <= tt < s0 + RUB_T: return ("rub", k)
    k = max(i for i, s in enumerate(starts) if s <= tt + 1e-6)
    cap = next((c for c in reversed(caps) if c[0] <= tt and c[0] >= starts[k] - 0.01), None)
    return ("ph", k, cap[2] if cap else "")
def draw(key):
    if key in cache: return cache[key]
    if key[0] == "hook": im = hook_card(bgs[0][0])
    elif key[0] == "end": im = end_card()
    elif key[0] == "rub": im = rub_card(key[1])
    else:
        im = bgs[key[1]][0].copy(); d = ImageDraw.Draw(im); chrome(d, bgs[key[1]][1], key[1])
    arr = np.asarray(im, dtype=np.uint8); cache[key] = arr; return arr

# --- audio : voix + musique baissée ---
n = int(total * SR); vo = np.zeros(n); st = int(LEAD * SR); vo[st:st + len(VO)] = VO[: n - st]
vo /= max(1e-6, np.max(np.abs(vo))) / 0.92
env = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
mus = music.make_upbeat(total, seed)[:n]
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
for i in range(nf):
    key = keys[i]
    if i and key[:2] != keys[i - 1][:2]: last_change = i; before = keys[i - 1][:2] + ("",)  # le fond change : fondu
    fr = draw(key[:2] + ("",) if key[0] == "ph" else key)  # ("rub", k) : écran de passage, sans sous-titre; a = (i - last_change + 1) / (XF * FPS)
    if last_change and a < 1: fr = (draw(before) * (1 - a) + fr * a).astype(np.uint8)
    if key[0] == "ph" and key[2]:  # sous-titre posé APRÈS le fondu : toujours net
        ck = ("cap", key[2])
        if ck not in cache:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); caption(ImageDraw.Draw(ov), key[2]); cache[ck] = ov
        im = Image.fromarray(fr); im.paste(cache[ck], (0, 0), cache[ck]); fr = np.asarray(im)
    fr = fr.copy(); fr[H - 10:, : int(W * i / nf)] = bar  # barre de progression
    proc.stdin.write(fr.tobytes())
proc.stdin.close(); proc.wait()
if planche:
    pl = Image.new("RGB", (3 * 360, -(-len(planche) // 3) * 350), BG); dp = ImageDraw.Draw(pl)
    for i, (p, pid) in enumerate(planche):
        x, y = (i % 3) * 360, (i // 3) * 350; pl.paste(cover(Image.open(p).convert("RGB"), 360, 320), (x, y))
        dp.text((x + 6, y + 324), f"pageid {pid}", font=font("m", 18), fill="#FFFFFF")
    pl.save(os.path.splitext(out)[0] + "-planche.png")
print(out, f"{total:.1f}s", "; ".join(c for _, c, _ in photos))
