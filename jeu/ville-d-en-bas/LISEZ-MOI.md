# La ville d'en bas : le plan du quartier visité et la maquette 3D en blocs

Fait le 10 décembre 2026 avec Romain (à la voix). **Rien de tout ça n'est dans le jeu.** Les décisions et les idées sont dans la Bible (§ 18, « La ville d'en bas à visiter façon Myst »).
À quoi ça sert : préparer la visite de la ville d'en bas « façon Myst » (des vues à 360° reliées par des chemins), en gardant un quartier logique.

## Le principe
1. **Le plan** (`plan/plan.html`) dit où est chaque chose : relief, canal, maisons, grands lieux, 44 arrêts et les 64 chemins entre eux.
2. **La maquette 3D en blocs** (`maquette3d/`, faite dans Blender) est construite à partir du plan, toute seule. Une caméra à 360° à chaque arrêt.
   **Règle : tout ce qui doit rester pareil d'une vue à l'autre est DANS la maquette** (bâtiments, dômes, colonnades, balustrades, allées,
   escaliers, ponts, lanternes, piliers de la voûte, cristaux géants, massifs). Rien de sauvage : tout le sol est construit ou planté.
3. Pour chaque arrêt, Blender sort **une image en blocs** (et une carte de profondeur, pour l'effet de relief dans le jeu).
4. Nano Banana 3 **peint par-dessus** en gardant les formes, avec **l'image de référence de Romain** pour le style
   (`essais-peinture/`, à lire : deux essais faits, la méthode marche sur une vue). La place de chaque bâtiment vient de la 3D,
   lui ne fait que le décor : c'est ce qui doit éviter les incohérences d'une vue à l'autre (pas encore prouvé sur deux vues voisines).

## Les mesures
- 1 unité du plan = 0,2 m ; 1 unité de hauteur = 0,25 m. Le quartier visité : 125 m × 130 m (1,6 hectare). Le plan fait 680 × 700 unités.
- Dans Blender : X vers l'est, Y vers le nord (le haut du plan), Z vers le haut, en mètres. Le centre du plan (340 ; 350) est en (0 ; 0).
- Le canal est à 0 m, le temple d'Elyra à +24 m (le plus haut), l'observatoire à +21 m, le belvédère à +18 m, la place de l'Étoile à +13 m.
- Une vue à 360° : le milieu de l'image regarde vers le nord (le belvédère), l'œil est à 1,6 m du sol.

## Les fichiers
- `plan/plan.html` : le plan (dessin fait par le code, tout est dedans). `plan/rendre.py plan.html "nom.png"` en fait une image (Chromium + Playwright).
- `plan/terrain.html` : le relief seul (validé par Romain). `plan/capitale-entiere.html` : la capitale entière, le quartier visité en est une toute petite partie.
- `maquette3d/export.py` : lit le plan et écrit `plan.json` (relief, maisons, arbres, arrêts, chemins).
- `maquette3d/build.py` : construit la maquette dans Blender et écrit `Brumeval ville d en bas maquette.blend`.
  Blender s'installe avec `pip install --break-system-packages bpy==5.3.1` (Python 3.13). Pas besoin d'écran.
- `maquette3d/render_check.py` : la vue d'ensemble et la vue de dessus (moteur Workbench, 20 s chacune).
- `maquette3d/render_pano.py ALL 2048 12 panoramas` : les 44 vues à 360° (moteur Cycles, environ 1 min 30 par arrêt sur 2 processeurs) ;
  `render_pano.py mk,y1 2048 12 panoramas` pour quelques arrêts ; ajouter `nodepth` pour ne pas faire la profondeur.
- `maquette3d/render_vue.py b1 178 1024 24 dossier [depth]` : une vue normale (pas à 360°) depuis un arrêt, cap en degrés (0 = nord, 180 = sud).
- `maquette3d/export_glb.py` : la copie `.glb` (pour un Blender plus ancien : Fichier > Importer > glTF 2.0 ; sans les caméras à 360°).
- Les images sortent en `Arret_NN_clé_Nom_blocs.png` et `…_profondeur.png` (blanc = près, noir = loin ; valeur = 1 / (1 + distance / 6 m)).
  **Les 44 vues à 360° ne sont pas dans le dépôt** : 31 avaient été calculées sur une maquette plus ancienne, à refaire quand la maquette sera densifiée.
- `essais-peinture/` : l'image de référence de Romain, les deux essais de peinture, le texte exact donné à Nano Banana 3.

## Pour changer quelque chose
- **Un lieu, une maison, un arrêt** : changer `plan/plan.html`, puis `export.py`, `build.py`, et refaire les vues des arrêts touchés.
  Les grands bâtiments sont écrits deux fois : leur dessin dans `plan.html` et leur volume dans `build.py` (mêmes coordonnées du plan).
- `build.py` pousse tout seul les maisons qui gênent un chemin ou un arrêt, et enlève les arbres plantés dessus.
- **Les couleurs de la maquette sont un code**, pas des couleurs à peindre : boîtes beiges = bâtiments ; blanc = marbre (colonnes, balustrades,
  murs de terrasse) ; bleu foncé = dômes ; jaune d'or = dorures ; sol vert = jardins ; boules vert foncé = arbres et buissons ; petits blocs
  roses = massifs fleuris ; pointes turquoise, violettes, ambre = cristaux ; petites boules jaunes = lanternes ; dalles beige clair = allées et
  escaliers ; grandes colonnes à anneaux dorés = piliers de la voûte ; bleu = eau.
- Dans `build.py` : les chemins sont calculés d'abord (`make_path`, `carve` : le sol est taillé le long de chaque allée, les pentes deviennent
  des marches) ; les petites formes sont réunies par couleur (`Batch`) ; le sol libre est meublé à la fin (grille `OCC` = ce qui est déjà pris).

## Ce qui n'est pas fait
- L'avis de Romain sur la maquette densifiée (envoyée le 10 décembre à 17 h).
- Un essai de peinture sur la maquette densifiée (`essais-peinture/essai3-maquette-dense-en-blocs.png` est prête ; 0,5 crédit, seulement s'il le demande).
- L'essai de **deux vues voisines** (la même maison a-t-elle la même tête ?), puis une vue à 360°.
- La **version éteinte** de la ville (intacte, propre, mais sombre) ; la version éclairée d'abord.
- Les 44 vues à 360° à refaire ; les intérieurs (temple, observatoire, hangar…) : seulement des boîtes.
