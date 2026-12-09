# La phase 2 du Pisteur (enquête 10, chantier 6 du § 18.11) — 6 décembre

**9 déc., 13 h 30 — les bruits de pas du Pisteur** : les mêmes que dans son combat de la phase 1 (`combat-pisteur-3d/src/pas.js`,
`combat-pisteur-3d/sons/pas-1…4.mp3`, voir son LISEZ-MOI) ; `construire.py` les ajoute à `jeu.js` et recopie les sons dans `site/sons/`.
⚠ `site/combat3d.js` n'a pas été reconstruit (remis de git après `construire.py`) : même mise en garde que pour la phase 1.


**8 déc., 13 h — TOUJOURS LE MÊME COMBAT (Bible § 18.43)** : la partition commune (`essai-3d/src/partition.js` v2) n'a plus de date du jour : la
nappe, la danse, les symboles et le code sont toujours les mêmes ; chez ceux de devant, toutes les attaques sont écrites (voir le README de
l'essai). Ici, `src/phase2.js` : le poste du mortier d'une escouade et chaque orbe (couleur, place, attente de la suivante) viennent d'une graine
fixe (`PART.alea`) ; l'arrivée des escouades l'était déjà (toutes les 30 s, de plus en plus dures, portes et routes à tour de rôle). Les réactions
des golems (le moteur du combat du Pisteur) restent au hasard : elles répondent à ce que fait le joueur.

Demande de Romain (6 décembre, 14 h 12 – 14 h 17, à la voix) : « la phase 2 du Pisteur pour l'enquête 10 » ;
« une grande salle qui n'est pas la même que la phase 1 » ; « au milieu, Elyra et Raban, Raban dans le cristal et Elyra en train de
soigner le cristal pour qu'il tienne le coup » ; « en haut de la salle, Grosbec de dos, avec son aura de feu : le Pisteur ne peut pas
aller le taper » ; « sur un des côtés, la console où l'on tape le code ; à chaque erreur, ça fait apparaître une nouvelle vague, donc il
ne faut pas faire d'erreur » ; « les vagues d'ennemis arrivent au fur et à mesure, de plus en plus compliquées » ; **la salle :
« un temple un peu blanc, très luxueux »**, **provisoire** (« dès que je rajoute des crédits à Higgsfield, on la fera par Higgsfield »).
Tout le reste vient de la Bible : § 18.4 (« le jeu du Pisteur »), § 18.14 (point 11), § 18.24.

**En ligne, page à part, hors du jeu : https://claude.ai/artifact/AWFxFMk7sDBrSiY3Ehipfy** (version 8, `1796734486-83e7`, 8 décembre, vers 14 h : les abris en triangle, la lave image par image, les gardes qui se battent dans les abris ; version 7, `1796731730-15a7`, 8 décembre, 13 h 08 : toujours le même combat, partition v2, Bible § 18.43 ; version 6, `1796727863-2172`, 8 décembre, 12 h 10 : la bataille dehors, les abris bordés ; version 5, `1796726360-ee87`, 8 décembre, 11 h 45 : la vague, la vidéo telle quelle ; version 4, `1796724518-7a09`, 8 décembre,
vers 10 h 50 : reliée aux trois de devant, la rivière de lave, Grosbec abîmé — voir « Les quatre phases 2 reliées » ; version 3, `1796579187-d6c4`, 6 décembre,
vers 19 h 05 : la nappe de feu, les lumières, la danse, la console, les gardes à l'abri — les retours de Romain de 17 h 56 ; version 2,
`1796574059-639d`, 17 h 20 : la salle peinte par Higgsfield ; version 1, `1796567550-5e68`, 15 h 32 : le temple de Blender). Les modèles (Pisteur, golems, armure) y sont recopiés côté serveur depuis la page du combat du Pisteur en 3D et celle de l'essai.

## Les fichiers

- `salle/temple.py` : **la seule description du temple** (où sont les murs, les portes, les colonnes, le cristal, Elyra, la console,
  les lanternes, la niche…), en pas, avec la caméra de la salle de la phase 1 (la même vue, la même taille de Pisteur).
- `salle/modele.py` : construit ce temple dans **Blender** (module `bpy`) et le rend : `python3 modele.py apercu|essai|moitie|final`
  (final : 4384 × 1872, 40 passes, environ 18 minutes sur 2 cœurs) → `salle/rendu/temple-<mode>.exr` (couleur + profondeur) et `.png`.
  Variable `EXPO` : l'exposition (−0,2 pour le final).
- `salle/generer.py` : à partir du rendu, fabrique ce que le moteur lit, dans `salle/site/` : `fond.jpg` (la peinture), `prof.png`
  (la profondeur, pour que le Pisteur passe derrière les colonnes), `sol.png` (où l'on marche, ce qui se saute), `anim.png` (les
  flammes des braseros), `portes.png`, `salle.json` (caméra, lumières, lueurs), `monde.json` + `champs.png` (les règles 2D : obstacles,
  portes, chemins des golems, rondes, postes du mortier). Une vérification : `salle/rendu/apercu-cases.jpg`.
- `src/phase2.js` : **les règles de la phase 2** (ajoutées aux règles du combat du Pisteur de la phase 1, qui ne changent pas).
  En tête, `P2P` : tous les chiffres, chacun marqué (R) Romain ou (C) Claude.
- `src/rendu-p2.js` : ce que la 3D montre en plus : Grosbec de dos (le modèle de l'armure en pièces rigides et ses gestes), son aura
  de feu, le rayon d'or d'Elyra qui entre dans son dos, les orbes, la vidéo de la nappe de feu (son horloge suit les règles), les
  braises, la carte des abris, les étincelles de la danse, le rai de lumière de la console et la flèche au bord de l'écran, les éclats.
- `src/fond-p2.py` : les retouches du **fond peint** (le moteur recopié, `build/main-temple.js` ; `essai-3d/src/main.js` n'est pas
  touché) : les lumières qui vivent, la nappe de feu, les abris, la danse des anneaux.
- `salle/feu/` : les deux vidéos Higgsfield du feu (Seedance 2.5, d'après la peinture ; gardée : `b13cbde7`) et `preparer_feu.py`
  (recale la vidéo au pixel sur la peinture, trouve **quand le feu arrive et repart** sur chaque case du sol, 0,25 pas, et la lumière
  du feu image par image) → `salle/site/feu/` (`feu.mp4`, `feu.webm`, `feu-ref.jpg`, `feu.json`).
- `src/page-p2.html`, `src/page-p2.css` : la console, les symboles criés par ceux de devant, le code du Pisteur, « Cache-toi ! », le
  compte à rebours quand il est à terre.
- `construire.py` : assemble la page dans `site/` à partir du combat du Pisteur en 3D (`../combat-pisteur-3d/`, **sans le modifier**),
  du moteur de l'essai (`../essai-3d/src/main.js`) et des fichiers ci-dessus. Il faut `esbuild` (dans `../essai-3d/outils`).
  `build/` est refait à chaque fois.

## Ce que fait la phase 2

- **Le départ** : le Pisteur entre par la niche du bas, au milieu, dans l'ombre (un coin où les golems ne vont pas).
- **Les escouades** (R) : une toutes les 30 s, **quatre au plus** dans la salle (la suivante attend) ; elles sortent par les deux
  portes de côté, à tour de rôle ; **de plus en plus dures** (C : un cran toutes les 40 s du même tiers ; listes dans `ESCOUADES`).
- **L'aura** (R) : Grosbec est entouré de feu ; y entrer brûle (C : 20 points par seconde).
- **Le code de devant** : les trois de devant ne sont pas là (une seule tablette) ; **un « faux devant »** crie ses trois symboles
  (C : au bout de 90 s ; réglable dans la pause : 30 s à 4 min, ou « au bouton 📣 »). On va à la **console** (à gauche) et on tape les
  trois symboles. **Une erreur = une escouade de plus, tout de suite** (R), et l'escouade d'après est d'un cran plus dure.
- **Le code bon** (R) : l'aura tombe, Grosbec est étourdi, **plus d'escouade nouvelle** ; on va lui donner **200 points à la dague**
  dans le dos (une barre au-dessus de lui). À zéro, **le Pisteur reçoit son code à lui** (📣 trois symboles) ; le faux devant le tape
  (C : 7 s plus tard). Grosbec se relève : **tiers suivant**.
- **Tiers 2** (R) : **les orbes** : une orbe tombe ; on la ramasse et on la porte **à la bonne lanterne** (dorée à gauche ou rouge à
  droite, sa couleur) en moins de 10 s : la dague fait **×2 pendant 20 s** ; à la mauvaise lanterne ou trop tard, elle explose
  (20 points). Elle explose aussi à travers les colonnes.
- **Tiers 3** (R) : **des cuirassés**, **un seul colosse** au milieu du tiers, et **la danse des anneaux** (une par minute, 20 s,
  30 points par anneau qui éclate ; les gardes dansent aussi et oublient le Pisteur ; un seul anneau reste calme, et il bouge).
- **La nappe de feu** (tiers 1 et 2) : « Pisteur, cache-toi ! » (🔥, ce que crient ceux de devant) et les abris s'éclairent en bleu
  pendant 2,6 s ; puis le feu de la vidéo part du fond et recouvre la salle (8 s) ; **derrière une colonne, une statue, un paravent,
  on est à l'abri**. Le feu brûle **là où la vidéo le montre** (`feu.json`) : 30 points par seconde, **60 au plus par nappe** (C).
  **Les gardes s'abritent aussi** (R, 17 h 56) : dès le préavis, chacun file vers la place abritée la plus proche (pas trop à la même
  place) ; pris dans le feu, ils perdent 15 points par demi-seconde, 90 au plus (C). Toutes les 40 à 55 s (C).
- **La mort** (R) : 10 s à terre ; il garde ce qu'il a fait (le code, les points sur l'armure) ; pas d'escouade nouvelle pendant ce
  temps ; il revient dans la niche, dans l'ombre, et les golems l'oublient.
- **Bandages illimités** ; **ses trois cartes dorées** (la flèche, le sifflet, la cape) comme dans la phase 1 (C : rendues à chaque tiers).
- **La fin** (R) : après le 3ᵉ tiers, le rayon s'arrête et **Grosbec tombe** ; un écran (durée, golems, erreurs, morts) et « Rejouer ».
- Pour essayer vite : dans la pause, « Essai : tiers suivant ».

## La salle peinte par Higgsfield (6 décembre, 16 h 55 → 17 h 30 ; en ligne, version 2, `1796574059-639d`)

Romain, 16 h 55 : « J'ai des crédits, génère la salle. »
- **La peinture** : le rendu de Blender (`rendu/temple-final.png`, rogné de 8 px de chaque côté pour faire du 21:9) envoyé à Higgsfield
  comme modèle de cadrage, avec la salle de la phase 1 comme modèle de style. Six essais (Nano Banana 2.1 ×2, GPT Image 2.6 ×2,
  Seedream 5.5 ×2) : **seul Seedream 5.5 (job `f934135b-2579-4e48-b4cc-1e39e2817423`) garde chaque objet à sa
  place** (les autres déplacent des colonnes, ajoutent un escalier, changent les paravents). Gardée : `salle/peinture/higgsfield-seedream-f934135b.png`.
- **Les portes des gardes** : Seedream en avait fait des panneaux de bois posés sur un soubassement de marbre ; repeintes jusqu'au
  sol par Nano Banana 2.1 en retouche avec masque (job `fe671e1b-c573-4817-8e11-cf7015de1aa8` ; 38 crédits en tout avec les six essais ; l'autre essai,
  `323ec7f3`, a ignoré le masque) : `peinture/higgsfield-portes-fe671e1b.png`, `peinture/portes-masque.png`.
  **`temple.PORTES` suit la peinture** : x 7,62 et 24,18, 1,85 de large, 5,4 de haut (avant : 4,8 et 27,0). Les escouades en sortent.
- **La console** recalée sur la peinture (x −1,39 à −0,04, y 8,3 à 10,15, 1,05 de haut).
- **`salle/recaler.py`** : place la peinture sur l'image de la caméra (4368 → 4384 px, 8 px de chaque côté), recolle les portes
  (SIFT + homographie hors du masque, écart médian 0,7 px), puis trouve **le contour peint de chaque objet** : on part de son contour
  dans le rendu de Blender (un numéro par objet : `modele.py masques`), et GrabCut décide dans une bande autour (3 à 8 px dedans,
  10 à 22 px dehors selon l'objet) ; **le fût des colonnes est redressé** (deux verticales posées sur les bords peints).
  Sortie : `peinture/placee.png` (refaite à chaque fois), `peinture/masques.npz`.
- **`python3 modele.py masques`** (1 min) : `rendu/temple-masques.exr` (profondeur + un numéro par objet de `temple.OBJETS`) et
  `rendu/temple-coquille.exr` (la même salle sans ces objets).
- **`python3 generer.py peinture`** : le fond = la peinture ; la profondeur = la coquille, puis chaque objet (du plus loin au plus près)
  avec la profondeur du rendu prolongée jusqu'à son contour peint ; les flammes = ce qui est orange vif ou presque blanc au-dessus de
  chaque bol ; les battants = le rectangle de chaque porte moins les colonnes devant ; les lueurs du cristal en rose-rouge (Raban).
- Ordre pour tout refaire : `modele.py masques` → `recaler.py` → `generer.py peinture` → `../construire.py`.
- **Vérifié** : le Pisteur à moitié caché derrière une colonne, le cristal, un paravent ; les 32 règles (`tests/p2regles.py`).
  **Pas vérifié à la main, objet par objet** : les contours trouvés par GrabCut (quelques pixels de flou par endroits : les lanternes,
  les vasques). Si Romain préfère faire ses découpes à la main (comme pour la salle de la phase 1), un calque par objet suffit.

## Les abris en triangle, la lave image par image (8 décembre, 12 h 57) — version 8

Romain, à la voix : « les zones safe sont trop grosses, et la délimitation en bleu, ça ne va pas du tout ; le feu, tu le fais de la couleur du
feu, avec la même texture que le feu ; des zones comme en triangle, comme dans la phase 2 des autres derrière les cristaux, beaucoup plus
petites » ; « quand les ennemis sont dans les zones, ils continuent de se battre : priorité, ils vont dans les zones ; une fois dedans, si le
héros est dans la même zone, ils se battent ; sinon, le corps à corps reste dans la zone jusqu'à la fin de la flamme ; le javelot, s'il est
sur une zone où il voit le Pisteur, il lui tire dessus » ; « les mêmes dégâts que la phase 2 des autres : le front de la flamme, 30 d'un coup,
puis des tics de 10 assez rapprochés ; toute la flamme sans se cacher, 120 : on meurt ; le front puis direct à l'abri : 30, ou 30 et 1 ou 2
tics, 50 ; la même chose sur les ennemis » ; « calcule image par image la zone de la flamme : elle n'arrive pas au même endroit partout,
elle est un peu en arc de cercle ; il faut que ce soit vraiment précis ».
- **La lave, image par image** (`salle/feu/preparer_feu.py`) : avant, une case « brûlait » dès que la vidéo changeait — la **lueur** de la lave
  rosit le marbre 2 à 3 pas devant elle, on brûlait donc avant que la lave arrive. Mesuré : le marbre éclairé reste sombre (clarté 65 à 145),
  la lave est éclatante (240 à 255). Maintenant, pour chaque case du sol (un quart de pas) et chaque image (1/24 s) : la case est dans la lave
  quand, sous ses pieds, la clarté dépasse 190 et 40 de plus qu'au départ, au moins 3 images de suite. Vérifié en posant la carte sur la
  vidéo (le front tombe sur le bord clair de la lave, à 2,0 / 2,5 / 3,0 / 3,5 / 4,0 s). Arrivée de 0,42 à 4,46 s, départ de 1,4 à 6,2 s.
- **Les dégâts** (`P2P.vague`, `brulure`, `feuIci` dans `src/phase2.js`) : **le front** (les 0,35 s où le bord de la lave passe sur une case) :
  **30 d'un coup**, une fois par vague ; **dans la lave derrière** : **10 toutes les 0,3 s** ; **120 au plus** par vague. Rester : 30 + 9 tics
  = 120, mort (100 points de vie). Le front puis à l'abri tout de suite : 30 ; 0,4 s après : 40 ; 0,7 s après : 50. À l'abri quand le front
  passe, ressorti trop tôt : des tics de 10 seulement. Les gardes : la même chose. (Chez ceux de devant, après les 30, c'est 90 en 1 s ;
  ici, (C) un tic toutes les 0,3 s, pour que « le front puis 1 ou 2 tics » laisse le temps de se cacher.)
- **Les abris** (`calculerAbris`, `formeAbri`) : derrière chaque objet haut (19 : les colonnes, le cristal, Elyra, les statues, les
  paravents, les braseros, les lanternes, la console), vu des pieds de Grosbec, **une goutte couchée** : ronde contre l'objet, elle s'affine
  en pointe — la forme de ceux de devant. (C) La tête : la demi-largeur de l'objet (0,45 à 0,95 pas) ; la pointe, 4 fois plus loin (1,6 à
  3,2 pas). Derrière une colonne : 1,5 pas carré où se tenir (avant : environ 3). Le bord dessiné est 0,06 pas en dedans des règles.
- **Leur dessin** (`src/fond-p2.py`, `carteAbris` dans `src/rendu-p2.js`) : plus de bleu. La carte des abris donne la distance au bord (forme
  exacte, pointe comprise). **Pendant le feu** : le bord est la lave de la vidéo elle-même, plus vive, en langues de flamme qui vacillent
  jusqu'à 0,2 pas dedans, un cœur clair très fin, le marbre qui rougit près du bord. **Avant le feu** (le préavis) : le marbre de l'abri se
  réchauffe et son bord rougeoie comme une braise qui bat.
- **Les gardes pendant le feu** (`p2Abri`, `p2Garder`) : dès le préavis, chacun court vers une place libre d'un abri (une place par garde) ;
  dans son abri, **si le Pisteur est dans le même abri, il se bat** avec ses règles de toujours, sans en sortir ; sinon **le javelot (et
  (C) le mortier) qui le voit tire sans bouger** ; les autres attendent la fin du feu.
- Vérifié : `tests/p2feu.py` (les abris, les dégâts image par image, les gardes) et `tests/p2regles.py`. Captures : les abris en goutte,
  bordés de flammes ; le préavis orangé.

## La bataille dehors, les abris bordés (8 décembre, 11 h 49) — version 6

Romain, à la voix : « les voix de Grosbec : vu que tout est calculé à l'avance, tu dois pouvoir avoir la timeline ; qu'on entende la voix, mais
un petit peu étouffée, sauf quand il fait son feu : un petit peu plus clair, pas beaucoup » ; « les zones safe sont moches, elles n'ont pas de
rebord : un petit rebord animé, un truc sympathique ; réduis-les un petit peu, pour éviter que ça abîme la vidéo du feu » ; « certains
bruitages de sorts, pour qu'on comprenne qu'il y a une bataille dehors ».
- **Ses vraies phrases** (celles de la page de ceux de devant : `../essai-3d/site/sons/voix-*.mp3`, recopiées dans `site/sons/`) **à l'heure
  de la partition** : l'appel des cristaux (« ciel ») avec la chute des cristaux et des rochers ; **« Brûlez ! » plus clair** (filtre à 2 000 Hz
  au lieu de 1 100) avec l'annonce et le grondement de la vague ; la danse ; le début de chaque tiers (« approchez », « assez », « payer ») ; la
  fin. Et à ce qui se passe chez lui : un cri énervé quand la console tombe juste, des « aïe » sous la dague (3 coups sur 10), un grand rire
  quand son dos casse. **Pas synchronisées** (impossible : chez ceux de devant aussi, ces attaques-là sont tirées au hasard) : ses autres cris
  (rires, efforts, moqueries) toutes les 14 à 30 s, et **les sorts des trois de devant** (notes, fioles, runes, coups) toutes les 2 à 7 s,
  plus loin (800 Hz). Jamais deux voix à la fois. Rien quand tout est figé, ni pendant qu'il est étourdi. `src/phase2.js` : `DEHORS`, `p2Dehors`.
- **Les abris** : un peu plus courts (derrière un objet : 1,9 fois sa taille, de 1,4 à 3,9 pas ; avant 2,2 fois, de 1,6 à 4,5), dessinés un
  peu en dedans ; **bordés d'un liseré de lumière bleue** (la couleur des abris quand ils s'annoncent) où des reflets clairs glissent et
  scintillent (`src/fond-p2.py`).
- Vérifié : les 59 sons chargés, l'ordre des sons d'une vague (`tests/p2sons.py`), les règles. **Pas écouté** (pas de haut-parleur ici).

## La vague, la vidéo telle quelle (8 décembre, 11 h 27) — version 5

Romain, à la voix : « là c'est pas beau la vague ; tu peux mettre directement la vidéo telle quelle ; tu la laisses jusqu'au bout ; pas besoin
de faire d'effet ou de quoi que ce soit ; tu mets les zones de protection derrière les piliers, comme tu as fait ».
- **Enlevés** : le rideau qui effaçait le feu du haut vers le bas, le ralenti, le bord de lave ajouté autour des abris, les braises.
- **Restent** : la vidéo de la rivière de lave à sa vitesse, de 1 s jusqu'à sa dernière image (la lave repart d'elle-même) ; le sol pris
  dans les abris (derrière les colonnes, les statues, les paravents…), annoncés en bleu avant ; à l'heure de la partition commune.
- Les règles suivent la vidéo : chaque case brûle de l'arrivée de la lave à son départ, tels qu'on les voit (`feu.json` : `T0` 1, `K` 1, pas de
  `rideau` ; 7 s en tout).

## Les quatre phases 2 reliées (8 décembre, 9 h 55 → 10 h 50) — version 4

Romain, à la voix : « il faut que la phase 2 du Pisteur soit reliée avec la phase 2 des autres ; il faut le même timer pour les flammes,
donc ça arrive beaucoup plus souvent ; exactement le même timer » ; les symboles reçus de ceux de devant : « il ne les note pas : il attend
d'être devant la console et il redemande à tout le monde ; il n'y a rien à faire » ; « dès qu'il a détruit Grosbec, il y a tout qui
s'arrête ; tout le monde doit se resynchroniser : on attend que tout le monde ait tapé le code, et ils tapent sur le bouton GO en même
temps » (il a d'abord pensé à un menu déroulant pour garder le code, puis : « j'ai rien dit, on enlève le menu déroulant ») ; « il faut
Grosbec abîmé en tiers 2 » ; la nappe : « tu as mélangé les deux : utilise la vidéo […] comme de la lave qui passe autour des éléments, une
rivière de feu ; après, fais disparaître le feu petit à petit, par une transition du haut vers le bas, pas une ligne droite : une courbe
toute biscornue » ; « je veux vraiment que les 4 phases 2 soient reliées ».
- **La partition commune** (`../essai-3d/src/partition.js`, la même pour les deux pages ; ici, recopiée en tête de `jeu.js`) : les
  tablettes ne se parlent pas ; elles partent ensemble (le bouton de départ, puis le GO de chaque tiers) et lisent à la même seconde,
  comptée en **secondes vraies depuis le GO** (pas le temps du jeu), la même chose : tiers 1 et 2, les cristaux à 8 s puis **la vague
  5 s après** (chez ceux de devant), qui est **la nappe de feu ici 1,03 s plus tard** (quand le feu quitte le palier de Grosbec) ; puis une
  vague toutes les 21 à 29 s ; tiers 3, **la danse à 44 s, puis toutes les 80 s** ; **les codes** : le symbole du Barde, du Sage et de
  l'Alchimiste (ce que la console attend, dans cet ordre) et **le code du Pisteur** (ce qu'eux tapent). Le hasard vient de la date du jour :
  le même sur les quatre tablettes, un autre demain. Un rendez-vous manqué de plus de 2,5 s (en pause…) passe.
- **Le départ** : « 👥 À quatre » ou « 🧍 Essai tout seul » à côté du bouton jaune (retenu sur l'appareil). **À quatre** : personne ne crie à
  sa place ; la console attend toujours (on lui dit les symboles) ; le rai de lumière et le rond au bord de l'écran (avec les trois têtes)
  montrent la console. **Essai tout seul** : le faux devant crie leurs symboles (réglable dans la pause), les flèches au sol mènent à la console.
- **L'armure cassée (200 points)** : **tout se fige** (les gardes, les escouades, le feu) ; au milieu, « 📣 Crie ton code à tes amis ! »,
  ses trois symboles, « Quand ils l'ont tous tapé : « 3, 2, 1… GO ! » », un 🔊, le **bouton jaune GO**. GO : l'heure du tiers repart ;
  Grosbec se relève (2,2 s, comme chez ceux de devant) ; le tiers suivant. Au troisième tiers, GO : il tombe, la fin.
- **La nappe** : **la vidéo de la rivière de lave, telle quelle** (Seedance `b13cbde7`) : plus de flammes ajoutées par-dessus ; quand la
  salle est pleine, elle défile deux fois moins vite et **un rideau** l'efface **du haut vers le bas**, sous **une courbe qui ondule**
  (quatre ondes, bord fondu) ; les règles suivent : chaque case brûle de l'arrivée de la lave jusqu'au passage du rideau
  (`salle/feu/preparer_feu.py` → `feu.json` : `T0`, `S1`, `K`, `rideau`, `arr`, `fin` ; en tout 6,25 s). Les abris restent dessinés (le bord
  : la couleur de la vidéo) ; peu de braises.
- **Le feu et la danse suivent l'heure commune** (pas le temps du jeu) : sur un appareil qui rame, ils ne traînent pas et la nappe suivante
  n'est pas perdue.
- **Grosbec abîmé** : au GO du tiers 2, son deuxième modèle (un peu détruit), au tiers 3 le troisième (sans casque, très abîmé) — ceux de
  l'essai (`armure2.json`, `armure3.json`, même squelette) — une gerbe d'étincelles au changement, puis des étincelles qui fuient de ses
  fissures.
- **Vérifié** : `tests/p2regles.py` (40 sur 40 : la nappe part à l'heure de la partition à 0,02 s près, « Cache-toi ! » 2,6 s avant, la console
  = leurs symboles, son code = celui qu'ils attendent, tout figé jusqu'au GO, tiers 2 2,2 s après, à quatre sans faux devant…) ;
  `tests/p2synchro.py` (les deux pages ensemble, pas à pas : même partition, le feu part dans le temple 1,03 s après leur cri de vague, pour
  les deux premières) ; chez ceux de devant, `essai-3d/outils/essai_partition.py`. **Pas vérifié** : en temps vrai sur deux vrais appareils
  (ici, sans carte graphique, la page de devant tourne à 3 images par seconde : son jeu y traîne) ; le plaisir de jouer.

## Les retours de Romain (6 décembre, 17 h 56) — version 3

Romain, à la voix : les lampes et les braseros « pas très bien faits », « des effets plus naturels » ; la nappe de feu « vraiment très
moche » : « beaucoup plus jolie », « comme dans la phase 2 de l'autre côté », « mets vraiment le paquet », « tu peux générer sur
Higgsfield » ; la danse : « les mêmes effets que la phase 2 des autres » ; « les personnages adverses doivent se mettre aussi à
l'abri, sinon ils se prennent les dégâts » ; la console « mieux indiquée » : « on peut l'esquiver sans la voir et ne pas savoir quoi
faire du code ».
- **Les lumières** : plus aucune tache de couleur ajoutée par-dessus la peinture. **La lumière peinte vit** : elle vacille autour de
  chaque brasero (trois vitesses mêlées, comme un vrai feu), elle respire doucement autour du cristal, des lampes et d'Elyra ; les
  flammes peintes ondulent (aussi celles redessinées devant le Pisteur) ; six braises par brasero.
- **La nappe de feu** : **une vidéo Higgsfield faite sur CE temple** (Seedance 2.5, à partir de la peinture : le feu sort de la grande
  porte et roule sur le marbre ; 2 vidéos, gardée `b13cbde7`), recalée au pixel. Dans le jeu, on ne montre que **ce que la vidéo
  change sur le sol**, et on la **repeint en vraies flammes** : son mouvement (le front, les vagues) reste, ses couleurs vont du rouge
  sombre au jaune, avec des volutes qui tournent et des veines claires qui coulent vers nous ; le front du feu brille ; des braises
  montent de la nappe. Les murs, les colonnes et les statues **prennent la lumière du feu** (la clarté de la vidéo, teintée de feu ;
  le cristal, Raban et Elyra rougissent seulement). **Les abris** : le marbre reste, éclairé par le feu tout autour, bordé d'**une
  flamme qui ondule** ; ils sont dessinés **un peu plus petits que dans les règles** (on ne s'y croit jamais à l'abri à tort). Le feu
  éclaire le Pisteur (moins dans un abri).
- **La danse des anneaux** : le même dessin que la danse de la phase 2 des trois de devant (l'énergie rouge et dorée qui court dans
  le sol, l'éclat) ; **l'anneau sûr est cerné de bleu** (comme les abris) ; des étincelles quand les anneaux éclatent.
- **Les gardes à l'abri** : voir « La nappe de feu » plus haut ; la vérification : deux chiens à l'abri, 0 point perdu.
- **La console** : quand le code est crié, « **À la console !** » au-dessus du Pisteur, les trois symboles s'envolent de ceux de devant
  vers elle ; **un rai de lumière bleue** monte de la console (des étincelles bleues dedans), le cercle au sol bat et envoie des
  ondes ; **des flèches de lumière au sol, à ses pieds, filent vers elle** ; au-dessus, une bulle avec les trois symboles ; quand elle
  est hors de l'écran, **un rond bleu au bord de l'écran** (avec les symboles) montre où elle est.
- **La vidéo du feu est chargée en entier en mémoire** (`fetch` puis `blob:`) : on peut se placer à n'importe quel instant, même si
  le serveur ne sait pas envoyer un morceau du fichier.
- **Crédits Higgsfield** : les deux vidéos du feu (voir PASSATION).
- **Vérifié** : les 32 règles ; les photos de la nappe à 2,3 / 3,5 / 5 / 6,8 s, des abris, de la console (proche, loin, dessus), de la
  danse (`tests/p2effets.py`, `tests/p2console.py`, `tests/p2feu3.py`). **Pas vérifié** : le mouvement (seulement des photos), un vrai
  téléphone (la nappe calcule plus de choses sur le sol pendant 8 s).

## Le temple provisoire (Blender, aucun crédit) — remplacé par la peinture

Marbre blanc veiné, joints d'or, colonnes baguées d'or, statues, paravents, vasques, braseros, bancs ; **le cristal de Raban** au
milieu (Raban noir aux yeux rouges dedans), **Elyra** à côté qui le soigne (des fils de lumière) ; **la grande porte** en haut, ouverte
sur la nuit et la bataille (lueur orange), **Grosbec de dos** dedans ; **deux portes de golems** en bois et or ; **la console** sur le
mur de gauche ; **les deux lanternes** (dorée à gauche, rouge à droite) ; **la niche** en bas au milieu. Il sera remplacé par l'image
de Romain (Higgsfield) : il faudra alors refaire `temple.py` (les places) d'après son image, comme pour la salle de la phase 1.

## Vérifié / pas vérifié

- **Vérifié** (robot, `tests/p2regles.py` : 32 règles sur 32 ; les photos : `tests/p2vues.py` ; servir `site/` avec
  `python3 ../essai-3d/outils/serveur_csp.py ../phase2-pisteur/site 8780` depuis `essai-3d`) : départ dans l'ombre, une escouade toutes les 30 s,
  quatre au plus, le faux devant, l'aura qui brûle, la console, l'erreur qui fait venir une escouade, le code bon, plus d'escouade
  après, les 200 points, le code du Pisteur, le passage au tiers 2, l'orbe à la bonne et à la mauvaise lanterne, la vague (brûle à
  découvert, pas derrière une colonne), la mort (10 s, pas d'escouade, retour dans la niche), le tiers 3, la danse, le colosse.
  Les effets (version 3) : `tests/p2effets.py 8780 <dossier>` (la nappe, les abris, la console, la danse, les braseros),
  `tests/p2console.py`, `tests/p2feu3.py`.
- **Pas vérifié** : un vrai téléphone ; le plaisir et la difficulté (personne n'y a joué) ; les quatre tablettes ensemble.
- **Comme la phase 1** : on joue l'écran couché (debout, la page demande de tourner le téléphone) ; pas d'explication en images avant
  (ce sera au moment d'assembler l'enquête 10, chantier 10).
