"""Moving camera and red arrows of the viral 'improved repost' osteo accounts (measured on @osteo_paris).

Camera : one move per shot, applied to the picture only (banner, arrows and captions stay sharp and still):
         slow push / pull, light hand-held drift, snap zoom on a word, whip blur on a cut.
Arrow  : flat red arrow that pops in, then nudges towards its target. It follows the camera, so it stays on the target.
"""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine import W, H, clamp01, ease_in_out, ease_out_back, ease_out_cubic, paste


class Camera:
    """moves: [dict(t0, t1, z0, z1, fx, fy, snap=[(t, zoom)], whip=-1|0|1)] ; fx, fy = focus in output pixels."""

    def __init__(self, moves, hand=5.0):
        self.moves, self.hand = moves, hand

    def _state(self, t):
        m = next((m for m in self.moves if m["t0"] <= t < m["t1"]), self.moves[-1])
        u = clamp01((t - m["t0"]) / max(0.01, m["t1"] - m["t0"]))
        z = m["z0"] + (m["z1"] - m["z0"]) * ease_in_out(u)
        for ts, dz in m.get("snap", ()):
            z += dz * ease_out_cubic((t - ts) / 0.13) if t >= ts else 0
        z = max(z, 1.02)
        dx = self.hand * (math.sin(t * 2.3) + 0.5 * math.sin(t * 5.1 + 1))
        dy = self.hand * (math.sin(t * 1.9 + 2) + 0.5 * math.sin(t * 4.3))
        # focus stays where it is on screen; the borders are never shown
        x0 = min(max(m["fx"] * (1 - 1 / z) + dx, 0), W - W / z)
        y0 = min(max(m["fy"] * (1 - 1 / z) + dy, 0), H - H / z)
        return m, z, x0, y0

    def map(self, x, y, t):
        _, z, x0, y0 = self._state(t)
        return (x - x0) * z, (y - y0) * z

    def draw(self, canvas, t):
        m, z, x0, y0 = self._state(t)
        M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
        img = cv2.warpAffine(canvas, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        k = (t - m["t0"]) / 0.12
        if m.get("whip") and 0 <= k < 1:
            e = 1 - ease_out_cubic(k)
            img = cv2.blur(img, (int(170 * e) | 1, 1), borderType=cv2.BORDER_REPLICATE)
            img = cv2.warpAffine(img, np.float32([[1, 0, m["whip"] * 150 * e], [0, 1, 0]]), (W, H),
                                 borderMode=cv2.BORDER_REFLECT)
        canvas[:] = img


def arrow_sprite(length=330, color=(255, 0, 0)):
    """Arrow pointing right, tip at the right edge, tapered shaft as on the reference."""
    s, pad = 3, 24
    L, hh = length * s, int(length * 0.30) * s
    im = Image.new("RGBA", (L + 2 * pad * s, 2 * hh + 2 * pad * s), (0, 0, 0, 0))
    c, p = hh + pad * s, pad * s
    pts = [(0, -.36), (.56, -.40), (.50, -1), (1, 0), (.50, 1), (.56, .40), (0, .36)]
    pts = [(p + x * L, c + y * hh) for x, y in pts]
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).polygon([(x + 5 * s, y + 7 * s) for x, y in pts], fill=120)
    im.putalpha(sh.filter(ImageFilter.GaussianBlur(7 * s)))
    top = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(top).polygon(pts, fill=(*color, 255))
    im = Image.alpha_composite(im, top).resize((im.width // s, im.height // s), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


class Arrow:
    """Points at (x, y) of the uncut shot, coming from `angle` degrees (0 = from the left, 90 = from below, 180 = right)."""

    def __init__(self, t0, t1, x, y, angle=45, camera=None, length=330, gap=22):
        self.t0, self.t1, self.x, self.y, self.cam, self.L, self.gap = t0, t1, x, y, camera, length, gap
        a = math.radians(angle)
        self.u = (math.cos(a), -math.sin(a))  # direction of travel, screen axes
        sp = arrow_sprite(length)
        h, w = sp.shape[:2]
        n = int(math.hypot(w, h)) + 4
        sq = np.zeros((n, n, 4), np.float32)
        sq[(n - h) // 2:(n - h) // 2 + h, (n - w) // 2:(n - w) // 2 + w] = sp
        self.sp = cv2.warpAffine(sq, cv2.getRotationMatrix2D((n / 2, n / 2), angle, 1), (n, n))

    def draw(self, canvas, t):
        if not self.t0 <= t < self.t1:
            return
        k = (t - self.t0) / 0.14
        x, y = self.cam.map(self.x, self.y, t) if self.cam else (self.x, self.y)
        back = 110 * (1 - ease_out_cubic(k)) + 14 * (0.5 + 0.5 * math.sin((t - self.t0) * 11)) + self.gap
        d = self.L / 2 + back
        paste(canvas, self.sp, x - self.u[0] * d, y - self.u[1] * d, scale=0.6 + 0.4 * ease_out_back(k, 1.6))


class Circle:
    """Red ellipse drawn by hand around (x, y): traced in 0.25 s, then still. It follows the camera like the arrow."""

    def __init__(self, t0, t1, x, y, rx, ry=None, camera=None, width=13, color=(1.0, 0.0, 0.0)):
        self.t0, self.t1, self.x, self.y, self.cam, self.w, self.c = t0, t1, x, y, camera, width, color
        a = np.linspace(0, 1.06, 90) * 2 * np.pi - 2.2
        k = np.linspace(1.0, 1.045, 90)  # the end of the stroke passes just outside its start
        self.p = np.stack([rx * k * np.cos(a), (ry or rx) * k * np.sin(a)], 1)

    def draw(self, canvas, t):
        if not self.t0 <= t < self.t1:
            return
        n = max(2, int(len(self.p) * ease_in_out((t - self.t0) / 0.25)))
        z = 1.0
        x, y = self.x, self.y
        if self.cam:
            x, y = self.cam.map(self.x, self.y, t)
            z = self.cam._state(t)[1]
        pts = np.round((self.p[:n] * z + (x, y)) * 16).astype(np.int32).reshape(-1, 1, 2)
        for col, off, w, op in (((0, 0, 0), 5, self.w + 5, 0.28), (self.c, 0, self.w, 1.0)):
            m = np.zeros((H, W), np.uint8)
            cv2.polylines(m, [pts + off * 16], False, 255, w, cv2.LINE_AA, 4)
            bx, by, bw, bh = cv2.boundingRect(m)
            a = m[by:by + bh, bx:bx + bw, None].astype(np.float32) / 255 * op
            roi = canvas[by:by + bh, bx:bx + bw]
            roi[:] = roi * (1 - a) + np.float32(col) * a
