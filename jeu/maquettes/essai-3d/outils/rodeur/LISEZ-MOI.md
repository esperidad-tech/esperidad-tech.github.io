# Le rôdeur de Tripo, en pièces dures (5 décembre)

Le modèle : `origine/golems/rodeur-3d/tripo.glb` (Tripo, 12 crédits, d'après l'image validée `origine/golems/famille/rodeur.jpg`).
Il n'a pas de squelette : on lui en fait un à la main, et **chaque sommet suit UN seul os** (comme l'armure de Grosbec) : chaque
morceau de pierre bouge d'un bloc, rien ne s'étire. Les mouvements sont calculés (pas de bibliothèque : elle n'a que des humains).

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
   pose de repos). Puis ses mouvements : `repos` (2,4 s : il respire, tourne la tête, grogne, la queue), `marche` (0,9 s, au trot :
   pattes en diagonale ; le jeu la joue à sa vitesse), `attaque` (1,2 s : il se ramasse pendant que la zone rouge se remplit — 60 % —,
   bondit, la gueule claque, revient), `coup` (0,5 s), `mort` (1,6 s : les pattes lâchent, il roule sur le flanc).
   Les pattes arrière s'appellent `LeftFoot` / `RightFoot` : le jeu y mesure son pas.
5. `construire_glb.mjs <tripo.glb> <sortie.glb> /tmp/rod` (depuis `outils/`) : la peau, le squelette, les cinq mouvements, textures
   en WebP 1024 → `origine/golems/rodeur-3d/rodeur-pieces.glb` (1,8 Mo), puis `englb.py` → `combat-pisteur-3d/modeles/rodeur.json`.

Dans le combat (`combat-pisteur-3d/src/rendu3d.js`) : `PROPRES` (ses mouvements sont dans son fichier, par leur nom) ; sa taille
`MOD3.chien.haut = 1.45` : sa tête à peu près au niveau de celle du Pisteur (Romain, 5 décembre).
