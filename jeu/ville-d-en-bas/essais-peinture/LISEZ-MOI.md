# Les essais de peinture par-dessus la maquette (10 décembre 2026)

But : vérifier que Nano Banana 3 (sur Higgsfield) peut peindre une vue de la maquette en blocs **sans déplacer les formes**.
La vue : depuis le belvédère (arrêt `b1`), vers le temple. Elle se refait avec
`python3 ../maquette3d/render_vue.py b1 178 1024 24 <dossier>` (une vue normale, pas à 360°).

## L'image de référence de Romain
`reference-style-romain.jpg` — une de ses images Higgsfield du 27 novembre (`hf_20261127_171728_4ff70657-4f1c-4f7f-9af9-978398db1ce6`).
« C'est exactement ce genre d'esthétique que je veux. » **À donner à chaque fois comme deuxième image.**

## Essai 1 — REFUSÉ pour le style (0,5 crédit)
- Entrée : `essai1-maquette-en-blocs.png` seule. Résultat : `essai1-peint-vieille-pierre-REFUSE.png`.
- Les formes sont restées en place. Mais le style (vieille pierre, lanternes, poussière, arbres bleus et violets peints tels quels) :
  Romain, « des vieux bâtiments horribles, tout en pierre, pas du tout sexy ».

## Essai 2 — la ville éclairée (0,5 crédit) ; avis de Romain pas encore connu
- Entrées : 1) `essai2-maquette-en-blocs.png` (la maquette avec les piliers de la voûte et les cristaux géants, le sol en vert pâle = jardins) ;
  2) `reference-style-romain.jpg`. Résultat : `essai2-peint-ville-eclairee.png` ; `essai2-superposition.png` = la maquette et le résultat l'un sur l'autre.
- Réglages : modèle `nano_banana_3`, résolution `1k`, format `16:9`, `thinking_level` : `high`, les deux images en `image_references`
  (la maquette en premier). Il rend 1344 × 756 pour une entrée de 1024 × 576 : à recaler.
- Le texte donné (en anglais, tel quel) :

```text
Two input images. IMAGE 1 is a simple 3D blockout: it fixes the camera, the layout and every main volume. IMAGE 2 is the STYLE REFERENCE: take from it the architecture, the materials, the richness, the lighting and the rendering quality, but NOT its layout.

Task: render image 1 as a finished picture in exactly the style of image 2.

KEEP FROM IMAGE 1 (do not move, remove or resize): every building volume and its height, the colonnaded temple on its hill in the distance at the centre, the stepped slope leading up to it, the canal with small waterfalls at the bottom, the tree positions, the colossal round pillars that rise to the cavern ceiling, the crystal clusters hanging from the ceiling, the tall chimney with a glowing top in the right foreground, the big tree at the right edge.

COLOUR CODE OF IMAGE 1 (codes only, never paint them literally): beige boxes = buildings. Pale green stepped ground = terraced gardens. Dark green balls = trees. Turquoise, violet and amber spikes = giant luminous crystals. Pale grey giant columns = marble pillars holding up the cavern vault. Blue = water.

STYLE (from image 2): the dream city, extremely luxurious, splendid, marvellous, breathtaking. Everything brand new, pristine and perfectly clean: gleaming white marble, white stone, gold leaf and gilded ornaments, colonnades everywhere, arches, carved cornices, pediments, balustrades on every roof terrace, golden doors, elegant domes and statues as ornament on the existing volumes. The giant pillars are richly carved white marble with gilded bands. The giant crystals glow from inside in turquoise, violet and amber and light the whole cavern; smaller crystal lanterns line every stair and terrace. Small warm glows everywhere, beautiful lighting effects, soft bloom, light shafts in a faint mist. Stylised high-end 3D render like a game cinematic, smooth polished surfaces, soft global illumination, rich detail.

DENSITY: extremely dense, not one empty surface anywhere. The stepped slopes are NOT bare rock: they are terraced garden beds, tier upon tier held by low white marble walls, overflowing with flowers, flowering shrubs, climbing plants, vegetable beds and fruit trees. Every roof, ledge, stair landing and patch of ground is filled with flower beds, potted orange trees, fountains, statues, crystal lanterns and market awnings. The trees are real lush trees in full leaf and bloom, with fruit and blossoms, never coloured balls.

Setting: a vast cavern, rock ceiling far above, no sky, no sun. The city is fully lit and alive with light. No people, no text, no ruins, no dust, no damage.
```

- Ce qu'on voit : le marbre, les dorures, les colonnades, les cristaux, les jardins en terrasses ; les bâtiments, le temple, les piliers
  et le canal sont à la place de la maquette. Il a ajouté de lui-même des dômes et des bâtiments au loin, et un petit pont en bas.

## Essai 3 — pas encore peint : la maquette densifiée
- `essai3-maquette-dense-en-blocs.png` (1344 × 756) et `essai3-maquette-dense-profondeur.png` : la même vue, sur la maquette densifiée
  (escaliers, lanternes, dômes, colonnades, balustrades, massifs). À peindre avec la référence quand Romain le demandera (0,5 crédit).
- Le texte à donner devra changer : le code des couleurs est plus riche (voir `../LISEZ-MOI.md`), et il faut **interdire d'ajouter un bâtiment,
  un dôme ou un pont** : tout est déjà dans la maquette ; il n'invente que les fleurs et les petits détails.

## L'essai de fausse 3D (aucun crédit)
- `fausse-3d/` : la page « Belvédère en relief » (en ligne, hors du jeu : https://claude.ai/artifact/D1AziMQ5ZpKL366L1DsMZz).
  `ville.jpg` = l'essai 2 ; `profondeur.png` = la carte de profondeur **sortie de la maquette Blender** (un peu floutée) ; un petit programme
  WebGL décale chaque point selon sa profondeur quand on glisse le doigt. Chaque vue de la maquette aura sa carte de profondeur, gratuitement.

## Ce qu'il reste à essayer (Romain a 1,8 crédit jusqu'en janvier ; 0,5 crédit par essai en 1K)
1. **Deux vues voisines** du même endroit : la même maison a-t-elle la même tête ? (1 crédit.) C'est le point qui peut casser la méthode.
2. Une vue à 360° (peut-être à peindre par morceaux).
3. La **version éteinte** : la même ville, intacte et propre, mais sombre (Romain : « elle est nickel… c'est juste qu'elle est éteinte »).
   Idée : la tirer de la version éclairée par retouche, pour que les deux collent.
