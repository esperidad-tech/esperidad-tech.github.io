# Le rôdeur de Tripo, en pièces dures (5 décembre)

Le modèle : `origine/golems/rodeur-3d/tripo.glb` (Tripo, 12 crédits, d'après l'image validée `origine/golems/famille/rodeur.jpg`).
Il n'a pas de squelette : on lui en fait un à la main, et **chaque sommet suit UN seul os** (comme l'armure de Grosbec) : chaque
morceau de pierre bouge d'un bloc, rien ne s'étire. Les mouvements sont calculés (pas de bibliothèque : celle de Higgsfield n'a que des humains — vérifié encore le 5 décembre).

Les scripts lisent et écrivent dans `/tmp/rod` (copier `tripo.glb` à sa place habituelle ; `outils/luth/glb.py` dans `/tmp/luth`) :

1. `lire.py <tripo.glb>` : les sommets et les triangles (`P.npy`, `I.npy`).
2. `os.py` : **le squelette, placé à la main** sur ses vues (`vues.py` : profil de chaque côté, dessus, face, grille tous les 0,05) :
   bassin, poitrine, cou, tête, mâchoire, quatre morceaux de queue, quatre morceaux par patte (épaule/hanche, coude/genou,
   poignet/jarret, patte). Repère de Tripo : la tête vers −z.
3. `peau.py` : chaque sommet → l'os le plus proche (distance au segment de l'os, moins son « rayon »), un sommet d'un côté ne va
   jamais à une patte de l'autre côté ; trois passes de lissage. `vues.py x col.npy` montre les morceaux en couleurs.
4. `rig.py` : il est retourné (tête vers +z), puis **mis debout** (le modèle de Tripo est accroupi, pattes en avant) : chaque patte
   cherche, entre « tendue » et « ramassée », la pose où son dessous touche le sol ; le corps penche de 6° (arrière plus bas) pour que
   les quatre y arrivent ; les pattes ramenées sous le corps ; la tête relevée. Cette pose debout est **cuite dans le modèle** (c'est sa
   pose de repos) : `debout.npz`, `debout.json` (le dessous de chaque pied : l'orteil, le talon).
5. `mouvements.py` : **ses mouvements, refaits le 5 décembre** (Romain, sur les premiers : « ses pattes sont dans du plâtre… il faut un
   vrai saut de loup, une belle animation, pas un truc tout rigide »). Le principe : on ne tourne plus les os un par un.
   - **Chaque patte vise un point** (au sol, ou sous le corps) et se plie toute seule pour l'atteindre, en gardant son zigzag de patte
     (`Patte.resoudre` : entre tendue et ramassée, la forme qui a la bonne longueur, puis toute la patte tourne vers le point). Un pied
     posé reste posé : il roule sur l'orteil quand le talon se lève.
   - **Le dos** : le bassin et la poitrine tournent l'un contre l'autre autour du milieu du dos (il se creuse, il s'arrondit) ; la tête
     et le cou sont réglés « par rapport au monde » (la tête reste droite quand le corps tangue) ; la queue suit en retard.
   - **Les allures** (`allure`) : chaque patte se pose, recule sous le corps à la vitesse du sol, se lève, revient par une courbe (elle
     continue un peu en arrière, puis dépasse et revient se poser). `course` : un galop (les deux arrière, un temps en l'air étiré, les
     deux avant, un temps en l'air ramassé ; 0,62 s, 0,80 de long par foulée) ; `marche` : un trot (0,74 s, 0,50).
   - **Les mouvements à poses-clés** (`clip_cles` : une courbe souple passe par les poses ; `'s'` = le pied au sol, `'c'` = sous le corps) :
     `guette` (1,1 s : il se ramasse, l'arrière-train frétille, il se charge — le jeu le place selon la flèche rouge qui se remplit),
     `saut` (0,6 s, placé selon le saut du jeu : détente des pattes arrière, vol étiré, les pattes avant qui s'abattent),
     `reception` (il retombe sur sa proie), `etale` (plaquage raté : il s'écrase, glisse, secoue la tête, se relève), `mord` (0,5 s de recul,
     la gueule claque, il secoue), `bond` (le petit bond de 0,35 s), `coup`, `mort` (il se cabre, les pattes avant lâchent, il tombe sur le flanc), `repos`.
   - `apercu.py <mouvement> [images] [avance] [hauteur du saut]` : une planche vue de côté, en quelques secondes (`/tmp/rod/ap/`), les
     pattes en couleurs (droites : orange et jaune ; gauches : bleu et vert), des repères rouges au sol pour voir si un pied glisse.
   Les pattes arrière s'appellent `LeftFoot` / `RightFoot` (hérité).
6. `construire_glb.mjs <tripo.glb> <sortie.glb> /tmp/rod` (depuis `outils/`) : la peau, le squelette, tous les mouvements, textures
   en WebP 1024 → `origine/golems/rodeur-3d/rodeur-pieces.glb` (1,9 Mo), puis `englb.py` → `combat-pisteur-3d/modeles/rodeur.json`.
   **`sh rodeur/tout.sh`** (depuis `outils/`) refait tout d'un coup : mouvements, modèle, combat (6 secondes).

Dans le combat (`combat-pisteur-3d/src/rendu3d.js`) : `PROPRES`, `majRodeur` (un mouvement par moment du jeu, placé à la main à l'instant voulu ;
il marche ou court selon sa vitesse ; `PAS_R` : de combien il avance par tour de film) ; sa taille
`MOD3.chien.haut = 1.45` : sa tête à peu près au niveau de celle du Pisteur (Romain, 5 décembre).
