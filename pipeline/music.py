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
