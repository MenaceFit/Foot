"""'Artisan + client' look (craft TikToks: potter, rug cleaner, grave cleaner).

chunk2      captions of 1-2 words, cut on punctuation; a short function word goes with the next word,
            a number keeps its unit ("80 EUROS", "DE 79 ANS").
ColorSubs   one chunk at a time, uppercase Montserrat ExtraBold, white with a thick black outline,
            the main word in colour (yellow, green, pink, cyan in turn), 0.08 s pop, low in the frame.
HookBanner  white rounded box at the top during the hook, black text on 1-2 lines with emojis
            after the last word (PNG, e.g. frames taken from an emoji pack).
"""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine import W, H, clamp01, ease_out_back, paste

XB = "/home/user/Foot/assets/fonts/Montserrat-ExtraBold.ttf"
COLORS = [(255, 212, 0), (57, 231, 95), (255, 62, 165), (47, 217, 255)]
WEAK = {"le", "la", "les", "l'", "un", "une", "des", "du", "de", "d'", "ma", "mon", "mes", "sa", "son",
        "ses", "ta", "ton", "tes", "ce", "cet", "cette", "en", "à", "au", "aux", "et", "pour", "sur",
        "dans", "par", "qui", "que", "il", "elle", "je", "on", "ne", "me", "te", "se", "lui", "y", "c'",
        "pas", "plus", "puis", "sauf", "parce", "vous", "tu", "ça", "si"}


@lru_cache(maxsize=16)
def _font(path, size):
    return ImageFont.truetype(path, size)


def _bare(w):
    return w.lower().strip(",.?!:;«»\"")


def _num(w):
    return _bare(w).replace(" ", "").isdigit()


def chunk2(words, gap=0.35, hold=0.5):
    """words: [{"w","s","e"}] -> [(t0, t1, text)] with 1-2 words per chunk."""
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        content = any(_bare(x["w"]) not in WEAK for x in cur)
        if nxt is None or w["w"][-1:] in ".,?!:;" or nxt["s"] - w["e"] > gap:
            brk = True
        elif _num(w["w"]):
            brk = False  # keep the unit with its number
        elif not content:
            brk = len(cur) >= 4  # function words wait for the word they introduce
        else:
            brk = len(cur) >= 2 or _bare(nxt["w"]) in WEAK
        if brk:
            groups.append(cur)
            cur = []
    out = []
    for i, g in enumerate(groups):
        t0 = g[0]["s"]
        t1 = groups[i + 1][0]["s"] if i + 1 < len(groups) else g[-1]["e"] + hold
        out.append((t0, min(t1, g[-1]["e"] + hold), " ".join(x["w"] for x in g)))
    return out


def _key_word(words):
    """Index of the word drawn in colour: the longest one that is not a function word."""
    best, bl = None, -1
    for i, w in enumerate(words):
        b = _bare(w)
        if b in WEAK and len(words) > 1:
            continue
        L = 4 if _num(w) else len(b)
        if L > bl:
            best, bl = i, L
    return best


def color_caption(text, color, size=84, stroke=10, max_w=960):
    text = text.upper()
    words = text.split(" ")
    while size > 50 and _font(XB, size).getlength(text) + 2 * stroke > max_w:
        size -= 2
    f = _font(XB, size)
    pad = stroke + 24
    w = int(f.getlength(text) + 2 * pad)
    asc, desc = f.getmetrics()
    h = asc + desc + 2 * pad
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).text((pad, pad), text, font=f, stroke_width=stroke, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (3, 7), sh)
    d = ImageDraw.Draw(im)
    d.text((pad, pad), text, font=f, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    k = _key_word(words)
    if k is not None and color is not None:
        x = pad + f.getlength(" ".join(words[:k]) + (" " if k else ""))
        d.text((x, pad), words[k], font=f, fill=(*color, 255))
    return np.asarray(im).astype(np.float32) / 255.0


class ColorSubs:
    def __init__(self, chunks, y=0.78 * H, plain=()):
        """plain: texts drawn all white (no coloured word)."""
        self.chunks, self.y = chunks, y
        self.sp = {}
        for i, (_, _, txt) in enumerate(chunks):
            col = None if txt in plain else COLORS[i % len(COLORS)]
            self.sp[i] = color_caption(txt, col)

    def draw(self, canvas, t):
        for i, (t0, t1, _) in enumerate(self.chunks):
            if t0 <= t < t1:
                k = clamp01((t - t0) / 0.08)
                paste(canvas, self.sp[i], W / 2, self.y, scale=0.85 + 0.15 * ease_out_back(k, 2.0))
                return


def banner(lines, emojis=(), size=64, pad_x=30, pad_y=16, radius=26):
    """White rounded box, black text lines centred, emoji PNGs after the last line."""
    f = _font(XB, size)
    asc, desc = f.getmetrics()
    lh = asc + desc
    es = int(lh * 1.15)
    ems = [Image.open(p).convert("RGBA") for p in emojis]
    ems = [e.crop(e.getchannel("A").getbbox()).resize((es, es), Image.LANCZOS) for e in ems]
    widths = [f.getlength(l) for l in lines]
    widths[-1] += sum(es + 8 for _ in ems)
    bw, bh = int(max(widths) + 2 * pad_x), int(lh * len(lines) + 2 * pad_y)
    im = Image.new("RGBA", (bw + 20, bh + 20), (0, 0, 0, 0))
    shadow = Image.new("L", im.size, 0)
    ImageDraw.Draw(shadow).rounded_rectangle((10, 14, 10 + bw, 14 + bh), radius, fill=110)
    im.paste((0, 0, 0, 255), (0, 0), shadow.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 10 + bw, 10 + bh), radius, fill=(255, 255, 255, 255))
    for i, l in enumerate(lines):
        x = 10 + (bw - widths[i]) / 2
        y = 10 + pad_y + i * lh
        d.text((x, y), l, font=f, fill=(0, 0, 0, 255))
        if i == len(lines) - 1:
            ex = x + f.getlength(l) + 8
            for e in ems:
                im.alpha_composite(e, (int(ex), int(y + (lh - es) / 2 + 2)))
                ex += es + 8
    return np.asarray(im).astype(np.float32) / 255.0


class HookBanner:
    def __init__(self, lines, emojis, t0, t1, y=0.115 * H):
        self.sp, self.t0, self.t1, self.y = banner(lines, emojis), t0, t1, y

    def draw(self, canvas, t):
        if self.t0 <= t < self.t1:
            k = clamp01((t - self.t0) / 0.12)
            paste(canvas, self.sp, W / 2, self.y, scale=0.9 + 0.1 * ease_out_back(k, 2.0))
