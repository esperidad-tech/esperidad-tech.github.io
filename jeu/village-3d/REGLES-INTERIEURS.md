# Village 3D : les règles des intérieurs (Romain, 23 décembre 2026)

**Iris est l'exemple à suivre pour toutes les maisons** (Romain, 16 h 40 : « c'est un exemple typique à faire sur absolument toutes les maisons »). Go donné pour les faire toutes.

## Les règles
1. **Chaque pièce a son univers et sa déco à elle**, faite par celui qui y vit, avec ce qu'il a sous la main. Au sol, aux murs et au plafond.
2. **Objet unique** : jamais deux fois le même meuble ni le même objet, ni dans la pièce, ni d'une pièce à l'autre (tables, chaises, lanternes, balais, tapis…). « Tu récupères jamais une pièce qui vient d'ailleurs. »
3. **Bordel rangé** : pièces pleines du sol au plafond, tout à sa place, le sol libre pour marcher.
4. **Rien n'est droit** : poutres tordues, planches irrégulières, tout paraît taillé à la main.
5. **Des plinthes dans toutes les pièces du village**, pour lier le sol et le mur (« j'aime pas trop quand les éléments ils sont posés »).
6. **Aucune collision**, y compris les cadres et ce qui est accroché aux murs.
7. **Un coin ménage** : un seau, des balais tous différents, des chiffons ; et par endroits une petite réserve de bocaux en verre vides.
8. Des tapis, des peaux de bête, des murs de couleurs différentes, des dessins peints aux murs.
9. Rendu 3D dessin animé, comme les images avec les quatre héros.

## Ce qui est fait (scripts sur GitHub, `jeu/village-3d/`)
- **Iris** : la boutique et l'atelier (neuf postes de travail, murs brique et vert sauge, jardin peint, poutres colorées avec ses pigments, comptoir à bouquets) ; à l'étage, **sa chambre** : lit à colonnes, établi de peintre, table des couronnes de fleurs (sa deuxième passion, déjà dans l'enquête 3), coffre à tissus, balançoire, gradins de fleurs, plancher peint au pochoir. Romain : « on commence à être bon pour Iris ».
- **La forge** : outils partout, arbre de bois et de fer au pignon (demandé par Romain), frise de fers et de flammes, peaux de bête, balais, plinthe de pierre.
- **La taverne de Margot** : d'après l'image de 15 h 36 ; houblon peint, chopes en frise, Chaudron fêlé peint au mur, fanions. **Son étage n'est pas refait.**
- **Le Sage** : en bas, la salle où il apprend à lire aux enfants (tableau noir, pupitres, carte de la vallée peinte) ; sous les toits, son bureau au ciel étoilé, relié à l'escalier de sa tour. Idées de Claude (classe, pierres à runes) : **avis de Romain pas encore connu**.

## Ce que Romain a dit pour la suite
- **Le maire** : plus strict ; tapis rouges un peu droits ; une déco tournée vers le village. Mais toujours des objets uniques et des poutres tordues.
- **La crypte** et **l'atelier de Mélusine** : d'après ses deux images de 15 h 51 (`references/`).
- Ensuite toutes les autres maisons, une par une.

## À savoir
- Le village entier (`build.py`) n'a pas encore été reconstruit avec ces quatre maisons : elles se regardent une par une avec `atelier.py`.
- La maison d'Iris pèse à elle seule 1,2 million de triangles : c'est voulu pour l'instant (« construire d'abord, optimiser ensuite »), mais il faudra l'alléger pour une tablette.
- `traverse.py` mesure les objets qui se traversent. Il reste de petits contacts de 1 à 3 cm (meubles contre les pierres du mur, tablettes encastrées), rien au-delà.
- Rien n'a été essayé dans Unreal.
