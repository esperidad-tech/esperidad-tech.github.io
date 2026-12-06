# La phase 2 du Pisteur (enquête 10, chantier 6 du § 18.11) — 6 décembre

Demande de Romain (6 décembre, 14 h 12 – 14 h 17, à la voix) : « la phase 2 du Pisteur pour l'enquête 10 » ;
« une grande salle qui n'est pas la même que la phase 1 » ; « au milieu, Elyra et Raban, Raban dans le cristal et Elyra en train de
soigner le cristal pour qu'il tienne le coup » ; « en haut de la salle, Grosbec de dos, avec son aura de feu : le Pisteur ne peut pas
aller le taper » ; « sur un des côtés, la console où l'on tape le code ; à chaque erreur, ça fait apparaître une nouvelle vague, donc il
ne faut pas faire d'erreur » ; « les vagues d'ennemis arrivent au fur et à mesure, de plus en plus compliquées » ; **la salle :
« un temple un peu blanc, très luxueux »**, **provisoire** (« dès que je rajoute des crédits à Higgsfield, on la fera par Higgsfield »).
Tout le reste vient de la Bible : § 18.4 (« le jeu du Pisteur »), § 18.14 (point 11), § 18.24.

**En ligne, page à part, hors du jeu : https://claude.ai/artifact/AWFxFMk7sDBrSiY3Ehipfy** (version 2, `1796574059-639d`, 6 décembre,
17 h 20 : la salle peinte par Higgsfield ; version 1, `1796567550-5e68`, 15 h 32 : le temple de Blender). Les modèles (Pisteur, golems, armure) y sont recopiés côté serveur depuis la page du combat du Pisteur en 3D et celle de l'essai.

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
  de feu, le rayon d'or d'Elyra qui entre dans son dos, les orbes, les flammes de la vague, les éclats.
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
- **La vague de flammes** (tiers 1 et 2) : « Pisteur, cache-toi ! » (🔥, ce que crient ceux de devant), puis un mur de feu part des pieds
  de Grosbec et traverse la salle ; **derrière une colonne, une statue, un paravent, on est à l'abri** ; les golems ne craignent pas
  le feu (R). (C : toutes les 40 à 55 s, 2,6 s de préavis, 9 pas par seconde, 30 points par seconde.)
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
- **Pas vérifié** : un vrai téléphone ; le plaisir et la difficulté (personne n'y a joué) ; les quatre tablettes ensemble.
- **Comme la phase 1** : on joue l'écran couché (debout, la page demande de tourner le téléphone) ; pas d'explication en images avant
  (ce sera au moment d'assembler l'enquête 10, chantier 10).
