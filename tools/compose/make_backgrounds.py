"""Exports the two animated gradient backgrounds as seamless 10 s loops (1080x1920, 30 fps).
Usage: python make_backgrounds.py OUT_DIR"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import Scene, Video

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for name, pal in (("bg_bleu", "blue"), ("bg_vert", "green")):
    Video([Scene(0, 10, pal)], [], 10).render(os.path.join(out, name + ".mp4"))
    print(name)
