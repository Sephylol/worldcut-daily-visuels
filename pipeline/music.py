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
