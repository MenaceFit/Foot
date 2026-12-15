"""Original 3 s cold open on a red background: our player cutout pops in, the 3D keyword (red
palette) lands above it, subtitles one word at a time, all with our own sounds.
Not a copy of any other creator's intro: it reuses only our own assets and the DA rules (§15).

Usage: python intro_red.py WORK_DIR OUT.mp4
WORK_DIR needs: voice.wav, voice.words.json, kw_red/ (keyword PNG sequence, red palette),
cut/player.png (player cutout)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import W, H, Scene, Cutout, Seq, Subtitles, Video, mix, ROOT

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
A = lambda *p: os.path.join(ROOT, "assets", *p)
END = 3.0

words = [w for w in json.load(open(J("voice.words.json"))) if w["s"] < END]
for w in words:
    w["e"] = min(w["e"], END)

scenes = [Scene(0, END, "red", [
    Cutout(J("cut", "player.png"), x=W / 2, y=H * 0.68, height=H * 0.56, anim="pop_rot", t_in=0.15,
           dur=0.3, shadow=True, float_amp=5),
])]
overlays = [
    Seq(J("kw_red", "kw_pourquoi", "f_*.png"), 0.0, END, W / 2, H * 0.27, fit_w=W * 0.80, pop_in=True),
    Subtitles(words, colors={"pourquoi": "#FFFFFF"}),
]
video = Video(scenes, overlays, END)
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=J("voice.wav"), sfx=[(A("sfx", "pop.wav"), 0.15, -9), (A("sfx", "sparkle.wav"), 0.0, -11)])
video.render(out, audio)
print("done", out)
