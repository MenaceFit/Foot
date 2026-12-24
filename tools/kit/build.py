"""Builds the self-contained generator page (3D words + suit mascot + subtitles, MP4 / PNG export).

Usage: python build.py OUT.html MP4_MUXER.js      (npm i mp4-muxer -> node_modules/mp4-muxer/build/mp4-muxer.js)
Needs tools/text3d/dist/t3d.js, built from your own Text3D Studio (tools/text3d/build.mjs).
"""
import base64, io, json, os, sys
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, "..", "..")
R = lambda *p: open(os.path.join(root, *p), "rb").read()
b64 = lambda b: base64.b64encode(b).decode()
buf = io.BytesIO()
Image.open(io.BytesIO(R("assets/character/mascot_bust.png"))).save(buf, "WEBP", quality=93, method=6)
js = lambda s: s.replace("</script", "<\\/script")
page = open(os.path.join(here, "generateur.html"), encoding="utf-8").read()
for k, v in {"FREDOKA": b64(R("assets/fonts/FredokaOne-Regular.ttf")),
             "MONTSERRAT": b64(R("assets/fonts/Montserrat-ExtraBold.ttf")),
             "T3D": js(R("tools/text3d/dist/t3d.js").decode()),
             "MUXER": js(open(sys.argv[2], encoding="utf-8").read()),
             "PRESETS": json.dumps(json.loads(R("tools/text3d/presets/keywords_iphone.json")), ensure_ascii=False),
             "BUST": b64(buf.getvalue())}.items():
    page = page.replace(f"@@{k}@@", v)
open(sys.argv[1], "w", encoding="utf-8").write(page)
print(sys.argv[1], len(page) // 1024, "KB")
