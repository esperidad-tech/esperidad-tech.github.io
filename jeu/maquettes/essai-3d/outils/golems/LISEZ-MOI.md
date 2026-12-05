# Les golems qui tiennent debout, en pièces dures (5 décembre)

Même principe que le rôdeur (`../rodeur/`) : le modèle de Tripo n'a pas de squelette ; on lui en pose un à la main, chaque sommet suit UN
seul os (rien ne s'étire), les mouvements sont calculés. Zéro crédit. Pourquoi pas les mouvements tout faits de Higgsfield : ces golems
tiennent leur objet à deux mains (la dalle, la faux), soudé à leur corps dans le modèle ; un squelette d'homme le déchirerait.

Dossier de travail : `/tmp/gol/<nom>/` (perdu si la machine redémarre : tout se refait en une minute).

1. `python3 lire.py ../../origine/golems/tripo/<nom>.glb /tmp/gol/<nom>` : les sommets (tournés : il regarde vers +z ; Tripo regarde vers +x),
   les triangles. (`/tmp/luth/glb.py` = `../luth/glb.py`.)
2. `python3 vues.py /tmp/gol/<nom> [os.npy]` : profil, face, dessus, grille tous les 0,1 (`vues.jpg`) — pour poser les os et vérifier les pièces.
3. `<nom>.py` (exemple : `porte_dalle.py`) : `OS` (les articulations, posées à la main), `peau()` (quelle pièce prend quel sommet : des
   règles simples par zones et par distance aux os), `G.decouper()` (**un triangle à cheval sur deux pièces est donné en entier à une
   seule, les sommets des coutures sont dédoublés** : sans ça, il s'étire en longue écharde quand les pièces bougent), puis les films.
   `python3 <nom>.py peau` puis `films`.
4. `bipede.py` : les outils communs. Une pose = quelques chiffres (`DEF` : le bassin, le torse, la tête, les bras, où sont les pieds) ;
   **les jambes visent** l'endroit du pied (deux morceaux, le genou plie tout seul) ; `film_cles` (une courbe souple passe par des
   poses-clés), `film_boucle`, `pas` (les deux pieds d'une marche : posé, il recule sous le corps ; levé, il revient).
5. `python3 apercu.py <nom> <film> [images] [azimut]` : une planche rapide, pièces en couleurs (`/tmp/gol/<nom>/ap_<film>.jpg`).
6. Depuis `outils/` : `node golems/construire_glb.mjs ../origine/golems/tripo/<nom>.glb /tmp/gol/<nom>/<nom>.glb /tmp/gol/<nom>` (peau,
   squelette, films ; les deux faces dessinées), puis `python3 englb.py … ../../combat-pisteur-3d/modeles/g-<nom>.json`.
7. `python3 golems/planche_films.py _x.glb sortie.jpg '[["marche",[0,0.2]],…]'` : des images dans le vrai moteur, avec les textures
   (copier le .glb dans `revue-golems/` d'abord).

Dans le combat (`combat-pisteur-3d/src/rendu3d.js`) : `MOD3.<type> = { f: 'g-<nom>', haut, bipede: true }`, `PROPRES`, et `FILMS_B.<type>`
(quel film pour quel état du jeu : `zone`, `fois`, `boucle`, `pas`). Os nommés `Hips`, `LeftFoot`, `RightFoot` (habitude du jeu).

## Le porte-dalle (fait, en ligne le 5 décembre)
12 os : bassin, torse, tête, deux bras (d'un bloc), **la dalle** (elle tourne autour de la ligne des épaules, comme les bras qui la
tiennent), cuisses, jambes, pieds. Films : `repos`, `marche` (0,50 par tour), `charge`, `leve` (0 → 1,2 s : il lève la dalle pendant que
le cercle rouge se remplit ; puis il l'abat), `frappe` (0,5 s d'élan, il cogne droit devant), `coup`, `mort` (il tombe en avant).
La dalle plantée : l'os `Dalle` réduit à rien (`g.aDalle === false`). Ses doigts sont comptés avec la dalle (sans elle, ses mains
n'ont plus de doigts : à peine visible vu de haut). **À faire** : la dalle plantée dans le sol est encore l'ancien modèle (`dalle.json`).

## Le faucheur (PAS FAIT)
Son modèle est dans une pose de coup : jambes très écartées (une tendue, une pliée), le torse tordu, **la tête tournée de côté**, la faux
tenue à deux mains derrière lui, un bouclier au bras. À faire avant de l'animer : le remettre debout (ramener les pieds sous lui, la
tête vers l'avant) — les pièces tourneront beaucoup à partir de cette pose, des jours vont s'ouvrir aux hanches. À essayer d'abord sur
une planche ; si c'est laid, refaire l'image du faucheur debout, de face (quelques crédits + 12 pour Tripo, **demander à Romain**).
