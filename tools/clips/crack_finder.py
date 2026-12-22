"""Find the loudest cracks (sharp sound onsets) in a chiro/osteo clip bank.

Usage: python crack_finder.py BANK_DIR [--top 5] [--min-gap 3]
Reads BANK_DIR/index.json (from bank_index.py), decodes each video's audio and scores
short broadband transients against the local background (a crack is a click: high energy
in 2-8 kHz over ~20 ms, far above the second around it). Writes BANK_DIR/cracks.json
[{id, source, t, score}] sorted by score, and BANK_DIR/cracks.jpg: the 60 best moments
(frame 0.25 s before the crack) to pick hooks by eye.
"""
import json, os, subprocess, sys

import cv2
import numpy as np

SR = 16000
HOP = 160  # 10 ms


def audio(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR),
                        "-af", "highpass=f=2000", "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)


def cracks(a, top, min_gap):
    if len(a) < SR:
        return []
    n = len(a) // HOP
    e = np.sqrt((a[: n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-6
    db = 20 * np.log10(e)
    k = 100  # 1 s background window
    pad = np.pad(db, k, mode="edge")
    bg = np.array([np.median(pad[i: i + 2 * k]) for i in range(0, n, 5)]).repeat(5)[:n]
    score = db - bg  # dB above the surrounding second
    out = []
    for i in np.argsort(-score):
        if score[i] < 18 or len(out) >= top:
            break
        if i < 100 or i > n - 100:
            continue
        if all(abs(i - j) * HOP / SR >= min_gap for j, _ in out):
            out.append((i, float(score[i] + 0.3 * (db[i] - db.max()))))
    return [(i * HOP / SR, s) for i, s in out]


def drawn(path, ts):
    """True for whiteboard/explainer frames (mostly white paper): their pen strokes sound like cracks."""
    cap = cv2.VideoCapture(path)
    keep = []
    for t in ts:
        cap.set(cv2.CAP_PROP_POS_MSEC, max(0, t - 0.25) * 1000)
        ok, f = cap.read()
        keep.append(not ok or (f > 215).all(axis=2).mean() > 0.45)
    return keep


def main(bank, top=5, min_gap=3.0):
    rows = json.load(open(os.path.join(bank, "index.json")))
    found = []
    for r in rows:
        sub = r.get("source") or ""
        p = os.path.join(bank, "vid", sub, r["id"] + ".mp4")
        cs = cracks(audio(p), top, min_gap)
        for (t, s), bad in zip(cs, drawn(p, [t for t, _ in cs])):
            if bad:
                continue
            found.append({"id": r["id"], "source": sub, "t": round(t, 2), "score": round(s, 1)})
    found.sort(key=lambda x: -x["score"])
    json.dump(found, open(os.path.join(bank, "cracks.json"), "w"), indent=1)
    ims = []
    for x in found[:60]:
        cap = cv2.VideoCapture(os.path.join(bank, "vid", x["source"], x["id"] + ".mp4"))
        cap.set(cv2.CAP_PROP_POS_MSEC, max(0, x["t"] - 0.25) * 1000)
        ok, f = cap.read()
        f = cv2.resize(f, (320, int(320 * f.shape[0] / f.shape[1]))) if ok else np.zeros((180, 320, 3), np.uint8)
        f = cv2.resize(f, (320, 180)) if f.shape[0] < f.shape[1] else cv2.resize(f, (180, 320))
        f = f if f.shape[1] == 320 else np.hstack([f, np.zeros((320, 140, 3), np.uint8)])
        f = f if f.shape[0] == 320 else np.vstack([f, np.zeros((140, 320, 3), np.uint8)])
        cv2.putText(f, f"{len(ims)} {x['source']} {x['t']:.1f}", (4, 312), 0, 0.5, (0, 255, 255), 1)
        ims.append(f)
    while ims and len(ims) % 10:
        ims.append(np.zeros_like(ims[0]))
    if ims:
        cv2.imwrite(os.path.join(bank, "cracks.jpg"), np.vstack([np.hstack(ims[i: i + 10]) for i in range(0, len(ims), 10)]))
    print(len(found), "cracks found")


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[a.index("--top") + 1]) if "--top" in a else 5,
         float(a[a.index("--min-gap") + 1]) if "--min-gap" in a else 3.0)
