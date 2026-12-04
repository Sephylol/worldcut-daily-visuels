"""Assemble les slides d'un dossier en vidéo verticale 1080x1920 avec musique originale et léger mouvement.
Usage: python3 reel.py <dossier_slides> <sortie.mp4> [seed]"""
import sys, os, glob, subprocess, tempfile, wave
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import music, render
d, out = sys.argv[1], sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
slides = sorted(glob.glob(os.path.join(d, "[0-9][0-9].png")))
tmp = tempfile.mkdtemp()
# Cadre fixe (bandeaux) + slide animée par-dessus
bg = Image.new("RGB", (1080, 1920), "#0A0A0A"); dr = ImageDraw.Draw(bg)
dr.rectangle([0, 270, 1080, 277], fill="#E50914"); dr.rectangle([0, 1642, 1080, 1649], fill="#E50914")
render.logo(dr, 300, 120, 44)
render.spaced(dr, (262, 1720), "THE WORLD. IN SECONDS.", render.font("ebi", 30), "#FFFFFF", 5)
bgp = os.path.join(tmp, "bg.png"); bg.save(bgp)
# Durées : couverture 5 s, brèves 11 s (temps de lecture), sources 6 s ; fondu de 1,2 s
durs = [5.0] + [11.0] * (len(slides) - 2) + [6.0]
X = 1.2
total = sum(durs) - X * (len(slides) - 1)
wav = os.path.join(tmp, "m.wav"); a = music.make(total + 0.3, seed)
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(music.SR); w.writeframes((a * 32767).astype("<i2").tobytes())
inp = ["-loop", "1", "-framerate", "30", "-i", bgp]
for p, du in zip(slides, durs): inp += ["-loop", "1", "-framerate", "30", "-t", f"{du}", "-i", p]
fc = []
for i, du in enumerate(durs):
    # zoom lent de 100 % à 103 % (effet Ken Burns) + apparition douce
    fc.append(f"[{i+1}:v]scale=w='trunc(1080*(1+0.03*t/{du})/2)*2':h=-2:eval=frame,crop=1080:1350,setsar=1,fps=30,format=yuva420p[s{i}]")
    fc.append(f"[0:v]trim=duration={du},setpts=PTS-STARTPTS,fps=30[b{i}];[b{i}][s{i}]overlay=0:285:shortest=1,format=yuv420p[c{i}]")
prev = "[c0]"; off = 0
for i in range(1, len(durs)):
    off += durs[i - 1] - X
    fc.append(f"{prev}[c{i}]xfade=transition=fade:duration={X}:offset={off:.2f}[x{i}]"); prev = f"[x{i}]"
# barre de progression continue
fc.append(f"color=c=#E50914:s=1080x8:r=30:d={total:.2f}[bar];{prev}[bar]overlay=x='-1080+1080*t/{total:.2f}':y=1912[vout]")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-i", wav, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{len(slides)+1}:a",
       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print(out, f"{total:.1f}s")
