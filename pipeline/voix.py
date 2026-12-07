"""Voix off française gratuite et locale (Piper, voix « siwis » sous licence libre), sans clé ni crédits.
Installe piper-tts et télécharge la voix au besoin (GitHub rhasspy/piper, ~58 Mo, mis en cache dans /tmp).
Usage: python3 voix.py "texte" sortie.wav"""
import os, re, sys, subprocess, tarfile, urllib.request, wave
CACHE = "/tmp/piper-voix"; MODEL = os.path.join(CACHE, "fr-siwis-medium.onnx")
URL = "https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-fr-siwis-medium.tar.gz"
SPEED = 0.92  # < 1 = un peu plus rapide que la voix par défaut, ton « flash info »
def setup():
    try: import piper_tts  # noqa
    except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", "piper-tts"], check=True)
    if not os.path.exists(MODEL):
        os.makedirs(CACHE, exist_ok=True); tgz = os.path.join(CACHE, "v.tgz")
        urllib.request.urlretrieve(URL, tgz); tarfile.open(tgz).extractall(CACHE, filter="data"); os.remove(tgz)
def oral(t):
    """Texte écrit -> texte à dire (symboles, nombres à virgule, guillemets)."""
    t = re.sub(r"(\d),(\d)", r"\1 virgule \2", t)
    t = t.replace("%", " pour cent").replace("°C", " degrés").replace("€", " euros").replace("km/h", " kilomètres-heure")
    t = re.sub(r"\b(\d+) ?m\b", r"\1 mètres", t)
    t = re.sub(r"[«»\"“”()]", "", t).replace(" :", ",").replace("…", ".")
    return re.sub(r"\s+", " ", t).strip()
def say(text, out):
    setup()
    subprocess.run([sys.executable, "-m", "piper", "-m", MODEL, "--length-scale", str(SPEED), "-f", out],
                   input=oral(text).encode(), check=True, stderr=subprocess.DEVNULL)
    with wave.open(out) as w: return w.getnframes() / w.getframerate()
if __name__ == "__main__":
    print(say(sys.argv[1], sys.argv[2]))
