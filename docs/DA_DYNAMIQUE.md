# « DA Dynamique » : la DA de la chaîne (vidéos Olise, Palmer/Rogers, City/Palmer)

C'est la DA validée sur les vidéos *Olise au PSG ?*, *Palmer et Rogers virés du palace* et
*Cole Palmer : l'erreur de Man City*. Les détails de fabrication (specs, sous-titres, Text3D, etc.)
sont dans `DA_REFERENCE.md`. Ce fichier-ci résume la version finale, avec tous ses éléments, pour la
refaire à l'identique.

## 1. En une phrase
Voix ElevenLabs rapide + un plan par phrase (≤ 3 s), des mots-clés 3D extrudés, des néons, des
emojis Apple animés, la mascotte en costume avec la tête « ballon bleu », des cartes 3D
OUI / NON pour la question finale et une end card avec le bouton d'abonnement. 60 à 70 s, 1080×1920, 30 i/s.

## 2. Le hook (0 → 5 s) : zéro latence
- La voix démarre à **0,00 s**. Aucun blanc, aucune intro.
- **L'image 0 est déjà pleine** : plan de réaction fort (ex. Pep les mains sur la tête), mot-clé 3D
  déjà posé (`skip=14` pour sauter son animation d'entrée), néon du club, emoji, impact + secousse.
- **0 → 0,5 s en noir et blanc contrasté** (`Mono`), seulement sur l'image de fond : les textes
  restent en couleur. Retour à la couleur sur un flash blanc + zoom flou + bruit d'obturateur photo.
- Sur le mot-choc (« erreurs ») : **croix rouge 3D** (`tools/cross3d`, three.js) qui tourne en
  arrivant, flash rouge, secousse, emoji 😭.
- Ensuite le fond bleu en zigzag avec le blason + le render du joueur, et la pluie de billets
  (fond vert détouré) quand on parle d'argent.

## 3. Le corps
| Élément | Règle |
|---|---|
| Plans | Un plan par phrase, coupé sur le mot (`T("mot")`). Zoom lent de 1,00 à 1,07. Transitions : `zoom_in`, `push_left`, `cover_up` |
| Mots-clés 3D | Text3D Studio, palettes `rouge`/`vert`/`bleu`/`orange`/`violet`, en haut (0,085 à 0,15 H), largeur ≤ 0,80 W |
| Chiffres | Toujours en 3D (47 M€, 22 BUTS…), avec un zoom flou et un impact au moment où le chiffre est prononcé |
| Néons | Kit CapCut « texte néon » (Feu / Bleu / Blanc) : noms de clubs, dates, « TON AVIS ? » |
| Emojis | Pack Apple animé, à droite (0,80 W), à 0,30 H ou 0,72 H, un par idée, en boucle |
| Mascotte | Corps en costume-cravate + tête ballon bleu, sur un fond dégradé vert, rouge ou bleu, buste à 0,525 H |
| Sous-titres | Mot par mot, blanc ; rouge pour le négatif, vert pour le positif (`SENTIMENT`) |
| Fin | Fond bleu + mascotte basse (0,80 H) + cartes 3D OUI / NON qui s'allument à tour de rôle toutes les 0,8 s + mot-clé « MONUMENTAL ? », puis l'end card rouge avec le bouton d'abonnement qui passe à « ABONNÉ » et le néon « TON AVIS ? » |

## 4. Le son
- Musique : `olise/music.mp3` à **−21 dB**, la même sur toutes les vidéos.
- SFX (`palmer/sfx`) : impact + basse à 0 s ; `impact_quick_zoom` sur chaque chiffre ; 3 whooshs
  différents en alternance sur les coupes (−17 dB) ; pièces sur l'argent ; `ui_achievement` sur « ABONNÉ ».
- **Chaque son est coupé à 1,4 s maximum** avec un fondu (2 s pour la foule). Aucune traîne ni
  cliquetis sous la voix : c'était le défaut du « tiktiktik » de la v1 de City/Palmer.

## 5. Les éléments (hors dépôt, car le dépôt est public)
Ils sont rangés dans le kit `DA_Dynamique_kit.zip` envoyé dans la conversation :
`emoji/` (27 emojis Apple animés), `sfx/` (52 sons Mixkit), `kit/` (mascotte ballon bleu,
cartes OUI / NON, boutons d'abonnement, coche, croix plate, blason Chelsea, renders), `cross3d/` (croix
3D rouge, 72 images), `dollar/` (billets détourés, Vecteezy : **attribution obligatoire**), `music.mp3`.
Les mots-clés 3D et les néons se régénèrent pour chaque vidéo (commandes dans `DA_REFERENCE.md`).

## 6. Le code
`tools/compose/city_palmer.py` est le modèle le plus abouti : copier ce fichier, changer `FIX`, la
timeline (`T("mot", n)`), les scènes et les overlays. Composants : `engine.py`, `intro_fx.py`
(ZigzagBG, Emblem), `fx_footage.py` (Shake, Pop, Mono), `fx_night.py` (DebateCards, EmojiCrowd,
FitStill, make_card).
