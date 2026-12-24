# Le village de Brumeval en 3D (et ce qu'il y a dessous)

Tout est fabriqué par des scripts Python avec Blender 5.3 (module `bpy`), à partir de `plan.js`. Bouger une maison = changer une ligne de `plan.js`, puis relancer.

**Les gros fichiers Blender (village, 170 Mo ; donjon, 47 Mo ; une quarantaine de maisons) ne sont pas sur GitHub : ils se refabriquent avec les scripts, à l'identique.** Un seul gros programme à la fois : la machine n'a que 8 Go de mémoire.

## Les fichiers fabriqués (dossier `sortie/`)
- **Brumeval village.blend** : le village vu du dehors (maisons, toits, portes, terrain, forêt), et le dedans des seuls bâtiments sans murs (halle, scierie, réserve de bois, citerne).
- **maisons/<Nom>.blend** : une maison par fichier, entière et meublée, **déjà à sa place dans le village** (même origine). Chaque meuble y est un objet séparé, avec son nom et son pied comme origine. C'est ce fichier qu'on charge quand le héros entre.
- **alchimiste-meubles.json** : la place, l'angle, la forme et la couleur de chaque meuble chez l'Alchimiste (pour la future petite interface).
- **Brumeval donjon.blend** (47 Mo depuis la nouvelle crypte) : le vieux puits, la crypte sous l'église, la longue galerie, l'escalier et les 18 salles du donjon de l'enquête 3 avec leurs couloirs. **Mêmes coordonnées que le village** : les deux fichiers se superposent exactement.
- **Brumeval animaux.blend / .glb** : 19 animaux avec leur squelette et trois animations chacun (repos, marche, mange).
- **Brumeval herbes (positions).csv** : où va chaque brin d'herbe, fougère, arbuste (en cm, sens Unreal). `unreal_semer_herbes.py` les sème dans Unreal (jamais essayé dans Unreal).

## Pour refaire
Copier d'abord tout ce dossier dans `/home/claude/village3d/` (les scripts utilisent ce chemin) et y créer un dossier `sortie/`.
`pip install bpy==5.3.1 shapely numpy scipy scikit-image pillow` puis `python3 build.py` (village, une dizaine de minutes), `python3 maisons.py` (les 37 maisons, environ une demi-heure ; ou `python3 maisons.py taverne forge`), `python3 souterrain.py` (donjon, 20 s), `python3 animaux.py`.
**La mémoire est juste** (8 Go) : `build.py` monte à 6 Go ; ne rien lancer à côté.
Contrôles : `flotte.py` (rien ne flotte), `monte.py` (le clocher), `controle.py` (objets qui se traversent, faces superposées), `marcher.py` et `marcher_donjon.py` (un héros de 1,76 m essaie portes, escaliers, couloirs).
Images : `rendre.py 1280 720 24 "Heros place"…`, `vues.py plan|oeil …` (intérieurs), `vues_donjon.py plan|oeil …`.

## Qui fait quoi
| Script | Rôle |
|---|---|
| `plan.js`, `hauteurs.js` | le plan du village et le relief |
| `formes.py` | les formes de base : bois irrégulier, pierres, colombages, fenêtres, portes, toits, matières |
| `batiments.py` | chaque bâtiment (murs creux, étage, escalier, cheminée) |
| `facades.py` | **le dehors fait à la main** : une recette par maison (pierres, torchis, poutres, volets, porte, toit, cheminée) |
| `roues.py` | la roue du village : un seul bois, un cercle de fer |
| `vitraux.py` | les grandes baies et les roses de l'église, verre par verre (matière « Vitrail peint », la couleur est dans les points) |
| `clocher.py`, `monte.py` | les escaliers de la tour, la salle des cloches, la flèche ; le contrôle : un héros de 1,70 m monte jusqu'en haut |
| `lavoir.py` | le lavoir (sa place et son sol plat : `LAVOIR` dans `plan.js`) |
| `pont.py` | le pont |
| `salir.py` | **les salissures** (Romain, 24 décembre) : pluie, coulures, humidité, bois foncé et verdi au pied, volets, suie ; appelé par `Forme.objet` quand `F.sale` est posé |
| `assise.py`, `flotte.py` | poser sur le vrai sol ce qui est contre les maisons ; chercher ce qui flotte encore |
| `devantures.py` | les enseignes sculptées, auvents, étals, lucarnes, le perron de la mairie |
| `autour.py`, `objets4.py` | ce qui est posé autour des maisons |
| `rustique.py`, `objets3.py` | la palette de terre des intérieurs, les murs, les objets d'époque |
| `dehors_essai.py` | regarder UNE maison du dehors, seule : `python3 dehors_essai.py taverne a` (a = de trois quarts, p et q = devant la porte, d, g, v, h) |
| `catalogue.py`, `catalogue2.py`, `catalogue3.py` | tous les objets (maison, métiers, donjon), avec leur encombrement |
| `remplir.py` | range les objets sans qu'ils se touchent, jamais devant une fenêtre, en gardant un passage |
| `interieurs.py` | la recette de chaque pièce : qui y vit, ce qui traîne |
| `dehors.py` | le pied des murs et des poteaux |
| `nature.py` | pavés, herbes, sous-bois, potager, arrière-cours, place des Lanternes |
| `animaux_dehors.py`, `animaux.py` | les animaux du dehors, avec leur squelette (ce fichier s'appelait `betes.py` ; `betes.py` contient maintenant les petites bêtes des maisons) |
| `cadrer.py` | cherche où poser une caméra à hauteur d'homme pour bien voir un bâtiment |
| `souterrain.py`, `donjon-plan.json` | le donjon ; `donjon-plan.json` est extrait de `jeu/donjon/carte.js` (le plan du jeu en ligne) |

## Les pièces composées à la main (depuis le 23 décembre, après-midi)
**Lire `REGLES-INTERIEURS.md` d'abord** (les règles de Romain ; Iris est l'exemple à suivre). Images de Romain : `references/` ; aperçus : `apercus/`.
| Script | Rôle |
|---|---|
| `peinture.py` | les matières « peintes » (textures légères dans `textures/`, refaites toutes seules si on les efface) |
| `objets.py`, `objets2.py` | tous les objets ; `unique()` garantit qu'une combinaison ne sert jamais deux fois |
| `deco.py` | la déco : le `Pinceau` (peindre sur un mur, une poutre, un meuble), les motifs, tapis, peaux, guirlandes, balais, bocaux vides, l'arbre de fer |
| `salles.py` | le moteur : sols, murs de couleur, plinthes, poutres, étagères, tables mises, contrôle des places |
| `vie.py` | l'installateur des maisons : gros meubles qui ne se répètent jamais (cheminée, lit, armoire, vaisselier, évier, fauteuil), et de quoi tout remplir sans rien gêner : `milieu`, `bords`, `comble`, `bouche`, `coins`, `pend`, `jour` (la lumière froide des fenêtres) |
| `salle_<maison>.py`, `chambre_iris.py` | une maison par fichier (les 37 y sont) |
| `chats.py`, `betes.py`, `ferme_betes.py`, `musique.py` | les sept chats ; oiseaux, souris, papillons, abeilles ; vache, poules, cheval, chèvre ; les instruments |
| `catalogue_labo.py` | les meubles de l'Alchimiste, avec les mêmes noms que dans le jeu (`atelier.js`), 3 formes et 8 couleurs chacun |
| `maisons.py` | fabrique un fichier par maison, objets séparés, et fait entrer un héros de 1,70 m par la porte et l'escalier |
| `pierres.py` | la grosse pierre ronde taillée à la main : murs par assises, arcs, voûtes à nervures, dalles, rigole, vieil enduit (crypte ; à réutiliser pour tout le dessous) |
| `crypte.py`, `atelier_crypte.py` | la crypte, composée à la main ; `atelier_crypte.py` la construit et la regarde seule. `souterrain.py` l'appelle : elle est déjà dans « Brumeval donjon.blend » |
| `mobilier_couture.py` | tout ce qu'il y a chez Mélusine (étoffes, outils, métiers, mannequins, costumes, dragon) |
| `atelier.py` | construire et regarder UNE maison : `python3 atelier.py herboristerie "a@x,y,z,cap,pente,focale"` ; affiche les places qui se gênent et les objets qui se traversent (`traverse.py`) |
| `planche_deco.py` | regarder les objets de déco seuls |

Une maison refaite s'ajoute à `SALLES` dans `batiments.py` (toutes y sont depuis le 23 décembre au soir). `INT=1 python3 build.py` met aussi tous les intérieurs dans le fichier du village (très lourd : plus de 15 millions de triangles).

## Pour Unreal
- 1 unité = 1 mètre, un objet = un nom clair. Dans chaque maison : les murs, « … - toit », « … - interieur », « … - porte » sont des objets séparés, attachés aux murs.
- **Le toc-toc-toc** : ne charger le fichier de la maison que quand le héros frappe à la porte. L'origine de chaque porte est sur ses gonds : il suffit de la faire tourner (elles sont livrées ouvertes à 99°).
- **Les bords arrondis** viennent des « normales » enregistrées dans les objets (fonction `arrondir` de `formes.py`). À l'import dans Unreal, choisir « Import Normals » (garder les normales du fichier), sinon toutes les arêtes redeviennent dures.
- **Les feuilles des arbres, buissons et sapins** n'ont qu'une face : cocher « Two Sided » sur les matières Feuillage, Sapin, Automne et Herbe.
- Les couleurs sont dans la couche de couleurs « Col » (à multiplier par la couleur de la matière). Peu de matières, à remplacer par de vraies textures dans Unreal : le bois, la pierre, le torchis, la chaume, les tuiles.
- Collections à ne pas exporter : « 07 Reperes », « 15 Reperes » (dont « La crypte - rayons de lune », un faux rayon fait pour les images : dans Unreal, mettre une vraie lumière volumétrique à la place).
- Les semis d'herbe sont des copies faites par des nœuds Blender : l'export glb/fbx ne les emporte pas, d'où le fichier de positions. Les modèles sont dans « 08 Modeles a semer ».
- Rien n'a encore été essayé dans Unreal ni sur une tablette.

## Contrôles passés le 23 décembre 2026 (vers 2 h 40)
- Village : 10 251 objets contrôlés, aucun qui en traverse un autre ; 30 portes, 12 escaliers, 33 pièces essayés par un héros de 1,76 m. Les trois alertes restantes sont fausses : la marche de 35 cm de la cabane du Pisteur, un coin de rocher chez le Sage, un meuble à l'étage du moulin juste au point de mesure.
- Donjon : 1 486 objets, aucun qui se traverse ; 22 passages essayés (l'alerte pGueule est le linteau de la porte).
- **Depuis le 24 décembre (façades faites à la main) : 8,5 millions de triangles affichés, 5,9 millions différents ; il faut au moins 8 Go de mémoire pour rendre une image, une vue à la fois.** Avant : 5,9 millions affichés, 3,5 millions différents ; 0,9 million pour le donjon. À alléger dans Unreal pour une tablette (ne charger que l'intérieur où l'on entre).

## Pas encore fait
Le cachot de la mairie et le laboratoire secret, la pièce cachée sous la roue du moulin, le vieux tunnel du pont ; les personnages ; l'essai dans Unreal et sur tablette.
