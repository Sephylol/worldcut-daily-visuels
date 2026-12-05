"""Vidéo verticale 1080x1920 (TikTok / YouTube Shorts) : slides + images libres de droits (Pexels si clé, sinon Wikimedia Commons) + musique originale.
Usage: python3 reel.py <dossier> <sortie.mp4> [seed]
Le dossier contient les slides NN.png et brief.json. Si un item du JSON a un champ "visual" (mots-clés en anglais)
et que Pexels répond, la brève est montée avec une vidéo/photo d'illustration ; sinon, slide classique animée."""
import sys, os, glob, json, subprocess, tempfile, wave
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import music, render, pexels, commons, time
d, out = sys.argv[1], sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
slides = sorted(glob.glob(os.path.join(d, "[0-9][0-9].png")))
B = json.load(open(os.path.join(d, "brief.json"))) if os.path.exists(os.path.join(d, "brief.json")) else None
items = B["items"] if B else []
tmp = tempfile.mkdtemp(); total_n = len(slides)
bg = Image.new("RGB", (1080, 1920), "#0A0A0A"); dr = ImageDraw.Draw(bg)
dr.rectangle([0, 270, 1080, 277], fill="#E50914"); dr.rectangle([0, 1642, 1080, 1649], fill="#E50914")
render.logo(dr, 300, 120, 44)
render.spaced(dr, (262, 1720), "THE WORLD. IN SECONDS.", render.font("ebi", 30), "#FFFFFF", 5)
bgp = os.path.join(tmp, "bg.png"); bg.save(bgp)
durs = [4.0] + [11.0] * (total_n - 2) + [6.0]
# Accroche : écran titre-choc plein cadre dès la 1re image (sans fondu d'entrée), puis fondu vers la couverture
HOOK = 2.6
if B:
    hookp = os.path.join(tmp, "hook.png"); render.render_hook_card(B, hookp)
    slides = [hookp] + slides; durs = [HOOK] + durs
X = 1.2
nclips = len(slides)
total = sum(durs) - X * (nclips - 1)
off_i = nclips - total_n  # 1 si écran d'accroche
# médias Pexels
media = {}; used = set(); credits = []
for k, it in enumerate(items, 1):
    if not it.get("visual") or k >= total_n - 1: continue
    k += off_i
    p, cr, pid = pexels.fetch(it["visual"], os.path.join(tmp, f"m{k}"), used)
    if not p:  # repli : Wikimedia Commons (sans clé)
        time.sleep(8); p, cr, pid = commons.fetch(it["visual"], os.path.join(tmp, f"m{k}"), used)
    if p:
        used.add(pid); ov = os.path.join(tmp, f"ov{k}.png"); render.render_video_slide(it, k - off_i, total_n, cr, ov)
        media[k] = (p, ov); credits.append(cr)
wav = os.path.join(tmp, "m.wav"); a = music.make(total + 0.3, seed)
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(music.SR); w.writeframes((a * 32767).astype("<i2").tobytes())
inp = ["-loop", "1", "-framerate", "30", "-i", bgp]; fc = []; idx = 1
for i, (p, du) in enumerate(zip(slides, durs)):
    if i in media:
        mp, ov = media[i]
        if mp.endswith(".mp4"): inp += ["-stream_loop", "-1", "-t", f"{du}", "-i", mp]
        else: inp += ["-loop", "1", "-framerate", "30", "-t", f"{du}", "-i", mp]
        inp += ["-loop", "1", "-framerate", "30", "-t", f"{du}", "-i", ov]
        zoom = ""  # pas de zoom : image fixe, plus lisible (demande de Yohann)
        fc.append(f"[{idx}:v]scale=1200:1066:force_original_aspect_ratio=increase{zoom},crop=1080:960,setsar=1,fps=30,trim=duration={du},setpts=PTS-STARTPTS,pad=1080:1920:0:0:color=#0A0A0A[m{i}]")
        fc.append(f"[m{i}][{idx+1}:v]overlay=0:0:shortest=1,format=yuv420p[c{i}]"); idx += 2
    elif off_i and i == 0:
        inp += ["-loop", "1", "-framerate", "30", "-t", f"{du}", "-i", p]
        fc.append(f"[{idx}:v]scale=1080:1920,setsar=1,fps=30,trim=duration={du},setpts=PTS-STARTPTS,format=yuv420p[c{i}]"); idx += 1
    else:
        inp += ["-loop", "1", "-framerate", "30", "-t", f"{du}", "-i", p]
        fc.append(f"[{idx}:v]scale=1080:1350,setsar=1,fps=30,format=yuva420p[s{i}]")
        fc.append(f"[0:v]trim=duration={du},setpts=PTS-STARTPTS,fps=30[b{i}];[b{i}][s{i}]overlay=0:285:shortest=1,format=yuv420p[c{i}]"); idx += 1
prev = "[c0]"; off = 0
for i in range(1, nclips):
    off += durs[i - 1] - X
    fc.append(f"{prev}[c{i}]xfade=transition=fade:duration={X}:offset={off:.2f}[x{i}]"); prev = f"[x{i}]"
fc.append(f"color=c=#E50914:s=1080x8:r=30:d={total:.2f}[bar];{prev}[bar]overlay=x='-1080+1080*t/{total:.2f}':y=1912[vout]")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-i", wav, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{idx}:a",
       "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print(out, f"{total:.1f}s", f"{len(media)} image(s)", "; ".join(credits))
