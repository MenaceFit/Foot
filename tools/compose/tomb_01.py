"""'Métiers rares' n°1 - the grave cleaner (fiction, first person, ~78 s). Only clips + captions.

Usage: python tomb_01.py WORK_DIR OUT.mp4     (STILLS=0.0,3 ... -> check frames)
WORK_DIR (nothing of it is in the repository):
  voice.wav, raw_words.json (faster-whisper words); music.mp3 (Mixkit 'Piano Reflections') only with FULL_MIX=1
  shots.py   SHOTS = [(name, src, src_start, t0_raw, crop, speed, blurs)], END_RAW
  sh2/*.mp4  the cuts made with tools/clips/flip_cut.py (mirrored, names blurred)
  ../palmer/sfx/*.wav
The voice has 0.12 s of silence at the head: it is cut, and every time below is shifted by LEAD.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from engine import Scene, Clip, Video, Flash, mix
from fx_footage import Shake
from fx_metiers import MetierSubs, ZoomPunch, FadeBlack, sub_lines

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
LEAD = 0.12
ns = {}
exec(open(J("shots.py")).read(), ns)
SHOTS, END = ns["SHOTS"], round(ns["END_RAW"] - LEAD, 2)
sh = lambda t: max(0.0, round(t - LEAD, 3))

# ------------------------------------------------------------------ words
raw = json.load(open(J("raw_words.json")))
words = []
for w in raw:
    w = {**w, "s": sh(w["s"]), "e": sh(w["e"])}
    if words and w["w"][:1] in "'-":
        words[-1] = {**words[-1], "w": words[-1]["w"] + w["w"], "e": w["e"]}
    else:
        words.append(w)
FIX = {"qu'ils": "qu'il", "reconnaissent.": "reconnaisse.", "chartreuse,": "Chartreuse,", "les": "l'ai",
       "Faites": "Faites-la", "6": "6"}
fixed = []
for w in words:
    t = w["w"]
    if t == "la" and fixed and fixed[-1]["w"] == "Faites-la":
        fixed[-1]["e"] = w["e"]
        continue
    if t == "les" and w["s"] < 65:  # only the 'je les peinte' near the end is wrong
        fixed.append(w)
        continue
    fixed.append({**w, "w": FIX.get(t, t)})
words = fixed
T = lambda word, n=1: [x["s"] for x in words if x["w"].lower().strip(",.?!") == word][n - 1]

# ------------------------------------------------------------------ shots
t0s = [sh(s[3]) for s in SHOTS] + [END]
ZOOM = {"s01": 1.06, "s11": 1.08, "s26": 1.10, "s27": 1.35, "s28": 1.08, "s33": 1.07, "s37": 1.04, "s42": 1.05,
        "s43": 1.08}
FOCUS = {"s27": (0.5, 0.5)}
SLIDE = {"s06": "push_left", "s14": "push_right", "s29": "push_left", "s35": "push_right", "s38": "push_left"}
scenes = []
for i, (n, *_r) in enumerate(SHOTS):
    fx, fy = FOCUS.get(n, (0.5, 0.5))
    clip = Clip(J("sh2", n + ".mp4"), z0=1.0, z1=ZOOM.get(n, 1.03), fx=fx, fy=fy)
    tr = SLIDE.get(n, "cut")
    scenes.append(Scene(t0s[i], t0s[i + 1], clip, trans_in=tr, trans_dur=6 / 30))
st = {s[0]: sh(s[3]) for s in SHOTS}

KEYS = ("5 000 euros", "son mari", "Bordeaux", "87 ans", "40 ans", "6 heures", "1972", "24 ans", "le sien",
        "trois jours", "52 ans", "en or", "gratuitement")
lines = sub_lines(words)
punch = [st[n] for n in ("s04", "s09", "s16", "s20", "s24", "s32", "s40")]
overlays = [
    *[ZoomPunch(t) for t in punch],
    Flash(st["s02"], "#FFFFFF", 2 / 30, 0.85), Flash(st["s40"], "#FFFFFF", 2 / 30, 0.6),
    FadeBlack(st["s11"], 4 / 30), FadeBlack(st["s38"], 5 / 30),
    Shake(T("sien"), 3 / 30, amp=10, rgb=0, zoom=0.02),
    MetierSubs(lines, keys=KEYS),
    FadeBlack(END - 6 / 30, 6 / 30, end=True),
]
video = Video(scenes, overlays, END)

# ------------------------------------------------------------------ sound
# Voice only: the creator turned the music and the SFX down (v2). FULL_MIX=1 brings them back.
audio = os.path.splitext(out)[0] + "_mix.wav"
if os.environ.get("FULL_MIX"):
    L = lambda n: J("..", "palmer", "sfx", n + ".wav")
    WH = ["whoosh_quick_accent", "whoosh_transitions", "whoosh_sweep_fast"]
    sfx = [(L("impact_whoosh_deep"), 0.0, -17), (L("whoosh_cinematic_fast"), st["s02"] - 0.05, -18),
           *[(L(WH[i % 3]), t - 0.06, -21) for i, t in enumerate(punch)],
           *[(L("whoosh_transitions"), st[n] - 0.05, -22) for n in SLIDE],
           (L("bass_knock_sub"), T("lâché"), -15), (L("impact_big_cinematic"), T("sien"), -13),
           (L("bass_knock_sub"), T("partie"), -15), (L("sparkle_hybrid_transition"), st["s40"], -24)]
    sfx = [(p, t, db, 1.4) for p, t, db in sfx]
    mix(audio, END, voice=J("voice_cut.wav"), music=J("music.mp3"), sfx=sfx, music_db=-19,
        ducks=[(T("sien") - 0.3, T("sien"))])
else:
    mix(audio, END, voice=J("voice_cut.wav"))
print(f"length {END:.2f} s, {len(lines)} caption lines")
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
video.render(out, audio)
print("done", out)
