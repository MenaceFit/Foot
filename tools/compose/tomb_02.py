"""'Métiers rares' n°2 - the grave of another man (fiction, first person, ~72 s).

The 'artisan + client' format: hook banner at the top, 1-2 word captions with a coloured word,
the narration describes the gesture on screen, voice only (no music, no SFX), hard cuts on words.

Usage: python tomb_02.py WORK_DIR OUT.mp4     (STILLS=0.5,3 ... -> check frames)
WORK_DIR (nothing of it is in the repository):
  voice_cut.wav (voice with the head silence cut), raw_words.json (faster-whisper words, raw times)
  shots.py   SHOTS = [(name, src, src_start, t0_raw, crop, speed, blurs)], END_RAW
  sh/*.mp4   the cuts made with tools/clips/flip_cut.py (mirrored, names blurred)
  emo/flushed.png, emo/think.png   emojis of the hook banner
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from engine import Scene, Clip, Video, mix
from fx_artisan import ColorSubs, HookBanner, chunk2

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
LEAD = 0.08
ns = {}
exec(open(J("shots.py")).read(), ns)
SHOTS, END = ns["SHOTS"], round(ns["END_RAW"] - LEAD, 2)
sh = lambda t: max(0.0, round(t - LEAD, 3))

# ------------------------------------------------------------------ words
words = []
for w in json.load(open(J("raw_words.json"))):
    w = {**w, "s": sh(w["s"]), "e": sh(w["e"])}
    if words and w["w"][:1] in "'-" or (words and w["w"] == "?"):
        sep = " " if w["w"] == "?" else ""
        words[-1] = {**words[-1], "w": words[-1]["w"] + sep + w["w"], "e": w["e"]}
    else:
        words.append(w)
FIX = {"années": "allées", "carchère,": "Kärcher,", "refrote.": "refrotte.", "frotais,": "frottais,",
       "cailloux": "caillou", "cailloux.": "caillou.", "Faites": "Faites-la"}
fixed = []
for w in words:
    t = w["w"]
    if t == "la" and fixed and fixed[-1]["w"] == "Faites-la":
        fixed[-1]["e"] = w["e"]
        continue
    if t == "me" and fixed and fixed[-1]["w"] == "ne":  # "elle ne vient jamais": whisper hears a 'me'
        continue
    fixed.append({**w, "w": FIX.get(t, t)})
words = fixed

# ------------------------------------------------------------------ shots
t0s = [sh(s[3]) for s in SHOTS] + [END]
ZOOM = {"s04": 1.08, "s10": 1.06, "s29": 1.10, "s32": 1.08, "s35": 1.05, "s39": 1.06}
scenes = [Scene(t0s[i], t0s[i + 1], Clip(J("sh", n + ".mp4"), z0=1.0, z1=ZOOM.get(n, 1.03)), trans_in="cut")
          for i, (n, *_r) in enumerate(SHOTS)]

chunks = chunk2(words)
hook_end = next(w["e"] for w in words if w["w"].startswith("mari")) + 0.4
overlays = [
    HookBanner(["ELLE ME PAIE POUR LA", "TOMBE D'UN AUTRE"], [J("emo", "flushed.png"), J("emo", "think.png")],
               0.0, hook_end),
    ColorSubs(chunks),
]
video = Video(scenes, overlays, END)
print(f"length {END:.2f} s, {len(chunks)} caption chunks, banner until {hook_end:.2f} s")
if os.environ.get("PRINT"):
    for a, b, t in chunks: print(f"{a:6.2f} {t}")
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=J("voice_cut.wav"))
video.render(out, audio)
print("done", out)
