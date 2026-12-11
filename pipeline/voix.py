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
# PAS de consigne de ton envoyée au modèle TTS : les modèles Gemini TTS n'acceptent pas d'instruction séparée
# (systemInstruction refusé : « Developer instruction is not enabled for this model ») et toute consigne mise dans le texte
# finit tôt ou tard lue à voix haute (incident du 8/12/2026 : « Dis en français comme un présentateur… » prononcé
# dans deux vidéos). On n'envoie donc QUE le texte à dire, et verifier() contrôle l'audio par transcription.
STYLE = ""
# Mots d'une consigne de ton : s'ils apparaissent dans la transcription sans être dans le texte, l'audio est rejeté.
MOTS_CONSIGNE = ["présentateur", "presentateur", "animateur", "chaleureux", "débit", "debit", "dis en français",
                 "dit en français", "dis en francais", "ton dynamique", "lis le texte", "lis uniquement"]
STT_MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash"]
# Plan gratuit Google AI Studio : ~10 requêtes/jour PAR modèle -> on enchaîne les modèles TTS quand l'un est épuisé.
MODELS = [os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts"), "gemini-3.1-flash-tts-preview",
          "gemini-2.5-flash-preview-tts", "gemini-3.8-flash-lite-tts", "gemini-2.5-pro-preview-tts"]
def gemini(text, out, voice=None):
    """Synthèse Gemini TTS -> WAV (durée en s). Lève une exception si aucun modèle ne répond."""
    key = os.environ["GEMINI_API_KEY"]; voice = voice or os.environ.get("GEMINI_TTS_VOICE", VOICE)
    t = re.sub(r"[()«»“”\"]", "", text).strip(); nwords = len(t.split())
    body = {"contents": [{"parts": [{"text": t}]}],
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
                ok, why = verifier(text, out)
                if not ok: last = f"{model}: {why}"; print(f"[voix] REJET {last}", file=sys.stderr); break
                print(f"[voix] {model} / {voice} : {dur:.1f}s ({why})", file=sys.stderr); return dur
            except urllib.error.HTTPError as e:
                last = f"{model}: HTTP {e.code} {e.read()[:160]!r}"
                if e.code in (500, 503) and essai == 0: time.sleep(10); continue
                break  # 429 = quota du jour épuisé pour ce modèle -> modèle suivant
            except Exception as e:
                last = f"{model}: {e}"
                if essai == 0: time.sleep(5); continue
    raise RuntimeError(last)
def _norm(t):
    t = t.lower().replace("\u202f", " ").replace("\xa0", " ")
    t = re.sub(r"(\d)[ .](?=\d{3}\b)", r"\1", t)  # « 60 000 » = « 60000 »
    return re.findall(r"[a-zàâäçéèêëîïôöùûüœ0-9]+", t)
def transcrire(path):
    """Transcription de l'audio (wav/mp3/mp4) par un modèle Gemini texte. Renvoie le texte, ou None si indisponible."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key: return None
    import tempfile; mp3 = os.path.join(tempfile.mkdtemp(), "a.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "48k", mp3], check=True)
    data = base64.b64encode(open(mp3, "rb").read()).decode()
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/mp3", "data": data}},
            {"text": "Transcris mot pour mot, en français, TOUT ce qui est prononcé dans cet audio, y compris d'éventuelles "
                     "consignes ou phrases hors sujet (ignore la musique). Réponds uniquement par la transcription."}]}]}
    for model in STT_MODELS:
        for essai in range(2):
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                         json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
            try:
                d = json.load(urllib.request.urlopen(req, timeout=120))
                return d["candidates"][0]["content"]["parts"][0]["text"].strip()
            except urllib.error.HTTPError as e:
                if e.code in (500, 503) and essai == 0: time.sleep(8); continue
                break
            except Exception:
                if essai == 0: time.sleep(5); continue
    return None
def verifier(texte, path):
    """Contrôle avant publication : la voix dit le texte attendu et AUCUNE consigne. Renvoie (ok, explication).
    - rejet si un mot de consigne (MOTS_CONSIGNE) est entendu alors qu'il n'est pas dans le texte ;
    - rejet si l'audio commence par des mots absents du texte (consigne ou préambule lu) ;
    - rejet si moins de 75 % des mots du texte sont retrouvés.
    Transcription indisponible : accepté avec avertissement (aucune consigne n'est envoyée au TTS)."""
    tr = transcrire(path)
    if tr is None: return True, "transcription indisponible, contrôle non fait"
    # la transcription Gemini s'arrête parfois en cours de route (11/12/2026) : jusqu'à 2 nouveaux essais si elle est
    # nettement plus courte que le texte attendu ; on garde la plus longue
    for _ in range(2):
        if len(_norm(tr)) >= 0.8 * len(_norm(texte)): break
        tr2 = transcrire(path)
        if tr2 and len(_norm(tr2)) > len(_norm(tr)): tr = tr2
    tl, xl = " ".join(_norm(tr)), " ".join(_norm(texte))
    for m in MOTS_CONSIGNE:
        if m in tl and m not in xl: return False, f"consigne entendue (« {m} ») : {tr[:120]}"
    import difflib
    tw, xw = _norm(tr), _norm(texte)
    debut = [w for w in tw[:6] if w not in set(xw)]
    if len(debut) >= 3: return False, f"début inattendu « {' '.join(tw[:6])} »"
    sm = difflib.SequenceMatcher(None, xw, tw, autojunk=False)
    couvert = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(xw))
    if couvert < 0.75: return False, f"seulement {couvert:.0%} du texte retrouvé : {tr[:120]}"
    return True, f"transcription conforme à {couvert:.0%}"
def say(text, out, voice=None):
    if os.environ.get("GEMINI_API_KEY"):
        try: return gemini(text, out, voice)
        except Exception as e: print(f"[voix] Gemini TTS indisponible ({e}) : secours Piper", file=sys.stderr)
    setup()
    subprocess.run([sys.executable, "-m", "piper", "-m", MODEL, "--length-scale", str(SPEED), "-f", out],
                   input=oral(text).encode(), check=True, stderr=subprocess.DEVNULL)
    with wave.open(out) as w: return w.getnframes() / w.getframerate()
if __name__ == "__main__":
    if sys.argv[1] == "--verifier":
        # python3 -I pipeline/voix.py --verifier <reel.mp4> <flash.json> : contrôle OBLIGATOIRE avant publication
        B = json.load(open(sys.argv[3]))
        if B.get("format") == "journal":  # même ordre que flash.py : accroche dite, puis les rubriques dans l'ordre fixe
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import render
            ph = [B.get("accroche_dite") or f"Le Journal de WorldCut Daily, {B['date'].lower()}.", render.sommaire_dit(B)] + [p for it in render.ordonner(B["items"]) for p in it["phrases"]]
        else: ph = B["phrases"]
        texte = " ".join([p for p in ph if p.strip()] + [B.get("voix_fin") or "Abonne-toi à WorldCut Daily pour ne rien rater de l'actu."])
        ok, why = verifier(texte, sys.argv[2]); print(("OK : " if ok else "BLOQUÉ : ") + why); sys.exit(0 if ok else 1)
    print(say(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None))
