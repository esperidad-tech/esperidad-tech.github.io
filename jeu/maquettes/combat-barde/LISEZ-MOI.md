# Maquette « Combat du Barde contre Grosbec » (enquête 10) — les sources

Maquette de test, pas le vrai jeu.

**9 décembre, 10 h 30 — la secousse sur tout l'écran (dans l'enquête 10, en ligne en 8578ed7 de `main` ; l'artefact n'est pas remis
en ligne).** Romain, 9 h 09, sur l'ordinateur : « il n'y a que l'écran central qui vibre […] fais vibrer tout l'écran […] Sinon, on voit
bien que c'est juste une extension. » En paysage, la salle large posée derrière le cadre (le fond de la page, `Decor.fondPage`, qui donne
maintenant aussi `x`, `y`) tremble du même écart que le décor du jeu : `secouerFond()` dans `src/jeu.js` (`FP` : posé par `taille()`).
- **Version 12 — le temple, en 2D (5 décembre ; version 3 de la page à 13 h 55 : le rôdeur animé)** : https://claude.ai/artifact/AQTR3occCQm8grWZXaPi3t — le combat se joue dans le temple
  de Romain ; Grosbec en 2D (l'image A, découpée) devant la porte blanche ; les sept golems validés le 4 décembre, découpés comme des
  marionnettes et animés en rythme, sortent de portails rouges. **La façon de jouer n'a pas bougé** (les mêmes règles, les mêmes
  positions dans le code : seul le dessin les pose sur le parvis peint).
- Version 11 (nuit du 24 au 25 novembre, l'ancienne place dessinée par le code) : https://claude.ai/artifact/5vCVNgJnhYV3aRgUY2ttT1

## La version 12 (5 décembre) : ce qui a changé
- **Le décor** (`src/decor.js`, tout neuf ; l'ancien est dans `src/ancien/`) : `images/temple.jpg` = la salle large du temple
  (3822 × 2150, son milieu est l'image debout, voir `essai-3d/origine/salle-barde/temple-romain/LISEZMOI.md`). Debout, elle remplit la
  hauteur ; couché ou sur ordinateur, elle continue derrière le cadre (le fond de la page, posé par `taille()`).
  **Du jeu au dessin** : `Decor.vx(x) = x` ; `Decor.vy(y)` ramène y entre le fond du parvis (v0 = 2247 dans l'image debout) et le
  Barde ; `Decor.ech(y)` = la taille à cette profondeur (proportionnelle à la distance à l'horizon des dalles, v = 264).
  Grosbec : ses pieds en v = 1440 (le palier), 820 pixels de l'image de haut. Quatre portails rouges : deux au fond (x = 210 ± 92),
  deux sur les côtés (x = 210 ± 128, là où ils sautaient des galeries avant) ; ils s'entrouvrent un temps avant, s'ouvrent quand un golem
  sort (il sort rouge sombre, il grandit et s'allume).
- **Les golems** (`src/golems.js`, tout neuf) : chaque golem = une planche WebP de ses morceaux (`images/golems/`) + ses mesures
  (`src/pantins-data.js`, fabriqué). Les types du jeu gardent leurs noms dans le code : trotteur = **rôdeur**, soldat = **faucheur**,
  bouclier = **porte-dalle** (et `porte-dalle-nu` quand il a lâché sa dalle, une image Higgsfield à part), lanceur = **mortier**,
  fonceur = **bélier**, danseur = **cuirassé** (il remplace le tourbillon : un temps sur deux il se roule en boule et la note glisse
  dessus), gros = **colosse**. Tailles (en hauteurs de Barde, la boîte du golem découpé, `Golems.TAILLE`), **décidées par Romain le
  5 déc. à 13 h 09** sur la maquette des tailles : rôdeur 1,05 (bien) · faucheur 2 · porte-dalle 1,5 (bien) · mortier 2,68 (son CORPS,
  sans la catapulte, aussi grand que le porte-dalle) · bélier 1,35 (bien) · cuirassé 2,7 (entre le faucheur et le colosse, un peu plus
  petit que le colosse) · colosse 3,2 (« un tout petit peu plus grand »). Hors de ce combat : le réparateur un peu plus grand (1,6 au
  lieu de 1,35), le javelot 1,9. Test : `tests/tailles10.py` (les sept côte à côte avec le Barde). Ils marchent en tapant du pied sur le temps (pattes en diagonale pour les bêtes),
  arment, frappent (la faux, la tête du bélier, les poings du colosse, la dalle), le mortier lance sa pierre de lave avec son bras de
  catapulte, le bélier gratte puis charge ; gelés, ils deviennent bleu glace ; tués, **leurs morceaux volent**.
- **Grosbec** (`src/grosbec.js`) : tous ses gestes d'avant sont gardés (mêmes images clés) ; le dessin est neuf : son corps sans bras
  (une 2ᵉ image Higgsfield recalée au pixel), sa tête, ses épaulières-lanternes, ses bras (on dit où est la main, le coude se place
  tout seul). Le geste « envoi » est refait en 2D : il lève le poing sur le côté puis tend le bras vers le portail qui s'ouvre.
- **Les noms dans les textes** : mortier, bélier, cuirassé, colosse (les astuces, les cartes du silence).

## Le rôdeur animé (5 décembre, après-midi ; en ligne, version 3 de la page)
Romain (13 h 24, à la voix) : les golems découpés, « on voit bien que ce sont des images qui avancent » ; **pas de perspective**
(on est un peu au-dessus : des golems de face ne vont pas, ils doivent regarder le Barde selon le côté d'où ils viennent), **pas
intégrés** (pas d'ombre, la lumière : « normalement c'est beaucoup plus sombre »), **illisible** (« ils arrivent à 2 centimètres du
Barde »). Il veut le style de Mimi (en volume, tourné), **en gardant la définition des images peintes** (« redessiner à partir de
ça »), avec des transitions jolies. Go (13 h 27) : « commence par le premier golem, par exemple le rôdeur… un truc joli, bien
incrusté, avec la bonne lumière ».
- **Le rôdeur repeint par Higgsfield** (Nano Banana 2.1, d'après son image validée) **vu un peu de dessus** (comme le temple), sur fond
  vert : de face (`d10b1139`) et de trois quarts (`f9f3b960`, retourné pour l'autre côté).
- **Animé par des vidéos Higgsfield** (Seedance 2.5, 720p, 4 s, la 1ʳᵉ et la dernière image = l'image peinte, pour boucler) : marche
  sur place de face et de trois quarts, attaque de face et de trois quarts, mort de face (il chancelle, ses yeux s'éteignent, il
  s'effondre en gravats). `outils/films/films.py` : détourage du vert, la boucle de marche trouvée toute seule (période en images), les
  couleurs ramenées à celles de l'image peinte (les vidéos dérivent vers le gris bleu), **la lumière de nuit** (plus sombre, un peu
  bleutée, le dessus plus clair que le dessous), les images rangées en planches (`images/golems/rodeur-face.webp`, `rodeur-trois.webp`)
  et leurs mesures (`src/films-data.js`). Réglages et vidéos : `outils/films/rodeur/`.
- **En jeu** (`src/golems.js`, « LES FILMS ») : la vue de trois quarts s'il vient d'un côté (retournée à droite), de face quand il est
  devant le Barde ; un pas complet tous les deux temps ; il se ramasse pendant qu'il arme, frappe sur le coup ; gelé : figé, bleu glace ;
  mort : le film de sa mort, puis il s'efface. Les autres golems gardent leurs morceaux découpés en attendant.
- **Pour tous les golems** : une vraie ombre sur les dalles (`ombreSol` dans `jeu.js`) ; **ils viennent de plus loin** : le fond du
  parvis au pied des marches (`V0 = 2040`) et l'endroit où ils s'arrêtent pour frapper à 420 pixels de l'image au-dessus des pieds du
  Barde (`VC`, avant : à peine 200) — seul le dessin change, pas la logique.
- Écartés : la 1ʳᵉ vue de trois quarts (`71cdaef9`, la lumière de nuit demandée à Higgsfield l'avait rendue gris acier) ; la 1ʳᵉ
  attaque de face (`c64641da`, il sautait dans la caméra : la tête remplissait l'image).
- Test : `tests/rodeur10.py` (trois rôdeurs posés, des images toutes les 1/12 s).

## Le rôdeur de face (5 décembre, 15 h 25 ; en ligne, version 4 de la page, `1796480583-62f7`)

Romain (15 h 12) : l'animation et la mort du rôdeur lui plaisent (une mort rapide mais réaliste, pour tous les golems) ; mais il
n'est **jamais de profil ni de trois quarts** dans cette salle → **une seule vue, celle de face** (la bête avance vers nous, la tête
un peu de côté), **en miroir** selon son côté. Et l'écran était « submergé » : golems plus loin, plus petits, plus écartés.
**Consigne : finir le rôdeur ; ne toucher à aucun autre golem avant qu'il soit validé.**

- `src/golems.js` : `imageFilm` ne prend plus que la vue `face` ; `mir = o.cote > 0 ? -1 : 1` (la planche a la tête vers la gauche :
  à gauche du Barde, on la retourne). `src/films-data.js` et `outils/films/rodeur/rodeur.json` : la vue `trois` retirée (ses vidéos
  restent dans `outils/films/rodeur/`, au cas où ; `images/golems/rodeur-trois.webp` n'est plus chargé).
- `src/jeu.js` : `s.cote` fixé à la première image (le côté du Barde d'où il sort : plus de retournement en route) et passé dans `o` ;
  `VK = ech × Decor.TG` ; l'arc de la portée et les projectiles suivent `VX` / `TG`.
- `src/decor.js` : `V0 = 1975` (le fond du parvis, au pied des marches ; avant 2040) ; `vx(x) = W/2 + lx·tanh(1,6·(x − W/2)/lx)`,
  `lx = W/2 − 50` (× 1,6 près du milieu, jamais à moins de 50 points du bord) ; `TG = 0,88` (tous les golems et les portails 12 %
  plus petits ; leurs tailles entre eux ne bougent pas). Seul le dessin change : le toucher suit le dessin, la façon de jouer non.
- Contrôle : `tests/rodeur10.py` (trois rôdeurs posés : tous tournés vers le Barde), `tests/voir10.py 66 iphone 8` et `tablette`.
- Reste (franchement) : le porte-dalle encombre quand deux arrivent côte à côte (à revoir quand on le refera) ; sur téléphone,
  l'écran étroit limite l'écart.

## La mort immédiate, les portails au fond (5 décembre, 16 h 18 – 16 h 45 ; en ligne, version 5, `1796484736-0d99`)

Romain (16 h 18) : le rôdeur « c'est pas mal », mais quand il prend la note, **qu'il s'écroule tout de suite** (on croyait qu'il
vivait encore) ; **« on voit que c'est coupé » dans la vidéo où il s'écroule : cacher ce défaut « avec des artifices »** ; les
portails **« bien collés le plus loin possible dans la zone de la cour du bas… il faut que ça reste dans la salle »** ; les golems
**« arrivent plus petits et grossissent au fur et à mesure »** (la perspective).

- La mort : la vidéo restait debout 2,7 s, puis s'écroulait entre ses images 66 et 80 — que l'ancien tirage (une image sur six)
  sautait. `outils/films/rodeur/rodeur.json` : `mort` tirée **de l'image 66 à 96, une sur deux** (`de`, `a`) ; `doux: 50` :
  `films.py` n'efface plus la poussière d'un coup à 3 points du golem, elle s'estompe sur 50 points (plus de bords coupés).
  `src/golems.js` : la mort jouée en `MORT_F` = 0,85 s, chaque image **fondue dans la suivante** ; un **éclair blanc** au coup ;
  `poussiere()` : une bouffée de poussière et neuf éclats de pierre ; les gravats s'effacent jusqu'à `MORT_T` = 1,2 s (`jeu.js` garde
  les débris 1,25 s : avant, ils disparaissaient d'un coup à 1,1 s). Contrôle : `tests/rodeur10.py mort` (24 photos sur 1 s).
- Les portails : `src/decor.js`, `V0 = 1935` (le fond de la cour du bas, au pied des marches et des murets ; avant 1975) ; la
  profondeur **en vraie perspective** (`vv` : 1 / (v − horizon) suit la distance ; loin, un pas fait peu de chemin à l'écran) ;
  `taille(y)` = TG × perspective × (perspective / celle du contact)^EX, EX = 0,6 : petits au fond, ils grossissent en venant, la
  même taille qu'avant au contact. Les portails de côté restent à mi-chemin (les reculer = ces golems arrivent plus tard : à Romain).
- `__barde.tuer(i)` (pour les essais).

## Le faucheur et le porte-dalle filmés (5 décembre, 16 h 20 – 16 h 55 ; en ligne, version 6, `1796485302-ad78`)

Romain (16 h 20) : « tu fais le porte-dalle et le faucheur… pas les autres… la même technique : des vidéos avec la bonne perspective ;
on va tester avec ces trois-là ». Même chemin que le rôdeur (`outils/films/faucheur/`, `outils/films/porte-dalle/`) :
- une image repeinte par Higgsfield (Nano Banana 2.1, 2k, fond vert) d'après l'image validée, vue d'en haut comme le rôdeur
  (`vue-face.png` ; le porte-dalle aussi sans sa dalle : `vue-nu.png`) ; puis des vidéos Seedance 2.5 (720p, 4 s, première image =
  dernière pour la marche et l'attaque ; la mort demandée « immédiate ») ; `films.py <nom>.json` en tire les planches.
- **Le faucheur** : `faucheur-face.webp` (marche, attaque — avec la traînée lumineuse du coup —, mort : de l'image 24 à 72).
- **Le porte-dalle** : deux vues, `porte-dalle-face.webp` (avec sa dalle : marche, attaque — il l'abat devant lui) et
  `porte-dalle-sans.webp` (sans dalle : marche, attaque des deux poings, mort de l'image 14 à 62). La vue s'appelle « sans » (le nom
  `porte-dalle-nu.webp` est celui de la marionnette). `golems.js` : `vueDe` (sans sa dalle → « sans »), `vueMort` (la vue qui a un
  film de mort) ; la dalle par terre vient toujours de la planche de la marionnette `porte-dalle.webp` (encore chargée pour ça).
- Contrôle : `tests/films10.py` (les quatre posés) et `tests/films10.py mort` (trois morts en même temps).
- Reste (franchement) : à l'attaque du porte-dalle, la dalle levée (et les poings, sans dalle) sort un instant du cadre de la vidéo :
  coupée en haut une fraction de seconde ; le passage avec / sans dalle se fait d'un coup ; le porte-dalle reste presque de face.

## Les sept golems filmés, les bords de vidéo (5 décembre, 16 h 46 – 17 h 40 ; en ligne, version 7, `1796486802-e997`)

Romain (16 h 46) : les porte-dalles ont leur côté inversé ; « quand ils donnent des coups… on voit le bord des écrans, et même des fois
quand on tue des ennemis » → régénérer ou trouver une solution ; « tu peux continuer avec d'autres adversaires ». (À la voix, plus tôt :
le faucheur, avant d'attaquer, « un grand mouvement avec sa faux, comme s'il préparait un grand mouvement ».)

- **Le bord des vidéos** : `outils/films/marge.py` fait une image de départ « avec de la marge » (le golem détouré, réduit à la moitié
  du cadre, reposé sur un vert uni, de la place au-dessus pour les armes levées) ; les attaques du rôdeur, du faucheur (grand
  mouvement de faux), du porte-dalle avec et sans dalle sont refaites ainsi (`*-attaque-marge.mp4`, 480p). `films.py` : chaque vidéo
  est **calée sur sa propre première image** (pieds, hauteur : les vidéos avec marge montrent le golem plus petit) ; ce qui touche
  le bord de la vidéo **s'efface en douceur** (réglage `bord`, part de la largeur : 0,02 d'office, 0,04–0,06 pour attaques et morts).
- **Le porte-dalle retourné** : `golems.js`, `SENS = { 'porte-dalle': -1 }`.
- **Les quatre autres** (`outils/films/colosse/`, `belier/`, `mortier/`, `cuirasse/`) : image repeinte vue d'en haut (Nano Banana 2.1),
  mise en marge, puis marche, attaque, mort (Seedance 2.5 ; 720p sauf la mort du bélier, du mortier et tout le cuirassé en 480p).
  `golems.js` : le bélier qui **gratte** joue le début de son attaque en va-et-vient, qui **charge** joue sa marche très vite, son
  coup de cornes au choc (`jeu.js` : `s.tFrappe` posé au choc, pour le dessin seulement) ; le mortier tire avec son film d'attaque ;
  **le cuirassé en boule** : une image à part (`outils/films/boule.py` → `cuirasse-boule.webp`, vue « boule » ajoutée par
  `cuirasse/cuirasse-extra.json`) qui tourne sur place. Un golem filmé sans film de mort s'affaisse dans la poussière (`aMort`).
- `outils/films/installer.py <dossier> <noms>` range les planches et réécrit `src/films-data.js`.
- **Crédits** : les vidéos 720p se paient en crédits (remboursés ensuite en « cashback ») ; les vidéos **480p se paient directement
  avec le cashback**. Le 5 décembre à 17 h : 12,7 crédits, 795 de cashback.
- Contrôle : `tests/films10.py [autres] [coup|mort]`, `tests/acte4.py <s>` (l'acte 4, tous les golems).
- Reste (franchement) : un halo jaune-vert autour des lueurs (pierre de lave, traînée de la faux, onde du colosse) : le détourage
  garde la couleur mêlée au vert ; la mémoire : les planches font environ 45 millions de points (≈ 180 Mo décodées) à l'acte 4.

## Les gravats à leur place (5 décembre, 17 h 20 ; version 8, `1796487305-abe9`)

Romain (17 h 14) : le golem qui s'écroule passait par-dessus ceux qui avançaient devant lui. `src/jeu.js` : les débris (`G.debris`)
entrent dans la liste des personnages triée du fond vers le devant, au lieu d'être peints après tous. Contrôle :
`tests/films10.py mort derriere` (le faucheur meurt derrière le porte-dalle).

## Les sept golems de face (5 décembre, 17 h 25 – 17 h 56 ; en ligne, version 9, `1796489815-7e32`)

Romain (17 h 25) : le cuirassé « carrément de 3/4 », le porte-dalle « très limite », le bélier « un peu bizarre », le mortier « il
marche sur tous les décors… énorme », Grosbec « marche par-dessus le décor » (« les pieds posés au sol et les éléments de décor
par-dessus ses pieds ») ; « il faut refaire toutes les animations, mais vraiment qu'ils soient presque de face ».

- **Sans crédits d'images** (0,2) : tout par vidéos 480p, payées avec le cashback. Pour chaque golem (`outils/films/<nom>/`) :
  `front-depart.png` (l'image validée, mise en marge) → une vidéo de 5 s où il **se tourne vers nous puis marche sur place**
  (`front-marche.mp4`) → `outils/films/image-de.py <vidéo> <image> <sortie.png>` en tire l'image où il est de face → déposée sur
  Higgsfield, elle sert de départ (et d'arrivée) à `front-attaque.mp4` et de départ à `front-mort.mp4` (faucheur : `front-mort2.mp4`,
  la première cadrait trop près). Réglages : `<nom>/<nom>-face.json` (`de` : la boucle de marche est cherchée après le demi-tour ;
  la mort commence à l'effondrement). `outils/films/installer.py <dossier> rodeur faucheur porte-dalle colosse cuirasse belier mortier`.
- `films.py` : **`sauf: [a, b]`** saute des images (le mortier : l'éclair du tir couvrait toute la vidéo, on voyait un rectangle
  jaune ; images 41 à 52 sautées) ; **la poussière des morts** n'est plus violette ni verte : le vert est retiré selon la transparence
  vue (pas celle qu'on efface ensuite), la poussière légère est ramenée vers un gris chaud (`doux`), et les couleurs de chaque vidéo
  sont calées sur sa **première image** (le golem entier) au lieu de toutes (sur une mort pleine de poussière grise, l'écart des
  couleurs était minuscule et le diviser faussait tout).
- `golems.js` : **le mortier plus petit** (`TAILLE.lanceur` 2,68 → 2,1 : de face il est très large) ; les planches chargées avec
  `?v=9` (un navigateur ne garde pas les anciennes, vues de trois quarts, avec les nouvelles mesures).
- `jeu.js` : la pierre de lave part du godet, en haut au milieu (`lancer`) ; les postes du mortier sur les dalles de la cour du fond.
- `decor.js` : **les deux poteaux de la rampe de l'escalier** (boules dorées) sont repeints par-dessus les pieds de Grosbec
  (`DEVANT_GROS`, `Decor.devantGros(g)` juste après `Gros.dessiner`).
- Reste (franchement) : le rôdeur encore un peu tourné ; tout en 480p (un peu plus doux) ; la mort du cuirassé fait un tas large, un
  peu coupé sur les côtés (adouci) ; un reste de halo autour des lueurs.
- **⚠️ Le combat de l'Alchimiste relit `src/films-data.js`** : il doit recopier **toutes** les planches `images/golems/*-face.webp`
  et `porte-dalle-sans.webp` avant sa prochaine construction (sinon des golems en morceaux).

## Refaire les découpes (outils/pantins)
- `barde2d/detoure/*.png` : les golems validés, détourés (Higgsfield). `barde2d/grosbec/` : Grosbec A et B (896 × 1200), ses bras.
- `barde2d/rigs/<nom>.json` : les **coupes** (des traits, tracés à l'œil sur une grille) et les **graines** (un point dans chaque
  morceau) ; un morceau = ce qui touche sa graine sans traverser de coupe. Les pivots = les articulations (les boules de bronze).
- `scripts/rig2.py <outils/pantins> <nom> [vue]` : découpe (avec `vue` : seulement l'image des étiquettes, pour régler les coupes ;
  les fuites sont écrites, `fuite.py` montre le chemin). `controle.py` : remonté au repos + quelques poses. `exporter.py <outils/pantins>
  <images> <src/pantins-data.js>` : les planches WebP et les mesures. (Lancer depuis le dossier `outils/pantins`, avec `-I`.)
- Tests : `tests/voir10.py <secondes> <iphone|tablette|tabdebout|pc>` (le robot joue, photos), `tests/voir-pantins.py` (tous les golems
  dans tous leurs états), `tests/voir-gros10.py` (les gestes de Grosbec).

## Ce qu'il y a ici
- `combat-barde.html` : la maquette, en un seul fichier (c'est aussi l'`index.html` du canevas).
- `construire.py` : fabrique `combat-barde.html` à partir de `src/` (`python3 construire.py`).
- `src/page.html` : la page, les écrans, les styles.
- `src/son.js` : les instruments (tout le son est fabriqué par la page).
- `src/musique.js` : les quatre chansons et le tube de la fin.
- `src/outils.js` : les outils de dessin (toiles peintes une fois, lueurs).
- `src/decor.js` : le temple (version 12) ; `src/golems.js` : les golems découpés ; `src/grosbec.js` : Grosbec en 2D ;
  `src/pantins-data.js` : leurs mesures (fabriqué par `outils/pantins/scripts/exporter.py`) ; `images/` : le temple et les planches.
- `src/ancien/` : le décor, les golems et Grosbec de la version 11 (dessinés par le code), gardés pour mémoire.
- `src/heros-vues.js` : le moteur des héros en volume du jeu (`jeu/heros-vues/src`), repris tel quel de la maquette du combat de l'Alchimiste.
- `src/barde.js` : le Barde de dos (le héros en volume, cuit image par image), son chapeau à plume, son luth et son synthé.
- `src/dessins.js` : les icônes ; l'ancien dessin du Barde (il ne sert plus qu'aux petites images des règles).
- `src/jeu.js` : les règles, l'affichage, le réglage automatique de la vitesse.
- `tests/` : les robots (il faut Python, Playwright et Chrome). Les plus utiles :
  `perf.py` (images par seconde, appareil ralenti, sans carte graphique), `partie.py` (une partie entière),
  `fin4.py` (la fin), `fete7.py` (la fête), `menus.py`, `scene8.py` et `foule8.py` (des captures),
  `voir9.py` (la planche des golems), `barde9.py` (le Barde en gros plan), `voir-grosbec.py`, `souvenir8.py` (la mémoire du niveau de dessin).
- `maquette-combat-du-barde.md` : toute l'histoire de la maquette, version par version (c'est le document du projet).
- `bible-section-16.md` : la section 16 de la Bible (les modèles, la lumière, la vitesse).

**Sur le canevas, les fichiers Python s'appellent `….py.txt`** (le canevas ne sert pas les `.py`) : enlever le `.txt` en les rangeant.

## À faire par une conversation qui a GitHub
1. Ranger tout ce dossier dans `jeu/maquettes/combat-barde/` de la branche `brumeval-sources`.
2. Porter la section 16 dans la Bible de GitHub.
3. Mettre la maquette en ligne sur le site pour l'enquête 10 (demandé par Romain le 24 novembre : « de sorte qu'on ne le perde pas »).

## Pour les mesures
- `?qualite=0` à `?qualite=3` à la fin de l'adresse : force un niveau de dessin (3 = le plus fin).
- `?sans=gros,lum,golems` : enlève un morceau du dessin.

## Grosbec posé, le cuirassé à 2 vies, la fin qui saccadait (5 décembre, 19 h 57 – 20 h 01 ; version 10)

Romain (à la voix, après la version 9 : « c'est pas mal ») : « Grosbec… pas calé bien au sol… ses pieds, on a l'impression qu'il
touche pas le sol » ; « est-ce que tu pourrais lui donner au moins 2 vies ? Parce que le cuirassé, il a combien de vies ? » (il en avait 1) ;
« à un moment donné, le jeu se met à saccader… 2, voire 4 images par seconde… ça arrive à la fin, comme s'il y avait une
accumulation… après, il n'y a plus rien qui marche… ça arrive toujours à la fin, tout à la fin ».

- **Grosbec** (`decor.js`) : ses pieds passent de la ligne 1440 de l'image (le seuil de la porte, en pleine lumière) à **1468**
  (les dalles du palier ; le bout des bottes derrière les poteaux de la rampe) ; un peu plus grand (832 au lieu de 820) ;
  **son ombre** (`Decor.ombreGros`, peinte avant lui) : la porte blanche est derrière lui, donc le sol poli devant ses bottes est
  dans son ombre, plus une ombre de contact serrée sous chaque botte. Contrôle : le gros plan des pieds, téléphone et tablette.
- **Le cuirassé : 2 vies** (`golems.js`, `TYPES.danseur.pv`, 1 → 2).
- **La fin qui saccadait** : mesuré ici (`tests/fete-son.py`) : à la fête de la fin (le tube, section TN, la musique la plus
  chargée du jeu), les six boutons tapés à toute vitesse fabriquaient le son **moins vite que le temps réel** (0,87 fois à
  25 appuis par seconde) : le son prend du retard, et le jeu, réglé sur l'horloge du son, saccade puis se fige. Les sons de fête
  ont maintenant un **poids** (`FETE[i].poids`, `dur`) et ceux qui sonnent encore ne pèsent jamais plus de `FETE_CHARGE = 4` :
  au-delà, l'image seulement (1,56 fois le temps réel). « Hé ! » : trois voix au lieu de quatre (le son le plus cher). Les éclats
  de la fête : jamais plus de 200 (moins par coup quand il y en a déjà beaucoup) ; les ondes : 24 ; les effets en vol : 24.
  (Pas vérifiable ici sur un vrai iPhone : c'est la seule chose qui s'effondre dans nos mesures, et seulement là.)
- **Les planches des golems allégées** (`outils/films/reduire.py`) : à l'acte 4, les sept golems sont là ensemble ; leurs
  planches décodées pesaient ≈ 190 Mo, l'une faisait 4324 points de haut. Maintenant : **jamais plus de 2048 × 2048** (sûr pour la
  carte graphique d'un téléphone ou d'une vieille tablette), 12 images de marche, 12 d'attaque, 10 de mort (au lieu de 14, 14,
  12), ≈ 124 Mo. Commande : `python3 outils/films/reduire.py images/golems src/films-data.js rodeur=330 belier=330
  porte-dalle=330 mortier=320 faucheur=380 cuirasse=360 colosse=400 marche=12 attaque=12 mort=10` — **à relancer après chaque
  `installer.py`** (qui remet les grandes planches). Planches chargées avec `?v=10`.
- `__barde.horloge()` (l'horloge du son, pour les essais).
- **⚠️ Le combat de l'Alchimiste relit `src/films-data.js`** : recopier toutes les planches `images/golems/*-face.webp`,
  `porte-dalle-sans.webp` et `cuirasse-boule.webp` avant sa prochaine construction.

## Les golems posés sur le sol (6 décembre, 19 h 38 ; version 11, `1796582790-5843`)

Romain : « J'ai la sensation que tous les golems ne sont pas posés sur le sol. Peut-être à cause de l'ombre au sol. »

- **Mesuré** : la vidéo de marche était calée sur sa première image, où le golem est encore de trois quarts (il se tourne vers nous
  ensuite et se déplace un peu en se tournant) ; l'attaque et la mort sur l'image de face. En marchant, les pieds étaient jusqu'à
  10 % de la hauteur du golem **au-dessus** du point où le jeu le pose (porte-dalle sans dalle 5 à 10 %, mortier 2 à 7 %), et
  **décalés de côté** : le rôdeur marchait 25 % à gauche et attaquait 25 % à droite (il sautait de côté pour attaquer) ; colosse,
  porte-dalle, bélier, mortier : 20 à 45 %. Et le gros du corps était dessiné à côté de l'endroit où le jeu croit le golem (rôdeur
  27 %, porte-dalle 26 %, colosse 20 %). L'ombre, aussi large que le golem était haut et très douce, centrée sur ce point : une
  flaque sombre à côté et en dessous, avec du sol clair entre elle et les pieds.
- **`outils/films/poser.py`** (ne touche pas aux images, réécrit `src/films-data.js`) : la marche décalée en bloc pour que le haut
  du corps soit au même endroit que dans la pose de face ; chaque image de marche remise les pieds sur la ligne du sol ; toutes
  les images de chaque vue recentrées sur le gros du corps ; `ombre` = la demi-largeur du corps. Le faucheur : mesuré sans sa faux.
  Ordre : `installer.py` → `reduire.py` → `poser.py` (une seule fois après chaque installation).
- **L'ombre** (`jeu.js`, `ombreGolem`) : une ombre douce à la largeur du corps (`Golems.pieds`), un peu derrière les pieds, plus une
  ombre de contact plate et très noire pile sous les semelles ; elle reste par terre quand le golem sautille d'un pas.
- Reste : dans quelques images d'attaque (le coup du colosse, la dalle du porte-dalle), la poussière ou la lueur du choc forme un
  rectangle flou au sol (le bord de la vidéo, adouci).

## Le jeu qui ralentit : la garde du son (6 décembre, 19 h 59 – 21 h ; version 12, `1796586330-c70b`)

Romain : « Il y a encore un souci de bug où tout se ralentit à mort, à cause du son ou je sais pas à cause de quoi. Il faut que tu
vérifies vraiment tout le jeu pour qu'il n'y ait pas ce genre de ralentissement. »

**Vérifié sur une partie entière** (actes 1 à 4 et la fête, robot ; `partie-entiere.py` dans le dossier de travail, pas gardé) :
rien ne s'accumule — les sons qui jouent retombent à 0 à la fin, la page garde 129 éléments et 6 toiles, la mémoire du JavaScript
reste entre 9 et 24 Mo, 60 images par seconde ici. **Ce qui monte** : le travail du son. Le fil qui fabrique le son prenait 10 à
25 % d'un cœur au début, **45 à 51 % à la fin** (relance de l'acte 4, puis le tube de la fête) ; hors du jeu
(`tests/charge-son.py`), le tube (section TN) se fabriquait à peine plus vite que le temps réel (1,1 fois). Or **le jeu avance au
rythme de l'horloge du son** : sur un appareil qui n'arrive plus à fabriquer le son à temps, cette horloge avance moins vite que la
vraie, et tout le jeu ralentit — exactement « tout se ralentit à mort », de plus en plus vers la fin. (Pas vérifiable sur un vrai
iPhone d'ici.)

- **Le son à 32 000 Hz** au lieu de 48 000 (`jeu.js`, `sonPret`) : un tiers de travail en moins pour tout le son ; on perd les aigus
  au-dessus de 16 000 Hz, que les haut-parleurs d'un téléphone ne rendent pas. Si l'appareil refuse : comme avant.
- **Les filtres et les oscillateurs qu'on fait glisser** recalculent leurs réglages une fois par bloc de 128 échantillons au lieu
  de chaque échantillon (`Son.construire`, `automationRate = 'k-rate'`). Inaudible.
- **Les doublures plus fines** : la mélodie doublée à l'octave, la voix doublée sous le méga refrain et le chœur tenu (des fonds
  cachés sous la mélodie) : deux scies au lieu de quatre ou cinq, deux formants au lieu de trois (`synthlead`, `voix` : `fine`).
- **La garde du son** (`jeu.js`, `garderSon`) : toutes les 1,5 s, l'horloge du son comparée à la vraie ; si elle traîne (moins de
  96 %) deux fois de suite, le son s'allège d'un cran (`Son.leger`) : 1 = sans l'écho de la salle, toutes les doublures fines ;
  2 = la musique sans ses doublures, moins de sons de fête à la fois (charge 2) ; 3 = sans les nappes ni le chœur. Il ne remonte
  pas : la partie reste fluide jusqu'au bout. Essai : `__barde.ralentirSon(0.9)` (une horloge qui traîne) → crans 1, 2, 3 en 7 s ;
  `__barde.garde()`.
- Mesuré (`tests/charge-son.py`, le pire passage, le tube TN) : 1,1 fois le temps réel avant → **1,8** maintenant → **2,6** au
  cran 3. Le méga refrain de l'acte 4 : 1,7 → 2,9 → 4,8.
- Vérifié après, sur une partie entière : le fil du son à la fin (le tube) **19 à 23 %** d'un cœur au lieu de 45 à 51 % ; les actes
  2 et 3 au plus 30 % au lieu de 44 %. Rien ne s'accumule, aucune erreur ; l'horloge du son a suivi la vraie tout du long (100 %) : ici, la garde n'a rien eu à faire.
- Les planches des golems sont **décodées d'avance** (`Image.decode`, pendant la relance de l'acte précédent) : plus d'à-coup à la
  première apparition d'un nouveau golem.

## Le refrain qui balaie, le ménage des sons (8 décembre, 17 h 37 – 18 h 40 ; version 13, `1796749325-b526`)

Romain : « Ça continue de bugger quand on appuie souvent sur la note. Quand on bat vraiment toute la mesure avec la note, au bout
d'un moment, ça finit par ralentir de plus en plus, puis ça finit par bugger. Je pensais que c'était réparé… que tu avais tout
vérifié. » Et : « Dès qu'un refrain se lance, tu envoies des ondes sonores et ça tue tous les ennemis. Comme ça, le refrain, il sert
à quelque chose. »

**Le ralentissement.** Ici (Chrome), la note tapée 8 fois par seconde pendant plus de 3 minutes ne ralentit rien (60 images par
seconde, le fil du son à 8 % d'un cœur, rien ne s'accumule). « De plus en plus » sur l'iPhone, c'est donc quelque chose que Chrome
range tout seul et pas Safari. Deux suspects, corrigés tous les deux (sans pouvoir le prouver ici : pas de Safari) :
- **Le ménage des sons** (`son.js`, `suivre`, `noter`) : chaque son du jeu fabrique une dizaine de petits éléments (oscillateurs,
  filtres, volumes) — plus de 300 par seconde au plus fort. Chrome les jette une fois le son fini ; si Safari en garde de branchés,
  ils restent dans le circuit et coûtent à chaque instant, de plus en plus. Maintenant, chaque élément créé pendant un son est
  noté, et débranché à la main une demi-seconde après la fin de ce son (un son en boucle sans fin n'est pas touché).
- **La pompe de la grosse caisse** (`pomper`) : la musique qui « respire » à chaque grosse caisse ajoutait 2 ou 3 ordres par temps
  au volume du bus de musique, un élément qui vit toute la partie : des milliers au bout de dix minutes, une liste qu'un navigateur
  peut relire à chaque instant. Maintenant : un petit élément par coup (−0,55 qui remonte à 0), ajouté au volume, puis jeté.
- (Déjà là depuis la version 12 : le son à 32 000 Hz, la garde du son qui l'allège s'il prend du retard.)

**Le refrain qui balaie** (`jeu.js`, `ondeRefrain`, `suivreOndeRefrain`) : au début du méga refrain, trois ondes d'or épaisses partent
du Barde ; la première traverse la salle en une seconde et chaque golem qu'elle touche vole en morceaux (le son de la mort pour les
trois premiers seulement) ; les pierres et les plumes en vol sont balayées tout de suite. Les golems qui arrivent ensuite par les
portails se battent comme d'habitude. Texte : « Onde de choc ! » puis « Notes ×2 » (les notes cognent toujours deux fois plus fort
pendant le refrain). Essai : 9 golems à l'écran → 9 détruits, aucune erreur.
- Vérifié après : une partie entière (robot) sans erreur, le fil du son au plus 22 % d'un cœur ; la partie est un peu plus courte
  (530 s au lieu de 560) puisque chaque méga refrain vide la salle ; la note tapée 8 fois par seconde : rien ne s'accumule.
