# Foot — kit vidéo « DA iPhone » pour le sport

Tout ce qu'il faut pour monter des vidéos foot / sport (9:16, 55–70 s) dans le style des vidéos
« iPhone » : sous-titres mot par mot, mots-clés 3D, bonhomme en costume avec ton logo, fonds
dégradés animés, émojis animés, SFX, changements de plan ≤ 3 s.

**À lire en premier : [`docs/DA_REFERENCE.md`](docs/DA_REFERENCE.md)** (la DA complète, mesurée
sur les vidéos de référence, avec les réglages CapCut).
Banque de clips joueurs : [`docs/CLIPS.md`](docs/CLIPS.md).

## Contenu

| Dossier | Quoi |
|---|---|
| `assets/character/` | le bonhomme : `mascot.png` (entier), `mascot_bust.png` (buste), versions `_shadow` (ombre portée) et `_glow_red` (halo rouge), `logo_circle.png` |
| `assets/backgrounds/` | `bg_bleu.mp4`, `bg_vert.mp4` : fonds dégradés animés, boucles 10 s 1080×1920 |
| `assets/sfx/` | whoosh, pop, ding, cash, sparkle, impact, glitch, riser, click (WAV 48 kHz) |
| `assets/music/` | `bed_125bpm.wav` : boucle de musique provisoire à 125 BPM |
| `assets/fonts/` | Montserrat ExtraBold/Black (sous-titres), Fredoka One (mots-clés 3D, mesurée sur la réf ; Fredoka Bold/SemiBold en secours) — licence OFL |
| `tools/text3d/` | rendu des mots-clés 3D avec ton logiciel Text3D Studio, sans interface |
| `tools/compose/` | moteur de montage Python (scènes, transitions, sous-titres, effets, mixage) + démo 10 s |
| `tools/clips/` | banque de clips joueurs : téléchargement, découpe ≤ 2,5 s, recadrage 9:16, montages |
| `tools/voice/` | voix guide provisoire (TTS) + resserrage des silences |
| `tools/character/` | génération du corps du bonhomme et des images d'illustration |
| `tools/sfx/` | synthèse des SFX et de la musique provisoire |

Le pack d'émojis animés et Text3D Studio ne sont **pas** dans ce dépôt (il est public) : garde-les
sur ton disque.

## Installation

```bash
pip install numpy opencv-python-headless pillow scipy yt-dlp
```

```bash
cd tools/text3d && npm install && npx playwright install chromium
```

Construire le moteur Text3D à partir de ton dossier Text3D Studio (une fois) :

```bash
node tools/text3d/build.mjs ~/chemin/vers/text3d-studio
```

## Recettes

Mots-clés 3D (PNG transparents, une image par frame) :

```bash
python tools/text3d/make_jobs.py work/kw.json "kw_pourquoi=POURQUOI:bleu" "kw_200m=200 M€:vert" "kw_officiel=OFFICIEL:orange"
```

```bash
node tools/text3d/render.mjs work/kw.json work/kw
```

Palettes : `bleu`, `vert`, `orange`, `violet`. Chaque séquence dure 2,5 s et contient déjà
l'animation de la réf : le mot se redresse depuis la tranche en tournant (0,18 s, flou de
mouvement), reste 13 % trop grand et penché, se pose à 0,55 s puis grossit lentement. Les clés sont
dans le bloc `motion` de `tools/text3d/presets/keywords_iphone.json` (`"D"` = fin de la séquence).

Émojis animés du pack (ProRes 4444 avec alpha) → PNG :

```bash
mkdir -p work/emoji/argent && ffmpeg -c:v prores -i "pack/Tête Avec de l_Argent.mov" -vf "fps=30,scale=300:-1" work/emoji/argent/f_%04d.png
```

Fonds dégradés (déjà rendus dans `assets/backgrounds/`) :

```bash
python tools/compose/make_backgrounds.py assets/backgrounds
```

Voix guide provisoire (à remplacer par ta voix) :

```bash
python tools/voice/tts.py "Pourquoi tous les clubs veulent ce joueur ?" work/voice_raw.mp3
```

```bash
python tools/voice/tighten.py work/voice_raw.mp3 work/voice_raw.words.json work/voice.wav
```

Avec ta propre voix : transcris-la avec faster-whisper (`word_timestamps=True`) et écris
`voice.words.json` au format `[{"w": "pourquoi", "s": 0.03, "e": 0.31}, …]`.

Démo 10 s :

```bash
python tools/compose/demo10s.py work demo.mp4
```

`STILLS=0.5,2.2 python tools/compose/demo10s.py work check` sort seulement des images de contrôle.

Banque de clips :

```bash
python tools/clips/build_bank.py tools/clips/players.txt clips
```

## Ce qui est provisoire

- **Voix** : TTS en attendant ta voix.
- **Musique** : boucle synthétisée ; prends une prod 120–128 BPM libre de droits (voir DA §11).
- **SFX** : synthétisés pour coller aux spectres de la référence ; remplaçables par ta banque.
- **Images de foot de la démo** : générées par IA (aucun vrai joueur) ; à remplacer par la banque
  de clips.
