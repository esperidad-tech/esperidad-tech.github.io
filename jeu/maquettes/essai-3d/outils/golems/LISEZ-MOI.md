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
6. Depuis `outils/` (ou d'un coup : `./faire-golem.sh`, voir plus bas) : `node golems/construire_glb.mjs ../origine/golems/tripo/<nom>.glb /tmp/gol/<nom>/<nom>.glb /tmp/gol/<nom>` (peau,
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

## Les sept autres (faits le 6 décembre, en ligne à 1 h 25 — Romain ne les a pas encore vus en jouant)

**Le raccourci** (depuis `outils/`) : `./faire-golem.sh <script> <modèle de Tripo, sans .glb> [nom du fichier du jeu]` = les films, le
.glb, puis `combat-pisteur-3d/modeles/g-<nom>.json`. Avant, une fois : `python3 golems/lire.py …` (**la commande exacte est en tête de
chaque script** : selon le modèle, il faut le tourner — `90`, `-90` — pour qu'il regarde vers +z). `FACES=deux` devant = les deux faces
dessinées (le colosse : ses bras levés montraient l'intérieur des pièces coupées).
En mode `peau`, un script écrit ses vues colorées dans `/tmp/gol/<nom>/v/` (**jamais dans `P.npy` / `I.npy` du dossier**).

`quadrupede.py` : `Quadrupede(Bipede)` pour ceux qui ont plus de deux pattes (`PATTES`, `LIBRES` ; les pattes tournent à l'épaule, au
genou, au pied, sans viser) ; et trois outils : `nettoyer` (enlever une pièce du modèle : le gravat sous le bélier), `plus_proche` (à
quelle chaîne d'os appartient chaque sommet), `au_sol`.

- **Le javelot** (`javelot.py`, `lire.py … 90`) : il reste de profil, la lance levée. Os : bassin, torse, tête, deux bras en deux
  morceaux, **`Lance`**, jambes (le plan de chaque genou se règle à part : `kgl`, `kdl`). La lance a été séparée du corps en cherchant
  son axe (trois passes) puis tout ce qui est à moins de son rayon. Films : `repos`, `marche` (0,36), `arme` (0 → 1,0 s il vise ; à 1,0 s
  elle part : le jeu cache l'os `Lance` de 1,0 à 1,72 s, il en reprend une dans son dos), `pique`, `recul`, `coup`, `mort`.
- **Le bélier** (`belier.py`) : à quatre pattes, 13 os. Films : `repos`, `marche` (0,30), `gratte` (il gratte le sol avant de charger),
  `charge` (galop, en boucle), `tete` (le coup de tête), `coup`, `mort`.
- **Le mortier** (`mortier.py`, `lire.py … -90`) : la bête à quatre pattes, **`Bras`** (le bras de la catapulte, sur son dos) et
  **`Boule`** (une sphère ajustée sur les sommets : centre (−0,066 ; 0,699 ; −0,377), rayon 0,1225 ; l'anneau qui la tient reste au bras).
  Films : `repos`, `marche` (0,24), `tire` (le bras part à 0,5 s ; le jeu cache la boule de 0,52 à 1,95 s ; il recharge), `coup`, `mort`.
- **Le cuirassé** (`cuirasse.py`, modèle `cuirasse-debout` : `./faire-golem.sh cuirasse cuirasse-debout`) : films `repos`, `marche` (0,17),
  `frappe`, `ramasse` (il se met en boule), `coup`, `mort`. **Sa boule** : `python3 englb.py ../origine/golems/tripo/cuirasse-boule.glb
  ../../combat-pisteur-3d/modeles/g-boule.json` (aucun os : le jeu la fait tourner).
- **Le colosse** (`colosse.py`, `FACES=deux`) : les bras = tout ce qui est loin de l'axe du corps sous les épaules ; **`Flammes`** = tout ce
  qui dépasse de ses cheminées (le jeu fait trembler et grandir cet os sans arrêt). Films : `repos`, `marche` (0,21), `pilon` (0 → 1,0 s
  les deux poings se lèvent pendant que la zone rouge se remplit ; puis ils tombent), `chaine`, `coup`, `mort`.
- **Le réparateur** : pas ici — animé par la conversation de l'essai en vraie 3D (`../reparateur/`, fichier `essai-3d/site/reparateur.json`,
  repris tel quel par le combat du Pisteur sous le nom `g-reparateur.json`).
- **Le faucheur** (`faucheur.py`) : fait avec le modèle **en pose de coup** (le seul disponible : jambes très écartées, la faux levée,
  tenue à deux mains, un bouclier rond devant le torse). 10 os : bassin, torse, tête, jambes, et **`Faux` = les deux bras + le bouclier
  + la faux en UNE pièce** (ses mains tiennent le manche, soudées : impossible de les séparer proprement). Cette pièce ne peut tourner
  que de quelques degrés sans se décoller du torse : pour faucher, ce sont le bassin (`bl`), le torse (`tl`) et un peu la pièce (`fy`)
  qui tournent ensemble, de l'arrière d'un côté jusqu'à l'autre côté (il finit presque de dos). `GARDE` = ses pieds ramenés sous lui.
  Films : `repos`, `marche` (0,46), `fauche` (0 → 1,0 s il se tord en arrière ; à 1,0 s la faux balaie ; fini à 1,9 s), `coupe` (le
  petit coup, à 0,5 s), `volte` (il replie les jambes : c'est le jeu qui le soulève), `coup`, `mort`.
  **Mieux, plus tard** : le modèle debout, de face (`origine/golems/debout/faucheur.jpg`, 12 crédits Tripo — **demander à Romain**) : bras
  et faux séparés, un vrai geste des bras.

**Défauts connus** : quelques miettes flottent près du javelot et du colosse (des éclats donnés à la mauvaise pièce) ; les sabots avant
du bélier s'enfoncent parfois un peu ; pas de film de marche arrière (le javelot recule en marchant vers l'avant).
