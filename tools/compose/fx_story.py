"""'DA Story' components: a sober football documentary look (see docs/DA_STORY.md).

Everything is drawn in code (PIL + numpy), nothing is taken from the reference videos:
  StorySubs   narration captions: Anton, uppercase, white, 1-3 words, small, centred
  Quote       translated quote of the hook: yellow italic + '- AUTHOR'
  BigWord     the violent word in giant red (or gold)
  NameTag     lower-third pill (name + role, club colour bar)
  DatePill    frosted glass pill: competition / date / stadium
  ScoreCard   glass score panel: two roundels, gold score that updates, scorer line
  GoldBadge   giant gold number + dark pill with gold rim
  Stamp       red rubber stamp that slams in
  VotePanel   N voters light up one by one, then the gold result
  Mystery     dark card: gold shield '?', question, portrait in a gold ring, typing bubble, '?' card
  MicCard     microphone icon (refused to talk)
  ArchiveTag  small pill telling an archive picture from footage of the match
  DarkBG      charcoal background with texture and red light streaks (scene background)
  Grain       film grain + vignette
  Watermark   channel logo, top right
"""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine import W, H, clamp01, ease_out_back, ease_out_cubic, hex2rgb, paste

FONTS = "/home/user/Foot/assets/fonts/"
ANTON = FONTS + "Anton-Regular.ttf"
MONT = FONTS + "Montserrat-ExtraBold.ttf"
GOLD = ("#FFF4B8", "#F2C94C", "#B7791F")
YELLOW = "#FFD60A"
RED = "#E8141B"


@lru_cache(maxsize=64)
def font(path, size):
    return ImageFont.truetype(path, size)


def to_arr(im):
    return np.asarray(im).astype(np.float32) / 255.0


def text_mask(text, fnt, pad=30, shear=0.0, spacing=0):
    """L mask of the text (optionally sheared to fake italics), with padding."""
    lines = text.split("\n")
    asc, desc = fnt.getmetrics()
    lh = asc + desc + spacing
    widths = [fnt.getlength(l) for l in lines]
    w = int(max(widths) + 2 * pad + abs(shear) * lh * len(lines))
    h = int(lh * len(lines) + 2 * pad)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for i, l in enumerate(lines):
        d.text(((w - widths[i]) / 2, pad + i * lh), l, font=fnt, fill=255)
    if shear:
        m = m.transform(m.size, Image.AFFINE, (1, shear, -shear * h / 2, 0, 1, 0), resample=Image.BICUBIC)
    return m


def vgrad(w, h, stops):
    """Vertical gradient RGB image through the given hex colours."""
    cols = np.array([hex2rgb(c) for c in stops], np.float32)
    y = np.linspace(0, len(stops) - 1, h)
    i = np.clip(y.astype(int), 0, len(stops) - 2)
    f = (y - i)[:, None]
    row = cols[i] * (1 - f) + cols[i + 1] * f
    arr = np.repeat(row[:, None, :], w, axis=1)
    return Image.fromarray((arr * 255).astype(np.uint8), "RGB")


def styled(mask, fill="#FFFFFF", gradient=None, stroke=0, stroke_col="#000000", shadow=0.6, glow=None):
    """RGBA sprite from a text mask: fill (or gradient), outline, drop shadow, optional glow."""
    w, h = mask.size
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if glow:
        g = mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(22))
        col = Image.new("RGBA", (w, h), tuple(int(c * 255) for c in hex2rgb(glow)) + (255,))
        out = Image.composite(col, out, g.point(lambda v: int(v * 0.7)))
    if shadow:
        s = mask.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * shadow))
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.paste(Image.new("RGBA", (w, h), (0, 0, 0, 255)), (6, 10), s)
        out.alpha_composite(sh)
    if stroke:
        st = mask.filter(ImageFilter.MaxFilter(stroke * 2 + 1))
        out.alpha_composite(Image.composite(
            Image.new("RGBA", (w, h), tuple(int(c * 255) for c in hex2rgb(stroke_col)) + (255,)),
            Image.new("RGBA", (w, h), (0, 0, 0, 0)), st))
    body = vgrad(w, h, gradient).convert("RGBA") if gradient else \
        Image.new("RGBA", (w, h), tuple(int(c * 255) for c in hex2rgb(fill)) + (255,))
    out.paste(body, (0, 0), mask)
    return out


def rounded(w, h, r, fill, border=None, bw=0, alpha=255):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fc = tuple(int(c * 255) for c in hex2rgb(fill)) + (alpha,)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fc)
    if border:
        d.rounded_rectangle((bw // 2, bw // 2, w - 1 - bw // 2, h - 1 - bw // 2), r,
                            outline=tuple(int(c * 255) for c in hex2rgb(border)) + (255,), width=bw)
    return im


def gold_border(im, r, bw=4):
    """Gold gradient rim on a rounded rectangle sprite."""
    w, h = im.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, outline=255, width=bw)
    im.paste(vgrad(w, h, GOLD).convert("RGBA"), (0, 0), m)
    return im


def pop(t, t0, dur=0.22):
    return 0.0 if t < t0 else min(1.0, ease_out_back(clamp01((t - t0) / dur)))


def fade_out(t, t1, dur=0.12):
    return clamp01((t1 - t) / dur)


# ----------------------------------------------------------------------------- captions
class StorySubs:
    """Narration captions, 1-3 words per chunk, cut on punctuation and pauses."""

    def __init__(self, words, off=(), y=0.665 * H, size=62, max_words=3):
        self.y, self.off = y, off
        self.f = font(ANTON, size)
        chunks, cur = [], []
        for i, w in enumerate(words):
            cur.append(w)
            nxt = words[i + 1] if i + 1 < len(words) else None
            gap = (nxt["s"] - w["e"]) if nxt else 9
            if len(cur) >= max_words or w["w"][-1:] in ".,?!:;»" or gap > 0.22 or nxt is None:
                chunks.append(cur)
                cur = []
        self.chunks = []
        for i, c in enumerate(chunks):
            t0 = c[0]["s"]
            t1 = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else c[-1]["e"] + 0.5
            t1 = min(t1, c[-1]["e"] + 0.6)
            text = " ".join(x["w"] for x in c).upper().replace("« ", "").replace(" »", "").strip("«» ")
            self.chunks.append((t0, t1, text))
        self.cache = {}

    def sprite(self, text):
        if text not in self.cache:
            self.cache[text] = to_arr(styled(text_mask(text, self.f), shadow=0.9, stroke=2, stroke_col="#101010"))
        return self.cache[text]

    def draw(self, canvas, t):
        if any(a <= t < b for a, b in self.off):
            return
        for t0, t1, text in self.chunks:
            if t0 <= t < t1:
                s = 0.92 + 0.08 * ease_out_cubic(clamp01((t - t0) / 0.08))
                paste(canvas, self.sprite(text), W / 2, self.y, scale=s)
                return


class Quote:
    """chunks: [(t0, t1, text)] shown one after the other; author line stays."""

    def __init__(self, chunks, author, y=0.50 * H, size=76, color=YELLOW):
        self.chunks, self.y = chunks, y
        f = font(ANTON, size)
        self.sp = {c[2]: to_arr(styled(text_mask(c[2], f, shear=-0.18), fill=color, shadow=0.9,
                                       stroke=2, stroke_col="#1A1400")) for c in chunks}
        self.author = to_arr(styled(text_mask("- " + author, font(ANTON, 34), shear=-0.18), fill=color, shadow=0.8))

    def draw(self, canvas, t):
        for t0, t1, text in self.chunks:
            if t0 <= t < t1:
                s = 0.9 + 0.1 * ease_out_cubic(clamp01((t - t0) / 0.1))
                sp = self.sp[text]
                paste(canvas, sp, W / 2, self.y, scale=s, opacity=fade_out(t, t1, 0.06))
                paste(canvas, self.author, W / 2, self.y + sp.shape[0] / 2 + 6, opacity=fade_out(t, t1, 0.06))
                return


class BigWord:
    def __init__(self, text, t0, t1, y=0.50 * H, size=190, gradient=None, color=RED, rot=0, shear=-0.12):
        self.t0, self.t1, self.y, self.rot = t0, t1, y, rot
        self.sp = to_arr(styled(text_mask(text, font(ANTON, size), shear=shear, spacing=-30), fill=color,
                                gradient=gradient, shadow=1.0, stroke=3, stroke_col="#120000"))

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        s = 1.35 - 0.35 * ease_out_back(clamp01((t - self.t0) / 0.16), 2.6)
        jit = 7 * math.exp(-(t - self.t0) * 14) * math.sin((t - self.t0) * 90)
        paste(canvas, self.sp, W / 2 + jit, self.y, scale=s, rot=self.rot, opacity=fade_out(t, self.t1, 0.08))


# ----------------------------------------------------------------------------- broadcast graphics
class NameTag:
    def __init__(self, name, role, t0, t1, color="#6CABDD", y=0.80 * H, x=W * 0.5):
        self.t0, self.t1, self.y, self.x = t0, t1, y, x
        fn, fr = font(ANTON, 58), font(MONT, 26)
        wn = int(max(fn.getlength(name), fr.getlength(role)) + 90)
        im = rounded(wn, 150, 22, "#0B0F17", alpha=225)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 16, 149), 8, fill=tuple(int(c * 255) for c in hex2rgb(color)) + (255,))
        d.text((44, 10), name, font=fn, fill=(255, 255, 255, 255))
        d.text((46, 98), role, font=fr, fill=(190, 198, 210, 255))
        self.sp = to_arr(gold_border(im, 22, 3))

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = ease_out_cubic(clamp01((t - self.t0) / 0.25))
        paste(canvas, self.sp, self.x - (1 - u) * 260, self.y, opacity=u * fade_out(t, self.t1))


class DatePill:
    def __init__(self, top, big, bottom, t0, t1, y=0.24 * H):
        self.t0, self.t1, self.y = t0, t1, y
        ft, fb = font(MONT, 30), font(ANTON, 96)
        w = int(max(ft.getlength(top), fb.getlength(big), ft.getlength(bottom)) + 120)
        im = rounded(w, 270, 40, "#FFFFFF", alpha=38)
        im = gold_border(im, 40, 3)
        d = ImageDraw.Draw(im)
        for txt, f, yy, col in ((top, ft, 26, (235, 235, 240, 255)), (big, fb, 62, (255, 255, 255, 255)),
                                (bottom, ft, 206, (242, 201, 76, 255))):
            d.text(((w - f.getlength(txt)) / 2, yy), txt, font=f, fill=col)
        self.sp = to_arr(im)
        self.w, self.h = w, 270

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = pop(t, self.t0)
        x0, y0 = int(W / 2 - self.w / 2), int(self.y - self.h / 2)
        if u > 0.6:  # frosted glass: blur what is behind the pill
            roi = canvas[max(0, y0):y0 + self.h, max(0, x0):x0 + self.w]
            roi[:] = cv2.GaussianBlur(roi, (0, 0), 18) * 0.75
        paste(canvas, self.sp, W / 2, self.y, scale=u, opacity=fade_out(t, self.t1))


def roundel(label, fill, ring="#FFFFFF", size=170, text_col="#FFFFFF"):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=tuple(int(c * 255) for c in hex2rgb(ring)) + (255,))
    d.ellipse((9, 9, size - 10, size - 10), fill=tuple(int(c * 255) for c in hex2rgb(fill)) + (255,))
    f = font(ANTON, int(size * 0.34))
    d.text(((size - f.getlength(label)) / 2, size * 0.27), label, font=f,
           fill=tuple(int(c * 255) for c in hex2rgb(text_col)) + (255,))
    return im


class ScoreCard:
    """events: [(t, home, away, scorer_line)]; the panel is up from t0 to t1."""

    def __init__(self, t0, t1, events, y=0.27 * H, home=("ARS", "#DB0007"), away=("MCI", "#6CABDD")):
        self.t0, self.t1, self.y, self.events = t0, t1, y, events
        panel = rounded(880, 330, 36, "#0B0F17", alpha=215)
        panel = gold_border(panel, 36, 3)
        panel.alpha_composite(roundel(*home), (40, 40))
        panel.alpha_composite(roundel(*away, text_col="#0B1F3A"), (880 - 40 - 170, 40))
        self.panel = to_arr(panel)
        self.fs = font(ANTON, 150)
        self.cache = {}

    def score_sp(self, txt):
        if txt not in self.cache:
            self.cache[txt] = to_arr(styled(text_mask(txt, self.fs), gradient=GOLD, shadow=0.8))
        return self.cache[txt]

    def line_sp(self, txt):
        k = "L" + txt
        if k not in self.cache:
            self.cache[k] = to_arr(styled(text_mask(txt, font(MONT, 34)), shadow=0.6))
        return self.cache[k]

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = pop(t, self.t0)
        op = fade_out(t, self.t1)
        paste(canvas, self.panel, W / 2, self.y, scale=u, opacity=op)
        cur = None
        for ev in self.events:
            if t >= ev[0]:
                cur = ev
        txt = f"{cur[1]} - {cur[2]}" if cur else "0 - 0"
        k = pop(t, cur[0], 0.2) if cur else 1
        paste(canvas, self.score_sp(txt), W / 2, self.y - 38, scale=u * (0.6 + 0.4 * k), opacity=op)
        if cur and cur[3]:
            paste(canvas, self.line_sp(cur[3]), W / 2, self.y + 112, scale=u, opacity=op * clamp01((t - cur[0]) / 0.15))


class GoldBadge:
    def __init__(self, big, caption, t0, t1, y=0.40 * H, size=250, gradient=GOLD, cap_y=None):
        self.t0, self.t1, self.y = t0, t1, y
        self.big = to_arr(styled(text_mask(big, font(ANTON, size)), gradient=gradient, shadow=1.0, glow="#7A4B00"))
        fc = font(MONT, 32)
        w = int(fc.getlength(caption) + 80)
        pill = rounded(w, 74, 37, "#121212", alpha=235)
        pill = gold_border(pill, 37, 3)
        ImageDraw.Draw(pill).text((40, 18), caption, font=fc, fill=(255, 255, 255, 255))
        self.cap = to_arr(pill)
        self.cap_dy = self.big.shape[0] / 2 + 10 if cap_y is None else cap_y

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        op = fade_out(t, self.t1)
        paste(canvas, self.big, W / 2, self.y, scale=pop(t, self.t0, 0.25), opacity=op)
        paste(canvas, self.cap, W / 2, self.y + self.cap_dy, scale=pop(t, self.t0 + 0.12), opacity=op)


class Stamp:
    def __init__(self, text, t0, t1, x=W / 2, y=0.42 * H, rot=-9, color=RED, size=96):
        self.t0, self.t1, self.x, self.y, self.rot = t0, t1, x, y, rot
        f = font(ANTON, size)
        tw = int(f.getlength(text))
        w, h = tw + 90, int(size * 1.55)
        im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = tuple(int(v * 255) for v in hex2rgb(color)) + (255,)
        d.rounded_rectangle((20, 20, 20 + w, 20 + h), 14, outline=c, width=12)
        d.text((20 + (w - tw) / 2, 20 + h * 0.13), text, font=f, fill=c)
        a = np.asarray(im).astype(np.float32)
        rng = np.random.default_rng(3)  # worn rubber: punch random holes in the ink
        holes = cv2.GaussianBlur((rng.random(a.shape[:2]) > 0.86).astype(np.float32), (0, 0), 1.6)
        a[..., 3] *= np.clip(1 - holes * 1.6, 0.15, 1)
        sh = cv2.GaussianBlur(a[..., 3], (0, 0), 8) * 0.5
        out = np.zeros_like(a)
        out[..., 3] = np.maximum(sh, a[..., 3])
        out[..., :3] = a[..., :3] * (a[..., 3:4] / 255.0)
        self.sp = out / 255.0
        self.sp[..., :3] = np.where(self.sp[..., 3:4] > 0, self.sp[..., :3] / np.maximum(self.sp[..., 3:4], 1e-3), 0)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = clamp01((t - self.t0) / 0.12)
        s = 2.0 - 1.0 * ease_out_cubic(u)
        paste(canvas, self.sp, self.x, self.y, scale=s, rot=self.rot, opacity=min(1, u * 1.5) * fade_out(t, self.t1))


class VotePanel:
    def __init__(self, title, t0, t1, votes, result, result_t, y=0.36 * H, n=5, yes_col="#2ECC71"):
        self.t0, self.t1, self.y, self.votes, self.result_t = t0, t1, y, votes, result_t
        panel = rounded(900, 420, 36, "#0B0F17", alpha=225)
        panel = gold_border(panel, 36, 3)
        ft = font(MONT, 34)
        ImageDraw.Draw(panel).text(((900 - ft.getlength(title)) / 2, 34), title, font=ft, fill=(255, 255, 255, 255))
        self.panel = to_arr(panel)
        self.n = n
        self.off = to_arr(roundel("?", "#2A2F3A", ring="#596273", size=130))
        self.on = to_arr(roundel("OUI", yes_col, ring="#FFFFFF", size=130))
        self.res = to_arr(styled(text_mask(result, font(ANTON, 170)), gradient=GOLD, shadow=1.0, glow="#7A4B00"))

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        op = fade_out(t, self.t1)
        u = pop(t, self.t0)
        paste(canvas, self.panel, W / 2, self.y, scale=u, opacity=op)
        if t >= self.result_t:
            paste(canvas, self.res, W / 2, self.y + 50, scale=pop(t, self.result_t, 0.25), opacity=op)
            return
        for i in range(self.n):
            x = W / 2 + (i - (self.n - 1) / 2) * 160
            lit = i < len(self.votes) and t >= self.votes[i]
            sp = self.on if lit else self.off
            s = pop(t, self.votes[i], 0.2) if lit else 1.0
            paste(canvas, sp, x, self.y + 60, scale=u * s, opacity=op)


def shield_sprite(size=180):
    w, h = size, int(size * 1.15)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.polygon([(w * 0.5, 0), (w, h * 0.16), (w * 0.94, h * 0.62), (w * 0.5, h), (w * 0.06, h * 0.62), (0, h * 0.16)],
              fill=255)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste(vgrad(w, h, GOLD).convert("RGBA"), (0, 0), m)
    inner = m.filter(ImageFilter.MinFilter(17))
    im.paste(vgrad(w, h, ("#3A2A06", "#1C1404")).convert("RGBA"), (0, 0), inner)
    f = font(ANTON, int(size * 0.62))
    ImageDraw.Draw(im).text(((w - f.getlength("?")) / 2, h * 0.12), "?", font=f, fill=(242, 201, 76, 255))
    return im


def portrait(path, size=300):
    """Round portrait in a gold ring."""
    src = Image.open(path).convert("RGB")
    s = min(src.size)
    src = src.crop(((src.width - s) // 2, (src.height - s) // 2, (src.width + s) // 2, (src.height + s) // 2))
    src = src.resize((size - 24, size - 24), Image.LANCZOS)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ring = vgrad(size, size, GOLD).convert("RGBA")
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    im.paste(ring, (0, 0), m)
    m2 = Image.new("L", (size - 24, size - 24), 0)
    ImageDraw.Draw(m2).ellipse((0, 0, size - 25, size - 25), fill=255)
    im.paste(src, (12, 12), m2)
    return im


class Mystery:
    """The suspense card (on DarkBG): shield '?', a two-line question (white / gold), the portrait with
    a name pill, a typing bubble, and a '?' card next to it."""

    def __init__(self, t0, t1, line1, line2, face, name, right_label="?", y=0.40 * H):
        self.t0, self.t1, self.y = t0, t1, y
        self.shield = to_arr(shield_sprite(210))
        f1, f2 = font(MONT, 50), font(MONT, 50)
        self.l1 = to_arr(styled(text_mask(line1, f1), shadow=0.6))
        self.l2 = to_arr(styled(text_mask(line2, f2), fill="#F2C94C", shadow=0.6))
        self.face = to_arr(portrait(face, 400))
        fn = font(ANTON, 50)
        pill = rounded(int(fn.getlength(name) + 70), 80, 40, "#F2C94C")
        ImageDraw.Draw(pill).text((35, 6), name, font=fn, fill=(20, 16, 4, 255))
        self.pill = to_arr(pill)
        card = rounded(300, 400, 30, "#1B1F27", alpha=240)
        card = gold_border(card, 30, 4)
        fq = font(ANTON, 210)
        ImageDraw.Draw(card).text(((300 - fq.getlength(right_label)) / 2, 60), right_label, font=fq,
                                  fill=(242, 201, 76, 255))
        self.card = to_arr(card)
        bub = rounded(210, 116, 50, "#FFFFFF")
        self.bubble = to_arr(bub)
        self.dot = to_arr(roundel("", "#333333", ring="#333333", size=28))

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        op = fade_out(t, self.t1)
        y = self.y
        paste(canvas, self.shield, W / 2, y - 470, scale=pop(t, self.t0), opacity=op)
        paste(canvas, self.l1, W / 2, y - 290, scale=pop(t, self.t0 + 0.08), opacity=op)
        paste(canvas, self.l2, W / 2, y - 225, scale=pop(t, self.t0 + 0.14), opacity=op)
        paste(canvas, self.face, W * 0.31, y + 60, scale=pop(t, self.t0 + 0.2), opacity=op)
        paste(canvas, self.pill, W * 0.31, y + 275, scale=pop(t, self.t0 + 0.28), opacity=op)
        paste(canvas, self.card, W * 0.73, y + 60, scale=pop(t, self.t0 + 0.4), opacity=op)
        tb = self.t0 + 0.55
        if t >= tb:
            paste(canvas, self.bubble, W * 0.49, y - 110, scale=pop(t, tb), opacity=op)
            for i in range(3):
                ph = (t - tb) * 6 - i * 0.9
                dy = -10 * max(0, math.sin(ph))
                paste(canvas, self.dot, W * 0.49 + (i - 1) * 50, y - 110 + dy, opacity=op)


class MicCard:
    def __init__(self, t0, t1, y=0.38 * H):
        self.t0, self.t1, self.y = t0, t1, y
        s = 420
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        m = Image.new("L", (s, s), 0)
        d = ImageDraw.Draw(m)
        d.rounded_rectangle((150, 30, 270, 250), 60, fill=255)
        d.arc((105, 120, 315, 310), 0, 180, fill=255, width=22)
        d.rectangle((199, 305, 221, 365), fill=255)
        d.rounded_rectangle((140, 360, 280, 384), 12, fill=255)
        im.paste(vgrad(s, s, GOLD).convert("RGBA"), (0, 0), m)
        self.sp = to_arr(styled(m, gradient=GOLD, shadow=0.9, glow="#7A4B00"))

    def draw(self, canvas, t):
        if self.t0 <= t < self.t1:
            paste(canvas, self.sp, W / 2, self.y, scale=pop(t, self.t0), opacity=fade_out(t, self.t1))


class ArchiveTag:
    def __init__(self, text, t0, t1, y=0.155 * H):
        self.t0, self.t1, self.y = t0, t1, y
        f = font(MONT, 30)
        im = rounded(int(f.getlength(text) + 70), 64, 32, "#000000", alpha=200)
        d = ImageDraw.Draw(im)
        d.ellipse((22, 23, 40, 41), fill=(232, 20, 27, 255))
        d.text((52, 14), text, font=f, fill=(255, 255, 255, 255))
        self.sp = to_arr(im)

    def draw(self, canvas, t):
        if self.t0 <= t < self.t1:
            paste(canvas, self.sp, W / 2, self.y, opacity=clamp01((t - self.t0) / 0.1) * fade_out(t, self.t1))


# ----------------------------------------------------------------------------- backgrounds & texture
class DarkBG:
    """Charcoal with fine texture, two slow dark-red light streaks and a vignette."""

    def __init__(self, seed=0, tint="#5A0A0A"):
        rng = np.random.default_rng(seed)
        base = np.full((H, W, 3), 0.055, np.float32)
        noise = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 1.2)
        base += (noise[..., None] - 0.5) * 0.05
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.base, self.xx, self.yy = base, xx, yy
        self.tint = np.array(hex2rgb(tint), np.float32)
        d = ((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.7)) ** 2
        self.vig = np.clip(1.15 - d, 0.35, 1)[..., None]

    def frame(self, u):
        off = u * 140
        s1 = np.exp(-(((self.xx * 0.55 + self.yy * 0.45) - (W * 0.9 + off)) / 110) ** 2)
        s2 = np.exp(-(((self.xx * 0.55 + self.yy * 0.45) - (W * 1.45 + off * 0.6)) / 70) ** 2)
        img = self.base + (s1 * 0.55 + s2 * 0.35)[..., None] * self.tint
        return np.clip(img * self.vig, 0, 1)


class Grain:
    def __init__(self, t0, t1, amount=0.06, vignette=0.35):
        rng = np.random.default_rng(11)
        self.noise = [(rng.random((H // 2, W // 2)).astype(np.float32) - 0.5) for _ in range(6)]
        self.t0, self.t1, self.amount = t0, t1, amount
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        self.vig = (1 - vignette * np.clip(d - 0.25, 0, 1))[..., None]

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        n = cv2.resize(self.noise[int(t * 24) % 6], (W, H), interpolation=cv2.INTER_NEAREST)
        canvas[:] = np.clip(canvas * self.vig + n[..., None] * self.amount, 0, 1)


class Watermark:
    def __init__(self, path, size=96, x=W - 92, y=110, opacity=0.85):
        im = Image.open(path).convert("RGBA")
        im.thumbnail((size, size), Image.LANCZOS)
        self.sp, self.x, self.y, self.op = to_arr(im), x, y, opacity

    def draw(self, canvas, t):
        paste(canvas, self.sp, self.x, self.y, opacity=self.op)


# ----------------------------------------------------------------------------- impact layer (v2)
class PunchSubs(StorySubs):
    """Bigger captions where key words take a colour (yellow = names/numbers, red = the row),
    each chunk slams in from 1.3x with a small overshoot."""

    def __init__(self, words, hl, off=(), y=0.665 * H, size=80, max_words=3):
        super().__init__(words, off=off, y=y, size=size, max_words=max_words)
        self.hl, self.size = hl, size

    def sprite(self, text):
        if text not in self.cache:
            f = self.f
            toks = text.split(" ")
            gap = f.getlength(" ")
            widths = [f.getlength(w) for w in toks]
            asc, desc = f.getmetrics()
            pad = 34
            w = int(sum(widths) + gap * (len(toks) - 1) + 2 * pad)
            h = asc + desc + 2 * pad
            mask = Image.new("L", (w, h), 0)
            colour = Image.new("RGBA", (w, h), (255, 255, 255, 255))
            dm, dc = ImageDraw.Draw(mask), ImageDraw.Draw(colour)
            x = pad
            for tok, tw in zip(toks, widths):
                c = self.hl.get(tok.strip(",.?!:;«» ").upper())
                dm.text((x, pad), tok, font=f, fill=255)
                if c:
                    dc.rectangle((x - 2, 0, x + tw + 2, h), fill=tuple(int(v * 255) for v in hex2rgb(c)) + (255,))
                x += tw + gap
            out = styled(mask, shadow=1.0, stroke=4, stroke_col="#050505")
            body = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            body.paste(colour, (0, 0), mask)
            out.alpha_composite(body)
            self.cache[text] = to_arr(out)
        return self.cache[text]

    def draw(self, canvas, t):
        if any(a <= t < b for a, b in self.off):
            return
        for t0, t1, text in self.chunks:
            if t0 <= t < t1:
                s = 1.3 - 0.3 * ease_out_back(clamp01((t - t0) / 0.12), 2.2)
                paste(canvas, self.sprite(text), W / 2, self.y, scale=s)
                return


class Punch:
    """The 'grave impact' hit: zoom punch 1+z -> 1, RGB split and a white flash, all decaying."""

    def __init__(self, t, zoom=0.14, dur=0.3, rgb=16, flash=0.4, color="#FFFFFF"):
        self.t, self.z, self.dur, self.rgb, self.flash = t, zoom, dur, rgb, flash
        self.col = np.array(hex2rgb(color), np.float32)

    def draw(self, canvas, t):
        k = (t - self.t) / self.dur
        if not 0 <= k < 1:
            return
        e = (1 - k) ** 3
        z = 1 + self.z * e
        img = cv2.resize(canvas, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR)
        y0, x0 = (img.shape[0] - H) // 2, (img.shape[1] - W) // 2
        img = img[y0:y0 + H, x0:x0 + W]
        d = int(self.rgb * e)
        if d:
            img = img.copy()
            img[..., 0] = np.roll(img[..., 0], d, 1)
            img[..., 2] = np.roll(img[..., 2], -d, 1)
        a = self.flash * max(0.0, 1 - k / 0.35)
        canvas[:] = img * (1 - a) + self.col * a


class Spotlight:
    """Freeze-frame evidence: everything outside the circle goes dark and grey, a red ring draws
    itself around the zone, and a red arrow drops onto it."""

    def __init__(self, t0, t1, cx, cy, r, label=None):
        self.t0, self.t1, self.cx, self.cy, self.r = t0, t1, cx, cy, r
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        self.out = np.clip((d - r) / 40, 0, 1)[..., None]
        self.lab = to_arr(styled(text_mask(label, font(ANTON, 70)), fill=RED, stroke=4, stroke_col="#FFFFFF",
                                 shadow=0.9)) if label else None
        a = Image.new("RGBA", (120, 150), (0, 0, 0, 0))
        ImageDraw.Draw(a).polygon([(35, 0), (85, 0), (85, 80), (118, 80), (60, 148), (2, 80), (35, 80)],
                                  fill=(232, 20, 27, 255), outline=(255, 255, 255, 255), width=5)
        self.arrow = to_arr(a)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        u = ease_out_cubic(clamp01((t - self.t0) / 0.25))
        g = canvas @ np.array([0.299, 0.587, 0.114], np.float32)
        dim = (g[..., None] * 0.35) * np.ones(3, np.float32)
        m = self.out * u
        canvas[:] = canvas * (1 - m) + dim * m
        k = clamp01((t - self.t0 - 0.1) / 0.3)
        if k > 0:
            ring = np.zeros((H, W), np.uint8)
            cv2.ellipse(ring, (int(self.cx), int(self.cy)), (int(self.r), int(self.r)), -90, 0, 360 * k, 255, 12,
                        cv2.LINE_AA)
            glow = cv2.GaussianBlur(ring, (0, 0), 10).astype(np.float32) / 255 * 0.8
            ring = ring.astype(np.float32) / 255
            red = np.array(hex2rgb(RED), np.float32)
            canvas[:] = canvas * (1 - glow[..., None]) + red * glow[..., None]
            canvas[:] = canvas * (1 - ring[..., None]) + red * ring[..., None]
        ta = self.t0 + 0.35
        if t >= ta:
            drop = (1 - ease_out_back(clamp01((t - ta) / 0.2), 2.0)) * 120
            bob = 8 * math.sin((t - ta) * 9)
            paste(canvas, self.arrow, self.cx, self.cy - self.r - 90 - drop + bob)
            if self.lab is not None:
                paste(canvas, self.lab, self.cx, self.cy - self.r - 210, scale=pop(t, ta + 0.05))


class RedPulse:
    """Heartbeat red vignette on the edges (tension)."""

    def __init__(self, t0, t1, bpm=100, strength=0.55):
        self.t0, self.t1, self.bpm, self.s = t0, t1, bpm, strength
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        self.edge = np.clip(d - 0.45, 0, 1)[..., None] ** 1.2
        self.red = np.array(hex2rgb("#B00010"), np.float32)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        ph = ((t - self.t0) * self.bpm / 60) % 1
        beat = math.exp(-ph * 7) + 0.6 * math.exp(-max(0, ph - 0.18) * 9) * (ph > 0.18)
        a = self.s * (0.45 + 0.55 * min(1, beat)) * min(clamp01((t - self.t0) / 0.15), clamp01((self.t1 - t) / 0.15))
        m = self.edge * a
        canvas[:] = canvas * (1 - m) + self.red * m


class Glitch:
    """Digital glitch: horizontal slices shifted, RGB split, for dur seconds."""

    def __init__(self, t, dur=0.22, seed=5):
        self.t, self.dur, self.seed = t, dur, seed

    def draw(self, canvas, t):
        k = (t - self.t) / self.dur
        if not 0 <= k < 1:
            return
        rng = np.random.default_rng(self.seed + int(t * 60))
        img = canvas.copy()
        for _ in range(7):
            y0 = int(rng.integers(0, H - 40))
            h = int(rng.integers(12, 90))
            img[y0:y0 + h] = np.roll(img[y0:y0 + h], int(rng.integers(-70, 70)), 1)
        d = int(18 * (1 - k))
        img[..., 0] = np.roll(img[..., 0], d, 1)
        img[..., 2] = np.roll(img[..., 2], -d, 1)
        canvas[:] = img
