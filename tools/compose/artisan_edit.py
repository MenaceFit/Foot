"""Generic 'artisan + client' edit (the format of tomb_02): hook banner with emojis, 1-2 word captions with
a coloured word, voice only, hard cuts on words, mirrored clips with the names blurred.

Usage: python artisan_edit.py WORK_DIR OUT.mp4     (STILLS=0.5,3 ... -> check frames, PRINT=1 -> captions)
WORK_DIR (nothing of it is in the repository):
  voice.wav -> voice_cut.wav (head silence cut by LEAD), raw_words.json (faster-whisper words, raw times)
  shots.py  SHOTS = [(name, src, src_start, t0_raw, crop, speed, blurs)], END_RAW; cuts in sh/NAME.mp4
            made with tools/clips/flip_cut.py
  edit.py   LEAD, BANNER (1-2 lines), EMOJIS (png paths), BANNER_UNTIL (word), FIX {raw or @start: shown}, ZOOM {shot: z},
             ZOOM_ALL (1.0 for shots cut with --frame), BANNER_Y, SUBS_Y (0..1),
             SFX [(wav, time, db)] (optional: natural sound of the clips, e.g. the cracks)
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from engine import Scene, Clip, Video, mix
from fx_artisan import ColorSubs, HookBanner, chunk2

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
cfg, ns = {}, {}
exec(open(J("edit.py")).read(), cfg)
exec(open(J("shots.py")).read(), ns)
LEAD = cfg.get("LEAD", 0.0)
SHOTS, END = ns["SHOTS"], round(ns["END_RAW"] - LEAD, 2)
sh = lambda t: max(0.0, round(t - LEAD, 3))

words = []
for w in json.load(open(J("raw_words.json"))):
    w = {**w, "s": sh(w["s"]), "e": sh(w["e"])}
    if words and (w["w"][:1] in "'-" or w["w"] in ("?", "!")):
        sep = " " if w["w"] in ("?", "!") else ""
        words[-1] = {**words[-1], "w": words[-1]["w"] + sep + w["w"], "e": w["e"]}
    else:
        words.append(w)
FIX = cfg.get("FIX", {})
words = [{**w, "w": FIX.get(f"@{w['s']:.2f}", FIX.get(w["w"], w["w"]))} for w in words]  # "@3.52" keys fix one word

t0s = [sh(s[3]) for s in SHOTS] + [END]
ZOOM = cfg.get("ZOOM", {})
scenes = [Scene(t0s[i], t0s[i + 1], Clip(J("sh", n + ".mp4"), z0=1.0, z1=ZOOM.get(n, cfg.get("ZOOM_ALL", 1.03))), trans_in="cut")
          for i, (n, *_r) in enumerate(SHOTS)]

chunks = chunk2(words)
until = cfg.get("BANNER_UNTIL")
hook_end = next((w["e"] for w in words if w["w"] == until), 3.0) + 0.4
overlays = [HookBanner(cfg["BANNER"], [J(p) for p in cfg.get("EMOJIS", [])], 0.0, hook_end, y=cfg.get("BANNER_Y", 0.115) * 1920),
            ColorSubs(chunks, y=cfg.get("SUBS_Y", 0.78) * 1920)]
video = Video(scenes, overlays, END)
print(f"length {END:.2f} s, {len(chunks)} caption chunks, banner until {hook_end:.2f} s")
if os.environ.get("PRINT"):
    for a, b, t in chunks:
        print(f"{a:6.2f} {t}")
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=J("voice_cut.wav"), sfx=[(J(p), *r) for p, *r in cfg.get("SFX", [])])
video.render(out, audio)
print("done", out)
