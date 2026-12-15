"""Episode 'Olise au PSG ?' (~52 s): a clean edit on the channel look.

Intro: player render in front of the club crest on a navy zigzag background + 3D question.
Body: one clip per phrase (2-3 s each), the suit mascot on the commentary lines, few accents:
a freeze + pause icon on "il y a un problème", the Bayern crest, a lineup card for the dream attack,
four 3D keywords, sentiment-coloured subtitles, a subscribe button at the end.

Usage: python olise_psg.py WORK_DIR OUT.mp4        (STILLS=0.5,12 python olise_psg.py ... -> check frames)
WORK_DIR (nothing of it is in the repository):
  voice.wav, voice.words.json      voice + word timings (faster-whisper), names corrected
  kw/kw_olise_psg, kw_150m, kw_monstrueuse, kw_signe      Text3D Studio sequences
  kit/crest_psg.png, crest_bayern.png, olise_render.png   crests / render you supplied (cut out)
  kit/name_*.png, btn_sub.png, btn_subbed.png             lineup pills + subscribe button
  pause/f_*.png                    pause icon (green screen keyed out)
  clips/<player>/<file>.mp4        clip bank (tools/clips/build_bank.py)
  emoji/argent                     decoded emoji frames
  sfx/*.wav                        sound library (free licence)
"""
import json, os, sys
from dataclasses import dataclass

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from engine import (W, H, Scene, Cutout, Seq, Subtitles, ZoomBlur, Clip, Video, mix, ROOT, load_rgba,
                    clamp01)
from intro_fx import ZigzagBG, Emblem, Timed
from fx_footage import Shake, Pop

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
A = lambda *p: os.path.join(ROOT, "assets", *p)
K = lambda n: J("kit", n + ".png")

words = json.load(open(J("voice.words.json")))
words = [{**w, "w": w["w"].replace(" ?", "?").replace(" !", "!")} for w in words]
END = 52.0
T = lambda w, n=1: [x["s"] for x in words if x["w"].lower().strip(",.?!") == w][n - 1]  # n-th time a word is said

RED, GREEN = "#FF3B3B", "#7CFF4F"
SENTIMENT = {**{w: RED for w in ("problème", "prolonger", "refus", "départ", "tirelire")},
             **{w: GREEN for w in ("impossible", "150", "millions", "énorme", "exception", "monstrueuse",
                                   "signe", "immédiatement")}}

NAVY = dict(base="#0C1C48", line="#081232", centre="#1A3784")
OL = lambda n: J("clips", "michael_olise", f"michael_olise_{n}.mp4")
clip = lambda path, **kw: Clip(path, **{"z0": 1.0, "z1": 1.07, **kw})
MASCOT = A("character", "mascot_bust.png")
mascot = lambda t_in=0.0: Cutout(MASCOT, x=W / 2, y=H * 0.525, height=H * 0.50, anim="grow", t_in=t_in,
                                 dur=0.25, shadow=True, float_amp=5)


@dataclass
class Grade:
    """Desaturate + darken the frame between start and end (freeze-frame 'pause' look)."""
    start: float
    end: float
    sat: float = 0.25
    gain: float = 0.7

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        k = clamp01((t - self.start) / 0.08)
        g = canvas.mean(2, keepdims=True)
        tgt = (g + (canvas - g) * self.sat) * self.gain
        canvas[:] = canvas * (1 - k) + tgt * k


class QuietSubtitles(Subtitles):
    """Subtitles with a silent window (when the words are already on screen as graphics)."""

    def __init__(self, words, quiet=(0, 0), **kw):
        super().__init__(words, **kw)
        self.quiet = quiet

    def draw(self, canvas, t):
        if not self.quiet[0] <= t < self.quiet[1]:
            super().draw(canvas, t)


# ------------------------------------------------------------------ timeline (cut on the words)
t_et = T("et")                      # 1.74  end of the intro
t_alors = T("alors")                # 4.44
t_le_fr = T("le", 2)                # 6.42  "le français"
t_att = T("attention") - 0.08       # 8.92  mascot
t_olise2 = T("olise", 2)            # 10.90
t_et2 = T("et", 3)                  # 13.46 "et pourrait être tenté"
t_mais = T("mais")                  # 16.02 freeze + pause
t_bayern = T("bayern") - 0.12   # 17.30
t_sauf = T("sauf")                  # 19.54
t_depart = T("départ") - 0.08   # 20.70
t_et4 = T("et", 4)                  # 23.46 "et pour le recruter"
t_150 = T("150") - 0.12             # 26.26 mascot + 150 M€
t_oui = T("oui")                    # 27.84
t_mais2 = T("mais", 2)              # 29.38 mascot "je ferais une exception"
t_imag = T("imaginez")              # 31.86 lineup card
t_mais3 = T("mais", 3)              # 35.72 "qui pourrait arrêter ce PSG"
t_entre = T("entre")                # 37.60
t_elim = T("à")                     # 40.56
t_arme = T("arme") - 0.24      # 42.18
t_alors2 = T("alors", 2)            # 44.32
t_moi = T("moi")                    # 47.24 mascot + JE SIGNE
t_abo = T("abonne-toi")             # 49.00 subscribe

scenes = [
    # intro: crest behind the render, 3D question on top
    Scene(0, t_et, ZigzagBG(t_et, **NAVY), [
        Emblem(K("crest_psg"), y=H * 0.335, width=W * 0.70, t_in=0.04),
        Cutout(K("olise_render"), x=W * 0.53, y=H + 40 - H * 0.60 / 2, height=H * 0.60, anim="pop_rot",
               t_in=0.14, dur=0.26, shadow=True, float_amp=0, rot0=-6),
    ]),
    Scene(t_et, t_alors, clip(OL("refa_000")), trans_in="zoom_in", trans_dur=0.22),
    Scene(t_alors, t_le_fr, clip(OL("v1_035"))),
    Scene(t_le_fr, t_att, clip(OL("v1_036"), z0=1.04, z1=1.0)),
    Scene(t_att, t_olise2, "blue", [mascot()], trans_in="cover_up", trans_dur=0.5, seed=1),
    Scene(t_olise2, t_et2, clip(OL("refb_005"))),
    Scene(t_et2, t_mais, clip(OL("refb_009"))),
    # freeze on the last frame of the previous shot
    Scene(t_mais, t_bayern, clip(OL("refb_009"), start=t_mais - t_et2, speed=0.0, z0=1.07, z1=1.12)),
    Scene(t_bayern, t_sauf, clip(OL("refb_011"))),
    Scene(t_sauf, t_depart, clip(OL("refb_018"))),
    Scene(t_depart, t_et4, clip(OL("v1_021"))),
    Scene(t_et4, t_150, clip(OL("refb_014"))),
    Scene(t_150, t_oui, "green", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=2),
    Scene(t_oui, t_mais2, clip(OL("v2_043")), trans_in="zoom_in", trans_dur=0.2),
    Scene(t_mais2, t_imag, "blue", [mascot()], trans_in="cover_up", trans_dur=0.5, seed=3),
    # the dream attack: one pill per name, Olise in orange
    Scene(t_imag, t_mais3, ZigzagBG(t_mais3 - t_imag, **NAVY), [
        Emblem(K("crest_psg"), y=H * 0.19, width=W * 0.36, t_in=0.05)], trans_in="cover_left", trans_dur=0.35),
    Scene(t_mais3, t_entre, Clip(J("clips", "psg", "psg_psg_063.mp4"), z0=1.0, z1=1.06), trans_in="zoom_in",
          trans_dur=0.2),
    Scene(t_entre, t_elim, clip(OL("refb_015"))),
    Scene(t_elim, t_arme, clip(OL("refb_019"))),
    Scene(t_arme, t_alors2, clip(OL("v1_033"))),
    Scene(t_alors2, t_moi, clip(OL("v1_026"), z0=1.0, z1=1.05)),
    Scene(t_moi, t_abo, "green", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=4),
    Scene(t_abo, END, "blue", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=5),
]

kw = lambda name: J("kw", name, "f_*.png")
names = [("dembélé", "name_demb"), ("doué", "name_doué"), ("kvaratskhelia", "name_kvar"), ("olise", "name_olis")]
name_t = [T("dembélé"), T("doué"), T("kvaratskhelia"), T("olise", 4)]
overlays = [
    Seq(kw("kw_olise_psg"), 0.12, t_et, W / 2, H * 0.072, fit_w=W * 0.80),
    Shake(0.16, 0.2, amp=12, rgb=6),
    # pause on "il y a un problème"
    Grade(t_mais, t_bayern),
    Seq(J("pause", "f_*.png"), t_mais, t_bayern, W / 2, H * 0.36, scale=1.35, pop_in=True),
    Pop(K("crest_bayern"), T("bayern"), t_sauf, W * 0.80, H * 0.22, H * 0.13, rot=6),
    # 150 M€ over the mascot
    Seq(kw("kw_150m"), T("150"), t_oui, W / 2, H * 0.15, fit_w=W * 0.62),
    Seq(J("emoji", "argent", "f_*.png"), T("millions"), t_oui, W * 0.78, H * 0.70, scale=0.9, skip=14, pop_in=True),
    *[Pop(K(f), t, t_mais3, W / 2, H * (0.40 + 0.10 * i), H * 0.085, wobble=1.5)
      for i, ((_, f), t) in enumerate(zip(names, name_t))],
    Seq(kw("kw_monstrueuse"), T("monstrueuse"), t_alors2, W / 2, H * 0.16, fit_w=W * 0.86),
    Shake(T("monstrueuse"), 0.3, amp=20, rgb=10),
    Seq(kw("kw_signe"), T("signe") - 0.05, t_abo, W / 2, H * 0.15, fit_w=W * 0.72),
    Pop(K("btn_sub"), t_abo + 0.1, t_abo + 1.15, W / 2, H * 0.17, H * 0.085, wobble=0),
    Pop(K("btn_subbed"), t_abo + 1.15, END, W / 2, H * 0.17, H * 0.085, wobble=0),
    # the name pills replace the subtitles while the four names are said
    QuietSubtitles(words, colors=SENTIMENT, quiet=(name_t[0], t_mais3)),
]
video = Video(scenes, overlays, END)

L = lambda n: J("sfx", n + ".wav")
S = lambda n: A("sfx", n + ".wav")
cuts = [t_et, t_olise2, t_bayern, t_et4, t_mais3, t_entre, t_alors2]
sfx = [
    (L("impact_logo_intro"), 0.04, -12), (L("whoosh_quick_accent"), 0.1, -13), (L("sparkle_poof_hit"), 0.14, -14),
    (L("whoosh_cinematic_fast"), t_et - 0.08, -11),
    *[(L("whoosh_transitions"), t - 0.04, -15) for t in cuts[1:]],
    (L("whoosh_fast"), t_att - 0.05, -11), (S("pop"), t_att + 0.05, -10),
    (L("glitch_digital_break"), t_mais, -12), (L("bass_short_hit"), t_mais, -10),
    (L("pop_hard_click"), T("bayern"), -11),
    (L("whoosh_fast"), t_150 - 0.05, -11), (L("impact_quick_zoom"), T("150"), -10),
    (L("money_coins_clink"), T("millions") + 0.05, -9),
    (L("whoosh_sweep_fast"), t_mais2 - 0.05, -11), (S("pop"), t_mais2 + 0.05, -10),
    (L("whoosh_quick_accent"), t_imag - 0.05, -11),
    *[(L("pop_hard_click"), t, -11) for t in name_t[:3]], (L("sparkle_poof_hit"), name_t[3], -11),
    (L("impact_quick_zoom"), T("monstrueuse"), -9),
    (L("whoosh_fast"), t_moi - 0.05, -11), (L("punch_boxing_glove"), T("signe"), -10),
    (L("whoosh_sweep_fast"), t_abo - 0.05, -12), (L("pop_electric"), t_abo + 0.1, -12),
    (L("ui_achievement"), t_abo + 1.15, -14),
]
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=J("voice.wav"), music=A("music", "bed_125bpm.wav"), sfx=sfx, music_db=-20)
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
video.render(out, audio)
print("done", out)
