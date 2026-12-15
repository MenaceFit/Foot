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
- Taille : **72 px de corps sur 1080 px de large** (mesuré lettre à lettre sur la réf, superposé :
  même largeur de mot à ± 2 %).
- Couleur : **blanc pur**, aucun mot coloré, aucun fond.
- Contour : **contour noir net ~5 px** (pas un halo flou) + **aura sombre serrée** autour
  (~10 px, floue, opacité ~80 %) qui fait presque une pastille arrondie derrière le mot, + ombre
  noire 3 px vers le bas.
- Position : **centré horizontalement, à 58 % de la hauteur** (y ≈ 1114 px sur 1920), même
  position sur tous les plans, par-dessus tout (y compris sur le ventre du bonhomme).
- Animation : **pop rapide** à chaque mot : échelle 72 % → 100 % en 0,1 s (ease-out), fondu
  0 → 100 % en 0,04 s. Pas d'animation de sortie : le mot suivant remplace le précédent.
- Le mot-clé 3D **répète** le mot du sous-titre au-dessus (ex. 3D « 120 HZ » + sous-titre
  « 120Hz »).

Dans CapCut : Sous-titres auto → 1 mot par ligne → police Montserrat ExtraBold, taille ~10,
couleur blanche, **Contour noir** épaisseur ~20, + Ombre noire (flou ~6, distance ~2, opacité
80 %), position Y ≈ −0,16, animation d'entrée « Zoom » ou « Pop » 0,1 s.

## 6. Mots-clés 3D (ton logiciel Text3D Studio)

Style mesuré (agrandissements image par image de la réf) : police ronde très grasse
(**Fredoka One**, `assets/fonts/FredokaOne-Regular.ttf`), **majuscules**, lettres un peu
étirées en hauteur (×1,07), dégradé vertical **clair en haut → couleur saturée en bas**, liseré
intérieur clair, **extrusion sombre pleine vers le bas-gauche** (profondeur 11, direction
−0,8 / 5) et **halo de la même couleur** (flou 80).

Quatre palettes (fichier `tools/text3d/presets/keywords_iphone.json`, prêt à charger) :

| Palette | Face (haut → bas) | Extrusion | Halo | Quand |
|---|---|---|---|---|
| **BLEU** | `#B4E6FF` → `#3F8CFF` | `#2447C4` → `#14267A` | `#2A55FF` fort (1,0 / 2,2) | info / question (« POURQUOI », « OFFICIEL ») |
| **VERT** | `#F4FF6E` → `#86E32B` | `#3A9A1C` → `#1F5A0C` | `#8CFF3C` léger (0,45 / 1,2) | argent, positif (« 1300€ », « 200 M€ ») |
| **ORANGE** | `#FFF1A6` → `#FF9A1F` | `#D9530B` → `#7A2500` | `#FF4A10` (0,9 / 1,8) | alerte, chiffre choc (« 1 CAPTEUR ») |
| **VIOLET** | `#FFFFFF` → `#E58CFF` | `#9A3CC8` → `#4E1470` | `#D23CFF` (0,9 / 1,8) | classement (« NUMÉRO 2 ») |

Sur le vert, le halo est **faible** : sinon le mot bave sur le fond vert et devient flou.

**Animation (mesurée image par image à 30 i/s)** — ce n'est pas un simple pop, c'est un
**retournement** :

| Temps | Échelle X | Échelle Y | Rotation | Ce qu'on voit |
|---|---|---|---|---|
| 0 | 0,30 | **0,04** | +9° | le mot est « à plat », vu par la tranche |
| 0,18 s | 1,12 | 1,12 | −4° | il s'est redressé en tournant, flou de mouvement |
| 0,18 → 0,33 s | 1,12 → 1,14 | idem | −4 → −3,5° | il reste ~13 % trop grand et penché |
| 0,55 s | 1,00 | 1,00 | 0° | il se pose (ease-in-out) |
| ensuite | 1,00 → ~1,16 | idem | 0° | il continue à grossir lentement (~8 %/s) jusqu'au plan suivant |

Opacité 0 → 100 % en 0,04 s. **Flou de mouvement** pendant les 0,5 premières secondes
(4 sous-images, obturateur 180°). Tout ça est écrit dans le bloc `motion` du preset :
`tools/text3d/make_jobs.py` le transforme en pistes de clés Text3D Studio, donc le rendu sort
déjà animé (PNG séquence transparente).

Dans Text3D Studio à la main : pistes *Échelle X / Échelle Y / Rotation* avec les clés du
tableau, courbe *ease-out* sur la première clé, *linéaire* sur la deuxième, *ease-in-out* sur la
troisième ; activer le flou de mouvement.

Placement :
- **au-dessus du sous-titre** (centre à ~47 % de la hauteur), largeur **~73 % de l'écran**, sur
  le B-roll ou le bonhomme ;
- **en haut** (centre à ~15–16 %), largeur **~60 %**, quand un détouré occupe le centre.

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
- `mascot_bust.png` — la version utilisée 90 % du temps (coupé net sous les bras) ; l'ombre
  portée est ajoutée au montage (`shadow=True`) ou déjà cuite dans `mascot_bust_shadow.png`.
- `mascot_bust_glow_red.png` — variante « attention / punchline » (halo rouge-orangé).
- `mascot_shadow.png` / `mascot.png` — version plus longue / sans ombre.
- `logo_circle.png` — ta photo de profil détourée en rond.

Le personnage de la réf (mesuré) : buste de **trois quarts**, **bras croisés haut sur la
poitrine, mains visibles**, costume noir cintré, chemise blanche, **cravate gris argent à motif**.
La tête ronde fait **~la moitié de la largeur des épaules** et pose directement sur le col.

Utilisation (mesurée sur la réf) :
- **Entrée** : il **grandit de 25 % à 100 %** en **0,25 s** (ease-out, **sans rebond**) pendant
  que le fond dégradé glisse depuis le bas par-dessus le plan précédent (transition *cover*).
  Son : *whoosh* + *pop*.
- **Taille** : hauteur du buste ≈ **49 % de l'écran**, centre de la tête à ~36 % de la hauteur,
  bas du buste à ~77 %.
- **Ombre** : ombre portée sombre (bleu nuit presque noir) décalée **vers la droite et le bas**
  (~18 / 14 px, flou 10, opacité ~60 %).
- **Position** : au centre sur dégradé ; ou **incrusté par-dessus le B-roll**.
- **Idle** : très léger flottement (± 5 px).
- Moments : quand le narrateur parle **au spectateur** ou donne **son avis**.
- Sur une **punchline négative** (« le pire », « désolé frérot ») : version halo rouge **+ teinte
  rouge de toute l'image** (§9).

## 9. Effets visuels

| Effet | Réglage | Quand |
|---|---|---|
| **Ombre portée** des détourés | bleu nuit, décalage (18, 14) px, flou 10, opacité 60 % | tous les détourés et le bonhomme |
| **Flottement** | ± 5–6 px, période ~3 s | détourés et bonhomme |
| **Entrée « grandit »** | 25 → 100 % en 0,25 s, ease-out, sans rebond | le bonhomme |
| **Entrée « pop tournée »** | 50 → 100 % avec léger rebond + rotation −10° → 0 en 0,3 s | joueur détouré |
| **Sticker / émoji** | entre en pop sur le mot, coin bas-droite (x ≈ 77 %, y ≈ 71 %) | « millions », « triste », « explose » |
| **Pixelisation** (mosaïque) | blocs ~40 px | 1) censurer les visages du B-roll, 2) *teaser* (« numéro 2 » pixelisé puis révélé), 3) transition |
| **Flash couleur** | vert `#5CFF5C` 45 % → 0 en 0,3 s | phrase positive (« très bon choix ») + *ding* |
| **Teinte rouge** | gains R ×1,25, V ×0,72, B ×0,85 (les gris virent brun-rouge, le dégradé bleu vire violet), fondu 0,05 s | tout le temps d'une punchline négative (« le pire ») + *glitch* |
| **Zoom punch flouté** | 108 % + flou, 0,14 s | accent sur un mot fort |
| **Halo rouge du bonhomme** | rouge-orangé | punchline négative |
| **Poussée de zoom** du B-roll | 100 → 106–112 % sur le plan | tous les B-rolls |

## 10. Transitions (tu les fais toi-même)

Mesurées image par image sur la réf, par ordre de fréquence :

| Transition | Comment | Durée | Quand |
|---|---|---|---|
| **Cover depuis le bas** | le nouveau plan (souvent le fond dégradé + bonhomme) **glisse par-dessus** l'ancien, qui reste immobile ; ease-out cubique | **0,55 s** | entrée du bonhomme / d'un détouré |
| **Cover latéral** | pareil depuis la gauche ou la droite | 0,35–0,4 s | changement d'objet, retour au B-roll |
| **Zoom avant** | le nouveau plan arrive zoomé ×1,3, flou et surexposé, et se pose | **0,2 s** | entre deux B-rolls |
| **Pixelisation** | mosaïque qui grossit puis se résout | 0,25–0,3 s | teaser, fin |
| Coupe sèche | — | — | le reste |

Attention : c'est bien un **cover** (l'ancien plan ne bouge pas), pas un *push* (où l'ancien
serait poussé hors de l'écran).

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

## 15. DA mixte (iPhone + sport) : ce qu'on garde, ce qu'on ajoute

Les deux références sont mélangées, **sans reprendre leurs assets** (plans, animations, sons,
textes : tout ce qui vient d'un autre créateur reste à eux). On ne prend que les **règles** et on
fabrique nos propres éléments.

**Hiérarchie (ce qui prime à l'écran)**
1. **Le bonhomme cravate** (ta photo de profil, bras croisés) et le **mot-clé 3D animé** : ce sont
   les deux éléments de marque. Ils occupent le centre et reviennent à chaque avis.
2. Les **sous-titres** : un mot à la fois, en minuscules, position fixe (§5).
3. Les **images illustratives** (joueur détouré, B-roll, émojis, logos de clubs) : elles
   illustrent le mot prononcé, toujours en second plan par rapport au bonhomme et à la 3D.

**Règle de couleur des sous-titres (issue de la réf sport, appliquée à nos propres mots)**
- **Rouge** `#FF3B3B` : mot négatif (« laissé », « partir », « désolé », « pire »).
- **Vert** `#7CFF4F` : mot positif (« officiel », « vaut », « normal », « millions »).
- **Blanc** : tous les autres mots.
- Le contour noir reste identique dans les trois cas.

**Transitions et effets**
- Transitions iPhone (§10) : cover, zoom avant, pixelisation.
- **Explosion originale** (`Burst` dans `tools/compose/engine.py`) : éclat blanc, anneau de feu,
  étincelles dessinées par code, 0,5 s. Sur les mots forts (« avoir »). Pour une explosion plus
  franche, combiner avec l'émoji « explose » de ton pack.
- Teinte rouge sur les punchlines négatives (§9), comme avant.

**Ce qui ne change pas** : le bonhomme et le mot 3D restent la marque ; la couleur sert seulement
à lire le ton d'un mot, pas à remplacer la charte bleu / vert / orange / violet des mots 3D.

## 16. Intro rouge (cold-open 0 → ~1,9 s)

Tout est dessiné en code (`tools/compose/intro_fx.py`), aucun asset tiers.

| t | Élément | Classe |
|---|---|---|
| 0 → 0,8 s | Mosaïque de pixels blanc/gris qui se dissout par plaques (quelques pixels traînent sur les bords) | `PixelCamo` |
| tout le long | Fond bordeaux #7A0D18, lignes en zigzag sombres qui défilent, centre plus clair, vignette | `ZigzagBG` |
| 0,08 s | Emblème (logo gant) qui pop à 0,36 H, 66 % de la largeur, ombre portée | `Emblem` |
| 0 s | Render HD du joueur en buste, devant l'emblème, ancré en bas | `Cutout` + `make_render.py` |
| sur « joueur » | Changement de render (pop + rotation) | `Timed` |
| « veulent » → | Anneau d'énergie orange qui orbite autour de l'emblème (moitié arrière derrière le joueur, moitié avant devant) | `OrbitRing` |
| 0,45 s → | Traits de vitesse blancs radiaux | `Streaks` |
| 0,25 s | Mot-clé 3D orange en haut (0,115 H) | Text3D Studio, palette `or` |
| fin | Vraies flammes (vidéo libre sur fond noir) qui montent du bas, flash chaud sur la coupe, puis repartent par le haut ; braises + tremblement RGB | `FlameBurst`, `Embers`, `Shake` (`fx_footage.py`) ; repli dessiné : `FireBurst` |

SFX : glitch (0 s), pop (emblème), sparkle (mot 3D), whoosh (anneau), pop (changement de render), whoosh + impact (explosion).

Différences voulues avec la référence : emblème = notre logo (remplaçable par un écusson PNG dont on a les droits), anneau orange (couleur de la marque) au lieu de cyan, sous-titres mot par mot + mot-clé 3D Text3D, sortie sur le bonhomme cravate.

### Render joueur HD

`python tools/character/make_render.py VIDEO TEMPS X0,Y0,X1,Y1 OUT.png`

1. image la plus nette à ±0,15 s ;
2. super-résolution Real-ESRGAN x4 (`sr_rrdb.py`), mélangée à 30 % de Lanczos + grain léger pour éviter l'effet « peinture » ;
3. détourage BiRefNet (rembg `birefnet-general`) ;
4. nettoyage de l'alpha + décontamination des bords (pymatting).

Choisir un plan où le joueur est **entier dans le cadre** (tête non coupée), buste ou plan taille, fond pas trop chargé. Les renders restent hors du dépôt (droits à l'image).

## 17. Ressources externes (hors dépôt) et icônes

Le dépôt est public : vidéos d'effets, bruitages et icônes restent dans le dossier de travail (`WORK_DIR`).
`demo10s.py` les utilise s'ils sont là, sinon il revient aux effets dessinés et aux SFX maison.

| Dossier | Contenu | Licence à vérifier |
|---|---|---|
| `vfx/flames_burst.mp4` | flammes qui s'embrasent sur fond noir (Mixkit 52304) | Mixkit Stock Video **Free** License uniquement (les clips « Restricted » sont non commerciaux : exclus) |
| `vfx/sparks.mp4` | étincelles verticales sur fond noir (Mixkit 3463) | idem |
| `sfx/*.wav` | 50 bruitages Mixkit (whoosh, impacts, feu, glitch, pops, gant de boxe, pièces, buzzer…) | Mixkit Sound Effects Free License (usage commercial OK, pas de redistribution brute) |
| `kit/*.png` | icônes : badge certifié, check vert, croix rouge, flèches haut/bas, « ? » pixel, rayons | images fournies par la chaîne ; **pas d'image avec filigrane** (pngtree, etc.) |

Placement des icônes (sentiment) :

| Mot | Icône | Effet |
|---|---|---|
| question d'accroche | « ? » pixel en haut à droite de l'emblème | `Pop` |
| « officiel » | badge certifié à droite de la tête de la mascotte | `Pop` + pop électrique |
| montant, hausse | flèche verte qui se dessine en bas | `Reveal` + whoosh |
| « normal », validation | check vert en haut à droite | `Pop` + ding |
| négatif (« laissé partir ») | grosse croix rouge tamponnée + tremblement, flèche rouge descendante en haut | `Pop(mode="stamp")`, `Shake`, `Reveal` |
| chute / punchline | tremblement + RGB split | `Shake` |

Rayons (`sunburst_white.png`) : tournent lentement derrière l'emblème, teintés orange, 35 % d'opacité.

Renders joueurs : FootyRenders interdit l'extraction automatique et limite l'usage au non commercial ;
on fabrique nos renders HD avec `tools/character/make_render.py` à partir des clips.
