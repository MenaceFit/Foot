"""Shorten every pause of a voice-over to keep the pace tight (and cut the head silence).

Usage: python tighten_voice.py IN.wav OUT.wav [--min 0.25] [--keep 0.15] [--db -42]
Pauses longer than --min seconds (below --db) are cut down to --keep seconds; the silence before
the first word is removed entirely, so the voice starts at 0.00 s.
"""
import re, subprocess, sys

import numpy as np
import soundfile as sf


def main():
    src, dst = sys.argv[1], sys.argv[2]
    args = sys.argv[3:]
    opt = lambda k, d: float(args[args.index(k) + 1]) if k in args else d
    mn, keep, db = opt("--min", 0.25), opt("--keep", 0.15), opt("--db", -42)
    a, sr = sf.read(src)
    log = subprocess.run(["ffmpeg", "-i", src, "-af", f"silencedetect=n={db}dB:d={mn}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    head = re.search(r"silence_start: 0(\.0+)?\b", log)
    lead = 0.0
    log0 = subprocess.run(["ffmpeg", "-i", src, "-af", f"silencedetect=n={db}dB:d=0.02", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    m = re.search(r"silence_start: 0(?:\.0+)?\s.*?silence_end: ([\d.]+)", log0, re.S)
    if m:
        lead = max(0.0, float(m.group(1)) - 0.02)
    out, pos, saved = [], int(lead * sr), lead
    for s, e in zip(starts, ends):
        if s < lead + 0.01:
            continue
        cut0, cut1 = int((s + keep / 2) * sr), int((e - keep / 2) * sr)
        if cut1 <= cut0:
            continue
        out.append(a[pos:cut0])
        pos = cut1
        saved += (cut1 - cut0) / sr
    out.append(a[pos:])
    y = np.concatenate(out)
    sf.write(dst, y, sr)
    print(f"{len(a) / sr:.2f} s -> {len(y) / sr:.2f} s ({saved:.2f} s of silence removed, head {lead:.2f} s)")


if __name__ == "__main__":
    main()
