"""Vidéo verticale 1080x1920 v2 (Reel Instagram / TikTok / YouTube Shorts) : plus dynamique.
- voix off française (pipeline/voix.py, Piper, gratuite) qui lit l'accroche, le sommaire, chaque brève et la conclusion ;
- écran « Au programme » juste après l'accroche (sommaire des infos qui suivent) ;
- montage : jusqu'à 3 images Wikimedia Commons par brève, enchaînées en fondu (pas de zoom), crédit à l'écran ;
- musique originale entraînante (music.make_upbeat), baissée automatiquement sous la voix ;
- chaque écran dure le temps de sa voix off (au moins 7 s par brève).
Usage: python3 -I pipeline/reel2.py <dossier> <sortie.mp4> [seed]
Le dossier contient les slides NN.png et brief.json. Écrit aussi <sortie>-planche.png (images retenues + pageid) :
la regarder ; une image hors-sujet ou trompeuse -> ajouter son pageid dans "exclure" (liste) de l'item et relancer. Champs optionnels du JSON : "voix_accroche", "voix_sommaire",
"voix_fin" et, par item, "voix" (texte dit ; sinon titre + corps), "nb_images" (1 à 3, défaut 3), "exclure". Item sans "visual" = slide classique, sans image."""
import sys, os, glob, json, subprocess, tempfile, wave, time
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import music, render, commons, voix
d, out = sys.argv[1], sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
SR = music.SR; X = 0.5  # fondu entre écrans
slides = sorted(glob.glob(os.path.join(d, "[0-9][0-9].png")))
B = json.load(open(os.path.join(d, "brief.json"))); items = B["items"]
tmp = tempfile.mkdtemp()
bg = Image.new("RGB", (1080, 1920), "#0A0A0A"); dr = ImageDraw.Draw(bg)
dr.rectangle([0, 270, 1080, 277], fill="#E50914"); dr.rectangle([0, 1642, 1080, 1649], fill="#E50914")
render.logo(dr, 300, 120, 44)
render.spaced(dr, (262, 1720), "THE WORLD. IN SECONDS.", render.font("ebi", 30), "#FFFFFF", 5)
bgp = os.path.join(tmp, "bg.png"); bg.save(bgp)

# --- textes de la voix off ---
chiffre = "chiffre" in B["kicker"].lower()
hook = B.get("hook") or B["title"]
v_hook = B.get("voix_accroche") or hook
shorts = [it["short"] for it in items]
if B.get("voix_sommaire"): v_sum = B["voix_sommaire"]
elif len(shorts) == 1: v_sum = f"Au programme : {shorts[0]}."
else: v_sum = "Au programme : " + ", ".join(shorts[:-1]) + ", et " + shorts[-1] + "."
v_items = [it.get("voix") or f"{it['headline']}. {it['body']}" for it in items]
v_end = B.get("voix_fin") or "Toutes les sources sont en légende. Abonne-toi pour ne rien rater de l'actu."

def tts(text, name):
    p = os.path.join(tmp, name + ".wav"); voix.say(text, p)
    p2 = os.path.join(tmp, name + "_44.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-ar", str(SR), "-ac", "1", p2], check=True)
    with wave.open(p2) as w: return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32767

# --- écrans : (image ou None, durée, voix) ---
hookp = os.path.join(tmp, "hook.png"); render.render_hook_card(B, hookp)
sump = os.path.join(tmp, "sum.png"); render.render_summary_card(B, sump)
segs = []
a = tts(v_hook, "v_hook"); segs.append(dict(kind="full", img=hookp, voice=a, dur=max(2.6, len(a) / SR + 0.5), lead=0.15))
if not chiffre or len(items) > 1:
    a = tts(v_sum, "v_sum"); segs.append(dict(kind="full", img=sump, voice=a, dur=len(a) / SR + 0.9, lead=0.35))
credits = []; used = set(); planche = []
for k, it in enumerate(items, 1):
    a = tts(v_items[k - 1], f"v{k}"); du = max(7.0, len(a) / SR + 1.2)
    seg = dict(kind="slide", img=slides[k], voice=a, dur=du, lead=0.4)
    if it.get("visual"):
        time.sleep(8)  # Wikimedia limite le débit
        excl = {str(x) for x in it.get("exclure", [])}  # pageids Commons écartés après vérification de la planche
        got = commons.fetch_many(it["visual"], os.path.join(tmp, f"m{k}"), used | excl, int(it.get("nb_images", 3)))
        if not got:  # limite de débit Wikimedia : on patiente puis une 2e tentative
            time.sleep(45); got = commons.fetch_many(it["visual"], os.path.join(tmp, f"m{k}"), used | excl, int(it.get("nb_images", 3)))
        if got:
            for _, _, pid in got: used.add(pid)
            ov = os.path.join(tmp, f"ov{k}.png"); render.render_video_slide(it, k, len(slides), None, ov)
            # chaque image recadrée 1080x960 avec SON crédit, puis montage en fondus de 0,4 s (sans zoom)
            n = len(got); sd = (du + 0.4 * (n - 1)) / n; inp = []; fc = []
            for j, (p, cr, pid) in enumerate(got):
                im = Image.open(p).convert("RGB"); r = max(1080 / im.width, 960 / im.height)
                im = im.resize((round(im.width * r + 0.5), round(im.height * r + 0.5)))
                im = im.crop(((im.width - 1080) // 2, (im.height - 960) // 2, (im.width - 1080) // 2 + 1080, (im.height - 960) // 2 + 960))
                planche.append((im.copy(), f"brève {k} · pageid {pid}"))
                dd = ImageDraw.Draw(im); c = f"Image : {cr}"; f = render.font("r", 22)
                dd.text((1080 - 84 - dd.textlength(c, font=f), 925), c, font=f, fill=(225, 225, 225))
                p2 = os.path.join(tmp, f"m{k}_{j}c.png"); im.save(p2)
                inp += ["-loop", "1", "-framerate", "30", "-t", f"{sd:.2f}", "-i", p2]
                fc.append(f"[{j}:v]setsar=1,fps=30,format=yuv420p[i{j}]")
            prev = "[i0]"
            for j in range(1, n):
                fc.append(f"{prev}[i{j}]xfade=transition=fade:duration=0.4:offset={j * (sd - 0.4):.2f}[j{j}]"); prev = f"[j{j}]"
            mp = os.path.join(tmp, f"mont{k}.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-filter_complex", ";".join(fc) + f";{prev}null[o]",
                            "-map", "[o]", "-t", f"{du:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", mp], check=True)
            seg.update(kind="media", media=mp, ov=ov); credits += [c for _, c, _ in got]
    segs.append(seg)
a = tts(v_end, "v_end"); segs.append(dict(kind="slide", img=slides[-1], voice=a, dur=max(5.0, len(a) / SR + 1.5), lead=0.4))

durs = [s["dur"] for s in segs]; total = sum(durs) - X * (len(segs) - 1)
# --- audio : voix + musique entraînante baissée sous la voix ---
n = int((total + 0.3) * SR); vo = np.zeros(n); t0 = 0.0
for s in segs:
    st = int((t0 + s["lead"]) * SR); v = s["voice"][: max(0, n - st)]; vo[st:st + len(v)] += v; t0 += s["dur"] - X
vo /= max(1e-6, np.max(np.abs(vo))) / 0.9
env = np.convolve((np.abs(vo) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
duck = 1 - 0.6 * np.clip(env * 3, 0, 1)  # musique à ~40 % pendant la voix
mus = music.make_upbeat(total + 0.3, seed)
mix = mus * (0.55 * duck)[:, None] + vo[:, None] * 0.95
mix /= max(1.0, np.max(np.abs(mix)) / 0.97)
wav = os.path.join(tmp, "mix.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())

# --- vidéo ---
inp = ["-loop", "1", "-framerate", "30", "-i", bgp]; fc = []; idx = 1
for i, s in enumerate(segs):
    du = s["dur"]
    if s["kind"] == "media":
        inp += ["-i", s["media"], "-loop", "1", "-framerate", "30", "-t", f"{du}", "-i", s["ov"]]
        fc.append(f"[{idx}:v]fps=30,trim=duration={du},setpts=PTS-STARTPTS,pad=1080:1920:0:0:color=#0A0A0A[m{i}]")
        fc.append(f"[m{i}][{idx+1}:v]overlay=0:0:shortest=1,format=yuv420p[c{i}]"); idx += 2
    elif s["kind"] == "full":
        inp += ["-loop", "1", "-framerate", "30", "-t", f"{du}", "-i", s["img"]]
        fc.append(f"[{idx}:v]scale=1080:1920,setsar=1,fps=30,trim=duration={du},setpts=PTS-STARTPTS,format=yuv420p[c{i}]"); idx += 1
    else:
        inp += ["-loop", "1", "-framerate", "30", "-t", f"{du}", "-i", s["img"]]
        fc.append(f"[{idx}:v]scale=1080:1350,setsar=1,fps=30,format=yuva420p[s{i}]")
        fc.append(f"[0:v]trim=duration={du},setpts=PTS-STARTPTS,fps=30[b{i}];[b{i}][s{i}]overlay=0:285:shortest=1,format=yuv420p[c{i}]"); idx += 1
prev = "[c0]"; off = 0
for i in range(1, len(segs)):
    off += durs[i - 1] - X
    fc.append(f"{prev}[c{i}]xfade=transition=fade:duration={X}:offset={off:.2f}[x{i}]"); prev = f"[x{i}]"
fc.append(f"color=c=#E50914:s=1080x8:r=30:d={total:.2f}[bar];{prev}[bar]overlay=x='-1080+1080*t/{total:.2f}':y=1912[vout]")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-i", wav, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{idx}:a",
       "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
t0 = 0.0
for i, s in enumerate(segs):
    print(f"écran {i}: {s['kind']} {t0:.1f}-{t0 + s['dur']:.1f}s"); t0 += s["dur"] - X
if planche:  # planche de contrôle : toutes les images retenues, à regarder avant publication
    W_ = 3; pl = Image.new("RGB", (W_ * 360, ((len(planche) + W_ - 1) // W_) * 350), "#0A0A0A"); dp = ImageDraw.Draw(pl)
    for i, (im, lab) in enumerate(planche):
        x, y = (i % W_) * 360, (i // W_) * 350; pl.paste(im.resize((360, 320)), (x, y)); dp.text((x + 6, y + 324), lab, font=render.font("m", 18), fill="#FFFFFF")
    pl.save(os.path.splitext(out)[0] + "-planche.png")
print(out, f"{total:.1f}s", "; ".join(credits))
