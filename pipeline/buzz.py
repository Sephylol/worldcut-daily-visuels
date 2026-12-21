"""Format « Buzz » (demande de Yohann, 21/12/2026) : une vidéo virale du moment, reprise en court extrait dans notre DA.
Règles éditoriales et procédure : pipeline/BUZZ.md (à lire avant chaque Buzz).

Rendu 1080x1920 :
- (option) écran « IMAGES POUVANT CHOQUER » de 1,5 s au début (champ "avertissement") ;
- haut : logo, étiquette de rubrique « VU SUR LE WEB », titre (hook) ;
- milieu : l'extrait (8 à 20 s), cadré dans une fenêtre, fond = même image floutée ; zones floutées au besoin ("flou") ;
- bas : sous-titres de notre voix off (contexte vérifié), « Images : <crédit> », « Source : <médias> » ;
- son d'origine baissé sous la voix off (Gemini TTS, pipeline/voix.py, UNE requête), puis l'outro (pipeline/outro.mp4).

Usage : python3 -I pipeline/buzz.py <dossier>/buzz.json <dossier>/reel.mp4
        (le clip source doit être dans <dossier>/source.mp4, téléchargé par : python3 -I pipeline/buzz.py --telecharger <url> <dossier>)
JSON :
{"format": "buzz", "rubrique": "Vu sur le web", "hook": "≤ 45 caractères, factuel",
 "clip_url": "https://x.com/<compte>/status/<id>", "credit": "@compte sur X",
 "debut": 3.0, "fin": 15.0,                       # secondes du clip source gardées (≤ 20 s)
 "recadrage": [x, y, w, h],                        # optionnel : garder ce rectangle du clip (enlever un bandeau, un logo)
 "flou": [[t0, t1, x, y, w, h], ...],              # optionnel : rectangles floutés (coordonnées du clip source, temps du clip source)
 "avertissement": true,                            # images de violence : écran d'avertissement au début
 "son_original": 0.25,                             # volume du son d'origine sous la voix (0 = coupé)
 "phrases": ["contexte 1", "contexte 2", "contexte 3"],   # 2 à 4 phrases ≤ 20 mots, faits confirmés par les médias
 "source": "Le Progrès / franceinfo", "urls": ["https://..."]}
"""
import sys, os, json, re, subprocess, tempfile, wave, shutil
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render, voix
from render import font, logo, wrap, RED, BG

W, H, FPS = 1080, 1920, 30
VY, VH = 470, 1000          # fenêtre de l'extrait
SUB_Y = VY + VH + 40        # sous-titres
WARN = 1.6                  # durée de l'écran d'avertissement
MAX_CLIP = 20.0
V_END = "Abonne-toi à WorldCut Daily pour ne rien rater de l'actu."


def telecharger(url, dossier):
    """Télécharge la vidéo d'un post (X : x.com / video.twimg.com autorisés dans l'environnement) en <dossier>/source.mp4."""
    os.makedirs(dossier, exist_ok=True)
    try: subprocess.run(["yt-dlp", "--version"], check=True, capture_output=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "yt-dlp"], check=True)
    out = os.path.join(dossier, "source.mp4")
    subprocess.run(["yt-dlp", "--no-warnings", "--no-playlist", "-f", "best[ext=mp4]/best", "--recode-video", "mp4",
                    "-o", out, url], check=True)
    print(out, probe(out))


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                        "-of", "json", p], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout); s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def a_du_son(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    return bool(r.stdout.strip())


def main(src, out):
    B = json.load(open(src)); dossier = os.path.dirname(os.path.abspath(src)); tmp = tempfile.mkdtemp()
    clip = os.path.join(dossier, "source.mp4")
    if not os.path.exists(clip): sys.exit(f"pas de {clip} : lancer d'abord --telecharger")
    sw, sh, sdur = probe(clip)
    a, b = float(B.get("debut", 0)), float(B.get("fin", min(sdur, MAX_CLIP)))
    b = min(b, sdur)
    if b - a > MAX_CLIP + 0.01: sys.exit(f"extrait de {b - a:.1f} s : {MAX_CLIP:.0f} s maximum")
    rub = render._norm_rub(B.get("rubrique", "Vu sur le web")); col = render.couleur(rub)
    warn = WARN if B.get("avertissement") else 0.0
    phrases = [p.strip() for p in B["phrases"] if p.strip()]

    # --- voix : une seule synthèse (cache comme flash.py) ---
    texte = " ".join(phrases + [V_END]); cw = os.path.splitext(out)[0] + "-voix.wav"; ct = os.path.splitext(out)[0] + "-voix.txt"
    if not (os.path.exists(cw) and os.path.exists(ct) and open(ct).read() == texte):
        raw = os.path.join(tmp, "v.wav"); voix.say(texte, raw); shutil.copy(raw, cw); open(ct, "w").write(texte)
    vw = os.path.join(tmp, "vo.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", cw, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    "-ar", "48000", "-ac", "1", vw], check=True)
    with wave.open(vw) as w: dvo = w.getnframes() / w.getframerate()
    v0 = warn + 0.4                                   # la voix démarre juste après l'avertissement
    corps = max(warn + (b - a), v0 + dvo + 0.6)       # si la voix dépasse l'extrait, la dernière image reste figée

    # --- sous-titres : groupes de ~6 mots, temps au prorata des caractères ---
    seg = []
    for p in phrases + [V_END]:
        for part in re.split(r"(?<=[,:;])\s+", p):       # couper d'abord aux virgules, puis par ~7 mots
            ws = part.split(); n = max(1, round(len(ws) / 7)); k = -(-len(ws) // n)
            seg += [" ".join(ws[i:i + k]) for i in range(0, len(ws), k)]
    tot = sum(len(s) + 4 for s in seg); t = v0; subs = []
    for s in seg:
        d = dvo * (len(s) + 4) / tot; subs.append((t, t + d, s)); t += d

    # --- fond fixe : logo, étiquette, titre, crédits ---
    bg = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(bg)
    logo(d, 64, 96, 40)
    tg = "BUZZ · " + rub.upper(); f = font("eb", 30); tw = d.textlength(tg, font=f)
    d.rectangle([W - 64 - tw - 36, 96, W - 64, 146], fill=col); d.text((W - 64 - tw - 18, 103), tg, font=f, fill="#0A0A0A" if col != RED else "#FFFFFF")
    fh = font("bi", 64); lines = wrap(d, B["hook"].upper(), fh, W - 150)[:3]; y = 200 + (3 - len(lines)) * 36
    d.rectangle([64, y - 10, 72, y + 74 * len(lines) - 12], fill=col)
    for l in lines: d.text((96, y), l, font=fh, fill="#FFFFFF"); y += 74
    d.rectangle([0, VY - 6, W, VY], fill=col); d.rectangle([0, VY + VH, W, VY + VH + 6], fill=col)
    d.text((64, H - 150), f"Images : {B['credit']}", font=font("m", 28), fill="#D2D2D2")
    d.text((64, H - 108), "SOURCE", font=font("sb", 26), fill=RED); d.text((190, H - 111), B["source"], font=font("m", 30), fill="#D2D2D2")
    bg.save(os.path.join(tmp, "bg.png"))

    # --- écran d'avertissement ---
    if warn:
        wi = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(wi); logo(d, 64, 96, 40)
        f1 = font("bi", 96); y = 760
        for l in ["IMAGES", "POUVANT", "CHOQUER"]:
            d.text(((W - d.textlength(l, font=f1)) / 2, y), l, font=f1, fill="#FFFFFF" if l != "CHOQUER" else RED); y += 112
        d.rectangle([W / 2 - 60, y + 30, W / 2 + 60, y + 38], fill=RED)
        wi.save(os.path.join(tmp, "warn.png"))

    # --- sous-titres en images ---
    subp = []
    for i, (t0, t1, s) in enumerate(subs):
        im = Image.new("RGBA", (W, 240), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); f = font("b", 62)
        yy = 10
        for l in wrap(dd, s, f, W - 120)[:3]:
            x = (W - dd.textlength(l, font=f)) / 2
            for wd in l.split(" "):
                dd.text((x, yy), wd, font=f, fill="#FF2D37" if re.search(r"\d", wd) else "#FFFFFF", stroke_width=6, stroke_fill="#000000")
                x += dd.textlength(wd + " ", font=f)
            yy += 74
        p = os.path.join(tmp, f"s{i:02d}.png"); im.save(p); subp.append(p)

    # --- graphe ffmpeg ---
    cx, cy, cw_, ch_ = B.get("recadrage") or [0, 0, sw, sh]
    sc = min(W / cw_, VH / ch_); fw, fh_ = int(cw_ * sc) // 2 * 2, int(ch_ * sc) // 2 * 2
    son = a_du_son(clip); vol = float(B.get("son_original", 0.25))
    cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{corps:.2f}", "-i", os.path.join(tmp, "bg.png"),
           "-ss", f"{a:.2f}", "-t", f"{b - a:.2f}", "-i", clip, "-i", vw]
    nin = 3
    if warn: cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{warn:.2f}", "-i", os.path.join(tmp, "warn.png")]; iw = nin; nin += 1
    for p in subp: cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{corps:.2f}", "-i", p]
    fc = ["[1:v]fps=30,setsar=1,setpts=PTS-STARTPTS[c0]"]; last = "c0"
    for j, (t0, t1, x, y, w, h) in enumerate(B.get("flou", [])):   # flous, en coordonnées / temps du clip source
        fc.append(f"[{last}]split[fa{j}][fb{j}];[fb{j}]crop={int(w)}:{int(h)}:{int(x)}:{int(y)},boxblur=30:5[fz{j}];"
                  f"[fa{j}][fz{j}]overlay={int(x)}:{int(y)}:enable='between(t,{t0 - a:.2f},{t1 - a:.2f})'[fl{j}]"); last = f"fl{j}"
    pad = max(0.0, corps - warn - (b - a))
    fc.append(f"[{last}]crop={int(cw_)}:{int(ch_)}:{int(cx)}:{int(cy)},tpad=start_duration={warn:.2f}:stop_mode=clone:stop_duration={pad + 0.1:.2f},split[k1][k2]")
    fc.append(f"[k1]scale={W}:{VH}:force_original_aspect_ratio=increase,crop={W}:{VH},boxblur=24:3,eq=brightness=-0.25[kb]")
    fc.append(f"[k2]scale={fw}:{fh_}[kf];[kb][kf]overlay=(W-w)/2:(H-h)/2[win]")
    fc.append(f"[0:v][win]overlay=0:{VY}[b0]"); last = "b0"
    if warn: fc.append(f"[{last}][{iw}:v]overlay=0:0:enable='lt(t,{warn:.2f})'[bw]"); last = "bw"
    for i, (t0, t1, s) in enumerate(subs):
        fc.append(f"[{last}][{nin + i}:v]overlay=0:{SUB_Y}:enable='between(t,{t0:.2f},{t1:.2f})'[b{i + 1}]"); last = f"b{i + 1}"
    fc.append(f"[2:a]adelay={int(v0 * 1000)}|{int(v0 * 1000)},volume=1.5,aformat=channel_layouts=stereo[vo]")
    if son and vol > 0:
        fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,volume={vol},afade=t=in:d=0.2,"
                  f"afade=t=out:st={b - a - 0.4:.2f}:d=0.4,adelay={int(warn * 1000)}|{int(warn * 1000)}[so]")
        fc.append("[vo][so]amix=inputs=2:duration=longest:normalize=0,apad,loudnorm=I=-15:TP=-1.5[aout]")
    else: fc.append("[vo]apad,loudnorm=I=-15:TP=-1.5[aout]")
    body = os.path.join(tmp, "corps.mp4")
    cmd += ["-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", "[aout]", "-t", f"{corps:.2f}", "-r", str(FPS),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", body]
    subprocess.run(cmd, check=True)

    # --- outro ---
    outro = os.path.join(HERE, "outro.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", body, "-i", outro, "-filter_complex",
                    "[0:v]fps=30,setsar=1[a];[1:v]fps=30,setsar=1[b];[0:a]aresample=48000,aformat=channel_layouts=stereo[x];"
                    "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.6[y];[a][x][b][y]concat=n=2:v=1:a=1[v][au]",
                    "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    # planche de contrôle : 4 images
    pl = Image.new("RGB", (4 * 270, 480), BG)
    for i, tt in enumerate([0.5 if warn else 1.0, warn + 2, warn + (b - a) / 2, corps - 1]):
        fp = os.path.join(tmp, f"p{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", out, "-frames:v", "1", "-vf", "scale=270:480", fp], check=True)
        pl.paste(Image.open(fp), (i * 270, 0))
    pl.save(os.path.splitext(out)[0] + "-planche.png")
    print(out, f"{corps + 3.5:.1f}s (extrait {b - a:.1f} s, voix {dvo:.1f} s)")


if __name__ == "__main__":
    if sys.argv[1] == "--telecharger": telecharger(sys.argv[2], sys.argv[3])
    else: main(sys.argv[1], sys.argv[2])
