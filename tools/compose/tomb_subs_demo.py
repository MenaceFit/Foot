"""8 s demo of the 'Métiers rares' captions on the grave cleaner clips (hook of the script, no voice).

Usage: python tomb_subs_demo.py WORK_DIR OUT.mp4   (STILLS=1.0,... -> check frames)
WORK_DIR/sh/s1..s5.mp4: 1080x1920 cuts, already mirrored and with the names blurred (not in the repo).
"""
import os, sys

sys.path.insert(0, os.path.dirname(__file__))
from engine import Scene, Clip, Video, Flash
from fx_metiers import MetierSubs

work, out = sys.argv[1], sys.argv[2]
C = lambda n: Clip(os.path.join(work, "sh", n + ".mp4"), z0=1.0, z1=1.04)
lines = [(0.0, 0.9, "Une vieille dame"), (0.9, 1.6, "lui a donné"), (1.6, 2.5, "5 000 euros"),
         (2.5, 3.2, "pour nettoyer"), (3.2, 4.2, "une seule tombe."), (4.2, 5.1, "Et quand il a lu"),
         (5.1, 6.3, "le nom gravé dessus…"), (6.3, 8.0, "il a lâché sa brosse.")]
scenes = [Scene(0.0, 1.6, C("s1")), Scene(1.6, 3.2, C("s2")), Scene(3.2, 5.1, C("s3")),
          Scene(5.1, 6.3, C("s4"), trans_in="zoom_in", trans_dur=0.13), Scene(6.3, 8.0, C("s5"))]
overlays = [Flash(1.6, "#FFFFFF", 0.07, 0.8),
            MetierSubs(lines, keys=("5 000 euros", "une seule tombe"))]
video = Video(scenes, overlays, 8.0)
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
video.render(out)
print("done", out)
