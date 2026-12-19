"""'Métiers rares' look: only the clips and the captions, nothing else on screen.

MetierSubs  one line of 2-4 words, uppercase, Montserrat ExtraBold, white with a thick black outline
            and a light shadow, key words in yellow #FFD400, 0.1 s pop, at ~30 % of the height
            (the sky: the bottom of the frame is the grave and the TikTok interface).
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


def caption(text, keys=(), size=74, stroke=9):
    """RGBA float sprite of one caption line; words (or groups) listed in keys are yellow."""
    f = _font(size)
    text = text.upper()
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
    low: [(t0, t1)] ranges where the subject is at the top, the captions go down to 58 %."""

    def __init__(self, lines, keys=(), y=0.30 * H, low=(), y_low=0.58 * H):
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
