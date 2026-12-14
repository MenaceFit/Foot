# Banque de clips de joueurs

But : avoir pour chaque joueur une réserve de plans courts (**3 s max**, 2,5 s par défaut), déjà
recadrés en 9:16, pour changer de plan toutes les 1,5–2,5 s comme dans la DA (voir
`DA_REFERENCE.md` §2 et §4).

## 1. Ce que fait l'outil

`tools/clips/build_bank.py` :

1. récupère les vidéos de chaque ligne de la liste (lien YouTube / TikTok / Instagram, recherche
   YouTube `ytsearchN:…`, ou fichier sur ton disque) avec `yt-dlp` ;
2. coupe chaque vidéo en plans (détection de changement de plan par histogramme) ;
3. redécoupe tout plan trop long en morceaux de `--max-shot` secondes, jette ce qui fait moins de
   `--min-shot` ;
4. saute l'intro (3 s) et la fin (4 s) de chaque source (logos, écrans de fin) ;
5. jette les plans trop sombres ou trop statiques, garde les `--per-source` plans qui bougent le plus ;
6. recadre en 1080×1920 30 fps **centré sur le mouvement** (le joueur reste dans le cadre), sans son ;
7. assemble un montage par joueur et un montage global.

## 2. Utilisation

```bash
pip install yt-dlp opencv-python-headless numpy
```

```bash
python tools/clips/build_bank.py tools/clips/players.txt clips --max-shot 2.5 --per-source 25
```

Sortie (dossier `clips/`, ignoré par git) :

| Fichier | Contenu |
|---|---|
| `clips/<joueur>/<joueur>_<source>_<nnn>.mp4` | un plan, 1080×1920, ≤ 2,5 s |
| `clips/<joueur>/_montage.mp4` | tous les plans du joueur bout à bout (cuts secs) |
| `clips/<joueur>/_sheet.jpg` | planche contact pour choisir vite |
| `clips/_ALL_montage.mp4` | tous les joueurs, plans entrelacés |
| `clips/index.json` | source, timecodes, score de mouvement de chaque plan |

Tu poses ensuite tes transitions toi-même (push haut/gauche/droite, pixel : voir DA §10).

## 3. La liste des sources

`tools/clips/players.txt`, une ligne par source : `Joueur | source`.

```
Kylian Mbappé | ytsearch2:Kylian Mbappé 4K clips for edits scenepack
Kylian Mbappé | https://www.tiktok.com/@compte/video/1234567890
Kylian Mbappé | ~/Videos/mbappe_real.mp4
```

- **Mélange les sources** pour chaque joueur : 1–2 scene packs YouTube, 1–2 TikTok, tes propres
  fichiers. Plus de sources = plus de variété de plans (matchs, entraînements, célébrations).
- Les chaînes « 4K clips for edits » / « scenepack » publient des images prévues pour les
  monteurs : ce sont les meilleures bases (pas de texte incrusté, bonne qualité).
- Une source avec un gros logo ou des sous-titres incrustés donnera des plans inutilisables :
  retire-la de la liste.

## 4. Droits

Les images de match appartiennent aux ligues et diffuseurs. Utilise des clips proposés pour les
edits, des extraits courts transformés (commentaire, montage, texte) ou tes propres images, et
garde la banque **en local** : ne la publie jamais dans ce dépôt (il est public), le `.gitignore`
exclut `clips/`.

## 5. Brancher la banque dans un montage

Dans `tools/compose`, un plan de la banque s'utilise comme B-roll :

```python
from engine import Clip, Scene
Scene(t0, t1, Clip("clips/kylian_mbappe/kylian_mbappe_youtube_003.mp4", z0=1.0, z1=1.08))
```

Le zoom lent `z0 → z1` donne le même mouvement que les plans « produit » de la DA.
