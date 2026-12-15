"""Football clip bank: downloads player videos from several sources, cuts them into shots of
max 3 s (scene detection + split), reframes to 9:16, and assembles a montage per player.

Sources (one line per entry in the list file, '#' = comment):
    player | url-or-path
    Kylian Mbappé | https://www.youtube.com/watch?v=...
    Kylian Mbappé | https://www.tiktok.com/@.../video/...
    Kylian Mbappé | ~/Downloads/mbappe_clips.mp4
or search mode (YouTube, through yt-dlp):  player | ytsearch3:Kylian Mbappé 4K clips for edits
Optional third field: seconds to skip at the start / end of the source (intro logo, end card):
    PSG | ~/Videos/psg_clips.mp4 | head=9 tail=8

Usage:
    python build_bank.py players.txt OUT_DIR [--max-shot 2.5] [--min-shot 0.7] [--per-source 25]
Output:
    OUT_DIR/<player>/<player>_<src>_<nnn>.mp4   1080x1920 30 fps H.264, no audio, <= max-shot
    OUT_DIR/<player>/_montage.mp4               every shot of the player back to back (hard cuts)
    OUT_DIR/<player>/_sheet.jpg                 contact sheet
    OUT_DIR/_ALL_montage.mp4                    every player, shots interleaved
    OUT_DIR/index.json                          source, timestamps, motion score of each shot
Needs ffmpeg, yt-dlp, python: numpy, opencv-python-headless.
Only use footage you are allowed to use (your own, licensed, or clips offered for edits).
"""
import argparse, json, os, re, subprocess, sys, unicodedata, urllib.request
import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
# YuNet face detector (MIT licence, OpenCV model zoo): close-ups are framed on the face
YUNET_URL = "https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx"
YUNET = os.path.expanduser("~/.cache/foot/yunet.onnx")


def face_detector():
    try:
        if not os.path.exists(YUNET):
            os.makedirs(os.path.dirname(YUNET), exist_ok=True)
            urllib.request.urlretrieve(YUNET_URL, YUNET)
        return cv2.FaceDetectorYN.create(YUNET, "", (640, 360), 0.75)
    except Exception as e:  # no network / old OpenCV: motion-only framing
        print("  (no face detector:", e, ")", file=sys.stderr)
        return None


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def download(src, dest_dir):
    """Returns a list of local video paths for a URL, a ytsearchN: query or a local file."""
    if os.path.exists(os.path.expanduser(src)):
        return [os.path.expanduser(src)]
    os.makedirs(dest_dir, exist_ok=True)
    tmpl = os.path.join(dest_dir, "%(extractor)s_%(id)s.%(ext)s")
    cmd = ["yt-dlp", "-f", "bv*[height<=1080][ext=mp4]/bv*[height<=1080]/b[height<=1080]/b",
           "--no-playlist" if not src.startswith("ytsearch") else "--yes-playlist",
           "--restrict-filenames", "-o", tmpl, "--print", "after_move:filepath", src]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("  ! download failed:", src, r.stderr.strip().splitlines()[-1:] or "", file=sys.stderr)
    return [p for p in r.stdout.strip().splitlines() if os.path.exists(p)]


def analyse(path, faces_det=None):
    """Per sampled frame (~15 per second): histogram cut score, motion, brightness, horizontal
    motion centre, and every ~0.2 s the largest face (centre x, height), all relative to the frame."""
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(fps / 15))
    prev_h, prev_g = None, None
    rows, faces, i, k = [], [], 0, 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if i % step == 0:
            ok, fr = cap.retrieve()
            if not ok:
                break
            small = cv2.resize(fr, (160, 90))
            hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1], None, [32, 16], [0, 180, 0, 256])
            cv2.normalize(hist, hist)
            g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
            cut = 0.0 if prev_h is None else cv2.compareHist(prev_h, hist, cv2.HISTCMP_BHATTACHARYYA)
            if prev_g is None:
                motion, cx = 0.0, 0.5
            else:
                d = np.abs(g - prev_g)
                motion = float(d.mean())
                col = d.sum(0)
                cx = float((col * np.arange(len(col))).sum() / (col.sum() + 1e-6) / len(col))
            rows.append((i / fps, cut, motion, float(g.mean()), cx))
            prev_h, prev_g = hist, g
            if faces_det is not None and k % 3 == 0:
                n, f = faces_det.detect(cv2.resize(fr, (640, 360)))
                if f is not None and len(f):
                    x, y, fw, fh = max(f[:, :4].tolist(), key=lambda b: b[3])
                    faces.append((i / fps, (x + fw / 2) / 640, fh / 360))
            k += 1
        i += 1
    cap.release()
    return fps, rows, faces


def shots(rows, dur, max_shot, min_shot, faces=(), cut_thr=0.45, skip_head=3.0, skip_tail=4.0):
    times = [r[0] for r in rows]
    cuts = [0.0] + [r[0] for r in rows if r[1] > cut_thr] + [dur]
    out = []
    for a, b in zip(cuts, cuts[1:]):
        a, b = max(a + 0.1, skip_head), min(b - 0.1, dur - skip_tail)
        while b - a >= min_shot:
            e = min(b, a + max_shot)
            seg = [r for r in rows if a <= r[0] < e]
            if seg:
                motion = float(np.mean([r[2] for r in seg]))
                light = float(np.mean([r[3] for r in seg]))
                cx = float(np.median([r[4] for r in seg]))
                fs = [f for f in faces if a <= f[0] < e and f[2] > 0.07]
                framing = "motion"
                if len(fs) >= max(1, len(seg) // 9):  # a face is visible most of the shot: frame on it
                    cx, framing = float(np.median([f[1] for f in fs])), "face"
                if light > 25 and motion > 1.0:  # skip black frames and static title cards
                    out.append({"t0": round(a, 2), "t1": round(e, 2), "motion": round(motion, 2),
                                "cx": round(cx, 3), "framing": framing})
            a = e
    return out


def export(src, shot, dst):
    """9:16 crop centred on the motion (players and ball), scaled to 1080x1920."""
    cap = cv2.VideoCapture(src)
    w, h = cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    cap.release()
    if w / h > W / H:  # landscape -> crop width
        cw = h * W / H
        x = min(max(0, shot["cx"] * w - cw / 2), w - cw)
        vf = f"crop={int(cw)}:{int(h)}:{int(x)}:0,scale={W}:{H}:flags=lanczos"
        if H / h > 1.5:  # 720p sources are blown up ~2.7x: give back some crispness
            vf += ",unsharp=5:5:0.6:5:5:0"
    else:
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
    tmp = dst + ".part.mp4"  # written aside then renamed: an interrupted run never leaves a broken clip
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(shot["t0"]), "-i", src,
                    "-t", str(round(shot["t1"] - shot["t0"], 2)), "-vf", vf + f",fps={FPS},setsar=1",
                    "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                    tmp], check=True)
    os.replace(tmp, dst)


def concat(files, dst):
    if not files:
        return
    lst = dst + ".txt"
    with open(lst, "w") as f:
        for p in files:
            f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", dst], check=True)
    os.remove(lst)


def sheet(files, dst, cols=6):
    thumbs = []
    for p in files[:36]:
        cap = cv2.VideoCapture(p)
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(cap.get(cv2.CAP_PROP_FRAME_COUNT) // 2))
        ok, fr = cap.read()
        cap.release()
        if ok:
            t = cv2.resize(fr, (180, 320))
            cv2.putText(t, os.path.basename(p)[-11:-4], (4, 312), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
            thumbs.append(t)
    if not thumbs:
        return
    while len(thumbs) % cols:
        thumbs.append(np.zeros_like(thumbs[0]))
    rows = [np.hstack(thumbs[i:i + cols]) for i in range(0, len(thumbs), cols)]
    cv2.imwrite(dst, np.vstack(rows))


def main():
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser()
    ap.add_argument("list"); ap.add_argument("out")
    ap.add_argument("--max-shot", type=float, default=2.5)
    ap.add_argument("--min-shot", type=float, default=0.7)
    ap.add_argument("--per-source", type=int, default=25,
                    help="best shots kept per source video (0 = every usable shot)")
    a = ap.parse_args()
    entries = []
    for line in open(a.list, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "|" in line:
            parts = [x.strip() for x in line.split("|")]
            opts = dict(o.split("=", 1) for o in (parts[2].split() if len(parts) > 2 else []))
            entries.append((parts[0], parts[1], {k: float(v) for k, v in opts.items()}))
    index, per_player = [], {}
    det = face_detector()
    for player, src, opts in entries:
        ps = slug(player)
        pdir = os.path.join(a.out, ps)
        os.makedirs(pdir, exist_ok=True)
        print(f"[{player}] {src}")
        for path in download(src, os.path.join(a.out, "_raw", ps)):
            fps, rows, faces = analyse(path, det)
            dur = rows[-1][0] if rows else 0
            found = shots(rows, dur, a.max_shot, a.min_shot, faces,
                          skip_head=opts.get("head", 3.0), skip_tail=opts.get("tail", 4.0))
            if a.per_source > 0:
                found = sorted(found, key=lambda s: -s["motion"])[:a.per_source]
            found.sort(key=lambda s: s["t0"])
            tag = slug(os.path.splitext(os.path.basename(path))[0])[-14:]
            for sh in found:
                n = len(per_player.setdefault(ps, []))
                dst = os.path.join(pdir, f"{ps}_{tag}_{n:03d}.mp4")
                if not (os.path.exists(dst) and os.path.getsize(dst) > 0):  # resume an interrupted run
                    export(path, sh, dst)
                per_player[ps].append(dst)
                index.append({"player": player, "file": os.path.relpath(dst, a.out), "source": src,
                              "media": os.path.basename(path), **sh})
            print(f"   {len(found)} shots from {os.path.basename(path)}")
    for ps, files in per_player.items():
        concat(files, os.path.join(a.out, ps, "_montage.mp4"))
        sheet(files, os.path.join(a.out, ps, "_sheet.jpg"))
    # interleave players so the global montage changes player every shot
    mixed, k = [], 0
    while any(k < len(f) for f in per_player.values()):
        mixed += [f[k] for f in per_player.values() if k < len(f)]
        k += 1
    concat(mixed, os.path.join(a.out, "_ALL_montage.mp4"))
    json.dump(index, open(os.path.join(a.out, "index.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{len(index)} shots, {len(per_player)} players -> {a.out}")


if __name__ == "__main__":
    main()
