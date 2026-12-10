# Les essais de peinture par-dessus la maquette (10 décembre 2026)

But : vérifier que Nano Banana 3 (sur Higgsfield) peut peindre une vue de la maquette en blocs **sans déplacer les formes**.
La vue : depuis le belvédère (arrêt `b1`), vers le temple. Elle se refait avec
`python3 ../maquette3d/render_vue.py b1 178 1024 24 <dossier>` (une vue normale, pas à 360°).

## L'image de référence de Romain
`reference-style-romain.jpg` — une de ses images Higgsfield du 27 novembre (`hf_20261127_171728_4ff70657-4f1c-4f7f-9af9-978398db1ce6`).
« C'est exactement ce genre d'esthétique que je veux. » **À donner à chaque fois comme deuxième image.**

## Essai 1 — REFUSÉ pour le style (0,5 crédit)
- Entrée : `essai1-maquette-en-blocs.png` seule. Résultat : `essai1-peint-vieille-pierre-REFUSE.png`.
- Les formes sont restées en place. Mais le style (vieille pierre, lanternes, poussière, arbres bleus et violets peints tels quels) :
  Romain, « des vieux bâtiments horribles, tout en pierre, pas du tout sexy ».

## Essai 2 — la ville éclairée (0,5 crédit) ; avis de Romain pas encore connu
- Entrées : 1) `essai2-maquette-en-blocs.png` (la maquette avec les piliers de la voûte et les cristaux géants, le sol en vert pâle = jardins) ;
  2) `reference-style-romain.jpg`. Résultat : `essai2-peint-ville-eclairee.png` ; `essai2-superposition.png` = la maquette et le résultat l'un sur l'autre.
- Réglages : modèle `nano_banana_3`, résolution `1k`, format `16:9`, `thinking_level` : `high`, les deux images en `image_references`
  (la maquette en premier). Il rend 1344 × 756 pour une entrée de 1024 × 576 : à recaler.
- Le texte donné (en anglais, tel quel) :

```text
Two input images. IMAGE 1 is a simple 3D blockout: it fixes the camera, the layout and every main volume. IMAGE 2 is the STYLE REFERENCE: take from it the architecture, the materials, the richness, the lighting and the rendering quality, but NOT its layout.

Task: render image 1 as a finished picture in exactly the style of image 2.

KEEP FROM IMAGE 1 (do not move, remove or resize): every building volume and its height, the colonnaded temple on its hill in the distance at the centre, the stepped slope leading up to it, the canal with small waterfalls at the bottom, the tree positions, the colossal round pillars that rise to the cavern ceiling, the crystal clusters hanging from the ceiling, the tall chimney with a glowing top in the right foreground, the big tree at the right edge.

COLOUR CODE OF IMAGE 1 (codes only, never paint them literally): beige boxes = buildings. Pale green stepped ground = terraced gardens. Dark green balls = trees. Turquoise, violet and amber spikes = giant luminous crystals. Pale grey giant columns = marble pillars holding up the cavern vault. Blue = water.

STYLE (from image 2): the dream city, extremely luxurious, splendid, marvellous, breathtaking. Everything brand new, pristine and perfectly clean: gleaming white marble, white stone, gold leaf and gilded ornaments, colonnades everywhere, arches, carved cornices, pediments, balustrades on every roof terrace, golden doors, elegant domes and statues as ornament on the existing volumes. The giant pillars are richly carved white marble with gilded bands. The giant crystals glow from inside in turquoise, violet and amber and light the whole cavern; smaller crystal lanterns line every stair and terrace. Small warm glows everywhere, beautiful lighting effects, soft bloom, light shafts in a faint mist. Stylised high-end 3D render like a game cinematic, smooth polished surfaces, soft global illumination, rich detail.

DENSITY: extremely dense, not one empty surface anywhere. The stepped slopes are NOT bare rock: they are terraced garden beds, tier upon tier held by low white marble walls, overflowing with flowers, flowering shrubs, climbing plants, vegetable beds and fruit trees. Every roof, ledge, stair landing and patch of ground is filled with flower beds, potted orange trees, fountains, statues, crystal lanterns and market awnings. The trees are real lush trees in full leaf and bloom, with fruit and blossoms, never coloured balls.

Setting: a vast cavern, rock ceiling far above, no sky, no sun. The city is fully lit and alive with light. No people, no text, no ruins, no dust, no damage.
```

- Ce qu'on voit : le marbre, les dorures, les colonnades, les cristaux, les jardins en terrasses ; les bâtiments, le temple, les piliers
  et le canal sont à la place de la maquette. Il a ajouté de lui-même des dômes et des bâtiments au loin, et un petit pont en bas.

## Essai 3 — pas encore peint : la maquette densifiée
- `essai3-maquette-dense-en-blocs.png` (1344 × 756) et `essai3-maquette-dense-profondeur.png` : la même vue, sur la maquette densifiée
  (escaliers, lanternes, dômes, colonnades, balustrades, massifs). À peindre avec la référence quand Romain le demandera (0,5 crédit).
- Le texte à donner devra changer : le code des couleurs est plus riche (voir `../LISEZ-MOI.md`), et il faut **interdire d'ajouter un bâtiment,
  un dôme ou un pont** : tout est déjà dans la maquette ; il n'invente que les fleurs et les petits détails.

## Essai 4 — pas encore peint : le temple refait comme dans les combats, la colline remplie (10 décembre, 17 h 20)
- `essai4-belvedere-vers-le-temple-blocs.png` (1344 × 756) et `…-profondeur.png` : la vue à peindre. La caméra a bougé (Romain : « tourne un peu la
  caméra ») : elle est contre la balustrade du belvédère, à droite de l'escalier. Elle se refait avec
  `python3 ../maquette3d/render_vue.py b1 180 1344 24 <dossier> depth x=364 y=78.5 focale=30 plonge=4 nom=Belvedere_vers_le_temple`.
  Tourner simplement vers la gauche depuis l'ancien point donnait pire (un gros arbre et la balustrade plein cadre).
- `essai4-colline-du-temple-zoom-blocs.jpg` : un zoom (focale 70) sur la colline du temple, pour voir qu'elle est remplie.
- `essai4-temple-vu-comme-le-combat-blocs.jpg` et `temple-combat-et-maquette.jpg` : le temple vu comme dans les combats, et les deux côte à côte.
- **Le texte à donner devra dire en plus** (demandes de Romain du 10 décembre) :
  1. **des arbres tous différents** : « tu lui demanderas de faire des arbres différents, avec différentes couleurs, différentes formes, pour que ça
     soit joli » (essences, couleurs de feuillage et de fleurs, formes : ronds, en pointe, pleureurs, palmiers, fruitiers…) — **sans changer la place
     ni la taille des arbres**, sinon deux vues voisines ne colleront plus ;
  2. **rien de nu** : tout ce qui est vert foncé et qui monte = des petits jardins creusés dans la pente, en espalier, tenus par des murets de marbre ;
     jamais de roche ni de grand mur vide ;
  3. **le temple** : donner en troisième image `jeu/maquettes/combat-barde/images/temple.jpg` (« the temple at the top must be exactly this temple ») ;
  4. **interdit d'ajouter** un bâtiment, un dôme ou un pont : tout est dans la maquette.

## Essai 5 — PRÊT, PAS PEINT : le temple des combats vu dehors, dans la ville (10 décembre, 17 h 50)
- **Pourquoi** : Romain hésite entre la cour des combats dehors (comme dans la maquette) et une cour à l'intérieur du temple. À la voix, 17 h 40 :
  « fais voir ce que ça donne. Ça se trouve, ça rend bien avec le fait que ce soit à l'extérieur. »
- `essai5-temple-dehors-blocs.png` (1344 × 756) : la vue, du nord du parvis, un peu en hauteur, comme l'image du combat. Elle se refait avec
  `python3 ../maquette3d/render_vue.py y1 180 1344 20 <dossier> x=345 y=476 dz=13.5 plonge=22 focale=20 nom=Temple_dehors`.
  `essai5-temple-dehors-combat-et-maquette.jpg` : l'image du combat et cette vue côte à côte (envoyée à Romain).
- `essai5-texte-a-donner.txt` : le texte à donner à Nano Banana 3, avec **trois images dans cet ordre** : la vue en blocs, `reference-style-romain.jpg`,
  `jeu/maquettes/combat-barde/images/temple.jpg`. Il contient les demandes de Romain : le temple exact du combat, les arbres tous différents (sans
  changer leur place ni leur taille), rien de nu, interdit d'ajouter un bâtiment.
- **D'autres vues en blocs, demandées par Romain à 17 h 45** (« une autre vue… un peu plus large, à la limite d'un point de vue du belvédère ») :
  `essai5-belvedere-large-blocs.jpg` (du belvédère, à hauteur d'homme, focale 17 : `render_vue.py b1 180 1344 16 <dossier> x=364 y=78.5 plonge=2 focale=17`),
  `essai5-belvedere-large-de-plus-haut-blocs.jpg` (9 m au-dessus du belvédère : `… b1 181 1344 16 <dossier> x=360 y=70 dz=9 plonge=9 focale=20` ;
  ce n'est pas un endroit où l'on peut se tenir, mais on y voit toute la vallée et la colline du temple),
  `essai5-temple-de-trois-quarts-blocs.jpg` et `essai5-temple-du-parvis-blocs.jpg` (le temple vu d'en haut de côté, et du parvis à hauteur d'homme).
- `peindre_google.py` : envoie tout ça à Google avec la clé de Romain (lue dans un fichier à part, jamais dans le dépôt). Le script marche (essayé à
  18 h 32 pour une carte des distances, voir plus bas). **La peinture de cette vue, elle, n'est pas lancée** : le garde-fou automatique de la conversation
  refuse un appel payant sans un « oui » clair de Romain pour cet essai-là. Coût attendu : un peu plus de 4 centimes en 1K.

## Nano Banana 3 chez Google, en direct (10 décembre, 17 h 05) — RIEN DÉPENSÉ
- Romain a créé une clé chez Google AI Studio (projet « Brumeval », 5 € payés d'avance, recharge automatique décochée) et l'a collée dans la
  conversation. **La clé n'est écrite nulle part dans ce dépôt (il est public), ni dans le projet Claude : ne jamais l'y mettre.** Une nouvelle
  conversation devra la lui redemander.
- Vérifié (gratuit) : depuis une conversation dans le nuage on joint `https://generativelanguage.googleapis.com` ; la clé marche ; le modèle
  s'appelle `gemini-nano-banana-3` (« Nano Banana 3 », méthode `generateContent`). **Pas encore essayé** : une image, son prix, le détourage en calques.
- À quoi ça doit servir (Romain) : détourer les objets d'une image peinte pour une fausse 3D propre (l'essai avec la profondeur de la maquette
  « fait dégueulasse », les objets ne sont pas bien détourés), et continuer les essais sans attendre les crédits Higgsfield de janvier.

## La fausse 3D par calques, avec les masques de Romain (10 décembre, 17 h 30 → 17 h 45) — EN LIGNE, HORS DU JEU : https://claude.ai/artifact/WbrwG2dAmXez2uBBXJpddc
**État : la version à sept calques est REFUSÉE par Romain (« c'est affreux »). En ligne à la même adresse depuis 17 h 40 : une version à DEUX PLANS, pas encore vue par lui.**
- **Pourquoi le refus** (Romain, à la voix) : « t'as les cristaux qui bougent alors qu'ils sont pas censés bouger », « t'as la colline qui bouge ». Chaque masque
  bouge d'un bloc, comme un carton plat : des cristaux accrochés à la voûte glissent par rapport à elle, un sol qui s'éloigne glisse comme un panneau.
  Avis de Claude, dit à Romain : sur une ville aussi dense, où tout se touche, le décalage de côté ne marche pas ; garder le fait de tourner sur soi-même
  (une vue à 360° n'a ni trou ni glissement) et donner de la vie autrement (torche, eau qui coule, cristaux qui scintillent, vidéos de passage).
  Romain a quand même voulu essayer de boucher le trou derrière le premier plan.
- **La version à deux plans** (`fausse-3d-calques/index.html`, `fond.jpg`, `devant.webp` ; se refait avec
  `cd fausse-3d-calques/origine && python3 faire_deux_plans.py ../../essai2-peint-ville-eclairee.png masques/5-devant.jpg 8-derriere-le-premier-plan.jpg ..`) :
  le fond = l'image que Romain a fait retoucher chez Google (17 h 36, `origine/8-derriere-le-premier-plan.jpg` : l'image entière + le masque du premier
  plan, « repeins uniquement la zone blanche ») ; devant = **seulement le grand bâtiment de droite et sa tour**, découpés dans la peinture d'origine.
  Tout le reste est dans le fond : voûte, cristaux, piliers, temple, colline ne bougent plus l'un par rapport à l'autre, et il n'y a plus de bande floue.
- **Ce que vaut la retouche, mesuré** : à droite, Google a bien enlevé le bâtiment et peint le décor derrière (89 % de la zone est neuve). **À gauche, il n'a
  rien enlevé** (75 % des points sont restés pareils) : la terrasse de gauche reste donc dans le fond. Et il a retouché **14 % du reste de l'image**, qu'il ne
  devait pas toucher (les marbres clairs surtout) : sa retouche n'est pas « au pixel près ».
- **Ce que ça coûte chez Google** (Romain, sur sa page) : 4,48 € restants sur 5 € après douze images en 1K, soit **un peu plus de 4 centimes l'image**.
- **Pratique, dans Google AI Studio** : « Playground », cliquer sur le nom du modèle, catégorie « Image », « Nano Banana 3 » ; réglages : 1K, fond « opaque »
  pour des masques, les deux recherches sur Internet coupées ; **« Save prompt », sinon la discussion disparaît dès qu'on quitte la page.**
  Demander des **masques noir et blanc** (un par objet, nommés un par un), pas des calques : en calques, il repeint (l'arbre feuillu devenu arbre mort,
  la tour sans sa lanterne, des doublons, des trous en rectangles).

**La version à sept calques (17 h 30), gardée pour mémoire :**
- **D'où ça vient** : après l'essai avec la profondeur de la maquette (plus bas ; Romain : « ça fait dégueulasse… les objets sont pas bien détourés »),
  Romain a demandé lui-même à Nano Banana, chez Google, de découper l'essai 2. Il a envoyé (17 h 18) quatre images découpées sur fond gris et une grotte
  vide, puis (17 h 24) **sept masques noir et blanc** : la voûte, l'arbre, les cristaux, les piliers, le premier plan (avec en gris clair les feuillages
  tout devant), la ville du milieu, le temple. Tout est dans `fausse-3d-calques/origine/`.
- **Ce que ça vaut, mesuré** : les masques tombent **pile sur les bords de la peinture** (aucun décalage à corriger) ; 84 % des points sont dans un seul
  masque, 10 % dans deux (le plus proche gagne), 6 % dans aucun (des arbres et l'eau du milieu, la ville au loin : rangés par leur place dans l'image).
- **La page d'alors** : sept calques qui glissent (voûte 0,2 ; temple et ville au loin 0,55 ; piliers 1 ; cristaux du plafond 1,3 ; milieu 1,6 ;
  devant 2,6 ; feuillages tout devant 3 — en % de la largeur). La couleur vient toujours de la peinture d'origine : posés sans bouger, les calques
  redonnent la peinture. Le bouton « Découpage » montre quel morceau est dans quel calque. Les petits cristaux posés dans la ville et les flammes
  des balustrades suivent ce qui les porte ; l'arbre de droite suit la terrasse où il pousse.
- **Se refait avec** `cd fausse-3d-calques/origine && python3 faire_calques2.py . <dossier>` (Python, numpy, scipy, Pillow) ; la page à sept calques elle-même
  n'est plus dans le dépôt (version 1 de l'artefact, et le commit `0ae7bb0`).
- **Ce qui reste visible** : quand un objet proche glisse, la bande qu'il découvre est **un flou prolongé** (personne n'a peint ce qu'il y a derrière),
  surtout le long du bord gauche du grand bâtiment de droite. Seuls les pieds des piliers sont de la vraie peinture (Google les avait complétés).
  **Pour faire propre** : demander à Google, pour chaque calque, la même image **sans ce qui est devant** (le décor continué derrière).
- La grotte vide (`origine/1-grotte.jpg`) ne sert pas : elle ne ressemble pas à la voûte de la peinture ; le fond est la peinture elle-même.

## Essai 6 — pas peint : le haut de la colline agrandi et corrigé (10 décembre, 18 h 20)
- `essai6-temple-agrandi-comme-le-combat-blocs.png` (1344 × 756, la vue à peindre : `render_vue.py y1 180 1344 18 <dossier> x=345 y=452 dz=14 plonge=22 focale=20`),
  `essai6-temple-agrandi-combat-et-maquette.jpg` (à côté de l'image du combat, envoyée à Romain), `essai6-temple-agrandi-de-trois-quarts-blocs.jpg`,
  `essai6-belvedere-large-de-plus-haut-blocs.jpg` (9 m au-dessus du belvédère : la colline du temple est devenue une acropole aux murs en jardins).
- Les images des essais 4 et 5 montrent l'ancien haut de colline (parvis de 20 m × 11 m, sans les bâtiments de côté).
- Le texte `essai5-texte-a-donner.txt` reste bon pour cette vue, à compléter : les deux pavillons tournés à 45°, les deux grands escaliers, les deux rotondes.

## Les deux CÔTÉS du temple refaits d'après l'image des combats (10 décembre, 20 h 30)
- **Demandé par Romain** (20 h 06) : « maintenant, il faut refaire aussi les côtés, comme sur l'image. Le côté gauche et le côté droit, il faut
  le refaire avec les bons temples, les bons bâtiments. » Avant, à la voix : « tes modélisations Blender, elles sont un peu foufou », « il y a des
  escaliers dans tous les sens » ; il a ouvert le fichier Blender lui-même pour placer des caméras.
- **Méthode** : chaque bâtiment est repéré sur l'image des combats (son pied, sa largeur, son sommet), puis reporté sur le sol de la maquette avec
  la caméra calée (un point au sol de l'image → un point du plan). **⚠ Une première passe était fausse** : j'avais lu des positions sur un agrandissement
  sans les ramener à la taille de l'image ; refait à partir de l'image entière.
- **À droite de l'image (ouest du plan)** : la terrasse ouest va de y = 518 à 648 ; **l'escalier monte du parvis vers l'ouest** (261–285 × 545–571),
  en face de celui de l'est, au lieu de longer le mur ; le **grand temple tourné** tout près, au bout nord de la terrasse (266, 531) ; la **rotonde
  haute et fine** au bord ouest (259, 611), trois niveaux ; un **petit kiosque à dôme** devant elle (274, 598).
- **À gauche de l'image (est du plan)** : la terrasse est va jusqu'à y = 705 ; le **pavillon à colonnes tourné** plus petit (433, 606) ; la **haute
  maison à fenêtres** derrière lui (432–446 × 630–644, 8 m) ; la **rotonde** à côté du temple (420, 662), deux étages ; des **arcades** en haut du
  grand escalier (446–462 × 556–584).
- **Arrêts déplacés** (dans `plan/plan.html`) : `s1` (265, 606) → (276, 624) et `s5` (430, 668) → (448, 676), pour ne pas tomber dans une rotonde.
  Le plan compte maintenant 129 terrains (les zones réservées du temple ont grandi).
- **Vérifié** : la vue par la caméra de l'image des combats, à côté de l'image (`calage-combat-cote-a-cote.jpg`). Les bâtiments sont maintenant aux
  bons endroits et à peu près aux bonnes tailles. **Ce qui manque encore** : ce sont des blocs simples (pas les arches, les balcons, les
  balustrades de l'image) ; le palais à grandes arches derrière le pavillon de droite ; les jardinières et les cristaux le long des bords du
  parvis ne sont pas placés comme sur l'image ; le dallage ; la largeur du parvis. **Le dessin du temple dans le plan en 2D n'est toujours pas
  refait.** Avis de Romain pas encore connu.
- **Pas fait, proposé à la voix sans réponse** : faire le ménage dans les escaliers de toute la ville (moins d'escaliers, larges, droits, dans l'axe).

## ⭐ La maquette RETOUCHÉE d'après l'image des combats : parvis de 25 m, temple reculé (10 décembre, 20 h)
- **Le « go » de Romain** (19 h 42) : « oui, vas-y, avance » (à la question : avancer le parvis de 10 m pour qu'il colle à l'image).
- **Fait autrement que dit, pour le même résultat** : avancer le parvis de 10 m vers le nord l'aurait fait mordre sur le **Grand marché**, qui est
  juste au pied (un mur de 19 m au-dessus de la place). À la place, **le temple recule de 10 m vers le sud** : le bord nord du parvis, le marché,
  la Voie sacrée et les arrêts `m4`, `k`, `s3` ne bougent pas. Le sol existe bien au-delà du bord du plan (jusqu'à y = 940).
- **Dans `maquette3d/build.py`** : parvis 285–405 × 507–651 (24 m × 25 m jusqu'au pied de l'escalier, qui passe de y = 580,6 à 630,6) ; socle
  651–726 ; **la façade est en retrait de 5,8 m sur le socle** (colonnes à y = 680 : une vraie terrasse devant la porte, comme sur l'image) ;
  **colonnes de 6,1 m** (au lieu de 7,4), porte, entablement et fronton abaissés d'autant ; les deux **pylônes à lanterne** à 8,5 m de l'axe et
  à 3,5 m du bord nord ; plus de jardinières le long du bord nord (nu sur l'image) ; les deux cristaux (Elyra, Raban) remis dans le temple ;
  les terrasses qui flanquent le temple, le pavillon aux trois arches, l'édicule, le palais et l'aile est reculent de 10 m avec lui ; les
  grandes terrasses de côté (ouest et est), leurs escaliers, leurs pavillons à 45° et leurs rotondes **ne bougent pas** (mesurés sur l'image :
  l'escalier et le pavillon de gauche tombaient déjà au bon endroit).
- **Dans `plan/plan.html`** : la zone réservée du temple va jusqu'à y = 726 ; l'arrêt `y2` passe de (345, 622) à (345, 668), sur la terrasse
  devant la porte. **⚠ Le DESSIN du temple dans le plan n'est pas refait** (il montre encore l'ancien emplacement) : à faire.
- **La caméra de l'image des combats est dans le fichier Blender** (« Camera de l image des combats »). Pour refaire la vue :
  `render_vue.py y1 180 1344 16 <dossier> x=345 y=416.8 dz=10.59 plonge=15.6 focale=28.8 nom=calage` (y = 416,8 depuis que le temple a reculé).
- **La superposition après retouche** : `calage-combat_traits.jpg`, `calage-combat_traits-zoom-temple.jpg`, `calage-combat-cote-a-cote.jpg`
  (l'image des combats éclaircie à côté des blocs), `calage-combat-blocs.jpg`. Le parvis, l'escalier, le temple, les pylônes et les deux
  escaliers de côté tombent maintenant à peu près au bon endroit.
- **Ce qui ne colle pas encore** : les deux rotondes (sur l'image, celle de gauche est plus loin et plus haut : environ 50 à 60 m de la caméra,
  sur un sol à +8 m) ; la largeur du parvis (24 m dans la maquette, plutôt 25,3 m sur l'image) ; le dallage en damier (pas dessiné) ; les
  bâtiments du fond. **Fichier Blender envoyé à Romain à 20 h 05 (il l'a demandé) ; son avis n'est pas connu.**
- **Corrigé au passage** : les arrêts `s1` et `s4` donnaient une vue noire parce qu'un petit golem d'Elyra était posé pile dessus ; les petits
  golems sont déplacés (jamais sur un arrêt), celui de derrière le temple aussi.

## ⭐ La caméra de Blender CALÉE sur l'image des combats (10 décembre, 19 h 45) — la retouche de la maquette : section ci-dessus
- **Demandé par Romain** (19 h 09, à la voix) : « à partir de l'image du combat, tu n'arrives pas à distinguer les formes et à les mettre sur
  Blender ? » ; à la proposition de placer la caméra de Blender au même endroit que son image, de la poser sur les blocs et d'ajuster jusqu'à ce
  que tout se superpose : **« ouais, je veux bien »**. Sa raison : **« sinon on va devoir refaire la scène de combat, et on a tellement travaillé
  dessus »** → on ne touche pas au décor des combats (`jeu/maquettes/combat-barde/images/temple.jpg`) : c'est la maquette qui s'adapte.
- **La caméra de cette image, mesurée dessus** (pas à l'œil) : les lignes du dallage fuient vers un point à 10 % du haut de l'image (68 traits
  d'accord sur 86) ; les verticales penchent de 6 à 8° sur les côtés (les pylônes) : l'image est donc prise en plongée. D'où : **objectif de
  28,8 mm** (sur 36 mm), **plongée de 15,6°**. L'escalier a bien 17 marches (3 m de haut, comme dans la maquette) : ça donne l'échelle. La caméra
  est **12,2 m au-dessus du parvis, dans l'axe du temple, 42,8 m au nord du pied de l'escalier** (elle flotte au-dessus du bas de la colline).
  Dans la maquette : `maquette3d/render_vue.py y1 180 1344 14 <dossier> x=345 y=366.6 dz=10.59 plonge=15.6 focale=28.8 nom=calage`.
  (La vue de l'essai 6, faite à l'œil, était trop large et trop plongeante : 20 mm et 22°.)
- **La superposition** : `superpose.py <image> <vue en blocs> <sortie>` → `calage-combat_traits.jpg` (les contours de l'image des combats en
  rouge sur les blocs), `calage-combat_traits-zoom-temple.jpg`, `calage-combat_moitie.jpg` ; la vue en blocs : `calage-combat-blocs.jpg`.
- **Ce qui se superpose déjà** : l'escalier du temple (marche pour marche), la porte, les colonnes, le pavillon à trois arches à droite, le petit
  édicule à gauche. La caméra est donc la bonne.
- **Ce qui ne se superpose PAS** (mesuré sur l'image, à refaire dans `plan/plan.html` et `maquette3d/build.py`) :
  1. **Le parvis** : sur l'image, un carré d'environ **24,5 m de large sur 25 m de profondeur** ; dans la maquette 24 m × 15 m. Il faut l'avancer
     de 10 m vers le nord (son bord nord passerait de y = 507 à y ≈ 457 du plan) : la colline devient plus raide de ce côté, l'arrêt `m4` et le
     haut de la Voie sacrée bougent. **C'est le gros morceau.**
  2. **Le fronton du temple** est trop haut dans la maquette (son sommet monte environ un tiers trop haut) ; les colonnes, elles, sont bonnes.
  3. **Les deux pylônes à lanterne** : sur l'image à 8,5 m de l'axe de chaque côté, à 3,5 m du bord nord du parvis.
  4. Les bâtiments de côté (terrasses, escaliers, rotondes, pavillons à 45°) : à recaler ensuite de la même façon.
- **À savoir** : sur l'image, le temple n'est pas tout à fait dans l'axe du dallage (1,6 % de la largeur vers la droite) : négligé.
- **Une idée à garder** : puisque la caméra est connue, la vue du temple de la visite pourrait être l'image des combats elle-même (éclairée).

## Deux corrections sur les pages de relief (10 décembre, 19 h 40) — en ligne sur les deux pages
- **Romain, 19 h 26** (sur les deux vues) : « sur le côté gauche, on est très bien, ça fait très joli ; sur le fond, c'est très joli ; mais
  tout ce qui est en premier plan, il faut vraiment arriver à faire ces découpages-là, sinon ça marche pas » ; **« tous les éléments qui sont
  rectilignes, droits, on peut pas se permettre de les déformer »** ; « il y a des petits traits blancs sur les murs ».
- **Les petits traits blancs : trouvés, enlevés.** Cause : sur le bord à moitié transparent d'une découpe, la toile de dessin elle-même devenait
  un peu transparente, et un liseré clair apparaissait le long de chaque découpe, même au repos. Corrigé dans les deux pages (`alpha:false` et
  `blendFuncSeparate`). Vérifié ici : murs propres, au repos et aux deux bouts du mouvement.
- **Dans l'outil** (`relief_decoupe.py`) : un saut de profondeur n'est gardé comme bord que si la peinture montre aussi un contour à cet endroit
  (`CONTOUR`, 90) : plus de coupure au milieu d'un mur uni ; au repos, l'image est exactement la peinture (le fond n'est inventé que là où
  l'objet proche le couvre entièrement).
- **Les poteaux qui « dansent »** (Romain, 19 h 44 : « sur le relief, ça fait toujours danser les poteaux ») : deux causes corrigées dans
  `relief_decoupe.py` (19 h 50) : un objet fin restait à moitié transparent (on le voyait en double) et il prenait la profondeur de ce qui est
  derrière lui. Maintenant l'objet proche est toujours plein et garde sa profondeur sur toute sa largeur. Vérifié ici, relief à 70 : le grand
  lampadaire de la vue 2 reste droit. **Pas encore confirmé par Romain.**
- **PAS ENCORE RÉGLÉ : les grands éléments droits du premier plan** (murets, poteaux, plus de 151 points de large) peuvent encore se tordre un
  peu : leur profondeur n'est pas un plan. Piste : découper la profondeur en faces planes (un mur = un plan), alors une ligne droite reste droite.
- **Le rond jaune de l'essai 7** : Romain, 19 h 27 – 19 h 37 : **« quand tu cliques dans un endroit, il faut que tu arrives à cet endroit-là »** ;
  à 56 % (la place exacte de l'arrêt, au milieu des marches) « ça fait trop près » ; il le veut « juste un petit peu plus haut sur l'escalier,
  juste au-dessus », pas sur l'escalier du fond → mis à 44 % (le haut de la première volée). **À retenir pour la suite : un arrêt doit tomber
  sur un endroit qu'on reconnaît (un palier, une place, une porte), pas au milieu d'un escalier**, et la peinture doit montrer cet endroit.
  Sur le passage d'une vue à l'autre (la vue grossit vers le rond) : « ouais, c'est ça, l'image se déforme un petit peu comme si on avançait ».
- **Nano Banana change-t-il le reste de l'image ?** Romain : « quand on lui sélectionne une zone, il retravaille uniquement la zone… zéro pixel
  de retouché ». Mesuré sur nos deux images : dans celle demandée par un texte (sans sélection), hors des zones repeintes, l'écart moyen est de
  2,5 niveaux sur 255 et 0,5 % des points changent de plus de 10 niveaux : rien de visible, et aucun décalage. Dans celle que Romain avait fait
  retoucher : 8,5 niveaux en moyenne, 30 % des points à plus de 10. Pas vérifié : le mode « sélection » de l'appli de Google (pas accessible par la clé).

## Essai 7 — DEUX VUES QUI S'ENCHAÎNENT, comme dans Riven (10 décembre, 19 h 20) — EN LIGNE, HORS DU JEU : https://claude.ai/artifact/U3qsH7QETtruznTmbyE6V7
- **Demandé par Romain** (19 h 05, à la voix) : « en parallèle, est-ce que tu peux lancer une autre vue ? » ; « une vue où on voit un chemin » ;
  **« comme dans Riven, à chaque fois qu'on avance, on voit le chemin, on voit là où on va cliquer »** ; « un enchaînement de 2 vues », « juste
  pour tester quand on clique, l'avancée ».
- **Les deux vues** : un escalier entre trois arrêts du plan qui se suivent, `b4` → `v` → `e` (18,7 m puis 18,6 m). Vue 1 : de `b4`, on regarde
  vers `v` ; vue 2 : de `v`, on regarde vers `e`. Choisies sur des aperçus rapides de 15 trajets (beaucoup sont bouchés par un mur ou une
  terrasse ; `s1` et `s4` donnaient une image noire : un petit golem était posé pile sur l'arrêt, corrigé à 20 h).
- **Comment** : `maquette3d/render_enchainement.py <largeur> <échantillons> <dossier> A:B [A:B ...]` place la caméra à l'arrêt A, à hauteur d'yeux,
  tournée vers l'arrêt B, rend l'image en blocs et écrit une ligne `POINT` : où tombe l'arrêt B dans l'image (ici x 50 %, y 56 %). **C'est là
  que la page posait le rond jaune** (remonté à 44 % à la demande de Romain, voir plus haut) : l'endroit se calcule dans la maquette. 4 s par aperçu (640, 5 échantillons), 1 min par vue
  en 1344 (18 échantillons).
- **Peintes par Nano Banana 3 chez Google** (deux images en 1K, environ 9 centimes sur la clé de Romain) : `essai7-texte-vue1.txt` (la vue en
  blocs + l'image de référence de Romain + l'essai 2 pour l'allure de la ville) et `essai7-texte-vue2.txt` (les mêmes + **la vue 1 peinte**, pour
  que l'escalier, les lanternes et les murs soient les mêmes). Le texte demande un escalier bien visible et **vide** (« le chemin du visiteur »).
  Résultats : `essai7-enchainement-vue1-peint.jpg`, `…vue2-peint.jpg` (les blocs : `…-blocs.jpg`).
- **Ce que ça donne** : les deux vues sont belles, l'escalier et les lanternes sont bien les mêmes de l'une à l'autre. **⚠ Défaut : dans la vue 2,
  tout le tiers gauche est une COPIE de la vue 1** (le jardin en terrasses, l'oranger, le pilastre du bas) au lieu de suivre la maquette : Google
  a recopié l'image donnée en modèle. C'est le point dur prévu (« deux vues voisines qui collent ») : pas réglé. Pistes : ne donner la vue
  précédente qu'en petit ou recadrée, ou donner à sa place une planche des éléments (lanterne, balustrade, marches).
- **La page** (`enchainement/index.html`, avec `vue1/` et `vue2/` fabriqués par `fausse-3d/relief_decoupe.py`) : on touche le rond jaune (il bat)
  → la vue quittée grossit vers le rond et s'efface, la suivante arrive ; bouton jaune « ← Retour » ; chaque vue bouge en relief quand on glisse
  et revient au centre quand on lâche. Essayée ici dans un navigateur (aller, retour, largeur de téléphone) : ça marche. **Pas essayée sur iPhone
  ni tablette. Avis de Romain pas encore connu.** Par endroits, de petits traits clairs au bord d'une découpe (balustrade de droite).
- **⚠ LA SUITE DU MÊME SOIR (19 h 40 → 20 h) : la vue 2 refaite, et ce que Romain en dit.**
  - Romain sur la première version : **« c'est pas joli, et quand on appuie sur le bouton jaune, on se retrouve dans un endroit, on est perdu,
    parce que sur le côté gauche c'est exactement le même décor »** ; **« quand tu cliques sur le bouton jaune, ça veut dire que tu veux aller à
    cet endroit-là précisément »** ; « ce que j'aimerais bien, c'est pouvoir faire un Google Maps [Street View], mais version ville souterraine ».
    Il donne son accord pour repeindre la vue 2 (« ça, tu as mon accord ») : « faire comme si on allait au niveau du rond jaune », « tu la fais
    pas avancer de beaucoup ».
  - **Fait** : `render_enchainement.py … b4:v@0.5,0.44:e` : on se place à l'endroit qu'on VOIT sous le rond jaune (un rayon lancé dans la
    maquette : c'est à 9,6 m, en haut de la première volée) et on regarde vers `e`. Repeinte chez Google (une image, environ 4 centimes) avec,
    comme modèle, seulement un détail de la vue 1 (`essai7-vue1-ce-qui-est-devant.jpg` : ce qui est devant, pas le premier plan) : le côté
    gauche n'est plus recopié. L'ancienne : `essai7-enchainement-vue2-peint-premier-jet-cote-gauche-recopie.jpg`.
  - **Romain sur la nouvelle (19 h 51)** : « ton rond est juste en haut du premier escalier, et après il y a une sorte de deuxième escalier un
    peu plus loin. Donc quand on clique sur le rond, **il faut qu'on voie encore des escaliers devant nous. Il faut que ce soit l'exacte
    continuité** » ; « le bâtiment à gauche n'est plus dans le bon axe » ; « il y a des escaliers qui redescendent, c'est bizarre » ;
    **« fais-moi la même chose avec tes vues en 3D de Blender, pour voir si c'est Blender qui foire »** → bouton « Blocs » ajouté à la page.
  - **Ce qu'on a trouvé** : (1) **la maquette a une bosse à cet endroit** : le chemin monte de 3,35 m à 5,67 m, redescend à 4,41 m (l'arrêt `v`),
    puis remonte : les marches qui redescendent viennent de là, et l'arrêt `v` était caché derrière la bosse (d'où le premier rond mal placé).
    **À corriger dans la maquette : entre deux arrêts, un chemin ne doit pas monter puis redescendre.** (2) Dans la vue 1, Google a peint un
    escalier qui continue de monter tout droit et qui n'existe pas dans la maquette. (3) Le bâtiment de gauche : les blocs n'en montrent qu'un
    coin, Google l'a réinventé autrement.
  - **Piste pour l'« exacte continuité », PAS ESSAYÉE** : ne plus faire repeindre la vue suivante à partir des blocs, mais **déplacer la
    peinture de la vue 1 elle-même** jusqu'au nouveau point de vue (avec sa profondeur), puis demander à Google de ne peindre que les trous.
  - **Dépensé par Claude sur la clé Google ce jour : 5 images, environ 21 centimes.**
- **Dit par Romain à la voix le même soir, à garder** : « 360, je pense que c'est trop. Ce serait plus avoir un 180 » ; dans Riven, « si tu
  cliques sur le côté, tu tournes la tête, mais c'est le chargement d'une autre image » ; « modéliser tout ça en 3D, c'est impossible, on est
  d'accord ? ». Proposé à la voix, **pas tranché** : trois images par arrêt (gauche, face, droite) et un bouton retour, soit 132 images.
  Sa question : peut-on faire le relief sur toutes les images, vite ? Oui : 15 secondes par image, sans rien payer, à la chaîne ; le décor net
  derrière les objets (ci-dessous) coûte en plus une image chez Google par vue.

## Du vrai décor NET derrière les objets, et le retour au centre (10 décembre, 19 h 12) — EN LIGNE, même adresse que le relief : https://claude.ai/artifact/D1AziMQ5ZpKL366L1DsMZz
- **Demandé par Romain** (à la voix) : « quand on décale, on voit l'arrière de l'image flou. Pourquoi c'est flou ? T'as pas pu faire un truc
  net ? » ; à la proposition de faire peindre ce qui est caché (une image chez Google) : **« vas-y, tente pour voir ce que ça donne »**.
- **Fait** : une image demandée à Nano Banana 3 (1K, environ 4 centimes) : la même peinture **sans les cristaux pendus, sans le phare, sans le
  grand arbre** (`fausse-3d/texte-fond-sans-objets.txt` → `fausse-3d/fond-repeint-sans-cristaux-phare-arbre.jpg`). Très bon : le reste de l'image
  n'a presque pas bougé, la façade continue derrière le phare, la voûte derrière les cristaux. Pour le bâtiment de droite, on reprend l'image
  que Romain avait fait retoucher lui-même (`fausse-3d-calques/origine/8-derriere-le-premier-plan.jpg`).
- **Comment l'outil s'en sert** : `relief_decoupe.py <image> <dossier> --fonds <image sans objets 1> <image sans objets 2> ...`. Pour chaque point
  caché, il prend l'image repeinte seulement si l'objet y a vraiment été enlevé (l'image a changé, et sa profondeur, recalculée, est celle du
  lointain attendu) ; sinon il garde le flou. Ici **58 % de la zone cachée est en vrai décor net** ; le reste (bâtiments de gauche, piliers,
  petites maisons du milieu) est encore en flou. Une seule image repeinte ne peut pas tout enlever : ce qui est derrière le phare n'est pas ce
  qui est derrière le bâtiment qui porte le phare.
- **Le mouvement** : Romain, 18 h 56 – 19 h : « sur l'iPhone, quand on se déplace, il revient automatiquement » → **dès qu'on lâche, la vue
  revient toute seule au centre** (l'image exacte). **« Le petit mouvement automatique, pour l'instant, on le fait pas. Ça peut donner la nausée »**
  → le balancement tout seul est retiré de la page.
- **Vérifié ici** (navigateur, relief à fond) : derrière les cristaux et le phare, plus de brouillard flou. **Pas vu par Romain.**
- **Dépensé par Claude sur la clé Google de Romain le 10 décembre : 4 images en 1K** (18 h 32 la carte des distances ; 19 h 07 le fond sans
  objets ; 19 h 13 et 19 h 14 les deux vues de l'essai 7), environ 17 centimes, chaque fois après son oui ou sa demande. Son solde n'a pas été relu.

## Le relief « découpé » : les objets proches bougent d'un bloc (10 décembre, 19 h 05) — EN LIGNE, HORS DU JEU : https://claude.ai/artifact/D1AziMQ5ZpKL366L1DsMZz
- **Les avis de Romain sur la version de 18 h 45** (à la voix) : d'abord **« là, c'est merveilleux »**, puis, en comparant avec son iPhone et en
  poussant le relief à fond : **« sur iPhone, les bâtiments sont découpés, vraiment découpés, ils sont pas déformés quand on bouge de droite à
  gauche »** ; **« quand on met la profondeur à fond et qu'on se déplace, le cristal se déforme, c'est affreux »** ; **« le cristal orange [en haut
  à gauche], la pointe se déforme vraiment »**. Il précise que l'iPhone n'invente rien derrière les objets : « il fait une sorte de flou un peu
  moche ». Couper net autour des objets avec du flou derrière : **« je pense que c'est une bonne triche »**, « vas-y, essaye » (18 h 49).
- **Les deux causes trouvées** (captures avant/après, relief à fond) : (1) au bord d'un objet, la surface restait d'un seul tenant et s'étirait vers
  le fond ; (2) à l'intérieur d'un objet transparent (les cristaux), la profondeur calculée a des taches fausses : la pointe ondulait.
- **Ce que fait la nouvelle page** (`fausse-3d/index.html`), trois dessins sur la même grille de 384 × 216 cases : le **fond** (le lointain,
  prolongé en flou sous les objets proches) ; l'**image**, sauf une bande de 9 points autour du bord de chaque objet proche ; les **bords** : dans
  cette bande, l'objet proche découpé au point près (`decoupe.png`), poussé avec la profondeur de l'objet. Le bord ne s'étire donc plus.
- **Ce que fait l'outil** `fausse-3d/relief_decoupe.py <image> <dossier>` (Python : numpy, scipy, Pillow, scikit-image, opencv avec ses
  « contrib », onnxruntime et le modèle Depth Anything V2 « small ») : des bords nets seulement aux vrais sauts de profondeur ; les trous à
  l'intérieur d'un objet bouchés ; la profondeur lissée à l'intérieur des objets sans traverser les bords ; **chaque objet qui dépasse de ce qui
  l'entoure (cristal, tour, pilier, petite maison : moins de 151 points de large) devient une plaque rigide** (un plan) ; la découpe recalée sur
  les contours de la peinture. Réglages en tête du fichier : `SAUT` (0,06 : à partir de quel saut on découpe), `BORD` (9), `GROS` (151).
  Il écrit quatre fichiers, **environ 740 Ko par vue** : `ville.jpg`, `fond.jpg`, `decoupe.png`, `noeuds.png` (les trois profondeurs aux coins
  de la grille : rouge = image, vert = bords découpés, bleu = fond). 6 secondes par image une fois la profondeur calculée.
- **Vérifié ici** (navigateur, relief à fond, aux deux bouts du mouvement ; captures avant/après comparées) : le gros cristal du milieu, le
  cristal orange et la tour gardent leur forme ; relief à zéro, l'image est celle d'origine. **Pas vérifié** : sur iPhone, sur tablette (vitesse
  sur une vieille tablette), sur une autre vue. **L'avis de Romain sur cette version n'est pas encore connu.**
- **Les défauts connus** : derrière les objets qui se décalent, un flou (30 % de l'image a un fond inventé, pour tenir le relief à fond) ; la
  découpe a la précision du calcul de profondeur : sur les choses fines (feuillages), un liseré peut rester ; là où trois profondeurs se touchent,
  un petit étirement demeure ; un objet « plaque » est plat (une pente, pas de vrai volume).
- **Dit à la voix, pas décidé** : faire bouger la vue en penchant la tablette, comme l'iPhone (capteur de mouvement), avec le doigt en secours ;
  à essayer sur la tablette que Romain va emprunter. La technique vue par Romain (un homme filme chez lui, un outil refait la pièce en 3D)
  demande des centaines de vues du même lieu qui s'accordent : pas possible avec des peintures faites une par une.
- Rangement : `relief_couches-ancien.py` = l'outil de 18 h 45 ; ses fichiers `profondeur.png` et `profondeur-fond.png` ne servent plus (retirés).

## Le relief refait en « surface » avec un fond derrière (10 décembre, 18 h 45) — REMPLACÉ À 19 h 05 (ci-dessus), même adresse
- **Pourquoi** : Romain, sur l'essai de 18 h 05 : **« les cristaux en haut… ils se buggent de partout. Le phare qui est devant… il fait des trucs
  bizarres »**. Cause : la page décalait chaque point de l'image à part ; au bord d'un objet fin ou proche, les points se mélangeaient.
- **Ce qui change** (`fausse-3d/index.html`) : l'image est maintenant une **surface en relief** (une grille de 384 × 216 cases, chaque coin poussé
  selon sa profondeur) : un objet reste entier et glisse d'un bloc. Là où la surface se déchire (le bord d'un objet proche devant du lointain), le
  morceau étiré n'est pas dessiné ; on voit à la place une **deuxième image, le fond**, dessinée derrière : les couleurs du lointain prolongées sous
  l'objet. Réglages dans la page : `COUPE` (à partir de quel saut de profondeur on coupe, 0,10), `PIVOT` (ce qui ne bouge pas, 0,42), curseur à 40.
- **Les quatre fichiers d'une vue** se fabriquaient avec `fausse-3d/relief_couches-ancien.py <image> <dossier>` (Python, numpy, scipy, Pillow, onnxruntime
  et le modèle Depth Anything V2 « small » : voir ci-dessous) : `ville.jpg`, `profondeur.png`, `fond.jpg`, `profondeur-fond.png` (environ 950 Ko
  en tout). Le fond n'est inventé que là où la profondeur saute vraiment (15,5 % de l'image ici) : le reste est l'image d'origine.
- **Vérifié ici** (navigateur, aux deux bouts du mouvement) : les bords de la tour restent droits, les flammes des balustrades ne se dédoublent
  plus, les cristaux restent entiers. **Pas vu par Romain. Ça ne vaudra pas l'iPhone** : derrière les objets, le fond est un prolongement flou,
  pas un vrai décor ; ça tient pour un petit mouvement, pas pour tourner autour.
- **⚠ SHARP d'Apple : NON pour le jeu.** Romain avait dit « vas-y, essaye » (18 h 38). La licence du modèle (`LICENSE_MODEL` du dépôt
  `apple/ml-sharp`) le réserve à la recherche : pas d'usage commercial, pas dans un produit. **Pas lancé, à ne pas utiliser pour un jeu vendu.**
  Même chose pour Depth Anything V2 « base » et « large ». Seul le « small » est libre.
- La carte de Google n'est plus sur la page : `fausse-3d/profondeur-google-essai-abandonne.png` (gardée pour mémoire).

## Le relief avec la profondeur calculée sur la peinture elle-même (10 décembre, 18 h 05) — REMPLACÉ À 18 h 45 (ci-dessus), même adresse
- **Demandé par Romain** (18 h 01 : « oui, vas-y, lance un essai en relief »), après la mise en relief réussie de son iPhone.
- **Comment** : `fausse-3d/profondeur.py <image> <sortie.png>` calcule la profondeur à partir de l'image peinte, avec le modèle Depth Anything V2
  « small » (99 Mo, téléchargé depuis Hugging Face `onnx-community/depth-anything-v2-small`, moteur `onnxruntime` ; **licence Apache 2.0 pour le
  « small » ; les modèles « base » et « large » sont réservés à un usage non commercial : ne pas s'en servir pour un jeu vendu**). 9 secondes par image.
  La page `fausse-3d/` est la même qu'au premier essai (chaque point glisse selon sa profondeur), avec cette nouvelle carte, un mouvement plus petit
  et le point fixe à mi-distance. `fausse-3d/profondeur-de-la-maquette-ancien.png` = la carte du premier essai, jugé « dégueulasse ».
- **Ce que ça pèse** : l'image (380 Ko) + la carte (160 Ko), contre 31,5 Mo pour le fichier de SHARP (ci-dessous).
- **Vérifié ici** : aux deux bouts du mouvement, rien ne se déchire à l'œil. **Romain, lui, a vu les cristaux et la tour (« le phare ») se déformer** : refait à 18 h 45.
- **La même chose avec une carte demandée à Nano Banana 3 chez Google** (18 h 32 ; Romain avait dit oui à la voix ; **une image en 1K, la seule dépense
  de Claude sur sa clé**, lancée avec `peindre_google.py` qui marche donc : réponse en 17 s). Le texte : `fausse-3d/texte-carte-des-distances.txt` ; le
  résultat brut : `fausse-3d/profondeur-google-brute.jpg`. Ce n'est pas une vraie carte des distances : il rend la scène comme une sculpture de plâtre,
  avec les fenêtres, les feuilles et les moulures dessinées dedans. Les contours sont très précis, mais en relief ça donne des défauts que l'outil
  libre n'a pas (les flammes des balustrades se dédoublent, le bord de la tour ondule). **La carte de l'outil libre est meilleure, et gratuite.**
  (Le bouton « Carte : outil libre / Google » de la page a été retiré à 18 h 45.)

## La mise en relief de l'iPhone marche sur l'image du belvédère (Romain, 10 décembre, 17 h 45) — UNE PISTE, RIEN DE FAIT
- Romain a mis l'essai 2 dans l'appli Photos de son iPhone et a touché le bouton qui met une photo en relief : **« ça marche super bien »,
  « ça fait super joli »**. Donc une image aussi dense peut être mise en relief proprement : le défaut venait de nos méthodes (cartons découpés,
  points décalés), pas de l'image.
- **À chercher** : un outil qui fait la même chose et donne un fichier que le jeu peut afficher, aussi sur les tablettes Android. Dit à la voix, **à
  vérifier** : Apple a publié un modèle de recherche, SHARP, qui fabrique une petite scène en 3D à partir d'une seule photo ; un site d'essai gratuit
  a été donné à Romain (https://anemoias.me/sharp/landing). À vérifier avant tout : le poids du fichier sur une vieille tablette, et la licence
  (modèle de recherche : peut-on s'en servir dans un jeu vendu ? **Réponse, lue à 18 h 40 : non**, voir plus haut).
- **Essayé par Romain à 17 h 52** (sa capture) : le site rend un fichier `sharp-model.ply` de **31,5 Mo** pour cette seule vue ; avec un angle de 26°,
  de grandes zones noires à points apparaissent derrière la tour : comme partout, rien n'existe derrière les objets. Conseillé : 5 ou 6° d'angle.

## L'essai de fausse 3D (aucun crédit)
- `fausse-3d/` : la page « Belvédère en relief » (en ligne, hors du jeu : https://claude.ai/artifact/D1AziMQ5ZpKL366L1DsMZz).
  `ville.jpg` = l'essai 2 ; `profondeur.png` = la carte de profondeur **sortie de la maquette Blender** (un peu floutée) ; un petit programme
  WebGL décale chaque point selon sa profondeur quand on glisse le doigt. Chaque vue de la maquette aura sa carte de profondeur, gratuitement.

## Ce qu'il reste à essayer (Romain a 1,8 crédit jusqu'en janvier ; 0,5 crédit par essai en 1K)
1. **Deux vues voisines** du même endroit : la même maison a-t-elle la même tête ? (1 crédit.) C'est le point qui peut casser la méthode.
2. Une vue à 360° (peut-être à peindre par morceaux).
3. La **version éteinte** : la même ville, intacte et propre, mais sombre (Romain : « elle est nickel… c'est juste qu'elle est éteinte »).
   Idée : la tirer de la version éclairée par retouche, pour que les deux collent.
