"""Simple white captions (driveway sealing concept, look of @thesealcoatinguys).

SimpleSubs  one chunk (1-2 words) at a time, uppercase Montserrat ExtraBold, plain white, small, in the middle
            of the frame. Very light 3D: a thin dark-grey thickness of a few pixels towards the bottom right,
            a hairline dark edge and a small soft shadow. No animation: the words just follow one another.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from engine import W, H, paste
from fx_artisan import XB


def simple_caption(text, size=66, depth=5, max_w=860, shadow_a=0.55, edge=2, upper=True):
    text = (text.upper() if upper else text.lower()).rstrip(".,;:")
    f = ImageFont.truetype(XB, size)
    while f.getlength(text) > max_w:
        f = ImageFont.truetype(XB, f.size - 2)
    pad = 34
    asc, desc = f.getmetrics()
    w, h = int(f.getlength(text)) + 2 * pad, asc + desc + 2 * pad
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    for i in range(depth + 1):                                   # the whole volume + hairline edge
        d.text((pad + i * 0.6, pad + i), text, font=f, fill=255, stroke_width=edge)
    shadow = Image.new("L", (w, h), 0)
    shadow.paste(mask, (3, 6))
    shadow = shadow.filter(ImageFilter.GaussianBlur(7 if edge < 4 else 10)).point(lambda v: int(v * shadow_a))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste((0, 0, 0, 255), (0, 0), shadow)
    im.alpha_composite(Image.composite(Image.new("RGBA", (w, h), (24, 25, 29, 255)), Image.new("RGBA", (w, h), (24, 25, 29, 0)), mask))
    d = ImageDraw.Draw(im)
    for i in range(depth, 0, -1):                                # thickness, lighter near the face
        g = 118 - 11 * i
        d.text((pad + i * 0.6, pad + i), text, font=f, fill=(g, g + 1, g + 5, 255))
    d.text((pad, pad), text, font=f, fill=(255, 255, 255, 255))
    a = np.asarray(im).astype(np.float32) / 255.0
    return a


class SimpleSubs:
    def __init__(self, chunks, y=0.5 * H, size=66, strong=False, upper=True):
        self.y = y
        k = dict(shadow_a=1.0, edge=4) if strong else {}         # strong: white paint behind the words
        self.items = [(t0, t1, simple_caption(txt, size, upper=upper, **k)) for t0, t1, txt in chunks]

    def draw(self, canvas, t):
        for t0, t1, sp in self.items:
            if t0 <= t < t1:
                return paste(canvas, sp, W / 2, self.y)
