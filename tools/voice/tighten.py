"""Cuts the silences between words (the 'no breath' rhythm of the reference: ~5.3 words/s,
no pause longer than ~60 ms) and remaps the word timings.
Usage: python tighten.py voice.(mp3|wav) words.json out.wav [max_gap=0.06]
Writes out.wav (48 kHz mono) and out.words.json.
"""
import sys, json, subprocess
import numpy as np
import scipy.io.wavfile as wf

src, words_path, out = sys.argv[1:4]
max_gap = float(sys.argv[4]) if len(sys.argv) > 4 else 0.06
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32)
words = json.load(open(words_path))
if isinstance(words, dict):
    words = words["words"]

pad = 0.03
pieces, new_words, cursor = [], [], 0.0
for i, w in enumerate(words):
    s = max(0.0, w["s"] - (pad if i == 0 else 0))
    e = w["e"]
    nxt = words[i + 1]["s"] if i + 1 < len(words) else e + 0.25
    gap = nxt - e
    keep = min(gap, max_gap) if i + 1 < len(words) else min(gap, 0.25)
    seg_end = e + keep
    if i == 0:
        seg_start = s
    else:
        seg_start = w["s"]
    seg = a[int(seg_start * SR):int(seg_end * SR)]
    # 4 ms fades at each splice to avoid clicks
    f = min(len(seg) // 2, int(0.004 * SR))
    if f > 0:
        seg = seg.copy()
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
    new_words.append({"w": w["w"], "s": round(cursor + (w["s"] - seg_start), 3),
                      "e": round(cursor + (e - seg_start), 3)})
    pieces.append(seg)
    cursor += len(seg) / SR

y = np.concatenate(pieces)
wf.write(out, SR, np.clip(y, -32768, 32767).astype(np.int16))
json.dump(new_words, open(out.rsplit(".", 1)[0] + ".words.json", "w"), ensure_ascii=False, indent=0)
print(f"{len(a) / SR:.2f}s -> {len(y) / SR:.2f}s, {len(new_words)} words")
