# Mémoire du projet (chaîne TikTok foot)

- Réponds toujours en français.
- Le dépôt est PUBLIC : on n'y met que du code et de la doc. Jamais de footage, de photos, de voix,
  d'emojis, de sons, de blasons, de renders ni de kits tiers. Les scripts (`scripts_viraux.md`,
  `script_*.md`) restent hors git (`.git/info/exclude`).
- Les DA à connaître :
  - **DA Dynamique** (`docs/DA_DYNAMIQUE.md`) : la DA de la chaîne (mascotte ballon bleu, 3D,
    néons, emojis Apple, hook sans latence). Le modèle de code est `tools/compose/city_palmer.py`.
  - **DA Story** (`docs/DA_STORY.md`) : la DA de référence d'un concurrent qui fait de très bonnes stats. Hook =
    embrouille réelle traduite, puis récit docu, badges de stats or/blanc, avis perso, leçon, question.
  - Les détails techniques (Text3D, néons, sous-titres, mascotte…) sont dans `docs/DA_REFERENCE.md`.
- Hook : la voix démarre à 0,00 s et l'image 0 est déjà pleine. Les SFX sont coupés à 1,4 s maximum.
- Pas de deepfake sexuel de vraies personnes. Une image IA d'une vraie personne porte le label « IMAGE GÉNÉRÉE PAR IA ».
- Concept **Métiers rares** (nettoyeur de tombes, footage @thegravecleaner sous licence) : format artisan + client
  (`tools/compose/artisan_edit.py`). Bandeau blanc avec emojis pendant le hook, sous-titres de 1 à 2 mots avec un mot
  en couleur, voix seule (ni musique ni SFX), tous les clips en miroir, **pas de flou** sur les tombes (choix du créateur).
  Nouvelles sources repérées (accord à demander avant de publier) : **@cornwallgravecare** (TikTok, 1080x1920 sans texte ni logo, 23 M de vues
  sur sa meilleure vidéo, la meilleure matière), puis @madheadliam1, @headstoners.gravetending, @forgetmenot.grave, @witte_vlinder. À éviter : @_the_clean_girl
  et @gravecleangirl (sous-titres incrustés, visage connu). Bilibili, Douyin et Xiaohongshu : presque rien d'original sur cette niche.
  Format retenu pour 65 s et plus : **une seule tombe suivie du début à la fin** (`tools/clips/cut_shots.py`), plein cadre 9:16, geste étrange à
  l'image 0 (pelouse arrachée, drap jeté), une artisane à l'écran = « ma femme » dans le récit, secret de famille révélé, question-dilemme.
  Hooks visuels qui collent au récit : objet trouvé dans la tombe (planche écrite à la main), dalle soulevée, trous de la dalle. Un seul mystère posé en
  2 phrases, réponse vers 60 % de la vidéo, dernier retournement juste avant la question.
  Autres sources tombes : **@illianaheadstonecare** (27 M, 1080x1920 sans texte, caveaux et stèles, mais carton « reproduction interdite sans
  permission » : ne rien monter sans accord écrit), @pastpreservation (stèles cassées ou enterrées, 15 M, texte incrusté), @millennialstonecleaner (30 M, petit texte
  en haut), @headstone.history (6 M). À éviter : @kunmivies, @barry_mr_deep (exhumations, restes humains, bandes noires), @cleanlinessisfaith (720p, texte).
- Niche **Ostéo / craquages** (2e compte) : banque dans le scratchpad `bank_osteo/` (Alex ChiroCare, ShiliTV, BeautyASMR,
  Lao Zhang), indexée par `tools/clips/bank_index.py --niche osteo`, craquages repérés par `tools/clips/crack_finder.py`.
  Jamais de mineurs, aucune promesse de guérison, pas de cadrage sexualisé.
  Montage : même DA que Métiers rares (`artisan_edit.py`), une seule patiente par histoire, réaction du visage à l'image 0,
  recadrage avec `flip_cut.py --cx`, plans sans sous-titres chinois. Voix : ElevenLabs `eleven_v4`, voix « Kevin »
  (clé injectée par le proxy). Le son réel des craquages passe par `SFX` dans `edit.py`.
  Format « bords flous » (demande du créateur) : `flip_cut.py --frame 330:1080` pose le plan à sa taille d'origine sur une copie
  floutée (`ZOOM_ALL=1.0`, `BANNER_Y=0.100`, `SUBS_Y=0.778`). Sources les plus nettes : ShiliTV et BeautyASMR (Bilibili 1080p, TikTok
  @shiliasmr en 1080x1920). Hook vulgaire autorisé, mais pas d'insulte visant la personne à l'écran.
  Durée demandée : **plus d'une minute** (65 à 70 s, soit environ 1450 caractères de script). Les vues des sources montrent que le
  geste choquant ou improbable (lames, hachoir, feu, papy de 89 ans) bat le craquage simple : on ouvre dessus, gros plan à l'image 0.
  Les TikTok de @shiliasmr (1080x1920, sans logo ni sous-titres) sont la meilleure matière : `flip_cut.py --crop Y:1080 --frame 330:1080`
  garde la pleine définition. Structures qui marchent : objet choquant + secret révélé (cheveu dans l'œil), ou pari chiffré + arnaque finale.
  **Formule validée par les stats (déc. 2026)** : @osteo_paris (français, images reprises, 145 vidéos en 5 mois, 11 à plus d'un million de vues) et
  @paulweber60 (même format en anglais). 1) vrai cri ou craquage avec le son d'origine pendant 1 à 2 s, PUIS la voix (exception à la règle « voix à
  0,00 s », pour l'ostéo) ; 2) bandeau « métier + problème + durée » (« CE MAÇON EST BLOQUÉ / DEPUIS 2 SEMAINES ») gardé une quinzaine de secondes ;
  3) douleur VISIBLE à l'image, un seul patient, avant / après filmé ; 4) ton sincère de praticien, pas de sketch ; 5) fin émotion + envie de partager.
  Jamais « guéri » : dire que le patient devra revenir. Pas d'emoji rieur sur quelqu'un qui souffre, le bandeau ne cache pas le visage.
  **Montage dynamique (demande du créateur, codes relevés chez @osteo_paris)** : flèches rouges plates qui tombent pile sur la cible dont parle la voix,
  caméra toujours en mouvement (zoom lent, léger tremblé, zoom sec sur le mot fort, flou de balayage sur quelques coupes) et petits SFX discrets
  (whoosh, pop, impact, sous la voix). Code : `tools/compose/fx_osteo.py`, branché par `CAMERA` et `ARROWS` dans `edit.py` ; rendu avec `WORKERS=4`.
  Dosage voulu par le créateur : **ne pas abuser des effets**. Par vidéo : 2 cercles rouges (`Circle`, sur l'élément clé), 1 ou 2 flèches, 2 ou 3 zooms secs
  ou balayages, SFX très bas. Recadrer pour sortir les textes incrustés et les visages des passants.
  Sources à plus fort impact (accord à demander) : **@thaichiro** (Vietnam, 1080x1920 sans texte, patients portés ou en fauteuil qui repartent debout),
  @drelahi, @fresnoringdinger, @dr.travis.lamperski, @drtubio (texte incrusté), @masterchrisleong (720p).
- Concept **Bitume / allées noires** (satisfying, niche « métier inconnu ») : enduit noir étalé à la raclette, récit à la 1re personne
  (« Personne ne connaît ce métier. Et pourtant, je gagne 5000 € par mois »). Montage `artisan_edit.py` avec `SUBS = "simple"` (`tools/compose/fx_simple.py`) :
  **sous-titres blancs simples, au milieu de l'écran, pas trop gros, très léger relief 3D et petite ombre, sans animation**. Le créateur déteste
  les sous-titres à un mot en couleur ET les effets d'explosion ou d'éclats : ne pas les reproposer. Pas de bandeau.
  Clips en miroir, ni musique ni SFX, plus d'une minute.
  **Voix forte** (toutes les niches, demande du créateur) : `LOUD = -8.0` dans `edit.py` (`engine.loud_voice` : compression, présence, limiteur) ;
  on doit tout entendre avec le téléphone presque au minimum.
  Image 0 : seau d'enduit versé en gros plan (@thesealcoatinguys 7503217553519496491 à 173,6 s). Varier les chantiers, un plan = ce que dit la phrase.
  Ressort de rétention : un **morceau gris reste au milieu du noir** (carré, triangle) et n'est refermé qu'à la fin, au moment de la chute.
  Vidéo 3 (Dijon) : la voiture qui roule dans l'enduit frais (@thesealcoatinguys 7609337600742083853, de 0 à 10 s, puis lavage des traces au jet et à la brosse ;
  recadrer `--crop 400:1048` : un enfant est visible à la fenêtre). Ressort : une injustice filmée à l'image 0, puis celui qui a fait le mal se piège tout seul.
  Vidéo 4 (Angers) : le client coincé qui sort sa voiture sur une planche et des tapis posés sur l'enduit frais (@thesealcoatinguys 7681064086653750542, en 1080p : format
  `bytevc1_1080p`, image utile `--crop 245:1430`, ou `245:1140` quand un sous-titre est incrusté). Ressort : un compte à rebours (la femme qui accouche) et un seul chantier du début à la fin.
  Vidéo 5 (Limoges) : 1400 € facturés à sa propre mère, facture encadrée (@thesealcoatinguys 7508528019791727914, dame aux beignets ; `245:1100` pour couper les sous-titres incrustés,
  billets comptés à 52,5 s de 7508554749185183018). Toujours contrôler le début ET la fin de chaque plan : un mot anglais incrusté peut n'apparaître que sur 3 images.
  **Méthode du créateur (doc « Claude MasterV3 », déc. 2026)** pour les scripts « repost amélioré », toutes niches : prix choquant dans les 2 premières phrases (argent, famille), environ 200 mots en voix IA
  (250 en vraie voix), phrases reliées (et, donc, mais), auto-critique avant d'écrire, **jamais deux fois la même structure, le même début ni la même fin**, enjeu implicite (ne jamais dire « reste jusqu'à la fin »),
  twist émotionnel. Les 4 premiers scripts bitume répètent « personne ne connaît ce métier, 5000 € par mois » et finissent par « Toi, tu… ? » : varier. Demander ensuite les stats TikTok (visionnage moyen de 20 s
  ou plus, 20 % jusqu'à la fin, 50 % après le hook) et corriger le script suivant. Pas d'histoire inventée sur une célébrité nommée.
  Sources (accord à demander avant de publier) : **@thesealcoatinguys** (la meilleure, 186 M / 90 M / 49 M, sans logo pendant le travail ; textes
  incrustés au début et à la fin, image utile `--crop 245:1430`), @thedrivewayguypa (40 M, bitume fissuré), @blackmagic.598 (21 M),
  @sealcoatingman (17 M, sous-titres), @seal.central.sealcoating (11 M), @sealcoatingislife (30 M, vrai 9:16, mais filigrane : ne pas l'effacer).
  **Durée (demande du créateur, 26 déc. 2026) : jamais plus de 1 min 02**, pour un meilleur temps de visionnage ; viser 60,5 à 61,5 s (la monétisation TikTok demande plus d'une minute),
  soit environ 185 à 195 mots. Cette règle remplace les durées de 65 à 70 s notées plus haut, toutes niches.
  Sources ajoutées le 26 déc. 2026 (`bank_seal/v/`, accord à demander). **Marquage routier** (peinture jaune ou blanche fondue, 1080x1920, sans texte incrusté) : **@karlthelinepainter** (33 M et 31 M, filmé
  à la 1re personne), **@roadmarking4u** (35 M, bonhomme jaune), @colchesterroadmar (4 M, « SCHOOL », rond « 20 »). Enrobé chaud : @asphaltcareservices (15,7 M, rouleau sur un carré noir),
  @allamericanasphalt (5 M, vue de drone), @silindirasfalt (24 M, Turquie). Sealcoating : @mika.cleaning (15 M), @driveway.seal (9,6 M) et @blackmagic.598 (texte incrusté, à recadrer).
  Attention : mots anglais au sol (SLOW, SCHOOL), à l'envers en miroir ; préférer flèches, bonhomme, lignes et passages piétons.
  Chine : Douyin et Xiaohongshu demandent un compte connecté, Kuaishou bloque ; sur Bilibili, les vidéos de sealcoating à 3 ou 4 M sont des reprises américaines avec logo et sous-titres (ne pas les prendre).
  Français, marquage au sol (sans mots anglais, faciles à contacter) : **@fullshs** (74,7 M et 55,7 M, flèches), **@julienlepeintree** (7,7 M, ronds « 30 », 720p, un texte incrusté par moments).
  Autres : @baseline_flooring (34 M, lignes de gymnase), @bigboystriping (15 M, nuit), @jakepaintsroads (6 M, texte incrusté), à vérifier : @mrtypan (16 M), @coastpave (9 M).
  Vidéo 6 (Toulouse) : un patron paie 500 € pour effacer une place handicapé, le peintre en fait deux (@karlthelinepainter 7708520510912564502 : dessin usé, sol mouillé, bâtiment à 96 s ; texte incrusté
  de 0 à 3,5 s). Ressort : injustice, argent pris, retournement (« mon chef, c'est mon père »). Voix **Noé** (ElevenLabs `7pDdnNI6PhXmAp0pXFZm`, vitesse 1,1) à la place de Kevin : avis du créateur attendu.
  **Stats de la vidéo 5** (4 h après publication, voix Kevin, 65,5 s) : 2 154 vues, 26,2 s de visionnage moyen, 26,9 % jusqu'au bout, mais 54 likes, 5 commentaires, **0 partage**.
  La rétention est bonne, c'est l'envie de partager et de commenter qui manque : viser un sujet qui divise ou qu'on envoie à quelqu'un (parents, école, mairie), avec un vrai choix à la fin.
  Vidéo 7 (Nantes) : 1500 € d'amende pour avoir peint un passage piéton devant l'école de sa fille (@karlthelinepainter 7663183405663767830 à la 1re personne et 7541287067758644502 en plan large au
  crépuscule, texte incrusté jusqu'à 5 s ; nuit 7650008312682958102 et @bigboystriping ; @colchesterroadmar ; @remelo53 7706492440420650262, voiture rouge à 35,95 s). Voix Kevin.
  Peinture blanche à l'image : `SUBS_STRONG = True` dans `edit.py` (contour et ombre plus marqués, sinon les sous-titres blancs se perdent).
  Stats de la vidéo 5 après 15 h : 3 897 vues, 27,4 s de visionnage moyen, 28,4 % jusqu'au bout, 93 likes, 6 commentaires, **1 partage**. Le créateur pense que c'est le côté satisfaisant qui retient :
  garder du noir qui coule ou se lisse à l'image du début à la fin, et chercher l'histoire qu'on envoie à un pote. Il autorise le vulgaire et le totalement loufoque.
  Vidéo 8 (près de Clermont) : payé 800 € par la mairie pour effacer un dessin obscène, que le narrateur peint lui-même autour des trous pour faire refaire la rue ; tout le village en veut un.
  Règles : ne jamais montrer le dessin (peinture ordinaire à l'image), gros mot écrit « b*te » dans les sous-titres, recadrer sous le visage de @marquize.7. Image 0 : flaque noire tirée à la raclette
  (@thesealcoatinguys 7721502888270499103 à 0,3 s).
  Sources ajoutées le 27 déc. 2026 (accord à demander) : **@marquize.7** (nids-de-poule, 40 M et 38,6 M, 720x1280, parle français), **@harrypearl1** (27 M, enrobé chaud qui fume, 1080x1920), à vérifier : @pindog21, @atriumcraft.
  **Voix gratuite** (crédit ElevenLabs vide jusqu'à la mi-janvier 2027) : Qwen3-TTS-12Hz-0.6B-CustomVoice en local, voix « aiden », `language="French"`, nombres écrits en lettres, deux prises par paragraphe,
  puis `tighten_voice.py` et assemblage. Avis du créateur attendu.
  Bitume chaud : @caliboi559mn (127 M). Sols en résine : @bigpoxy.floors (63 M), @interiorsinmotion (19 M). Chine : @zhong_qing (90 M, lavage) et
  @morandi_jason (8 M, autonivelant) ; Bilibili et Douyin reprennent surtout les vidéos américaines sur ce métier.
  **Étude « repost amélioré » en France (27 déc. 2026)**, sur les vraies stats de comptes et une cinquantaine de transcriptions. Comptes qui marchent : @tombcare (médiane 488 k, 23 vidéos à plus d'un million),
  @osteo_paris (médiane 71 k), @craizyjob (tapis, médiane 40 k), @leschroniquesdupinceau (médiane 7 k, 2 vidéos à plus d'un million), @deven_au_macdo (marquage au sol, médiane 1,4 k, une à 1,9 M),
  **@sike_custom** (allées et béton : 1,2 M et 333 k), @romainquicoupe (6,6 M). Points communs des vidéos qui percent : une dispute ou un geste généreux avec UNE personne précise, un jugement moral dont on débat
  (patron, voisin, radin, « j'aurais fait quoi ? »), l'enjeu dès la première phrase, un seul chantier qui avance à l'image. Ce qui retombe : mystère poétique inventé, explication technique, formule recyclée.
  Norme du format (vraie aussi pour les échecs) : environ 240 mots par minute et une dizaine de coupes par minute. La vidéo 8 avait 45 coupes sur 10 chantiers : à ne plus faire, viser moins de 25 plans.
  **Correction** : 1 partage pour 3 900 vues n'est PAS le blocage (les vidéos à un million en ont 0,2 à 1 pour 1 000 vues). Le hasard et le volume comptent : le même script de @leschroniquesdupinceau
  a fait 1,4 M puis 1,5 k. Moins de 5 k vues sur quelques vidéos est normal ; aucun seuil officiel de rétention n'existe.
  Vidéo 9 (Perpignan) : un livreur en scooter plante 4000 € de béton frais, parce que le narrateur a écrit « Passez par l'allée » ; choix entre se taire et avouer, le livreur est embauché et devient son chef.
  Images : @jacob.roche5mg 7023665237152795905 et @mr_tik 7227359027489967368 (même scène, ouvrier avec téléphone en main), @klkbuilds, @henson.concrete, @z.essentials, @concretepimp69 (accord à demander).
  Plaque masquée, visages des ouvriers hors cadre (l'histoire est inventée). 245 mots, 24 plans.
  **SFX (bitume et béton)** : après écoute, le créateur ne garde QUE le son de caisse (« kaching »), sur les sommes d'argent. Ni apparition, ni flash, ni clic, ni riser. Pas de musique.
  Voix Kevin de nouveau disponible par le connecteur ElevenLabs (`zVrWtLr70jn6SeaARX0i`, `eleven_v4`, environ 740 crédits par prise) : prendre 2 prises, transcrire, resserrer, puis `atempo` jusqu'à 1,1.
  **Hook doublé à la porte (demande du créateur, modèle : la vidéo à 6,6 M de @romainquicoupe)** : prendre une vraie scène filmée où deux personnes se parlent (artisan qui sonne chez un client) et la redoubler
  en français avec deux voix, dialogue réécrit pour être viral, plan fixe d'une seule prise, puis enchaîner sur les images de bitume. Caler chaque réplique sur les gestes d'origine (qui parle, main levée, poignée de main).
  Sources de scènes à la porte (accord à demander) : **@sbpressurewashing** (7381147196487372063 : porte de 0 à 20,4 s, 1080x1920, sous-titres incrustés coupés par `--crop 626:1294`), @sbmowing.
  **Dialogue de 5 secondes maximum (correction du créateur, la 1re version à 17,7 s était « bien trop longue »)** : 3 répliques, une info choc par réplique, puis le récit. Réactions courtes et parlées (« Ah non ! »),
  jamais de réplique d'explication. Pour la qualité : balises de jeu `eleven_v4` (`[angry]`, `[ashamed, quietly]`), plusieurs prises de chaque réplique, une voix d'acteur plutôt qu'une voix de narrateur, répliques qui
  s'enchaînent sans blanc, champ-contrechamp (un cadrage par réplique), et son « sur place » avec `pedalboard` (coupe-bas 130 Hz, compression, petites réflexions de 11 à 29 ms, réverbe très courte), sans bruit d'ambiance.
  Vidéo 10 (Béziers), version 2 : « Je vous refais l'allée, gratuitement. – Ah non ! Le dernier, il m'a piqué 8000 balles ! – Je sais. C'était mon patron. » (4,9 s) ; total 60,8 s, 24 plans ; chute dite par le vieux
  monsieur (« c'est le seul qui est revenu »), retour à la porte. Voix : Kevin + **Olivier** (acteur, ElevenLabs `GFj5Qf6cNQ3Lgp8VKBwc`, avis du créateur attendu ; il remplace « Voix grand père » `t4fHUMAMZxaaV2inHOnb`).
  **Version 3 (le créateur a trouvé la voix d'Olivier « pas agréable » et les clips pas assez nets)** : Olivier abandonné (mesure : 10 à 13 dB d'aigus de plus que les autres voix, criard), remplacé par **David**
  (`fEtpdogpDkBrq53KdupV`, la cinquantaine, grave et chaleureux, avis du créateur attendu ; en réserve : Denis `FG8zfqqRYF7D00PJlTzj`, Alain `c21jLBggoCD9R3AJ2nTU`). Balises douces (`[bitter, natural]`, `[calm, warm]`), jamais `[angry]`.
  **Ne plus mettre d'effet « sur place » sur les voix** (réflexions, réverbe, compression en plus) : voix propre, et `PRESENCE = 1.5` dans `edit.py` (moins d'aigus dans `loud_voice`).
  **Netteté des clips** : vérifier la vraie définition avant de choisir (`ffprobe`, format `bytevc1_1080p`) ; jamais de source 720p, pas de recadrage serré (moins de 1000 px de haut) sur la porte, pas d'agrandissement par IA sur
  un visage (il le déforme). Les plus nets : @thesealcoatinguys 7721135925606157582 (texte avant 5,3 s et après 62 s) et 7721502888270499103 (« AHEAD » de 57,6 à 58,5 s, texte de 63 à 78 s), `245:1430`, presque 2 fois plus de détail que @thedrivewayguypa.
  Version 2 : maison en briques de @thedrivewayguypa 7633270120344833293 (raccord avec la porte), ancien chantier 7657648790614166797 (texte incrusté avant 12 s et vers 102 s). `SUBS_Y = 0.62` pour laisser les visages libres.
  Bien préciser en description que l'histoire est une fiction.
  Vidéo 11 (Vierzon), même format, autre scène et autre histoire : « Votre mari a payé pour refaire l'allée. – Mon mari ? Il est mort y a deux ans. – Madame… il m'a appelé hier. » (4,9 s, sans « Bonjour » : on entre direct dans
  le choc) ; total 61,1 s, 24 plans. Ressort : mystère du mort qui appelle, résolu vers 45 % (le fils porte le même prénom), bout gris laissé au milieu puis refermé par le fils, traces de chaussons, question de pardon.
  Scène : @sbpressurewashing 7355716481692224814 (dame en robe de chambre, 1080x1920, texte coupé par `605:1315`, porte qui s'ouvre de 0 à 3 s). Bitume : un seul chantier, @thesealcoatinguys 7510700235304488238 (`245:1430`, aucun
  texte de 8 à 182 s, le plus net de la banque : ombre de l'ouvrier sur l'herbe, bout gris à 78, 93, 104 et 121 s, traces de pas à 115 et 130 s, chaussons au bord à 132 et 140 s ; visage de l'ouvrier à 61 et 148 s, à éviter).
  Voix de la dame : **Clo** (ElevenLabs `EMuO6fFLrXKOryHzij6K`, grand-mère douce ; en réserve Loulou `1T2MOlQA0Xp3hNv1dBxp`). Avis du créateur sur la vidéo 11 : « Excellent », puis demande de **meilleures voix**.
  Vidéo 12 (Montauban), même format : « Madame, vous me connaissez pas. – Euh… non. – C'est mon frère qui vous a cambriolée. » (4,7 s) ; total 61,6 s, 24 plans. Ressort : dette morale du frère, la dame savait depuis le début
  (l'assiette « sans petits pois »), bout gris refermé, puis le fils débarque ; fin sur un choix impossible (« vous le donnez, le nom ? »). La faute retombe toujours sur quelqu'un qu'on ne voit jamais.
  **Les personnages parlent aussi pendant le récit** (la dame et son fils disent leurs répliques au lieu d'être racontés). Voix (avis attendu) : **Nathan** (`Ayvd8fDj52DfUWXZeAFe`, narrateur, balise `[lively, expressive, telling a crazy
  story to a friend]`, sinon il est plat), **Loulou** (la dame), Denis (`FG8zfqqRYF7D00PJlTzj`, le fils). Écartés, trop aigus : Hugo `3Tp5mYhT9wrfnry9pzvV`, Lucien `SFB33nwu9KAKT7Dy3QNg`.
  Une prise peut contenir un faux départ (« C'est… non » au lieu de « Euh… non ») : transcrire chaque réplique du hook isolément avant le rendu. Ne pas reprendre la même somme d'argent d'une vidéo à l'autre (3200 € en vidéo 11, 6500 € en vidéo 12).
  Scène : @sbpressurewashing 7464752255380524318 (dame en polaire, texte coupé par `612:1300` ou `612:1000` avec `--cx .4`, main devant la bouche à 23 s, dame de profil à 25,3 s). Bitume : @thesealcoatinguys 7516647404586765581
  (`245:1430`, sans texte de 5 à 180 s ; triangle gris refermé de 152,2 à 155,5 s ; collègue de dos à 95 s ; bord net à 45 s).
  **Récompenses supplémentaires TikTok** (pages officielles lues le 28 déc. 2026 ; le créateur ne les a pas eues sur les 3 vidéos avant le hook à la porte, cause exacte inconnue) : elles dépendent de trois critères, contenu bien conçu
  (1080p, image nette, montage soigné), attrayant (temps de visionnage, accroche dans les 5 premières secondes) et spécialisé (savoir-faire d'un métier, utile au public). Aucun seuil chiffré n'est publié. Plus de 1 min et 1 000 vues admissibles
  (vues de plus de 5 s). **Risque principal du compte** : TikTok appelle « original » un contenu filmé et produit soi-même, et exclut les vidéos d'autres personnes « sans idées nouvelles et personnelles ». L'accord des sources ne suffit pas.
  Donc, dans chaque vidéo : **un vrai conseil de métier lié à l'histoire** (exact), et dès que possible des plans filmés par le créateur ou sa propre voix. Diagnostic par vidéo : TikTok Studio, Programme de récompenses, onglet « Récompense supplémentaire ».
  Vidéo 12, version 2 (61,5 s, 24 plans) : conseil ajouté (« l'hiver, l'eau rentre par le bord, elle gèle, et tout pète ; couche fine, jamais épaisse »), hook gardé (« il est excellent »), porte nettoyée avec `tools/clips/still_cam_enhance.py`
  (caméra fixe : fusion de vraies images, IA sur le décor seulement, jamais sur les personnes). La même scène existe sur YouTube (`3TRYxH121-Q`, chaîne SB Pressure Washing), bloquée depuis le conteneur : demander le fichier au créateur.
  Vidéo 13 (Brive), même format : « Monsieur, on me paye 2000 euros pour bousiller votre allée. – Quoi ? Mais qui ça ? – Votre voisin. Il nous regarde, là. » (5 s) ; total 61,5 s, 24 plans. Ressort : complot à deux contre le voisin, bout gris gardé
  sans dire pourquoi, le voisin est en fait locataire du papy ; fin dite par le papy (« je le garde, ou je le vire ? »). Conseil vrai : une couche trop épaisse craque, deux couches fines sur sol sec tiennent. Voix : Nathan, David (le papy), Denis (le voisin).
  Porte : @sbpressurewashing 7480765556442909982 (le bras tendu vers le voisin de 2,0 à 4,5 s, porte qui s'ouvre de 0 à 1 s ; sous-titres retirés par `untext_still_cam.py … 0 25.2 290:690`). Bitume : @thesealcoatinguys 7507762806796651818
  (`245:1430`, sans texte de 17 à 168 s ; bout gris refermé de 117 à 121,5 s ; maison finie à 165,2 s ; visage du collègue à 108 s et numéro de maison à 41 et 50 s, à éviter). Réserve : 7515175343205076270 (vrai carré gris fermé à 68-70 s).
  Vrai 1080p TikTok : `yt-dlp -f "bv*[format_id^=bytevc1_1080p]"`. Personne à l'écran ne doit passer pour le méchant (pas de visage sur les phrases qui parlent du voisin).
  **Hook, nouvelle source (29 déc. 2026)** : le créateur juge l'image de @sbpressurewashing « vraiment très mauvaise » (caméra posée loin : le papy fait 23 % de la hauteur, même en 1080p). Ne plus l'utiliser pour le hook.
  Règle : une personne doit occuper **au moins la moitié de la hauteur**, visage lisible sur téléphone, sans texte incrusté. À la place : **@nathanslawnsandgardens** (Australie, vraie caméra, plans serrés, accord à demander).
  Vidéo 13, version 2 : 7716857835824565522 (n2 : artisan et papy seuls de 61,5 à 63,9 s et de 64,3 à 69 s ; papy seul à 157,3 s ; ensemble à 77,7 s ; billets en main à 138,1 s) et 7717978977373031698 (n1 : poignée de main à 21,1 s,
  papy seul à 23,3 s, bras tendu à 33,4 s ; texte incrusté avant 5 s). Garder hors cadre l'homme en tee-shirt blanc (créateur connu) : il passerait pour le voisin. Le papy (« Paul ») est un vrai monsieur connu pour une grosse cagnotte : toujours le gentil
  de l'histoire, « fiction » en description, accord écrit, et ne pas le réutiliser à chaque vidéo. Autres pistes : même compte 7683443736830856469 (papy en déambulateur) ; @sbmowing 7650419860450725133 (dame au portail) et 7650914079695015181 (dame âgée),
  proches mais avec gros sous-titres incrustés.
  Avis du créateur sur l'image du hook avec le papy : « vraiment parfait, la qualité est excellente ». La vidéo 13 (complot contre le voisin) est **déjà postée** (version 1) : ne plus reprendre cette histoire.
  Vidéo 14 (Cholet), même papy, nouvelle histoire : « Monsieur, y a 12000 euros cachés dans votre allée ! – Hein ? Mais c'est pas à moi, ça ! – Si ! Y a votre prénom dessus. » (5 s) ; total 61 s, 24 plans. Ressort : argent trouvé, tentation (l'artisan est à découvert),
  frère fâché depuis 30 ans, bande grise laissée pour la voiture puis refermée devant les deux frères, il refuse les 6000 € offerts ; fin : « ma femme me parle plus. J'ai été con, ou pas ? ». Conseil vrai : bien nettoyer les bords, sinon l'enduit colle à la terre et part en plaques.
  Voix : Nathan et David. Bitume : @thesealcoatinguys 7515175343205076270 (`245:1430`, sans texte de 4 à 104 s ; bande grise de 67 à 71 s ; seau versé à 35 s ; téléphone devant la maison finie à 99 s).
  Vidéo 15 (Albi), nouveaux personnages : un vieux couple. « Madame, votre mari me paye pour PAS refaire votre allée ! – Quoi ?! Robert ! – Mais… il devait rien dire ! » (5 s) ; total 61,4 s, 24 plans. Ressort : secret d'amour (le mari protège deux prénoms gravés
  dans le bitume il y a cinquante ans, elle avait oublié), carré gris gardé pour toujours, fin drôle : elle attrape les 450 € (« Ça, c'est pour mes fleurs ! »), sans question au public. Conseil vrai : l'enduit empêche l'eau de rentrer dans les fissures, trop tard il faut tout casser.
  Couple : @nathanslawnsandgardens 7683443736830856469 (plan fixe de 92,9 à 170,6 s, vrai 1080p, sans texte, le mari au milieu : geste vers le mari à 116 s, elle se tourne à 129 s, elle rit à 94 s, mains tendues de 120,6 à 124,5 s, main levée à 158 s ; couple qui marche de 10 à 46 s ;
  logo après 170 s). Gros plans : `330:1000` et `--cx .74` (elle), `400:1000` et `--cx .47` (lui). Voix : Nathan, Loulou, David. Alain écarté (trop aigu, 10 dB au-dessus des autres). Bitume : @thesealcoatinguys 7506268053219347755 (`245:1430`, sans texte de 21 à 192 s ; pavés à 102 s,
  triangle gris de 156 à 157,5 s, bout gris à 185 s, `330:1345` pour couper le numéro de maison).
  Vidéo 16 (Montluçon), nouvelle dame : « Madame, votre allée est finie ! – Mais… j'ai rien commandé, moi ! – Merde… je me suis trompé de maison. » (5 s) ; total 61,5 s, 28 plans. Ressort : comédie. 3800 € de travaux chez la mauvaise dame (78 ans, 900 € de retraite),
  elle avait tout vu par la fenêtre, son ancien élève est le patron (« Bonjour, maîtresse… ») ; fin drôle dite par elle (« trompez-vous aussi pour la toiture »), sans question. Conseils vrais : on ne doit rien pour des travaux jamais commandés (Code de la consommation, L121-12), les bords d'abord,
  jamais avant la pluie. Voix : Nathan, Loulou, Denis (le patron). Dame en tee-shirt rouge : @nathanslawnsandgardens 7719443029727268114 (garage de 164,7 à 176,9 s, elle seule vers 172,5 et 174,3 s ; salon de 84,4 à 94 s, de 114,9 à 116,5 s et de 139 à 140,5 s ; téléphone à 159 s ; texte incrusté
  avant 6 s ; un carton de télé traîne au salon : recadrer `480:1000`, `--cx .22`). Bitume : @thesealcoatinguys 7507062041815846187 (`245:1430`, texte avant 9,3 s et de 135 à 142,5 s ; numéro de maison à 9, 25, 107 et 109 s ; bout gris fermé de 130,2 à 131,2 s ; coulée à 146 s ; camion à 101 s).
  **Vidéo 10 (Béziers), la première à percer (stats du 30 déc. 2026, 2 jours après publication)** : 86,9 k vues, 31,3 s de visionnage moyen, 37,96 % jusqu'au bout, 3 940 likes, 8 commentaires, 17 partages, 223 enregistrements, 100 abonnés, 53,85 $.
  La vidéo 5 plafonnait à 28,4 % jusqu'au bout. Ce qui la distingue (hypothèses, une seule vidéo ne prouve rien) : cadeau refusé + argent volé + aveu du narrateur en 5 s ; le narrateur est un peu coupable et vient réparer ; un vieux monsieur méfiant qui change d'avis
  par petites étapes ; retournement vers 45 s ; dernière phrase dite par le monsieur, retour à la porte. Voix Kevin et David, porte de @sbpressurewashing filmée de loin.
  **Le créateur veut revenir à cette image** (« en mauvaise qualité, mais ça marche énormément ») : la règle « ne plus utiliser @sbpressurewashing » est levée pour la Niche 1. Garder cette recette, changer l'histoire.
  Vidéo 17 (Moulins) : « Votre allée, je vous la refais gratuitement. – Ah non ! On m'a déjà volé 9000 balles ! – Je sais. C'était mon père. » (5 s) ; total 60,8 s, 28 plans. Ressort : le carnet du père avec quatorze noms, le fils rembourse en travail,
  un quinzième nom (le sien), fin « Il en reste treize. Demain, je viens avec toi. » (suite possible). Conseil vrai : au porte-à-porte, aucun paiement avant sept jours (Code de la consommation, L221-10). Voix : Kevin, David.
  Porte : @sbpressurewashing 7491173547293871391 (vrai 1080p, 5,9 M ; texte coupé par `600:1100`, `--cx .53` ; plan serré de 9,8 à 13,4 s ; bras tendu à 19 s ; il tend un papier à 28,5 s ; porte qui s'ouvre de 0 à 2,5 s).
  Bitume : @thesealcoatinguys 7572576946765172023 (`245:1430`, texte avant 7 s ; numéro de maison vers 46, 50 et 68 s ; visages à 115, 140 et 176 s ; bout gris refermé de 160 à 162 s) et 7501503211711384874 (seau versé à 81 s, étalé à 109 s, ombre à 120 s, camion à 160 s ; texte avant 47 s).
  Vidéo 18 (Roanne), même recette : « Votre allée, je vous la refais gratuitement. – Toi, je t'ai viré y a quinze ans ! – Ouais. Et maintenant, le patron, c'est moi. » (5 s) ; total 61 s, 32 plans. Ressort : l'ancien apprenti vient prendre sa revanche,
  le patron l'avait viré exprès pour le sauver et avait payé son permis camion (2600 €) ; phrase dure du début (« T'es pas fait pour ça ») retournée dans la dernière (« t'étais fait pour ça »). Conseil vrai : partir du garage et descendre vers la rue. Voix : Kevin, David.
  Porte : @sbpressurewashing 7398023243287858462 (vrai 1080p, 3,2 M, très net ; `655:1060` coupe le texte ; geste vers le sol à 5 s, il pointe du doigt de 14,25 à 15,5 s ; jardin de 16,5 à 22,6 s, objet tendu à 18,5 s, poignée de main à 22,2 s ; devant la maison de 246,7 à 255 s, `700:1000`).
  Bitume : @thesealcoatinguys 7513764559555923243 (`250:1420`, une seule maison ; texte avant 5 s, de 63 à 65 s, à 127 s et de 143,5 à 146 s ; plaque lisible vers 110,5 s ; visage du collègue de 54 à 60 s ; bout gris refermé à 96 s ; coulée à 104 s ; maison finie à 149 s, logo à 153 s).
  En réserve : 7569375594245360951 (pelouses vertes, sans texte de 72 à 164 s).
  Vidéo 18, version 2 (le créateur sentait que la version 1 n'allait pas percer) : « Toi ?! Je t'ai viré pour vol ! – Je viens refaire votre allée. Gratuitement. – Et pourquoi ?! – Le voleur, je sais qui c'est. » (5 s) ; total 60,6 s, 33 plans. Défauts corrigés, à vérifier sur chaque script :
  le hook doit **laisser une question ouverte** (la v1 donnait sa propre chute), quelqu'un doit avoir **quelque chose à perdre** au milieu, et le secret se découvre **entre les deux personnages**, jamais expliqué par un tiers. Réponse vers 41 s (« Et celle de mon fils »),
  raison du silence vers 48 s, dernier mot « fils ». C'est le vieux monsieur qui parle en premier (à 14,35 s de la source, il pointe du doigt) : ne plus commencer par « Votre allée, je vous la refais gratuitement », déjà pris par les vidéos 10, 17 et 18.
  Autres portes repérées, même compte : 7381147633240313119 (11,9 M), 7475586235990379807 (5,8 M), 7411346532118596894, 7352017496708500782.
  **Natation (à l'étude, 30 déc. 2026)** : plan normal d'une nageuse adulte en maillot, même de dos, accepté ; pas de cadrage ni de pose centrés sur les fesses ou la poitrine, pas de doubles sens. Sources en 1080p (médiane sur 40 vidéos, accord à demander) :
  **@nathalyshanel** (coach, Panama ou région à vérifier : médiane 2,1 M, 13 M, 9,4 M, 9,3 M ; vraies scènes au bord du bassin, idéales pour le hook doublé, mais clips de 6 à 8 s et texte espagnol incrusté en haut ; des élèves dans l'eau, écarter tout mineur),
  **@celiayourswimcoach** (Française, ex-nageuse nationale : 2 M, médiane 22 k, vues de dessus, coches incrustées), **@confidentswimming** (homme, sous l'eau : 13,5 M / 11,4 M / 11,2 M, médiane 1,4 M sur 13 vidéos, texte incrusté),
  @natalieunderwater (apnée, 2,9 M), @leylahighdiver24 (plongeon 20 m, 11 M), @coachmarksantiago (26,9 M, survie). Hook proposé : 7716960191262100743 (la coach au bord, « j'suis trop vieux pour apprendre »).
  Le créateur a validé @nathalyshanel (7718420669012462866 et 7620606061942263061, « parfaites »). **Vidéo natation 1** : leçon traduite, pas d'histoire inventée ni de vie prêtée à la coach (vraie personne). « Si t'es mort au bout de 25 mètres, c'est pas ton cardio » ; souffler dans l'eau,
  puis flèche, rattrapé, poings fermés ; fin à envoyer au pote qui dit « moi, je coule ». 61,1 s, 39 plans, voix Agathe (remplacée par Mélanie), sous-titres Niche 2, voix seule. Compléments : 7625755803898760469 (bulles au bord de 16,5 à 18 s, palmes à 6,4 et 28 s), 7623909645907741972, 7648781481254374677.
  Textes espagnols en haut : recadrer `310:1610` (p), `375:1545` (e), `450:1470` (b après 14 s) ; en bas de b après 21 s : `0:1270`. Écarter les plans filmés en visant les fesses (e à 3,5, 5,5, 10 et 27 s ; b à 1,5 et 3,5 s). Détecter les coupes de la source (`select='gt(scene,0.18)'`) et démarrer chaque plan
  0,05 s après, sinon flash de l'image d'avant. Ralentis : `minterpolate` avant l'encodage.
  **Vidéo natation 2** (sécurité, 63 s, 42 plans, Agathe) : « Si tu tombes à l'eau, surtout, ne nage pas ! » ; faire la planche (dos, oreilles dans l'eau, bras écartés, une minute à une minute et demie), puis appeler ; pour un autre : ne pas sauter, 112, lancer ce qui flotte ;
  fin « tu sais faire la planche ? ». Chiffres vérifiés : 409 morts du 1er juin au 30 septembre 2025 (Santé publique France), ne pas savoir nager en cause dans environ 10 % des décès ; conseils RNLI « Float to Live ». Plans en plus (accord à demander) : @nathalyshanel 7654664793516821780 (dos, textes en haut
  avant 3 s et en bas : `150:1290` ou `0:1440`) et 7647231442178592020 (planche, sans texte après 25,3 s), @coachmarksantiago 7473059202022395153 (vraie planche en mer, sans texte après 11,7 s, flashs roses à 5, 17 et 35 s) et 7577700551467486481 (sans texte de 18,05 à 19,05 s),
  @confidentswimming 7627937255000198422 (silhouettes à 50 et 53,3 s). Une phrase courte mal articulée (« nage pas ») : refaire seulement cette phrase et la transcrire. Vérifier que le sous-titre ne couvre pas un visage qui flotte bas dans l'image.
  Découpe de la voix au seuil de -42 dB : elle mange les consonnes finales (« panique », « repars ») ; prolonger chaque fin tant que le son dépasse -56 dB, sans changer le calage.
  **Voix natation : Mélanie** (ElevenLabs `tLK6fPv15M0oKv4V3ACR`, « Captivative, Elegant and Calm », demandée par le créateur le 30 déc. 2026). Agathe abandonnée (« j'aime pas la voix »). Vitesse 1,06 à 1,07. Changer de voix sur un montage fini : `align.py`, puis déplacer chaque plan mot à mot
  (interpolation entre anciens et nouveaux débuts de mots), sans retoucher le choix des plans.
  **Banque natation** (scratchpad `bank_nat/`, 1080p vérifié, vues médianes sur 40 vidéos, accord à demander) : **@swimsy.co** (56 k, record 2,7 M, la nageuse sous l'eau de profil, coupée à la surface, idéale pour montrer battements et sur-place ; croix et petits textes anglais à recadrer), **@luludiet.s** (Française, 9 k, record 271 k,
  vrais conseils débutants, crawl filmé du bord), @amberofthesea (apnée, 21 k, 5,1 M), @swimbusya (nageuse russe, 61 k, 3,6 M, maillot et panneaux en russe, âge à confirmer), @sisa_solymosyova (danse sous l'eau, 86 k, 3,2 M), @kristimakush95 (danse sous l'eau, 9 k, 609 k), @coraliadives (rivières, 9 k),
  @instantswim (18 k, 1 M, textes incrustés). **@swimturtlespanama** (école de natation, Panama : médiane 2,9 M, records 32,8 M / 21,3 M / 15,4 M) : plusieurs monitrices paraissent très jeunes, **ne rien monter sans confirmation écrite qu'elles sont majeures**. Écartés : @hellokayci (cadrage sur les fesses), @theswimsplash et @swimivan (enfants),
  @isabellafrancomoncada et @swimming.with.skyla (720p). Instagram se lit seulement via Firecrawl (`scrapecreators`, 1 crédit par recherche). Douyin, Xiaohongshu, Kuaishou, Weibo et Youku demandent un compte ou un captcha ; Bilibili et iQIYI s'ouvrent, mais sans nageuse coach intéressante (meilleures coachs à moins de 100 abonnés).
  **Comptes natation prioritaires, choisis par le créateur le 30 déc. 2026** : @instantswim, @coraliadives, @swimbusya (accord à demander ; clips dans `bank_nat/`). Le maillot est la tenue normale de la nage : plans d'action ou de réaction, rien de vulgaire.
  **@instantswim** = marque de maillots de Londres (instantswimwear.com), facile à contacter ; vraies scènes à deux pour le hook doublé : 7657174207306009878 (il note ses nages puis lui serre la main), 7649651703439953174 (course en mer), et galères de nageuse : 7670498579932368150 (2,3 M), 7694956204220517654 (2,1 M, crawl vu de face),
  7667990670941949186 (ondulation sous l'eau), 7683111328231296279 (bonnet enlevé), 7699384218388057347 (crawl du bord). Texte anglais incrusté presque partout : recadrer ou `untext_still_cam.py` si le plan est fixe.
  **@coraliadives** (apnéiste professionnelle adulte) = hooks insolites sans texte : 7712642412253875486 (2,9 M, « bureau » dans une grotte), 7712285510194056479 (moto sous l'eau), 7723056837888593183 (scooter sous-marin), 7719670074600115487 (gouffre), 7714462258906058015 (« mine » inondée).
  **@swimbusya** : sa bio dit 18 ans, donc **uniquement ses vidéos de décembre 2026 et après**, jamais les anciennes, et confirmation écrite de sa majorité avec l'accord ; pas les plans avec d'autres nageuses (âge inconnu). Utiles : 7714429770607430933 et 7717036833007275285 (coulée sous l'eau), 7724097554199219477 (reflet, 2,4 M),
  7722497377558416661 (palmes), 7716611691399630101 (bande arrachée, grimace), 7717428661095353606 (3,6 M). Drapeau et mot « RUSSIA » sur certains maillots : les éviter.
  **Autres comptes natation, 2e recherche du 30 déc. 2026** (médiane sur 40 vidéos / record ; accord à demander ; clips dans `bank_nat/`). Hooks : **@elinamae** (Elina Mäkinen, Finlande, trentaine, 1,7 M d'abonnés, médiane 75 k, 5,3 M et 4,1 M : elle coupe la glace à la hache et plonge dedans, 7710230216915930390 sans texte,
  idéal avec les conseils « choc thermique »), **@emilyruffell** (apnée, elle « vole » dans une fosse, 11 k / 3,1 M), @camilajaberlara (apnéiste mexicaine, record national, 14 k / 6,4 M, connue : récit vrai seulement). Technique : **@swimwithpaulagonper** (coach à Perth, conseils pour débuter, sous l'eau, 31 k / 405 k, textes espagnols),
  @coachallisonswim (coach à Los Angeles, papillon et pull-buoy filmés du bord, 8 k / 710 k), @aleksandra.reznichenko (coach russe, 24 k / 408 k, exercices au sec ; même personne que l'Instagram @aleksandrarezn, à vérifier). Réactions : @nikagodun (née en 1997, championne russe, 18 k / 136 k). Décors : @celesstmar (3 k, 131 k abonnés), @angiealagua (7 k / 250 k).
  Écartés : @mianadadora (enfant), @drillswimmingcr et @mimi.freediver (720p), @annette.weum (540p), @vivianyunn (surtout beauté). Vietnam, Cambodge : surtout des hommes ou des enfants. YouTube : Coralia Dives (17,5 M en Short) et Celesst (3,1 M) sont les mêmes créatrices que sur TikTok ; Carla Underwater (95 M) non vérifiée. Dailymotion : télés seulement.
  **Compléments du 30 déc. 2026** : **@celesstmar** voulue par le créateur (Celesst Mar, chanteuse et apnéiste, 26 ans fin 2025 selon la presse philippine ; même nom et même adresse de contact sur Facebook) : 10 clips. Les plus beaux : 7717752724527287583 (descente dans une source, reflet, sans texte),
  7717181792167464223 (elle se peigne sous l'eau avec une fourchette, sans texte, drôle), 7716498398433611039 (grotte), 7718720512028855582 (scooter sous-marin) ; éviter la fin de 7719081690789924126 (plan de dos serré). @elinamae 7713662613497990422 (plongée d'une minute sous la glace, petits textes en bas).
  @camilajaberlara : 30 ans, majorité confirmée par la presse. Majorité **encore à confirmer par écrit** avant montage : @emilyruffell, @swimwithpaulagonper, @coachallisonswim, @aleksandra.reznichenko, @angiealagua, @__karinamoves.
  @mianadadora est le compte d'une enfant : **ne jamais l'ajouter**, le créateur a confirmé que c'était une erreur.
  **Mécanismes des reposts qui percent (étude du 30 déc. 2026, une soixantaine de dernières vidéos par compte)** : médiane / record : @tombcare 526 k / 2,7 M, @osteo_paris 98 k / 3,1 M, @romainquicoupe 75 k / 6,7 M, @craizyjob 40 k / 2,2 M, @sike_custom 7,7 k / 1,2 M,
  @leschroniquesdupinceau 6,2 k / 513 k, @deven_au_macdo 1,3 k / 510 k. Points communs des vidéos qui percent : 1) conflit moral ou aveu avec UNE personne précise en moins de 3 s ; 2) une question ouverte, répondue tard ; 3) une contrainte ou un compte à rebours ; 4) prénoms, ville, chiffres exacts ;
  5) un travail satisfaisant qui avance sans s'arrêter ; 6) sacrifice ou injustice dont on débat ; 7) pour la piscine (@jessetlina1), une astuce du quotidien qui contredit ce qu'on croit, dite avec aplomb (sans reprendre ses doubles sens ni ses cadrages). Même les bons comptes ont une médiane très loin de leur record : il faut du volume.
  **Vidéo 19 bitume (Cahors)**, `bitume_19.mp4`, 61 s, 33 plans : « Votre chien, y a six ans… c'était moi. – C'est toi qui l'as écrasé ?! – Oui. Et je me suis barré. » (4,8 s). Ressort : aveu, chien vivant sur trois pattes, une dame a payé 1900 € chez le véto (c'était la mère du narrateur), chute dite par le monsieur (« elle avait dit : une semaine ! »).
  Conseil vrai : boucher les fissures avant l'enduit. Voix : Kevin, David. Porte : @sbpressurewashing 7381147633240313119 (vrai 1080p ; `660:1060` et `660:1000`, de 2,35 à 23,3 s, main au visage à 18,3 s, tête baissée à 21,9 s ; le jardin commence à 23,9 s). Bitume : @thesealcoatinguys 7521908824693902647 (`245:1430`, aucun texte repéré ;
  billets de 0,45 à 1,5 s, traces de pas de 90 à 92 s et vers 103 s, garage fini de 113 à 114 s et de 136 à 138 s).
  **Vidéo natation 3**, `niche2_06.mp4`, 61 s, 37 plans, Mélanie : « Tes yeux rouges à la piscine, c'est pas le chlore. C'est la pisse. » Faits vérifiés : chloramines nées du chlore avec l'urine et la sueur, douche d'une minute, bonnet (CDC) ; environ 75 L d'urine dans une piscine de 830 000 L (université de l'Alberta, 2017) ; 19 % des adultes l'avouent (sondage) ;
  le colorant qui tache l'eau n'existe pas. La fin revient sur l'image du début (boucle). Ne jamais laisser croire que la personne filmée l'a fait. Image 0 : @instantswim 7670498579932368150 (elle se frotte les yeux de 7,3 à 8 s, `705:1215`) ; autres : 7668970653533637911 (`560:1360`), 7706476284443970838 (bonnet, `690:1230`, de 2,8 à 6 s),
  7667990670941949186 (`620:1300`, avant 3,4 s), 7694956204220517654 (eau vide, `1040:880`, avant 2,7 s).
  Une prise par voix a suffi (environ 1 600 crédits pour les deux vidéos). Crédit ElevenLabs presque vide jusqu'à la mi-janvier 2027.
  **Cadrage piscine (demande du créateur, 31 déc. 2026)** : garder les **images d'origine telles quelles**, plein cadre, sans zoom ni recadrage serré ; nageuse adulte en maillot, corps entier, de face, de profil ou de dos, c'est accepté. Prendre donc en priorité des clips sans texte incrusté (sinon retirer le texte ou changer de clip).
  Limite gardée par Claude : le plan du hook se choisit pour ce qui s'y passe (plongeon, départ, sortie de l'eau, réaction, exploit) et pour la phrase dite, pas pour montrer les fesses ou la poitrine ; écarter les plans filmés pour ça à la source, même sans zoom ajouté.
  Flèche rouge courbe du créateur : `out/banque/fleche_rouge.png` (hors git), à utiliser avec parcimonie.
- **Générateur style iPhone** (`tools/kit/`, page autonome) : mot 3D, personnage en costume avec la photo au choix, sous-titre, fond ; export MP4 et PNG.
  `python3 tools/kit/build.py SORTIE.html mp4-muxer.js`. La page construite et les kits restent hors git.
- **Plugins Premiere Pro** (`tools/premiere/`, le créateur monte lui-même sur Premiere) : panneaux CEP, transitions de la référence et effets dessinés en PNG
  (`draw.js`), posés sur la timeline par `host.jsx` (ES3, noms internes et non affichés, pour marcher en français). `python3 tools/premiere/build.py SORTIE`.
  Version 2 : sous-titres en un clic (`text.js` : transcription ElevenLabs avec la clé du créateur, correction par le script, 10 styles dont ceux des
  chaînes, « Poser » remplace les anciens), voix forte (`audio.js`), bandeau, voix depuis le script et **Montage auto** (relançable sans doublons).
  Version 3 : onglet **Plans** (rushes sélectionnés dans le panneau Projet, coupés sur les phrases de la voix, plein écran, miroir, sans leur son), blancs
  de la voix enlevés avec les mots recalés, **Fiches** (produit, chiffre or, classement à révéler, étiquette IA), cercle et flèche visés en cliquant sur
  l'image, styles de sous-titres du créateur, **Contrôle** (vérification avant export, SRT, « Tester mon Premiere » : demander ce résultat en cas de bug).
  Version 3.1 : les boutons agissent sur le clip sélectionné (ligne « Cible » dans le panneau), le panneau charge lui-même `host.jsx` s'il manque.
  Constaté dans le vrai Premiere (Windows) : le panneau s'ouvre, mais « EvalScript error » sur tout en v2/v3. Cause probable : `goto` comme nom de fonction, mot
  réservé pour Adobe, qui rejette alors tout le fichier. Toujours passer `node tools/premiere/check_es3.js host.jsx` (il faut acorn). Le reste n'est testé qu'avec un faux Premiere. Le zip reste hors git.
  Version 3.2 : onglets **Enchaînement** (`more.js`, l'effet des iPhone de la référence), **SFX** (écoute, volume, import) et **Assets** (flèches, rayons, icônes, import).
  Mesures de la référence (30 i/s) : l'objet s'ouvre depuis une tranche (largeur 6 % à 100 % en 5 images), le suivant s'ouvre par-dessus 8 images plus tard, l'ancien
  disparaît au bout de 3 images ; arrivée à 124 % puis pose en 0,8 s. Autres enchaînements : glitch en bandes (3 images de sortie, 4 d'entrée), chute depuis le haut.
  Banque privée de sons et d'images dans `out/banque/` (hors git), prise en compte par `build.py` ; sans elle, le panneau retombe sur les sons de base.
  Version 3.3 : onglet **Flou et pixels**, vrais effets de Premiere (Flou gaussien, Mosaïque) posés par QE et réglés par images clés (`SIP.fn.filter`, `Draw.VEIL`) :
  tout le clip, début, fin, caché puis révélé, coup rapide, passage. Un effet déjà présent est réglé, pas doublé ; un script ne peut pas le supprimer, seulement le mettre à zéro.
  Retour du créateur : en 3.3, impossible d'adapter la puissance du flou et des pixels (cause supposée : le curseur ne touchait pas un effet déjà posé). Version 3.4 : le curseur Force modifie l'effet
  déjà posé sans toucher à ses temps (`SIP.fn.power`), et onglet **Miroir** (sélection ou toute la vidéo ; deux retournements s'annulent pour remettre à l'endroit).
  Version 3.5 : le créateur est sur **Premiere 26 ou plus** (déduit de « Invalid parameter » dans son vrai Premiere, pas encore confirmé), où « Flou gaussien » et « Mosaïque » sont de nouveaux
  effets aux réglages différents ; les anciens s'appellent « (hérité) » / « (Legacy) » et ce sont eux qu'on pose (`SIP.FX`, `SIP.classic`). Le panneau s'ouvre et ses boutons répondent chez lui.
  « Tester mon Premiere » liste les effets et réglages du clip sélectionné. Faux Premiere 26 pour les tests : `v26()` dans `mock.js`.
  Version 3.6 : `gl.js` (WebGL 2) = 17 transitions et 10 effets « sur l'image » avec vrai flou de mouvement, posés **à cheval sur la coupe**, vidéo relue image par image (`film` dans `panel.js`,
  case « La vidéo continue de bouger »), durée réglable, son calé sur la coupe (6e valeur de `sfx.json` = instant le plus fort). Pas de stroboscope (épilepsie), pas d'éclats.
  Miroir refait : le cadrage suit (`SIP.across` : position, rotation, ancrage, images clés), toutes les pistes, un 2e clic remet à l'endroit, les transitions déjà posées suivent.
  SFX : le créateur trouvait les 8 sons extraits de la vidéo iPhone mauvais (mono, étouffés) : remplacés par 28 sons propres en stéréo (ElevenLabs + synthèse), rangés par usage, et « Créer un son » dans le panneau.
  Version 3.7 : onglet **Emojis** (`emoji.js`) = les 44 emojis Apple animés du pack « Émojis Animés » du créateur (ProRes 4444, 550 Mo) convertis en images WebP mises bout à bout
  (`out/banque/emojis.json` et `emojis/`, 56 Mo, hors git). Un seul (images clés modifiables), pluie, ou qui montent comme en live ; ajout de GIF, WebP et PNG animés. Pas de cœur, feu ni main dans ce pack.
- **Noms des niches (demande du créateur, 28 déc. 2026)** : « **Niche 1** » = bitume / goudron, sur le premier compte, avec les règles de la partie « Bitume / allées noires » (1 min 02 maximum, hook à la porte, son de caisse seul).
  « **Niche 2** » (nom provisoire donné par Claude) = deuxième compte, environ 10 000 abonnés, monétisable : **nettoyage offert chez des gens** (haute pression, jardins).
  **Depuis le 30 déc. 2026, la Niche 2 est la PISCINE / natation** (demande du créateur) : le format « nettoyage offert » ci-dessous n'est plus d'actualité, seuls ses réglages de sous-titres et la durée (1 min 06 maximum) restent valables.
- **Niche 2, format relevé sur la référence du créateur (paysagiste, 1 min 45)** : **1 min 06 maximum**, plus d'une minute. Dialogue doublé à la porte (**5 s maximum**, le créateur a trouvé 7,8 s « trop long »), puis récit sincère à la 1re personne, étapes du métier nommées (outil, ordre, raison), prix qu'un pro
  demanderait, émotion, avant / après à la fin. Un seul chantier. Sous-titres blancs en minuscules, 2 à 4 mots, en bas (`SUBS_UPPER = False`, `SUBS_SIZE = 60`, `SUBS_Y = 0.77`), **voix seule : aucun bruit de fond pendant le nettoyage** (demande du créateur), ni musique ni SFX.
  Ne pas reprendre la fin de la référence (« soutenez-moi pour aider une famille de plus ») : l'histoire est inventée, on ne demande donc jamais de soutien pour une fausse action de charité. Finir sur un conseil utile qu'on envoie à quelqu'un.
  Sources envoyées : **@sbpressurewashing** (« videoplayback (7) à (13) », YouTube en 360p). Prendre la même scène sur leur TikTok en `bytevc1_1080p` : (8) = 7249735066690063659, (9) = 7321556061767421226, (10) = 7305986850219412778.
  Textes anglais incrustés sur un plan fixe : `tools/clips/untext_still_cam.py` remet le vrai décor pris sur les autres images (pas de recadrage, image pleine définition ; lui donner toute la scène, 20 s et plus, sinon il invente les zones jamais visibles, puis contrôler le toit de près). Seulement pour des sous-titres, jamais pour effacer un logo ou un filigrane.
  Vidéo 1 (Jeanine, 81 ans, 7305986850219412778) : elle ne sort plus par peur de glisser ; conseils : buse en éventail à 30 cm, cloche rotative contre les rayures, rinçage du haut vers le bas ; chute = première cause de mort accidentelle après 65 ans (Santé publique France).
  Voix : Nathan (récit), **Loulou** (la dame, avis attendu). Clo abandonnée : « mauvaise, pas claire » (souffle dans la voix, fond à -38 dB contre -72 dB pour Loulou). Voix de dame : couper vers 300 Hz, relever vers 2,8 kHz, et contrôler le bruit de fond avant de choisir.
  Vidéo 2 (Martine, 64 ans, Draguignan) : « Madame, vous risquez 3000 euros d'amende ! – Quoi ?! Mais je les ai pas, moi ! – Je sais. Donnez-moi juste la journée. » (5 s) ; total 65,5 s, 30 plans. Ressort : le vieux voisin avoue que c'est lui qui a prévenu la mairie,
  parce qu'elle n'ouvrait plus à personne depuis la mort de sa mère ; l'allée retrouvée sous les ronces avait été posée par la mère ; fin : « s'il y en a un dans votre rue, allez sonner ». Conseils vrais : débroussailler 50 m autour de la maison à moins de 200 m d'une forêt
  (zones à risque, service-public F33298), haut avant bas, jamais le jet à fond sur du bois. Voix : Nathan, Loulou, David (le voisin, jamais montré). Sources (@nathanslawnsandgardens, vrai 1080p sans texte, accord à demander) :
  7655203316552568085 (dame et artisan, feuille en main de 0 à 14 s, câlin à 15 s et à 145 s, logo après 151 s) et 7697012721593699585 (un seul jardin : portail et allée en briques de 0 à 40,7 s, allée au jet de 68 à 87 s, terrasse de 98 à 107,9 s, avant / après du portail de 126,3 à 129,5 s, puis logo).
  Vidéo 3 (Gérard, 72 ans) : « Monsieur, y a une Mercedes, sous vos ronces ! – Impossible. Ma femme l'a vendue ! – Ben… elle vous a menti. » (5 s) ; total 64,4 s, 30 plans. Ressort : objet impossible trouvé dans le jardin, sa femme disparue avait vendu ses bijoux pour lui garder la voiture (lettre dans la boîte à gants,
  lue par Loulou) ; fin : « appelez vos parents, demandez-leur ce qu'ils ont vendu pour vous ». Conseils vrais : ne jamais tirer des ronces sur une carrosserie, couper au pied puis soulever ; rincer avant de frotter ; après six ans, batterie, huile et essence avant de démarrer. Voix : Nathan, David, Loulou.
  Sources (@nathanslawnsandgardens) : 7659676877249957141 (la Mercedes : texte avant 4 s, bandes noires de 72,6 à 85 s à couper avec `60:1800`, plaque lisible de 50 à 70 s et à 90 s : éviter ou recadrer) et 7709816374884846855 (le monsieur sur son perron, net et lumineux de 148,4 à 173 s ; hook `330:1200`, `--cx .52` ;
  lui seul `340:1000`, `--cx .64`). Écarté par choix : 7689336372108217621 (hommes sans logement).
- **Nouvelle niche pour la Niche 2, à l'étude (30 déc. 2026)** : le créateur a montré @jessetlina1 (piscine, 55,2 M et 24,4 M ; hook = corps d'une femme en maillot, doubles sens). Refusé : hook sur le corps de vraies femmes et doubles sens
  prêtés à leur voix. Proposé à la place, avec l'exploit comme hook et des adultes seulement (vues relevées, accord à demander) : **bûcheronne** @treebeing (3,9 M, 1080p, sans texte, médiane 67 k) et @urlocallumberjill (1,6 M, 1080p, sans texte) ;
  parkour @ellabuciostunt (20 M), @lilouruel (Française, 1,9 M, texte incrusté) ; plongeon de falaise @mollycarlson (4,1 M), @rhiannaniffland (7,7 M) ; escalade @janja_garnbret (3,8 M), @jessiegraffpwr (7,1 M). Athlètes connues : récit vrai à la 3e personne, jamais d'histoire inventée.
  Suite (même jour) : le créateur accepte sans sous-entendus sexuels, avec des sports où le legging est la tenue normale. Hook = l'exploit ou la réaction, corps entier dans le cadre, adultes seulement. Comptes vérifiés sur leurs 40 dernières vidéos :
  **@calisthenics.bypaulina** (la meilleure piste : 7,1 M / 5 M / 4,4 M, médiane 226 k, 1080p, équilibres à la salle et vraies rencontres avec des inconnus, idéales pour le hook doublé ; texte incrusté à recadrer ou à retirer), @moniquejacklyn (3,4 M), @jasi_svilenovaa (758 k) ;
  trampoline en salle @amandazeitlerr (6,3 M, médiane 68 k, 1080p, 61 s sans texte) ; contorsion et tir à l'arc avec les pieds @sofiedossi (9,8 M, médiane 701 k, connue) ; parkour @ellabuciostunt (20 M, pas de 1080p sur cette vidéo) ; tissu aérien @circusclara (562 k), @tamiaseme (478 k).
  Écartés : @aerial.elaina (18 ans, vidéos plus anciennes sans doute mineure), @oumi_janta (roller, mais ses grosses vues sont des pubs).
  Niche préférée du créateur : le **trampoline en salle**. Comptes jamais choisis selon la nudité ou la tenue. Sources vérifiées (accord à demander) : **@amandazeitlerr** (7711514347851336973 : 6,3 M ; 7594484587552640270 : 5,3 M, 1 min 48 ; 7694825139711659278 : 1 M ;
  toutes en 1080p) et son 2e compte **@amandaazeitlerr** (médiane 39 k), @reggina_kj_fitness (Grèce, 7343734168070802720 : 6,9 M, 1080p, mais médiane 1 k), @blissfittrampoline (Afrique du Sud, 100 k, médiane 3 k), @ijumpinstead (56 k). YouTube : Earth & Owl (364 k), Naomi Joy Fitness (60 k).
- Scripts parfums : ton oral et simple, comme un pote qui parle. Pas une vanne par phrase, pas de listes d'ingrédients trop longues, pas de tournures écrites.
