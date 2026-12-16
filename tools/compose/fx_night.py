"""Original graphics for 'night out' stories, all drawn in code (no third-party image).

NightBG      dark city-at-night background: navy gradient + drifting bokeh lights + vignette
Strobe       police light bar: red / blue glows alternating on the frame edges (+ short flashes)
Silhouettes  N neon pictograms of people popping in one after the other on an arc
make_badge18 '-18' warning badge (red disc, white ring), written to a PNG
VersusCard   two-sided debate card ('JEUNESSE' vs 'PAS SÉRIEUX'), the side being argued lights up
Sunrise      warm orange cast that rises from the bottom (sun coming up)
"""
from __future__ import annotations
import math, os
from dataclasses import dataclass, field
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine import W, H, ROOT, hex2rgb, paste, clamp01, ease_out_back, ease_out_cubic, load_rgba

FONT_BLACK = os.path.join(ROOT, "assets", "fonts", "Montserrat-Black.ttf")


class NightBG:
    """Night city look: deep navy-to-violet gradient, soft bokeh discs drifting slowly up."""

    def __init__(self, dur, seed=3, top="#060A1E", bottom="#1A0F3A", lights=("#FFC861", "#4FA8FF", "#FF5FA2"),
                 n=38, speed=40.0):
        rng = np.random.default_rng(seed)
        self.dur, self.speed = dur, speed
        hh = H + int(speed * dur) + 300
        y = np.linspace(0, 1, hh, dtype=np.float32)[:, None, None]
        img = hex2rgb(top) * (1 - y) + hex2rgb(bottom) * y
        img = np.repeat(img, W, axis=1).astype(np.float32)
        bok = np.zeros((hh, W, 3), np.float32)
        for _ in range(n):
            r = rng.uniform(25, 110)
            cx, cy = rng.uniform(-50, W + 50), rng.uniform(0, hh)
            col = hex2rgb(lights[rng.integers(len(lights))]) * rng.uniform(0.25, 0.6)
            cv2.circle(bok, (int(cx), int(cy)), int(r), col.tolist(), -1, cv2.LINE_AA)
        bok = cv2.GaussianBlur(bok, (0, 0), 9)
        self.tex = np.clip(img + bok, 0, 1)
        cy, cx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((cx - W / 2) / W) ** 2 + ((cy - H * 0.45) / H) ** 2)
        self.vign = (0.55 + 0.45 * np.clip(1 - r * 1.3, 0, 1))[..., None]

    def frame(self, u):
        off = int(self.speed * self.dur * (1 - u))
        return (self.tex[off:off + H] * self.vign).astype(np.float32)


@lru_cache(maxsize=2)
def _edge_masks():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    left = np.exp(-(xx / (W * 0.22)) ** 2) * (0.6 + 0.4 * np.exp(-((yy - H * 0.3) / (H * 0.5)) ** 2))
    right = left[:, ::-1]
    top = np.exp(-(yy / (H * 0.10)) ** 2)
    return left[..., None], right[..., None], top[..., None]


@dataclass
class Strobe:
    """Police lights: left red / right blue swapping at `hz`, double-blink pattern, + top glow."""
    start: float
    end: float
    hz: float = 3.2
    strength: float = 0.75

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        tl = t - self.start
        fade = min(clamp01(tl / 0.06), clamp01((self.end - t) / 0.15))
        ph = (tl * self.hz) % 1.0
        on = 1.0 if (ph % 0.5) < 0.16 or 0.24 < (ph % 0.5) < 0.38 else 0.25   # double blink
        red_side = ph < 0.5
        L, R, T = _edge_masks()
        red, blue = hex2rgb("#FF1E2D"), hex2rgb("#1E5BFF")
        a = self.strength * fade * on
        cl, cr = (red, blue) if red_side else (blue, red)
        canvas[:] = np.clip(canvas + L * cl * a + R * cr * a * 0.5 + T * cl * a * 0.4, 0, 1)


def make_silhouette(path, color="#FF4FB8", h=420):
    """Neon pictogram of a person with long hair and a dress (generic, nobody in particular)."""
    S = 4
    w = int(h * 0.5)
    m = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(m)
    sx = lambda v: v * w * S
    sy = lambda v: v * h * S
    d.ellipse([sx(0.30), sy(0.03), sx(0.70), sy(0.23)], fill=255)                    # head
    d.polygon([(sx(0.27), sy(0.12)), (sx(0.73), sy(0.12)), (sx(0.80), sy(0.36)), (sx(0.20), sy(0.36))],
              fill=255)                                                                   # long hair
    d.rounded_rectangle([sx(0.36), sy(0.24), sx(0.64), sy(0.30)], radius=sx(0.05), fill=255)  # neck
    d.polygon([(sx(0.30), sy(0.30)), (sx(0.70), sy(0.30)), (sx(0.92), sy(0.80)), (sx(0.08), sy(0.80))],
              fill=255)                                                                   # dress
    d.rectangle([sx(0.36), sy(0.80), sx(0.44), sy(0.98)], fill=255)                     # legs
    d.rectangle([sx(0.56), sy(0.80), sx(0.64), sy(0.98)], fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    pad = 40
    big = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
    big.paste(m, (pad, pad))
    glow = big.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14))
    c = tuple(int(v * 255) for v in hex2rgb(color))
    out = Image.new("RGBA", big.size, c + (0,))
    out.putalpha(glow.point(lambda v: int(v * 0.9)))
    body = Image.new("RGBA", big.size, (0, 0, 0, 0))
    grad = Image.linear_gradient("L").resize(big.size)
    fill = Image.composite(Image.new("RGBA", big.size, (255, 214, 240, 255)), Image.new("RGBA", big.size, c + (255,)),
                           grad.point(lambda v: 255 - v))
    body.paste(fill, (0, 0), big)
    out.alpha_composite(body)
    out.save(path)
    return path


@dataclass
class Silhouettes:
    """`n` pictograms popping in one by one (stagger), placed on an arc around the frame centre."""
    path: str
    start: float
    end: float
    n: int = 12
    stagger: float = 0.07
    cx: float = W / 2
    cy: float = H * 0.52
    rx: float = W * 0.44
    ry: float = H * 0.25
    height: float = H * 0.11
    a0: float = 200.0
    a1: float = 340.0
    alt: str = ""          # second image for every other one (e.g. mirrored), for variety

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        imgs = [load_rgba(self.path), load_rgba(self.alt or self.path)]
        base = self.height / imgs[0].shape[0]
        out = clamp01((self.end - t) / 0.12)
        for i in range(self.n):
            img = imgs[i % 2]
            tl = t - self.start - i * self.stagger
            if tl <= 0:
                continue
            # two rows: outer arc for even, slightly inner for odd -> fuller crowd
            ang = math.radians(self.a0 + (self.a1 - self.a0) * i / max(1, self.n - 1))
            k = 1.0 if i % 2 == 0 else 0.78
            x = self.cx + self.rx * k * math.cos(ang)
            y = self.cy + self.ry * k * math.sin(ang) * -1
            s = base * (0.2 + 0.8 * ease_out_back(clamp01(tl / 0.22), 2.2)) * (1 + 0.04 * math.sin(t * 6 + i))
            paste(canvas, img, x, y, s * out, 1.0, 4 * math.sin(t * 3 + i))


def make_badge18(path, size=520):
    S = 4
    n = size * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, n - 1, n - 1], fill=(255, 255, 255, 255))
    b = int(n * 0.06)
    d.ellipse([b, b, n - b, n - b], fill=(226, 22, 38, 255))
    f = ImageFont.truetype(FONT_BLACK, int(n * 0.40))
    d.text((n / 2, n / 2 + n * 0.02), "-18", font=f, fill=(255, 255, 255, 255), anchor="mm")
    im = im.resize((size, size), Image.LANCZOS)
    im.save(path)
    return path


def _label(text, size, color=(255, 255, 255, 255)):
    f = ImageFont.truetype(FONT_BLACK, size)
    l, t_, r, b = f.getbbox(text)
    im = Image.new("RGBA", (r - l + 20, b - t_ + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 - t_), text, font=f, fill=color)
    return np.asarray(im).astype(np.float32) / 255


@dataclass
class VersusCard:
    """Debate card: two panels (left green / right red) with a VS disc. `hl` = list of (t0, t1, side)
    where side 0 lights the left panel, 1 the right one, -1 both."""
    start: float
    end: float
    left: str = "JEUNESSE"
    right: str = "PAS SÉRIEUX"
    y: float = H * 0.40
    hl: list = field(default_factory=list)

    def __post_init__(self):
        self.l_img = _label(self.left, 64)
        self.r_img = _label(self.right, 64)
        self.vs = _label("VS", 70)

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        tl = t - self.start
        k_in = ease_out_cubic(clamp01(tl / 0.35))
        k_out = clamp01((self.end - t) / 0.15)
        side = -1
        for a, b, s in self.hl:
            if a <= t < b:
                side = s
        pw, ph, gap = int(W * 0.46), int(H * 0.16), int(W * 0.02)
        y0 = int(self.y - ph / 2)
        for i, (col, lab) in enumerate((("#2ED15A", self.l_img), ("#FF2E3B", self.r_img))):
            lit = side in (-1, i)
            off = (1 - k_in) * W * 0.6 * (-1 if i == 0 else 1)
            x0 = int((W / 2 - gap / 2 - pw if i == 0 else W / 2 + gap / 2) + off)
            x0c, x1c = max(0, x0), min(W, x0 + pw)
            if x1c <= x0c:
                continue
            c = hex2rgb(col) * (1.0 if lit else 0.35)
            a = 0.92 * k_out
            roi = canvas[y0:y0 + ph, x0c:x1c]
            roi[:] = roi * (1 - a) + c * a
            if lit and side != -1:          # pulsing white border on the side being argued
                p = 0.6 + 0.4 * math.sin(tl * 10)
                cv2.rectangle(canvas, (x0c, y0), (x1c - 1, y0 + ph - 1), (p, p, p), 8)
            s = min(1.0, (pw - W * 0.12) / lab.shape[1])
            lx = x0 + pw / 2 + (-1 if i == 0 else 1) * W * 0.035   # clear of the VS disc
            if lit and side != -1:
                s *= 1 + 0.05 * math.sin(tl * 8)
            paste(canvas, lab, lx, self.y, s, k_out * (1 if lit else 0.6))
        # VS disc
        r = int(W * 0.07 * ease_out_back(clamp01((tl - 0.2) / 0.3), 2.0))
        if r > 2:
            cv2.circle(canvas, (W // 2, int(self.y)), r + 8, (1, 1, 1), -1, cv2.LINE_AA)
            cv2.circle(canvas, (W // 2, int(self.y)), r, (0.06, 0.08, 0.2), -1, cv2.LINE_AA)
            paste(canvas, self.vs, W / 2, self.y, r / (W * 0.07) * 0.75, k_out)


@dataclass
class Sunrise:
    """Warm sunrise cast rising from the bottom of the frame."""
    start: float
    end: float
    strength: float = 0.55

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        k = ease_out_cubic(clamp01((t - self.start) / 0.6)) * clamp01((self.end - t) / 0.15)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        horizon = 1.15 - 0.55 * k
        g = np.clip((yy - (horizon - 0.6)) / 0.6, 0, 1) * k * self.strength
        col = hex2rgb("#FF8A2A") * (1 - yy) + hex2rgb("#FFD26A") * yy
        canvas[:] = np.clip(canvas * (1 - g * 0.5) + col * g, 0, 1)


@dataclass
class EmojiCrowd:
    """Like Silhouettes, but each item is an animated emoji (PNG sequence), cycling through `patterns`."""
    patterns: list
    start: float
    end: float
    n: int = 12
    stagger: float = 0.06
    cx: float = W / 2
    cy: float = H * 0.52
    rx: float = W * 0.44
    ry: float = H * 0.25
    size: float = W * 0.17
    a0: float = 200.0
    a1: float = 340.0
    fps: float = 30.0

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        from engine import load_seq
        seqs = [load_seq(p) for p in self.patterns]
        out = clamp01((self.end - t) / 0.12)
        for i in range(self.n):
            tl = t - self.start - i * self.stagger
            if tl <= 0:
                continue
            files = seqs[i % len(seqs)]
            img = load_rgba(files[int((tl * self.fps) + i * 5) % len(files)])
            ang = math.radians(self.a0 + (self.a1 - self.a0) * i / max(1, self.n - 1))
            k = 1.0 if i % 2 == 0 else 0.8
            x = self.cx + self.rx * k * math.cos(ang)
            y = self.cy - self.ry * k * math.sin(ang)
            s = self.size / img.shape[1] * (0.2 + 0.8 * ease_out_back(clamp01(tl / 0.22), 2.2))
            paste(canvas, img, x, y, s * out, 1.0, 6 * math.sin(t * 3 + i))


def make_card(path, label_png, top="#45F06E", bottom="#0FA33A", side="#0A6B26", w=470, h=300, depth=26, icon=None):
    """Extruded 3D plate (rounded card, glossy face, white rim, side block below/right, soft shadow) with a
    label (an image, or a text drawn white and extruded) fitted on the face, optional emoji icon on top."""
    S = 2
    pad = 110
    sc = hex2rgb(side) * 255
    W_, H_ = (w + depth + 2 * pad) * S, (h + depth + 2 * pad) * S
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    r = 46 * S
    x0, y0 = pad * S, pad * S
    # drop shadow
    sh = Image.new("L", (W_, H_), 0)
    ImageDraw.Draw(sh).rounded_rectangle([x0 + depth * S, y0 + (depth + 18) * S, x0 + (w + depth) * S,
                                          y0 + (h + depth + 18) * S], r, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(18 * S))
    im.paste(Image.new("RGBA", (W_, H_), (5, 10, 40, 255)), (0, 0), sh)
    # extrusion: stacked plates, darker as they go back
    sc = hex2rgb(side) * 255
    for k in range(depth, 0, -1):
        f = 0.75 + 0.25 * (1 - k / depth)
        col = tuple(int(v * f) for v in sc) + (255,)
        ImageDraw.Draw(im).rounded_rectangle([x0 + k * S, y0 + k * S, x0 + (w + k) * S, y0 + (h + k) * S], r, fill=col)
    # face: vertical gradient + white rim + top gloss
    face = Image.new("RGBA", (w * S, h * S))
    g = np.linspace(0, 1, h * S, dtype=np.float32)[:, None, None]
    grad = (hex2rgb(top) * (1 - g) + hex2rgb(bottom) * g) * 255
    face = Image.fromarray(np.repeat(grad, w * S, 1).astype(np.uint8)).convert("RGBA")
    m = Image.new("L", face.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * S - 1, h * S - 1], r, fill=255)
    gloss = Image.new("L", face.size, 0)
    ImageDraw.Draw(gloss).rounded_rectangle([14 * S, 10 * S, w * S - 14 * S, h * S * 0.45], r * 0.8, fill=70)
    gloss = gloss.filter(ImageFilter.GaussianBlur(6 * S))
    face = Image.composite(Image.new("RGBA", face.size, (255, 255, 255, 255)), face, gloss)
    im.paste(face, (x0, y0), m)
    ImageDraw.Draw(im).rounded_rectangle([x0, y0, x0 + w * S - 1, y0 + h * S - 1], r, outline=(255, 255, 255, 255),
                                         width=7 * S)
    # label: an image, or white text extruded in the side colour
    if label_png.endswith(".png"):
        lab = Image.open(label_png).convert("RGBA")
    else:
        f = ImageFont.truetype(FONT_BLACK, 120 * S)
        l_, t_, r_, b_ = f.getbbox(label_png)
        e = 12 * S
        lab = Image.new("RGBA", (r_ - l_ + 40 * S + e, b_ - t_ + 40 * S + e), (0, 0, 0, 0))
        d = ImageDraw.Draw(lab)
        dk = tuple(int(v * 0.6) for v in sc) + (255,)
        for k in range(e, 0, -S):
            d.text((20 * S - l_ + k * 0.4, 20 * S - t_ + k), label_png, font=f, fill=dk, stroke_width=5 * S,
                   stroke_fill=dk)
        d.text((20 * S - l_, 20 * S - t_), label_png, font=f, fill=(255, 255, 255, 255), stroke_width=5 * S,
               stroke_fill=dk)
    lab = lab.crop(lab.getbbox())
    s = min((w * 0.86 * S) / lab.width, (h * 0.62 * S) / lab.height)
    lab = lab.resize((int(lab.width * s), int(lab.height * s)), Image.LANCZOS)
    ly = y0 + (h * S - lab.height) / 2 + (h * S * 0.12 if icon else 0)
    im.alpha_composite(lab, (int(x0 + (w * S - lab.width) / 2), int(ly)))
    if icon:  # emoji sticker on the top of the card
        ic = Image.open(icon).convert("RGBA")
        ic = ic.crop(ic.getbbox())
        q = (h * 0.42 * S) / ic.height
        ic = ic.resize((int(ic.width * q), int(ic.height * q)), Image.LANCZOS)
        im.alpha_composite(ic, (int(x0 + (w * S - ic.width) / 2), int(y0 - ic.height * 0.38)))
    im = im.resize((W_ // S, H_ // S), Image.LANCZOS)
    im.save(path)
    return path


@dataclass
class DebateCards:
    """Two extruded cards side by side over the mascot. They fly in tilted; `hl` = [(t0, t1, side)] lights a
    side (0 left, 1 right, -1 both): the lit card grows, bobs and glows, the other one shrinks and greys."""
    left: str
    right: str
    start: float
    end: float
    y: float = H * 0.22
    hl: list = field(default_factory=list)
    vs: str = ""          # PNG sequence pattern for the 'VS' between the cards

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        from engine import load_seq
        tl = t - self.start
        out = clamp01((self.end - t) / 0.12)
        side = -1
        for a, b, s in self.hl:
            if a <= t < b:
                side = s
        for i, path in enumerate((self.left, self.right)):
            img = load_rgba(path)
            k = ease_out_back(clamp01((tl - 0.08 * i) / 0.35), 1.8)
            lit = side in (-1, i)
            base = (W * 0.60) / img.shape[1]
            s = base * (1.06 if lit and side != -1 else (0.90 if not lit else 1.0))
            s *= 0.3 + 0.7 * k
            bob = 10 * math.sin(tl * 6 + i) if lit else 0
            x = W * (0.255 if i == 0 else 0.755) + (1 - k) * W * 0.5 * (-1 if i == 0 else 1)
            rot = (6 if i == 0 else -6) + (1 - k) * (20 if i == 0 else -20)
            src = img
            if not lit:
                src = img.copy()
                gr = src[..., :3].mean(2, keepdims=True)
                src[..., :3] = (gr * 0.7 + src[..., :3] * 0.3) * 0.65
            elif side != -1:          # glow behind the lit card
                gl = img.copy()
                gl[..., :3] = 1.0
                gl[..., 3] = cv2.GaussianBlur(gl[..., 3], (0, 0), 22) * (0.55 + 0.25 * math.sin(tl * 9))
                paste(canvas, gl, x, self.y + bob, s * 1.06 * out, 1.0, rot)
            paste(canvas, src, x, self.y + bob, s * out, 1.0, rot)
        if self.vs:
            files = load_seq(self.vs)
            f = load_rgba(files[min(int(tl * 30), len(files) - 1)])
            from engine import opaque_width
            paste(canvas, f, W / 2, self.y + H * 0.005, (W * 0.13) / opaque_width(files[-1]) * out)


class FitStill:
    """Wide picture shown whole: blurred, darkened copy of itself fills the 9:16 frame behind; the sharp
    picture sits at y with a white rim and slowly zooms from z0 to z1 (1 = full width)."""

    def __init__(self, path, z0=1.0, z1=1.12, y=H * 0.47, blur=30, dim=0.45):
        from engine import cover
        img = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0
        self.bg = cv2.GaussianBlur(cover(img, 1.0), (0, 0), blur) * (1 - dim)
        sw = W / img.shape[1]
        self.fg = cv2.resize(img, (int(img.shape[1] * sw * 1.4), int(img.shape[0] * sw * 1.4)),
                             interpolation=cv2.INTER_AREA)
        self.z0, self.z1, self.y = z0, z1, y

    def frame(self, u):
        out = self.bg.copy()
        z = (self.z0 + (self.z1 - self.z0) * ease_out_cubic(u)) / 1.4
        fh, fw = self.fg.shape[:2]
        nw, nh = int(fw * z), int(fh * z)
        im = cv2.resize(self.fg, (nw, nh), interpolation=cv2.INTER_AREA)
        x0, y0 = (W - nw) // 2, int(self.y - nh / 2)
        # crop what falls outside the frame
        sx0, sy0 = max(0, -x0), max(0, -y0)
        dx0, dy0 = max(0, x0), max(0, y0)
        w_, h_ = min(nw - sx0, W - dx0), min(nh - sy0, H - dy0)
        # soft shadow + white rim
        cv2.rectangle(out, (dx0 - 6, dy0 - 6), (dx0 + w_ + 5, dy0 + h_ + 5), (1, 1, 1), -1)
        out[dy0:dy0 + h_, dx0:dx0 + w_] = im[sy0:sy0 + h_, sx0:sx0 + w_]
        return out
