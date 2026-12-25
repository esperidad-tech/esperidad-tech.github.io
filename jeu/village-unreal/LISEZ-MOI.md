# Le village de Brumeval, avec la vraie nature, prêt pour Unreal

Demande de Romain (24 décembre 2026, 10 h 20) : tout assembler dans Unreal ; maisons simples, un peu Pixar ; **tout le reste réaliste** (arbres, herbes, terre, cailloux, pavés) ; petites herbes entre les pavés ; soleil du matin ; dans les maisons, seulement la lumière des fenêtres ; brume tout autour ; puis la fluidité. « Plein d'images ».

**Changé le même jour, à 14 h 18 (Bible § 18.56) : les arbres, les sapins et les buissons sont façon dessin animé** (les vrais « nous sortaient du côté Pixar »), lumière plus chaude, couleurs plus vives, ombres moins bleues, plus rien qui flotte. L'herbe, les fleurs, la terre et les cailloux restent réalistes.

**Ici il n'y a pas d'Unreal.** On fabrique tout avec Blender (`bpy` 5.3.1), on fait des images calculées ici (jamais présentées comme de l'Unreal), et on prépare un paquet que le Claude Code de l'ordinateur de Romain assemble.

## L'ordre
Il faut d'abord le village d'origine (`jeu/village-3d/`, dossier `/home/claude/village3d/sortie/`). Un seul gros programme à la fois : 8 Go de mémoire.
1. `prend.py <modèle>…`, `prend_tex.py <texture>…` : les modèles et textures **Poly Haven (CC0 : libres, même pour un jeu vendu)**, dans `/home/claude/nature/`. La liste des modèles est dans `bibliotheque.py` (table `S`), celle des textures dans `matieres.py` et `exporter_unreal.py`.
2. Le pack **« Stylized Nature MegaKit » de Quaternius** (version gratuite, licence CC0 ; page du même nom sur opengameart.org), dossier `glTF` à mettre dans `/home/claude/nature/pack/`. `arbres.py` en prend les troncs et les sapins, et fait lui-même les feuillages ronds, feuille par feuille ; lancé seul, il fait la planche `/tmp/ar2.jpg`.
   Puis `bibliotheque.py` → `/home/claude/vrai/Nature.blend` : une collection par sorte, les arbres d'`arbres.py`, les touffes toutes faites (`TOUFFES`). Puis `dims.py` (il dit aussi quelles vieilles sortes d'arbustes deviennent des « Buisson rond »).
3. `vrai.py` (1 min 30) → `Village vrai.blend` + `semis.npz` : les plantes et pierres faites à la main s'en vont, les vraies prennent leur place ; pavés refaits un par un ; terre, berge et forêt mélangées par une carte ; cailloux ; herbes entre les pavés ; forêt et rivière prolongées dans la brume.
   `pieds.py` (appelé par `vrai.py`) : la terre, les petites pierres et les herbes au pied de tout ce qui touche le sol ; les plantes poussées hors des murs. Les pavés sous les marches, le pont et le lavoir sont enlevés ; ils sont plus sombres près des murs.
4. `maisons_vraies.py` (3 min) → `maisons/*.blend` : les 37 maisons entières, bougies et feux éteints, vraies plantes.
5. `exporter_unreal.py` (3 min) → `$PAQUET/donnees/` (le deuxième envoi est dans `/home/claude/paquet-unreal/v2/Brumeval Unreal`) : 1141 modèles `.glb` et la mire, `scene.json`, `semis/`, `textures/`. Contrôle : `verifie_paquet.py "Heros place" 19` remonte la place à partir du seul paquet (fait le 24 décembre : juste).

## Les images
- `photo.py 1280 720 40 "Heros place" …` (3 à 5 min chacune) ; `"nom@x,y,z,cap,pente,focale"` pour une vue libre, `"Vue+dx,dy,dz"` pour décaler. La brume est ajoutée après coup (`brume.py`), `remist.py` la refait sans recalculer. **Les réglages gais** : soleil, ciel et chaleur des ombres dans `photo_reglages.py` ; filtre (`VUE`, `SAT`, `EXPO`, `BAL`) et œil qui s'habitue dans `brume.py` (dehors) et `oeil.py` (dedans). `MAIGRE=1` pour une vue très large, si la mémoire manque.
- `photo_dedans.py 960 540 64 taverne@a …` (5 min) : portes fermées (`portes.py`), soleil par les fenêtres, rayons calculés à part, l'œil qui s'habitue (`oeil.py`). Les vues sont dans `vues_dedans.json` ; `reton.py` refait la clarté sans recalculer.

## Unreal (`unreal/`)
`NOTICE.md` est écrite pour le Claude Code de Romain. `brumeval_unreal.py` assemble (étapes `verifier, textures, matieres, modeles, niveau, semis, lumiere, cameras`), `photos.py` photographie chaque vue, `projet.py` crée le projet. **Rien de tout ça n'a encore tourné dans Unreal** : seulement contrôlé contre la documentation Python d'Unreal (paquet `unreal-stub`).
Repère : y Unreal = −y Blender, ×100. Couleurs des points : rangées en racine de la moitié (`couleur = 2·v²`), sauf le terrain (et rien d'autre), qui porte la carte des sols (r terre, g forêt, b berge, a pavés).
Un nouveau paquet peut s'ouvrir par-dessus l'ancien : `textures` et `modeles` gardent une empreinte de chaque fichier et ne refont que ce qui a changé. Arbres ronds : matières `M_Feuille_Ronde` et `M_Aiguille`.
Dans Unreal, les portes sont posées fermées, sans collision ; leur place ouverte est dans `scene.json` (`ouverte`).

## Pas fait
Le donjon et la crypte (même repère, à ajouter après), les secrets du village, les animaux animés (ils sont posés, immobiles), la version tablette.

## Le fichier Blender à visiter
`python3 version_blender.py "/home/claude/visite/Brumeval village.blend"` (3 min), puis `version_blender_trois.py` (le chat refuse un fichier de plus de 400 Mo : trois fichiers dans le même dossier, le premier appelle les deux autres). Village entier + 37 intérieurs + lumière + 20 vues sur la ligne de temps. Romain, 25 décembre : **tel quel, rien d'allégé**. Les hautes herbes et les cailloux sont décochés à l'ouverture (1,2 milliard de triangles). Jamais affiché ici : pas assez de mémoire.
