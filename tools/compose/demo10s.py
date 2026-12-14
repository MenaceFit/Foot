"""10 s demo of the look: B-roll + 3D keyword, mascot on gradients, cutout + money emoji,
green flash + ding, red-glow mascot, pixel reveal + exploding-head emoji, one-word subtitles.

Usage: python demo10s.py WORK_DIR OUT.mp4
WORK_DIR must contain:
  voice.wav, voice.words.json          (tools/voice/tts.py + tighten.py, or your own voice + whisper)
  kw/kw_pourquoi, kw/kw_officiel, kw/kw_200m   (Text3D Studio PNG sequences, tools/text3d/render.mjs)
  emoji/<name>/f_*.png                 (decoded from the animated emoji pack)
  broll/player_run.png, player_celebrate.png, stadium.png, ball_grass.png (or .mp4 clips)
  cut/player.png, cut/ball.png         (cutouts with alpha)
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import (W, H, Scene, Cutout, Seq, Subtitles, Flash, ZoomBlur, Still, Clip, Video, mix, ROOT)

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
A = lambda *p: os.path.join(ROOT, "assets", *p)

words = json.load(open(J("voice.words.json")))
# split multi-word tokens ("200 millions") so the subtitle stays one word at a time
split = []
for w in words:
    parts = w["w"].split()
    d = (w["e"] - w["s"]) / len(parts)
    for i, p in enumerate(parts):
        split.append({"w": p, "s": round(w["s"] + i * d, 3), "e": round(w["s"] + (i + 1) * d, 3)})
words = split
T = {}
for w in words:  # first time each word is said
    T.setdefault(w["w"].lower().strip(",.?!:"), w["s"])
END = 10.0


def broll(name, **kw):
    p = J("broll", name)
    if p.endswith(".mp4"):
        return Clip(p, **kw)
    return Still(p, **kw)


MASCOT = A("character", "mascot_bust_shadow.png")
MASCOT_RED = A("character", "mascot_bust_glow_red.png")
mascot = lambda path=MASCOT, t=0.0: Cutout(path, x=W / 2, y=H * 0.40, height=H * 0.56, anim="rise", t_in=t)

t_parce, t_il, t_et, t_par, t_laisse, t_desole, t_vous = (T["parce"], T["il"], T["et"], T["par"],
                                                         T["laissé"], T["désolé"], T["vous"])
scenes = [
    # 1. hook: B-roll + POURQUOI
    Scene(0, t_parce, broll("player_run.png", z0=1.05, z1=1.18, fx=0.5, fy=0.35)),
    # 2. mascot pushes in from below on the blue gradient
    Scene(t_parce, t_il, "blue", [mascot()], trans_in="push_up", trans_dur=0.22, seed=1),
    # 3. player cutout on green + 200 M€ + money emoji
    Scene(t_il, t_et, "green", [Cutout(J("cut", "player.png"), x=W / 2, y=H * 0.47, height=H * 0.62,
                                        anim="pop")], trans_in="push_left", trans_dur=0.22, seed=2),
    # 4. stadium blurred + ball cutout, green flash + ding on "normal"
    Scene(t_et, t_par, broll("stadium.png", z0=1.25, z1=1.35, fy=0.72), [Cutout(J("cut", "ball.png"), x=W / 2,
          y=H * 0.40, height=H * 0.30, anim="slide_l")], bg_blur=10, trans_in="push_up", trans_dur=0.2),
    # 5. red-glow mascot (punchline coming) on blue
    Scene(t_par, t_laisse, "blue", [mascot(MASCOT_RED)], trans_in="push_up", trans_dur=0.22, seed=3),
    # 6. B-roll, sad emoji
    Scene(t_laisse, t_desole, broll("player_celebrate.png", z0=1.15, z1=1.05, fy=0.3), trans_in="push_left",
          trans_dur=0.2),
    # 7. mascot on green, "désolé frérot"
    Scene(t_desole, t_vous, "green", [mascot()], trans_in="push_up", trans_dur=0.22, seed=4),
    # 8. pixel reveal of the B-roll + exploding head
    Scene(t_vous, END, broll("ball_grass.png", z0=1.0, z1=1.12, fy=0.2), pixel_reveal=(0.0, 0.45),
          trans_in="pixel", trans_dur=0.24),
]

emo = lambda name: J("emoji", name, "f_*.png")
overlays = [
    Seq(J("kw", "kw_pourquoi", "f_*.png"), T["pourquoi"], t_parce, W / 2, H * 0.47, scale=0.62),
    Seq(J("kw", "kw_officiel", "f_*.png"), T["officiel"], t_il, W / 2, H * 0.135, scale=0.6),
    Seq(J("kw", "kw_200m", "f_*.png"), T["200"], t_et, W / 2, H * 0.12, scale=0.66),
    Seq(emo("argent"), T["200"] + 0.1, t_et, W * 0.76, H * 0.76, scale=0.95, skip=14, pop_in=True),
    Flash(T["normal"], "#5CFF5C", 0.32, 0.45),
    Seq(emo("triste"), T["laissé"] + 0.05, t_desole, W * 0.74, H * 0.74, scale=0.9, loop=True, pop_in=True),
    ZoomBlur(T["avoir"]),
    Seq(emo("explose"), T["avoir"] - 0.05, END, W / 2, H * 0.76, scale=1.05, pop_in=True),
    Subtitles(words),
]

video = Video(scenes, overlays, END)

S = lambda n: A("sfx", n + ".wav")
sfx = [
    (S("sparkle"), T["pourquoi"], -10),
    (S("whoosh"), t_parce - 0.05, -10), (S("pop"), t_parce + 0.02, -8),
    (S("sparkle"), T["officiel"], -11),
    (S("whoosh"), t_il - 0.05, -10), (S("pop"), t_il + 0.02, -8),
    (S("impact"), T["200"], -9), (S("cash"), T["millions"] + 0.05, -8),
    (S("whoosh"), t_et - 0.05, -11), (S("ding"), T["normal"], -9),
    (S("whoosh"), t_par - 0.05, -10), (S("pop"), t_par + 0.02, -9),
    (S("whoosh"), t_laisse - 0.05, -11),
    (S("whoosh"), t_desole - 0.05, -10), (S("pop"), t_desole + 0.02, -9),
    (S("glitch"), t_vous - 0.1, -12), (S("impact"), T["avoir"], -7),
]
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=J("voice.wav"), music=A("music", "bed_125bpm.wav"), sfx=sfx, music_db=-17,
    ducks=[(T["avoir"], END)])
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
video.render(out, audio)
print("done", out)
