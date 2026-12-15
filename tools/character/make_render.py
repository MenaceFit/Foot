"""High-quality player 'render' (cutout) from a video frame, like the studio renders of the reference.

Usage: python make_render.py VIDEO TIME X0,Y0,X1,Y1 OUT.png [--height 1800]
  TIME in seconds; X0..Y1 = crop box in source pixels (a little wider than the player).
Pipeline:
  1. best-focus frame within +-0.15 s of TIME (Laplacian variance)
  2. Real-ESRGAN x4 (RRDBNet, official weights, BSD-3) on the crop, 30 % plain upscale mixed back +
     fine grain so skin and hair keep a natural texture
  3. BiRefNet (rembg 'birefnet-general') alpha matte
  4. foreground colour estimation (pymatting) -> no pale or green fringe from the old background
  5. alpha clean-up (kill haze, 1 px choke, light feather), crop to bbox, resize to --height
Weights are downloaded once to ~/.cache/foot/models and ~/.rembg.
"""
import argparse, os, sys, urllib.request
import cv2, numpy as np, torch
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from sr_rrdb import load as load_rrdb

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("time", type=float); ap.add_argument("box"); ap.add_argument("out")
ap.add_argument("--height", type=int, default=1500)
ap.add_argument("--detail", type=float, default=0.3, help="share of the plain upscale mixed back (texture)")
ap.add_argument("--grain", type=float, default=2.5, help="fine film grain (0-255 scale) against the painted look")
a = ap.parse_args()
x0, y0, x1, y1 = map(int, a.box.split(","))

# 1. sharpest frame near TIME
cap = cv2.VideoCapture(a.video)
cap.set(cv2.CAP_PROP_POS_MSEC, max(0, a.time - 0.15) * 1000)
best = None
while cap.get(cv2.CAP_PROP_POS_MSEC) / 1000 <= a.time + 0.15:
    ok, f = cap.read()
    if not ok:
        break
    c = f[y0:y1, x0:x1]
    s = cv2.Laplacian(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
    if best is None or s > best[0]:
        best = (s, c)
crop = best[1]

# 2. super-resolution x4
wpath = os.path.expanduser("~/.cache/foot/models/RealESRGAN_x4.pth")
if not os.path.exists(wpath):
    os.makedirs(os.path.dirname(wpath), exist_ok=True)
    urllib.request.urlretrieve("https://huggingface.co/ai-forever/Real-ESRGAN/resolve/main/RealESRGAN_x4.pth", wpath)
torch.set_num_threads(os.cpu_count())
net = load_rrdb(wpath)
x = torch.from_numpy(crop[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255
with torch.inference_mode():
    y = net(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()
sr = y * 255  # RGB, 4x
plain = cv2.resize(crop[..., ::-1], (sr.shape[1], sr.shape[0]), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
sr = sr * (1 - a.detail) + plain * a.detail
sr = sr + np.random.default_rng(0).normal(0, a.grain, sr.shape[:2])[..., None]
sr = np.clip(sr, 0, 255).round().astype(np.uint8)

# 3. BiRefNet matte
from rembg import new_session, remove
mask = remove(Image.fromarray(sr), session=new_session("birefnet-general"), only_mask=True)
al = np.asarray(mask).astype(np.float32) / 255

# 5a. alpha clean-up before colour estimation
al = np.clip((al - 0.04) / 0.92, 0, 1)
al = cv2.erode(al, np.ones((3, 3), np.uint8))
al = cv2.GaussianBlur(al, (0, 0), 0.8)

# 4. foreground colours free of the old background
from pymatting import estimate_foreground_ml
fg = estimate_foreground_ml(sr.astype(np.float64) / 255, al.astype(np.float64))
rgba = np.dstack([np.clip(fg, 0, 1), al])
img = Image.fromarray((rgba * 255).round().astype(np.uint8), "RGBA")
img = img.crop(img.getbbox())
img = img.resize((round(img.width * a.height / img.height), a.height), Image.LANCZOS)
img.save(a.out)
print(a.out, img.size, "sharpness", round(best[0]))
