# DA « iPhone » → version Foot / Sport — fichier référence

Ce document décrit **tout** ce qui fait fonctionner les deux vidéos « iPhone » de référence
(« les 3 iPhones à acheter » et « pourquoi personne n'achète l'iPhone Air »), mesuré image par
image et sur le spectre audio, puis traduit pour une chaîne foot / sport.
La vidéo Olise sert seulement de repère de sujet : on ne copie **pas** son style (sous-titres
majuscules 2 lignes, couleurs rouge/vert, journaux, nuages).

Tous les assets cités sont dans ce dépôt (`assets/`) ou générés par les scripts (`tools/`).

---

## 1. Le format en une phrase

Un narrateur hors champ qui parle **vite, sans respirer, en tutoyant**, pendant que l'image
change **toutes les 1 à 2 secondes** entre : vraies vidéos, objet détouré sur un **fond dégradé
fluo animé**, un **bonhomme en costume avec ton logo à la place de la tête**, un **mot-clé 3D
lumineux**, et **un seul mot de sous-titre** à l'écran à la fois.

## 2. Specs techniques mesurées

| Paramètre | Valeur mesurée sur la réf | À utiliser |
|---|---|---|
| Format | 9:16 (exporté TikTok 576×1024) | **1080×1920, 30 i/s** |
| Durée | 61 s et 63 s | 55–70 s |
| Débit de parole | 323 mots / 61 s = **5,3 mots/s** | 5–5,5 mots/s, zéro silence > 60 ms |
| Changement de visuel | toutes les **1,5–2,5 s** (sujet qui change dans un même fond : ~1 s) | **jamais > 3 s** sur la même image |
| Temps à l'écran | v1 : 53 % fonds dégradés / 47 % vraies vidéos — v2 : 34 % / 66 % | ~40 % dégradé, ~60 % B-roll |
| Alternance des fonds | bleu → vert → bleu → vert… (jamais 2 fois la même couleur d'affilée) | idem |
| Bonhomme | 4 à 6 apparitions par vidéo, 0,8–2,5 s chacune | idem |
| Mots-clés 3D | 1 toutes les 6–10 s (« 120 HZ », « 18 MP », « 1300€ », « -200€ », « 1 CAPTEUR », « NUMÉRO 2 », « POURQUOI », « 6,5 POUCES ») | chiffres, prix, rangs, mot du hook |
| Musique | en continu sous la voix, coupée net sur certaines punchlines (toutes les ~15 s) | idem |

## 3. Le script (la structure qui retient)

1. **Hook en 2 phrases, conditionnel + provocation** :
   « Si t'as acheté l'un de ces 3 iPhones, t'as fait un très bon choix. Par contre si t'en as
   acheté un autre, désolé mon frérot mais tu t'es clairement fait douiller par Apple. »
   ou une **question** : « Pourquoi personne n'achète l'iPhone Air ? Parce que ça y est, c'est
   officiel… »
2. **Corps en classement ou en démonstration** : « En premier… », « en numéro 2… », chaque point
   = un argument concret + **un chiffre** (prix, Hz, mégapixels, années).
3. **Contre-pied** toutes les 10–15 s : « Sauf que bah en fait, non. », « Mais encore si ça
   s'arrêtait là… », « Alors oui… mais la vérité c'est que… »
4. **Fin = verdict** (pas d'appel à l'abonnement dans les vidéos iPhone) : « c'est probablement la
   meilleure option », « c'est clairement abusé pour ce prix ».
5. Ton : tutoiement, argot léger (« frérot », « douiller », « abusé », « bah »), phrases courtes.

**Version foot** (exemples) :
- « Si t'as un de ces 3 joueurs dans ton équipe, t'as fait un très bon choix. Par contre si t'as
  pris un autre attaquant, désolé frérot mais tu t'es clairement fait avoir. »
- « Pourquoi personne ne veut acheter ce joueur ? Parce que ça y est, c'est officiel… »
- Classements : « les 3 meilleurs dribbleurs », « le pire transfert de l'été », « numéro 2… ».

## 4. Les 6 types de plans

| # | Plan | Réf iPhone | Version foot |
|---|---|---|---|
| A | **B-roll plein écran** (vraie vidéo, légère poussée de zoom) | mains qui tiennent / déballent le téléphone | action du joueur : dribble, frappe, célébration, entrée sur le terrain |
| B | **Objet détouré sur dégradé animé** (ombre portée, léger flottement) | iPhone, puce A16, batterie | joueur détouré, maillot, ballon, crampons, trophée, logo du club |
| C | **Objet détouré par-dessus le B-roll flouté / pixelisé** | iPhone devant la vidéo floutée | joueur détouré devant le match flouté |
| D | **Le bonhomme** sur dégradé, ou incrusté sur le B-roll | quand le narrateur donne son avis | « Par contre… », « désolé frérot », « franchement… », « la vérité c'est que… » |
| E | **Mot-clé 3D lumineux** au-dessus du sous-titre | « 120 HZ », « 1300€ », « NUMÉRO 2 » | « 200 M€ », « 3 BUTS », « NUMÉRO 1 », « BALLON D'OR », « POURQUOI » |
| F | **Stickers** qui entrent en glissant / en pop | main avec liasse de billets, logo Apple, AirPods | émojis animés du pack (argent, choqué, lunettes…), billets, logos de clubs |

Règle d'or : **le visuel illustre littéralement le mot dit** (le mot « batterie » = on voit une
batterie). Pour le foot : « 200 millions » = billets + émoji argent ; « Madrid » = logo du club ;
« blessure » = émoji choqué / joueur au sol.

## 5. Sous-titres (le point le plus important)

- **Un seul mot à l'écran**, celui qui est prononcé, **en minuscules comme on le dit**
  (« t'as », « qu'Apple », « l'iPhone », « 120Hz », « 1300€ »).
- Police : **Montserrat ExtraBold** (fichier `assets/fonts/Montserrat-ExtraBold.ttf`).
- Taille : ~**84 px de corps sur 1080 px de large** (≈ 4,5 % de la hauteur pour la hauteur des
  lettres basses).
- Couleur : **blanc pur**, aucun mot coloré, aucun fond.
- Contour : **halo noir flou** (pas un contour net) : contour épaissi ~7 px puis flou ~7 px,
  opacité ~85 %, + petite ombre noire 4 px vers le bas.
- Position : **centré horizontalement, à 57,8 % de la hauteur** (y = 1110 px sur 1920), même
  position sur tous les plans, par-dessus tout (y compris sur le ventre du bonhomme).
- Animation : **pop rapide** à chaque mot : échelle 72 % → 100 % en 0,1 s (ease-out), fondu
  0 → 100 % en 0,04 s. Pas d'animation de sortie : le mot suivant remplace le précédent.
- Le mot-clé 3D **répète** le mot du sous-titre au-dessus (ex. 3D « 120 HZ » + sous-titre
  « 120Hz »).

Dans CapCut : Sous-titres auto → 1 mot par ligne → police Montserrat Black/ExtraBold, taille ~11,
couleur blanche, Ombre noire (flou max, distance ~2, opacité 85 %), position Y ≈ −0,16, animation
d'entrée « Zoom » ou « Pop » 0,1 s.

## 6. Mots-clés 3D (ton logiciel Text3D Studio)

Style mesuré : police ronde très grasse (**Fredoka Bold**), **majuscules**, dégradé vertical
**clair en haut → couleur saturée en bas**, contour fin clair, **petite extrusion vers le bas**
(profondeur 8, direction 0/5), et **gros halo de la même couleur** (flou 60, opacité 0,75–0,9).

Quatre palettes (fichier `tools/text3d/presets/keywords_iphone.json`, prêt à charger) :

| Palette | Face (haut → bas) | Halo | Quand |
|---|---|---|---|
| **BLEU** | `#E9F6FF` → `#3E9BFF` | `#1E3BFF` | info / tech / question (« POURQUOI », « 6,5 POUCES ») |
| **VERT** | `#F4FFC4` → `#58E43A` | `#3CFF3C` | argent, positif (« 1300€ », « -200€ », « 200 M€ ») |
| **ORANGE** | `#FFF3B0` → `#FF9A1F` | `#FF3B10` | défaut, alerte, chiffre choc (« 1 CAPTEUR », « 18 MP ») |
| **VIOLET** | `#FFFFFF` → `#E58CFF` | `#D23CFF` | classement (« NUMÉRO 2 ») |

Réglages Text3D Studio : partir du preset *3D Blue / Green / Yellow / Purple* puis
Remplissage = Linéaire 90°, Contour 3, Extrusion profondeur 8 dir (0, 5), Gloss intensité 0,35,
Glow flou 60 intensité 1,4, Ombre opacité 0,2, espacement des lettres 6.
Animation : **Pop** (le preset natif) en 0,25 s, puis le texte reste fixe jusqu'au plan suivant.
Export **PNG séquence transparente** ou WebM alpha.

Placement : juste **au-dessus du sous-titre** (centre à ~50 % de la hauteur) sur le B-roll ;
**en haut** (centre à ~16 %) quand un objet détouré occupe le centre. Largeur ~70–80 % de l'écran.

## 7. Fonds dégradés animés

Dégradé « mesh » de 4 taches floues qui dérivent lentement (une boucle complète ~5 s) :

| Fond | Base | Taches |
|---|---|---|
| **BLEU** | `#2360FB` | cyan `#3DE3F8`, violet `#5A2CF9`, ciel `#47D1FA`, bleu nuit `#1C46F8` |
| **VERT** | `#8CF520` | menthe `#52F873`, jaune `#F0DD64`, lime `#90F103`, vert `#69F26F` |

Fichiers prêts : `assets/backgrounds/bg_bleu.mp4` et `bg_vert.mp4` (10 s, bouclables).
Dans CapCut : poser le MP4 en piste de fond, le détouré par-dessus.

## 8. Le bonhomme (ton personnage)

Fichiers : `assets/character/`
- `mascot_bust_shadow.png` — la version utilisée 90 % du temps (coupé net sous les bras, ombre
  portée sombre décalée bas-droite, comme la réf).
- `mascot_bust_glow_red.png` — variante « attention / punchline » (halo rouge-orangé).
- `mascot_shadow.png` / `mascot.png` — version plus longue / sans ombre.
- `logo_circle.png` — ta photo de profil détourée en rond.

Utilisation (mesurée sur la réf) :
- **Entrée** : pousse depuis le bas en grandissant (30 % → 108 % → 100 %) en **0,22 s**, avec le
  fond qui monte (push vers le haut). Son : *whoosh* + *pop*.
- **Taille** : la hauteur du buste ≈ 45 % de l'écran, centré, tête vers 25–30 % de la hauteur.
- **Position** : au centre sur dégradé ; ou **incrusté par-dessus le B-roll** (plus petit, au centre).
- **Idle** : très léger flottement (± 6 px).
- Moments : quand le narrateur parle **au spectateur** ou donne **son avis**.

## 9. Effets visuels

| Effet | Réglage | Quand |
|---|---|---|
| **Ombre portée** des détourés | noire, décalage (16, 20) px, flou 9, opacité 60 % | tous les détourés |
| **Flottement** | ± 6 px, période ~3 s | détourés et bonhomme |
| **Entrée pop** | échelle 30 → 108 → 100 % en 0,22 s | détourés, bonhomme |
| **Entrée latérale + flou de mouvement** | depuis le bord en 0,22 s | changement d'objet (« ces 3 iPhones ») |
| **Sticker coin bas-droite** | glisse depuis le coin avec rebond 0,25 s | billets / émoji au mot « prix », « millions » |
| **Pixelisation** (mosaïque) | blocs ~40 px | 1) censurer les visages du B-roll, 2) *teaser* (« numéro 2 » pixelisé puis révélé) |
| **Flash couleur** | vert `#5CFF5C` 45 % → 0 en 0,3 s | phrase positive (« très bon choix ») + *ding* |
| **Zoom punch flouté** | 108 % + flou, 0,14 s | accent sur un mot fort |
| **Halo rouge du bonhomme** | rouge-orangé | punchline négative |
| **Poussée de zoom** du B-roll | 100 → 106–112 % sur le plan | tous les B-rolls |

## 10. Transitions (tu les fais toi-même)

Mesurées sur la réf, par ordre de fréquence : **push vers le haut** (le nouveau plan pousse
l'ancien vers le haut, 0,2–0,25 s, ease-out), **push latéral** gauche/droite, **pixelisation**
(mosaïque qui grossit puis se résout, 0,3 s), et coupe sèche pour le reste.

## 11. Son

**Musique** : un seul morceau upbeat (~125 BPM) qui tourne sous toute la vidéo, à **−17 dB**
sous la voix ; il **coupe net ~0,3–0,5 s** sur certaines punchlines (mesuré à 11,3 s, 26,8 s,
41,9 s dans v1 et 12,4 s, 27,3 s, 42,7 s dans v2 : fins de phrases musicales de 8 mesures).
Placeholder libre de droits : `assets/music/bed_125bpm.wav`.

**SFX** (kit recréé de zéro, libre de droits, `assets/sfx/`) :

| Fichier | Événement | Volume conseillé |
|---|---|---|
| `whoosh.wav` | push / entrée latérale / sticker | −10 dB |
| `pop.wav` | bonhomme ou détouré qui apparaît | −8 dB |
| `ding.wav` | phrase positive + flash vert (mesuré : carillon 2 notes ~880/1050 Hz) | −9 dB |
| `cash.wav` | prix, billets, « millions » (mesuré : cloche ~1,9 kHz et ~4 kHz) | −8 dB |
| `sparkle.wav` | apparition d'un mot-clé 3D (mesuré : escalier de petits « bips » aigus) | −10 dB |
| `impact.wav` | gros chiffre / révélation | −8 dB |
| `glitch.wav` | pixelisation | −12 dB |
| `riser.wav` | juste avant une révélation (classement) | −12 dB |
| `click.wav` | (optionnel) sous chaque mot, très bas | −24 dB |

Mix final : voix à 0 dB, loudness **−14 LUFS**, pic −1,5 dBTP.

## 12. Les règles de rythme (check-list avant export)

- [ ] Aucun visuel ne reste plus de **3 s** (idéalement 1–2 s).
- [ ] Le visuel montre **le mot prononcé**.
- [ ] Les fonds dégradés **alternent bleu / vert**.
- [ ] Le bonhomme apparaît **4–6 fois**, toujours sur une phrase d'avis.
- [ ] Un **mot-clé 3D** toutes les 6–10 s, jamais deux de la même couleur d'affilée.
- [ ] **Un mot** de sous-titre à la fois, minuscules, même position partout.
- [ ] Zéro blanc dans la voix, débit ~5 mots/s.
- [ ] Musique continue, 2–3 coupures sur les punchlines.
- [ ] Un SFX sur chaque entrée d'élément (pop / whoosh / sparkle / cash).

## 13. Traduction iPhone → Foot

| iPhone | Foot |
|---|---|
| iPhone détouré qui flotte | joueur détouré (ou maillot, crampons, ballon) qui flotte |
| puce A16 / batterie détourées | trophée, Ballon d'Or, logo du club, drapeau |
| main avec liasse de billets | émoji « Tête avec de l'argent » + billets |
| unboxing / main qui tient le téléphone | clip du joueur (dribble, but, célébration) |
| « 120 HZ », « 1300€ » | « 200 M€ », « 3 BUTS », « 90 MIN », « NUMÉRO 1 » |
| visage pixelisé dans le B-roll | visage d'un joueur pixelisé pour teaser « qui est le numéro 1 ? » |

## 14. Workflow pour une vidéo

1. Écrire le script (structure §3), ~300–350 mots pour 60 s.
2. Enregistrer la voix, couper **tous** les blancs (ou `tools/voice/tighten.py`).
3. Sous-titres auto 1 mot (§5).
4. Lister les mots à illustrer → pour chaque mot : B-roll (§4 A), détouré (B/C), bonhomme (D),
   3D (E), sticker / émoji (F). Changer toutes les 1–2 s.
5. Clips : banque de clips (`tools/clips/`, voir `docs/CLIPS.md`).
6. Mots-clés 3D dans Text3D Studio avec les 4 palettes (§6).
7. SFX sur chaque entrée (§11), musique à −17 dB avec 2–3 coupures.
8. Check-list §12, export 1080×1920 30 i/s.

Les scripts de ce dépôt font les étapes 2, 3, 6, 7 et un montage complet automatique
(`tools/compose/`), voir `README.md`.
