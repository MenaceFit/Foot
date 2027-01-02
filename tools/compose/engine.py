"""Frame compositor for the 'iPhone' look (1080x1920, 30 fps).

A video = a list of Scenes (back to back) + global overlays (3D keywords, stickers/emojis,
one-word subtitles, flashes) + an audio mix (voice, music bed, SFX).
Every number below comes from the reference analysis (see docs/DA_REFERENCE.md).
"""
from __future__ import annotations
import glob, json, math, os, subprocess
from dataclasses import dataclass, field
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONT_SUB = os.path.join(ROOT, "assets", "fonts", "Montserrat-ExtraBold.ttf")

# ------------------------------------------------------------------ easing

def clamp01(x):
    return max(0.0, min(1.0, x))


def ease_out_cubic(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_out_back(x, k=1.9):
    x = clamp01(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def ease_in_out(x):
    x = clamp01(x)
    return 3 * x * x - 2 * x * x * x

# ------------------------------------------------------------------ images

def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


@lru_cache(maxsize=64)
def load_rgba(path) -> np.ndarray:
    im = Image.open(path).convert("RGBA")
    return np.asarray(im).astype(np.float32) / 255.0


@lru_cache(maxsize=32)
def with_shadow(path, dx=18, dy=14, blur=10, opacity=0.62, color=(0.02, 0.02, 0.08)) -> np.ndarray:
    """Cutout + dark drop shadow (offset bottom-right) on a canvas padded to keep the centre."""
    img = load_rgba(path)
    h, w = img.shape[:2]
    pad = int(max(dx, dy) + 3 * blur)
    out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32)
    a = np.zeros(out.shape[:2], np.float32)
    a[pad + dy:pad + dy + h, pad + dx:pad + dx + w] = img[..., 3]
    a = cv2.GaussianBlur(a, (0, 0), blur) * opacity
    out[..., :3] = color
    out[..., 3] = a
    src = np.zeros_like(out)
    src[pad:pad + h, pad:pad + w] = img
    sa = src[..., 3:4]
    out_a = sa + out[..., 3:4] * (1 - sa)
    out[..., :3] = (src[..., :3] * sa + out[..., :3] * out[..., 3:4] * (1 - sa)) / np.maximum(out_a, 1e-6)
    out[..., 3:4] = out_a
    return out


@lru_cache(maxsize=64)
def opaque_width(path):
    a = load_rgba(path)[..., 3]
    xs = np.where(a.max(0) > 0.5)[0]
    return float(xs[-1] - xs[0] + 1) if len(xs) else 1.0


def load_seq(pattern):
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(pattern)
    return files


def paste(canvas, rgba, cx, cy, scale=1.0, opacity=1.0, rot=0.0):
    """Alpha-composites rgba (float HxWx4) centred at (cx, cy) on canvas (float HxWx3)."""
    if opacity <= 0.001 or scale <= 0.01:
        return
    h, w = rgba.shape[:2]
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    img = cv2.resize(rgba, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    if rot:
        M = cv2.getRotationMatrix2D((nw / 2, nh / 2), rot, 1.0)
        img = cv2.warpAffine(img, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    x0, y0 = int(round(cx - nw / 2)), int(round(cy - nh / 2))
    x1, y1 = x0 + nw, y0 + nh
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx0 >= cx1 or cy0 >= cy1:
        return
    sub = img[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    a = sub[..., 3:4] * opacity
    roi = canvas[cy0:cy1, cx0:cx1]
    roi[:] = roi * (1 - a) + sub[..., :3] * a


def cover(frame_rgb, zoom=1.0, fx=0.5, fy=0.5):
    """Crop-to-fill a frame into 1080x1920 (focus fx, fy in 0..1), with extra zoom."""
    h, w = frame_rgb.shape[:2]
    s = max(W / w, H / h) * zoom
    nw, nh = int(math.ceil(w * s)), int(math.ceil(h * s))
    img = cv2.resize(frame_rgb, (nw, nh), interpolation=cv2.INTER_LINEAR)
    x0 = int((nw - W) * fx)
    y0 = int((nh - H) * fy)
    return img[y0:y0 + H, x0:x0 + W]


def pixelate(img, block):
    if block <= 1:
        return img
    h, w = img.shape[:2]
    small = cv2.resize(img, (max(1, w // block), max(1, h // block)), interpolation=cv2.INTER_AREA)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)

# ------------------------------------------------------------------ backgrounds

PALETTES = {
    # sampled from the reference frames
    "blue": {"base": "#2360FB", "blobs": ["#3DE3F8", "#5A2CF9", "#47D1FA", "#1C46F8"]},
    "green": {"base": "#8CF520", "blobs": ["#52F873", "#F0DD64", "#90F103", "#69F26F"]},
    # own red for the cold-open intro (not sampled from any reference)
    "red": {"base": "#E8161E", "blobs": ["#FF5A4E", "#7A0010", "#FF8A3D", "#C4001A"]},
}


def gradient(palette, t, seed=0):
    """Animated mesh gradient: 4 soft blobs drifting on slow Lissajous paths (period ~5 s)."""
    p = PALETTES[palette]
    gw, gh = 108, 192
    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    xx /= gw; yy /= gh
    img = np.ones((gh, gw, 3), np.float32) * hex2rgb(p["base"])
    rng = np.random.default_rng(seed)
    w0 = 2 * math.pi / 5.0  # everything repeats every 5 s -> seamless loops
    for i, c in enumerate(p["blobs"]):
        ph = rng.uniform(0, 2 * np.pi, 2)
        m, n = rng.integers(1, 3, 2)
        bx = 0.5 + 0.42 * math.sin(t * w0 * m + ph[0] + i)
        by = 0.5 + 0.40 * math.cos(t * w0 * n + ph[1] + i * 0.7)
        sig = 0.30 + 0.06 * i
        wgt = np.exp(-(((xx - bx) * 1.0) ** 2 + ((yy - by) * (H / W)) ** 2) / (2 * sig * sig))[..., None]
        img = img * (1 - wgt * 0.85) + hex2rgb(c) * wgt * 0.85
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)

# ------------------------------------------------------------------ media sources

class Still:
    """A still image used as B-roll, with Ken Burns zoom."""

    def __init__(self, path, z0=1.0, z1=1.12, fx=0.5, fy=0.5):
        self.img = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0
        self.z0, self.z1, self.fx, self.fy = z0, z1, fx, fy

    def frame(self, u):  # u = 0..1 progress in the scene
        return cover(self.img, self.z0 + (self.z1 - self.z0) * u, self.fx, self.fy)


class Clip:
    """A video file used as B-roll (read sequentially, looped if too short)."""

    def __init__(self, path, start=0.0, speed=1.0, z0=1.0, z1=1.06, fx=0.5, fy=0.5):
        self.path, self.start, self.speed = path, start, speed
        self.z0, self.z1, self.fx, self.fy = z0, z1, fx, fy
        cap = cv2.VideoCapture(path)
        self.src_fps = cap.get(cv2.CAP_PROP_FPS) or 30
        self.n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()
        self.cache = {}

    def _read(self, idx):
        if idx not in self.cache:
            # keep the reader open and read on: reopening + seeking decodes from the keyframe for every frame
            cap, pos = getattr(self, "_cap", None), getattr(self, "_pos", -1)
            if cap is None or not pos <= idx <= pos + 12:
                if cap is not None:
                    cap.release()
                cap, pos = cv2.VideoCapture(self.path), idx
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            while pos < idx and cap.grab():
                pos += 1
            ok, fr = cap.read()
            self._cap, self._pos = cap, idx + 1
            if idx + 1 >= self.n:
                cap.release()
                self._cap = None
            if not ok:
                fr = np.zeros((H, W, 3), np.uint8)
            self.cache = {idx: cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0}
        return self.cache[idx]

    def frame_at(self, t_local, u):
        idx = int((self.start + t_local * self.speed) * self.src_fps) % max(1, self.n)
        return cover(self._read(idx), self.z0 + (self.z1 - self.z0) * u, self.fx, self.fy)

# ------------------------------------------------------------------ scene elements

@dataclass
class Cutout:
    """PNG with alpha (product, player, mascot) and its entrance. Entrances measured on the reference:
    anim: 'grow' (mascot: scale 0.25 -> 1, ease-out, no overshoot, 0.25 s, rides in with the panel),
          'pop_rot' (product/player: scale 0.5 -> 1.05 -> 1 while turning -10 deg -> 0, 0.28 s),
          'pop' (scale 0.3 -> 1.08 -> 1), 'rise' (pop anchored at the bottom),
          'slide_l' / 'slide_r' (flies in from the side with motion blur), 'none'.
    shadow: dark drop shadow offset to the bottom-right, as under every cutout of the reference."""
    path: str
    x: float = W / 2
    y: float = H * 0.42
    height: float = 900  # target height in px
    anim: str = "pop"
    t_in: float = 0.0  # seconds after scene start
    dur: float = 0.22
    float_amp: float = 6.0  # idle floating (px)
    shadow: bool = False
    rot0: float = -10.0  # start angle of 'pop_rot'

    def draw(self, canvas, t_local):
        img = with_shadow(self.path) if self.shadow else load_rgba(self.path)
        k = (t_local - self.t_in) / self.dur
        if k < 0:
            return
        base = self.height / load_rgba(self.path).shape[0]
        x, y, s, op, rot = self.x, self.y, base, 1.0, 0.0
        y += math.sin((t_local - self.t_in) * 2.2) * self.float_amp
        if self.anim == "grow":
            s = base * (0.25 + 0.75 * ease_out_cubic(k))
            op = clamp01(k * 5)
        elif self.anim == "pop_rot":
            s = base * (0.5 + 0.5 * ease_out_back(k, 1.4))
            rot = self.rot0 * (1 - ease_out_cubic(k))
            op = clamp01(k * 5)
        elif self.anim in ("pop", "rise"):
            e = ease_out_back(k)
            s = base * (0.3 + 0.7 * e)
            op = clamp01(k * 4)
            if self.anim == "rise":  # keep the bottom edge in place, grow upwards
                y = self.y + self.height / 2 * (1 - s / base)
        elif self.anim in ("slide_l", "slide_r"):
            e = ease_out_cubic(k)
            sign = -1 if self.anim == "slide_r" else 1
            x = self.x + sign * (1 - e) * W * 0.9
            if k < 1:  # motion blur
                blur = int(60 * (1 - e)) | 1
                img = cv2.blur(img, (blur, 1))
        paste(canvas, img, x, y, s, op, rot)


@dataclass
class Scene:
    start: float
    end: float
    bg: object  # 'blue' | 'green' | Still | Clip
    elements: list = field(default_factory=list)
    bg_pixel: int = 0  # mosaic block size on the B-roll (censor / tease look)
    bg_blur: int = 0  # gaussian blur on the B-roll (behind a product cutout)
    bg_dim: float = 0.0
    # 'cut' | 'cover_up' | 'cover_left' | 'cover_right' (new shot slides OVER the old one, which stays
    # still: the reference's transition, ease-out ~0.55 s up / ~0.4 s sideways) | 'zoom_in' (new shot
    # arrives zoomed, blurred and over-exposed, settles in 0.2 s: B-roll -> B-roll) | 'pixel' |
    # 'push_up' | 'push_left' | 'push_right' (both shots move)
    trans_in: str = "cut"
    trans_dur: float = 0.25
    pixel_reveal: tuple | None = None  # (t0, t1): mosaic 40 -> 1 on the whole frame
    seed: int = 0

    def render(self, t):
        tl = t - self.start
        u = clamp01(tl / max(0.01, self.end - self.start))
        if isinstance(self.bg, str):
            img = gradient(self.bg, t, self.seed)
        elif isinstance(self.bg, Clip):
            img = self.bg.frame_at(tl, u).copy()
        else:
            img = self.bg.frame(u).copy()
        if not isinstance(self.bg, str):
            if self.bg_blur:
                img = cv2.GaussianBlur(img, (0, 0), self.bg_blur)
            if self.bg_pixel:
                img = pixelate(img, self.bg_pixel)
            if self.bg_dim:
                img *= 1 - self.bg_dim
        for el in self.elements:
            el.draw(img, tl)
        if self.pixel_reveal:
            a, b = self.pixel_reveal
            if tl < b:
                k = clamp01((tl - a) / max(0.01, b - a))
                img = pixelate(img, int(1 + 44 * (1 - ease_out_cubic(k))))
        return img

# ------------------------------------------------------------------ global overlays

@dataclass
class Seq:
    """PNG sequence overlay (Text3D Studio export, decoded emoji). Holds the last frame."""
    pattern: str
    start: float
    end: float
    x: float
    y: float
    scale: float = 1.0
    loop: bool = False
    out: str = "pop_out"  # 'pop_out' | 'cut'
    skip: int = 0  # first frame to show (jump straight to the expressive part of an emoji)
    pop_in: bool = False  # scale 0.3 -> 1 with overshoot in 0.18 s (emoji / sticker entrance)
    fit_w: float = 0  # if set: scale so the settled text is this wide (px); reference: ~0.57-0.73 W

    def draw(self, canvas, t):
        if not (self.start <= t < self.end):
            return
        files = load_seq(self.pattern)[self.skip:]
        i = int((t - self.start) * FPS)
        i = i % len(files) if self.loop else min(i, len(files) - 1)
        s = self.scale
        if self.fit_w:
            s = self.fit_w / opaque_width(files[min(17, len(files) - 1)])
        if self.pop_in and t - self.start < 0.18:
            s *= 0.3 + 0.7 * ease_out_back((t - self.start) / 0.18)
        if self.out == "pop_out" and self.end - t < 0.1:
            s *= ease_out_cubic((self.end - t) / 0.1)
        paste(canvas, load_rgba(files[i]), self.x, self.y, s)


@dataclass
class Sticker:
    """Static PNG sticker with pop/slide entrance (money hand, logo, etc.)."""
    path: str
    start: float
    end: float
    x: float
    y: float
    height: float
    anim: str = "slide_br"  # 'pop' | 'slide_br' (from bottom-right corner, like the money hand)

    def draw(self, canvas, t):
        if not (self.start <= t < self.end):
            return
        img = load_rgba(self.path)
        s = self.height / img.shape[0]
        k = (t - self.start) / 0.25
        x, y = self.x, self.y
        if self.anim == "pop":
            s *= 0.3 + 0.7 * ease_out_back(k)
        else:
            e = ease_out_back(k, 1.2)
            x += (1 - e) * 500
            y += (1 - e) * 600
        paste(canvas, img, x, y, s)


class Subtitles:
    """One word at a time, lowercase as spoken, Montserrat ExtraBold, white with a soft black halo,
    centred at 57.8 % of the height, quick pop-in (scale 0.72 -> 1 in 0.1 s)."""

    def __init__(self, words, size=72, y=0.580 * H, font=FONT_SUB, lower=True, colors=None):
        """colors: {word: hex} for the sentiment rule (red = negative, green = positive, white = neutral)."""
        self.words, self.size, self.y, self.lower = words, size, y, lower
        self.colors = colors or {}
        self.font = ImageFont.truetype(font, size)
        self.cache = {}

    def sprite(self, text, color="#FFFFFF"):
        """Measured on the reference at 1080 px: white letters, a crisp black outline (~5 px) and a
        tight dark aura (~12 px) that reads almost like a rounded box behind the word."""
        key = (text, color)
        if key in self.cache:
            return self.cache[key]
        pad = 40
        bbox = self.font.getbbox(text)
        w, h = bbox[2] - bbox[0] + 2 * pad, bbox[3] - bbox[1] + 2 * pad
        txt = Image.new("L", (w, h), 0)
        ImageDraw.Draw(txt).text((pad - bbox[0], pad - bbox[1]), text, font=self.font, fill=255)
        stroke = txt.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(1.2))
        aura = txt.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(9))
        aura = aura.point(lambda v: min(255, int(v * 1.25)))
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        black = Image.new("RGBA", (w, h), (0, 0, 0, 255))
        out = Image.composite(black, out, aura.point(lambda v: int(v * 0.8)))
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.paste(black, (0, 3), stroke)
        out.alpha_composite(sh)
        out.alpha_composite(Image.composite(black, Image.new("RGBA", (w, h), (0, 0, 0, 0)), stroke))
        fill = Image.new("RGBA", (w, h), tuple(int(c * 255) for c in hex2rgb(color)) + (255,))
        out.paste(fill, (0, 0), txt)
        arr = np.asarray(out).astype(np.float32) / 255.0
        self.cache[key] = arr
        return arr

    def draw(self, canvas, t):
        cur = None
        for i, w in enumerate(self.words):
            nxt = self.words[i + 1]["s"] if i + 1 < len(self.words) else w["e"] + 0.3
            if w["s"] <= t < max(w["e"], nxt):
                cur = w
                break
        if not cur:
            return
        k = (t - cur["s"]) / 0.1
        s = 0.72 + 0.28 * ease_out_cubic(k)
        text = cur["w"].lower() if self.lower else cur["w"]
        color = self.colors.get(cur["w"].lower().strip(",.?!:"), "#FFFFFF")
        paste(canvas, self.sprite(text, color), W / 2, self.y, s, clamp01(k * 2.5))


@dataclass
class Flash:
    """Colour flash (green = 'bon choix', white = punch) fading out."""
    start: float
    color: str = "#5CFF5C"
    dur: float = 0.3
    strength: float = 0.45

    def draw(self, canvas, t):
        k = (t - self.start) / self.dur
        if 0 <= k < 1:
            a = self.strength * (1 - ease_out_cubic(k))
            canvas[:] = canvas * (1 - a) + hex2rgb(self.color) * a


@dataclass
class Tint:
    """Colour cast on the whole frame while a word is said (reference: red-brown on 'le pire',
    greys turn warm, the gradient shifts to purple). mult = per-channel gain at full strength."""
    start: float
    end: float
    mult: tuple = (1.25, 0.72, 0.85)
    fade: float = 0.05

    def draw(self, canvas, t):
        if not (self.start <= t < self.end):
            return
        a = min(clamp01((t - self.start) / self.fade), clamp01((self.end - t) / self.fade))
        g = 1 + (np.array(self.mult, np.float32) - 1) * a
        canvas[:] = np.clip(canvas * g, 0, 1)


@dataclass
class Burst:
    """Original explosion made in code: a flash core, expanding fire ring and seeded sparks, fading
    over 0.5 s. Nothing is taken from any other creator's footage or animation."""
    start: float
    x: float = W / 2
    y: float = H * 0.74
    dur: float = 0.5
    seed: int = 7

    def draw(self, canvas, t):
        k = (t - self.start) / self.dur
        if not 0 <= k < 1:
            return
        rng = np.random.default_rng(self.seed)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx, dy = xx - self.x, yy - self.y
        r = np.sqrt(dx * dx + dy * dy)
        ang = np.arctan2(dy, dx)
        R = W * (0.12 + 0.5 * ease_out_cubic(k))
        ring = np.exp(-((r - R) / (W * 0.03)) ** 2) * (1 - k)
        core = np.exp(-(r / (W * 0.12 * (1 - k * 0.6) + 1)) ** 2) * (1 - k) ** 1.5
        spikes = np.zeros_like(r)
        for _ in range(28):
            a0 = rng.uniform(-np.pi, np.pi); L = W * rng.uniform(0.25, 0.5) * ease_out_cubic(k)
            d = np.abs(np.angle(np.exp(1j * (ang - a0))))
            spikes += np.exp(-(d / 0.035) ** 2) * (r < L) * (1 - r / max(L, 1)) * (1 - k)
        glow = np.clip(ring * 0.9 + core * 1.2 + spikes * 1.3, 0, 1)[..., None]
        flash = max(0.0, 1 - k / 0.18) * 0.35           # brief white flash on the first frames
        hot = np.array(hex2rgb("#FFF2A8"), np.float32)
        fire = np.array(hex2rgb("#FF5A12"), np.float32)
        col = fire * (1 - np.clip(core * 1.5, 0, 1)[..., None]) + hot * np.clip(core * 1.5, 0, 1)[..., None]
        canvas[:] = canvas * (1 - glow * 0.9) + col * glow * 0.9
        canvas[:] = canvas * (1 - flash) + flash


@dataclass
class ZoomBlur:
    """The quick 'camera punch' seen on accents: 1.08x zoom + blur, 0.12 s."""
    start: float
    dur: float = 0.14

    def draw(self, canvas, t):
        k = (t - self.start) / self.dur
        if 0 <= k < 1:
            z = 1 + 0.08 * (1 - k)
            img = cover(canvas.copy(), z)
            img = cv2.GaussianBlur(img, (0, 0), 6 * (1 - k) + 0.1)
            canvas[:] = img * 0.85 + 0.15

# ------------------------------------------------------------------ timeline

class Video:
    def __init__(self, scenes, overlays, duration):
        self.scenes = sorted(scenes, key=lambda s: s.start)
        self.overlays = overlays
        self.duration = duration

    def scene_at(self, t):
        cur = self.scenes[0]
        for s in self.scenes:
            if s.start <= t:
                cur = s
        return cur

    def frame(self, t):
        sc = self.scene_at(t)
        img = sc.render(t)
        i = self.scenes.index(sc)
        tl = t - sc.start
        if i > 0 and sc.trans_in != "cut" and tl < sc.trans_dur:
            prev = self.scenes[i - 1].render(t)
            k = ease_out_cubic(tl / sc.trans_dur)
            if sc.trans_in == "cover_up":
                off = int(H * (1 - k))
                out = prev.copy()
                out[off:] = img[:H - off]
                img = out
            elif sc.trans_in in ("cover_left", "cover_right"):
                off = int(W * (1 - k))
                out = prev.copy()
                if sc.trans_in == "cover_left":  # enters from the left edge
                    out[:, :W - off] = img[:, off:]
                else:
                    out[:, off:] = img[:, :W - off]
                img = out
            elif sc.trans_in == "zoom_in":
                e = 1 - k
                z = 1 + 0.32 * e
                img = cover(img, z)
                img = cv2.GaussianBlur(img, (0, 0), 0.1 + 16 * e)
                img = np.clip(img + 0.45 * e, 0, 1)
            elif sc.trans_in == "push_up":
                off = int(H * (1 - k))
                out = np.empty_like(img)
                out[:H - off] = prev[off:] if off else prev
                out[H - off:] = img[:off] if off else img[:0]
                img = out
            elif sc.trans_in in ("push_left", "push_right"):
                off = int(W * (1 - k))
                out = np.empty_like(img)
                if sc.trans_in == "push_left":  # new scene enters from the right
                    out[:, :W - off] = prev[:, off:] if off else prev
                    out[:, W - off:] = img[:, :off] if off else img[:, :0]
                else:
                    out[:, off:] = prev[:, :W - off]
                    out[:, :off] = img[:, W - off:]
                img = out
            elif sc.trans_in == "pixel":
                half = sc.trans_dur / 2
                if tl < half:
                    img = pixelate(prev, int(1 + 40 * (tl / half)))
                else:
                    img = pixelate(img, int(1 + 40 * (1 - (tl - half) / half)))
        for o in self.overlays:
            o.draw(img, t)
        return img

    def render(self, out_path, audio=None):
        n = int(round(self.duration * FPS))
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-"]
        if audio:
            cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", out_path]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(n):
            img = self.frame(f / FPS)
            p.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
            if f % 30 == 0:
                print(f"frame {f}/{n}", flush=True)
        p.stdin.close()
        p.wait()

    def still(self, t, path):
        Image.fromarray((np.clip(self.frame(t), 0, 1) * 255).astype(np.uint8)).save(path)

# ------------------------------------------------------------------ audio

def mix(out_path, duration, voice=None, music=None, sfx=(), music_db=-17, voice_db=0, ducks=()):
    """sfx: [(path, time, db)] or [(path, time, db, max_len)] (cut with a short fade-out). ducks: [(t0, t1)] where the music stops (punchline drops)."""
    inputs, filters, labels = [], [], []
    idx = 0
    if voice:
        inputs += ["-i", voice]
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={voice_db}dB[v]")
        labels.append("[v]"); idx += 1
    if music:
        inputs += ["-stream_loop", "-1", "-i", music]
        vol = f"volume={music_db}dB"
        for a, b in ducks:
            vol += f",volume=enable='between(t,{a},{b})':volume=0"
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{duration},{vol}[m]")
        labels.append("[m]"); idx += 1
    for j, (path, t, db, *cap) in enumerate(sfx):
        inputs += ["-i", path]
        ms = int(t * 1000)
        cut = f"atrim=0:{cap[0]},afade=t=out:st={max(0, cap[0] - 0.25)}:d=0.25," if cap else ""
        filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,{cut}volume={db}dB,"
                       f"adelay={ms}|{ms}[s{j}]")
        labels.append(f"[s{j}]"); idx += 1
    filters.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=longest,"
                   f"apad,atrim=0:{duration},alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=9[out]")
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[out]",
           "-ar", "48000", out_path]
    subprocess.run(cmd, check=True)


def loud_voice(path, target=-9.0, ceiling=0.89, presence=3.5):
    """Makes a voice mix loud enough for a phone at low volume (in place): rumble cut, presence boost, strong
    compression, then gain to `target` LUFS into an oversampled limiter. TikTok voices sit around -9 to -11 LUFS."""
    import re
    tmp = path + ".loud.wav"
    tone = (f"highpass=f=95,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=0.9:g={presence},"
            "acompressor=threshold=-24dB:ratio=4:attack=4:release=90:makeup=4dB")
    gain = 0.0
    for _ in range(4):
        af = f"{tone},volume={gain:.2f}dB,aresample=192000,alimiter=limit={ceiling}:attack=2:release=40:level=0,aresample=48000"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af", af, "-ar", "48000", tmp], check=True)
        log = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
        if abs(lufs - target) < 0.3:
            break
        gain += (target - lufs) * 1.15
    os.replace(tmp, path)
    return lufs
