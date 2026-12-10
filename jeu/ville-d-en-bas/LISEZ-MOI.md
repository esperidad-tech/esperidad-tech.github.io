# La ville d'en bas : le plan du quartier visité et la maquette 3D en blocs

Fait le 10 décembre 2026 avec Romain (à la voix). **Rien de tout ça n'est dans le jeu.** Les décisions et les idées sont dans la Bible, § 18.52.
À quoi ça sert : préparer la visite de la ville d'en bas « façon Myst » (des vues à 360° reliées par des chemins), en gardant un quartier logique.

## Le principe
1. **Le plan** (`plan/plan.html`) dit où est chaque chose : relief, canal, maisons, grands lieux, 44 arrêts et les chemins entre eux.
2. **La maquette 3D en blocs** (`maquette3d/`, faite dans Blender) est construite à partir du plan, toute seule. Une caméra à 360° à chaque arrêt.
3. Pour chaque arrêt, Blender sort **une image en blocs** et **une carte de profondeur** (`maquette3d/panoramas/`).
4. Plus tard (crédits Higgsfield en janvier, et seulement quand Romain le demande) : Nano Banana 3 **peint par-dessus** en gardant les formes.
   La place de chaque bâtiment vient de la 3D, lui ne fait que le décor : c'est ce qui évite les incohérences d'une vue à l'autre.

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
- `maquette3d/panoramas/` : `Arret_NN_clé_Nom_blocs.jpg` (l'image en blocs) et `…_profondeur.png` (blanc = près, noir = loin ; valeur = 1 / (1 + distance / 6 m)).

## Pour changer quelque chose
- **Un lieu, une maison, un arrêt** : changer `plan/plan.html`, puis `export.py`, `build.py`, et refaire les vues des arrêts touchés.
  Les grands bâtiments sont écrits deux fois : leur dessin dans `plan.html` et leur volume dans `build.py` (mêmes coordonnées du plan).
- `build.py` pousse tout seul les maisons qui gênent un chemin ou un arrêt, et enlève les arbres plantés dessus.
- Les couleurs de la maquette aident à lire : eau bleue, plantes violettes (desséchées, loin d'Elyra), bleues, puis vertes (près d'Elyra),
  maisons propres plus claires près du temple, grands bâtiments beiges.

## Ce qui n'est pas fait
- Le texte à donner à Nano Banana 3 (Romain : « pas maintenant… dans un mois quand j'aurai les crédits »).
- L'essai sur une seule rue, à faire en premier quand il y aura des crédits.
- Les intérieurs (temple, observatoire, hangar…) : seulement des boîtes.
- La voûte de la caverne et la ville au loin sont très simples.
