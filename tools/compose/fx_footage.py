"""Effects built on free stock footage and on PNG assets you own.

Footage effects read clips shot on black (flames, sparks) and composite them with a luminance key.
Use only clips whose licence allows your use. Example: Mixkit "Stock Video Free License" allows
commercial work, but Mixkit "Restricted License" clips are for non-commercial work only.
The clips themselves are not in the repository; pass their paths.

  FlameBurst  real flames rise from the bottom, cover the frame with a hot flash at the cut, then
              leave through the top (the transition out of the red intro)
  Embers      sparks footage added on top (atmosphere, after the burst)
  Drift       a PNG (smoke, particles) floating up and fading
  SpinRays    a sunburst PNG turning slowly behind an element
  Shake       camera shake + RGB split, the 'bump / quake' accent of transition preset packs
  Pop         PNG icon entrance: 'pop' (scale with overshoot) or 'stamp' (falls from big + shake)
  Reveal      PNG wiped in from left to right (graph arrows)
"""
import math
from dataclasses import dataclass, field
from functools import lru_cache

import cv2
import numpy as np

from engine import W, H, clamp01, ease_out_cubic, ease_out_back, ease_in_out, hex2rgb, load_rgba, paste

HW, HH = W // 2, H // 2  # footage is composited at half resolution (flames are soft anyway)


@lru_cache(maxsize=8)
def footage(path, t0, t1, size=(HW, HH)):
    """Frames of path between t0 and t1 s, cropped to 9:16 (centre) and resized; uint8 RGB + fps."""
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
    frames = []
    while cap.get(cv2.CAP_PROP_POS_MSEC) <= t1 * 1000:
        ok, fr = cap.read()
        if not ok:
            break
        h, w = fr.shape[:2]
        tw = min(w, int(h * 9 / 16))
        th = min(h, int(w * 16 / 9))
        x0, y0 = (w - tw) // 2, (h - th) // 2
        fr = cv2.resize(fr[y0:y0 + th, x0:x0 + tw], size, interpolation=cv2.INTER_AREA)
        frames.append(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    cap.release()
    if not frames:
        raise ValueError(f"no frames in {path} [{t0}, {t1}]")
    return tuple(frames), fps


def _up(a):
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)


def _shift(img, dx, dy, z=1.0):
    M = np.float32([[z, 0, (1 - z) * img.shape[1] / 2 + dx], [0, z, (1 - z) * img.shape[0] / 2 + dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=0)


_BOTTOM_FADE = np.clip((HH - np.arange(HH, dtype=np.float32)) / (HH * 0.3), 0, 1)[:, None, None] ** 1.5


@dataclass
class FlameBurst:
    """Transition out of the intro. The cut between scenes must sit at start + cut * dur.
    src: flames on black that grow (e.g. Mixkit 52304 'flames suddenly burst', free licence).
    seg = (a0, a1, a2): source seconds; a0 -> a1 is played up to the cut (sped up: the build-up),
    a1 -> a2 after it (the flames leave)."""
    src: str
    start: float
    dur: float = 1.0
    cut: float = 0.45
    seg: tuple = (0.5, 3.9, 5.6)
    gain: float = 1.6
    hot: str = "#FF9A3C"
    flash: float = 0.9

    def draw(self, canvas, t):
        k = (t - self.start) / self.dur
        if not 0 <= k < 1:
            return
        a0, a1, a2 = self.seg
        frames, fps = footage(self.src, a0, a2)
        if k < self.cut:
            u = k / self.cut
            s = a0 + (a1 - a0) * u ** 0.85
            dy = HH * 0.75 * (1 - ease_out_cubic(u))  # rising from below the frame
        else:
            u = (k - self.cut) / (1 - self.cut)
            s = a1 + (a2 - a1) * u
            dy = -HH * 0.55 * u ** 1.6  # leaving through the top
        f = frames[min(len(frames) - 1, int((s - a0) * fps))].astype(np.float32) / 255
        f *= _BOTTOM_FADE  # no hard edge when the flames leave through the top
        f = _shift(f, 0, dy, 1.12 + 0.3 * k)
        f = np.clip(f ** np.array([0.85, 1.15, 1.7], np.float32) * 1.05, 0, 1)  # deeper orange, less white
        env = clamp01(k / 0.06) * clamp01((1 - k) / 0.35)
        a = np.clip((f.max(2) - 0.05) * self.gain, 0, 1) ** 0.8 * env
        glow = cv2.GaussianBlur(f * a[..., None], (0, 0), 14) * 0.28 * env
        # hot flash that hides the cut
        fl = self.flash * math.exp(-((k - self.cut) / 0.09) ** 2)
        if fl > 0.01:
            canvas[:] = canvas * (1 - fl) + hex2rgb(self.hot) * fl
        a, f, glow = _up(a)[..., None], _up(f), _up(glow)
        canvas[:] = np.clip(canvas * (1 - a) + f * a + glow, 0, 1)


@dataclass
class Embers:
    """Sparks shot on black, added on top (screen-like). src e.g. Mixkit 3463 (vertical, free)."""
    src: str
    start: float
    end: float
    src_t0: float = 0.0
    speed: float = 1.0
    opacity: float = 0.8
    fade: float = 0.25

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        span = (self.end - self.start) * self.speed
        frames, fps = footage(self.src, self.src_t0, self.src_t0 + span + 0.1)
        i = min(len(frames) - 1, int((t - self.start) * self.speed * fps))
        f = frames[i].astype(np.float32) / 255
        env = min(clamp01((t - self.start) / self.fade), clamp01((self.end - t) / self.fade)) * self.opacity
        f = _up(f) * env
        canvas[:] = 1 - (1 - canvas) * (1 - f)  # screen


@dataclass
class Drift:
    """PNG floating up while fading (smoke wisp, particle sheet). add=True for glowing assets."""
    path: str
    start: float
    end: float
    x: float
    y: float
    height: float
    rise: float = H * 0.12
    opacity: float = 0.7
    rot: float = 0.0
    add: bool = False

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        k = (t - self.start) / (self.end - self.start)
        img = load_rgba(self.path)
        op = self.opacity * clamp01(k / 0.15) * clamp01((1 - k) / 0.4)
        s = self.height / img.shape[0] * (1 + 0.15 * k)
        if self.add:
            layer = np.zeros_like(canvas)
            paste(layer, img, self.x, self.y - self.rise * k, s, op, self.rot)
            canvas[:] = 1 - (1 - canvas) * (1 - layer)
        else:
            paste(canvas, img, self.x, self.y - self.rise * k, s, op, self.rot)


@dataclass
class SpinRays:
    """Sunburst PNG turning slowly (scene element: draw(img, tl)). Tinted, added on the background."""
    path: str
    x: float = W / 2
    y: float = H * 0.36
    width: float = W * 1.3
    speed: float = 14.0  # degrees per second
    opacity: float = 0.35
    tint: str = "#FFB27A"
    t_in: float = 0.1

    def draw(self, img, tl):
        rgba = load_rgba(self.path).copy()
        rgba[..., :3] = rgba[..., :3] * hex2rgb(self.tint)
        k = ease_out_cubic(clamp01((tl - self.t_in) / 0.35))
        if k <= 0:
            return
        layer = np.zeros_like(img)
        paste(layer, rgba, self.x, self.y, self.width / rgba.shape[1] * (0.6 + 0.4 * k), self.opacity * k,
              rot=-self.speed * tl)
        img[:] = 1 - (1 - img) * (1 - layer)


@dataclass
class Shake:
    """Camera shake with RGB split, decaying (bass bump / quake accent)."""
    start: float
    dur: float = 0.3
    amp: float = 26.0
    rgb: float = 12.0
    zoom: float = 0.04
    seed: int = 0

    def draw(self, canvas, t):
        k = (t - self.start) / self.dur
        if not 0 <= k < 1:
            return
        e = (1 - k) ** 2
        rng = np.random.default_rng(self.seed + int(t * 60))
        dx, dy = (rng.random(2) - 0.5) * 2 * self.amp * e
        img = _shift(canvas, dx, dy, 1 + self.zoom * e + abs(self.amp) * e / W * 2)
        d = int(self.rgb * e)
        if d:
            img[..., 0] = np.roll(img[..., 0], d, 1)
            img[..., 2] = np.roll(img[..., 2], -d, 1)
        canvas[:] = img


@dataclass
class Pop:
    """Icon entrance. mode 'pop' = scale up with overshoot; 'stamp' = drops from 1.8x and slams."""
    path: str
    start: float
    end: float
    x: float
    y: float
    height: float
    mode: str = "pop"
    rot: float = 0.0
    opacity: float = 1.0
    wobble: float = 3.0
    shadow: bool = True

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        img = load_rgba(self.path)
        tl = t - self.start
        base = self.height / img.shape[0]
        if self.mode == "stamp":
            k = clamp01(tl / 0.12)
            s = base * (1.8 - 0.8 * k ** 2)
            op = self.opacity * clamp01(tl / 0.06)
        else:
            k = clamp01(tl / 0.28)
            s = base * (0.2 + 0.8 * ease_out_back(k, 2.4))
            op = self.opacity * clamp01(tl / 0.05)
        op *= clamp01((self.end - t) / 0.12)
        s *= 1 + 0.03 * math.sin(tl * 7)
        r = self.rot + self.wobble * math.sin(tl * 5)
        if self.shadow:
            sh = img.copy()
            sh[..., :3] = 0
            sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 6) * 0.45
            paste(canvas, sh, self.x + 10, self.y + 16, s, op, r)
        paste(canvas, img, self.x, self.y, s, op, r)


@dataclass
class Reveal:
    """PNG wiped in from left to right with a small scale settle (for the up/down graph arrows)."""
    path: str
    start: float
    end: float
    x: float
    y: float
    width: float
    dur: float = 0.35
    opacity: float = 1.0

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        img = load_rgba(self.path).copy()
        k = ease_in_out(clamp01((t - self.start) / self.dur))
        cut = int(img.shape[1] * k)
        img[:, cut:, 3] = 0
        op = self.opacity * clamp01((self.end - t) / 0.12)
        paste(canvas, img, self.x, self.y, self.width / img.shape[1] * (1.04 - 0.04 * k), op)


@dataclass
class Mono:
    """Black and white on what is under it (put it before the text overlays so they keep their
    colour), with a contrast push, then back to colour over `fade` s at the end."""
    start: float
    end: float
    fade: float = 0.08
    contrast: float = 1.25

    def draw(self, canvas, t):
        if not (self.start <= t < self.end + self.fade):
            return
        a = 1.0 if t < self.end else 1 - clamp01((t - self.end) / self.fade)
        g = canvas[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
        g = np.clip((g - 0.5) * self.contrast + 0.5, 0, 1)[..., None]
        canvas[..., :3] = canvas[..., :3] * (1 - a) + g * a
