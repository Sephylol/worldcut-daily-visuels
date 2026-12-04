"""Piste de fond originale et douce (ambient / lo-fi), 100 % synthétisée, libre de droits.
Pensée pour rester en arrière-plan pendant la lecture : pas de batterie, attaques lentes, aigus filtrés.
Usage: python3 music.py out.wav duree_s [seed]"""
import sys, wave, numpy as np
SR = 44100
PROGS = [
    [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]],  # Am7 Fmaj7 Cmaj7 G7
    [[50, 53, 57, 60], [55, 59, 62, 65], [48, 52, 55, 59], [45, 48, 52, 55]],  # Dm7 G7 Cmaj7 Am7
    [[52, 55, 59, 62], [48, 52, 55, 59], [53, 57, 60, 64], [55, 59, 62, 66]],  # Em7 Cmaj7 Fmaj7 G
]
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):  # one-pole, vectorisé par blocs ci-dessous si besoin
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y
def lp(x, fc):
    from scipy.signal import lfilter  # dispo ? sinon fallback
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], x)
def smooth(x, fc):
    try: return lp(lp(x, fc), fc)
    except Exception: return lowpass(lowpass(x, fc), fc)
def make(dur, seed=0):
    rng = np.random.default_rng(seed)
    prog = PROGS[seed % len(PROGS)]
    bar = 60 / 72 * 4; n = int(dur * SR); L_ = np.zeros(n); R_ = np.zeros(n)
    nb = int(np.ceil(dur / bar)) + 1
    for b in range(nb):
        ch = prog[b % 4]; s = int(b * bar * SR); L = int(bar * 1.5 * SR)  # recouvrement = legato
        if s >= n: break
        L = min(L, n - s); t = np.arange(L) / SR
        e = np.minimum(1, t / 1.2) * np.minimum(1, np.maximum(0, (bar * 1.5 - t) / 1.0))
        pad = np.zeros(L)
        for m in ch:
            f = hz(m)
            pad += np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.004 * t + 1) + 0.15 * np.sin(2 * np.pi * 2 * f * t)
        pad = pad / len(ch) * e * 0.12
        bass = np.sin(2 * np.pi * hz(ch[0] - 12) * t) * e * 0.10
        L_[s:s + L] += pad + bass; R_[s:s + L] += pad * 0.95 + bass
        # notes de piano doux, rares
        for k in rng.choice(8, size=3, replace=False):
            st = s + int(k * bar / 8 * SR); l = int(1.6 * SR)
            if st + l > n: continue
            tt = np.arange(l) / SR; m = ch[rng.integers(0, 4)] + 12
            p = (np.sin(2 * np.pi * hz(m) * tt) + 0.3 * np.sin(4 * np.pi * hz(m) * tt)) * np.exp(-tt * 2.2) * np.minimum(1, tt / 0.02) * 0.05
            pan = rng.uniform(0.3, 0.7)
            L_[st:st + l] += p * (1 - pan) * 2; R_[st:st + l] += p * pan * 2
    out = np.stack([smooth(L_, 2200), smooth(R_, 2200)], axis=1)
    # légère réverb (échos amortis)
    for d, g in [(0.11, 0.25), (0.23, 0.15), (0.37, 0.08)]:
        k = int(d * SR); out[k:] += out[:-k] * g
    fi, fo = int(1.5 * SR), int(2.5 * SR)
    out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    out /= np.max(np.abs(out)) / 0.35   # niveau volontairement bas
    return out
if __name__ == "__main__":
    a = make(float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())
