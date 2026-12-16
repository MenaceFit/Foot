"""Episode 'Man City et l'erreur Cole Palmer' (~68 s), channel look with the blue-ball mascot.

Hook with zero latency: the voice starts on frame 0 and frame 0 is already full: Pep Guardiola's
reaction shot, the 3D question 'L'ERREUR ?' already settled (its flip-in is skipped), an emoji and an
impact. On "erreurs" a red cross slams in, on "Chelsea" the Palmer render lands on the crest with a money
rain (green-screen bills keyed out). Then one shot per phrase, 3D numbers (47 M€, 22 BUTS), neon titles,
the 3D debate cards OUI / NON over the mascot for the closing question, end card.

Usage: python city_palmer.py WORK_DIR OUT.mp4     (STILLS=0.0,3 ... -> check frames)
WORK_DIR (nothing of it is in the repository):
  voice.wav, voice.words.json, music.mp3
  kw/kw_*            Text3D Studio sequences (erreur, 47m, 22buts, banc, star, monu, partir, vs)
  neon/sept, city, avis, pep     CapCut kit 'texte néon' exports
  kit/*.png          crest, Palmer render, mascot (blue ball head), cards, buttons, icons
  src/a.mp4 (City), src/c.mp4 (Pep reactions); bank/<name>/*.mp4; ../palmer/bank/cole_palmer
  dollar/f_*.png     falling bills, keyed; emoji/<name>/f_*.png; sfx/*.wav
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from engine import (W, H, Scene, Cutout, Seq, Subtitles, ZoomBlur, Clip, Video, Flash, mix)
from intro_fx import ZigzagBG, Emblem
from fx_footage import Shake, Pop, Mono
from fx_night import DebateCards

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
K = lambda n: J("kit", n + ".png")

words = json.load(open(J("voice.words.json")))
FIX = {("A", 7.06): "À", ("déboursent", 23.16): "débourse", ("qu'il", 27.88): "qui", ("première", 32.74): "Premier",
       ("ligue", 32.98): "League", ("Call", 64.48): "Cole", ("qu'il", 19.1): "qui", ("a", 19.28): "l'a"}
words = [{**w, "w": FIX.get((w["w"], round(w["s"], 2)), w["w"])} for w in words]
OUTRO = 2.6
END = round(words[-1]["e"] + OUTRO, 2)
VOICE = J("voice.wav")
key = lambda x: x["w"].lower().strip(",.?!… ")
T = lambda w, n=1: [x["s"] for x in words if key(x) == w][n - 1]
TE = lambda w, n=1: [x["e"] for x in words if key(x) == w][n - 1]

RED, GREEN = "#FF3B3B", "#7CFF4F"
SENTIMENT = {**{w: RED for w in ("erreurs", "erreur", "monumentale", "peine", "quitter", "difficile", "partir")},
             **{w: GREEN for w in ("talent", "47", "millions", "22", "buts", "explose", "superstar", "stars",
                                   "exceptionnelles")}}
NAVY = dict(base="#0A1A4A", line="#071236", centre="#1C3C9A")
SKY = dict(base="#2F8FD0", line="#1F6FAA", centre="#6CC4F5")
P = lambda n: J("..", "palmer", "bank", "cole_palmer", f"cole_palmer_{n}.mp4")
MC = lambda n: J("bank", "man_city", f"man_city_a_{n:03d}.mp4")
PEP = lambda n: J("bank", "pep", f"pep_b_{n:03d}.mp4")
clip = lambda path, **kw: Clip(path, **{"z0": 1.0, "z1": 1.07, **kw})
MASCOT = K("mascot_bust")
mascot = lambda: Cutout(MASCOT, x=W / 2, y=H * 0.525, height=H * 0.50, anim="grow", dur=0.2, shadow=True,
                        float_amp=5)
mascot_low = lambda: Cutout(MASCOT, x=W / 2, y=H * 0.80, height=H * 0.40, anim="grow", dur=0.2, shadow=True,
                            float_amp=5)
render = lambda t_in=0.0, h=0.62: Cutout(K("palmer_render"), x=W * 0.5, y=H + 30 - H * h / 2, height=H * h,
                                         anim="pop_rot", t_in=t_in, dur=0.18, shadow=True, float_amp=0, rot0=-5)

# ------------------------------------------------------------------ timeline (cut on the words)
t_err = T("erreurs")
t_et = T("et")                       # "Et Chelsea en profite"
t_epoque = T("à")                    # "À l'époque"
t_pourtant = T("pourtant")
t_le_jeune = T("jeune") - 0.1
t_sous = T("sous")
t_il = T("il")                       # "Il commence alors"
t_pour = T("pour")                   # "Pour devenir un grand joueur"
t_sept = T("en", 2)                  # "En septembre 2023"
t_deb = T("et", 2)                   # "et débourse environ 47 millions"
t_la = T("et", 3)                    # "Et là, personne"
t_des = T("dès")
t_expl = T("palmer", 2)              # "Palmer explose"
t_ins = T("il", 3)                   # "Il inscrit 22 buts"
t_devient = T("et", 4)               # "et devient rapidement"
t_ench = T("il", 4)                  # "Il enchaîne"
t_inter = T("devient", 2)            # "devient international"
t_impose = T("et", 5)                # "et s'impose comme"
t_mais = T("mais")
t_cest = T("c'est")                  # "c'est que Manchester City avait déjà"
t_guard = T("guardiola", 2)
t_diff = T("et", 6)                  # "et qu'il était difficile"
t_auj = T("aujourd'hui", 2)
t_tandis = T("tandis")
t_alors = T("alors", 2)
t_end = words[-1]["e"] + 0.05         # end card
BW = 0.5                             # black and white opening

scenes = [
    # ---- hook: everything on screen from frame 0
    Scene(0, t_err, clip(J("src", "c.mp4"), start=0.0, z0=1.12, z1=1.0)),
    Scene(t_err, t_et, clip(J("src", "c.mp4"), start=1.7, z0=1.0, z1=1.1), trans_in="zoom_in", trans_dur=0.12),
    Scene(t_et, t_epoque, ZigzagBG(t_epoque - t_et, **NAVY), [
        Emblem(K("crest_chelsea"), y=H * 0.36, width=W * 0.66, t_in=0.0), render(0.0)],
          trans_in="zoom_in", trans_dur=0.15),
    # ---- City years
    Scene(t_epoque, t_pourtant, clip(MC(0)), trans_in="push_left", trans_dur=0.2),
    Scene(t_pourtant, t_le_jeune, clip(MC(2))),
    Scene(t_le_jeune, t_sous, clip(PEP(0)), trans_in="zoom_in", trans_dur=0.18),
    Scene(t_sous, t_il, clip(PEP(3))),
    Scene(t_il, t_pour, "green", [mascot()], trans_in="cover_up", trans_dur=0.4, seed=1),
    Scene(t_pour, t_sept, clip(MC(3)), trans_in="zoom_in", trans_dur=0.18),
    # ---- the transfer
    Scene(t_sept, t_deb, ZigzagBG(t_deb - t_sept, **NAVY), [
        Emblem(K("crest_chelsea"), y=H * 0.385, width=W * 0.54, t_in=0.05), render(0.35)],
          trans_in="cover_left", trans_dur=0.3),
    Scene(t_deb, t_la, "green", [mascot()], trans_in="cover_up", trans_dur=0.4, seed=2),
    Scene(t_la, t_des, clip(P("a_000")), trans_in="zoom_in", trans_dur=0.18),
    # ---- the explosion at Chelsea
    Scene(t_des, t_expl, clip(P("b_crop_005"))),
    Scene(t_expl, t_ins, clip(P("b_crop_008"), z0=1.12, z1=1.0), trans_in="zoom_in", trans_dur=0.15),
    Scene(t_ins, t_devient, clip(P("a_001"))),
    Scene(t_devient, t_ench, clip(P("b_crop_013")), trans_in="push_left", trans_dur=0.2),
    Scene(t_ench, t_inter, clip(P("b_crop_016"))),
    Scene(t_inter, t_impose, clip(P("b_crop_014"))),
    Scene(t_impose, t_mais, ZigzagBG(t_mais - t_impose, **NAVY), [
        Emblem(K("crest_chelsea"), y=H * 0.36, width=W * 0.66, t_in=0.0), render(0.05)],
          trans_in="cover_up", trans_dur=0.35),
    # ---- the irony
    Scene(t_mais, t_cest, "red", [mascot()], trans_in="cover_up", trans_dur=0.4, seed=3),
    Scene(t_cest, t_guard, clip(MC(1)), trans_in="zoom_in", trans_dur=0.18),
    Scene(t_guard, t_diff, clip(PEP(4))),
    Scene(t_diff, t_auj, clip(J("src", "c.mp4"), start=4.4), trans_in="push_left", trans_dur=0.2),
    Scene(t_auj, t_tandis, clip(P("b_crop_015")), trans_in="zoom_in", trans_dur=0.18),
    Scene(t_tandis, t_alors, clip(PEP(5))),
    # ---- the question: 3D cards over the mascot
    Scene(t_alors, t_end, "blue", [mascot_low()], trans_in="cover_up", trans_dur=0.4, seed=4),
    Scene(t_end, END, "red", [mascot()], trans_in="cover_up", trans_dur=0.4, seed=5),
]

kw = lambda name: J("kw", name, "f_*.png")
neon = lambda name: J("neon", name, "f_*.png")
EMO_R, EMO_L, EMO_Y = W * 0.80, W * 0.20, H * 0.72
emo = lambda name, t0, t1, x=EMO_R, y=EMO_Y, s=0.85, pop=True: Seq(J("emoji", name, "f_*.png"), t0, t1, x, y,
                                                                   scale=s, loop=True, pop_in=pop)
money = lambda t0, t1: Seq(J("dollar", "f_*.png"), t0, t1, W / 2, H / 2, scale=H / 966, loop=True, out="cut")
q_hl = [(t_alors + 0.8 * i, t_alors + 0.8 * (i + 1), i % 2) for i in range(int((t_end - t_alors) / 0.8) + 1)]
overlays = [
    # hook: 3D question already formed on frame 0; the footage is black and white for 0.5 s, then colour
    Mono(0.0, BW, fade=0.06), ZoomBlur(BW), Flash(BW, "#FFFFFF", 0.12, 0.35),
    Seq(kw("kw_erreur"), 0.0, t_et, W / 2, H * 0.10, fit_w=W * 0.80, skip=14),
    Shake(0.0, 0.18, amp=9, rgb=8),
    emo("terrifie", 0.0, t_err, x=W * 0.80, y=H * 0.74, s=0.9, pop=False),
    Seq(neon("city"), 0.0, t_err, W / 2, H * 0.19, scale=0.9, skip=12),
    Seq(J("cross3d", "f_*.png"), t_err, t_et, W / 2, H * 0.40, scale=1.35, skip=2, pop_in=False),
    Shake(t_err, 0.3, amp=24, rgb=14), Flash(t_err, "#FF2020", 0.25, 0.35),
    emo("pleurer", t_err + 0.05, t_et, x=W * 0.80, y=H * 0.74, s=0.9),
    money(t_et + 0.05, t_epoque), emo("argent", T("profite"), t_epoque, x=W * 0.82, y=H * 0.30, s=0.75),
    Shake(t_et, 0.2, amp=14, rgb=8),
    # City
    Seq(neon("city"), T("manchester", 2) - 0.05, t_pourtant, W / 2, H * 0.18),
    emo("etoiles", T("talent"), t_le_jeune, x=W * 0.80, y=H * 0.30, s=0.75),
    Seq(kw("kw_banc"), T("temps") - 0.06, t_il, W / 2, H * 0.12, fit_w=W * 0.80),
    Seq(neon("pep"), t_sous, t_il, W / 2, H * 0.26),
    emo("triste", T("peine"), t_sous, x=W * 0.80, y=H * 0.72, s=0.85),
    emo("reflechir", t_il + 0.1, t_pour, x=W * 0.80, y=H * 0.30, s=0.75),
    Seq(kw("kw_partir"), T("quitter") - 0.06, t_sept, W / 2, H * 0.12, fit_w=W * 0.66),
    Shake(T("quitter"), 0.22, amp=14, rgb=8),
    # transfer
    Seq(neon("sept"), t_sept + 0.05, t_deb, W / 2, H * 0.16),
    Pop(K("check_green"), T("miser"), t_deb, W * 0.80, H * 0.70, H * 0.10, mode="stamp"),
    Seq(kw("kw_47m"), T("47") - 0.06, t_la, W / 2, H * 0.15, fit_w=W * 0.62),
    money(T("47"), t_la), ZoomBlur(T("47")),
    emo("argent", T("millions"), t_la, x=W * 0.80, y=H * 0.70, s=0.9),
    emo("monocle", T("personne"), t_des, x=W * 0.80, y=H * 0.30, s=0.75),
    # explosion
    ZoomBlur(T("explose")), Shake(T("explose"), 0.3, amp=20, rgb=12),
    emo("explose", T("explose"), t_ins, x=W * 0.80, y=H * 0.72, s=0.9),
    Seq(kw("kw_22buts"), T("22") - 0.06, t_devient, W / 2, H * 0.13, fit_w=W * 0.70), ZoomBlur(T("22")),
    emo("fete", T("buts"), t_devient, x=W * 0.80, y=H * 0.72, s=0.9),
    Pop(K("crest_chelsea"), T("chelsea", 3), t_ench, W * 0.80, H * 0.24, H * 0.12, rot=6),
    emo("lunettes", T("exceptionnelles"), t_inter, x=W * 0.80, y=H * 0.30, s=0.75),
    Seq(kw("kw_star"), T("stars") - 0.06, t_mais, W / 2, H * 0.085, fit_w=W * 0.80),
    emo("etoiles", T("stars"), t_mais, x=W * 0.82, y=H * 0.22, s=0.75),
    # irony
    emo("smirk", T("ironique"), t_cest, x=W * 0.80, y=H * 0.30, s=0.75),
    emo("monocle", T("yeux"), t_guard, x=W * 0.80, y=H * 0.72, s=0.85),
    emo("gene", T("difficile"), t_auj, x=W * 0.80, y=H * 0.30, s=0.75),
    emo("grand", T("superstar"), t_tandis, x=W * 0.80, y=H * 0.72, s=0.85), ZoomBlur(T("superstar")),
    emo("pleurer", T("supporters"), t_alors, x=W * 0.80, y=H * 0.72, s=0.85),
    # question
    DebateCards(K("card_oui"), K("card_non"), t_alors, t_end, y=H * 0.26, hl=q_hl, vs=kw("kw_vs")),
    Seq(kw("kw_monu"), T("monumentale") - 0.06, t_end, W / 2, H * 0.085, fit_w=W * 0.80),
    Shake(T("monumentale"), 0.25, amp=14, rgb=8),
    # end card
    Pop(K("btn_sub"), t_end, t_end + 0.9, W / 2, H * 0.17, H * 0.085, wobble=0),
    Pop(K("btn_subbed"), t_end + 0.9, END, W / 2, H * 0.17, H * 0.085, wobble=0),
    Seq(neon("avis"), t_end + 0.1, END, W / 2, H * 0.86),
    emo("clin", t_end + 0.2, END, x=W * 0.80, y=H * 0.32, s=0.75),
    Subtitles(words, colors=SENTIMENT),
]
video = Video(scenes, overlays, END)

L = lambda n: J("sfx", n + ".wav")
WH = ["whoosh_transitions", "whoosh_quick_accent", "whoosh_sweep_fast"]
cuts = [t_epoque, t_pourtant, t_le_jeune, t_sous, t_pour, t_la, t_des, t_expl, t_ins, t_devient, t_ench, t_inter,
        t_cest, t_guard, t_diff, t_auj, t_tandis]
sfx = [
    (L("impact_big_cinematic"), 0.0, -9), (L("bass_short_hit"), 0.0, -11),
    (L("impact_quick_zoom"), t_err, -9), (L("ui_wrong_buzzer"), t_err + 0.02, -13), (L("glitch_digital_break"), t_err, -15),
    (L("whoosh_cinematic_fast"), t_et - 0.08, -11), (L("money_casino_win"), t_et + 0.05, -16, 0.9),
    *[(L(WH[i % 3]), t - 0.04, -17) for i, t in enumerate(cuts)],
    (L("camera_shutter_hard"), BW - 0.02, -12), (L("impact_quick_zoom"), BW, -13),
    (L("sparkle_hybrid_transition"), T("manchester", 2), -16), (L("impact_quick_zoom"), T("temps"), -12),
    (L("whoosh_fast"), t_il - 0.05, -11), (L("impact_fast_blow"), T("quitter"), -12),
    (L("whoosh_sweep_fast"), t_sept - 0.05, -12), (L("pop_hard_click"), T("miser"), -12),
    (L("whoosh_fast"), t_deb - 0.05, -11), (L("impact_quick_zoom"), T("47"), -10),
    (L("money_coins_clink"), T("millions"), -9), (L("money_bag_drop"), T("47") + 0.4, -13),
    (L("impact_big_cinematic"), T("explose"), -10), (L("impact_quick_zoom"), T("22"), -10),
    (L("crowd_cheer_victory"), T("buts"), -20, 2.0), (L("pop_hard_click"), T("chelsea", 3), -12),
    (L("whoosh_sweep_fast"), t_impose - 0.05, -12), (L("sparkle_poof_hit"), T("stars"), -12),
    (L("whoosh_fast"), t_mais - 0.05, -11), (L("impact_quick_zoom"), T("superstar"), -12),
    (L("whoosh_fast"), t_alors - 0.05, -11), (L("impact_quick_zoom"), T("monumentale"), -10),
    (L("whoosh_sweep_fast"), t_end - 0.05, -12), (L("pop_electric"), t_end, -12),
    (L("ui_achievement"), t_end + 0.9, -14),
]
# every sound is cut short: no long tail (coin rattles, crowd, reverb) under the voice
sfx = [(p, t, db, *(cap or [1.4])) for p, t, db, *cap in sfx]
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=VOICE, music=J("music.mp3"), sfx=sfx, music_db=-21)
print(f"length {END:.2f} s")
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
video.render(out, audio)
print("done", out)
