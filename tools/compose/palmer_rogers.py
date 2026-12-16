"""Episode 'Palmer & Rogers, 12 femmes et la police' (~63 s), channel look with the blue-ball mascot.

Hook (0-6 s): both renders in front of the Chelsea crest on a navy zigzag, '12 FEMMES' in 3D from the first
frame, the party picture the user supplied on 'douze femmes' (shown with an 'IMAGE GÉNÉRÉE PAR IA' label),
twelve animated emojis popping in at the bottom, a -18 badge, then police lights + 'POLICE' + a neon 05:00.
Story: one clip per phrase, hotel photos supplied by the user (kit/photo_*.jpg, Ken Burns) with neon titles,
refused stamp, police strobe, sunrise, a debate with two extruded 3D cards JEUNESSE vs PAS SÉRIEUX over the mascot, a skill burst on the music, end card.

Usage: python palmer_rogers.py WORK_DIR OUT.mp4     (STILLS=0.5,12 ... -> check frames)
WORK_DIR (nothing of it is in the repository):
  voice.wav, voice.words.json     voice + word timings (faster-whisper)
  music.mp3                       music bed
  kw/kw_*                         Text3D Studio sequences (12femmes, police, 15000, 5h, paspro, refuse, camp)
  neon/clock, hotel, mayfair, camp   CapCut kit 'texte néon' exports
  kit/*.png                       crest, renders, mascot (blue ball head), silhouette, badge18, icons
  bank/<player>/*.mp4             clip bank (tools/clips/build_bank.py)
  emoji/<name>/f_*.png            animated emojis (pack .mov -> PNG with alpha)
  pause/f_*.png, sfx/*.wav
"""
import json, os, subprocess, sys
from dataclasses import dataclass

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from engine import (W, H, Scene, Cutout, Seq, Subtitles, ZoomBlur, Clip, Still, Video, Flash, mix, clamp01)
from intro_fx import ZigzagBG, Emblem
from fx_footage import Shake, Pop
from fx_night import NightBG, Strobe, EmojiCrowd, DebateCards, Sunrise, FitStill

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
K = lambda n: J("kit", n + ".png")
K2 = lambda n: J("kit", n + ".jpg")

# ------------------------------------------------------------------ voice, stretched past one minute
STRETCH = [(0.0, 0.5),                    # renders land before the first word
           (5.60, 0.3), (8.95, 0.3), (16.65, 0.3),
           (21.50, 0.25), (22.42, 0.35),  # beat before / after "Douze !"
           (27.56, 0.25), (33.15, 0.3), (34.84, 0.25),
           (47.85, 2.4)]                  # skill burst after "match décisif"
OUTRO = 3.0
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
FIX = {("se", 6.54): "ce"}            # "Ces deux joueurs, ce sont..." (transcription)
words = [{**w, "w": FIX.get((w["w"], round(w["s"], 2)), w["w"]), "s": shift(w["s"]), "e": shift(w["e"])}
         for w in words]
END = round(words[-1]["e"] + OUTRO, 2)
key = lambda x: x["w"].lower().strip(",.?! ")
T = lambda w, n=1: [x["s"] for x in words if key(x) == w][n - 1]
TE = lambda w, n=1: [x["e"] for x in words if key(x) == w][n - 1]

RED, GREEN = "#FF3B3B", "#7CFF4F"
SENTIMENT = {**{w: RED for w in ("police", "refuse", "dehors", "escorté", "manque", "professionnalisme",
                                 "grave", "sérieux")},
             **{w: GREEN for w in ("15", "000", "livres", "millionnaires", "riche", "jeunesse", "droit")}}

NAVY = dict(base="#0A1A4A", line="#071236", centre="#1C3C9A")
P = lambda n: J("bank", "cole_palmer", f"cole_palmer_{n}.mp4")
R = lambda n: J("bank", "morgan_rogers", f"morgan_rogers_c_{n:03d}.mp4")
clip = lambda path, **kw: Clip(path, **{"z0": 1.0, "z1": 1.07, **kw})
MASCOT = K("mascot_bust")
mascot = lambda: Cutout(MASCOT, x=W / 2, y=H * 0.525, height=H * 0.50, anim="grow", dur=0.25, shadow=True,
                        float_amp=5)
night = lambda a, b, seed=3: NightBG(b - a, seed=seed)
# debate: the mascot sits lower, the two 3D cards above it
mascot_low = lambda: Cutout(MASCOT, x=W / 2, y=H * 0.77, height=H * 0.44, anim="grow", dur=0.25, shadow=True,
                            float_amp=5)


def hook_card(t0):
    return [Emblem(K("crest_chelsea"), y=H * 0.37, width=W * 0.64, t_in=0.04),
            Cutout(K("palmer_render"), x=W * 0.29, y=H + 30 - H * 0.56 / 2, height=H * 0.56, anim="pop_rot",
                   t_in=t0, dur=0.26, shadow=True, float_amp=0, rot0=-7),
            Cutout(K("rogers_render"), x=W * 0.73, y=H + 30 - H * 0.58 / 2, height=H * 0.58, anim="pop_rot",
                   t_in=t0 + 0.18 if t0 else 0.05, dur=0.26, shadow=True, float_amp=0, rot0=7)]


class QuietSubtitles(Subtitles):
    def __init__(self, words, quiet=(), **kw):
        super().__init__(words, **kw)
        self.quiet = quiet

    def draw(self, canvas, t):
        if not any(a <= t < b for a, b in self.quiet):
            super().draw(canvas, t)


@dataclass
class Grade:
    start: float
    end: float
    sat: float = 0.2
    gain: float = 0.75

    def draw(self, canvas, t):
        if not self.start <= t < self.end:
            return
        k = clamp01((t - self.start) / 0.08)
        g = canvas.mean(2, keepdims=True)
        canvas[:] = canvas * (1 - k) + (g + (canvas - g) * self.sat) * self.gain * k


# ------------------------------------------------------------------ timeline (cut on the words)
t_douze = T("douze")
t_pol1 = T("et") - 0.04                 # "et la police à 5h du matin"
t_ces = T("ces")
t_cole = T("cole")
t_morgan = T("morgan")
t_selon = T("selon") - 0.06
t_a_may = T("à", 2)                     # "à Mayfair"
t_un = T("un")                          # "Un palace"
t_15 = T("15")
t_il = T("il")                          # "Il est 5h du matin"
t_palmer2 = T("palmer", 2)
t_rogers3 = T("rogers", 2)
t_avec = T("avec")
t_et_douze = T("douze", 2) - 0.45       # "et douze femmes"
t_douze3 = T("douze", 3)                # "Douze !"
t_hotel = T("l'hôtel")
t_le_ton = T("ton") - 0.12
t_police2 = TE("monte") + 0.02          # "et la police finit par les raccompagner"
t_imag = T("imagine")
t_meill = T("meilleur") - 0.1
t_escorte = T("escorté")
t_avant = T("avant")
t_alors = T("alors")
t_pour = T("pour")
t_ils = T("ils")
t_pour2 = T("pour", 2)
t_en = T("en")
t_chelsea2 = T("chelsea", 2)
t_angl = T("l'angleterre")
t_quelq = T("à", 3)
t_burst = TE("décisif") + 0.12
t_et_toi = T("toi") - 0.15
t_jeun = T("jeunesse")
t_dis = T("dis-le")
t_abo = T("abonne-toi")
t_end = TE("bruit") + 0.05
bs = [t_burst + i * (t_et_toi - t_burst) / 3 for i in range(4)]

scenes = [
    # ---- hook: renders in front of the crest -> the party photo on "douze femmes" -> police lights
    Scene(0, t_douze, ZigzagBG(t_ces, **NAVY), hook_card(0.18)),
    Scene(t_douze, t_pol1, FitStill(K2("photo_party"), z0=1.12, z1=1.0), trans_in="zoom_in", trans_dur=0.18),
    Scene(t_pol1, t_ces, ZigzagBG(t_ces, **NAVY), hook_card(0.0), trans_in="zoom_in", trans_dur=0.18),
    Scene(t_ces, t_cole, clip(P("b_crop_013")), trans_in="zoom_in", trans_dur=0.22),
    Scene(t_cole, t_morgan, clip(P("a_002")), trans_in="push_left", trans_dur=0.2),
    Scene(t_morgan, t_selon, clip(R(5)), trans_in="push_left", trans_dur=0.2),
    Scene(t_selon, t_a_may, "red", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=1),
    # ---- the night: illustrated cards
    Scene(t_a_may, t_un, Still(K2("photo_20"), z0=1.0, z1=1.22, fx=0.62, fy=0.42), bg_dim=0.12,
          trans_in="cover_left", trans_dur=0.35),
    Scene(t_un, t_il, Still(K2("photo_24"), z0=1.12, z1=1.0, fx=0.5, fy=0.5), bg_dim=0.2, trans_in="zoom_in",
          trans_dur=0.2),
    Scene(t_il, t_palmer2, clip(R(20)), trans_in="zoom_in", trans_dur=0.2),
    Scene(t_palmer2, t_rogers3, clip(P("b_crop_015"))),
    Scene(t_rogers3, t_avec, clip(R(17))),
    Scene(t_avec, t_et_douze, clip(R(14)), trans_in="push_left", trans_dur=0.2),
    Scene(t_et_douze, t_hotel, FitStill(K2("photo_party"), z0=1.0, z1=1.6), trans_in="cover_up", trans_dur=0.35),
    Scene(t_hotel, t_le_ton, Still(K2("photo_23"), z0=1.0, z1=1.15, fx=0.55, fy=0.45), bg_dim=0.08,
          trans_in="zoom_in", trans_dur=0.2),
    Scene(t_le_ton, t_police2, clip(R(10)), trans_in="zoom_in", trans_dur=0.18),
    Scene(t_police2, t_imag, Still(K2("photo_22"), z0=1.18, z1=1.02, fx=0.5, fy=0.65), bg_dim=0.4, trans_in="cut"),
    Scene(t_imag, t_meill, clip(P("a_002"), start=0.4, z0=1.12, z1=1.2), trans_in="zoom_in", trans_dur=0.2),
    Scene(t_meill, t_escorte, clip(P("b_crop_004"))),
    Scene(t_escorte, t_avant, clip(P("a_000"))),
    Scene(t_avant, t_alors, clip(P("a_003"))),
    Scene(t_alors, t_pour, "red", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=2),
    # ---- the debate
    Scene(t_pour, t_ils, "blue", [mascot_low()], seed=5, trans_in="cover_left", trans_dur=0.35),
    Scene(t_ils, t_pour2, clip(P("b_crop_017")), trans_in="zoom_in", trans_dur=0.2),
    Scene(t_pour2, t_en, "blue", [mascot_low()], seed=6, trans_in="cover_right", trans_dur=0.35),
    Scene(t_en, t_chelsea2, clip(P("b_crop_007")), trans_in="zoom_in", trans_dur=0.2),
    Scene(t_chelsea2, t_angl, clip(R(12))),
    Scene(t_angl, t_quelq, clip(P("a_001")), trans_in="push_left", trans_dur=0.2),
    Scene(t_quelq, t_burst, clip(R(9))),
    # ---- skill burst on the music
    Scene(bs[0], bs[1], clip(R(13), z0=1.08, z1=1.0), trans_in="zoom_in", trans_dur=0.18),
    Scene(bs[1], bs[2], clip(P("b_crop_008"), z0=1.08, z1=1.0), trans_in="zoom_in", trans_dur=0.18),
    Scene(bs[2], bs[3], clip(R(22), z0=1.08, z1=1.0), trans_in="zoom_in", trans_dur=0.18),
    # ---- question + end card
    Scene(t_et_toi, t_jeun, "green", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=3),
    Scene(t_jeun, t_dis, "blue", [mascot_low()], trans_in="cover_left", trans_dur=0.3, seed=7),
    Scene(t_dis, END, "red", [mascot()], trans_in="cover_up", trans_dur=0.45, seed=4),
]

kw = lambda name: J("kw", name, "f_*.png")
CROWD = [J("emoji", n, "f_*.png") for n in ("bisous", "chaud", "coeurs", "bisous_am", "rougir", "smirk")]
neon = lambda name: J("neon", name, "f_*.png")
EMO_R, EMO_L, EMO_Y = W * 0.80, W * 0.20, H * 0.72
emo = lambda name, t0, t1, x=EMO_R, y=EMO_Y, s=0.85: Seq(J("emoji", name, "f_*.png"), t0, t1, x, y, scale=s,
                                                         loop=True, pop_in=True)
t_police1 = T("police")
t_5h = T("5h")
vs_hl = [(t_pour, t_ils, 0), (t_pour2, t_en, 1), (t_jeun, T("ou", 1) + 0.1, 0), (T("ou", 1) + 0.1, t_dis, 1)]
overlays = [
    # hook
    Seq(kw("kw_12femmes"), 0.05, t_pol1, W / 2, H * 0.075, fit_w=W * 0.84),
    Shake(t_douze, 0.25, amp=16, rgb=8),
    Pop(K("ia_label"), t_douze, t_pol1, W / 2, H * 0.155, H * 0.032, wobble=0, shadow=False),
    emo("chaud", T("femmes"), t_pol1, x=W * 0.80, y=H * 0.78, s=0.85),
    EmojiCrowd(CROWD, t_pol1, t_ces, n=12, stagger=0.03, cx=W / 2, cy=H * 1.02, rx=W * 0.47,
               ry=H * 0.20, size=W * 0.19, a0=165, a1=15),
    Pop(K("badge18"), T("femmes") - 0.05, t_pol1, W * 0.5, H * 0.76, H * 0.11, mode="stamp", rot=-10),
    emo("surpris", t_douze + 0.1, t_pol1, x=W * 0.20, y=H * 0.78, s=0.85),
    Strobe(t_pol1, t_ces + 0.25),
    Seq(kw("kw_police"), t_police1 - 0.06, t_ces, W / 2, H * 0.075, fit_w=W * 0.70),
    Shake(t_police1, 0.25, amp=14, rgb=10),
    emo("peur", t_police1, t_ces, x=W * 0.16, y=H * 0.25, s=0.75),
    Seq(neon("clock"), t_5h - 0.05, t_ces, W / 2, H * 0.165, scale=0.8),
    # who
    ZoomBlur(t_cole), ZoomBlur(t_morgan),
    emo("sourcils", T("sun"), t_a_may, x=W * 0.80, y=H * 0.30, s=0.75),
    # Mayfair / palace
    Seq(neon("mayfair"), t_a_may + 0.05, t_un, W / 2, H * 0.33),
    emo("lunettes", T("riche"), t_un, x=W * 0.80, y=H * 0.72, s=0.85),
    Seq(neon("hotel"), t_un, t_il, W / 2, H * 0.30),
    Pop(K("stars5"), T("palace"), t_il, W / 2, H * 0.36, H * 0.045, wobble=0, shadow=False),
    Seq(kw("kw_15000"), t_15 - 0.05, t_il, W / 2, H * 0.12, fit_w=W * 0.78),
    emo("argent", T("livres"), t_il, x=W * 0.80, y=H * 0.72, s=0.9),
    ZoomBlur(t_15),
    # 5h, arrivals
    Seq(neon("clock"), T("5h", 2) - 0.05, t_palmer2, W / 2, H * 0.30, scale=0.95),
    Seq(kw("kw_5h"), T("5h", 2) - 0.05, t_palmer2, W / 2, H * 0.12, fit_w=W * 0.78),
    emo("smirk", T("amis"), t_et_douze, x=W * 0.80, y=H * 0.30, s=0.75),
    # "et douze femmes. Douze !"
    Seq(kw("kw_12femmes"), T("douze", 2) - 0.05, t_hotel, W / 2, H * 0.075, fit_w=W * 0.84),
    Pop(K("ia_label"), t_et_douze, t_hotel, W / 2, H * 0.155, H * 0.032, wobble=0, shadow=False),
    Pop(K("badge18"), t_douze3, t_hotel, W * 0.80, H * 0.72, H * 0.12, mode="stamp", rot=-10),
    Shake(t_douze3, 0.35, amp=24, rgb=14), Flash(t_douze3, "#FFFFFF", 0.25, 0.5),
    emo("explose", t_douze3 + 0.05, t_hotel, x=W * 0.20, y=H * 0.72, s=0.9),
    # refused
    Seq(kw("kw_refuse"), T("refuse") - 0.06, t_le_ton, W / 2, H * 0.14, fit_w=W * 0.74),
    Pop(K("cross_red"), T("refuse"), t_le_ton, W * 0.78, H * 0.30, H * 0.14, mode="stamp", rot=-8),
    emo("neutre", T("tous"), t_le_ton, x=W * 0.20, y=H * 0.72, s=0.85),
    Shake(T("refuse"), 0.2, amp=12, rgb=6),
    emo("enerve", T("monte"), t_police2, x=W * 0.80, y=H * 0.30, s=0.75),
    Shake(T("monte"), 0.25, amp=14, rgb=8),
    # police escorts them out
    Strobe(t_police2, t_imag + 0.3),
    Seq(kw("kw_police"), T("police", 2) - 0.06, t_imag, W / 2, H * 0.30, fit_w=W * 0.78),
    emo("peur", T("police", 2), t_imag, x=W / 2, y=H * 0.75, s=0.95),
    # "escorté par la police avant même le lever du soleil"
    Strobe(t_escorte, t_avant, strength=0.6),
    Pop(K("crest_chelsea"), T("chelsea"), t_escorte, W * 0.80, H * 0.24, H * 0.12, rot=6),
    Sunrise(T("lever"), t_alors),
    emo("gene", T("soleil"), t_alors, x=W * 0.80, y=H * 0.30, s=0.75),
    # debate
    emo("reflechir", T("grave"), t_pour, x=W * 0.80, y=H * 0.30, s=0.75),
    DebateCards(K("card_jeunesse"), K("card_passerieux"), t_pour, t_ils, y=H * 0.26, hl=vs_hl, vs=kw("kw_vs")),
    emo("argent", T("millionnaires"), t_ils, x=W * 0.84, y=H * 0.50, s=0.75),
    emo("lunettes", T("24"), t_pour2, x=W * 0.80, y=H * 0.30, s=0.75),
    DebateCards(K("card_jeunesse"), K("card_passerieux"), t_pour2, t_en, y=H * 0.26, hl=vs_hl, vs=kw("kw_vs")),
    emo("enerve", T("professionnalisme"), t_en, x=W * 0.84, y=H * 0.50, s=0.75),
    Shake(T("professionnalisme"), 0.25, amp=14, rgb=8),
    Pop(K("crest_chelsea"), t_chelsea2, t_angl, W * 0.80, H * 0.24, H * 0.12, rot=6),
    *[Shake(b, 0.22, amp=16, rgb=10) for b in bs[1:3]],
    # question
    emo("sourcils", t_et_toi + 0.1, t_jeun, x=W * 0.80, y=H * 0.30, s=0.75),
    DebateCards(K("card_jeunesse"), K("card_passerieux"), t_jeun, t_dis, y=H * 0.26, hl=vs_hl, vs=kw("kw_vs")),
    Pop(K("btn_sub"), t_abo, t_abo + 0.95, W / 2, H * 0.17, H * 0.085, wobble=0),
    Pop(K("btn_subbed"), t_abo + 0.95, END, W / 2, H * 0.17, H * 0.085, wobble=0),
    Seq(neon("camp"), t_end - 0.6, END, W / 2, H * 0.86),
    emo("clin", t_end - 0.4, END, x=W * 0.80, y=H * 0.32, s=0.75),
    QuietSubtitles(words, colors=SENTIMENT, quiet=[(t_burst + 0.2, t_et_toi)]),
]
video = Video(scenes, overlays, END)

L = lambda n: J("sfx", n + ".wav")
sfx = [
    (L("impact_logo_intro"), 0.04, -12), (L("whoosh_quick_accent"), 0.16, -13), (L("whoosh_quick_accent"), 0.34, -13),
    (L("impact_quick_zoom"), t_douze, -10), *[(L("pop_bubble"), t_douze + 0.06 * i, -20) for i in range(0, 12, 2)],
    (L("punch_boxing_short"), T("femmes"), -12),
    (L("siren_a"), t_pol1, -14), (L("bass_short_hit"), t_police1, -10), (L("glitch_short"), t_5h, -15),
    (L("whoosh_cinematic_fast"), t_ces - 0.08, -11),
    *[(L("whoosh_transitions"), t - 0.04, -15) for t in (t_cole, t_morgan, t_palmer2, t_rogers3, t_avec,
                                                          t_meill, t_escorte, t_avant, t_chelsea2, t_angl, t_quelq)],
    (L("whoosh_fast"), t_selon - 0.05, -11), (L("sparkle_hybrid_transition"), t_a_may, -14),
    (L("whoosh_sweep_fast"), t_un - 0.05, -12), (L("impact_quick_zoom"), t_15, -10),
    (L("money_coins_clink"), T("livres"), -10), (L("glitch_short"), T("5h", 2), -15),
    (L("whoosh_quick_accent"), t_et_douze - 0.05, -12),
    *[(L("pop_bubble"), T("douze", 2) - 0.1 + 0.05 * i, -21) for i in range(0, 12, 2)],
    (L("impact_big_cinematic"), t_douze3, -9), (L("bass_short_hit"), t_douze3, -11),
    (L("ui_wrong_buzzer"), T("refuse"), -13), (L("impact_fast_blow"), T("monte"), -12),
    (L("siren_b"), t_police2, -13), (L("bass_short_hit"), T("police", 2), -11),
    (L("whoosh_zoom_vacuum"), t_imag - 0.05, -13), (L("pop_hard_click"), T("chelsea"), -12),
    (L("siren_b"), t_escorte, -19), (L("sparkle_magic_whoosh"), T("lever"), -15),
    (L("whoosh_fast"), t_alors - 0.05, -11),
    (L("whoosh_sweep_fast"), t_pour - 0.05, -12), (L("money_coins_clink"), T("millionnaires"), -13),
    (L("whoosh_sweep_fast"), t_pour2 - 0.05, -12), (L("impact_quick_zoom"), T("professionnalisme"), -11),
    *[(L("whoosh_cinematic_fast"), b - 0.06, -11) for b in bs[:3]], (L("bass_short_hit"), bs[1], -12),
    (L("whoosh_fast"), t_et_toi - 0.05, -11), (L("whoosh_quick_accent"), t_jeun - 0.05, -12),
    (L("whoosh_sweep_fast"), t_dis - 0.05, -12), (L("pop_electric"), t_abo, -12),
    (L("ui_achievement"), t_abo + 0.95, -14), (L("sparkle_poof_hit"), t_end - 0.6, -13),
]
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=VOICE, music=J("music.mp3"), sfx=sfx, music_db=-21)
print(f"length {END:.2f} s (voice {voice_len:.2f} s)")
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
video.render(out, audio)
print("done", out)
