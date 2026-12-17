"""Episode 'Haaland vs l'arbitre John Brooks' (~75 s), in the 'DA Story' look (docs/DA_STORY.md).

Hook = the translated quote of the row (yellow italics, cinema bars, grain), then a sober documentary:
glass date pill, score card that follows the goals, giant gold '96E', rubber stamps, the 5-0 vote
panel of the experts, a dark 'mystery' card before each reveal, archive photos tagged as such.

Usage: python haaland_brooks.py WORK_DIR OUT.mp4     (STILLS=0.0,3 ... -> check frames)
WORK_DIR (nothing of it is in the repository):
  voice.wav, raw_words.json (faster-whisper words), music.mp3 (Mixkit, already cut to start)
  sh/*.mp4    shots made with tools/clips/sr_clip.py (shots.txt)
  kit/        face_haaland.png, face_brooks.png, logo_ball.png, card_oui.png, card_non.png
  src/26.webp, src/27.webp   archive photos (Dec. 2023, Man City - Tottenham, referee Simon Hooper)
  ../city/kw/kw_vs (Text3D 'VS'), ../palmer/sfx
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from engine import W, H, Scene, Clip, Still, Video, Flash, ZoomBlur, mix, paste, clamp01
from fx_footage import Shake, Mono
from fx_night import DebateCards, FitStill
from fx_story import (StorySubs, Quote, BigWord, NameTag, DatePill, ScoreCard, GoldBadge, Stamp, VotePanel,
                      Mystery, MicCard, ArchiveTag, DarkBG, Grain, Watermark, portrait, to_arr, pop, fade_out,
                      styled, text_mask, font, MONT, ANTON, GOLD, rounded, gold_border,
                      PunchSubs, Punch, Spotlight, RedPulse, Glitch)

work, out = sys.argv[1], sys.argv[2]
J = lambda *p: os.path.join(work, *p)
K = lambda n: J("kit", n)

# ------------------------------------------------------------------ words (merge "l" + "'embrouille")
raw = json.load(open(J("raw_words.json")))
words = []
for w in raw:
    if words and w["w"][:1] in "'-":
        words[-1] = {**words[-1], "w": words[-1]["w"] + w["w"], "e": w["e"]}
    else:
        words.append(dict(w))
FIX = {"Allende": "Haaland", "Allende.": "Haaland.", "Averts": "Havertz", "Guardiol": "Gvardiol",
       "Gioquerez": "Gyökeres", "l'Emy": "l'Emirates.", "De": "Deux", "siffler": "sifflet", "aux": "au",
       "cameraman": "caméraman", "première": "Premier", "ligue": "League", "Dona": "Donnarumma.",
       "sans-froid,": "sang-froid,", "en": "envolés.", "Var": "VAR", "Fernandez": "Fernández",
       "média.": "médias.", "stars.": "star."}
DROP = {("Rates.", 14.90), ("Roma.", 61.80), ("volet.", 69.28)}
fixed = []
for w in words:
    if (w["w"], round(w["s"], 2)) in DROP:
        fixed[-1]["e"] = w["e"]
        continue
    t = w["w"]
    if t == "en" and round(w["s"], 2) != 69.16:
        pass
    elif t in FIX:
        t = FIX[t]
    fixed.append({**w, "w": t})
words = fixed
key = lambda x: x["w"].lower().strip(",.?!:«» ")
T = lambda w, n=1: [x["s"] for x in words if key(x) == w][n - 1]
END = round(words[-1]["e"] + 2.0, 2)

t_ca, t_et1, t_on = T("ça"), T("et", 2), T("on")
t_ars, t_haa, t_hav, t_enzo = T("arsenal"), T("haaland", 2), T("havertz"), T("enzo")
t_puis, t_etla = T("puis"), T("et", 3)
t_gv, t_tout, t_brk, t_var = T("gvardiol"), T("tout", 2), T("brooks", 2), T("et", 4)
t_au, t_dap, t_eten = T("au"), T("d'après"), T("et", 5)
t_puis2, t_on2, t_sauf = T("puis", 2), T("on", 2), T("sauf")
t_pen, t_etle, t_pour = T("le", 10), T("et", 6), T("pour", 2)
t_haa3, t_deux2, t_alors = T("haaland", 4), T("deux", 3), T("alors")
t_quote1 = T("regarde", 2)
t_quote2 = T("va")

# ------------------------------------------------------------------ shots
S = lambda n, **kw: Clip(J("sh", n + ".mp4"), **{"z0": 1.0, "z1": 1.04, **kw})
CINE = lambda n, **kw: Clip(J("sh", n + ".mp4"), **{"z0": 1.0, "z1": 1.0, **kw})
dark = lambda seed=0: DarkBG(seed)


class Sprite:
    def __init__(self, arr, t0, t1, x, y, scale=1.0):
        self.arr, self.t0, self.t1, self.x, self.y, self.s = arr, t0, t1, x, y, scale

    def draw(self, canvas, t):
        if self.t0 <= t < self.t1:
            paste(canvas, self.arr, self.x, self.y, scale=self.s * pop(t, self.t0), opacity=fade_out(t, self.t1))


def pill(text, fill="#121212", size=32):
    f = font(MONT, size)
    im = rounded(int(f.getlength(text) + 80), int(size * 2.2), int(size * 1.1), fill, alpha=235)
    im = gold_border(im, int(size * 1.1), 3)
    from PIL import ImageDraw
    ImageDraw.Draw(im).text((40, int(size * 0.55)), text, font=f, fill=(255, 255, 255, 255))
    return to_arr(im)


scenes = [
    # ---- hook (cinema bars + grain): the quote, translated
    Scene(0.0, 1.42, CINE("h_stare")),
    Scene(1.42, 4.20, CINE("h_brooks")),
    Scene(4.20, t_ca, CINE("h_stare2")),
    # ---- the row
    Scene(t_ca, 7.40, S("stare_f"), trans_in="zoom_in", trans_dur=0.15),
    Scene(7.40, t_et1, S("brooks_f")),
    Scene(t_et1, t_on, dark(1), trans_in="zoom_in", trans_dur=0.15),
    # ---- the match
    Scene(t_on, t_ars, S("walkout")),
    Scene(t_ars, t_haa, S("stadium")),
    Scene(t_haa, t_hav, S("haa_goal")),
    Scene(t_hav, t_enzo, S("hav_goal")),
    Scene(t_enzo, t_puis, S("enzo")),
    Scene(t_puis, T("à", 4), S("tim_goal")),
    Scene(T("à", 4), t_etla, S("tim_cel")),
    Scene(t_etla, t_gv, CINE("min96"), trans_in="zoom_in", trans_dur=0.15),
    Scene(t_gv, T("main") - 0.05, CINE("hand", speed=0.683)),
    Scene(T("main") - 0.05, t_tout, Still(K("freeze_hand.png"), z0=1.0, z1=1.08, fx=0.48, fy=0.495)),
    Scene(t_tout, t_brk, S("haa_tim", start=0.8)),
    Scene(t_brk, t_var, S("brooks2")),
    Scene(t_var, t_au, S("var")),
    Scene(t_au, t_dap, S("stare3")),
    Scene(t_dap, t_eten, dark(2), trans_in="zoom_in", trans_dur=0.15),
    Scene(t_eten, t_quote2 - 0.5, S("haa_tim", start=1.6)),
    Scene(t_quote2 - 0.5, t_puis2, S("haa_cel")),
    Scene(t_puis2, t_on2, dark(3)),
    # ---- the archive (another match, said on screen)
    Scene(t_on2, T("caprice"), FitStill(J("src", "26.webp"), y=H * 0.44), trans_in="zoom_in", trans_dur=0.12),
    Scene(T("caprice"), t_sauf, FitStill(J("src", "27.webp"), y=H * 0.44)),
    # ---- the verdict
    Scene(t_sauf, t_pen, dark(4), trans_in="zoom_in", trans_dur=0.15),
    Scene(t_pen, t_etle, dark(5)),
    Scene(t_etle, T("pour", 1) - 0.25, CINE("tim_rep")),
    Scene(T("pour", 1) - 0.25, t_pour, S("donna")),
    Scene(t_pour, t_haa3, S("stare_f", start=0.2), trans_in="zoom_in", trans_dur=0.15),
    Scene(t_haa3, t_deux2, CINE("h_stare", start=1.3)),
    Scene(t_deux2, t_alors, dark(6)),
    Scene(t_alors, END, dark(7), trans_in="zoom_in", trans_dur=0.15),
]

RED_G = ("#FF9A9A", "#E8141B", "#7A0000")
q_hl = [(t_alors + 0.8 * i, t_alors + 0.8 * (i + 1), i % 2) for i in range(int((END - t_alors) / 0.8) + 1)]
HL = {**{w: "#FFD60A" for w in (
    "HAALAND", "ERLING", "BROOKS", "JOHN", "ARSENAL", "CITY", "MANCHESTER", "96E", "35E", "10", "JOURS", "29",
    "NOVEMBRE", "2026", "GVARDIOL", "GYÖKERES", "VAR", "9", "DÉCEMBRE", "5", "0", "TIMBER", "GABRIEL",
    "DONNARUMMA", "HAVERTZ", "ENZO", "FERNÁNDEZ", "L'EMIRATES", "PANEL", "VERDICT", "DEUX", "POINTS", "RAISON")},
      **{w: "#FF2A2A" for w in (
    "L'EMBROUILLE", "MAIN", "PENALTY", "ANNULÉ", "SCANDALE", "ERREURS", "VOLER", "REFUSE", "CAPRICE",
    "L'ARBITRE", "ENVOLÉS", "SIFFLÉ", "FONCE", "CHANGÉ")}}
# (time, zoom, flash): the big hits get a strong punch, the goals a light one
PUNCH = [(0.0, 0.10, 0.3), (t_ca, 0.14, 0.4), (t_etla, 0.16, 0.45), (T("main"), 0.16, 0.5),
         (t_brk + 0.2, 0.12, 0.3), (T("même"), 0.12, 0.3), (T("refuse"), 0.12, 0.3), (t_on2, 0.08, 0.6),
         (t_sauf, 0.16, 0.45), (T("0") + 0.32, 0.14, 0.4), (T("annulé"), 0.12, 0.3), (T("vrai"), 0.16, 0.4),
         (T("avait") - 0.1, 0.14, 0.35), (t_deux2, 0.12, 0.3), (T("et", 7), 0.12, 0.3), (t_alors, 0.14, 0.35),
         *[(T(w), 0.06, 0.15) for w in ("35e", "égalise", "égalité")], (T("city", 2), 0.06, 0.15)]
overlays = [
    Mono(0.0, 0.5), Mono(t_haa3, t_deux2, contrast=1.35),
    RedPulse(t_etla, t_tout, strength=0.42), RedPulse(t_sauf, t_pen, strength=0.45), RedPulse(t_haa3, t_deux2, strength=0.6),
    Grain(0.0, t_ca, amount=0.07), Grain(t_haa3, t_deux2, amount=0.06),
    Quote([(0.0, 1.42, "« REGARDE CETTE TÊTE. »"), (1.42, T("d'habitude"), "« POURQUOI PAS ? »"),
           (T("d'habitude"), 4.20, "« D'HABITUDE, T'ES LE MEILLEUR\nDE TOUS LES TEMPS… »")], "HAALAND", y=H * 0.52),
    BigWord("MAIS PAS\nAUJOURD'HUI.", 4.20, t_ca, y=H * 0.50, size=165),
    Shake(0.0, 0.16, amp=8, rgb=6), Shake(4.20, 0.3, amp=22, rgb=12), Flash(4.20, "#E8141B", 0.18, 0.3),
    ZoomBlur(t_ca),
    NameTag("ERLING HAALAND", "ATTAQUANT · MANCHESTER CITY", t_ca + 0.2, 7.40, color="#6CABDD"),
    NameTag("JOHN BROOKS", "ARBITRE DU MATCH", 7.50, t_et1, color="#F2C94C"),
    Mystery(t_et1, t_on, "10 JOURS PLUS TARD…", "UN VERDICT QUI CHANGE TOUT", K("face_haaland.png"), "E. HAALAND"),
    DatePill("PREMIER LEAGUE · 12E JOURNÉE", "29 NOV. 2026", "EMIRATES STADIUM · LONDRES", t_on + 0.25, t_ars),
    ScoreCard(t_ars + 0.1, t_etla, [(T("35e"), 0, 1, "HAALAND 35'"), (T("égalise"), 1, 1, "HAVERTZ"),
                                    (T("city", 2), 1, 2, "E. FERNÁNDEZ"), (T("égalité"), 2, 2, "TIMBER")]),
    GoldBadge("96E", "LA DERNIÈRE ACTION", t_etla + 0.5, t_gv, y=H * 0.40),
    Spotlight(T("main") - 0.05, t_tout, 520, 950, 170, label="LA MAIN ?"),
    Stamp("PAS DE PENALTY", t_brk + 0.2, t_var, y=H * 0.30, rot=6, size=104),
    Stamp("AUCUNE REVUE VAR", T("même"), t_au, y=H * 0.27, rot=-7, size=100),
    Sprite(to_arr(portrait(K("face_haaland.png"), 360)), t_dap, t_eten, W / 2, H * 0.30),
    Sprite(pill("D'APRÈS UNE LECTRICE LABIALE"), t_dap + 0.15, t_eten, W / 2, H * 0.43),
    Quote([(t_quote1 - 0.25, t_eten, "« REGARDE LA SITUATION. »")], "HAALAND À L'ARBITRE", y=H * 0.53),
    Quote([(t_quote2 - 0.5, t_puis2, "« VA FILMER L'ARBITRE,\nPAS MOI. »")], "HAALAND AU CAMÉRAMAN", y=H * 0.50),
    MicCard(t_puis2, t_on2, y=H * 0.34),
    Stamp("AUCUNE DÉCLARATION", T("refuse"), t_on2, y=H * 0.50, rot=-6, size=92),
    ArchiveTag("ARCHIVE · DÉC. 2023 · CITY - TOTTENHAM", t_on2, t_sauf),
    Mystery(t_sauf, t_pen, "9 DÉCEMBRE 2026", "LE VERDICT DU PANEL D'EXPERTS", K("face_brooks.png"), "J. BROOKS"),
    VotePanel("PENALTY SUR LA MAIN DE GYÖKERES ?", t_pen + 0.1, t_etle,
              [T("5"), T("voix"), T("contre"), T("contre") + 0.15, T("0")], "5 - 0", T("0") + 0.32),
    Stamp("BUT À ANNULER", T("annulé"), T("pour", 1) - 0.25, y=H * 0.30, rot=-7, size=118),
    NameTag("FAUTE DE GABRIEL", "SUR DONNARUMMA · VOTE 4 - 1", T("pour", 1) - 0.1, t_pour, color="#DB0007"),
    GoldBadge("2 ERREURS", "SELON LE PANEL D'EXPERTS", t_deux2, T("et", 7), y=H * 0.38, size=200),
    GoldBadge("-2 PTS ?", "PEUT-ÊTRE", T("et", 7) + 0.05, t_alors, y=H * 0.38, size=230, gradient=RED_G),
    BigWord("CITY VOLÉ ?", t_alors, END, y=H * 0.13, size=150, color="#FFFFFF", gradient=GOLD, shear=0),
    DebateCards(K("card_oui.png"), K("card_non.png"), t_alors + 0.2, END, y=H * 0.40, hl=q_hl,
                vs=J("..", "city", "kw", "kw_vs", "f_*.png")),
    Sprite(pill("TON AVIS EN COMMENTAIRE"), t_alors + 0.6, END, W / 2, H * 0.80),
    # ---- v2 impact layer: punches, glitches, giant verdict words, coloured key words
    BigWord("LE VRAI\nSCANDALE.", T("vrai"), t_haa3, y=H * 0.50, size=170),
    BigWord("IL AVAIT\nRAISON.", T("avait") - 0.1, t_deux2, y=H * 0.50, size=170, gradient=GOLD, color="#FFFFFF"),
    *[Punch(t, zoom=z, flash=f) for t, z, f in PUNCH],
    *[Glitch(t) for t in (4.20, T("main"), t_var, t_sauf, T("vrai"))],
    PunchSubs(words, HL, off=[(0.0, t_ca), (t_quote1 - 0.25, t_eten), (t_quote2 - 0.5, t_puis2),
                              (T("vrai"), t_haa3), (T("avait") - 0.1, t_deux2), (t_alors, END)]),
    Watermark(K("logo_ball.png")),
]
video = Video(scenes, overlays, END)

# ------------------------------------------------------------------ sound
L = lambda n: J("..", "palmer", "sfx", n + ".wav")
WH = ["whoosh_transitions", "whoosh_quick_accent", "whoosh_sweep_fast"]
cuts = [7.40, t_on, t_ars, t_haa, t_hav, t_enzo, t_puis, t_gv, t_tout, t_brk, t_au, t_eten, t_puis2, t_pen,
        t_etle, t_pour, t_haa3, t_deux2]
sfx = [
    (L("impact_big_cinematic"), 0.0, -10), (L("bass_short_hit"), 0.0, -10),
    (L("pop_whoosh_light"), 1.42, -15), (L("pop_whoosh_light"), T("d'habitude"), -15),
    (L("punch_boxing_short"), 4.20, -8), (L("glitch_short"), 4.20, -14),
    (L("impact_whoosh_deep"), t_ca, -9),
    *[(L(WH[i % 3]), t - 0.05, -18) for i, t in enumerate(cuts)],
    (L("whoosh_cinematic_fast"), t_et1 - 0.08, -12), (L("pop_hard_click"), t_et1 + 0.05, -13),
    (L("pop_hard_click"), t_et1 + 0.25, -15), (L("pop_bubble"), t_et1 + 0.55, -12),
    (L("pop_hard_click"), t_on + 0.25, -13), (L("pop_electric"), t_ars + 0.1, -15),
    *[(L("impact_quick_zoom"), T(w), -12) for w in ("35e", "égalise", "égalité")],
    (L("impact_quick_zoom"), T("city", 2), -12),
    (L("crowd_cheer_victory"), T("35e"), -24, 1.2), (L("crowd_cheer_victory"), T("égalité"), -24, 1.2),
    (L("bass_futuristic_hit"), t_etla, -9), (L("impact_quick_zoom"), t_etla + 0.5, -11),
    (L("whoosh_zoom_vacuum"), t_gv - 0.1, -14), (L("punch_boxing_glove"), T("main"), -10),
    (L("crowd_cheer_whistle"), t_tout, -21), (L("punch_boxing_short"), t_brk + 0.2, -10),
    (L("glitch_digital_break"), t_var, -14), (L("punch_boxing_short"), T("même"), -9),
    (L("news_tv_transition"), t_dap, -16, 1.0), (L("pop_whoosh_light"), t_quote1 - 0.25, -14),
    (L("pop_whoosh_light"), t_quote2 - 0.5, -14), (L("pop_hard_click"), t_puis2, -13),
    (L("punch_boxing_short"), T("refuse"), -9),
    (L("camera_shutter_hard"), t_on2, -10), (L("camera_shutter_hard"), T("caprice"), -12),
    (L("impact_big_cinematic"), t_sauf, -10), (L("pop_hard_click"), t_sauf + 0.08, -14),
    (L("pop_bubble"), t_sauf + 0.55, -12),
    *[(L("pop_hard_click"), t, -11) for t in (T("5"), T("voix"), T("contre"), T("contre") + 0.15, T("0"))],
    (L("bass_short_hit"), T("0") + 0.32, -9), (L("punch_boxing_short"), T("annulé"), -9),
    (L("bass_knock_sub"), t_pour, -11), (L("impact_quick_zoom"), t_deux2, -11),
    (L("impact_fast_blow"), T("et", 7), -11), (L("whoosh_sweep_fast"), t_alors - 0.05, -12),
    (L("pop_electric"), t_alors + 0.2, -13), (L("ui_achievement"), END - 1.6, -16),
    # v2: heavier hits
    (L("impact_big_cinematic"), t_etla, -10), (L("glitch_short"), T("main"), -12),
    (L("impact_fast_blow"), T("main") - 0.05, -9), (L("camera_shutter_hard"), T("main") - 0.05, -12),
    *[(L("bass_knock_sub"), t, -13) for t in [t_etla + 0.6 * k for k in range(1, 20)] if t < t_tout - 0.1],
    (L("ui_wrong_buzzer"), t_brk + 0.25, -17), (L("glitch_digital_break"), t_sauf, -13),
    (L("whoosh_zoom_vacuum"), t_sauf - 0.5, -13), (L("impact_big_cinematic"), T("0") + 0.32, -11),
    (L("glitch_break_impact"), T("vrai"), -10), (L("impact_big_cinematic"), T("vrai"), -9),
    (L("impact_big_cinematic"), T("avait") - 0.1, -10), (L("bass_short_hit"), t_ca, -10),
    *[(L("bass_knock_sub"), t, -14) for t in [t_haa3 + 0.6 * k for k in range(0, 6)] if t < t_deux2 - 0.1],
]
sfx = [(p, t, db, *(cap or [1.4])) for p, t, db, *cap in sfx]
audio = os.path.splitext(out)[0] + "_mix.wav"
mix(audio, END, voice=J("voice.wav"), music=J("music.mp3"), sfx=sfx, music_db=-18,
    ducks=[(t_etla - 0.35, t_etla), (t_sauf - 0.4, t_sauf)])
print(f"length {END:.2f} s")
if os.environ.get("STILLS"):
    for t in [float(x) for x in os.environ["STILLS"].split(",")]:
        video.still(t, os.path.splitext(out)[0] + f"_t{t:.2f}.png")
    sys.exit(0)
video.render(out, audio)
print("done", out)
