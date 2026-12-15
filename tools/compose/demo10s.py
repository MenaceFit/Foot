"""10 s demo of the look with real clips: B-roll + animated 3D keyword, mascot sliding in on gradients,
player cutout + money emoji, zoom-in flash between clips, green flash + ding, red tint on the
negative words, pixel reveal + exploding-head emoji, one-word subtitles.

Usage: python demo10s.py WORK_DIR OUT.mp4        (STILLS=0.5,2.2 python demo10s.py ... -> check frames)
WORK_DIR must contain:
  voice.wav, voice.words.json          (tools/voice/tts.py + tighten.py, or your own voice + whisper)
  kw/kw_pourquoi, kw/kw_officiel, kw/kw_200m   (tools/text3d/make_jobs.py + render.mjs)
  emoji/argent, emoji/triste, emoji/explose    (f_*.png decoded from the animated emoji pack)
  broll/hook_dribble.mp4, hook_face.mp4, celebrate.mp4, sad.mp4, final.mp4   (clip bank shots)
  cut/player.png                       (player cutout, rembg on a frame of the bank)
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from engine import (W, H, Scene, Cutout, Seq, Subtitles, Flash, ZoomBlur, Tint, Burst, Clip, Video, mix, ROOT,
                    load_rgba)

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
A = lambda *p: os.path.join(ROOT, "assets", *p)

words = json.load(open(J("voice.words.json")))
split = []  # one word at a time on screen: split multi-word tokens ("200 millions")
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
# sentiment colours for the subtitles (blend of both looks): red = negative, green = positive, else white
SENTIMENT = {**{w: "#FF3B3B" for w in ("laissé", "partir", "désolé", "frérot", "pire")},
             **{w: "#7CFF4F" for w in ("officiel", "vaut", "normal", "200", "millions")}}
clip = lambda name, **kw: Clip(J("broll", name), **kw)

# mascot as measured on the reference: bust ~49 % of the height, head centre at ~36 %, bottom at ~77 %,
# grows from 25 % while its panel slides up, dark drop shadow bottom-right
MASCOT = A("character", "mascot_bust.png")
MASCOT_RED = A("character", "mascot_bust_glow_red.png")
# the glow variant is padded for its halo: scale it by its own height so the body keeps the same size
_h = lambda p: load_rgba(p).shape[0]
mascot = lambda path=MASCOT, shadow=True: Cutout(path, x=W / 2, y=H * 0.525, height=H * 0.50 * _h(path) / _h(MASCOT),
                                                 anim="grow", dur=0.25, shadow=shadow, float_amp=5)

t_parce, t_il, t_et, t_par, t_l, t_desole, t_vous = (T["parce"], T["il"], T["et"], T["par"],
                                                    T["l'a"], T["désolé"], T["vous"])
t_veulent = T["veulent"]
scenes = [
    # 1. hook: two real shots (dribble -> face), POURQUOI in 3D above the subtitle
    Scene(0, t_veulent, clip("hook_dribble.mp4", z0=1.0, z1=1.06)),
    Scene(t_veulent, t_parce, clip("hook_face.mp4", z0=1.0, z1=1.08), trans_in="zoom_in", trans_dur=0.2),
    # 2. blue panel slides over the shot from the bottom, the mascot grows in with it
    Scene(t_parce, t_il, "blue", [mascot()], trans_in="cover_up", trans_dur=0.55, seed=1),
    # 3. green panel from the left, player cutout pops in turning, 200 M€ on top, money emoji
    Scene(t_il, t_et, "green", [Cutout(J("cut", "player.png"), x=W / 2, y=H - H * 0.74 / 2, height=H * 0.74,
                                        anim="pop_rot", dur=0.28, shadow=True, float_amp=0)],
          trans_in="cover_left", trans_dur=0.4, seed=2),
    # 4. celebration in slow motion, zoom-in flash, green flash + ding on "normal"
    Scene(t_et, t_par, clip("celebrate.mp4", speed=0.75, z0=1.0, z1=1.1), trans_in="zoom_in", trans_dur=0.2),
    # 5. red-glow mascot (the punchline is coming)
    Scene(t_par, t_l, "blue", [mascot(MASCOT_RED, shadow=False)], trans_in="cover_up", trans_dur=0.55, seed=3),
    # 6. the disappointed player, red tint on "laissé partir", sad emoji
    Scene(t_l, t_desole, clip("sad.mp4", z0=1.04, z1=1.0), trans_in="cover_right", trans_dur=0.4),
    # 7. mascot on green, "désolé frérot"
    Scene(t_desole, t_vous, "green", [mascot()], trans_in="cover_up", trans_dur=0.55, seed=4),
    # 8. pixel transition into the last shot, exploding head, zoom punch on "avoir"
    Scene(t_vous, END, clip("final.mp4", z0=1.0, z1=1.1), trans_in="pixel", trans_dur=0.24),
]

emo = lambda name: J("emoji", name, "f_*.png")
kw = lambda name: J("kw", name, "f_*.png")
overlays = [
    Seq(kw("kw_pourquoi"), T["pourquoi"], t_parce, W / 2, H * 0.47, fit_w=W * 0.73),
    Seq(kw("kw_officiel"), T["officiel"], t_il, W / 2, H * 0.16, fit_w=W * 0.62),
    Seq(kw("kw_200m"), T["200"], t_et, W / 2, H * 0.15, fit_w=W * 0.60),
    Seq(emo("argent"), T["200"] + 0.1, t_et, W * 0.78, H * 0.70, scale=0.95, skip=14, pop_in=True),
    Flash(T["normal"], "#5CFF5C", 0.32, 0.45),
    Tint(T["laissé"], t_desole),
    Seq(emo("triste"), T["laissé"] + 0.05, t_desole, W * 0.76, H * 0.72, scale=0.9, loop=True, pop_in=True),
    ZoomBlur(T["avoir"]),
    Burst(T["avoir"] - 0.05),
    Seq(emo("explose"), T["avoir"] - 0.05, END, W / 2, H * 0.76, scale=1.05, pop_in=True),
    Subtitles(words, colors=SENTIMENT),
]

video = Video(scenes, overlays, END)

S = lambda n: A("sfx", n + ".wav")
sfx = [
    (S("sparkle"), T["pourquoi"], -10),
    (S("whoosh"), t_veulent - 0.05, -13),
    (S("whoosh"), t_parce - 0.05, -10), (S("pop"), t_parce + 0.05, -9),
    (S("sparkle"), T["officiel"], -11),
    (S("whoosh"), t_il - 0.05, -10), (S("pop"), t_il + 0.05, -8),
    (S("impact"), T["200"], -9), (S("cash"), T["millions"] + 0.05, -8),
    (S("whoosh"), t_et - 0.05, -11), (S("ding"), T["normal"], -9),
    (S("whoosh"), t_par - 0.05, -10), (S("pop"), t_par + 0.05, -9),
    (S("whoosh"), t_l - 0.05, -11), (S("glitch"), T["laissé"], -15),
    (S("whoosh"), t_desole - 0.05, -10), (S("pop"), t_desole + 0.05, -9),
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
