"""Cut a vertical shot from a 9:16 phone video, blur some areas, mirror it, upscale to 1080x1920.

Usage: python flip_cut.py SRC OUT.mp4 START DUR [--crop Y:H] [--cx F] [--blur X:Y:W:H ...] [--speed S]
                          [--noflip] [--sr] [--frame Y:H]
  --crop Y:H   keep rows Y..Y+H (letterboxed parts), then the widest centred 9:16 window
  --cx F       horizontal centre of that window, 0..1 of the source width (landscape sources; default 0.5)
  --blur       gaussian blur on a box, in SOURCE pixels, before the mirror (names on graves)
  --speed S    S < 1 = slow motion (reads DUR*S seconds of source)
  --frame Y:H  "blurred borders" layout: the shot is shown 1080 px wide in rows Y..Y+H (H rows of a 1080p source =
               no enlargement at all), over a blurred and darkened copy of itself that fills the 9:16
  --sr         Real-ESRGAN realesr-general-x4v3 on a half-size input (sharper than lanczos)
"""
import os, subprocess, sys

import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout
    w, h = out.strip().split(",")[:2]
    return int(w), int(h)


def framed(src, out, start, dur, speed, crop, cx, flip, frame):
    """Shot at native size on a blurred copy of itself."""
    sw, sh = probe(src)
    fy, fh = map(int, frame.split(":"))
    cy, ch = map(int, crop.split(":")) if crop else (0, sh)
    cw = int(ch * W / fh) // 2 * 2
    if cw > sw:
        cw, ch = sw // 2 * 2, int(sw * fh / W) // 2 * 2
    x0 = int(min(max(cx * sw - cw / 2, 0), sw - cw))
    size = "" if (cw, ch) == (W, fh) else f",scale={W}:{fh}:flags=lanczos"
    vf = (f"setpts=(PTS-STARTPTS)/{speed},crop={cw}:{ch}:{x0}:{cy}{',hflip' if flip else ''},fps={FPS},split[a][b];"
          f"[b]scale=-2:480,crop=270:480,gblur=sigma=9:steps=3,eq=brightness=-0.10:saturation=1.15,"
          f"scale={W}:{H}:flags=bicubic[bg];[a]null{size},unsharp=5:5:0.45[fg];[bg][fg]overlay=0:{fy},format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", f"{dur * speed + 0.05:.3f}", "-i", src,
                    "-filter_complex", vf, "-an", "-c:v", "libx264", "-crf", "12", "-preset", "medium", out], check=True)


def main():
    src, out, start, dur = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    args = sys.argv[5:]
    opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
    blurs = [args[i + 1] for i, a in enumerate(args) if a == "--blur"]
    speed = float(opt("--speed", 1.0))
    if "--frame" in args:
        return framed(src, out, start, dur, speed, opt("--crop"), float(opt("--cx", 0.5)), "--noflip" not in args,
                      opt("--frame"))
    sw, sh = probe(src)
    vf = [f"setpts=(PTS-STARTPTS)/{speed}"]
    sigma = 14 * max(1.0, sw / 576)  # same look at any source size (14 was tuned on 576 px wide files)
    for i, b in enumerate(blurs):
        x, y, w, h = map(int, b.split(":"))
        vf.append(f"split[m{i}][c{i}];[c{i}]crop={w}:{h}:{x}:{y},gblur=sigma={sigma:.0f}:steps=2[b{i}];"
                  f"[m{i}][b{i}]overlay={x}:{y}")
    cy, ch = (map(int, opt("--crop").split(":"))) if "--crop" in args else (0, sh)
    cw = min(sw, int(ch * 9 / 16) // 2 * 2)
    ch = min(ch, int(cw * 16 / 9) // 2 * 2)
    x0 = int(min(max(float(opt("--cx", 0.5)) * sw - cw / 2, 0), sw - cw))
    vf.append(f"crop={cw}:{ch}:{x0}:{cy}")
    if "--noflip" not in args:
        vf.append("hflip")
    vf.append(f"fps={FPS}")
    sr = "--sr" in args
    iw, ih = (cw // 2 // 2 * 2, ch // 2 // 2 * 2) if sr else (W, H)
    vf.append(f"scale={iw}:{ih}:flags={'area' if sr else 'lanczos'}")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-t", f"{dur * speed + 0.05:.3f}", "-i", src,
                            "-vf", ",".join(vf), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                            "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    net = None
    if sr:
        import torch
        sys.path.insert(0, os.path.dirname(__file__))
        from sr_clip import load
        net = load()
    while True:
        buf = dec.stdout.read(iw * ih * 3)
        if len(buf) < iw * ih * 3:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(ih, iw, 3)
        if net is not None:
            with torch.no_grad():
                x = torch.from_numpy(fr[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
                y = net(x).clamp(0, 1)[0].permute(1, 2, 0).numpy()[..., ::-1]
            fr = cv2.resize((y * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_AREA)
        else:
            blur = cv2.GaussianBlur(fr, (0, 0), 1.2)
            fr = cv2.addWeighted(fr, 1.6, blur, -0.6, 0)
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    enc.stdin.close()
    enc.wait()


if __name__ == "__main__":
    main()
