"""Génère une piste musicale originale (libre de droits, 100 % synthétisée) style 'news bed'.
Usage: python3 music.py out.wav duree_s [seed]"""
import sys, wave, numpy as np
SR = 44100
def note(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, a, r):
    e = np.ones(n); a = min(a, n); r = min(r, n - a)
    e[:a] = np.linspace(0, 1, a); e[n - r:] = np.linspace(1, 0, r); return e
def make(dur, seed=0):
    rng = np.random.default_rng(seed)
    bpm = 104; beat = 60 / bpm; n = int(dur * SR); out = np.zeros((n, 2))
    t_all = np.arange(n) / SR
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    if seed % 2: prog = [[57, 60, 64], [55, 59, 62], [53, 57, 60], [52, 55, 59]]
    bar = 4 * beat; nb = int(np.ceil(dur / bar))
    for b in range(nb):
        ch = prog[b % 4]; s = int(b * bar * SR); L = min(int(bar * SR), n - s)
        if L <= 0: break
        t = np.arange(L) / SR
        pad = sum(np.sin(2 * np.pi * note(m) * t) + 0.3 * np.sin(2 * np.pi * note(m) * 2.003 * t) for m in ch) / 3
        pad *= env(L, int(0.3 * SR), int(0.4 * SR)) * 0.16
        bass = np.sign(np.sin(2 * np.pi * note(ch[0] - 24) * t)) * 0.05
        bass *= (0.6 + 0.4 * np.cos(2 * np.pi * t / beat))  # pompe
        out[s:s + L, 0] += pad + bass; out[s:s + L, 1] += pad * 0.9 + bass
        # arpège
        for k in range(8):
            st = s + int(k * beat / 2 * SR); l = int(0.18 * SR)
            if st + l > n: break
            tt = np.arange(l) / SR; m = ch[[0, 1, 2, 1][k % 4]] + 12
            a = np.sin(2 * np.pi * note(m) * tt) * np.exp(-tt * 14) * 0.07
            out[st:st + l, 0] += a * (0.6 if k % 2 else 1); out[st:st + l, 1] += a * (1 if k % 2 else 0.6)
    nbeats = int(dur / beat)
    for k in range(nbeats):
        st = int(k * beat * SR)
        l = int(0.25 * SR)
        if st + l > n: break
        tt = np.arange(l) / SR
        if k >= 4:  # kick après l'intro
            f = 110 * np.exp(-tt * 30) + 45
            kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * 0.32
            out[st:st + l] += kick[:, None]
        hl = int(0.05 * SR); off = st + int(beat / 2 * SR)
        if off + hl < n:
            hh = rng.standard_normal(hl) * np.exp(-np.arange(hl) / SR * 80) * 0.035
            hh = np.diff(hh, prepend=0)
            out[off:off + hl] += hh[:, None]
    fade = int(2 * SR); out[-fade:] *= np.linspace(1, 0, fade)[:, None]; out[:int(0.5 * SR)] *= np.linspace(0, 1, int(0.5 * SR))[:, None]
    out /= np.max(np.abs(out)) / 0.85
    return out
if __name__ == "__main__":
    a = make(float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype("<i2").tobytes())
