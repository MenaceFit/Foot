"""Royalty-free placeholder music bed in the reference's tempo (~125 BPM, phrases of 8 bars).
Upbeat pop/trap feel: kick, clap on 2 & 4, 16th hats, 808 bass, plucked chords (Am F C G).
Usage: python make_beat.py out.wav [bars=8] [bpm=125]
"""
import sys
import numpy as np
import scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt

SR = 48000
out = sys.argv[1]
bars = int(sys.argv[2]) if len(sys.argv) > 2 else 8
bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 125
beat = 60 / bpm
n = int(SR * beat * 4 * bars)
L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(3)


def add(sig, t, pan=0.0, gain=1.0):
    s = int(t * SR)
    e = min(n, s + len(sig))
    if s >= n:
        return
    L[s:e] += sig[:e - s] * gain * (1 - max(0, pan))
    R[s:e] += sig[:e - s] * gain * (1 + min(0, pan))


def kick():
    t = np.arange(int(SR * 0.35)) / SR
    f = 50 + 110 * np.exp(-t * 30)
    return np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9))


def clap():
    m = int(SR * 0.25)
    x = rng.standard_normal(m)
    e = np.zeros(m)
    for d in (0, 0.008, 0.016):
        s = int(d * SR)
        e[s:] += np.exp(-np.arange(m - s) / SR * 28)
    x = sosfilt(butter(2, [900, 6000], btype="band", fs=SR, output="sos"), x * e)
    return x / np.max(np.abs(x))


def hat(open_=False):
    m = int(SR * (0.18 if open_ else 0.04))
    x = rng.standard_normal(m) * np.exp(-np.arange(m) / SR * (18 if open_ else 90))
    return sosfilt(butter(2, 8000, btype="high", fs=SR, output="sos"), x)


def bass(freq, dur):
    t = np.arange(int(SR * dur)) / SR
    x = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)
    env = np.minimum(1, t / 0.005) * np.exp(-t * 1.6)
    return np.tanh(1.6 * x * env)


def pluck(freqs, dur=0.28):
    t = np.arange(int(SR * dur)) / SR
    x = sum(2 * (t * f % 1) - 1 for f in freqs) / len(freqs)
    x = sosfilt(butter(2, 2400, fs=SR, output="sos"), x)
    return x * np.exp(-t * 9) * np.minimum(1, t / 0.003)


chords = [(220.0, [440, 523.25, 659.25]), (174.61, [349.23, 440, 523.25]),
          (130.81, [523.25, 659.25, 783.99]), (196.0, [392, 493.88, 587.33])]
K, C, Hh = kick(), clap(), hat()
for b in range(bars):
    t0 = b * 4 * beat
    root, triad = chords[b % 4]
    for k in (0, 1.5, 2, 3.5 if b % 2 else 3.0):
        add(K, t0 + k * beat, gain=0.9)
    for k in (1, 3):
        add(C, t0 + k * beat, gain=0.45)
    for s in range(16):
        add(Hh, t0 + s * beat / 4, pan=0.3 if s % 2 else -0.3, gain=0.18 if s % 2 else 0.28)
    if b % 2 == 1:
        add(hat(True), t0 + 3.5 * beat, gain=0.2)
    add(bass(root / 2, beat * 1.5), t0, gain=0.55)
    add(bass(root / 2, beat * 1.0), t0 + 2 * beat, gain=0.5)
    add(bass(root / 2 * 1.5, beat * 0.5), t0 + 3.5 * beat, gain=0.4)
    for k in (0.5, 1.5, 2.5, 3.0, 3.5):
        add(pluck(triad), t0 + k * beat, pan=-0.2 if k % 1 else 0.2, gain=0.22)

mixd = np.stack([L, R], 1)
mixd = mixd / np.max(np.abs(mixd)) * 0.89
wf.write(out, SR, (mixd * 32767).astype(np.int16))
print(f"{n / SR:.2f}s bed at {bpm} BPM -> {out}")
