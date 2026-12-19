"""'Métiers rares' look: only the clips and the captions, nothing else on screen.

MetierSubs  one line of 2-4 words, uppercase, Montserrat ExtraBold, white with a thick black outline
            and a light shadow, key words in yellow #FFD400, 0.1 s pop, low in the frame (~64 % of
            the height, just above the TikTok caption and buttons).
"""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine import W, H, clamp01, ease_out_back, paste

FONT = "/home/user/Foot/assets/fonts/Montserrat-ExtraBold.ttf"
YELLOW = (255, 212, 0, 255)


@lru_cache(maxsize=8)
def _font(size):
    return ImageFont.truetype(FONT, size)


def caption(text, keys=(), size=74, stroke=9, max_w=920):
    """RGBA float sprite of one caption line; words (or groups) listed in keys are yellow.
    A line wider than max_w px gets a smaller font so it stays inside the frame."""
    text = text.upper()
    while size > 48 and _font(size).getlength(text) + 2 * stroke > max_w:
        size -= 2
    f = _font(size)
    spans = []  # (start, end) char ranges in yellow
    for k in keys:
        i = text.find(k.upper())
        if i >= 0:
            spans.append((i, i + len(k)))
    pad = stroke + 24
    w = int(f.getlength(text) + 2 * pad)
    asc, desc = f.getmetrics()
    h = asc + desc + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).text((pad, pad), text, font=f, stroke_width=stroke, fill=255)
    sh = sh.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.45))
    im.paste((0, 0, 0, 255), (4, 8), sh)
    d = ImageDraw.Draw(im)
    d.text((pad, pad), text, font=f, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    for a, b in spans:  # redraw the key words in yellow over the white fill
        x = pad + f.getlength(text[:a])
        d.text((x, pad), text[a:b], font=f, fill=YELLOW)
    return np.asarray(im).astype(np.float32) / 255.0


class MetierSubs:
    """lines: [(t0, t1, text)] (t1 = next line start); keys: words to show in yellow;
    low: [(t0, t1)] ranges where the subject sits low, the captions go up to 30 %."""

    def __init__(self, lines, keys=(), y=0.64 * H, low=(), y_low=0.30 * H):
        self.lines, self.y, self.low, self.y_low = lines, y, low, y_low
        self.sp = {txt: caption(txt, keys) for _, _, txt in lines}

    def draw(self, canvas, t):
        for t0, t1, txt in self.lines:
            if t0 <= t < t1:
                k = clamp01((t - t0) / 0.1)
                s = 0.8 + 0.2 * ease_out_back(k, 2.0)
                y = self.y_low if any(a <= t < b for a, b in self.low) else self.y
                paste(canvas, self.sp[txt], W / 2, y, scale=s)
                return


class ZoomPunch:
    """Zoom 110 % -> 100 % over 4 frames on a cut (with a short whoosh in the mix)."""

    def __init__(self, t, zoom=0.10, dur=4 / 30):
        self.t, self.z, self.dur = t, zoom, dur

    def draw(self, canvas, t):
        k = (t - self.t) / self.dur
        if 0 <= k < 1:
            import cv2
            z = 1 + self.z * (1 - k)
            img = cv2.resize(canvas, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR)
            y0, x0 = (img.shape[0] - H) // 2, (img.shape[1] - W) // 2
            canvas[:] = img[y0:y0 + H, x0:x0 + W]


class FadeBlack:
    """Dip to black centred on t (total dur), or a fade-out to the end when end=True."""

    def __init__(self, t, dur=5 / 30, end=False):
        self.t, self.dur, self.end = t, dur, end

    def draw(self, canvas, t):
        if self.end:
            if t >= self.t:
                canvas *= max(0.0, 1 - (t - self.t) / self.dur)
            return
        k = abs(t - self.t) / (self.dur / 2)
        if k < 1:
            canvas *= k


WEAK = {"le", "la", "les", "l'", "un", "une", "des", "du", "de", "d'", "ma", "mon", "mes", "sa", "son",
        "ses", "ta", "ton", "tes", "ce", "cet", "cette", "en", "à", "au", "aux", "et", "pour", "sur",
        "dans", "par", "m'a", "j'ai", "qu'il", "qui", "que", "il", "elle", "je", "on", "ne", "n'a"}


def sub_lines(words, max_words=4, gap=0.28):
    """Caption lines of 2-4 words cut on punctuation and pauses, never between a number and its unit."""
    merged = []
    for w in words:  # a lone "?" or "!" token sticks to the previous word
        if merged and w["w"].strip() in ("?", "!", "?!"):
            merged[-1] = dict(merged[-1], w=merged[-1]["w"] + " " + w["w"].strip(), e=w["e"])
        else:
            merged.append(dict(w))
    words = merged
    lines, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        num = w["w"].rstrip(",.").replace(" ", "").isdigit()
        brk = nxt is None or w["w"][-1:] in ".,?!:;" or (nxt["s"] - w["e"]) > gap or len(cur) >= max_words
        if len(cur) == 3 and nxt and len(nxt["w"]) > 3 and w["w"][-1:] not in ".,?!":
            brk = True
        if num and nxt and w["w"][-1:] not in ".,":
            brk = False
        if brk:
            lines.append(cur)
            cur = []
    # never end a line on an article, pronoun or preposition: push it onto the next line
    for i in range(len(lines) - 1):
        while len(lines[i]) > 1 and lines[i][-1]["w"].lower() in WEAK and len(lines[i + 1]) < 5:
            lines[i + 1].insert(0, lines[i].pop())
    out = []
    for i, c in enumerate(lines):
        t0 = c[0]["s"]
        t1 = lines[i + 1][0]["s"] if i + 1 < len(lines) else c[-1]["e"] + 0.6
        t1 = min(t1, c[-1]["e"] + 0.7)
        out.append((t0, t1, " ".join(x["w"] for x in c)))
    return out
