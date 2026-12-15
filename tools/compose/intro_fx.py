"""Effects for the red cold-open, all drawn in code (no footage, animation or sound from anyone else).

The mechanics follow the measured red intro of the sport reference:
  0-0.9 s   pixel-camo blocks (white / greys) cover the screen and dissolve in patches
  bg        dark crimson with thin dark zigzag lines drifting up
  centre    big emblem popping in, player render in front, render swapped on a key word
  accents   energy ring orbiting the emblem, white speed streaks flying out
  exit      full-screen cartoon fire burst that opens from the centre onto the next shot
Our changes: the emblem is the channel logo (or any crest PNG you own), the ring is orange
(glove colour), and the text is our one-word subtitles + the animated 3D keyword.
"""
import math
from dataclasses import dataclass, field

import cv2
import numpy as np

from engine import W, H, clamp01, ease_out_cubic, ease_out_back, hex2rgb, load_rgba, paste


def smooth_noise(gw, gh, cells, seed):
    """Low-frequency random field in 0..1 at gw x gh (bicubic-upsampled random grid)."""
    rng = np.random.default_rng(seed)
    g = rng.random((cells[1] + 3, cells[0] + 3)).astype(np.float32)
    f = cv2.resize(g, (gw, gh), interpolation=cv2.INTER_CUBIC)
    f -= f.min()
    return f / max(1e-6, f.max())


class ZigzagBG:
    """Dark crimson background with thin darker zigzag lines (tilted) slowly drifting up."""

    def __init__(self, dur, base="#7A0D18", line="#4E0710", centre="#97121F", speed=22.0):
        self.dur, self.speed = dur, speed
        pad = int(speed * dur) + 200
        hh = H + pad
        yy, xx = np.mgrid[0:hh, 0:W].astype(np.float32)
        a = math.radians(-14)
        u = xx * math.cos(a) + yy * math.sin(a)      # along the lines
        v = -xx * math.sin(a) + yy * math.cos(a)     # across the lines
        period, amp, spacing, thick = 44.0, 9.0, 46.0, 3.4
        tri = (np.abs(((u / period) % 1.0) - 0.5) * 2 - 0.5) * 2 * amp   # zigzag offset
        d = np.abs(((v + tri) % spacing) - spacing / 2)
        lines = np.clip(1 - np.abs(d - spacing / 2) / thick, 0, 1)
        img = np.ones((hh, W, 3), np.float32) * hex2rgb(base)
        img = img * (1 - lines[..., None] * 0.85) + hex2rgb(line) * lines[..., None] * 0.85
        self.tex = img
        cy, cx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((cx - W / 2) / W) ** 2 + ((cy - H * 0.4) / H) ** 2)
        self.light = np.clip(1 - r * 1.6, 0, 1)[..., None]          # brighter centre
        self.vign = (0.72 + 0.28 * np.clip(1 - r * 1.1, 0, 1))[..., None]
        self.centre = hex2rgb(centre)

    def frame(self, u):
        off = int(self.speed * self.dur * u)
        img = self.tex[off:off + H]
        img = img * (1 - self.light * 0.35) + self.centre * self.light * 0.35
        return (img * self.vign).astype(np.float32)


@dataclass
class Timed:
    """Shows an element only between t0 and t1 (scene time). Used to swap player renders."""
    el: object
    t0: float
    t1: float

    def draw(self, img, tl):
        if self.t0 <= tl < self.t1:
            self.el.draw(img, tl)


@dataclass
class Emblem:
    """Big round emblem (channel logo or a crest PNG) popping in, then breathing slowly."""
    path: str
    x: float = W / 2
    y: float = H * 0.36
    width: float = W * 0.66
    t_in: float = 0.08
    shadow: float = 0.55

    def draw(self, img, tl):
        k = (tl - self.t_in) / 0.32
        if k < 0:
            return
        spr = load_rgba(self.path)
        base = self.width / spr.shape[1]
        s = base * (0.55 + 0.45 * ease_out_back(clamp01(k), 1.6)) * (1 + 0.025 * math.sin(tl * 2.2))
        if self.shadow:
            sh = spr.copy()
            sh[..., :3] = 0.08
            sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 14) * self.shadow
            paste(img, sh, self.x + 14, self.y + 22, s, clamp01(k * 4))
        paste(img, spr, self.x, self.y, s, clamp01(k * 4))


@dataclass
class OrbitRing:
    """Energy ring orbiting the emblem: a comet head with a long glowing tail on a tilted ellipse.
    part='back' draws the far half (put it before the player), 'front' the near half (after)."""
    t0: float
    t1: float
    part: str = "back"
    x: float = W / 2
    y: float = H * 0.38
    rx: float = W * 0.47
    ry: float = W * 0.10
    tilt: float = -14.0
    color: str = "#FF8A1A"
    turns: float = 1.15
    tail: float = 4.2  # radians

    def draw(self, img, tl):
        if not (self.t0 <= tl < self.t1 + 0.25):
            return
        k = clamp01((tl - self.t0) / (self.t1 - self.t0))
        fade = clamp01((self.t1 + 0.25 - tl) / 0.25) * clamp01((tl - self.t0) / 0.08)
        head = -math.pi / 2 + ease_out_cubic(k) * self.turns * 2 * math.pi
        q = 4  # draw at quarter resolution, then blur up
        layer = np.zeros((H // q, W // q), np.float32)
        ct, st = math.cos(math.radians(self.tilt)), math.sin(math.radians(self.tilt))
        n = 260
        for i in range(n):
            a = head - self.tail * i / n
            front = math.sin(a) > 0
            if (self.part == "front") != front:
                continue
            ex, ey = self.rx * math.cos(a), self.ry * math.sin(a)
            px = self.x + ex * ct - ey * st
            py = self.y + ex * st + ey * ct
            w = (1 - i / n) ** 1.6
            cv2.circle(layer, (int(px / q), int(py / q)), max(1, int(9 * w + 1)), float(w), -1, cv2.LINE_AA)
        if layer.max() <= 0:
            return
        core = cv2.resize(cv2.GaussianBlur(layer, (0, 0), 0.8), (W, H))
        glow = cv2.resize(cv2.GaussianBlur(layer, (0, 0), 7), (W, H))
        c = hex2rgb(self.color)
        a_glow = np.clip(glow * 2.6, 0, 1)[..., None] * fade
        a_core = np.clip(core * 2.0, 0, 1)[..., None] * fade
        img[:] = np.clip(img + c * a_glow, 0, 1)
        img[:] = img * (1 - a_core) + a_core * (c * 0.15 + 0.85)


@dataclass
class Streaks:
    """Thin white speed lines flying outward from behind the emblem."""
    t0: float = 0.5
    n: int = 26
    x: float = W / 2
    y: float = H * 0.40
    seed: int = 5

    def draw(self, img, tl):
        if tl < self.t0:
            return
        rng = np.random.default_rng(self.seed)
        layer = np.zeros((H, W), np.float32)
        for _ in range(self.n):
            birth = self.t0 + rng.uniform(0, 1.6)
            ang = rng.uniform(0, 2 * math.pi)
            speed = rng.uniform(1400, 2400)
            life = 0.45
            k = (tl - birth) / life
            k = k % 1.0 if tl > birth else -1  # re-emit
            if k < 0:
                continue
            r0 = W * 0.30 + speed * life * k
            L = 90 + 140 * k
            x0, y0 = self.x + math.cos(ang) * r0, self.y + math.sin(ang) * r0
            x1, y1 = self.x + math.cos(ang) * (r0 + L), self.y + math.sin(ang) * (r0 + L)
            cv2.line(layer, (int(x0), int(y0)), (int(x1), int(y1)), float(1 - k), 3, cv2.LINE_AA)
        a = np.clip(layer, 0, 1)[..., None] * 0.85
        img[:] = img * (1 - a) + a


@dataclass
class PixelCamo:
    """Pixel-camouflage blocks covering the frame at the start and dissolving in patches;
    a few white blocks linger near the edges and blink out later."""
    start: float = 0.0
    dur: float = 0.85
    cell: int = 27
    seed: int = 11
    linger: float = 0.7

    def __post_init__(self):
        gw, gh = W // self.cell, -(-H // self.cell)
        tone = smooth_noise(gw, gh, (6, 10), self.seed)
        tone = tone + np.random.default_rng(self.seed + 1).normal(0, 0.10, tone.shape)
        pal = np.array([hex2rgb("#F5F5F5"), hex2rgb("#D2D2D2"), hex2rgb("#9C9C9C"), hex2rgb("#3A3A3A")])
        idx = np.digitize(tone, [0.42, 0.66, 0.9])
        self.col = pal[idx].astype(np.float32)
        when = smooth_noise(gw, gh, (5, 8), self.seed + 2)
        when = np.clip(when * 0.85 + np.random.default_rng(self.seed + 3).random(when.shape) * 0.25, 0, 1)
        self.t_off = self.start + self.dur * when
        # lingering specks near the borders
        yy, xx = np.mgrid[0:gh, 0:gw]
        edge = np.minimum.reduce([xx, gw - 1 - xx, yy, gh - 1 - yy]) < 4
        rng = np.random.default_rng(self.seed + 4)
        stay = edge & (rng.random(edge.shape) < 0.07) & (idx <= 1)
        self.t_off = np.where(stay, self.start + self.dur + rng.random(edge.shape) * self.linger, self.t_off)
        self.gw, self.gh = gw, gh

    def draw(self, canvas, t):
        on = t < self.t_off
        if not on.any():
            return
        grid = np.zeros((self.gh, self.gw, 4), np.float32)
        grid[..., :3] = self.col
        grid[..., 3] = on
        big = cv2.resize(grid, (self.gw * self.cell, self.gh * self.cell), interpolation=cv2.INTER_NEAREST)[:H, :W]
        if big.shape[1] < W:
            big = np.pad(big, ((0, 0), (0, W - big.shape[1]), (0, 0)), mode="edge")
        a = big[..., 3:4]
        canvas[:] = canvas * (1 - a) + big[..., :3] * a


@dataclass
class FireBurst:
    """Cartoon fire explosion used as a transition: flames shoot out from the centre and cover the
    frame (0 -> 0.4), then a hole burns open from the centre (0.5 -> 1) and leaves flames licking
    the edges of the next shot."""
    start: float
    dur: float = 0.75
    x: float = W / 2
    y: float = H * 0.48
    seed: int = 3

    def __post_init__(self):
        yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32) * 2
        dx, dy = xx - self.x, yy - self.y
        self.r = np.sqrt(dx * dx + dy * dy)
        self.ang = np.arctan2(dy, dx)
        self.rmax = math.hypot(max(self.x, W - self.x), max(self.y, H - self.y)) * 1.15
        rng = np.random.default_rng(self.seed)
        self.ph = rng.uniform(0, 2 * math.pi, 6)

    def tongues(self, t, f1, f2):
        a, p = self.ang, self.ph
        return (0.55 * np.sin(a * f1 + p[0] + t * 9) + 0.30 * np.sin(a * f2 + p[1] - t * 13)
                + 0.15 * np.sin(a * (f1 + f2) + p[2] + t * 21))

    def draw(self, canvas, t):
        k = (t - self.start) / self.dur
        if not 0 <= k < 1:
            return
        tt = t - self.start
        R = self.rmax * ease_out_cubic(clamp01(k / 0.4))
        hole = self.rmax * 1.05 * clamp01((k - 0.5) / 0.5) ** 1.3
        n1 = self.tongues(tt, 9, 14)
        edge = R * (1 + 0.22 * n1)
        inner = hole * (1 + 0.28 * self.tongues(tt + 1.7, 7, 12))
        d = self.r / np.maximum(edge, 1)
        cover = (self.r < edge) & (self.r > inner)
        # three cartoon colour bands with flame-shaped boundaries
        band = d + 0.12 * self.tongues(tt * 1.3 + 0.5, 13, 19)
        hd = np.clip((self.r - inner) / np.maximum(edge - inner, 1), 0, 1)  # 0 at the hole rim
        col = np.empty(self.r.shape + (3,), np.float32)
        col[:] = hex2rgb("#E3261B")
        col[band < 0.82] = hex2rgb("#FF7A12")
        col[band < 0.52] = hex2rgb("#FFC531")
        col[band < 0.26] = hex2rgb("#FFF2A6")
        if hole > 0:  # the rim of the burnt hole is red/orange, not yellow
            rim = hd < 0.35 + 0.1 * np.sin(self.ang * 11 + tt * 15)
            col[rim] = hex2rgb("#FF5A14")
        a = cover.astype(np.float32)
        a = cv2.GaussianBlur(a, (0, 0), 1.0)
        fade = clamp01((1 - k) / 0.18)
        big = cv2.resize(np.dstack([col, a]), (W, H), interpolation=cv2.INTER_LINEAR)
        al = big[..., 3:4] * fade
        canvas[:] = canvas * (1 - al) + big[..., :3] * al
