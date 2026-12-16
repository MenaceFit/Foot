"""Cuts a shot from a 16:9 source, reframes it for 9:16 and upscales it with Real-ESRGAN
general-x4v3 (compact SRVGG net, fast enough on CPU for a few seconds of footage).

Usage: python sr_clip.py SRC OUT.mp4 START END CX MODE [--grade] [--fast] [--speed S] [--delogo x:y:w:h ...]
  --speed 0.6 = slow motion (a 50 fps source keeps ~30 real frames per second)
  --delogo    = broadcaster logo / score boxes blurred out, in source pixels
  CX   = horizontal centre of the crop, 0..1 of the source width
  MODE = full  -> 9:16 crop, 1080x1920
         cine  -> 4:5 crop, 1080x1350 on black bars (the "cinema" look of the hook)
         wide  -> 16:9 kept, 1080x608 on a blurred copy of itself
Weights: ~/.cache/foot/models/realesr-general-x4v3.pth
"""
import os, subprocess, sys
import cv2, numpy as np, torch, torch.nn as nn

FPS = 30


class SRVGG(nn.Module):
    def __init__(self, nf=64, nc=32, up=4):
        super().__init__()
        body = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nc):
            body += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        body += [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]
        self.body = nn.ModuleList(body)
        self.ps = nn.PixelShuffle(up)
        self.up = up

    def forward(self, x):
        out = x
        for m in self.body:
            out = m(out)
        return self.ps(out) + nn.functional.interpolate(x, scale_factor=self.up, mode="nearest")


def load():
    net = SRVGG()
    sd = torch.load(os.path.expanduser("~/.cache/foot/models/realesr-general-x4v3.pth"), map_location="cpu")
    net.load_state_dict(sd.get("params", sd), strict=True)
    return net.eval()


def grade(img):
    """Cinematic grade: a little contrast, slightly cool shadows, soft vignette."""
    f = img.astype(np.float32) / 255
    f = np.clip((f - 0.5) * 1.08 + 0.5, 0, 1)
    f[..., 0] = np.clip(f[..., 0] * 1.03 + 0.01, 0, 1)  # BGR: a touch more blue
    h, w = f.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    d = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    f *= (1 - 0.22 * np.clip(d - 0.35, 0, 1))[..., None]
    return (f * 255).astype(np.uint8)


def main():
    src, out, t0, t1, cx, mode = sys.argv[1:7]
    t0, t1, cx = float(t0), float(t1), float(cx)
    do_grade = "--grade" in sys.argv
    torch.set_num_threads(os.cpu_count())
    net = load()
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", src], capture_output=True, text=True).stdout.split(",")
    sw, sh = int(probe[0]), int(probe[1])
    aspect = {"full": 9 / 16, "cine": 4 / 5, "wide": 16 / 9}[mode]
    ch = sh
    cw = min(sw, int(round(ch * aspect)))
    x0 = int(np.clip(cx * sw - cw / 2, 0, sw - cw))
    tw = 1080
    th = int(round(tw / aspect))
    W, H = 1080, 1920
    # SR input: half the crop size for 'full' (x4 then gives ~1.5x the output, fast on CPU)
    sx = 0.5 if "--fast" in sys.argv else 1.0
    iw, ih = int(cw * sx) // 2 * 2, int(ch * sx) // 2 * 2
    args = sys.argv[7:]
    speed = float(args[args.index("--speed") + 1]) if "--speed" in args else 1.0
    pre = f"setpts=PTS/{speed},"
    for i, a in enumerate(args):
        if a == "--delogo":
            x, y, w, h = args[i + 1].split(":")
            pre += f"delogo=x={x}:y={y}:w={w}:h={h},"
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-vf",
                            f"{pre}fps={FPS},crop={cw}:{ch}:{x0}:0,scale={iw}:{ih}:flags=area", "-f", "rawvideo",
                            "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    wide_dec = None
    if mode == "wide":
        wide_dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-vf",
                                     f"{pre}fps={FPS},scale=-2:{H // 4},crop={W // 4}:{H // 4},gblur=sigma=6,scale={W}:{H}",
                                     "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    while True:
        buf = dec.stdout.read(iw * ih * 3)
        if len(buf) < iw * ih * 3:
            break
        crop = np.frombuffer(buf, np.uint8).reshape(ih, iw, 3)
        with torch.no_grad():
            x = torch.from_numpy(crop[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
            y = net(x).clamp(0, 1)[0].permute(1, 2, 0).numpy()[..., ::-1]
        up = cv2.resize((y * 255).astype(np.uint8), (tw, th), interpolation=cv2.INTER_AREA)
        if do_grade:
            up = grade(up)
        canvas = np.zeros((H, W, 3), np.uint8)
        if wide_dec:
            canvas[:] = (np.frombuffer(wide_dec.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3) * 0.45).astype(np.uint8)
        y0 = (H - th) // 2
        canvas[y0:y0 + th] = up
        ff.stdin.write(canvas.tobytes())
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
