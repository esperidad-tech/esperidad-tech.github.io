# Essai « Street View » : la descente du belvédère au kiosque du pont (12 décembre 2026, 18 h 49 → 19 h 35) — RIEN DANS LE JEU

**En ligne (hors du jeu) : https://claude.ai/artifact/SfS2co1nP3GJs2LBXDPv4J** — on touche l'écran, on avance de 5 m.

## Ce que Romain a demandé (à la voix, 18 h 49)
« Tester le système, comme Street View » : quand on appuie devant soi, on se retrouve 5 m plus loin, « comme si c'était presque en 3D ».
Le trajet : **du belvédère, on descend l'escalier jusqu'au kiosque rond au-dessus de l'eau**, une image tous les 5 m, « qu'on voie bien
l'escalier pour qu'on sache où on va ». Avec **Nano Banana 3** (sa clé Google), **ses images en référence** (sa grande image de la ville et
quatre bâtiments : le grand laboratoire, la tour des guetteurs, l'observatoire, l'horloge des deux roues), « très important qu'on ait les
mêmes textures, les mêmes architectures ». **« Le vrai test, c'est la cohérence spatiale »** : chaque vue s'appuie sur la précédente.
La page : **pas de petits ronds**, on appuie devant soi, une transition **« très fluide, qui rame pas, qui mette pas du temps à se lancer »**.

## Le trajet (maquette du 12 décembre, après le recul du palais)
- Les chemins `b1 → b2` (l'escalier du belvédère) puis `b2 → b4` (jusqu'au centre du kiosque de la place du pont), pris dans `chemins.json` :
  **40,3 m, 8 pas de 5,03 m, 9 vues**. Le sol sous chaque point est relevé dans la maquette (un rayon vers le bas) ; l'œil à 1,6 m.
- On regarde là où va le chemin, 8 m plus loin, 1 m au-dessus du sol (on voit donc l'escalier) ; au belvédère, 8° vers le bas seulement
  (on voit la ville) ; au kiosque, on regarde vers l'escalier suivant (`b4 → v`), sinon la dernière vue tombait sur une colonne et un mur.
- Objectif de 24 mm, images en 16:9 exact (1360 × 765 pour la maquette, 2720 × 1530 pour la peinture : le double).

## La méthode de la cohérence spatiale (nouvelle)
1. `render_avancee.py` : Blender rend chaque vue en blocs **et la position 3D de chaque pixel** (passe « Position », EXR multicouche).
2. Vue 0 : Nano Banana 3 peint la maquette avec les 5 images de Romain (`textes/vue_00.txt`). Recalée sur la maquette (`caler`, 5 px).
3. Vue k : **la peinture de la vue k-1 est reportée sur le nouveau point de vue** grâce aux positions 3D (`outils_sv.py`, `cartes_report`) :
   chaque pixel de la nouvelle vue va chercher sa couleur là où il était dans l'ancienne, s'il y était visible. Ce qui n'était pas visible
   est en **magenta** ; ce qui serait **agrandi plus de 2,2 fois** aussi (sinon le flou s'additionne d'un pas à l'autre : une lanterne nette en
   vue 2 était une tache en vue 4). Nano Banana 3 reçoit ce report (image 1), la maquette de la vue (image 2) et les références de Romain,
   avec l'ordre de tout garder à sa place, de rendre net et de ne peindre que le magenta (`textes/modele_suite.txt`). Le résultat est recalé
   sur le report (moins de 1 px). `chaine.py <k> tout [--essai N]` fait tout ça.
4. Part de l'image reprise telle quelle de la vue précédente (le reste est repeint) : pas 1 : 22 % (du belvédère, on ne voit pas les marches :
   tout l'escalier est neuf) ; pas 2 : 72 % (avant la règle du « trop agrandi ») ; pas 3 : 53 % ; pas 4 : 38 % ; pas 5 : 18 % (le bord du
   palier cache la dernière volée) ; pas 6 : 45 % ; pas 7 : 42 % ; pas 8 : 39 %. Le lointain (le kiosque, les dômes, la ville) est
   toujours repris ; c'est le proche qui est repeint.
5. **Les lanternes** passaient de l'ambre doré au cristal blanc à partir de la vue 4 : le texte dit maintenant à quoi ressemblent les objets
   qui reviennent tout le long (lanternes ambrées sur socle d'or, balustrades, kiosque) ; vues 4 à 8 refaites avec.
6. Ce que ça a coûté sur la clé Google : **14 images en 2K** (9 gardées ; vue 3 refaite une fois, vue 4 deux fois, vues 5 et 6 une fois).

## La page (`page/`)
- On touche n'importe où (pas de rond) : la vue quittée **s'agrandit vers l'endroit où l'on va** et la suivante arrive par-dessus en se fondant.
  Le mouvement de chaque pas (une échelle et un décalage) est **calculé dans la maquette** (`transitions.py` → `transitions.json`, recopié
  dans `PAS` de la page). Bord adouci de l'image qui arrive ; dessous, une petite version floue de la vue d'arrivée comble ce que les deux
  images ne couvrent pas quand la caméra se penche (premier pas).
- Images de 2560 × 1440 (environ 600 Ko), téléchargées une fois ; seules les vues voisines restent décodées (mémoire des vieilles
  tablettes) ; la suivante est toujours prête avant qu'on touche. Mesuré dans Chromium : 60 images par seconde, aucune image de plus de 17 ms.
  **Pas encore essayé sur iPhone ni tablette.**
- « ← Reculer » ; « Maquette » / « Peinture » (les blocs de la même vue) ; à la fin, « ↺ Recommencer » (jaune). Téléphone en hauteur : on
  voit toute l'image (bandes noires) ; en largeur, elle remplit l'écran.

## Défauts connus (à montrer à Romain)
- Pendant la transition, les objets proches (lanternes, colonnes) se dédoublent un instant : un zoom unique ne suit bien que le lointain.
  Piste si ça gêne : une vraie transition en 3D (chaque image posée sur la profondeur de la maquette, la caméra qui avance pour de vrai).
- Le premier pas (du belvédère à l'escalier) et le pas 5 (après le palier) changent beaucoup : la caméra se penche, et presque tout est neuf.
- Le sol des paliers : des filets dorés en vue 4 qu'on ne voyait pas en vue 3.

## Pour refaire
- `python3 render_avancee.py apercu apercu 800` (aperçus Workbench) ; `python3 render_avancee.py cycles blocs 1360 765 16` (9 min ; les EXR
  font 32 Mo chacun, ils ne sont pas dans le dépôt).
- `python3 chaine.py 1 tout` … `python3 chaine.py 8 tout` ; recopier `peint/vue_KK_essaiN_cale.png` en `peint/vue_KK.png` quand c'est bon.
- `python3 transitions.py` (recopier les trois nombres de chaque pas dans `PAS`, en haut du script de `page/index.html`), puis
  `python3 faire_page.py` (les images de `page/` : 2560 × 1440, la maquette en 1360 × 765, les miniatures en 384 × 216).
- **La clé Google n'est jamais dans le dépôt** : elle est lue dans un fichier à part (`/home/claude/.cle_google` pendant la session).
