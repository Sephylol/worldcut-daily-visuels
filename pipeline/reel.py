"""Assemble les slides d'un dossier en Reel 1080x1920 avec musique originale.
Usage: python3 reel.py <dossier_slides> <sortie.mp4> [seed]"""
import sys, os, glob, subprocess, tempfile
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import music, wave, render
d, out = sys.argv[1], sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
slides = sorted(glob.glob(os.path.join(d, "[0-9][0-9].png")))
tmp = tempfile.mkdtemp()
frames = []
for i, p in enumerate(slides):
    c = Image.new("RGB", (1080, 1920), "#0A0A0A"); dr = ImageDraw.Draw(c)
    c.paste(Image.open(p).convert("RGB"), (0, 285))
    dr.rectangle([0, 270, 1080, 277], fill="#E50914"); dr.rectangle([0, 1642, 1080, 1649], fill="#E50914")
    render.logo(dr, 300, 120, 44)
    render.spaced(dr, (262, 1720), "THE WORLD. IN SECONDS.", render.font("ebi", 30), "#FFFFFF", 5)
    w = int(1080 * (i + 1) / len(slides)); dr.rectangle([0, 1912, w, 1920], fill="#E50914")
    f = os.path.join(tmp, f"{i:02d}.png"); c.save(f); frames.append(f)
# durées : couverture 3,5 s, brèves 7 s, sources 4 s
durs = [3.5] + [7.0] * (len(frames) - 2) + [4.0]
X = 0.5
total = sum(durs) - X * (len(frames) - 1)
wav = os.path.join(tmp, "m.wav"); a = music.make(total + 0.2, seed)
with wave.open(wav, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(music.SR); w.writeframes((a * 32767).astype("<i2").tobytes())
inp = []
for f, du in zip(frames, durs): inp += ["-loop", "1", "-t", str(du), "-i", f]
fc = []; prev = "[0:v]"; off = 0
for i in range(1, len(frames)):
    off += durs[i - 1] - X
    lab = f"[v{i}]"; fc.append(f"{prev}[{i}:v]xfade=transition=slideleft:duration={X}:offset={off:.2f}{lab}"); prev = lab
fc.append(f"{prev}format=yuv420p,fps=30[vout]")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-i", wav, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{len(frames)}:a",
       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
print(out, f"{total:.1f}s")
