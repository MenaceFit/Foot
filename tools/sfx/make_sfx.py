"""Synthesises the SFX kit of the 'iPhone' look (royalty-free, made from scratch).

Each sound matches an event measured in the reference videos:
  whoosh      slide / push transitions, stickers flying in
  pop         character / product cutout popping in (scale 0 -> 1.1 -> 1)
  ding        positive statement (green flash), 2-note chime ~880/1050 Hz
  cash        money hand / price, 'ka-ching' bell partials ~1.9 kHz and ~4 kHz
  sparkle     3D keyword reveal, fast staircase of short high blips
  impact      3D keyword / big number punch, sub drop + noise hit
  glitch      pixelation in/out, digital stutter
  riser       before a reveal (rank, price), noise + tone sweeping up
  click       each subtitle word (very low in the mix, optional)
Usage: python make_sfx.py OUT_DIR
"""
import os, sys
import numpy as np
import scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(SR * d)) / SR


def env(n, a, r, curve=4.0):
    """attack seconds, release shape: exponential decay over the rest."""
    e = np.ones(n)
    na = max(1, int(SR * a))
    e[:na] = np.linspace(0, 1, na)
    rest = n - na
    e[na:] = np.exp(-curve * np.linspace(0, 1, rest))
    return e


def bandsweep(x, f0, f1, q=2.0, steps=48):
    """Time-varying band-pass by blocks (cheap and good enough for a whoosh)."""
    out = np.zeros_like(x)
    blocks = np.array_split(np.arange(len(x)), steps)
    for i, idx in enumerate(blocks):
        f = f0 * (f1 / f0) ** (i / (steps - 1))
        lo, hi = max(40, f / q), min(SR / 2 - 100, f * q)
        sos = butter(2, [lo, hi], btype="band", fs=SR, output="sos")
        seg = np.concatenate([x[max(0, idx[0] - 2000):idx[0]], x[idx]])
        y = sosfilt(sos, seg)[-len(idx):]
        out[idx] = y
    return out


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def stereo(x, width=0.0):
    if width == 0:
        return np.stack([x, x], 1)
    d = int(SR * 0.006 * width)
    l = x
    r = np.concatenate([np.zeros(d), x[:-d]]) if d else x
    return np.stack([l, r], 1)


def save(out, name, x):
    x = np.clip(x, -1, 1)
    wf.write(os.path.join(out, name + ".wav"), SR, (x * 32767).astype(np.int16))


def whoosh(d=0.42):
    n = int(SR * d)
    x = rng.standard_normal(n)
    x = bandsweep(x, 300, 5000, q=1.8)
    shape = np.sin(np.linspace(0, np.pi, n)) ** 1.6
    return stereo(norm(x * shape, 0.8), width=1)


def pop(d=0.14):
    tt = t(d)
    f = 900 * np.exp(-tt * 28) + 180
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env(len(tt), 0.002, 1, 9)
    click = rng.standard_normal(len(tt)) * np.exp(-tt * 300) * 0.4
    return stereo(norm(body + click, 0.85))


def bell(freqs, d, decay=5.0, amp=None):
    tt = t(d)
    amp = amp or [1.0] * len(freqs)
    x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-decay * tt * (1 + k * 0.6))
            for k, (f, a) in enumerate(zip(freqs, amp)))
    x *= env(len(tt), 0.003, 1, 0.01)
    return x


def ding():
    a = bell([880, 880 * 2.0, 880 * 3.01], 0.9, decay=4.0, amp=[1, 0.35, 0.12])
    b = bell([1046.5, 1046.5 * 2.0, 1046.5 * 3.01], 0.9, decay=4.0, amp=[1, 0.35, 0.12])
    off = int(SR * 0.09)
    x = np.zeros(len(a) + off)
    x[:len(a)] += a
    x[off:off + len(b)] += b
    return stereo(norm(x, 0.8), width=0.5)


def cash():
    # drawer / lever: two short filtered noise clicks
    n = int(SR * 0.9)
    x = np.zeros(n)
    for start, dur, f in [(0.0, 0.05, 2500), (0.07, 0.06, 1800)]:
        s = int(SR * start)
        m = int(SR * dur)
        c = rng.standard_normal(m) * np.exp(-np.linspace(0, 1, m) * 12)
        c = sosfilt(butter(2, [f / 2, f * 2], btype="band", fs=SR, output="sos"), c)
        x[s:s + m] += c * 0.9
    # the 'ching': inharmonic bell around 1.9 kHz and 4 kHz
    s = int(SR * 0.12)
    b = bell([1900, 2470, 4010, 5230], 0.75, decay=3.2, amp=[1, 0.5, 0.7, 0.3])
    x[s:s + len(b)] += b * 0.8
    return stereo(norm(x, 0.85), width=0.6)


def sparkle(d=0.55):
    n = int(SR * d)
    x = np.zeros(n)
    notes = [2093, 2637, 3136, 3951, 4186, 5274, 6272]
    for i, f in enumerate(notes):
        s = int(SR * i * 0.045)
        b = bell([f, f * 2.01], 0.22, decay=14, amp=[1, 0.3])
        e = min(n, s + len(b))
        x[s:e] += b[:e - s] * (0.9 - i * 0.06)
    shimmer = bandsweep(rng.standard_normal(n), 6000, 11000, q=1.3) * np.exp(-t(d) * 5) * 0.25
    return stereo(norm(x + shimmer, 0.7), width=1)


def impact(d=0.9):
    tt = t(d)
    f = 120 * np.exp(-tt * 6) + 38
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4.5)
    hit = sosfilt(butter(2, 3000, fs=SR, output="sos"), rng.standard_normal(len(tt))) * np.exp(-tt * 40)
    x = np.tanh(2.2 * (sub + 0.6 * hit))
    return stereo(norm(x, 0.9))


def glitch(d=0.35):
    n = int(SR * d)
    x = np.zeros(n)
    pos = 0
    while pos < n:
        m = int(SR * rng.uniform(0.012, 0.04))
        kind = rng.integers(3)
        tt = np.arange(m) / SR
        if kind == 0:
            seg = np.sign(np.sin(2 * np.pi * rng.uniform(200, 1800) * tt)) * 0.5
        elif kind == 1:
            seg = rng.standard_normal(m) * 0.6
        else:
            seg = np.round(np.sin(2 * np.pi * rng.uniform(80, 400) * tt) * 4) / 4 * 0.7
        seg *= rng.uniform(0.3, 1)
        e = min(n, pos + m)
        x[pos:e] = seg[:e - pos]
        pos += m + int(SR * rng.uniform(0, 0.01))
    x = sosfilt(butter(2, [150, 9000], btype="band", fs=SR, output="sos"), x)
    return stereo(norm(x, 0.6), width=1)


def riser(d=0.8):
    n = int(SR * d)
    tt = t(d)
    noise = bandsweep(rng.standard_normal(n), 400, 9000, q=1.6) * (tt / d) ** 2
    f = 220 * (8 ** (tt / d))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / d) ** 2 * 0.35
    x = noise + tone
    x[-int(SR * 0.01):] *= np.linspace(1, 0, int(SR * 0.01))
    return stereo(norm(x, 0.7), width=1)


def click(d=0.03):
    tt = t(d)
    x = np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt * 260) + rng.standard_normal(len(tt)) * np.exp(-tt * 900) * 0.3
    return stereo(norm(x, 0.5))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in [("whoosh", whoosh), ("pop", pop), ("ding", ding), ("cash", cash),
                     ("sparkle", sparkle), ("impact", impact), ("glitch", glitch),
                     ("riser", riser), ("click", click)]:
        save(out, name, fn())
        print("wrote", name)
