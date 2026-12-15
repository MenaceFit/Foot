"""Builds the mascot: suit body cutout + logo circle as the head + the reference's drop shadow.

Usage: python make_mascot.py body_cut.png logo_circle.png OUT_DIR
       [--head CX,CY,R]   head centre and radius in body_cut pixels (default fits body_200 @1024x1536)
       [--bust Y]         also write the bust versions, cut straight at body_cut row Y
Reference proportions: head diameter ~0.5 x shoulder width, the circle sitting on the shirt collar;
bust cut ~0.3 x shoulder width under the folded arms.
Writes:
  mascot.png          clean cutout (transparent)
  mascot_shadow.png   with the dark offset shadow used in the reference (ready to drop on a gradient)
  mascot_glow_red.png same + red/orange emphasis glow (the 'warning' variant of the reference)
  mascot_bust*.png    the same three, cut under the arms (with --bust)
"""
import sys, os, argparse
import numpy as np
from PIL import Image, ImageFilter, ImageChops

ap = argparse.ArgumentParser()
ap.add_argument("body"); ap.add_argument("logo"); ap.add_argument("out")
ap.add_argument("--head", default="536,196,226")
ap.add_argument("--bust", type=float, default=None)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
cx, cy, r = map(float, a.head.split(","))

body = Image.open(a.body).convert("RGBA")
bw, bh = body.size
# clean faint alpha haze left by the matting
al = np.asarray(body.getchannel("A")).astype(np.float32)
al = np.clip((al - 12) / (255 - 12), 0, 1) * 255
body.putalpha(Image.fromarray(al.astype(np.uint8)))

top_pad = int(max(0, r - cy) + 40)
side = 60
W, H = bw + 2 * side, bh + top_pad + 40
canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
canvas.alpha_composite(body, (side, top_pad))

# head: remove the real head first (everything above the collar line inside the circle area)
hx, hy = cx + side, cy + top_pad
mask = Image.new("L", (W, H), 0)
from PIL import ImageDraw
d = ImageDraw.Draw(mask)
d.ellipse([hx - r * 1.02, hy - r * 1.15, hx + r * 1.02, hy + r * 0.92], fill=255)
# and everything above the circle's centre in the head column (hair taller than the circle)
d.rectangle([hx - r * 1.05, 0, hx + r * 1.05, hy], fill=255)
canvas_a = ImageChops.subtract(canvas.getchannel("A"), mask)
canvas.putalpha(canvas_a)

logo = Image.open(a.logo).convert("RGBA").resize((int(2 * r), int(2 * r)), Image.LANCZOS)
# soft dark shadow under the head (reference: logo casts a shadow on the shoulders, offset right/down)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sh_a = Image.new("L", (W, H), 0)
sh_a.paste(logo.getchannel("A"), (int(hx - r + 10), int(hy - r + 14)))
sh_a = sh_a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55))
sh.putalpha(sh_a)
canvas.alpha_composite(sh)
canvas.alpha_composite(logo, (int(hx - r), int(hy - r)))

full = canvas
bbox = canvas.getbbox()
canvas = canvas.crop((max(0, bbox[0] - 40), max(0, bbox[1] - 40), min(W, bbox[2] + 50), min(H, bbox[3] + 50)))
canvas.save(os.path.join(a.out, "mascot.png"))
bust = None
if a.bust:
    cut = full.crop((0, 0, W, int(a.bust + top_pad)))
    bb = cut.getbbox()
    bust = cut.crop((max(0, bb[0] - 40), max(0, bb[1] - 40), min(W, bb[2] + 50), cut.height))
    bust.save(os.path.join(a.out, "mascot_bust.png"))


def with_shadow(img, dx=16, dy=20, blur=9, opacity=0.62, pad=60):
    w, h = img.size
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a_ = Image.new("L", out.size, 0)
    a_.paste(img.getchannel("A"), (pad + dx, pad + dy))
    a_ = a_.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * opacity))
    shadow = Image.new("RGBA", out.size, (10, 10, 25, 0))
    shadow.putalpha(a_)
    out.alpha_composite(shadow)
    out.alpha_composite(img, (pad, pad))
    return out


def with_glow(img, color=(255, 70, 20), blur=28, strength=1.6, pad=90):
    w, h = img.size
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    a_ = Image.new("L", out.size, 0)
    a_.paste(img.getchannel("A"), (pad, pad))
    g = a_.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(blur))
    g = g.point(lambda v: min(255, int(v * strength)))
    glow = Image.new("RGBA", out.size, color + (0,))
    glow.putalpha(g)
    out.alpha_composite(glow)
    out.alpha_composite(img, (pad, pad))
    return out


for name, img in (("mascot", canvas), ("mascot_bust", bust)):
    if img is None:
        continue
    ws = with_shadow(img)
    ws.save(os.path.join(a.out, name + "_shadow.png"))
    with_glow(ws).save(os.path.join(a.out, name + "_glow_red.png"))
print("mascot", canvas.size, "bust", bust.size if bust else None, "->", a.out)
