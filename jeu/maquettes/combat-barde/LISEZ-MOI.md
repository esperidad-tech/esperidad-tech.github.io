# Maquette « Combat du Barde contre Grosbec » (enquête 10) — les sources

Maquette de test, pas le vrai jeu.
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
