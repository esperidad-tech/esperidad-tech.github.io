# Le réparateur de Tripo, en pièces dures (5 décembre)

Le modèle : `origine/golems/tripo/reparateur.glb` (Tripo, d'après l'image validée `origine/golems/famille/reparateur.jpg` ; 28 748 sommets,
39 998 triangles, sans squelette). Romain : « j'aimais bien le modèle […] du réparateur. Est-ce que tu peux l'installer dans le jeu ? » ;
« il faut qu'ils soient animés proprement ».

**Ce qu'il est vraiment** (vu sur ses vues) : il regarde vers −z ; **trois pattes** (gauche, avant droite, arrière droite), **trois bras**
(la lanterne en haut à gauche, la truelle en bas à gauche, le burin à droite), une hotte de pierres sur le dos. Pas une forme humaine :
la bibliothèque de mouvements de Higgsfield ne sert à rien ici — tout est calculé (0 crédit), avec la méthode du rôdeur (`../rodeur/`).

Dossier de travail : `/tmp/rep` (`REP=…` pour un autre) ; `outils/luth/glb.py` dans `/tmp/luth`.

1. `lire.py <reparateur.glb>` : les sommets, les triangles, les normales.
2. `vues.py` (six vues droites, grille tous les 0,05), `membre.py` (vues serrées de chaque patte et de chaque bras) : pour poser les articulations.
3. `squelette.py` : **le squelette, posé à la main** (16 os : `Corps` ; `G1…3`, `AvD1…3`, `ArD1…3` = cuisse, tibia, canon avec les griffes ;
   `BL1`, `BL2`, `Lanterne` ; `BT1`, `BT2` ; `BB`) et **la peau en pièces dures** :
   - chaque sommet va à l'os le plus proche (dans la boîte de son membre) ;
   - **les boules des articulations restent d'un bloc avec le morceau d'au-dessus** : le morceau d'en dessous tourne autour du centre de la
     boule, rien ne s'ouvre ;
   - **les îlots** (un éperon compté avec le corps, un éclat du corps compté avec une patte : 2 290 triangles) rejoignent la pièce qui les
     entoure — sinon ils flottent en l'air quand la patte bouge ;
   - **chaque triangle appartient en entier à un os** ; au bord des pièces les sommets sont dédoublés (492) : plus aucun triangle étiré.
   `vues.py /tmp/rep/col.npy` montre les pièces en couleurs.
4. `mouvements.py` : il est retourné (il regarde vers +z) et posé au sol. Le corps a sa place et son inclinaison ; **chaque pied vise un
   point au sol**, la cuisse et le tibia se plient tout seuls, le canon reste droit et bascule quand le pied se lève.
   - Debout, ses pattes sont tendues à 96–99 % : pour marcher il **se tasse** (`BAS`) et **ramène ses pieds sous lui** (`RAMENE`), sinon la
     patte n'arrive pas au bout de son pas (le script le vérifie : « il lui manque au pire 0.000 »).
   - `marche` (un tour : 0,5 s, il avance de 0,26 fois sa taille de modèle) : une seule patte en l'air à la fois (arrière, gauche, avant),
     le corps se déporte vers les deux qui portent ; **la lanterne pend, d'aplomb, et se balance en retard** ; les outils relevés.
   - `rayon` (boucle de 2,4 s) : campé, un peu cabré, la lanterne levée devant lui ; `attend` ; `mort` (1,1 s : il sursaute, ses pattes
     s'écartent, il s'affale, la lanterne tombe à plat) ; `repos`.
   - `apercu.py <sortie.jpg> marche:6:c rayon:1:f mort:5:c` : une planche calculée ici, en quelques secondes, les pièces en couleurs ;
     `sol.py <mouvement> <instant>` : le point le plus bas de chaque pièce (rien ne doit passer sous le sol).
5. `construire_glb.mjs <reparateur.glb> <sortie.glb> /tmp/rep` (à lancer là où sont `@gltf-transform` et `sharp` : le copier dans le dossier
   de travail de l'essai) → `origine/golems/reparateur-3d/reparateur-pieces.glb` (2,5 Mo), puis `python3 ../englb.py … site/reparateur.json`.

Si on change `PAS` ou `T_MARCHE` : reporter dans `REP.PAS` et `REP.TOUR` de `src/main.js` (sinon ses pieds glissent).

**Pas fait** : la tête ne bouge pas (elle est dans le corps), pas de mouvement « coup reçu », la hotte ne ballotte pas.
