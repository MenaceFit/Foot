"""Generic 'artisan + client' edit (the format of tomb_02): hook banner with emojis, 1-2 word captions with
a coloured word, voice only, hard cuts on words, mirrored clips with the names blurred.

Usage: python artisan_edit.py WORK_DIR OUT.mp4     (STILLS=0.5,3 ... -> check frames, PRINT=1 -> captions)
WORK_DIR (nothing of it is in the repository):
  voice.wav -> voice_cut.wav (head silence cut by LEAD), raw_words.json (faster-whisper words, raw times)
  shots.py  SHOTS = [(name, src, src_start, t0_raw, crop, speed, blurs)], END_RAW; cuts in sh/NAME.mp4
            made with tools/clips/flip_cut.py
  edit.py   LEAD, BANNER (1-2 lines), EMOJIS (png paths), BANNER_UNTIL (word), FIX {raw or @start: shown}, ZOOM {shot: z},
             ZOOM_ALL (1.0 for shots cut with --frame), BANNER_Y, SUBS_Y (0..1),
             SUBS = "simple" -> small plain white captions in the middle (fx_simple); no BANNER -> no box, SUBS_SIZE and SUBS_UPPER = False (small lower-case look), LOUD = loudness of the voice (-8 LUFS), PRESENCE = dB at 3 kHz (3.5, lower = softer),
             SFX [(wav, time, db[, max_len])] (optional: natural sound of the clips, whooshes, pops),
             CAMERA(t0s) -> fx_osteo.Camera and ARROWS(camera) -> [fx_osteo.Arrow] (optional, osteo look)
WORKERS=4 renders the video in 4 parallel parts, joined without re-encoding.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from engine import Scene, Clip, Video, mix, loud_voice
from fx_artisan import ColorSubs, HookBanner, chunk2
from fx_simple import SimpleSubs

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
overlays = [SimpleSubs(chunks, y=cfg.get("SUBS_Y", 0.5) * 1920, strong=cfg.get("SUBS_STRONG", False),
                       size=cfg.get("SUBS_SIZE", 66), upper=cfg.get("SUBS_UPPER", True)) if cfg.get("SUBS") == "simple"
            else ColorSubs(chunks, y=cfg.get("SUBS_Y", 0.78) * 1920)]
if cfg.get("BANNER"):
    overlays.insert(0, HookBanner(cfg["BANNER"], [J(p) for p in cfg.get("EMOJIS", [])], 0.0, hook_end,
                                  y=cfg.get("BANNER_Y", 0.115) * 1920))
camera = cfg["CAMERA"](t0s) if "CAMERA" in cfg else None
if camera:
    overlays = [camera, *cfg.get("ARROWS", lambda c: [])(camera), *overlays]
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
print("voice", loud_voice(audio, cfg.get("LOUD", -8.0), presence=cfg.get("PRESENCE", 3.5)), "LUFS")
n_w = int(os.environ.get("WORKERS", 1))
if n_w == 1:
    video.render(out, audio)
else:
    import subprocess, cv2
    cv2.setNumThreads(1)
    base, total, parts, pids = os.path.splitext(out)[0], int(round(END * 30)), [], []
    full = video.frame
    for k in range(n_w):
        a, b = total * k // n_w, total * (k + 1) // n_w
        parts.append(f"{base}_p{k}.mp4")
        pid = os.fork()
        if pid == 0:
            video.frame, video.duration = (lambda t, a=a: full(t + a / 30)), (b - a) / 30
            video.render(parts[-1])
            os._exit(0)
        pids.append(pid)
    if any(os.waitpid(p, 0)[1] for p in pids):
        sys.exit("a render part failed")
    with open(base + "_parts.txt", "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", base + "_parts.txt", "-i", audio,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    for p in [*parts, base + "_parts.txt"]:
        os.remove(p)
print("done", out)
