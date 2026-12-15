"""Episode 'Olise au PSG ?' (just over 1 min): a clean edit on the channel look.

Intro: player render in front of the club crest on a navy zigzag background + 3D question.
Body: one clip per phrase (2-3 s each), the suit mascot on the commentary lines, animated emojis on
the reactions, zoom punches on the strong words, a freeze + pause icon on "il y a un problème", the
Bayern crest, a lineup card for the dream attack, a burst of skill clips after "monstrueuse", four 3D
keywords, neon words (CapCut kit 'texte néon'), sentiment-coloured subtitles, an end card.

Length: the voice is ~51 s; TikTok pays from 1 min, so breathing room is added at sentence ends
(STRETCH, in seconds of the original voice) and the end card holds: ~61.5 s in total.

Usage: python olise_psg.py WORK_DIR OUT.mp4        (STILLS=0.5,12 python olise_psg.py ... -> check frames)
WORK_DIR (nothing of it is in the repository):
  voice.wav, voice.words.json      voice + word timings (faster-whisper), names corrected
  music.mp3                        music bed (optional, else assets/music/bed_125bpm.wav)
  kw/kw_olise_psg, kw_150m, kw_monstrueuse, kw_signe      Text3D Studio sequences
  neon/signe, neon/mercato         CapCut kit 'texte néon' exports (PNG sequences, transparent)
  kit/crest_psg.png, crest_bayern.png, olise_render.png   crests / render you supplied (cut out)
  kit/name_*.png, btn_sub.png, btn_subbed.png             lineup pills + subscribe button
  pause/f_*.png                    pause icon (green screen keyed out)
  clips/<player>/<file>.mp4        clip bank (tools/clips/build_bank.py)
  emoji/<name>/f_*.png             animated emojis decoded from the pack (.mov -> PNG with alpha)
  sfx/*.wav                        sound library (free licence)
"""
import json, os, subprocess, sys
from dataclasses import dataclass

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from engine import (W, H, Scene, Cutout, Seq, Subtitles, ZoomBlur, Clip, Video, mix, ROOT, clamp01)
from intro_fx import ZigzagBG, Emblem
from fx_footage import Shake, Pop

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
A = lambda *p: os.path.join(ROOT, "assets", *p)
K = lambda n: J("kit", n + ".png")

# ------------------------------------------------------------------ voice, stretched past one minute
# (time in the original voice, seconds of silence inserted there): all in pauses between sentences
STRETCH = [(0.0, 1.0),      # intro: crest + render land before the first word
           (4.30, 0.25), (8.85, 0.25), (10.70, 0.2), (15.85, 0.3), (23.30, 0.25), (31.60, 0.25),
           (35.62, 1.0),     # lineup card holds on the four names
           (44.20, 3.0)]     # burst of skill clips after "monstrueuse"
OUTRO = 3.9                 # end card after the last word
SR = 48000


def stretch_voice(src, dst):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    parts, last = [], 0
    for t, d in STRETCH:
        i = int(t * SR)
        parts += [a[last:i], np.zeros(int(d * SR), np.float32)]
        last = i
    parts.append(a[last:])
    b = np.concatenate(parts)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", dst],
                   input=b.tobytes(), check=True)
    return len(b) / SR


shift = lambda t: t + sum(d for s, d in STRETCH if s <= t)
VOICE = J("voice_long.wav")
voice_len = stretch_voice(J("voice.wav"), VOICE)
words = json.load(open(J("voice.words.json")))
words = [{**w, "w": w["w"].replace(" ?", "?").replace(" !", "!"), "s": shift(w["s"]), "e": shift(w["e"])}
         for w in words]
END = round(words[-1]["e"] + OUTRO, 2)
T = lambda w, n=1: [x["s"] for x in words if x["w"].lower().strip(",.?!") == w][n - 1]  # n-th time a word is said
TE = lambda w, n=1: [x["e"] for x in words if x["w"].lower().strip(",.?!") == w][n - 1]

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
    """Subtitles with silent windows (when the words are already on screen as graphics)."""

    def __init__(self, words, quiet=(), **kw):
        super().__init__(words, **kw)
        self.quiet = quiet

    def draw(self, canvas, t):
        if not any(a <= t < b for a, b in self.quiet):
            super().draw(canvas, t)


# ------------------------------------------------------------------ timeline (cut on the words)
t_et = T("et")                      # end of the intro
t_alors = T("alors")
t_le_fr = T("le", 2)                # "le français"
t_att = T("attention") - 0.08       # mascot
t_olise2 = T("olise", 2)
t_et2 = T("et", 3)                  # "et pourrait être tenté"
t_mais = T("mais")                  # freeze + pause
t_bayern = T("bayern") - 0.12
t_sauf = T("sauf")
t_depart = T("départ") - 0.08
t_et4 = T("et", 4)                  # "et pour le recruter"
t_150 = T("150") - 0.12             # mascot + 150 M€
t_oui = T("oui")
t_mais2 = T("mais", 2)              # mascot "je ferais une exception"
t_imag = T("imaginez")              # lineup card
t_mais3 = T("mais", 3)              # "qui pourrait arrêter ce PSG"
t_entre = T("entre")
t_elim = T("à")
t_arme = T("arme") - 0.24
t_burst = TE("monstrueuse") + 0.15  # skill clips, music only
t_alors2 = T("alors", 2)
t_moi = T("moi")                    # mascot + JE SIGNE
t_abo = T("abonne-toi")             # subscribe
t_end = TE("infos") + 0.1           # end card
bs = [t_burst + i * (t_alors2 - t_burst) / 3 for i in range(4)]

scenes = [
    # intro: crest behind the render, 3D question on top
    Scene(0, t_et, ZigzagBG(t_et, **NAVY), [
        Emblem(K("crest_psg"), y=H * 0.335, width=W * 0.70, t_in=0.04),
        Cutout(K("olise_render"), x=W * 0.53, y=H + 40 - H * 0.60 / 2, height=H * 0.60, anim="pop_rot",
               t_in=0.3, dur=0.26, shadow=True, float_amp=0, rot0=-6),
    ]),
    Scene(t_et, t_alors, clip(OL("refa_000")), trans_in="zoom_in", trans_dur=0.22),
    Scene(t_alors, t_le_fr, clip(OL("v1_035")), trans_in="push_left", trans_dur=0.22),
    Scene(t_le_fr, t_att, clip(OL("v1_036"), z0=1.04, z1=1.0)),
    Scene(t_att, t_olise2, "blue", [mascot()], trans_in="cover_up", trans_dur=0.5, seed=1),
    Scene(t_olise2, t_et2, clip(OL("refb_005"))),
    Scene(t_et2, t_mais, clip(OL("refb_009"))),
    # freeze on the last frame of the previous shot
    Scene(t_mais, t_bayern, clip(OL("refb_009"), start=t_mais - t_et2, speed=0.0, z0=1.07, z1=1.12)),
    Scene(t_bayern, t_sauf, clip(OL("refb_011")), trans_in="zoom_in", trans_dur=0.2),
    Scene(t_sauf, t_depart, clip(OL("refb_018"))),
    Scene(t_depart, t_et4, clip(OL("v1_021")), trans_in="push_left", trans_dur=0.22),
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
    Scene(t_elim, t_arme, clip(OL("refb_019")), trans_in="push_left", trans_dur=0.2),
    Scene(t_arme, t_burst, clip(OL("v1_033"))),
    # burst of skills on the music
    Scene(bs[0], bs[1], clip(OL("refb_013"), z0=1.08, z1=1.0), trans_in="zoom_in", trans_dur=0.18),
    Scene(bs[1], bs[2], clip(OL("v2_041"), z0=1.08, z1=1.0), trans_in="zoom_in", trans_dur=0.18),
    Scene(bs[2], bs[3], clip(OL("refb_016"), z0=1.08, z1=1.0), trans_in="zoom_in", trans_dur=0.18),
    Scene(t_alors2, t_moi, clip(OL("v1_026"), z0=1.0, z1=1.05), trans_in="zoom_in", trans_dur=0.2),
    Scene(t_moi, t_abo, "green", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=4),
    Scene(t_abo, END, "blue", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=5),
]

kw = lambda name: J("kw", name, "f_*.png")
EMO_R, EMO_L, EMO_Y = W * 0.79, W * 0.21, H * 0.72
emo = lambda name, t0, t1, x=EMO_R, y=EMO_Y, s=0.85: Seq(J("emoji", name, "f_*.png"), t0, t1, x, y, scale=s,
                                                         loop=True, pop_in=True)
names = ["name_demb", "name_doué", "name_kvar", "name_olis"]
name_t = [T("dembélé"), T("doué"), T("kvaratskhelia"), T("olise", 4)]
overlays = [
    Seq(kw("kw_olise_psg"), 0.12, t_et, W / 2, H * 0.072, fit_w=W * 0.80),
    Shake(0.3, 0.2, amp=12, rgb=6),
    # reactions
    ZoomBlur(T("fou")), emo("surpris", T("fou"), t_alors),
    emo("monocle", T("real"), t_le_fr, x=EMO_L),
    emo("smirk", T("impossible") - 0.1, t_olise2, x=W * 0.80, y=H * 0.30, s=0.75),
    ZoomBlur(T("impossible")),
    emo("coeurs", T("énormément"), t_et2),
    # pause on "il y a un problème"
    Grade(t_mais, t_bayern),
    Seq(J("pause", "f_*.png"), t_mais, t_bayern, W / 2, H * 0.36, scale=1.35, pop_in=True),
    Pop(K("crest_bayern"), T("bayern"), t_sauf, W * 0.80, H * 0.22, H * 0.13, rot=6),
    emo("enerve", T("absolument"), t_sauf, x=EMO_L),
    emo("reflechir", T("refus"), t_depart),
    Seq(J("neon", "mercato", "f_*.png"), T("mercato") - 0.1, t_et4, W / 2, H * 0.17),
    # 150 M€ over the mascot
    Seq(kw("kw_150m"), T("150"), t_oui, W / 2, H * 0.15, fit_w=W * 0.62),
    Seq(J("emoji", "argent", "f_*.png"), T("millions"), t_oui, W * 0.78, H * 0.70, scale=0.9, skip=14, pop_in=True),
    ZoomBlur(T("énorme")), emo("terrifie", T("énorme"), t_mais2),
    emo("lunettes", T("exception") - 0.1, t_imag, x=W * 0.80, y=H * 0.30, s=0.75),
    *[Pop(K(f), t, t_mais3, W / 2, H * (0.40 + 0.10 * i), H * 0.085, wobble=1.5) for i, (f, t) in
      enumerate(zip(names, name_t))],
    emo("etoiles", T("arrêter"), t_entre),
    Seq(kw("kw_monstrueuse"), T("monstrueuse"), t_burst, W / 2, H * 0.16, fit_w=W * 0.86),
    Shake(T("monstrueuse"), 0.3, amp=20, rgb=10),
    emo("explose", T("monstrueuse") + 0.05, t_burst, x=W / 2, y=H * 0.76, s=1.0),
    *[Shake(b, 0.22, amp=16, rgb=10) for b in bs[1:3]],
    emo("sueur", T("tirelire"), t_moi),
    Seq(kw("kw_signe"), T("signe") - 0.05, t_abo, W / 2, H * 0.15, fit_w=W * 0.72),
    emo("fete", T("signe"), t_abo, x=W * 0.80, y=H * 0.30, s=0.8),
    Pop(K("btn_sub"), t_abo + 0.1, t_abo + 1.15, W / 2, H * 0.17, H * 0.085, wobble=0),
    Pop(K("btn_subbed"), t_abo + 1.15, END, W / 2, H * 0.17, H * 0.085, wobble=0),
    # end card: neon question (CapCut kit) under the mascot + wink
    Seq(J("neon", "signe", "f_*.png"), t_end, END, W / 2, H * 0.86),
    emo("clin", t_end + 0.2, END, x=W * 0.80, y=H * 0.32, s=0.75),
    # the name pills replace the subtitles while the four names are said
    QuietSubtitles(words, colors=SENTIMENT, quiet=[(name_t[0], t_mais3), (t_burst + 0.25, t_alors2)]),
]
video = Video(scenes, overlays, END)

L = lambda n: J("sfx", n + ".wav")
S = lambda n: A("sfx", n + ".wav")
cuts = [t_olise2, t_bayern, t_et4, t_mais3, t_entre, t_alors2]
sfx = [
    (L("impact_logo_intro"), 0.04, -12), (L("whoosh_quick_accent"), 0.28, -13), (L("sparkle_poof_hit"), 0.14, -14),
    (L("whoosh_cinematic_fast"), t_et - 0.08, -11), (L("whoosh_transitions"), t_alors - 0.05, -14),
    *[(L("whoosh_transitions"), t - 0.04, -15) for t in cuts],
    (L("pop_bubble"), T("fou"), -14), (L("impact_quick_zoom"), T("fou"), -14),
    (L("whoosh_fast"), t_att - 0.05, -11), (S("pop"), t_att + 0.05, -10), (L("impact_quick_zoom"), T("impossible"), -13),
    (L("pop_bubble"), T("énormément"), -15),
    (L("glitch_digital_break"), t_mais, -12), (L("bass_short_hit"), t_mais, -10),
    (L("pop_hard_click"), T("bayern"), -11), (L("whoosh_transitions"), t_depart - 0.04, -15),
    (L("sparkle_hybrid_transition"), T("mercato") - 0.1, -15),
    (L("whoosh_fast"), t_150 - 0.05, -11), (L("impact_quick_zoom"), T("150"), -10),
    (L("money_coins_clink"), T("millions") + 0.05, -9), (L("impact_quick_zoom"), T("énorme"), -12),
    (L("whoosh_sweep_fast"), t_mais2 - 0.05, -11), (S("pop"), t_mais2 + 0.05, -10),
    (L("whoosh_quick_accent"), t_imag - 0.05, -11),
    *[(L("pop_hard_click"), t, -11) for t in name_t[:3]], (L("sparkle_poof_hit"), name_t[3], -11),
    (L("impact_quick_zoom"), T("monstrueuse"), -9),
    *[(L("whoosh_cinematic_fast"), b - 0.06, -11) for b in bs[:3]], (L("bass_short_hit"), bs[1], -12),
    (L("whoosh_fast"), t_moi - 0.05, -11), (L("punch_boxing_glove"), T("signe"), -10),
    (L("whoosh_sweep_fast"), t_abo - 0.05, -12), (L("pop_electric"), t_abo + 0.1, -12),
    (L("ui_achievement"), t_abo + 1.15, -14), (L("sparkle_poof_hit"), t_end, -13),
]
music = J("music.mp3") if os.path.exists(J("music.mp3")) else A("music", "bed_125bpm.wav")
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=VOICE, music=music, sfx=sfx, music_db=-21)
print(f"length {END:.2f} s (voice {voice_len:.2f} s)")
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
video.render(out, audio)
print("done", out)
