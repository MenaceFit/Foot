"""White 3D captions that explode on screen ('satisfying' concept: driveway sealing).

BoomSubs  one chunk (1-2 words) at a time, uppercase Montserrat Black, all white, real extruded letters
          (stacked layers in perspective, grey-blue sides, dark outline, soft ground shadow). Each letter
          shoots out of the centre, big and tilted, and slams into place in ~0.2 s with an overshoot,
          while white shards fly out behind the word. The word then sways slowly, so the thickness shows.
          strong = words that get a bigger size and twice as many shards (2 to 5 per video).
Everything is drawn in code, one frame costs ~10-20 ms.
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from engine import W, H, clamp01, ease_out_cubic, ease_out_back
from fx_artisan import _bare

BLACK = "/home/user/Foot/assets/fonts/Montserrat-Black.ttf"
SS = 1.5  # letters are drawn larger than needed, so the pop stays sharp
LAYERS = 14


class BoomSubs:
    def __init__(self, chunks, y=0.76 * H, size=122, max_w=880, strong=(), font=BLACK):
        self.chunks, self.y = chunks, y
        self.strong = {_bare(s) for s in strong}
        self.lay = []
        for i, (_, _, txt) in enumerate(chunks):
            big = any(_bare(w) in self.strong for w in txt.split())
            self.lay.append(self._layout(txt.upper().rstrip(".,;:"), size * (1.22 if big else 1.0), max_w, font, big, i))

    @staticmethod
    def _layout(txt, size, max_w, font, big, seed):
        f = ImageFont.truetype(font, int(size * SS))
        while f.getlength(txt) > max_w * SS:
            f = ImageFont.truetype(font, f.size - 3)
        total, asc, pad = f.getlength(txt), f.getmetrics()[0], int(26 * SS)
        cap = -f.getbbox("H", anchor="ls")[1]
        letters = []
        for k, ch in enumerate(txt):
            if ch == " ":
                continue
            x = f.getlength(txt[:k])
            w = int(f.getlength(ch)) + 2 * pad
            h = int(asc * 1.35) + 2 * pad
            im = Image.new("L", (w, h), 0)
            ImageDraw.Draw(im).text((pad, pad + asc), ch, font=f, fill=255, anchor="ls")
            m = np.asarray(im).astype(np.float32) / 255
            letters.append((m, (x + f.getlength(ch) / 2 - total / 2) / SS, (pad + asc - cap / 2, w / 2)))
        rng = np.random.default_rng(seed + 11)
        n = 44 if big else 22
        ang = rng.uniform(0, 2 * np.pi, n)
        half = total / SS / 2
        sh = dict(ang=ang, r0=rng.uniform(0.1, 0.75, n) * half, v=rng.uniform(150, 420, n) * (1.35 if big else 1),
                  size=rng.uniform(9, 30, n), spin=rng.uniform(-14, 14, n), a0=rng.uniform(0, 6.3, n))
        return dict(letters=letters, size=f.size / SS, half=half, big=big, shards=sh, tilt=rng.uniform(-5, 5, len(letters)))

    # -- one frame ------------------------------------------------------------------------------------------
    def draw(self, canvas, t):
        for i, (t0, t1, _) in enumerate(self.chunks):
            if t0 <= t < t1:
                lead = 0.11 if t0 < 0.05 else 1 / 60     # the first word is already readable on frame 0
                return self._draw(canvas, self.lay[i], t - t0 + lead, t, max(t1 - t0, 0.05))

    def _draw(self, canvas, L, dt, t, dur):
        y0, y1 = int(max(0, self.y - 330)), int(min(H, self.y + 330))
        roi, cy = canvas[y0:y1], self.y - y0
        h = y1 - y0
        self._shards(roi, cy, dt, L)
        side = np.zeros((h, W), np.float32)   # any part of the letter (outline + shadow)
        shade = np.zeros((h, W), np.float32)  # grey level of the sides and faces
        n = len(L["letters"])
        T = min(0.22, dur * 0.7)              # very short words land in time
        sway = 0.30 * np.sin(t * 2.1)
        order = sorted(range(n), key=lambda k: -abs(L["letters"][k][1]))  # outer letters first, centre on top
        for k in order:
            m, x, (my, mx) = L["letters"][k]
            lag = 0.05 * abs(x) / max(L["half"], 1)
            p = clamp01((dt - lag * T / 0.22) / T)
            q = ease_out_back(p, 1.9)
            z = 1.0 + 1.15 * (1 - ease_out_cubic(p))           # comes from the camera
            spread = 0.15 + 0.85 * q
            ry = sway + (1 - q) * (1.25 if x >= 0 else -1.25) + 0.22 * x / 460
            rx = -0.38 + (1 - q) * 0.9
            rz = np.deg2rad(L["tilt"][k] * 7 * (1 - q))
            self._letter(side, shade, m, mx, my, W / 2 + x * spread, cy - 60 * np.sin(np.pi * p) * (1 - p), z / SS,
                         rx, ry, rz, L["size"])
        k = max(3, int(L["size"] * 0.10)) | 1
        outline = cv2.GaussianBlur(cv2.dilate(side, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), (0, 0), 0.9)
        glow = cv2.GaussianBlur(cv2.resize(outline, (W // 4, h // 4)), (0, 0), 5)
        glow = np.roll(cv2.resize(glow, (W, h)), 10, 0) * 0.60
        a = np.maximum(outline, glow)[..., None]
        roi *= 1 - a
        ink = np.array([0.030, 0.034, 0.050], np.float32)
        roi += a * ink
        s = side[..., None]
        g = shade[..., None]
        tint = np.array([0.94, 0.97, 1.0], np.float32)
        roi[:] = roi * (1 - s) + s * g * (tint * (1 - g) + g)
        fl = max(0.0, 1 - dt / 0.09) * 0.35                     # white kick on the impact, on the letters' halo only
        if fl:
            roi += glow[..., None] * fl

    def _letter(self, side, shade, m, mx, my, cx, cy, s, rx, ry, rz, size):
        cyw, syw, cxw, sxw = np.cos(ry), np.sin(ry), np.cos(rx), np.sin(rx)
        cz, sz = np.cos(rz), np.sin(rz)
        depth = size * 0.44
        # rotated axes projected on the screen (weak perspective); the letter's depth goes to (dx, dy)
        A = np.array([[cyw, sxw * syw], [0, cxw]]) * s
        A = np.array([[cz, -sz], [sz, cz]]) @ A
        dx, dy = depth * syw * s * SS, -depth * sxw * cyw * s * SS
        r = int(np.hypot(*m.shape) * s * 0.6 + abs(dx) + abs(dy)) + 4
        x0, y0 = int(max(0, cx - r)), int(max(0, cy - r))
        x1, y1 = int(min(side.shape[1], cx + r)), int(min(side.shape[0], cy + r))
        if x1 <= x0 or y1 <= y0:
            return
        S, G = side[y0:y1, x0:x1], shade[y0:y1, x0:x1]
        for j in range(LAYERS + 1):
            u = 1 - j / LAYERS                                   # 1 = back, 0 = front face
            sc = 1 - 0.10 * u                                    # the back is further away
            B = A * sc
            M = np.array([[B[0, 0], B[0, 1], cx + dx * u - x0 - B[0] @ (mx, my)],
                          [B[1, 0], B[1, 1], cy + dy * u - y0 - B[1] @ (mx, my)]], np.float32)
            a = cv2.warpAffine(m, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
            if j == LAYERS:                                      # front: white, a touch darker at the bottom
                yy = (np.arange(y0, y1, dtype=np.float32) - cy) / size
                g = np.clip(0.985 - 0.10 * np.clip(yy + 0.1, 0, 1), 0, 1)[:, None]
            else:
                g = 0.30 + 0.24 * (1 - u)
            G *= 1 - a
            G += a * g
            np.maximum(S, a, out=S)

    @staticmethod
    def _shards(roi, cy, dt, L):
        life = 0.55 if L["big"] else 0.38
        p = dt / life
        if p >= 1:
            return
        s = L["shards"]
        e = ease_out_cubic(p)
        lay = np.zeros(roi.shape[:2], np.float32)
        dark = np.zeros(roi.shape[:2], np.float32)
        for ang, r0, v, size, spin, a0 in zip(s["ang"], s["r0"], s["v"], s["size"], s["spin"], s["a0"]):
            x = W / 2 + np.cos(ang) * (r0 + v * e)
            y = cy + np.sin(ang) * (r0 * 0.25 + v * 0.62 * e) + 90 * p * p
            a = a0 + spin * p
            q = size * (1 - 0.75 * p)
            pts = np.array([[np.cos(a), np.sin(a)], [np.cos(a + 2.2), np.sin(a + 2.2)], [np.cos(a + 3.9) * 0.7, np.sin(a + 3.9) * 0.7]])
            pts = pts * q * [1, 0.35 + 0.65 * abs(np.cos(a * 1.7))] + [x, y]
            cv2.fillConvexPoly(dark, ((pts + [3, 5]) * 16).astype(np.int32), 0.55, cv2.LINE_AA, 4)
            cv2.fillConvexPoly(lay, (pts * 16).astype(np.int32), 0.80 + 0.20 * abs(np.sin(a)), cv2.LINE_AA, 4)
        o = clamp01((1 - p) * 2.2)
        roi *= 1 - (dark * o)[..., None]
        al = ((lay > 0.02) * np.minimum(lay * 1.2, 1) * o)[..., None]
        roi *= 1 - al
        roi += al * lay[..., None]
