"""Piste de fond originale (lo-fi / chill-hop léger et positif), 100 % synthétisée, libre de droits.
Tonalités majeures, groove doux à 90 BPM, batterie feutrée, niveau bas pour rester en fond pendant la lecture.
Usage: python3 music.py out.wav duree_s [seed]"""
import sys, wave, numpy as np
SR = 44100
PROGS = [  # tout en majeur / lumineux
    [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]],  # Cmaj7 Am7 Fmaj7 G7
    [[53, 57, 60, 64], [55, 59, 62, 66], [52, 55, 59, 62], [57, 60, 64, 67]],  # Fmaj7 G Em7 Am7
    [[55, 59, 62, 66], [52, 55, 59, 62], [48, 52, 55, 59], [50, 54, 57, 60]],  # Gmaj7 Em7 Cmaj7 D7
]
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def lp1(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def make(dur, seed=0):
    rng = np.random.default_rng(seed)
    prog = PROGS[seed % len(PROGS)]
    bpm = 90; beat = 60 / bpm; bar = 4 * beat; n = int(dur * SR)
    L_ = np.zeros(n); R_ = np.zeros(n)
    def add(st, sig, pan=0.5):
        if st >= n: return
        sig = sig[: n - st]; L_[st:st + len(sig)] += sig * (1 - pan) * 2; R_[st:st + len(sig)] += sig * pan * 2
    def keys(m, l, vel):  # piano électrique doux
        t = np.arange(int(l * SR)) / SR; f = hz(m)
        s = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * t) * np.exp(-t * 6))
        return s * np.exp(-t * 2.5) * np.minimum(1, t / 0.008) * vel
    nb = int(np.ceil(dur / bar))
    for b in range(nb):
        ch = prog[b % 4]; s = int(b * bar * SR)
        # accords syncopés (temps 1 et "et" du 2)
        for off, vel in [(0, 0.05), (1.5, 0.035), (3, 0.03)]:
            for j, m in enumerate(ch):
                add(s + int((off * beat + j * 0.012) * SR), keys(m, 1.4, vel), 0.4 + 0.07 * j)
        # basse ronde
        for off, m in [(0, ch[0] - 12), (2.5, ch[0] - 12), (3.5, ch[2] - 24)]:
            t = np.arange(int(0.45 * SR)) / SR
            add(s + int(off * beat * SR), np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 4) * np.minimum(1, t / 0.01) * 0.11)
        # petite mélodie joyeuse, une mesure sur deux
        if b % 2 == 1:
            scale = [72, 74, 76, 79, 81]
            for k in range(4):
                if rng.random() < 0.7:
                    add(s + int((k * 0.75 + 0.5) * beat * SR), keys(int(rng.choice(scale)), 0.9, 0.035), rng.uniform(0.3, 0.7))
        # batterie feutrée
        for k in range(4):
            st = s + int(k * beat * SR)
            if k in (0, 2) and b > 0:
                t = np.arange(int(0.2 * SR)) / SR
                add(st, np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 25) + 50) / SR) * np.exp(-t * 12) * 0.13)
            if k in (1, 3) and b > 0:
                l = int(0.12 * SR); sn = rng.standard_normal(l) * np.exp(-np.arange(l) / SR * 30) * 0.035
                add(st, lp1(sn, 3000), 0.55)
            for h in (0, 0.5):
                l = int(0.03 * SR); hh = np.diff(rng.standard_normal(l), prepend=0) * np.exp(-np.arange(l) / SR * 120) * 0.012
                add(st + int(h * beat * 1.08 * SR), hh, 0.65)  # léger swing
    out = np.stack([lp1(L_, 5000), lp1(R_, 5000)], axis=1)
    k = int(0.18 * SR); out[k:] += out[:-k] * 0.18
    fi, fo = int(1.0 * SR), int(2.0 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    out /= np.max(np.abs(out)) / 0.55   # niveau bas : musique de fond
    return out
if __name__ == "__main__":
    a = make(float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())


# --- Version « entraînante » (vidéos avec voix off, demande de Yohann du 7/12/2026) ---
# Pop électro légère et positive : majeur, 112 BPM, arpèges pincés, kick doux en 4/4, claps feutrés.
# Pas de grosses percussions ni de basse saturée (la piste « pulsée » du 4/12 avait été jugée agressive).
UP_PROGS = [
    [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]],  # C G Am F
    [[53, 57, 60], [60, 64, 67], [55, 59, 62], [57, 60, 64]],  # F C G Am
    [[62, 66, 69], [57, 61, 64], [59, 62, 66], [55, 59, 62]],  # D A Bm G
]
def make_upbeat(dur, seed=0):
    rng = np.random.default_rng(seed)
    prog = UP_PROGS[seed % len(UP_PROGS)]
    bpm = 112; beat = 60 / bpm; bar = 4 * beat; n = int(dur * SR)
    L_ = np.zeros(n); R_ = np.zeros(n)
    def add(st, sig, pan=0.5):
        if st >= n or st < 0: return
        sig = sig[: n - st]; L_[st:st + len(sig)] += sig * (1 - pan) * 2; R_[st:st + len(sig)] += sig * pan * 2
    def pluck(m, l, vel):
        t = np.arange(int(l * SR)) / SR; f = hz(m)
        s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
        return s * np.exp(-t * 9) * np.minimum(1, t / 0.004) * vel
    def pad(ms, l, vel):
        t = np.arange(int(l * SR)) / SR; s = np.zeros_like(t)
        for m in ms:
            for dt in (-0.08, 0.08):
                s += np.sin(2 * np.pi * hz(m + 12) * (1 + dt / 100) * t)
        env = np.minimum(1, t / 0.25) * np.minimum(1, (l - t) / 0.3)
        return s * env * vel / len(ms)
    nb = int(np.ceil(dur / bar))
    pat = [0, 1, 2, 1, 0, 2, 1, 2]
    for b in range(nb):
        ch = prog[b % 4]; s = int(b * bar * SR)
        add(s, pad(ch, bar, 0.035), 0.5)
        # arpège en croches
        for k in range(8):
            m = ch[pat[(k + b) % 8]] + 12 + (12 if k == 7 and b % 2 else 0)
            add(s + int(k * 0.5 * beat * SR), pluck(m, 0.35, 0.05 if k % 2 == 0 else 0.035), 0.35 if k % 2 else 0.65)
        # basse sur les contretemps
        for k in range(4):
            t = np.arange(int(0.22 * SR)) / SR
            add(s + int((k + 0.5) * beat * SR), np.sin(2 * np.pi * hz(ch[0] - 24) * t) * np.exp(-t * 7) * np.minimum(1, t / 0.005) * 0.12)
        # mélodie : une mesure sur deux
        if b % 2 == 1:
            sc = [72, 74, 76, 79, 81, 84]
            for k in range(6):
                if rng.random() < 0.65:
                    add(s + int(k * 0.66 * beat * SR), pluck(int(rng.choice(sc)), 0.5, 0.03), rng.uniform(0.3, 0.7))
        if b == 0: continue  # 1re mesure sans batterie (entrée douce)
        for k in range(4):
            st = s + int(k * beat * SR)
            t = np.arange(int(0.18 * SR)) / SR
            add(st, np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 30) + 48) / SR) * np.exp(-t * 14) * 0.12)  # kick doux
            if k in (1, 3):
                l = int(0.15 * SR); cl = rng.standard_normal(l) * np.exp(-np.arange(l) / SR * 28) * 0.03
                add(st, lp1(cl, 4500), 0.55)  # clap feutré
            l = int(0.025 * SR)
            hh = np.diff(rng.standard_normal(l), prepend=0) * np.exp(-np.arange(l) / SR * 140) * 0.016
            add(st + int(0.5 * beat * SR), hh, 0.7)  # charleston sur le contretemps
    out = np.stack([lp1(L_, 7000), lp1(R_, 7000)], axis=1)
    k = int(0.134 * SR); out[k:] += out[:-k] * 0.15
    fi, fo = int(0.5 * SR), int(2.0 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    out /= np.max(np.abs(out)) / 0.6
    return out


# --- Styles variés (demande de Yohann du 11/12/2026 : « changeons la musique, histoire de varier ») ---
# Toujours en majeur, doux, sans grosses percussions. flash.py choisit le style avec style_pour(seed) (rotation
# d'un post à l'autre) ou le champ "musique" du JSON : "pop", "tropical", "funk" ou "lofi".
def _mixdown(L_, R_, fc=7000, delay=0.134, fb=0.15, fi_s=0.5, gain=0.6):
    out = np.stack([lp1(L_, fc), lp1(R_, fc)], axis=1)
    k = int(delay * SR); out[k:] += out[:-k] * fb
    fi, fo = int(fi_s * SR), int(2.0 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    out /= np.max(np.abs(out)) / gain
    return out
def _bus(n):
    L_ = np.zeros(n); R_ = np.zeros(n)
    def add(st, sig, pan=0.5):
        if st >= n or st < 0: return
        sig = sig[: n - st]; L_[st:st + len(sig)] += sig * (1 - pan) * 2; R_[st:st + len(sig)] += sig * pan * 2
    return L_, R_, add

TROP_PROGS = [
    [[60, 64, 67], [65, 69, 72], [67, 71, 74], [65, 69, 72]],  # C F G F
    [[62, 66, 69], [67, 71, 74], [69, 73, 76], [67, 71, 74]],  # D G A G
    [[57, 61, 64], [62, 66, 69], [64, 68, 71], [62, 66, 69]],  # A D E D
]
def make_tropical(dur, seed=0):
    """Tropical house douce, 100 BPM : marimba, shaker, kick feutré, basse ronde. Ensoleillé, jamais agressif."""
    rng = np.random.default_rng(seed + 7); prog = TROP_PROGS[seed % len(TROP_PROGS)]
    beat = 60 / 100; bar = 4 * beat; n = int(dur * SR); L_, R_, add = _bus(n)
    def marimba(m, l, vel):
        t = np.arange(int(l * SR)) / SR; f = hz(m)
        s = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)
        return s * np.minimum(1, t / 0.003) * vel
    rythme = [0, 0.75, 1.5, 2.5, 3, 3.5]  # motif syncopé
    for b in range(int(np.ceil(dur / bar))):
        ch = prog[b % 4]; s = int(b * bar * SR)
        for j, off in enumerate(rythme):
            add(s + int(off * beat * SR), marimba(ch[(j + b) % 3] + 12, 0.6, 0.06), 0.3 + 0.4 * (j % 2))
        t = np.arange(int(1.1 * SR)) / SR
        for off in (0, 2):  # basse tenue
            add(s + int(off * beat * SR), np.sin(2 * np.pi * hz(ch[0] - 24) * t) * np.exp(-t * 2.2) * np.minimum(1, t / 0.01) * 0.11)
        if b % 2 == 1:  # petite flûte douce (sinus + vibrato)
            for k in range(3):
                if rng.random() < 0.7:
                    m = int(rng.choice([ch[0] + 24, ch[1] + 24, ch[2] + 24])); t = np.arange(int(0.7 * SR)) / SR
                    sig = np.sin(2 * np.pi * hz(m) * t + 0.4 * np.sin(2 * np.pi * 5 * t)) * np.minimum(1, t / 0.06) * np.minimum(1, (0.7 - t) / 0.15)
                    add(s + int((k * 1.25 + 0.25) * beat * SR), sig * 0.025, rng.uniform(0.3, 0.7))
        if b == 0: continue
        for k in range(4):
            st = s + int(k * beat * SR); t = np.arange(int(0.18 * SR)) / SR
            add(st, np.sin(2 * np.pi * np.cumsum(80 * np.exp(-t * 30) + 50) / SR) * np.exp(-t * 14) * 0.11)
            for h in (0.25, 0.5, 0.75):  # shaker
                l = int(0.04 * SR); sh = np.diff(rng.standard_normal(l), prepend=0) * np.exp(-np.arange(l) / SR * 60) * (0.012 if h == 0.5 else 0.007)
                add(st + int(h * beat * SR), sh, 0.62)
            if k in (1, 3):  # rimshot léger
                l = int(0.05 * SR); rim = np.sin(2 * np.pi * 1700 * np.arange(l) / SR) * np.exp(-np.arange(l) / SR * 90) * 0.02
                add(st, rim, 0.45)
    return _mixdown(L_, R_, fc=6500, delay=0.15, fb=0.18)

FUNK_PROGS = [
    [[60, 64, 67, 71], [62, 65, 69, 72], [64, 67, 71, 74], [62, 65, 69, 72]],  # Cmaj7 Dm7 Em7 Dm7
    [[65, 69, 72, 76], [64, 67, 71, 74], [62, 65, 69, 72], [67, 71, 74, 77]],  # Fmaj7 Em7 Dm7 G7
    [[55, 59, 62, 66], [57, 60, 64, 67], [59, 62, 66, 69], [60, 64, 67, 71]],  # Gmaj7 Am7 Bm7 Cmaj7
]
def make_funk(dur, seed=0):
    """Nu-funk / disco douce, 108 BPM : accords de piano électrique en stabs, basse qui marche, claps et charleston."""
    rng = np.random.default_rng(seed + 13); prog = FUNK_PROGS[seed % len(FUNK_PROGS)]
    beat = 60 / 108; bar = 4 * beat; n = int(dur * SR); L_, R_, add = _bus(n)
    def ep(m, l, vel):
        t = np.arange(int(l * SR)) / SR; f = hz(m)
        s = np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * f * t) * np.exp(-t * 10))
        return s * np.exp(-t * 7) * np.minimum(1, t / 0.004) * vel
    for b in range(int(np.ceil(dur / bar))):
        ch = prog[b % 4]; s = int(b * bar * SR)
        for off in (0.5, 1.75, 2.5, 3.75):  # stabs à contretemps
            for j, m in enumerate(ch):
                add(s + int((off * beat + j * 0.006) * SR), ep(m, 0.4, 0.04), 0.35 + 0.1 * j)
        r = ch[0] - 24; ligne = [(0, r), (0.75, r), (1.5, r + 12), (2, r + 7), (2.75, r + 5), (3.5, r + 4)]
        for off, m in ligne:  # basse qui marche
            t = np.arange(int(0.3 * SR)) / SR
            sig = (np.sin(2 * np.pi * hz(m) * t) + 0.2 * np.sin(4 * np.pi * hz(m) * t)) * np.exp(-t * 6) * np.minimum(1, t / 0.004)
            add(s + int(off * beat * SR), lp1(sig, 900) * 0.13)
        if b % 2 == 1:
            for k in range(4):
                if rng.random() < 0.6:
                    add(s + int((k + 0.25) * beat * SR), ep(int(rng.choice([ch[1] + 12, ch[2] + 12, ch[3] + 12])), 0.5, 0.03), rng.uniform(0.3, 0.7))
        if b == 0: continue
        for k in range(4):
            st = s + int(k * beat * SR); t = np.arange(int(0.18 * SR)) / SR
            add(st, np.sin(2 * np.pi * np.cumsum(85 * np.exp(-t * 30) + 48) / SR) * np.exp(-t * 14) * 0.11)
            if k in (1, 3):
                l = int(0.15 * SR); cl = rng.standard_normal(l) * np.exp(-np.arange(l) / SR * 26) * 0.032
                add(st, lp1(cl, 4200), 0.5)
            for h, v in ((0.5, 0.02), (0.25, 0.006), (0.75, 0.006)):  # charleston (ouvert sur le contretemps)
                l = int((0.09 if h == 0.5 else 0.02) * SR)
                hh = np.diff(rng.standard_normal(l), prepend=0) * np.exp(-np.arange(l) / SR * (35 if h == 0.5 else 150)) * v
                add(st + int(h * beat * SR), hh, 0.68)
    return _mixdown(L_, R_, fc=7000, delay=0.139, fb=0.12)

STYLES = {"pop": make_upbeat, "tropical": make_tropical, "funk": make_funk, "lofi": make}
ROTATION = ["pop", "tropical", "funk", "lofi"]
def style_pour(seed):
    """Seed = <jour de l'année><heure> (ex. 34610 = 12/12 à 10h). Un créneau par demi-journée : deux posts qui se
    suivent n'ont jamais le même style."""
    day, hour = divmod(seed, 100); slot = 0 if hour < 12 else (1 if hour < 15 else 2)
    return ROTATION[(day * 3 + slot) % len(ROTATION)]
def piste(dur, seed=0, style=None):
    style = style or style_pour(seed)
    return STYLES[style](dur, seed), style


# --- Autres registres (Yohann, 11/12/2026 : « change de registre pour voir ? ») ---
def _ks(f, l, vel, bright=0.5, seed=0):
    """Corde pincée (Karplus-Strong) : son de guitare bien plus naturel qu'un sinus."""
    rng = np.random.default_rng(seed); N = int(SR / f); n = int(l * SR)
    buf = rng.uniform(-1, 1, N); buf = lp1(buf, 1500 + 6000 * bright); out = np.empty(n); i = 0
    for k in range(n):
        out[k] = buf[i]; j = (i + 1) % N; buf[i] = 0.996 * 0.5 * (buf[i] + buf[j]); i = j
    return out * np.minimum(1, np.arange(n) / (0.002 * SR)) * vel

ACOU_PROGS = [
    [[52, 59, 64, 67, 71, 76], [48, 55, 60, 64, 67, 72], [43, 50, 55, 59, 62, 67], [50, 57, 62, 66, 69, 74]],  # Em7-like C G D (folk)
    [[48, 55, 60, 64, 67, 72], [43, 50, 55, 59, 62, 67], [45, 52, 57, 60, 64, 69], [41, 48, 53, 57, 60, 65]],  # C G Am F
]
def make_acoustique(dur, seed=0):
    """Folk acoustique, 96 BPM : guitare en arpèges picking (Karplus-Strong), basse au pouce, cajón très doux."""
    rng = np.random.default_rng(seed + 21); prog = ACOU_PROGS[seed % len(ACOU_PROGS)]
    beat = 60 / 96; bar = 4 * beat; n = int(dur * SR); L_, R_, add = _bus(n)
    cache = {}
    def note(m, l, vel, br):
        key = (m, round(br, 1))
        if key not in cache: cache[key] = _ks(hz(m), 1.6, 1.0, br, m)
        return cache[key][: int(l * SR)] * vel
    pick = [0, 3, 2, 4, 1, 3, 2, 5]  # picking en croches
    for b in range(int(np.ceil(dur / bar))):
        ch = prog[b % 4]; s = int(b * bar * SR)
        for k in range(8):
            st = s + int((k * 0.5 * beat + rng.uniform(0, 0.012)) * SR)
            add(st, note(ch[pick[k]], 1.2, 0.09 if k % 2 == 0 else 0.065, 0.5), 0.35 + 0.05 * pick[k])
        for off in (0, 2):  # basse au pouce
            add(s + int(off * beat * SR), note(ch[0], 1.4, 0.13, 0.2), 0.45)
        if b == 0: continue
        for k in range(4):
            st = s + int(k * beat * SR)
            if k in (0, 2):
                t = np.arange(int(0.2 * SR)) / SR
                add(st, np.sin(2 * np.pi * np.cumsum(60 * np.exp(-t * 25) + 70) / SR) * np.exp(-t * 18) * 0.07)
            else:
                l = int(0.12 * SR); sn = rng.standard_normal(l) * np.exp(-np.arange(l) / SR * 35) * 0.02
                add(st, lp1(sn, 2500), 0.5)
    return _mixdown(L_, R_, fc=8000, delay=0.11, fb=0.1, fi_s=0.3)

def make_hiphop(dur, seed=0):
    """Hip-hop « boom-bap » chill, 86 BPM : beat lourd mais feutré, piano électrique jazzy, basse sub, craquement de vinyle."""
    rng = np.random.default_rng(seed + 34); prog = FUNK_PROGS[(seed + 1) % len(FUNK_PROGS)]
    beat = 60 / 86; bar = 4 * beat; n = int(dur * SR); L_, R_, add = _bus(n)
    def ep(m, l, vel):
        t = np.arange(int(l * SR)) / SR; f = hz(m)
        s = np.sin(2 * np.pi * f * t + 0.5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 4)) * (1 + 0.15 * np.sin(2 * np.pi * 4.5 * t))
        return s * np.exp(-t * 1.6) * np.minimum(1, t / 0.01) * vel
    for b in range(int(np.ceil(dur / bar))):
        ch = prog[b % 4]; s = int(b * bar * SR)
        for j, m in enumerate(ch):  # accord tenu, légèrement égrené
            add(s + int(j * 0.03 * SR), ep(m - 12 if j == 0 else m, bar * 0.95, 0.045), 0.35 + 0.1 * j)
        if b % 2 == 1:
            for k in range(3):
                if rng.random() < 0.7: add(s + int((k * 1.33 + 0.5) * beat * SR), ep(ch[rng.integers(1, 4)] + 12, 0.8, 0.03), rng.uniform(0.3, 0.7))
        t = np.arange(int(0.9 * SR)) / SR
        for off in (0, 2.5):  # sub
            add(s + int(off * beat * SR), np.sin(2 * np.pi * hz(ch[0] - 24) * t) * np.exp(-t * 3) * np.minimum(1, t / 0.01) * 0.12)
        if b == 0: continue
        for off in (0, 1.75, 2.5):  # kick boom-bap
            t = np.arange(int(0.3 * SR)) / SR
            add(s + int(off * beat * SR), np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 20) + 45) / SR) * np.exp(-t * 9) * 0.15)
        for off in (1, 3):  # caisse claire feutrée, un peu en retard
            l = int(0.2 * SR); sn = rng.standard_normal(l) * np.exp(-np.arange(l) / SR * 18) * 0.045
            add(s + int((off * beat + 0.015) * SR), lp1(sn, 3200), 0.52)
        for k in range(8):  # charleston swingué
            l = int(0.03 * SR); hh = np.diff(rng.standard_normal(l), prepend=0) * np.exp(-np.arange(l) / SR * 110) * (0.012 if k % 2 == 0 else 0.007)
            add(s + int((k * 0.5 + (0.08 if k % 2 else 0)) * beat * SR), hh, 0.66)
    crack = (rng.random(n) < 0.0004) * rng.uniform(-1, 1, n) * 0.06 + rng.standard_normal(n) * 0.002  # vinyle
    L_ += lp1(crack, 6000); R_ += lp1(crack, 6000)
    return _mixdown(L_, R_, fc=5500, delay=0.17, fb=0.1, fi_s=0.4)

def make_jt(dur, seed=0):
    """Habillage façon JT, 120 BPM : pulsation de croches au synthé, nappe de cordes, timbales douces. Sérieux mais clair (majeur)."""
    rng = np.random.default_rng(seed + 55)
    prog = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]  # D Bm G A
    beat = 60 / 120; bar = 4 * beat; n = int(dur * SR); L_, R_, add = _bus(n)
    def pulse(m, l, vel):
        t = np.arange(int(l * SR)) / SR; f = hz(m)
        s = np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t)
        return lp1(s * np.exp(-t * 14) * np.minimum(1, t / 0.003), 2200) * vel
    def strings(ms, l, vel):
        t = np.arange(int(l * SR)) / SR; s = np.zeros_like(t)
        for m in ms:
            for dt in (-0.12, 0, 0.12):
                ph = 2 * np.pi * hz(m) * (1 + dt / 100) * t; s += (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * (1 + 0.04 * np.sin(2 * np.pi * 5.5 * t))
        return lp1(s * np.minimum(1, t / 0.5) * np.minimum(1, (l - t) / 0.4) * vel / (3 * len(ms)), 3000)
    for b in range(int(np.ceil(dur / bar))):
        ch = prog[b % 4]; s = int(b * bar * SR)
        add(s, strings(ch[1:], bar, 0.05), 0.5)
        for k in range(8):
            add(s + int(k * 0.5 * beat * SR), pulse(ch[0] + 12 + (7 if k in (3, 7) else 0), 0.24, 0.05 if k % 2 == 0 else 0.035), 0.4 if k % 2 else 0.6)
        t = np.arange(int(0.5 * SR)) / SR
        add(s, np.sin(2 * np.pi * hz(ch[0] - 12) * t) * np.exp(-t * 5) * 0.1)
        if b % 4 == 3 or b == 0:  # timbales en fin de phrase
            for k, off in enumerate((3, 3.5)):
                t = np.arange(int(0.6 * SR)) / SR
                add(s + int(off * beat * SR), np.sin(2 * np.pi * np.cumsum(hz(ch[0] - 12 + 5 * k) * (1 + 0.3 * np.exp(-t * 30))) / SR) * np.exp(-t * 5) * 0.12)
        if b == 0: continue
        for k in range(4):
            st = s + int(k * beat * SR); t = np.arange(int(0.18 * SR)) / SR
            add(st, np.sin(2 * np.pi * np.cumsum(80 * np.exp(-t * 30) + 50) / SR) * np.exp(-t * 14) * 0.09)
            l = int(0.025 * SR); hh = np.diff(rng.standard_normal(l), prepend=0) * np.exp(-np.arange(l) / SR * 140) * 0.01
            add(st + int(0.5 * beat * SR), hh, 0.7)
    return _mixdown(L_, R_, fc=7000, delay=0.25, fb=0.15, fi_s=0.3)

STYLES.update({"acoustique": make_acoustique, "hiphop": make_hiphop, "jt": make_jt})

def _reverb(x, mix=0.25):
    """Petite réverbération de pièce (échos multiples atténués et filtrés) pour un son plus naturel."""
    y = x.copy()
    for d, g in ((0.031, 0.5), (0.047, 0.42), (0.071, 0.35), (0.109, 0.27), (0.157, 0.2), (0.223, 0.14), (0.311, 0.09)):
        k = int(d * SR); y[k:] += lp1(x[:-k], 3500) * g * mix
    return y
def make_acoustique_douce(dur, seed=0):
    """Guitare acoustique douce et « humaine », 80 BPM (Yohann, 11/12/2026 : la 1re version était trop robotique,
    avec des basses répétées trop fortes) : chaque note est jouée différemment (attaque, brillance, nuance, léger
    décalage), le motif varie d'une mesure à l'autre, basse discrète et sombre, pas de percussion, réverbération de pièce."""
    rng = np.random.default_rng(seed + 77); prog = ACOU_PROGS[seed % len(ACOU_PROGS)]
    beat = 60 / 80; bar = 4 * beat; n = int(dur * SR); L_, R_, add = _bus(n)
    motifs = [[1, 3, 2, 4, 3, 5, 4, 3], [1, 2, 3, 4, 5, 4, 3, 2], [2, 4, 3, 5, 2, 4, 3, 5], [1, 3, 4, 5, 4, 3, 2, 3]]
    nb = int(np.ceil(dur / bar))
    for b in range(nb):
        ch = prog[b % 4]; s = int(b * bar * SR); mot = motifs[rng.integers(len(motifs))]
        houle = 0.8 + 0.2 * np.sin(b / 2.0)  # nuance qui respire sur plusieurs mesures
        for k in range(8):
            if k > 0 and rng.random() < 0.12: continue  # quelques silences : moins mécanique
            st = s + int((k * 0.5 * beat + rng.normal(0, 0.012)) * SR)
            vel = (0.055 if k % 2 == 0 else 0.042) * houle * rng.uniform(0.8, 1.1)
            add(st, _ks(hz(ch[mot[k]]), 1.8, vel, rng.uniform(0.25, 0.45), int(rng.integers(1 << 30))), 0.3 + 0.08 * mot[k])
        # basse : une seule note par mesure, douce et sombre (plus de « grosses notes » répétées)
        add(s + int(rng.normal(0, 0.01) * SR), _ks(hz(ch[0]), 2.5, 0.05 * houle, 0.12, int(rng.integers(1 << 30))), 0.45)
        if b % 4 == 3 and b < nb - 1:  # petit rasgueado doux en fin de phrase
            for j, m in enumerate(ch):
                add(s + int((3.5 * beat + j * 0.022) * SR), _ks(hz(m), 1.5, 0.03, 0.3, int(rng.integers(1 << 30))), 0.35 + 0.06 * j)
    L_ = _reverb(L_); R_ = _reverb(np.roll(R_, int(0.007 * SR)))
    out = np.stack([lp1(L_, 6000), lp1(R_, 6000)], axis=1)
    pk = np.max(np.abs(out)); out = np.tanh(out / pk * 1.6) / np.tanh(1.6)  # compression douce : aucune note ne dépasse
    fi, fo = int(0.8 * SR), int(2.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return out / np.max(np.abs(out)) * 0.55
STYLES["acoustique"] = make_acoustique_douce

def make_tv(dur, seed=0):
    """Ambiance de plateau d'info télé (Yohann, 12/12/2026 : « mets-moi plutôt un son d'ambiance TV »), 116 BPM :
    nappe de cordes feutrée, pulsation douce de croches (style chaîne info), tic-tac léger, basse discrète,
    notes de cloche espacées. Majeur et sus, sans percussion forte ni coup de timbale."""
    rng = np.random.default_rng(seed + 91)
    progs = [[[50, 57, 62, 64], [47, 54, 59, 62], [43, 50, 55, 57], [45, 52, 57, 59]],   # D(add9) Bm G(sus) A(sus)
             [[48, 55, 60, 62], [45, 52, 57, 60], [41, 48, 53, 55], [43, 50, 55, 57]]]   # C Am F G
    prog = progs[seed % 2]
    beat = 60 / 116; bar = 4 * beat; n = int(dur * SR); L_, R_, add = _bus(n)
    def pad(ms, l, vel):
        t = np.arange(int(l * SR)) / SR; s = np.zeros_like(t)
        for m in ms:
            for dt in (-0.15, 0.0, 0.15):
                ph = 2 * np.pi * hz(m) * (1 + dt / 100) * t; s += np.sin(ph) + 0.25 * np.sin(2 * ph)
        return lp1(s * np.minimum(1, t / 0.6) * np.minimum(1, (l - t) / 0.6) * vel / (3 * len(ms)), 2200)
    def pulse(m, l, vel):
        t = np.arange(int(l * SR)) / SR; f = hz(m)
        s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t + 0.3)
        return lp1(s * np.exp(-t * 18) * np.minimum(1, t / 0.004), 1800) * vel
    def bell(m, l, vel):
        t = np.arange(int(l * SR)) / SR; f = hz(m)
        return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 6)) * np.exp(-t * 2.2) * np.minimum(1, t / 0.003) * vel
    nb = int(np.ceil(dur / bar))
    for b in range(nb):
        ch = prog[b % 4]; s = int(b * bar * SR)
        add(s, pad(ch[1:], bar + 0.3, 0.05), 0.5)
        for k in range(8):  # pulsation de croches, accent léger sur les temps
            m = ch[1] + 12 if k % 4 != 3 else ch[2] + 12
            add(s + int(k * 0.5 * beat * SR), pulse(m, 0.25, (0.034 if k % 2 == 0 else 0.024) * rng.uniform(0.9, 1.05)), 0.4 if k % 2 else 0.6)
        t = np.arange(int(bar * SR)) / SR
        add(s, np.sin(2 * np.pi * hz(ch[0] - 12) * t) * np.minimum(1, t / 0.05) * np.exp(-t * 0.8) * 0.05)  # basse tenue discrète
        if b % 2 == 1:  # cloche « info » espacée
            add(s + int(2 * beat * SR), bell(ch[3] + 24, 1.6, 0.018), rng.uniform(0.35, 0.65))
        if b == 0: continue
        for k in range(16):  # tic-tac de rédaction, très léger
            l = int(0.012 * SR); tk = np.diff(rng.standard_normal(l), prepend=0) * np.exp(-np.arange(l) / SR * 300)
            add(s + int(k * 0.25 * beat * SR), tk * (0.009 if k % 4 == 0 else 0.004), 0.7)
        t = np.arange(int(0.16 * SR)) / SR
        for k in (0, 2):  # pied très feutré
            add(s + int(k * beat * SR), np.sin(2 * np.pi * np.cumsum(60 * np.exp(-t * 30) + 52) / SR) * np.exp(-t * 16) * 0.06)
    L_ = _reverb(L_, 0.3); R_ = _reverb(np.roll(R_, int(0.009 * SR)), 0.3)
    out = np.stack([lp1(L_, 6500), lp1(R_, 6500)], axis=1)
    pk = np.max(np.abs(out)); out = np.tanh(out / pk * 1.4) / np.tanh(1.4)
    fi, fo = int(0.6 * SR), int(2.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return out / np.max(np.abs(out)) * 0.55
STYLES["tv"] = make_tv

# Choix de Yohann (12/12/2026) : l'ambiance TV devient la musique de toutes les vidéos (la rotation est suspendue).
ROTATION = ["tv"]
