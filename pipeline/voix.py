"""Voix off française.
1) Par défaut : Gemini TTS de Google AI Studio (voix naturelle), si la variable GEMINI_API_KEY est définie.
   Modèle GEMINI_TTS_MODEL (défaut gemini-3.8-flash-tts, repli gemini-2.5-flash-preview-tts), voix GEMINI_TTS_VOICE (défaut VOICE ci-dessous).
2) Secours automatique : Piper (voix « siwis », gratuite et locale, un peu robotique) si pas de clé ou si l'API échoue.
Usage: python3 voix.py "texte" sortie.wav [voix_gemini]"""
import os, re, sys, io, json, time, base64, subprocess, tarfile, urllib.request, urllib.error, wave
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
VOICE = "Charon"  # voix Gemini retenue ; changer ici ou via GEMINI_TTS_VOICE
# Consigne de ton en préfixe « Dis … : » (format reconnu par les modèles TTS : elle n'est pas lue à voix haute,
# contrairement à une consigne longue en phrase séparée, qui l'était).
STYLE = "Dis en français, comme un présentateur de flash info dynamique et chaleureux, avec un débit rapide : "
# Plan gratuit Google AI Studio : ~10 requêtes/jour PAR modèle -> on enchaîne les modèles TTS quand l'un est épuisé.
MODELS = [os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts"), "gemini-3.1-flash-tts-preview",
          "gemini-2.5-flash-preview-tts", "gemini-3.8-flash-lite-tts", "gemini-2.5-pro-preview-tts"]
def gemini(text, out, voice=None):
    """Synthèse Gemini TTS -> WAV (durée en s). Lève une exception si aucun modèle ne répond."""
    key = os.environ["GEMINI_API_KEY"]; voice = voice or os.environ.get("GEMINI_TTS_VOICE", VOICE)
    t = re.sub(r"[()«»“”\"]", "", text).strip(); nwords = len(t.split())
    body = {"contents": [{"parts": [{"text": STYLE + t}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    last = None
    for model in dict.fromkeys(MODELS):
        for essai in range(2):
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                         json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                d = json.load(urllib.request.urlopen(req, timeout=180))
                part = d["candidates"][0]["content"]["parts"][0]["inlineData"]; raw = base64.b64decode(part["data"])
                if raw[:4] == b"RIFF": open(out, "wb").write(raw)  # déjà un WAV
                else:  # PCM 16 bits brut (audio/L16;rate=24000)
                    m = re.search(r"rate=(\d+)", part.get("mimeType", "")); sr = int(m.group(1)) if m else 24000
                    with wave.open(out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(raw)
                with wave.open(out) as w: dur = w.getnframes() / w.getframerate()
                # garde-fou : trop long = le modèle a lu la consigne ou divague -> modèle suivant
                if dur < 0.3 or dur > nwords * 0.6 + 3: last = f"{model}: durée suspecte {dur:.1f}s"; break
                print(f"[voix] {model} / {voice} : {dur:.1f}s", file=sys.stderr); return dur
            except urllib.error.HTTPError as e:
                last = f"{model}: HTTP {e.code} {e.read()[:160]!r}"
                if e.code in (500, 503) and essai == 0: time.sleep(10); continue
                break  # 429 = quota du jour épuisé pour ce modèle -> modèle suivant
            except Exception as e:
                last = f"{model}: {e}"
                if essai == 0: time.sleep(5); continue
    raise RuntimeError(last)
def say(text, out, voice=None):
    if os.environ.get("GEMINI_API_KEY"):
        try: return gemini(text, out, voice)
        except Exception as e: print(f"[voix] Gemini TTS indisponible ({e}) : secours Piper", file=sys.stderr)
    setup()
    subprocess.run([sys.executable, "-m", "piper", "-m", MODEL, "--length-scale", str(SPEED), "-f", out],
                   input=oral(text).encode(), check=True, stderr=subprocess.DEVNULL)
    with wave.open(out) as w: return w.getnframes() / w.getframerate()
if __name__ == "__main__":
    print(say(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
