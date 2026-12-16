# « DA Story » : analyse de la DA de référence qui fait d'excellentes stats

Analysée sur 2 vidéos d'un compte concurrent (≈ 70 s chacune, 576×1024 à 30 i/s) :
*l'embrouille Balerdi / Wahi (OM-Nice)* et *Mbappé : le défenseur qu'il n'a jamais pu passer (Todibo)*.
Le principe : **un mini-documentaire**. On part d'une phrase réelle choquante, puis on raconte
l'histoire qui l'explique, avec des dates, des enjeux, des chiffres et un avis personnel, jusqu'à une leçon et une question.

## 1. La structure (identique sur les deux vidéos)
| Temps | Bloc | Exemple (Balerdi / Wahi) |
|---|---|---|
| 0 → 5 s | **HOOK = la phrase réelle**, avec le son d'origine (micro du terrain ou interview) et la **traduction / transcription** en citation jaune | « T'étais rincé quand t'étais chez nous. » « Et toi, ça fait 5 ans que t'es éclaté. » |
| 5 → 8 s | **La phrase qui recadre** : « Ça, c'est l'embrouille qui a pété entre X et Y » / « Ça, c'est les propos de X au sujet de… » | « Ça c'est l'embrouille qui a pété entre Balerdi et Wahi » |
| 8 → 14 s | **La promesse** : la conséquence qui donne envie de rester | « …ont eu une incidence terrible sur la fin du match » |
| 14 → 30 s | **Le décor** : date exacte, journée, stade, classement des deux clubs (badges de stats), passé commun | 26 avril, 31e journée, OM 6e, Nice 15e, « 6 mois à l'OM » |
| 30 → 48 s | **Le récit** chronologique, minute par minute, avec le score qui bouge | chambrage, 76e : 1-0, penalty, Panenka à la 88e |
| 48 → 62 s | **L'avis perso** (« Pour moi, c'est là le vrai point de bascule ») + la citation qui le prouve | « Wahi le dit lui-même dans L'Équipe… » |
| 62 → 70 s | **La leçon** en une phrase-punchline et/ou la **question** aux abonnés | « Tu ne provoques pas un attaquant qui n'a besoin que d'un seul ballon » |

Le suspense est géré **par la retenue d'information**. Dans la vidéo Mbappé, le nom du défenseur
n'est donné qu'à 34 s, après une fausse piste (« ni Upamecano, ni Saliba, ni Varane »). Pendant ce
temps, une carte avec une silhouette « ? » occupe l'écran.

## 2. L'image
- **Le hook en format cinéma** : bandes noires en haut et en bas, plan serré sur les visages pendant
  l'échange, au ralenti, avec un léger grain et un vignettage.
- **Les citations du hook** : condensé gras **italique jaune** (#FFD400) entre guillemets, avec en
  dessous l'auteur en petit (« – Balerdi »), centré à environ 0,50 H. Le mot le plus violent passe en
  **rouge géant** (#E8141B, majuscules, ombre noire) : « ÉCLATÉ », « LE PLUS PUISSANT ».
- **Les sous-titres de la narration** : condensé gras blanc en majuscules, **petit** (≈ 0,045 H),
  1 à 4 mots, à 0,50 H, sans fond. Pas de couleurs ni d'emojis : un ton sobre de « documentaire ».
- **Les plans** : du footage HD étalonné (teintes froides, contraste doux), des plans de docu ou de
  coulisses (vestiaire, conf de presse, portraits en gros plan), avec un zoom lent. Une coupe
  toutes les 1,5 à 2,5 s, toujours sur un mot.
- **Le watermark** : petit logo blanc en haut à droite pendant toute la vidéo.

## 3. Les illustrations (motion design « broadcast »)
1. **Badge de stat** : blason dans un **rond blanc** + grand chiffre en **dégradé or** (« 15E », « 6E »,
   « 6 MOIS ») + une **pilule sombre à bord doré** en dessous (« LUTTE POUR LE MAINTIEN »,
   « WAHI À L'OM · 2024 »). Il est posé au centre sur le footage (assombri ou flouté).
2. **Pilule de date** en verre dépoli : « LIGUE 1 · 31E JOURNÉE / 26 AVRIL 2026 / VÉLODROME ».
3. **Panneau « 5 DERNIERS MATCHS »** en verre bleu, avec le blason et des pastilles V / N / D qui apparaissent une par une.
4. **Tableau de score** « 1-0 » avec les deux blasons + le détourage du buteur en dessous.
5. **Détourages de joueurs** (photos officielles) **avec un halo de la couleur du club**, alignés
   en bas de l'écran pour présenter les acteurs (Balerdi + Medina).
6. **Carte mystère sur fond sombre texturé** : bouclier doré « ? » en haut, une question en blanc et or,
   le portrait du joueur dans un cercle doré avec son nom, une bulle « … » (il est en train d'écrire),
   une silhouette « ? » à côté, puis un badge **VS** rouge.
7. **Duel de stats** : un panneau vert où des pièces d'or s'empilent ligne par ligne, puis un
   **tampon rouge** (« TOUJOURS CONTENU »).

Le principe commun : **chaque fait chiffré devient une illustration**, et jamais un simple texte.

## 4. Le son
- **Un tapis musical sombre et continu** (beat trap / drill cinématique, beaucoup de sub, ≈ 136 BPM
  sur l'une, ≈ 100 BPM sur l'autre), assez bas sous la voix.
- **Une coupure de la musique (≈ 0,3 s) juste avant la révélation clé**, puis la musique repart sur
  un impact grave (vers 25,8 s dans la vidéo Balerdi, sur « 6 mois à l'OM »).
- **Peu de SFX, mais placés précisément** : un whoosh sur les grosses coupes, un clic ou un pop « UI »
  à l'apparition de chaque badge ou panneau, des « ting » sur les pièces qui s'empilent, un impact sur le
  tampon rouge, un riser avant le nom révélé. Aucun bruitage « cartoon ».
- Les SFX du concurrent ne peuvent pas être extraits proprement : ils sont mixés sous la voix et la
  musique. Ce sont des sons de banque classiques, dont on a des équivalents libres dans `palmer/sfx`
  (`pop_hard_click`, `whoosh_*`, `money_coins_clink`, `impact_*`, `glitch_*`). Il manque deux types à
  ajouter : « bulle de message / frappe » et « riser court ».

## 5. Pourquoi ça marche
- Le hook est une **vraie phrase, dite par la vraie personne** : preuve + conflit + curiosité
  (« qu'est-ce qui a pu le pousser à dire ça ? »).
- La phrase de recadrage à 5 s répond à « de quoi on parle ? » et **promet une suite**.
- Les dates et les chiffres donnent de la **crédibilité**. L'avis perso (« pour moi… ») suscite des commentaires.
- La leçon finale est facile à partager. La question finale déclenche les commentaires.

## 6. Adapter à notre chaîne (recette)
Hook : citation traduite (jaune) + mot rouge géant + bandes noires → « Ça, c'est l'embrouille qui a
éclaté entre… » → badges de stats or/blanc pour chaque chiffre → récit minute par minute → « Pour
moi… » → leçon → question. On peut garder notre mascotte et les cartes OUI / NON **seulement pour
la question finale**, pour rester sur le ton sobre du docu.
