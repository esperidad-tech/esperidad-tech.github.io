# La phase 3 contre Raban — LE JEU EN 3D, VERSION 24 : LA FIN DU PREMIER COMBAT REFAITE (8 décembre 2026, en ligne à 20 h 50 ; version 1 le 7 à 11 h 46) ; plus bas, les images (6 et 7 décembre)

**9 déc., 20 h 30 — LE SORT ET LE SOIN DE CHAQUE HÉROS (en ligne dans l'enquête 10 ; PAS ENCORE ÉCOUTÉ PAR ROMAIN)** — Romain, 19 h 53 : « dans le
combat de Rabanne […] est-ce que tu peux mettre le soin de chacun ? Et le pisteur, tu lui fais le son de ses bandages. Ensuite, pour le tir du
pisteur, tu fais un bruit d'arc avec une corde qui se tend et quand il fait son attaque. […] pour le barde, tu mets toujours son petit banjo
[…] par rapport à la bonne durée […] pour l'alchimiste, tu mets un glouglou […] puis […] un whoosh. Et pour le sage, tu crées un son de sort. »
- `jeu/sons/sorts_roles.py` → `site/son-sort-<héros>.mp3` (3 s de préparation puis le départ) et `son-soin-<héros>.mp3` (2 s puis le soin) :
  Pisteur : un vrai arc qu'on bande, la corde qui claque, la flèche ; des bandages (du tissu, quatre gestes). Barde : son luth du jeu,
  enregistré dans la page de la phase 2 pour 3 s et 2 s (`sons/roles/*.f32`). Alchimiste : les bulles de ses fioles + une fiole qu'on remplit,
  puis un whoosh ; le soin : bouchon, glouglou, le souffle et le pétillement. Sage : sa rune de feu de la phase 2 ; son soin de la phase 2.
  Rien de fabriqué (sauf le luth, qui est celui du jeu).
- `jeu/src/ecrans.js` : `NOMS_SONS` (huit noms), `surEvt` « lance » : `sort-` ou `soin-` + `S.moi` (le son commun d'avant si pas chargé).
- **Compris ainsi** (dit à Romain, à confirmer) : le luth, le glouglou, le son de sort = leur ATTAQUE ; « le soin de chacun » = un soin à chacun.
- Essai : `python3 jeu/tests/sorts_roles.py` (les quatre héros : TOUT EST BON). Pas écouté par Claude.

**9 déc., 13 h 30 — LES BRUITS DE PAS (en ligne dans l'enquête 10)** — Romain, 12 h 57 : « la phase 3 contre Raban, tu mets les bruits de pas.
Les sorts, tu mets pas le bruit des sorts parce qu'il y a déjà le bruit des sorts […] le bruit des pas du héros, tu le mets au même niveau.
Et après, il y a d'autres personnages. Là aussi, tu mets le bruit de pas, mais extrêmement faible. »
- `jeu/src/monde.js` : `posesDe(perso, film)` (les moments où un pied se pose dans son film de marche ou de course : la pointe du pied qui
  redescend ; comme dans la phase 2), `ecouterPas` (après chaque image : un pied vient de se poser → `window.P3Pas(moi, course, role)`),
  `Monde._.PAS` (compteurs pour les essais). `jeu/src/ecrans.js` : `P3Pas` — mon héros : le niveau de la phase 2 (0,352 en courant, 0,246 en
  marchant, bus « actions ») ; les autres (les trois amis, les villageois) : × 0,14, étouffés, jamais deux en moins d'un dixième de seconde ;
  hors du journal des sons. Les sons : `site/son-pas-1…4.mp3` (les pas des héros de la phase 2), `son-pasp-1…4.mp3` (ceux du Pisteur) —
  de vrais pas, Kenney, CC0. Rien d'autre n'a changé (les sons des sorts non plus).
- Essai : `python3 jeu/tests/pas.py [role]` (TOUT EST BON pour les quatre héros). Pas écouté par Claude.
- Pour construire : `jeu/outils/node_modules` n'est pas dans git ; les mêmes paquets que `essai-3d/outils` (un lien vers ce dossier suffit).


**En ligne, page Claude à part (hors du jeu) : https://claude.ai/artifact/WonBqteLomjjBdnZTdTb2q** (identifiant
`f16114fe-4d35-457b-b881-c1a54c2a5042`, version **`1796775251-87df`**, 9 déc. 1 h 15) ; et dans l'enquête 10 en vrai (`jeu/enquete10/`).

**9 déc. 1 h 15 — VERSION 25 b : « ATTENDS TES AMIS ! » ENTRE LES DEUX COMBATS** (Romain, 1 h 08 : « il faut aussi l'écran avec Attends tes
amis. Parce que là, il y a juste l'écran avec Go ») — `src/page.html` : dans `#jaune`, le bloc `.jAmis` (titre, « 3, 2, 1… GO ! », 🔊
`#bJLire` et sa phrase), montré par la classe `amis` (même dessin que l'écran GO de l'enquête 10) ; `src/ecrans.js` :
`montrerJaune(txt, ferme, fn, amis)`, appelée avec `amis` après la cinématique d'Odette ; `cacherJaune` coupe la voix.

**8 déc. 23 h 15 — VERSION 25 : LA CINÉMATIQUE D'ODETTE, PUIS GO** (Romain, 22 h 35 : « tu m'as fait l'inverse d'un œil […] 2 arcs de cercle,
mais dans le mauvais sens […] Et là, c'est noir. Et là, il y a une cinématique […] pas de petits personnages qui arrivent à l'écran […] Et
après, à la fin de la cinématique, il y a de nouveau un Go […] Les personnages, ils arrivent dans la cinématique. ») —
- `src/ecrans.js` : `cineOdette()` remplace `oeilEtRune()` : `#cineO`, 10,5 s (`D_CINE` = `REG.film`), des animations CSS faites par `kf()`
  (étapes en secondes) : `.oeil` (une ellipse de 170vw, l'extérieur noir par une ombre immense : sa hauteur s'anime — l'amande dans le
  bon sens), `.sc` (la scène : la place nette et floue, Raban et son aura, les éclairs `.ecl` et leurs chocs `.imp`, la rune `.rune` — un
  dôme de 112vh centré sous l'écran, ses runes qui tournent —, Odette `.od` et ses mains `.main`, les villageois `.vg` qui marchent), `.noir`.
  Les sons : `bouclier`, `eclair-2/3`, `bouclier-impact`, `releve`, posés à l'horloge de la cinématique. Le GO jaune revient après le film
  (`montrerJaune('GO', …)` dans la boucle ; le 20 h 50, il avait été enlevé). `window.__garderCine` : pour les photos d'essai.
- `src/monde.js` : les autres villageois ne viennent plus dans la salle pendant le film (cachés). `src/regles.js` : `REG.film` 10,5.
- `outils/preparer_cine_odette.py` → `site/cine-odette.webp` (de face), `cine-gaspard/melusine.webp` (de profil, vers la droite),
  `cine-tim/victor.webp` (vers la gauche) — détourés depuis `origine/villageois/vues/` (le gris du fond, plus clair en bas et plus sombre
  sur les côtés, pris comme une surface douce) —, `cine-place.jpg` / `cine-place-flou.jpg` (la peinture `fond.jpg`), `cine-raban.webp`
  (l'image de Raban des cinématiques de l'enquête 10). ~300 Ko en tout.
- Essais : `tests/fin_c1_images.py` (images de la cinématique, `/tmp/g-*.png`), `tests/fin_c1.py` (en vrai temps, GO touché).

**8 déc. 21 h 35 — VERSION 24 b : LE CHARGEMENT** (Romain, 21 h 08, dans l'enquête 10, avec le Pisteur : « impossible de charger la phase 3
[…] ça bloque à 90 % ou 92 ou 99 ») — `src/monde.js` : `lire(fichier, type)` passe par une file de TROIS lectures à la fois (`LECT`),
`lireUneFois` abandonne (AbortController) un fichier qui n'avance plus pendant 15 s et `lire` le relit (4 essais, puis `LECT.erreur`) ;
avec `type`, un film ou une image revient en « blob » fait des morceaux reçus (plus de grande copie en mémoire ; `video()` et `image()` s'en
servent) ; `Monde.chargement()` : films, modèles, fond, essai, fichiers en cours, en file, relances, erreur (l'enquête 10 l'affiche quand ça
coince). Essai : un film bloqué exprès à sa première demande → relu après 15 s, la page finit prête (`tests/chargement_bloque.py`).

**8 déc. 20 h 50 — VERSION 24 (faite par la conversation de l'enquête 10 en vrai) : LES RÉPLIQUES DE RABAN, LE PREMIER COMBAT EN 30 S, LA
TEMPÊTE D'ÉCLAIRS, L'ŒIL QUI SE FERME, LA RUNE D'ODETTE, LE DEUXIÈME COMBAT QUI PART TOUT SEUL** — Romain, 19 h 52 (Bible § 18.50, « Puis, 19 h 52 »).
- `src/regles.js` : `REG.combat1 = {tenir: 30, puissance: 2.8, tempete: 2.4, eclairTempete: 0.06}` (avant : 60 s puis 10 s de « tambour ») ;
  `REG.film` 9. Après 30 s : événement `puissance` (plus d'éclairs 2,8 s) ; puis `tempete` : un éclair toutes les 0,06 s, la vie qui fond
  jusqu'à zéro en 2,4 s (pas de « −10 » par éclair, le soin n'y peut rien) ; `mourir(S, 'tempete')`, les amis aussi ; le film 1,6 s après.
  (Le commentaire de `film` dit encore « avant le bouton jaune » : il n'y a plus de bouton, voir `ecrans.js`.)
- `src/monde.js` : Raban tend la main et se concentre (`charge`), puis la pose `eclair` tenue pendant la tempête ; les héros projetés en arrière
  au sol (0,35 s) ; la rune bleue sur chacun pendant le film.
- `src/dessin3d-corps.js` : les ondes à sa main, les éclairs blancs de l'écran pendant la tempête, `vibrer(1600)` ; pas de compte à rebours
  à terre après la tempête.
- `src/ecrans.js` : `VOIX.quoi/fragiles/puissance` (« Qu'est-ce que vous voulez ? » à 1,2 s ; « Vous êtes fragiles. Vous ne pouvez rien
  contre moi. » à 13 s ; « Je vais vous montrer ma réelle puissance. » à 30 s) ; « Méfiez-vous du corbeau… » dès la première image du
  deuxième combat ; il rit quand la tempête nous jette au sol ; `oeilEtRune()` : deux paupières noires qui se ferment, le noir, on rouvre les
  yeux en clignant, un cercle de runes bleues autour de mon héros (9 s, CSS) ; **le film fini, `P3.demarrerC2` tout seul, plus de bouton
  GO** (la fin du film tombe au même instant sur les quatre tablettes) ; les sons des zones, des boules et du cristal ne partent plus qu'au
  deuxième combat (ils partaient au premier dès 30 s), le « Méfiez-vous du corbeau » au hasard aussi.
- Les voix : `jeu/sons/voix_c1.py` (prises brutes dans `origine/sons/voix-c1/`, Seed Audio 1.0 de Higgsfield, voix de Raban clonée,
  vérifiées mot à mot) → `site/son-v-quoi.mp3`, `son-v-fragiles.mp3`, `son-v-puissance.mp3`.
- Essais : `tests/fin_c1.py` (en vrai temps, de 28 s au deuxième combat, avec le journal des sons) et `tests/fin_c1_images.py` (image par
  image → `/tmp/g-planche.png`). `construire.py` demande `cd jeu/outils && npm install` la première fois (esbuild).

**8 déc. 16 h 35 — VERSION 23 : LE FOND FERMÉ, LE POTAGER OUVERT, LE CORBEAU QUI VISE L'ENDROIT LE PLUS SÛR** — Bible § 18.49. En ligne : `1796742554-3a70`.
- `src/regles.js` : `SOL` (le fond à y = 5,8 ; le potager jusqu'en bas), `OBJETS` = [] ; `REG.cristal.paliers` 4/7/9/11, `doubleLarge` 1, `departs` ; `plusSur(p)` (grille du sol
  0,5 m) ; dans `suite()`, les piqués choisis sans hasard : la vidéo la plus proche de `plusSur` du piqué d'avant (sauf les 2 d'avant, celle du même rang au cristal d'avant,
  et trois fois le même quart) ; `REFUGES`. `src/pilote.js` : `COINS`. `tests/regles.js` : les paliers lus dans `REG`, l'endroit le plus sûr.

**8 déc. 16 h 05 — VERSION 22 : PLUS DE COIN OÙ SE CACHER** — Bible § 18.48. En ligne : `1796740854-0f86`.
- `src/regles.js` : `SOL` rogné aux deux coins du fond ; `largeur(p)` (1,3 pour un double, `REG.cristal.doubleLarge`) dans `degatsCorbeau` (sauf la zone mortelle) ;
  le tirage d'un cristal rejeté tant que les simples ne sont pas dans trois quarts différents et que les cinq ne touchent pas les quatre quarts ; `REFUGES` (coins).
- `src/pilote.js` : `COINS` dans le sol rogné ; `src/monde.js` : les ronds du prisonnier (sauf le premier) × `uCorb.w` = `largeur(p)`.
- Les 7 essais Seedance pour les coins (ratés) : `origine/videos/v22/` (pas sur GitHub, `.gitignore`) ; les images repères : `origine/v22-cibles/`.

**8 déc. 15 h 10 — VERSION 21 : LE BORD, LE CORBEAU DEVANT LA CAGE, 40 COUPS, 50 S ENTRE DEUX CRISTAUX, CINQ PIQUÉS** — Bible § 18.47. En ligne : `1796737853-3647`.
- `src/regles.js` : `bordProche`, `libre`, `deplacer` (le héros ne sort plus du sol, glisse le long du bord) ; `h.bouge` = il avance vraiment ; `REG.coups` 20/40/57 ;
  `REG.cristal` : `premierCristal` 60, `apres` 50, `nombre` 4, `jeu` 0, `piques` 5, `tenu` 37,9 (plus de `debuts`) ; `PARTIE_FIXE` 586.
- `v19/devant.py` : pour les vidéos qui se posent devant le cristal (y > 8,5), le détourage autour du cristal (boîte x 776–1120, y 48–352 de l'image 1920 × 824),
  rangé dessous (la vidéo fait 1920 × 1128) ; `v19/videos.json` : `devant[nom]`, `devantBoite`. Les vidéos d'avant : `v19/avant-devant/` (pas sur GitHub).
- `src/monde.js` : `uQh` (la part image d'une vidéo empilée) ; `DEVANT` (un calque plein écran après le cristal, `renderOrder` 10 : la vidéo à travers son détourage).

**8 déc. 14 h 35 — VERSION 20 : LE BOUCLIER QUI RECHARGE, LE CORBEAU QUI ARRIVE VITE, LES VIDÉOS TELLES QUELLES** — Bible § 18.46. En ligne : `1796735636-bf55`.
- `src/regles.js` : `REG.bouclier` {dure, recharge [20, 60], marge 6, fenetre 480} ; `rechargesBouclier(su)` (dans `suite()`), `rechargeBouclier(S)`, `bouclier()`
  (quand on veut, puis recharge), `protege()` = intouchable seulement, `sousBouclier()` pour la boule ; `REG.cristal` premier 1,6 / annonce 6,5 / entre 0,3 / tenu 44,7 ;
  `REFUGES`, `refuge()`, `suivre()` (chez le prisonnier, les amis fuient) ; `auCentre(p)` (cri « Loin du centre ! ») ; tirage par endroit (quart ou paire) ; `PARTIE_FIXE` 817.
- `src/monde.js` : la vidéo du piqué opaque (`mix(col, lin(vidéo), force × bords)`) ; `OCC` cachés pendant la vidéo ; `videoA(v, t, vitesse)` ; `viteQ`, `tempsQ`,
  `ARRIVEE_Q` (1 s du début au choc) ; `Monde._.QV` (pour les essais).
- `src/ecrans.js` : le bouclier secoue s'il recharge, affiche sa recharge ; `src/dessin3d-corps.js` : la bulle « Loin du centre ! » ; `src/pilote.js` : fuit le centre.
- Vidéos : `origine/videos/v20/` (8, le corbeau qui apparaît sur place) → `v19/preparer.py` ; gardées 4 (`v19/gardees.json`) ; `v19/videos.json` : `poses`, `quarts`.

**8 déc. 13 h 55 — VERSIONS 18 ET 19 : UN CRISTAL TOUTES LES 1 MIN 15 ; LE CORBEAU EN ENTIER, LES DÉGÂTS SELON LA DISTANCE** — Bible § 18.45.
En ligne : v18 `1796731648-24db`, v19 `1796733141-b17f`.
- v18 : `REG.cristal.debuts` [75, 150, 225, 300] ; `tests/regles.js` : 15 s au moins entre deux cristaux.
- v19, les vidéos : `origine/videos/v19/*.mp4` (Seedance, voir `origine/travaux-higgsfield-3d.txt`) + v12 → `v19/sources.json` → `v19/preparer.py` (calage
  image par image, vidéo entière, là où il se pose mesuré) → `site/corbeau-<nom>.mp4`, `-ref.jpg`, `v19/videos.json` (`piques[nom]` : frappe, duree, x, y ;
  `poses` : les places corrigées à l'œil avec `v19/grille.py`, vérifs dans `v19/verif/`) → `v19/gardees.json` (les 13 gardées) → `v19/vers_regles.py`
  (réécrit `var CORBEAUX` dans `regles.js`, avec les quarts à moins de 1,5 m). `v19/sol.py` : vidéo ↔ sol (les formules de `monde.js`).
- `src/regles.js` : `REG.cristal.paliers`, `corbeaux` ; `degatsCorbeau(x, y, p)` → `blesser` ; piqué = `{v, x, y, quarts}` ; les six d'un cristal tirés d'un
  bloc (retirés si trois fois de suite le même quart) ; `PARTIE_FIXE` 743. `src/pilote.js` : fuit vers `COINS` (le coin le plus loin des quarts criés).
- `src/monde.js` : `import CT from '../v19/videos.json'` ; `QV` par nom ; `NB_VIDEOS` = 10 + vidéos du corbeau ; `videosPique` : une vidéo par piqué, sans
  `masqueQ` ; `anneauC(G, c, r, k, f)` : les quatre ronds du prisonnier autour de `uCorb.xy` (aux rayons de `paliers`).

**8 déc. 13 h 05 — VERSION 17 : SIX PIQUÉS** (R, 12 h 52 : « réduis de 2 secondes […] 6 attaques […] les 2 dernières, des doubles zones ») — Bible § 18.44.
En ligne : version `1796731075-144a`.
- `src/regles.js` : `REG.cristal` `entre` 2,8 (un piqué toutes les 6,8 s), `piques` 6, `doubles` [2, 2, 2, 2], `tenu` 43,6.
- `src/monde.js` : `videosPique` — chaque piqué s'efface en fondu (`PASSE_Q` 0,8 s) juste avant que le suivant commence (`debutPique`) : la fin calme de
  sa vidéo (8 s) n'est plus montrée quand le suivant arrive ; un seul piqué à la fois (deux vidéos au plus).
- `tests/calibrer.js` refait : la 408 tient (bon 241 s, moyen 246 s ; la 270 serait la plus au milieu, à 4 s près).

**8 déc. 13 h — VERSION 16 : TOUJOURS LE MÊME COMBAT** (R, 12 h 36 → 12 h 40 : « que ça soit toujours le même combat, avec les mêmes attaques
qui s'enchaînent, avec un ordre défini » ; « le côté hasard, c'est calculé à l'avance » ; « go […] que tout soit calibré ») — Bible § 18.43.
En ligne : version `1796730705-f350`.
- `src/regles.js` : `PARTIE_FIXE` = 408 ; `nouvelle()` prend toujours cette suite (`reglages.partieEssai` : seulement pour les essais) ; le hasard
  local (`S.rnd` : la main des éclairs, les robots) part de `'local|' + héros + suite` (avant : l'heure) et repart du même point dans `allerC2`
  (« Recommencer » rejoue exactement le même combat) ; le dernier `Math.random` (le retard des robots qui suivent) passe par `S.rnd`.
- `src/ecrans.js` : plus de numéro de partie (la case et son pavé sont cachés ; GO dès que tout est chargé).
- `tests/calibrer.js` : essaie 1 000 suites ; garde celles bien mêlées sur 5 min (chacun crie autant ; les boules et les trois endroits sûrs à
  peu près autant) : 88 ; toutes gagnées par le pilote bon et moyen : 79 ; la 408 est la plus au milieu (bon 3 min 48, moyen 3 min 57).
- `tests/regles.js` : les anciens essais passent `partieEssai` ; nouveaux : la même suite partout, « Recommencer » = le même hasard local ;
  `parties=12` : 12 sur 12 (3 min 42 en moyenne), pilote moyen 12 sur 12 (3 min 55). Page vérifiée : pas de case de numéro, GO actif, suite 408.

**8 déc. 12 h 20 — VERSION 15** (R, 11 h 30 → 11 h 53, le go) — Bible § 18.41.
- `src/regles.js` : `REG.mort` {coeurs 3, revivre 1 s, robot 2,5 s} ; au deuxième combat `mourir()` enlève un cœur (`S.coeurs`, `S.mortReel`) et
  laisse le héros à terre (`h.mort` = 1e6, plus de retour tout seul) ; `peutRevivre`, `revivre` (là où on est, au moment présent) ;
  `recommencer` (`allerC2(S, S.debutC2)` + codes, cris, relais remis à zéro) ; `REG.coups` 15/30/43 ; `REG.cristal.debuts` [120, 240, 360, 480],
  `tenu` 36, `entre` 4,8 (8,8 s entre deux piqués : chaque vidéo de 8 s se voit en entier) ; `mourir` exporté (pour les essais).
- `src/ecrans.js` : `#coeurs` (3 cœurs en SVG, `majCoeurs` : le « pop » 0,2 s après la mort + `popSon()` fait en Web Audio ; « Revivre » ou
  « Recommencer » 1 s après) ; `#amis` (« Attends tes amis ! », 🔊 qui lit au toucher, ✕, GO → `P3.recommencer` + `caler`) ; ↺ ouvre `#amis` aussi
  (avant : `P3.reprendre`, le dernier point de reprise ; la fonction reste, plus branchée) ; l'événement « recommence » coupe les sons.
- `src/page.html` : `#coeurs`, `#amis` (remplacent l'ancien `#bRecomMort` sous le compte à rebours) ; `src/dessin3d-corps.js` : plus de compte
  à rebours au deuxième combat.
- `src/monde.js` : `videosPique` montre toute la vidéo (de 0 à 8 s, fondu d'1 s à la fin ; `AVANT_Q` enlevé) ; `v9/preparer_v12.py` : plus de
  coupe → `site/corbeau-*.mp4` refaits (8 s), `v9/videos.json` (`frappe` 2,04 à 2,67 s, `duree` 8,04 s, `coupe` 0).
- `tests/regles.js` : les cœurs, « Revivre », « Recommencer » ; `parties` : le pilote revit à 1,5 s et recommence sans cœur ; `tests/coeurs.py` : les photos.

**8 déc. 11 h 25 — VERSION 14** (R, 11 h 18 : « je préfère qu'on one-shot plutôt que 60 dégâts ») : `regles.js`, le piqué → `mourir(S, 'corbeau')` ;
`robotCorbeau` : mort, sauf un tiers de chance ; `tests/regles.js` mis à jour. Puis (R, 11 h 19) : `REG.mort.attente` = 20 s ; `#bRecomMort` (page.html, ecrans.js) :
« Recommencer », jaune, sous le compte à rebours quand on est à terre → le gros bouton jaune → `P3.reprendre` (dernier point de reprise).

**8 déc. 10 h 30 — VERSION 13** (R, 10 h 23) — Bible § 18.40.
- `src/regles.js` : `troisFois(h, x)` (jamais trois de suite) dans `suite()` pour les zones (`hz`), les boules (`hm`, remplace « jamais deux »),
  les piqués (`hq`, d'un cristal à l'autre) ; `bouleSurMoi(S)` et `bouclier()` (seulement si la boule me vise, de `tP` à `tI` ; plus de recharge) ;
  robots : plus de joker du bouclier contre les zones et le corbeau ; `mourir()` envoie aussi « aie » (ce qu'on perd d'un coup).
- `src/dessin3d-corps.js` : `degats()` (le « −n » qui monte, le flash rouge des bords), branché sur l'événement « aie » ; le corbeau : éclats rouges.
- `src/ecrans.js` : le bouclier hors de la boule ne fait rien (pas de secousse) ; `src/page.html` : plus de réglage de recharge.
- `tests/regles.js` : les nouvelles règles (bouclier, trois fois de suite sur 40 parties).

**8 déc. 10 h 02 — VERSION 12 : DANS LE CRISTAL, LES RONDS, LE CORBEAU GÉANT** (R, 9 h 43) — Bible § 18.39.
- **Règles** (`src/regles.js`) : `REG.cristal.ronds` ([x, y, rayon] par quart : le plus petit rond qui couvre tout le sol du quart, calculé sur
  `SOL`) ; `dansRond(x, y, q)` ; `dansPique` = dans un des ronds (`marge` ne sert plus) ; essai : `tests/regles.js` (les ronds couvrent tout leur quart).
- **Le prisonnier** (`src/monde.js`) : `POST` + `passerCristal()` après le rendu (l'image finie recopiée : `copyFramebufferToTexture`, puis
  redessinée : facettes de Voronoï qui décalent l'image, arêtes, reflets, filtre rouge, bords sombres ; `uK` = le cristal qui gagne depuis les bords,
  `uSort` = l'éclat ; `uC` = les cristaux des bords : `cristal-ecran.mp4` détourée (couleur en haut, transparence en bas) puis `cristal-cadre.png`) ;
  réglé dans `majCristal`. `dessin3d-corps.js` : `facettes()` n'est plus appelé.
- **Le rond en pointillés** (le fond) : `rond(q)` (les ronds écrits dans le « shader » depuis `REG`), `anneau(G, q, k)` ; `uCorb.z` = sa progression.
- **Le piqué** : `origine/videos/v12/corbeau-<n>.mp4` (n° 2 = `fontaine-b.mp4` ; la première fontaine ratée : `corbeau-2-rate-terrasse.mp4`,
  l'autre essai : `fontaine-a.mp4`) → `jeu/v9/preparer_v12.py` (chaque image recalée sur la peinture par ECC sur ce qui n'a pas changé ; coupées
  1,2 s avant la frappe ; leurs temps dans `v9/videos.json`) ; `masqueQ` = le rond + 0,8 → 3,6 m ; `AVANT_Q` = 1,05 s.
- **Sons** : `origine/sons/v12/*.mp3` (Epidemic Sound par Higgsfield) → `jeu/sons/corbeau_cristal.py` → `site/son-corbeau-pose.mp3`,
  `son-cristal-prise.mp3`, `son-cristal-casse.mp3` ; `ecrans.js` : ils remplacent `bouclier` / `bouclier-impact` ; `BUS.sourd` (passe-bas sur tout :
  650 Hz dans le cristal, 20 kHz sinon).
- **Essais** : `tests/regles.js verif` et `parties=6` (6 sur 6) ; `tests/cristal.py prisonnier|autre` ; `tests/webkit_cristal.py prisonnier` (0 erreur).

**8 déc. 9 h 20 — VERSION 11 : LE CRISTAL DÉTOURÉ** (R, 9 h 08 : « tout est à moitié transparent, c'est moche… fais juste des détourages et pas
des incrustations en luminance ») — Bible § 18.38 (avec la règle pour tout le jeu).
- **Les images et vidéos** (`origine/videos/v11/`) : `cristal-vert.png` (la cage fermée, sur fond vert, faite d'après l'ancien cristal) ;
  `cristal-forme.mp4` (fond vert uni → la cage : finit sur cette image) ; `cristal-casse.mp4` (part de cette image : fissures 2 s puis éclats →
  fond vert uni) ; `cadre-transparent.png` (le cadre du prisonnier, fait directement sur fond transparent).
- **`jeu/v9/detourer.py`** : le détourage (le vert qui dépasse nettement le rouge et le bleu = le fond ; bord net ; le vert qui déborde retiré ;
  la couleur du bord rendue pleine) → `site/cristal-tenu.png`, `site/cristal-forme.mp4` et `cristal-casse.mp4` (720 × 1440 : couleur en haut,
  transparence en bas), `site/cristal-cadre.png` ; écrit `cristal.image` (taille 2,5 m, hauteur), `cristal.forme`, `cristal.casse` dans
  `v9/videos.json`. `v9/preparer.py` ne fait plus que les piqués.
- **`src/monde.js`** : `matDetoure(tex, pile)` (opaque, vraies couleurs ; `uVitre` : seulement autour du héros, à 55 % ; `uBord` : les éclats qui
  sortent de l'image s'effacent) ; `videosCristal` (forme → image → casse, sur l'horloge du jeu ; l'éclat de la vidéo tombe sur `cr.casse`) ;
  `FX.cDos` (derrière le héros, plein) et `FX.cFace` (devant, la vitre ; les éclats pleins) ; le héros n'a plus de surbrillance (`briller(p, 0)`).
- **`src/cristal3d.js`** : en mode `fissures`, les prismes sont cachés ; reste la lumière (plus douce) et le halo au sol (plus discret).
- **`src/dessin3d-corps.js`** : `facettes()` = seulement le cadre détouré (il se resserre avec le temps, tremble à la fin, s'envole).
- Essais : `tests/regles.js verif` (4 690, aucun souci), `parties=6` (6 gagnées), `tests/cristal.py`, `tests/webkit_cristal.py` (0 erreur).

**8 déc. 1 h 35 — VERSION 10 : LE CORBEAU ET LE CRISTAL EN VIDÉO, SES CRIS** (R, 1 h 07, 1 h 12, 1 h 13 : « digne d'Hollywood… n'hésite pas à générer
des vidéos », « le corbeau… enlève ce truc », « on voit les côtés de la vidéo [de l'aura]… fais une petite transition », « des cris quand il se prend
des dégâts ») — Bible § 18.37. Les règles ne changent pas.
- **Les vidéos** (Seedance 2.5 ; job par job : `origine/travaux-higgsfield-3d.txt` ; brutes : `origine/videos/v10/`) : `jeu/v9/preparer.py` les
  prépare et écrit leurs temps dans `jeu/v9/videos.json` (lu par `src/monde.js` à la construction) :
  - les **piqués** `corbeau-<lanterne|statue|fontaine|arbre>.mp4` (1920 × 824, coupés 1 s avant la frappe) et leur image de référence
    `corbeau-<…>-ref.jpg` (la toute première image : la salle vide) ; calage sur la peinture mesuré (0,2 à 0,4 px : rien à corriger) ;
    `frappe` = le plus grand saut de la part de l'image qui change, `duree` = quand presque plus rien ne change ;
  - le **cristal** : `cristal-forme.mp4` (il jaillit, 720²), `cristal-tenu.mp4` (sa fin, de 3,6 s, à l'endroit puis à l'envers : une boucle),
    `cristal-casse.mp4` ; leur place dans l'image relevée à l'œil (le halo trompe la mesure) → `taille` et hauteur `y` dans la salle ;
  - le **cadre** du prisonnier `cristal-cadre.png` (une image Higgsfield ; son noir rendu transparent : dessinée par-dessus le jeu, une image
    noire ne peut pas « s'ajouter en lumière », elle cachait tout).
- **`src/monde.js`** : `QV` (les quatre piqués), `videosPique` (au plus deux à la fois, 0,55 s avant la frappe : `AVANT_Q`), `masqueQ` et
  `videoQ` dans le fond (seulement ce qui change, seulement sur le quart, fondu de 0,2 à 1,6 m au-delà de la marge) ; `videosCristal`
  (forme → tenu → casse) ; `matEffet(…, bords)` : les bords réglables ; **l'aura (`colonne`) passe par `matEffet`** (plus de rectangle) ;
  les grosses zones et les piqués s'effacent sur les côtés et en bas ; l'avertissement du prisonnier (`uCorb.z`) : veines d'énergie.
- **`src/cristal3d.js`** : `maj(…, fissures)` : à la taille du cristal filmé, faces presque invisibles, sans arêtes : il ne reste que les fissures.
- **`src/dessin3d-corps.js`** : le corbeau dessiné n'est plus appelé (`corbeaux`) ; `facettes()` pose `cristal-cadre.png`.
- **Les cris** : `origine/sons/voix/cris/cris-1.mp3`, `cris-2.mp3` (deux prises de 15 s) → `jeu/sons/cris.py` (trouver chaque cri, écarter ce
  qui n'est pas une voix, couper avec fondus, rendre démoniaque comme `voix.py`) → `site/son-v-aie-1…12.mp3` et `sons/cris.json` ;
  `src/ecrans.js` : `crier()` (≈ 2 coups sur 3 quand il ne parle pas, au plus un toutes les 1,4 s).
- **Essais** : comme la v9 ; plus un grand écran 1920 × 1080.
- **Pas vérifié** : un vrai téléphone, quatre tablettes, les cris à l'oreille.

**8 déc. 0 h 50 — VERSION 9 : LE CRISTAL** (R, 0 h 06 et 0 h 24 : « fabrique-moi la phase 3 avec le cristal », « Vas-y, go ») — Bible § 18.36.
- **Les règles** (`src/regles.js`) : `REG.cristal` (tous les chiffres, (R)/(C)) ; `suite()` fabrique d'abord `cristaux` (hasard à part,
  `rngDe('cristaux|' + partie)`) : quatre cristaux, un prisonnier chacun (`prisonnier`), `t0`, `tenu`, `casse`, `fin`, et leurs `piques`
  (`tA` = ce que voit le prisonnier, `tI` = la frappe, `quarts`) ; les faiblesses, les zones et les boules sautent les fenêtres des cristaux ;
  `cristaux(S, T)` dans le pas de temps (l'enlèvement, les piqués, l'éclat, le retour : événements `cristal`, `corbeauVise`, `corbeau`,
  `cristalCasse`, `rabanRevient`) ; `h.prison` (ni bouger, ni sort, ni saut, ni bouclier, rien ne le touche) ; `quartDe`, `horsQuart`, `dansPique`
  (marge 0,8 m) ; un sort parti pendant un cristal (`tir.cristal`) = un coup juste ; `enPreparation` : pas d'éclairs ; la reprise et `allerC2`
  ne tombent jamais dedans ; mode seul : `crierCorbeau(S, x, y)` (le prisonnier touche le quart), `robotCorbeau`, le robot enfermé crie le quart
  (`S.cris`, `quoi: 'corbeau'`) ; plus de cri de partie pendant un cristal. **La vie de Raban : 25 / 50 / 72** (avant 22 / 45 / 65).
- **La 3D** : `src/cristal3d.js` (le cristal : prismes à six faces, `ShaderMaterial` dos + face, arêtes `EdgesGeometry`, fissures qui apparaissent
  par morceaux, battement avant l'éclat, lumière rose dedans) ; `src/monde.js` : `majCristal` (le cristal, et `uCorb` = les quarts visés,
  l'avertissement chez le prisonnier, la frappe partout, dans le fond : fonction `horsQ` du « shader »), `etatCristal.pres` (Raban monte, rétrécit
  et disparaît ; revient la dernière seconde), le prisonnier flotte au ralenti au centre, la caméra du prisonnier montre toute la salle.
- **Par-dessus** (`src/dessin3d-corps.js`) : `spriteCorbeau` (le corbeau d'énergie peint une fois par pose d'ailes), `corbeau()` (où il est : il sort
  de Raban, tourne, se dédouble, pique, remonte, revient), `corbeaux()` (à 40 % chez les autres), `facettes()` (le prisonnier : facettes au bord,
  fissures qui avancent, tout vole en éclats) ; les tirs vont sur le cristal ; la bulle du robot enfermé montre l'objet du quart (`iconeQuart`).
- **Les sons** (`src/ecrans.js`, `majSons`) : rien de nouveau ; des morceaux des sons v8 calés sur les temps du cristal (`zone-lanterne` pris à 0,72 s
  pour la montée des 4 s, à 4,85 s pour le cri du corbeau ; `bouclier` ; `bouclier-impact` à 1,3 s pour l'éclat ; « Méfiez-vous du corbeau… »).
- **Essais** : `node tests/regles.js verif` (+ les règles du cristal) ; `node tests/regles.js parties=6` ; `python3 tests/cristal.py prisonnier|autre [n]`
  (photos à chaque moment, le temps avancé à la main) ; `python3 tests/webkit_cristal.py prisonnier|autre` (Safari).
- **Pas vérifié** : un vrai téléphone, quatre tablettes, les sons à l'oreille.
- **En discussion, pas construit** : le bouquet final (Bible § 18.36, fin).


**8 déc. 0 h 05 — VERSION 8 : LES SONS ET LA VOIX DE RABAN** (version `1796684702-a0d7`) : les retours de Romain (7 déc. 23 h 31 et 23 h 42).
- **La partie à viser change moins vite à la fin** (R : « à la fin du combat… ça change trop vite les parties à cibler, réduis-moi ça ») :
  `src/regles.js` : 22–27 s au début, puis **18–22 s** (avant 15–20) ; elle ne s'accélère plus après 3 min 30 (avant : jusqu'à 12–14 s).
  Vérifié : `tests/regles.js` (6 parties gagnées, aucun souci).
- **Les sons** (R : « dignes d'Hollywood… toute la durée du sort… en rapport avec ce qui se passe… des fondus comme il faut ») :
  `sons/fabriquer.py`. Des prises professionnelles (Epidemic Sound, par Higgsfield ; liste et identifiants : `sons/sources.txt` ; les
  fichiers bruts ne sont pas dans ce dépôt public, leur licence l'interdit) superposées et **recalées sur les temps du jeu**, avec des
  couches faites ici (grondements qui montent, coups graves, l'écho d'une grande salle de pierre), des fondus partout, des fins qui
  s'éloignent (le son devient sourd en s'éteignant). Sortie : `site/son-*.mp3` (39 fichiers, 5,7 Mo).
  - **chaque grosse zone, de l'annonce jusqu'au reflux (11 s)** : la puissance qui monte (grondement grave, deux montées, crépitements,
    Raban qui gronde) — la même pour les trois, le son ne dit pas où aller — puis le coup de poing au sol, puis ce que montre sa vidéo :
    **la lanterne** : le cri d'un corbeau géant, ses ailes, la salle qui s'embrase ; **la statue** : les piliers de feu et de plasma, puis la
    lave ; **la fontaine** : les tornades qui hurlent, puis le tourbillon ;
  - **la boule (5 s)** : l'énergie qui se charge, l'électricité, un grondement qui monte, le lancer ; puis **l'explosion** (sans bouclier)
    ou **l'impact sur le bouclier** (il encaisse, puis éclate en cristal à 1,45 s, comme à l'image) ;
  - les **éclairs** (4 variantes, plus doux et plus sourds quand ils visent un ami), **mon attaque** (3 s de magie qui se rassemble, puis
    elle part), **touché** (3 variantes), **rebond** (ça ricoche sur l'armure), **le soin**, **le bouclier** (il se lève et bourdonne 5 s),
    **je suis touché**, **la mort**, **le retour**, **pris dans la zone**, **la victoire**, et une **ambiance** sombre en boucle (fondue sur
    elle-même) ;
  - dans le jeu (`src/ecrans.js`, « les sons ») : les zones et la boule suivent l'horloge du combat (si on arrive en route, le son arrive
    en fondu au bon endroit) ; un sort coupé s'éteint en fondu ; la pause éteint tout en fondu et rallume en fondu ; un compresseur évite
    les saturations ; « On reprend » coupe les sons en cours en fondu.
- **La voix de Raban** (R : « des voix générées avec Seedance 2.5 en plus basse qualité vidéo… une grande voix mystérieuse, méchante,
  un peu démoniaque, assez énervé… qu'on comprenne quand il fait sa grosse attaque ou sa méga attaque… des réactions quand il prend des
  coups… par rapport à l'histoire ») : Seedance 2.5 en 480p (seulement le son ; 2 prises de 28–30 s, 6 répliques refaites en 5 s ; travaux
  dans `origine/travaux-higgsfield-3d.txt`), **chaque réplique vérifiée mot à mot par une reconnaissance de la parole**
  (faster-whisper, `sons/transcrire.py`), découpée, puis rendue démoniaque (`sons/voix.py` : plus grave, une deuxième voix une octave
  dessous, du grain, l'écho de la salle). 15 répliques :
  - grosse zone (au début de sa préparation) : « Assez joué ! », « Que tout brûle ! », « Personne ne m'échappe ! », « Le pouvoir
    d'Elyra est à moi ! » ;
  - boule : « Toi ! Tu vas disparaître ! », « Prends ça, misérable ! », « Ma colère va t'écraser ! » ;
  - touché (une fois sur trois environ, au plus une toutes les 7 s) : « Argh ! Misérables ! », « Vous osez me frapper ?! », « Il ne peut en
    rester qu'un ! », « Enfermé pendant mille ans… et vous croyez m'arrêter ?! » ;
  - rebond (de temps en temps) : « Ha ! Même pas mal ! » ; je tombe : « Ha ha ha ! Un de moins ! » ou « Méfiez-vous du corbeau… » ; un long
    silence : « Méfiez-vous du corbeau… » ; vaincu : « Non… NON ! ».
  - écartées : « Des siècles enfermé… » (entendu « des ciels »), « Cette lumière… Elyra vous aide ?! » (deux essais incompréhensibles),
    « … pas maintenant » (le mot ne se comprenait pas, et un essai sonnait comme un gros mot).
  Pendant qu'il parle, le reste baisse de moitié, puis remonte en fondu.
- Démo à écouter : `origine/sons/Demo sons combat Raban.mp3` (1 min 30, `sons/demo.py`).

**22 h 41 — VERSION 7** (version `1796679689-5a03`) : les retours de Romain (22 h 14, 22 h 28, 22 h 31).
- **L'ordinateur rame toujours** (R : « dès qu'il fait un gros sort, tout rame… il n'arrive plus à rattraper » ; Windows + Chrome ; le flou :
  sur l'ordinateur seulement ; l'iPhone est fluide et net). Ce qui pèse : la vidéo de la zone (2880 px) envoyée à la carte graphique à chaque
  image de la vidéo — sur certains Windows, Chrome le fait lentement ; et le jeu **recalait la vidéo par des sauts** quand elle traînait,
  ce qui la refaisait décoder depuis l'image clé et la faisait traîner davantage (le « n'arrive plus à rattraper »). Corrigé :
  - **plus aucun saut en pleine lecture** : si la vidéo traîne, elle accélère un peu (jusqu'à ×1,25), si elle est en avance, elle ralentit ;
  - **trois finesses** pour les zones (2880, 1920, 1280 px ; `v7/preparer_niveaux.py`) : on charge la 1920 ; **au chargement, un essai de
    1,2 s** mesure combien de millisecondes il faut pour envoyer une image de la vidéo à la carte graphique et si la vidéo suit en temps réel
    (≤ 4 ms et ≥ 85 % : la 2880 se charge en arrière-plan ; > 9 ms ou < 60 % : la 1280) ; **pendant le combat**, si une zone tombe sous
    30 images/s ou que sa vidéo traîne de plus d'une demi-seconde, les suivantes passent à la finesse en dessous ; `?zones=0|1|2` dans
    l'adresse impose une finesse (essais) ;
  - la **finesse de l'écran** ne baisse plus à cause d'une zone (c'est la vidéo qui a ses finesses) et **remonte** quand ça va bien
    (6 s au-dessus de 56 images/s ; si elle retombe dans les 20 s, on ne réessaie plus ce niveau) : avant, une fois baissée elle restait
    basse → tout flou sur l'ordinateur ;
  - le menu pause affiche aussi la finesse des zones, le résultat de l'essai et la dernière zone (images/s, retard).
  Pas vérifiable ici (navigateur sans vraie carte graphique : l'essai y choisit la 1280, la mécanique tourne sans erreur).
- **L'explosion sans bouclier refaite** (R : « vraiment très très moche, il faut la refaire » ; celle avec le bouclier : « plutôt bien ») :
  l'ancienne ressemblait à une éclaboussure de peinture rose. Trois essais Seedance (1:1, 1080p, 5 s ; `origine/videos/v7/e0–e2.mp4`) ;
  gardée **e2** (job `695a8870`) : une boule de feu rouge-orangé avec son anneau de choc et des braises (e0 : rouge rosé, écartée ; e1 :
  cercle de runes, écartée). `v7/explosion.py` : sans le grand flash blanc (un carré), 0,83 → 4,5 s accéléré ×1,75 (2,1 s), arrondie et posée
  au milieu d'un cadre noir 1,6 fois plus grand (jamais coupée) ; dans le jeu, environ 3 m autour du héros.
- **2 s de plus pour réagir à la boule** (R : « le temps est vraiment trop court… au moins 2 secondes de plus ») : le bouclier est crié
  **4,8 s** avant l'impact (avant : 2,8) ; **le bouclier dure 5 s** (avant : 3), sinon un bouclier levé au cri retomberait avant l'impact
  (les robots aussi). Recharge inchangée (10 s). Vérifié : `tests/regles.js` (6 parties gagnées, aucun souci).

**20 h 02 — VERSION 6** (version `1796670144-3712`) : les retours de Romain (19 h 46, à la voix).
- **Les zones trop floues** (R : « il faut les mettre en meilleure qualité malgré tout ») : les trois vidéos de la v5 agrandies en 4K
  (ByteDance, préréglage aigc, 5026 × 2160 : gardées hors de GitHub, trop lourdes — travaux dans `origine/travaux-higgsfield-3d.txt`),
  réduites à **2880 × 1238**, un peu de netteté (`unsharp` 0,7), CRF 21, une image clé par seconde (`v6/preparer_zones.py`) : 12 à
  16 Mo chacune. Honnêtement : la vidéo d'origine est douce par nature (Seedance sort du 1080p, et la lave bouge) ; l'agrandissement et la
  netteté aident, sans miracle. Le jeu ne montre que les vrais changements (seuil 0,035–0,11 : la 4K agrandie scintille un peu).
- **Fluide sur iPhone, pas sur ordinateur** (R) : un grand écran d'ordinateur en haute définition faisait dessiner jusqu'à 5 millions de
  points par image (un iPhone : 1,3). Le nombre de points dessinés est maintenant plafonné (2,3 millions en belle qualité, puis 1,6, puis 1) :
  un iPhone n'est pas touché ; un iPad ou un ordinateur dessine un peu moins fin. La qualité baisse toute seule dès 50 images par seconde
  (avant : 42). Le menu pause montre maintenant les images par seconde **pendant le combat** (moyenne et plus bas sur 30 s), la taille de
  l'écran, la finesse et la qualité : pour savoir ce qui se passe sur l'ordinateur de Romain. Pas mesurable ici (navigateur sans carte
  graphique).
- **Plus de tremblement d'écran sur les grosses zones** (R) : ni au coup de poing, ni à la frappe ; le téléphone vibre toujours (1 s si
  touché, un petit coup sinon). **La boule d'énergie fait toujours trembler** (R : « sauf peut-être quand il balance sa boule »).
- **La partie à viser, toute dorée** (R : « plus clair qu'un petit éclair… toute la jambe différente du corps… des petites lueurs dorées…
  Elyra qui donne des indices ») : `src/raban-or.js`. Sur la tablette qui a l'info seulement : tout le membre de Raban devient **or**
  (chaque sommet sait à quelle partie il appartient, par les os qui le font bouger), des ondes de lumière dorée y montent, ses bords
  brillent, son rouge s'éteint, et des **paillettes dorées** flottent autour. Fondu à l'apparition et quand l'info change. Le petit éclair
  dessiné par-dessus (2D) est retiré. Essai : `tests/or.py` (une photo par partie).

**19 h 34 — VERSION 5** (version `1796668435-758c`) : les retours de Romain (19 h 08, à la voix).
- **Trois nouvelles grosses zones, bien rouges** (R : « le rouge que tu as mis, c'est moche… refais 3 nouvelles vidéos bien rouges, encore
  plus folles ») : Seedance 2.5, sur la peinture (première et dernière image = la salle), 21:9, 1080p, 8 s, payées par le cashback
  (`origine/videos/v5/`). **0 la lanterne** : un immense corbeau rouge déploie ses ailes au-dessus de Raban, puis la salle est inondée
  d'énergie rouge (un anneau qui pulse au centre) ; **1 la statue** : des piliers de lumière rouge jaillissent, puis une mer de lave aux veines
  brillantes ; **2 la fontaine** : trois tornades rouges, puis une mer rouge qui tourbillonne. Chacune a ses temps (mesurés,
  `v5/zones.json`) : l'énergie jaillit vers 2,0–2,25 s, le sol est couvert vers 3,75–4 s (la frappe), elle repart vers 6,7–7 s
  (`ZONES_T` dans `src/monde.js`). Calage contrôlé sur zoneB : écart < 0,5 px. La vidéo est montrée **telle quelle** (la « repeinture »
  rouge de la v4 est retirée). Le haut de la vidéo s'efface doucement dans le ciel (les tornades et les ailes ne sont plus coupées net).
  Le modèle n'épargne pas toujours l'endroit sûr : c'est le jeu qui le garde intact (comme avant).
- **Le ralentissement** (R : « un énorme bug… tout est ralenti… pas en dessous de 30 images ») : les vidéos de la v4 faisaient 2880 px
  (agrandies en 4K puis réduites) : chaque image était lourde à décoder et à envoyer à la carte graphique. Maintenant **1920 × 824**, une
  image clé par seconde (`-g 24` : se recaler ne coûte presque rien), ~4 Mo chacune ; la boule, l'explosion et l'impact sur le bouclier
  réencodés pareil. Le jeu ne recale plus la vidéo à chaque image (au plus toutes les 2 s, si elle s'écarte de plus de 0,6 s), et au
  chargement les vidéos sont préparées **l'une après l'autre** (avant : toutes en même temps). Pas mesuré sur un vrai iPhone.
- **Trouvé et corrigé : la salle devenait rose pendant la préparation des gros sorts.** L'effet « les fissures rouges s'allument » prenait
  aussi tout ce qui est orangé dans la peinture (l'arbre, la fontaine, les allées dorées, les lanternes) : il ne prend plus que le vrai
  rouge, autour du cristal. Et la statue, la fontaine, la lanterne ne rougissent plus que quand l'énergie couvre vraiment le sol (avant :
  roses dès le début de la vidéo), en rouge plus profond.
- Les premières images de référence (pour ne montrer que ce qui change) passent en taille réelle (1920 px) : moins de petits points qui
  scintillent avant l'éruption.
- Essais : `tests/etapes.py` (nouveau : `LIEU=0|1|2` pour choisir la vidéo), `tests/webkit.py` (les 7 vidéos prêtes, aucune erreur).

**18 h 53 — VERSION 4** (version `1796666023-aeb1`) : les retours de Romain (18 h 26, à la voix).
- **Raban ne flotte plus** (R, « traque ses pieds pour le fixer au sol ») : `mesurerPieds()` / `poserPieds()` dans `src/monde.js` — au repos,
  on mesure la hauteur de ses orteils au-dessus de la semelle et le milieu de ses pieds ; à chaque image, après l'animation, tout Raban est
  remonté ou descendu pour que son pied le plus bas touche le sol, et décalé pour que le milieu de ses pieds reste en place.
- **Les ailes** (R : « elles bug… elles tremblent dans tous les sens ») : deux formes — au calme, **à moitié fermées** (elles tombent
  derrière lui comme une cape de plumes) ; quand il prépare et lance un gros sort, **grandes ouvertes** (passage en un peu moins d'une
  demi-seconde) ; un battement lent à vitesse fixe. Le tremblement venait d'une vitesse de battement qui changeait avec la préparation
  (le mouvement sautait) ; le scintillement, de plumes qui se croisaient en écrivant la profondeur : elles sont maintenant dessinées dans un
  ordre fixe.
- **Les effets autour de lui** (R : « au lieu de les faire accélérer… tu les fais juste grossir ») : rubans, volutes, étincelles, cercle de
  runes : même vitesse tout le temps ; ils grossissent quand il prépare.
- **Les vagues plus nettes, et du rouge de Raban** (R : « un peu flous… un peu roses ») : les trois vidéos agrandies en 4K (ByteDance,
  préréglage « aigc ») puis réduites à 2880 px (avant : 2206 px, plus compressées) ; dans le jeu, l'énergie est **repeinte dans le rouge
  de Raban** selon sa clarté (creux cramoisis, crêtes rouge orangé), avec un peu plus de netteté. Calage inchangé (écart < 0,03 px).
- **L'explosion sans bouclier plus rapide** (R) : 1,6 fois plus vite (1,9 s).
- **L'impact sur le bouclier** (R : « régénère une vidéo… un bouclier invisible… que la particule vienne s'écraser sur le bouclier ») :
  trois essais Seedance (`origine/videos/v4/bouclier-a|b|c.mp4`) ; gardé le **b** (le seul bien dans le cadre : un dôme sur lequel le
  liquide rouge s'écrase, coule et s'égoutte) ; **on n'en garde que l'énergie** (`v4/energie_bouclier.py` : le verre gris disparaît, le
  liquide devient de l'énergie rouge lumineuse) ; posé exactement sur notre dôme bleu ; le bouclier tient pendant que l'énergie coule
  (1,4 s), se fendille, puis éclate. Écartés : le **a** (une bulle qui remplit le cadre), le **c** (un éclair qui remplit tout le cadre).
- Corrigé : après un bouclier, l'explosion s'affichait aussi ; un bouclier cassé pouvait revenir tout seul.

**15 h 44 — VERSION 3** (version `1796654633-94c8`) : les retours de Romain (15 h 10, à la voix : « c'est toujours aussi moche » ;
les personnages : la bonne échelle).
- **La caméra suit le héros et zoome un peu** (R, « comme sur l'autre jeu », l'essai en vraie 3D) : `cadrer()` dans `src/monde.js` ;
  Raban reste toujours en entier (sa tête sous sa barre de vie), le héros ne descend pas sous les 4/5 de l'écran ; zoom jusqu'à 1,4 ×
  quand il s'approche de Raban (au départ, environ 1,2 × sur un iPhone).
- **Raban plus impressionnant, côté corbeau** (R) : `src/raban-aura.js` — des ailes de corbeau (19 plumes noires par aile, liseré
  d'énergie rouge) qui battent et s'ouvrent quand il prépare ; six filets d'énergie qui tournent autour de lui ; des plumes noires qui
  tombent ; un cercle de runes rouges au sol ; l'énergie aspirée du sol vers lui quand il prépare ; son enveloppe rouge moins forte
  (on voit son manteau). Plus près (y = 8) et plus grand (jusqu'à 2,8).
- **Un gros sort à la fois, avec une longue préparation, des éclairs entre** (R, « tu n'es pas obligé de respecter le timing ») :
  `suite()` dans `src/regles.js` — après 30 s des grosses zones, après 60 s zones et boules mêlées (jamais trois pareils de suite),
  séparés par 9 à 12 s d'éclairs au début, 3,5 à 5,5 s vers 3 min 30 ; la zone : 6,5 s de préparation (c'est aussi l'annonce du
  villageois) ; la boule : 5 s (le bouclier se crie 2,8 s avant) ; pas d'éclairs pendant qu'il prépare. Règles vérifiées :
  `node tests/regles.js verif` (5 692 vérifications), 6 parties de robots gagnées.
- **La grosse zone : trois vidéos, une par endroit sûr** (R) : Seedance 2.5 sur la peinture (`v3/brut/`, jobs dans
  `origine/travaux-higgsfield-3d.txt`) : la lanterne = une vague de plasma qui inonde la salle ; la statue = des geysers d'énergie et
  des rivières ; la fontaine = un tourbillon. Même cadrage au pixel que la v2 (écart < 1 px). **On ne montre de la vidéo que ce qui
  change** (sa différence avec sa première image) : plus de voile. **Le voile blanc venait d'une erreur** : three.js ne décode pas les
  couleurs d'une vidéo dans nos propres « shaders » (il ne le fait que dans ses matériaux) ; on les décode nous-mêmes maintenant.
  **Plus rien ne montre l'endroit sûr avant la frappe** (plus de rond jaune) : seul un villageois le dit ; au moment où l'énergie
  arrive, le marbre de l'endroit sûr reste intact, bordé d'énergie qui bouillonne. Raban : il se concentre (« Charged_Spell_Cast »
  tenu), le sol rougit dans les fissures, l'énergie est aspirée vers lui, puis il frappe le sol (« Charged_Ground_Slam ») : l'énergie
  jaillit (2 s dans la vidéo), la salle est couverte à la frappe (3 s), ça dure jusqu'à 7 s.
- **La boule d'énergie en étapes** (R) : `boule.mp4` (job `d662e791`, 0,8 → 7,4 s accélérés à 5 s) : des filets qui tournent, se
  resserrent, un cœur blanc, la boule de plasma qui rayonne — **tout dans le cadre** (vérifié au bord de l'image) ; elle grossit dans sa
  main ; la lumière monte au sol sous lui ; puis elle file en 0,3 s. **L'impact est posé là où était le héros** (il ne le suit plus) :
  sans bouclier, l'explosion (`explosion.mp4`, job `fde01e62`, adoucie sur les bords) et une onde au sol ; avec, le bouclier encaisse.
- **Le bouclier de runes** (R, « comme le bouclier du Sage de l'enquête 3 ») : `src/bouclier3d.js` — un dôme bleu en 3D posé sur le
  héros (le mien et ceux des amis), hexagones qui montent, les six runes du Sage qui tournent autour, un anneau en pointillés au sol,
  des runes qui s'envolent quand il se lève ; touché par la boule : un éclat, une onde, des fêlures, puis il éclate en éclats bleus.
- **Vibrations** (R) : touché par une grosse attaque : 1 s de vibration et une forte secousse ; évitée : un tout petit « tic ».
  `navigator.vibrate` (Android) ; **sur iPhone, une page web ne peut pas vraiment vibrer** : on essaie le petit « tic » de Safari 18
  (une case à bascule), répété pour la longue — à vérifier sur son iPhone.
- Essayées et écartées : la vidéo de la boule n° 1 (`a3afa2fb` : la spirale touchait les bords), l'explosion n° 1 (`a0599e81` : un
  anneau au sol coupé par le cadre), le bouclier filmé (`ca1435d2` : une bulle qui remplit tout le cadre), le tourbillon de fumée à ses
  pieds (`c43eea4f` : il voilait l'image).
- Essai image par image : `tests/etapes.py` (zone : préparation, poing, frappe, vague ; boule : filets, prête, lancée, impact sur un
  ami avec bouclier ; mon bouclier ; à terre).

**14 h 47 — VERSION 2** (version `1796651251-0506`) : les corrections de Romain (14 h 14, à la voix : « il n'y a rien qui va »).
- **Les personnages presque deux fois plus petits** (R) : héros et villageois à 0,55 (`ECH` dans `src/monde.js`) ; leurs vitesses
  d'animation suivent ; tout ce qui les entoure (bouclier, cercles, bulles) aussi (`V.T` = 0,6 × pixels par mètre).
- **Raban en entier, le plus grand possible** (R) : il vole (0,6 m) devant le cristal (y = 7,5, avant 4,5 : plus près, donc plus grand) ;
  `placer()` règle sa taille pour que le haut de sa tête passe juste sous sa barre de vie (sur un iPhone 16 Pro couché : 1,63, environ
  135 px de haut) ; bras et jambes un peu écartés (rotation des os après l'animation) ; **toucher Raban n'importe où donne la partie la
  plus proche du doigt** (dans sa silhouette élargie). Limite honnête : sur téléphone, ses parties sont à 25-30 px les unes des autres.
- **Un geste pour chaque attaque** (R) : à chaque éclair, il tend la main droite (« mage_soell_cast_7 », la main en avant à 1,1 s, calée
  sur le départ de l'éclair ; l'éclair part toujours de cette main) ; la grosse zone : il se concentre (0,7 s), lève le poing et frappe
  le sol (« Charged_Ground_Slam », le poing au sol à 1,9 s = la frappe) ; la boule : il la forme entre ses mains et la pousse
  (« mage_soell_cast_3 », ralenti : la poussée tombe 0,25 s avant l'impact).
- **Pas d'éclairs pendant qu'il prépare** (R) : 2,7 s avant une zone ou une boule, jusqu'à 1 s (zone) ou 0,6 s (boule) après (`PREPA`,
  `enPreparation()` dans `src/regles.js`).
- **La grosse zone en vidéo de toute la salle** (R) : `vagues.mp4` (Seedance 2.5, `069881e7`, faite à partir de la peinture, recalée au
  pixel : `origine/videos/zoneB-calage.json`), des vagues et des dômes d'énergie qui sortent du sol de partout ; **elle remplace la
  peinture partout sauf sur l'endroit sûr**, qui reste calme, cerclé d'or ; elle commence 3,7 s avant la frappe pour que son plus fort
  (image 88) tombe dessus. (C) une seule vidéo pour les trois endroits sûrs : l'endroit sûr est découpé par le calcul.
- **La boule d'énergie** (R, « comme Dragon Ball Z ») : une boule tourbillonnante (`boule.mp4`, `803d33ec`, sur fond noir : le noir est
  retiré) grossit entre ses mains 2,35 s ; on ne sait pas sur qui elle va ; puis elle file en 0,25 s, avec une traînée, sur un seul héros
  et éclate en dôme d'énergie (`dome.mp4`, `731e8e61`). Plus de rayon dessiné, plus d'éclat sur fond noir.
- **À terre** (R) : plus de noir et blanc ; le héros tombe (« Knock_Down ») et reste au sol 15 s (avant 10) avec un compte à rebours
  au-dessus de lui ; tout continue autour (Raban, les éclairs, les robots, la barre de vie) ; puis il se relève (« Stand_Up2 »).
- **Rien ne se charge pendant le combat** (R, « c'est toi qui gères ») : modèles, peinture et vidéos sont téléchargés entièrement avant
  (le bouton ▶ affiche « ⏳ NN % » et attend ; `window.TAILLES`, écrit par `construire.py`) ; les vidéos sont gardées dans la tablette.
- (C) la boule n'arrive jamais pendant qu'il prépare une zone : au moins 3,3 s avant et 3,5 s après (avant : 0,9 s).
- Corrigé au passage : la lumière rouge de Raban n'était pas allumée ; la partie qui bouge sur Raban faisait planter le dessin.
- Supprimés : `eruption.mp4`, `impact.mp4`, les jaillissements. Essai image par image : `tests/etapes.py` (le temps du jeu figé et
  avancé à la main).
- **Pas encore** : les sons (R : « on verra plus tard »).

**14 h 02 — version 1.1** : Romain (13 h 58) : « un énorme bug qui a tout aplati », injouable (sur son iPhone). Pas reproduit (WebKit, le
moteur de Safari, couché ou debout : l'image est juste). Cause la plus probable : le téléphone tourné après l'ouverture de la page ; sur
iPhone, la taille de l'écran donnée à ce moment peut être encore l'ancienne (debout) → toute l'image écrasée. Corrigé : la page prend la
taille réelle de la toile et se recale à chaque image si elle change (`ecrans.js`) ; le fond ne dépend plus de la taille interne de l'image
(`monde.js`). **À confirmer par Romain** ; sinon, il faut sa capture d'écran. Essais : `tests/webkit.py`, `tests/tourner.py` (WebKit).

Demande de Romain (7 décembre, à la voix, 10 h 48 – 10 h 50) : Raban en forme de combat (énergie, il vole, très menaçant) ; « les quatre
héros en 3D (normalement on les a) » ; « les villageois principaux des enquêtes 1, 2, 3 » en 3D d'après leurs images du jeu ; « tu
m'animes tout ça, tu fais les lumières, tu me les intègres dans le décor » ; « les 4 jeux en synchronisé, comme on en avait parlé, avec
de jolis effets » faits en vidéo avec Higgsfield (« les zones qu'il fait exploser ») ; « toute la phase 3 […] je te ferai mes corrections
après. Allez au travail. » Puis (11 h 10) : « Tu peux publier sur GitHub quand tu veux. »

## Ce que c'est
- **Les règles sont celles de la maquette v4** (`../phase3-essai/`, Bible § 18.19), reprises telles quelles : les deux combats (le premier
  perdu au tambour, le film du village, le gros bouton jaune GO, le deuxième), la partie faible commune montrée sur une seule tablette,
  le rebond (15), les éclairs, les grosses zones annoncées 6 s avant avec un seul endroit sûr, la méga attaque et le bouclier, le code des
  quatre symboles, « On reprend », les quatre tablettes calées sur le même numéro (aucun réseau), le mode seul avec trois robots.
- **Ce qui change** : tout se voit en 3D, dans la salle peinte (la salle du Pisteur explosée, avec un ciel ajouté au-dessus) :
  - **la caméra** est celle de la peinture (`jeu/outils/camera.py` : focale 4 800 px, plongée 26°, hauteur 6,8 m, trouvée sur le sol
    peint : la bande d'or du milieu, les lignes qui fuient, le cercle d'or) ; un pas des règles = un mètre ; x = X + 12, y = Z + 24 ;
  - **le sol où l'on marche** : un contour tiré de la peinture (`SOL` dans `src/regles.js`) ; les trois endroits sûrs = **la lanterne**
    (à gauche, dans le temple), **la statue d'Elyra** (la statue cassée, à droite), **la fontaine** (devant à droite) ; (C) chacun a sa
    taille (`r`, `sur`) ;
  - **les quatre héros** : les modèles de l'essai en vraie 3D (Barde, Pisteur, Sage, Alchimiste) et leurs mouvements (course, marche,
    saut, projeté) ; l'attaque et le soin jouent un geste de la bibliothèque, calé sur les 3 s (2 s pour le soin) : le geste avance avec la
    charge et la main lâche le sort au moment où il part ; mes trois amis suivent et font leur geste d'attaque de temps en temps ;
  - **le villageois de ma tablette** (C) : Gaspard pour l'Alchimiste, Mélusine pour le Barde, Tim pour le Pisteur, Odette pour le Sage ;
    il court vers l'endroit sûr, fait de grands signes (« Wave_for_Help ») quand il montre sa bulle ; **la bulle montre le vrai objet**
    (la découpe de la lanterne, de la statue ou de la fontaine dans la peinture) ;
  - **Raban**, 3,5 m, flotte au-dessus du cristal éclaté : son modèle (Tripo) en forme d'énergie (une double enveloppe rouge qui brille sur
    les bords, des volutes qui tournent autour de ses mains, ses pieds, sa tête, son torse, la colonne d'énergie filmée derrière lui, une
    lumière rouge par-dessous) ; ses gestes : il lance ses sorts (« mage_soell_cast ») pendant le combat, il charge (« Charged_Spell_Cast »)
    avant une grosse zone ou une méga attaque, il frappe le sol (« Angry_Ground_Stomp ») au moment de la zone et pendant le tambour, il
    encaisse (« Hit_Reaction ») quand un sort porte ; il suit mon héros du regard ; ses six parties à toucher suivent ses os ;
  - **la grosse zone** : pendant l'annonce, les fissures rouges peintes s'allument et courent depuis le cristal ; puis la vidéo d'éruption
    (Seedance, faite à partir de la peinture, recalée au pixel : `origine/videos/eruption-calage.json`) ; à la frappe, des jaillissements
    d'énergie (la vidéo d'impact, trois copies décalées) partout sur le sol sauf à l'endroit sûr, cerné d'or ; le sol rougit ;
  - **la méga attaque** : le rayon de Raban et l'éclat filmé sur le visé ; **les éclairs** de sa main au héros ; **le bouclier** : la bulle
    d'hexagones, dorée (la pierre du village) ;
  - **la mort** (C) : on voit d'abord ce qui nous a tués (0,9 s), puis le noir et blanc et plus que le décor (R) ;
  - **le film du village** : tout le village accourt en 3D (Odette, Gaspard, Mélusine, Tim, Victor) vers les héros, la lumière de la pierre.
- **Les objets qui passent devant les personnages** : la statue d'Elyra, la fontaine, la lanterne (`occ.py` : contours tracés à la main sur
  la peinture, posés à la profondeur de leur pied). **Pas l'arbre** (presque hors du sol où l'on marche).

## Les modèles (Higgsfield / Tripo, environ 330 crédits : rigging 25 × 8, Tripo 6 × environ 20)
- **Raban** : la planche 552fa05d → 4 vues → Tripo multivues (`1cb380ed`) → tourné face à nous → 5 mouvements (`origine/travaux-higgsfield-3d.txt`).
- **Les villageois** : leurs images du jeu (`Persos.pnj`) → une planche 3 vues dans le style des héros (Nano Banana 2.1 : Gaspard
  `b4e9d7d9`, Mélusine `1f2cbbcc`, Odette `4ad12db3`, Tim `c8240f67`, Victor `815b5b8b` ; `origine/villageois/`) → 4 vues → Tripo
  multivues → allégés à 30 000 triangles (`jeu/outils/preparer-rig.mjs`) → articulés avec 4 mouvements chacun (attente, marche, course,
  appel). Mimi (le chat d'Odette) et le chien de Tim ne sont pas faits.
- `jeu/outils/base-web.mjs` (images en WebP 1024), `heros_anim.mjs` (le mouvement seul), `englb.py` (le .glb en base64 dans un .json :
  la page Claude ne sert pas les .glb) → `jeu/site/`.

## Les vidéos (Seedance 2.5, payées par le « cashback » : 0 crédit)
- `eruption.mp4` (`ecd8f6ae`, à partir de la peinture, 21:9) ; `impact.mp4` (`c6592def`, éclat rouge sur fond noir) ; `colonne.mp4`
  (`cc8c8cc5`, colonne d'énergie rouge en boucle, sur fond noir).
- **Le ciel ajouté** (Nano Banana 2.1 en retouche avec masque, `d97a57a9`, gardé ; l'autre, étoilé : `4cf78c00`) : 883 px au-dessus de la
  peinture (`origine/ciel/composer.py` : la peinture gardée pixel pour pixel, seule la bande du haut vient du résultat, recalée, fondu de
  50 px) → `origine/salle-phase3-avec-ciel.jpg`. Sans lui, Raban sortait de l'écran par le haut.

## Les fichiers (`jeu/`)
- `src/regles.js` : les règles de la v4, avec la salle explosée (le sol, les lieux, Raban) ; `src/pilote.js`, `src/effets.js`, `src/ecrans.js`,
  `src/page.html` : repris de la v4 (petits changements marqués « 7 déc. ») ;
- `src/monde.js` : **le monde en 3D** (three.js) : la peinture et ses effets (une seule passe : fissures, éruption, frappe, noir et blanc),
  les découpes, les personnages, Raban et son énergie, les jaillissements ;
- `src/dessin3d-tete.js` + `src/dessin3d-corps.js` : ce qui se dessine par-dessus (éclairs, attaques, bouclier, réticule, partie qui bouge,
  bulle, haut de l'écran) ; `construire.py` y ajoute des fonctions reprises telles quelles de la v4 (`src/dessin.js`).
- **Refaire la page** : `cd jeu/outils && npm install && cd .. && python3 construire.py` → `jeu/site/index.html` ; publier tout `jeu/site/`
  avec `publish_files` sur l'identifiant ci-dessus (`base_version` = la version en ligne).
- **Essais** : `python3 tests/voir.py <debut 1|2|3> <héros> <secondes…>` (photos) ; `python3 tests/zone.py <héros>` (une grosse zone en vrai temps).

## Vérifié / pas vérifié
- Vérifié (navigateur sans écran, sans carte graphique) : tout charge en 1 s en local, aucune erreur ; les deux combats, le tambour, le film
  du village, une grosse zone (annonce, éruption, jaillissements, endroit sûr cerné d'or), le noir et blanc ; les règles tournent (node).
- **Pas vérifié** : un vrai téléphone (la vitesse ! le moteur sans carte graphique fait 4 à 5 images par seconde, ça ne dit rien d'un
  iPhone) ; le poids de la page (37 Mo : à surveiller en 4G) ; les quatre tablettes ensemble ; les attaques des héros vues de près ; le
  rayon de la méga attaque.
- **Choix de Claude qui attendent Romain** (C) : les trois repères (lanterne, statue d'Elyra, fontaine — l'arbre reste un décor) ; un
  villageois par héros ; la taille de Raban (3,5 m) ; la vitesse des héros (4 m/s) ; 0,9 s de couleur avant le noir et blanc.
- **Pas fait** : l'acide (abandonné en v4) ; des sons à part pour Raban ; l'arbre devant les personnages ; Mimi et le chien.


---

# La phase 3 contre Raban — la salle, Raban et Elyra (6 décembre 2026, à partir de 16 h 54 ; 2ᵉ tour à 18 h 10 ; 3ᵉ tour à 19 h 35 ; 4ᵉ tour à 20 h 20 ; 5ᵉ tour le 7 décembre, 10 h 20)

Demande de Romain (par écrit, 16 h 54) : « On va commencer à pouvoir attaquer la phase 3. Travaille avec Higgsfield pour générer la
salle et tout ce dont tu as besoin. »

**Rien n'est construit.** Ce dossier garde les propositions d'images (Higgsfield, compte de Romain, 6 000 crédits au départ).
**Rien n'est choisi** : on attend Romain. **Les tours 1 et 2 (images 1 à 13) sont REFUSÉS par Romain (19 h 27) ; seul compte le 3ᵉ tour (images 14 à 26)**, tout en bas.

## Ce qui a guidé les images (Bible)
- **Le boss est Raban** (§ 18.2, § 18.22, une ligne ⚠️ en tête des § 18.5, 18.16, 18.20) : un corps de cristal à peu près humain, un
  visage que personne ne reconnaît, des **ailes de corbeau** ; son énergie est **rouge** (celle d'Elyra est dorée). Les maquettes de la
  phase 3 (§ 18.16 à 18.20, `../phase3-essai/`) ont été faites pour Grosbec de lumière : leurs mécaniques restent tant que Romain n'a
  rien dit d'autre (§ 18.22, point 3, question 7 : ce qu'on garde pour Raban).
- **La salle** (maquette v4, `../phase3-essai/LISEZ-MOI.md`, « Comment on joue ») : vue d'en haut, en biais, sur tout l'écran ; le boss
  au fond ; **la lanterne à gauche, la statue cassée à droite, la fontaine devant** (les trois repères des endroits sûrs, choisis par
  Romain : des éléments de décor différents, pas des couleurs ; le rocher refusé).
- Le style : la place de nuit de Romain (`../essai-3d/origine/nuit/place-vide.jpg`, envoyée sur Higgsfield : média
  `75f51852-80b8-4782-acbf-1b3a449827c9`).

## Les propositions (`origine/propositions/`)
| N° | Quoi | Modèle | Job | Taille |
|---|---|---|---|---|
| 1 | **Le cœur du temple** : salle ronde, la prison de cristal de Raban brisée au fond, Elyra en statue de cristal à genoux à côté ; sol immense | GPT Image 2.6, 4k, high, 21:9 | `e3eceadd-1cf4-4cde-8d3e-479594f8d3c4` | 3840 × 1648 |
| 2 | Le cœur du temple, autre version (vue plus basse, moins de sol) | Nano Banana 2.1, 4k, réflexion haute | `8c42bd71-5515-4d18-95c0-55419e557935` | 6336 × 2688 |
| 3 | **La place de la phase 2, après la catastrophe** (porte du temple éteinte, fumée noire, fissures rouges) — **cadrage gardé** : moins de 3 px d'écart avec `place-vide.jpg` (la caméra de la place de nuit resservirait) | Nano Banana 2.1, retouche de la place | `a52ccc5c-5515-44f4-ac77-684ae96b2316` | 6336 × 2688 |
| 4 | La place, autre version (cadrage un peu étiré : 9 à 12 px d'écart sur les côtés) | Nano Banana 2.1 | `54725c57-48b3-47c4-801a-65851df37141` | 6336 × 2688 |
| 5 | **Raban, le sorcier de cristal** : corps de cristal fumé, veines rouges, couronne d'éclats, robe de cristal, grandes ailes de corbeau | Nano Banana 2.1, 2k (référence : le colosse `ac7fc064-…`) | `8c0cb90e-167e-4715-ba32-4d28746105e6` | 2752 × 1536 |
| 6 | Raban en homme-corbeau (crâne à bec) — **ressemble à un golem** (il a pris les bandes de bronze de la référence) | Nano Banana 2.1, 2k | `5934ac65-b00d-40d1-a4c7-bd73abc446b0` | 2752 × 1536 |

Adresses : `https://d8j0ntlcm91z4.cloudfront.net/user_35vaYojccOzTAhEZaveVaQbGX3G/hf_20261206_<heure>_<job>.png`.

## L'avis de Claude (donné à Romain)
- **La 1** : la plus logique pour l'histoire (on se bat là où Raban vient de sortir ; on voit ce qu'a coûté la défaite d'Elyra) et la
  plus belle ; le sol est grand, bon pour courir. **Risque** : deux statues (Elyra au fond, la statue cassée à droite) : « la statue ! »
  peut prêter à confusion. Idée : la même salle pourrait servir à la phase 2 du Pisteur (salle provisoire, à refaire par Higgsfield),
  avec le cristal encore entier et Elyra debout.
- **La 3** : la caméra est déjà réglée (moins de travail) ; mais on s'y est déjà battu en phase 2.
- **Raban** : la 5 colle à la Bible ; la 6, non.

## La suite (rien sans son go)
1. Son choix de salle et de Raban (ou ce qu'il veut changer).
2. La salle choisie en grand et propre (sans les défauts), puis la même **vide** (sans les repères) pour les découper façon Hades ;
   la caméra calée sur la peinture.
3. Raban : planche face / profil / dos, puis modèle 3D (Higgsfield / Tripo) et ses mouvements — avec son go.

## 2ᵉ tour (18 h 10) : ce que Romain a dit, à la voix, en réponse aux questions (vers 18 h 05)
Il n'a choisi ni salle ni Raban dans le 1ᵉʳ tour. Ses mots (résumés) :
- **Il nous manque Raban, Elyra et la salle du temple : on les génère.**
- **Raban** : un **homme de cristal**, avec un **habit à plumes en forme de corbeau** ; son habit et sa peau sont **un peu changés en
  cristal** ; **une lumière un peu rougeâtre**.
- **Elyra** : pareil, **une grande alchimiste changée en cristal** ; **il se dégage d'elle une lumière un peu dorée**.
- **Le temple** : partir de **l'image de la phase 2 du Pisteur** (`../phase2-pisteur/salle/peinture/higgsfield-seedream-f934135b.png`,
  job `f934135b-2579-4e48-b4cc-1e39e2817423`, faite par l'autre conversation à 17 h 20) : **marbre blanc, dorures en or, cristal un peu
  blanc**.
- **« Fais-moi des propositions »**, avec **l'esthétique du Pisteur, l'effet 3D** (référence envoyée : `../essai-3d/origine/pisteur-image-a.jpg`,
  média `934e491f-1b19-43c0-bedb-b7365a333a5e`).

| N° | Quoi | Modèle | Job |
|---|---|---|---|
| 7 | **Le temple, grande salle ronde ouverte** (colonnes seulement au bord, prison brisée au fond, Elyra en statue, lanterne à gauche, statue cassée à droite, fontaine devant) — le plus grand sol : **recommandé pour la phase 3** | GPT Image 2.6, 4k, high | `0745e60f-b2ee-448e-b55e-e61ccf4f5c26` (3840 × 1648) |
| 8 | **La salle du Pisteur (phase 2) juste après** : même cadrage exact, prison brisée, Elyra statue, bancs et paravents enlevés, statue cassée à la place de la lanterne rouge, fontaine à la place de la balustrade du bas — même salle que la phase 2 du Pisteur ; mais les 8 colonnes encombrent, et il y a 3 statues + Elyra | Seedream 5.5, 4k (retouche) | `81fa6faa-6557-4db0-9c86-c881a4f56528` (4384 × 1872) |
| 9 | La salle du Pisteur, 4 colonnes en moins, grands cercles d'or ; la prison est presque entière (raté) | Nano Banana 2.1, 4k | `6a6a00ea-4626-4a09-9b2b-03155df01a01` (6336 × 2688) |
| 10 | **Raban, manteau de plumes** : homme de cristal fumé, fissures et yeux rouges, grand col et manteau de plumes de corbeau dont les pointes deviennent cristal, lumière rouge au cœur — **colle à sa description** | Nano Banana 2.1, 2k, trois vues | `654c48ea-272f-4808-8872-da162a794308` |
| 11 | Raban, capuche et ailes repliées : visage de corbeau à bec sous la capuche (moins « homme ») | Nano Banana 2.1, 2k, trois vues | `13480b40-1235-433c-bf60-6e2d9822748b` |
| 12 | **Elyra, robe de lumière** : cristal blanc laiteux, lumière dorée de l'intérieur, cheveux de cristal, robe d'alchimiste à larges manches, ceinture de fioles, médaillon d'or ; douce — **la plus « être de cristal »** | Nano Banana 2.1, 2k, trois vues | `73bfd130-c664-48ec-8162-a7b810db319c` |
| 13 | Elyra, manteau d'alchimiste : tresse en couronne, bandeau d'or, manteau brodé, sangles et fioles, bottes ; veines d'or (plus « aventurière ») | Nano Banana 2.1, 2k, trois vues | `773f1de2-87a9-440d-b5cc-b0906dbdba72` |

**L'avis de Claude** : la salle 7 pour la phase 3 (un vrai terrain de boss) ; la 8 si Romain tient à se battre exactement dans la salle du
Pisteur (c'est logique : Raban sort de là), mais il faudra enlever des colonnes et des statues. Raban 10, Elyra 12. Les deux
personnages sont en trois vues (profil, face, dos) dans le style du Pisteur : c'est ce qu'il faut pour en faire des modèles 3D ensuite.
**Les trois statues de la salle 8** et **Elyra statue + la statue cassée** (salles 7, 8, 9) peuvent mêler « la statue ! » : à trancher.

## 3ᵉ tour (19 h 35) — les tours 1 et 2 refusés, la nouvelle direction de Romain (à la voix, 19 h 27)
« Pour moi, on n'a aucun Raban, aucune Elyra et aucune salle. Elles sont pas bonnes. » Puis « Vas-y, fais-moi ça » :
- **Raban reste exactement là où est le cristal** (le milieu de la salle du Pisteur, phase 2) ; **le cristal a complètement explosé** : des
  bouts de cristal, des éclats de verre de cristal tout autour.
- **Deux formes** : **sa forme de cristal normale**, puis **sa forme pleine d'énergie** (il a absorbé Elyra et toute son énergie) :
  surpuissant, **entouré d'énergie rouge** — on voit à l'intérieur sa forme de cristal d'origine, mais **il ne touche plus le sol, il est
  surélevé**, dans **une enveloppe d'énergie rouge qui englobe tout son corps**, avec **des volutes rouges qui gravitent autour de tous ses
  membres**.
- **La tête de cristal doit faire un peu plus peur** : très cristallisée, **des pics au-dessus de la tête** (Romain a cité une série
  connue comme image ; on ne la copie pas).
- **Le manteau** : pas forcément des plumes partout ; à la base, c'est **son habit : un grand manteau noir**, où il avait mis des plumes
  (sans doute pour avoir plus chaud).
- **Elyra** : dans la salle du Pisteur, elle a une aura parce qu'elle **se concentre pour tenir le cristal** ; **sans se concentrer**,
  l'aura se dissipe et on voit **une femme qui ressemble à une alchimiste, toute cristallisée** : pas effrayante, **de jolis cristaux
  blancs, avec une petite lumière** ; **on reconnaît bien son visage d'origine, joli, simple** ; **pas de vrais habits en tissu : ses
  habits se sont cristallisés**.
- **La salle** : **la salle du Pisteur (phase 2), exactement la même architecture** ; pour la phase 3, **Raban a tout explosé** : **le
  temple est ouvert, les murs sont explosés** ; dehors, **un beau jardin avec des débris et des cristaux** ; pendant le combat, on pourra
  **sortir dans le jardin**, et **aller de l'autre côté** : **un chemin avec un lampadaire, un début d'arbre** ; il faut sentir que
  **c'était très, très beau** avant l'explosion. **Elyra n'est plus dans la salle** (Raban l'a absorbée) [choix de Claude].

**Comment** : la peinture du jeu de la salle du Pisteur (`../phase2-pisteur/salle/site/fond.jpg`, 4096 × 1749) réduite à 0,70 et posée au
milieu d'une toile 21:9 de 4384 × 1872 (en x = 758, y = 324 ; 2867 × 1224) ; le gris autour = à peindre
(`origine/temple-elargi-canevas.jpg`, média `f4a8230f-2885-4f57-a847-f5a5d92b8495` ; masque `origine/temple-elargi-masque.png`, média
`d7fa5256-9302-4826-9a0e-83ef50049f85` : le tour, les murs de gauche et de droite, le cristal du milieu). Calage mesuré (SIFT +
homographie, la salle d'origine contre chaque peinture).

| N° | Quoi | Modèle | Job | Calage de la salle |
|---|---|---|---|---|
| 14 | **Salle explosée** : murs gauche et droit soufflés, jardin à cristaux à gauche, allée pavée avec lampadaire et arbres à droite, éclats au centre, fissures rouges | Seedream 5.5, 4k | `5d0ded91-8069-4c1f-9d89-7ee8ba5d8125` | **exact (≤ 1 px, 499 points)** |
| 15 | **Salle explosée, la plus belle** : jardin luxuriant (cerisier en fleurs, kiosque, massifs, cristaux) à gauche, allée avec lampadaire et arbre à droite, éclats au sol | GPT Image 2.6, 4k, high | `52d6d415-da76-49d5-94a8-e0665eae23de` | redessinée : 14 à 56 px d'écart, détails changés (à recaler et à vérifier objet par objet) |
| 16 | Salle explosée (Nano Banana, masque) : l'intérieur gardé, mais il a ajouté deux grands murs au bord de l'image (illogique) | Nano Banana 2.1, 4k, masque | `b76b5f92-536e-4f90-a2ea-bb56bb4e30d6` | ~ 20 px |
| 17 | **Raban, forme de cristal** : cristal sombre et fumé, fissures rouges, visage de cristal décharné, yeux rouges, couronne de pics, long manteau noir en tissu, col et épaules de plumes de corbeau, bas et poignets qui virent au cristal | Nano Banana 2.1, 2k, trois vues | `484d470a-7919-440f-9d72-42f82f48c4d6` | — |
| 18 | Raban, cristal pâle bleuté, crâne, cœur rouge, manteau ouvert sur le corps nu de cristal | Nano Banana 2.1, 2k | `05a08bef-2d3c-4884-b2ca-d540036b10d5` | — |
| 19 | **Raban, forme d'énergie** (d'après le 17) : il flotte, bras écartés, enveloppe rouge, volutes autour des membres, cercle rouge au sol | GPT Image 2.6, 2k, high | `3a5d8eb2-604e-4512-8ac1-c640ceb33f83` | — |
| 20 | Raban, forme d'énergie (d'après le 17) : enveloppe rouge qui épouse la silhouette, rubans rouges, pieds au-dessus du sol | Nano Banana 2.1, 2k | `879783a9-cb84-4a68-b98a-23bc9851a332` | — |
| 21 | **Elyra adulte, cheveux longs** : cristal blanc laiteux, petite lumière au cœur, robe d'alchimiste à larges manches, ceinture de fioles, médaillon, tout en cristal ; pieds nus | Nano Banana 2.1, 2k (d'après le 12) | `eef5b3b9-5e68-4dfa-ae02-c01c02f1c214` | — |
| 22 | **Elyra adulte, chignon** : même chose, chignon bas, manteau à col haut | Nano Banana 2.1, 2k (d'après le 12) | `38af2e5a-e17f-4f62-b8cd-d3e265b81cd2` | — |
| 23-26 | Elyra d'après la référence du Pisteur : **elle sort en enfant** (les proportions des héros) — écartées | Nano Banana 2.1 | `b9caf48c-…`, `51a90ac0-…`, `ecdba0ea-…`, `af25aecd-…` | — |

**L'avis de Claude** : salle **14** si l'architecture exacte prime (tout le travail de la salle du Pisteur resservirait, calage parfait) ;
la **15** est plus belle (le jardin « c'était très beau »), mais l'intérieur est redessiné : tout serait à recaler. Une piste : garder la 14
et faire repeindre ses jardins dans l'esprit de la 15 (masque sur le dehors seulement). Raban **17** (forme de cristal) et **19** (forme
d'énergie). Elyra **21** ou **22**. **Points à surveiller** : la salle a été réduite à 0,70 pour voir dehors : il faudra l'agrandir
(upscale) ; Raban 17 est d'un rendu plus réaliste que le Pisteur, très « crâne » ; dans la 14, les deux lanternes, les statues du fond, les
paravents et les bancs sont toujours là (repères des endroits sûrs : à revoir avec Romain, la fontaine et la statue cassée n'y sont pas).

## 4ᵉ tour (20 h 20) — les retours de Romain sur le 3ᵉ tour (à la voix, 20 h 10, avec les images 22, 14 et 17)
- **Elyra (22)** : « on dirait juste une statue » ; **on ne voit pas le côté cristal** ; **pas de couleur** : il faut qu'elle ait **des couleurs**.
- **Raban (17)** : les pics sur la tête font une **couronne** ; il préfère **une extension de sa tête en cristal**, pas des cristaux en
  couronne ; **la couleur différente de sa tête fait bizarre**.
- **La salle (14)** : là où est le cristal éclaté, **c'est là qu'est posé Raban** ; **le cristal devient un peu rouge** (le reflet rouge) ;
  **Raban doit être en haut de l'image** : la caméra est mal placée, **il faut la reculer** ; **pas la même chose des deux côtés du
  temple** : d'un côté **un arbre avec un potager, luxueux, plein de fruits**, de l'autre **plutôt une fontaine** ; **pas de murs de
  séparation : les murs ont vraiment explosé, on peut entrer et sortir** ; **les colonnes aussi doivent être cassées** ; **on doit
  reconnaître la pièce du Pisteur**, mais **ce qui entoure le cristal est vraiment cassé** : **les deux murets à côté du cristal**, **le
  petit mur en U tout détruit (on doit pouvoir passer dessus)** ; **on doit sentir une explosion partie du cristal : tous les débris
  orientés comme si le cristal les avait expulsés**.

**Comment** : la salle 14 réduite à 0,85 et remontée (le socle du cristal passe de y 1061 à y 700 sur 1872) dans une toile 21:9 ; le gris
en bas et sur les côtés = à peindre (`origine/temple-recule-canevas.jpg`, média `8cdfffc7-5a48-4ccf-946f-f87e06b49ac8`).

| N° | Quoi | Modèle | Job |
|---|---|---|---|
| 27 | **Salle reculée, la plus « explosée »** : le temple rasé presque au sol (moignons de murs), colonnes couchées en étoile autour du socle, grande fissure en étoile, éclats rouges ; à gauche un grand arbre à fruits, carrés de légumes, paniers, lanternes ; à droite une fontaine sur une placette ; immense sol devant ; le cristal vers 28 % du haut — **le mur du fond (portes, statues) a disparu** : la pièce du Pisteur se reconnaît au sol (socle, ligne d'or, braseros) | GPT Image 2.6, 4k, high | `75550443-7f5e-46b0-8ad7-6bde447ed18f` |
| 28 | Salle reculée, **la plus reconnaissable** (mur du fond, portes, statues) : colonnes cassées, verger-potager à gauche, fontaine à droite ; mais **le muret en U est intact** et il reste des pans de murs | Seedream 5.5, 4k | `cd791648-1bdd-480a-9aaf-6fa8ba476f72` |
| 29 | Salle reculée : muret en U détruit, colonnes cassées, verger et fontaine ; mais **des murets bordent encore la salle** et il a ajouté des escaliers devant | Nano Banana 2.1, 4k | `4701e666-46c7-42f7-991c-a6248c66265c` |
| 30 | **Raban, les pics sortent du crâne** (même cristal, même couleur que la tête, une crête qui descend derrière) — **corrigé** | Seedream 5.5 (retouche du 17) | `552fa05d-5561-438b-a239-7848ee31e326` |
| 31 | Raban, autre retouche : les pics restent en couronne | Nano Banana 2.1 | `d3c8ec26-8bae-4ffc-91dd-766003975c4a` |
| 32 | **Elyra en vrai cristal, couleurs** : cheveux miel, robe bleu ciel et lavande, ceinture ambre, fioles de couleur, médaillon d'or, petite lumière au cœur, éclats arc-en-ciel | Nano Banana 2.1 (d'après le 22) | `66cfc484-61e9-46a7-84c0-d60d9be9ad16` |
| 33 | Elyra en vrai cristal, cheveux longs châtain doré, robe vert d'eau | Nano Banana 2.1 (d'après le 21) | `c8756948-095c-4e37-92b6-7e1dcbae6848` |
| 34 | Elyra en vrai cristal, très brillante, irisée (presque une aura) | GPT Image 2.6 (d'après le 22) | `836e0380-f689-4771-a60f-d650c9b89984` |

**L'avis de Claude** : salle **27** (c'est celle qui fait le plus « explosion partie du cristal », on sort partout, Raban en haut) ; si
Romain veut reconnaître davantage la salle du Pisteur, y faire remettre des morceaux du mur du fond (les portes). Raban **30**. Elyra
**32** (la 34 brille tant qu'on dirait son aura). La forme d'énergie de Raban (19-20) est à refaire d'après le 30 une fois la tête validée.

## 5ᵉ tour (7 décembre, 10 h 20) — les retours de Romain (à la voix, 10 h 10)
- **La salle 27** (GPT) : **« une sorte de texture dégueulasse que fait ChatGPT, c'est affreux »** ; mais **la disposition est bonne**
  (Raban sera sur le cristal rouge) et **c'est le genre de destruction qu'il veut** ; à changer : **la fontaine au premier plan à droite**
  (elle était au fond à droite), **le potager un peu plus au premier plan** ; **une sortie 4K pour pouvoir zoomer** ; **le sol : qu'on
  reconnaisse bien la salle du Pisteur**.
- **Raban et Elyra : « c'est bon »** — Claude a compris : **Raban 30** (`552fa05d-…`, pics du crâne) et **Elyra 32** (`66cfc484-…`,
  cristal bleu et lavande) ; à confirmer par Romain.
- **Dans le décor de la phase 3 : Elyra en statue**, son cristal **devenu opaque** (« statifiée »), **un peu cassée** par l'explosion.

**Comment** : la 27 repeinte par Nano Banana 2.1 et Seedream 5.5 (références : la 27 pour la disposition, la salle du Pisteur
`f934135b-…` pour le sol et les matières, Elyra 32 pour la statue) ; puis le sol repeint au masque (`origine/masque-salle-reculee-sol.png`,
média `370180b8-d776-4451-ac39-74eeeddc0466`) ; puis la statue au masque (`origine/masque-salle-reculee-statue2.png`, média
`a4fc8e73-8ad7-485a-87a7-7aef81f2a6e0`).

| N° | Quoi | Modèle | Job |
|---|---|---|---|
| 35 | **La disposition voulue** : arbre à fruits et potager (carrés de légumes, citrouilles, paniers) au premier plan à gauche, fontaine au premier plan à droite, textures propres, 6336 × 2688 ; sol encore celui de la 27 ; statue en marbre avec un bras en trop par terre | Nano Banana 2.1, 4k | `4e7930e4-f831-446c-a269-db05a2c5eb44` |
| 36 | Fontaine au premier plan à droite, potager devant à gauche mais l'arbre au fond ; statue avec un bras en trop | Nano Banana 2.1, 4k | `8d798b20-a202-4994-8ae5-edfa394b28ed` |
| 37, 38 | Seedream : textures propres, mais fontaine et verger restés au fond (37 : deux fontaines) | Seedream 5.5, 4k | `f112a7da-…`, `74a31bee-…` |
| 39 | La 35 avec **le sol du Pisteur** : grandes dalles de marbre blanc **en losange**, bande centrale bordée d'or, ligne d'or en travers, **grand cercle d'or à rayons** (mais devant le temple, pas autour du socle) ; statue encore avec un bras en trop | Nano Banana 2.1, 4k, masque | `4c40e760-dd08-4f8f-879a-aa31c6324de7` |
| 40 | Sol du Pisteur mais toute la salle a bougé (socle descendu, statue géante devant) : raté | Nano Banana 2.1 | `cfb21f45-…` |
| 41 | Statue seule sur la 35 : raté (bras en trop) | Nano Banana 2.1 | `367e489c-…` |
| 42 | **La proposition** : la 39 avec **la statue d'Elyra refaite** (à genoux, une main tendue vers le cristal, l'autre sur le genou, fissurée, éclats à ses pieds, plus de bras en trop) — 6348 × 2688 | Nano Banana 2.1, 4k, masque | `ae392669-3001-4ef8-b89b-5b2a41aa8a89` |
| 43 | Variante de statue : mains jointes, tête baissée, tournée vers nous | Nano Banana 2.1, 4k, masque | `9e7cc18c-78e9-4faa-8cc6-12fabbec17a6` |

**Limites connues de la 42** (dites à Romain) : la statue ressemble plus à de la pierre fissurée qu'à du cristal (on voit peu de facettes) ;
le cercle d'or à rayons est devant le temple, alors que dans la salle du Pisteur il entoure le socle ; le sol de la place de devant est lui
aussi devenu du marbre blanc en losange.
