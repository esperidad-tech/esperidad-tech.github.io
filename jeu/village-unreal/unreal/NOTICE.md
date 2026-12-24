# Mettre le village de Brumeval dans Unreal — notice pour Claude Code (sur l'ordinateur de Romain)

Tu lis ceci parce que Romain t'a demandé d'assembler son village dans Unreal. Tout est déjà fabriqué ; il reste à l'importer, à régler la lumière et à vérifier. Le travail a été préparé par un autre Claude, sur une machine **sans Unreal** : les scripts n'ont donc **jamais tourné pour de vrai**. Ils ont été contrôlés contre la documentation Python d'Unreal, pas plus. Attends-toi à corriger des choses.

## Qui est Romain, et comment lui parler
Il fait un jeu, « Les Enquêteurs de Brumeval ». Il dicte à la voix : comprends le sens, pas les mots exacts. Réponds en **français simple, sans jargon**, phrases courtes, franc, sans flatterie. Il n'est pas programmeur. Il ne veut pas qu'on lui demande la permission à chaque étape : avance, montre des **images**, dis ce qui ne va pas. Demande seulement s'il faut payer, installer un gros logiciel, ou effacer quelque chose à lui.
**Ne touche à aucun autre projet Unreal** de l'ordinateur (il a déjà une ville en cours) : tout se passe dans ce dossier.

## Ce qu'il veut (ses mots, le 24 décembre 2026)
- Tout assembler : l'intérieur des maisons et l'extérieur.
- Les maisons et les objets gardent des matières **simples, un peu dessin animé (Pixar)**.
- **Les arbres, les sapins et les buissons sont façon dessin animé eux aussi** (feuillages ronds, couleur dans les points) : les arbres réalistes « nous sortaient du côté Pixar ». L'herbe, les fougères, les fleurs, la terre, les cailloux et les pavés restent **réalistes**.
- **Un rendu gai** : lumière chaude, couleurs un peu vives, ombres claires et pas bleues. Il a trouvé les premières images « très ternes », « un peu froides », « un peu tristes ». C'est la lumière et le filtre de l'image qui règlent ça : **ne pas repeindre les maisons**.
- **Un village qui a vécu** : coulures sous les fenêtres et les poutres, bas des murs et des volets plus sales, bois foncé et un peu vert au pied, pavés plus sombres près des murs. Tout est déjà dans la couleur des points : si ça ne se voit pas dans Unreal, c'est que les couleurs des points ne passent pas (voir `DecodeCouleur`).
- **L'église colorée** : le soleil pose les couleurs des vitraux sur les bancs et le sol. **La salle des cloches**, tout en haut, servira à une scène : un personnage doit pouvoir y monter par les escaliers de la tour.
- **Rien ne flotte** : pas une pierre, pas un poteau au-dessus du sol. S'il en reste, le noter dans `RAPPORT.md` avec l'endroit.
- Des herbes partout, et des **toutes petites herbes entre les pavés** par endroits.
- Un **soleil du matin**, bas, chaud. On joue avec la lumière.
- Dans les maisons, **la seule lumière est celle des fenêtres** ; le reste est un peu sombre. Aucune bougie, aucune lampe allumée.
- Une **brume tout autour** du village. À ne pas oublier.
- Ensuite seulement : mesurer la fluidité.
- « Vraiment bien fini », et **beaucoup d'images**.

## Ce qu'il y a dans le dossier
| | |
|---|---|
| `donnees/scene.json` | la liste de tout : modèles, places, matières, semis, points de vue |
| `donnees/modeles/**.glb` | un modèle par fichier (village, 37 maisons meublées, nature) |
| `donnees/textures/*.png` | les images (Poly Haven, CC0 : libres, même pour un jeu vendu ; et les dessins faits pour les maisons) |
| `donnees/semis/*.f32` | où va chaque plante, chaque caillou (8 nombres : x y z, quaternion x y z w, taille ; en cm, repère Unreal) |
| `scripts/projet.py` | crée le projet Unreal vide, bien réglé (Python ordinaire) |
| `scripts/brumeval_unreal.py` | **l'assemblage**, étape par étape (dans l'éditeur) |
| `scripts/photos.py` | prend une photo de chaque point de vue |
| `references/*.jpg` (même nom que la vue) | **à quoi ça doit ressembler** : les mêmes points de vue, calculés dans Blender. C'est ton modèle pour la lumière, les couleurs, la brume. Les fichiers `Autre_…` n'ont pas de caméra du même nom : le lavoir, le pont et l'église vus de près. Quelques vues (forêt, puits, plusieurs intérieurs) datent d'avant les salissures : le bois y est plus clair qu'il ne doit l'être |

Repère : 1 unité = 1 cm, z vers le haut ; x Unreal = x Blender, **y Unreal = −y Blender**. Le centre de la place est vers (0, 0, 830).

## Déballer (à faire en premier)
**Il y a eu deux envois le 24 décembre. Celui-ci est le deuxième** (pierres serrées, toits arrondis, nouvelles roues, nouveaux arbres, lumière plus chaude, salissures, église aux grands vitraux, clocher où l'on monte, lavoir, pont) ; il remplace le premier en entier. S'il y a déjà un ancien dossier : ouvrir les nouveaux fichiers **par-dessus**, puis relancer toutes les étapes ; `textures` et `modeles` ne refont que ce qui a changé (une empreinte de chaque fichier est gardée). L'ancien dossier `donnees/corrections` ne sert plus.
Romain a téléchargé cinq fichiers `brumeval-unreal-v2-1…5` dans ce dossier (ou dans ses Téléchargements : les chercher là et les amener ici). S'il en manque un, le lui dire simplement.
- le **1** s'ouvre **ici** (il contient cette notice, `scripts/`, `references/` et le début de `donnees/`) ;
- les **2, 3, 4 et 5** s'ouvrent **dans `donnees/`** (ils contiennent `modeles/…` et `textures/…`).
Avec `tar -xf`, ou avec Python (`tarfile.open(f).extractall(dossier)`) : ce sont des `.tar` et des `.tar.xz`. Une fois ouverts : 1209 fichiers `.glb`, 113 images, environ 2 Go. Unreal en ajoutera une vingtaine.

## Marche à suivre
0. **Unreal** : trouver la version installée (Windows : `C:\Program Files\Epic Games\UE_5.x` ou `LauncherInstalled.dat` ; Mac : `/Users/Shared/Epic Games/UE_5.x`). Il faut 5.4 ou plus (5.5 et plus de préférence). S'il n'y en a pas, le dire à Romain simplement : il l'installe depuis l'Epic Games Launcher. Vérifier la place : au moins 40 Go.
1. **Projet** : `python scripts/projet.py "<ce dossier>/Projet" 5.6` (mettre la bonne version).
2. **Assemblage**, une étape à la fois, en ligne de commande (`UnrealEditor-Cmd`), en lisant le journal à chaque fois (`Projet/Saved/Logs/Brumeval.log`, lignes « BRUMEVAL | ») :
   `BRUMEVAL_ETAPES=verifier` puis `textures`, `matieres`, `modeles`, `niveau`, `semis`, `lumiere`, `cameras`
   Commande : `UnrealEditor-Cmd "<projet>.uproject" -run=pythonscript -script="<dossier>/scripts/brumeval_unreal.py" -unattended -nosplash -stdout`
   Chaque étape peut être relancée : elle refait ou saute ce qui existe. L'étape `modeles` est la plus longue (un bon millier de fichiers, avec la préparation de Nanite) : compter une à plusieurs heures. Si une étape refuse la ligne de commande (certaines fonctions de l'éditeur veulent l'écran), ouvrir l'éditeur avec `-ExecCmds="py <script> <étape>"`.
3. **`verifier` d'abord** : la mire doit donner la boîte `[0, -200, 0, 100, 0, 300]`. Si non, l'import tourne ou change l'échelle : corriger dans `importe()` avant tout le reste, sinon tout sera de travers.
4. **Photos** : `UnrealEditor "<projet>.uproject" -ExecCmds="py <dossier>/scripts/photos.py"`, puis **regarder** les images et les comparer à `references/`. Recommencer jusqu'à ce que ce soit beau. Montrer les images à Romain à chaque progrès.

## Les pièges probables, et quoi faire
- **Couleurs des maisons délavées ou trop sombres** : les couleurs sont dans les points des modèles, rangées en « racine de la moitié » ; selon la version, l'import glTF les convertit ou non. Il y a un seul interrupteur : `MPC_Brumeval > DecodeCouleur` (1 ou 0). Comparer avec `references/`.
- **Le sol est tout de la même matière** : même cause (la carte des matières est dans les couleurs des points du terrain : rouge = terre, vert = forêt, bleu = berge, transparence = pavés). Vérifier que l'import a gardé les couleurs des points.
- **Bloc de calcul (Custom) refusé à la compilation** : lire l'erreur dans le journal, corriger le HLSL en haut de `brumeval_unreal.py`. Les images y sont lues avec `SampleGrad`, exprès, pour marcher avec Nanite.
- **Plus de 16 échantillonneurs** (M_Sol) : mettre `Sampler Source = Shared: Wrap` sur les objets image, et dans le code remplacer `XSampler` par `View.MaterialTextureBilinearWrapedSampler` (ou `Material.Wrap_WorldGroupSettings`).
- **Arbres ronds gris ou blancs** : leur couleur est dans les points (matières `M_Feuille_Ronde` et `M_Aiguille`), même interrupteur que les maisons.
- **Image trop terne ou trop vive** : volume « Image » (saturation 1,22, courbe de ton 0,8), « Lumiere du ciel » (1,25, teinte chaude) et « Soleil du matin ». Comparer avec `references/`.
- **Feuillages noirs, pleins ou qui maigrissent au loin** : vérifier la découpe (alpha), les deux faces, et `Preserve Area` dans Nanite. Si Nanite + découpe est trop lourd, couper Nanite sur les herbes et laisser la distance d'affichage faire le travail.
- **Le soleil n'entre pas dans les maisons** : le verre est à part (`…__verre`) et ne doit pas faire d'ombre. Les murs, eux, doivent en faire. Si les pièces sont noires : monter la qualité de Lumen (`Final Gather Quality`), laisser l'œil s'adapter un peu plus (`auto_exposure_min_brightness` plus bas), **ne pas** ajouter de lampe.
- **Les couleurs des vitraux au sol** : dans Unreal, une matière transparente ne colore pas le soleil. On triche : une décalcomanie par fenêtre au soleil (`Soleil du vitrail …`), dirigée comme le soleil, projette l'image du vitrail (`textures/VITRAIL_…`). Si l'image est à l'envers ou en miroir, retourner la décalcomanie ; si elle bave dehors ou sur le mur d'à côté, raccourcir sa profondeur (`decal_size`, premier nombre). Si le soleil change de place, il faut les refaire.
- **Des taches de lumière qui passent à travers les murs** : murs trop fins pour Lumen ; activer « Two-Sided Distance Field » sur les murs, ou passer Lumen en lancer de rayons matériel si la carte graphique le permet.
- **La brume** : une nappe légère partout (`Brume`) et 18 volumes bas en rond (`Brume autour …`) à 125 m du centre, 42 m de rayon chacun. On doit voir la forêt s'effacer doucement, jamais le bord du monde. Elle ne doit pas griser la place.
- **Semis invisibles** : les composants sont créés par `SubobjectDataSubsystem` ; si ça échoue en ligne de commande, le faire éditeur ouvert.

## Quand c'est assemblé
1. **Entrer dans les maisons.** Prendre des photos dedans aussi (porte ouverte ou non), au moins une par maison : la taverne, l'herboristerie, la forge, le Sage, l'église, la mairie, Odette, l'Alchimiste, le Barde, le Pisteur. On doit voir le soleil tomber par terre à travers les fenêtres.
2. **Marcher.** Le projet n'a pas encore de personnage (on vole). En ajouter un, tout simple, à la première personne (capsule de 1,70 m de haut, 30 cm de rayon ; le plus rapide est de reprendre celui du modèle « First Person » livré avec Unreal, dossier `Templates`). La collision est la vraie forme des modèles ; les portes sont fermées mais on passe à travers (leur place ouverte est dans `scene.json`, champ `ouverte`). Un personnage de 1,70 m doit passer les portes et les escaliers (c'est vérifié dans Blender avec 1,76 m).
3. **Fluidité.** Fenêtre 1920 × 1080, mode jeu (`-game`), se promener place → rue des Lanternes → pont → forêt → potager. Noter les images par seconde (`stat unit`, `stat gpu`) et ce qui coûte le plus. Baisser dans cet ordre : distance des petites herbes, ombres des herbes, nombre d'arbres au loin, qualité de Lumen. But : 60 images par seconde sur l'ordinateur de Romain. **Le jeu est aussi prévu sur tablette** : Lumen et Nanite n'y marcheront pas tels quels ; ce sera un autre chantier, ne pas le commencer.
4. Écrire dans `RAPPORT.md` (à côté de cette notice) : la version d'Unreal, ce qui a marché, ce qui a été corrigé dans les scripts, les images par seconde, ce qui reste à faire. Romain l'apportera à l'autre Claude, qui tient le projet.

## À ne pas faire
- Ne rien ajouter qui parle d'Elyra, d'une ville souterraine ou d'une magie : c'est un secret de l'histoire. Ne rien poser au moulin qui attire l'œil : c'est un secret aussi.
- Ne pas déplacer les maisons, les rues, le pont : le plan est validé.
- Ne pas mettre ce projet, ni ses fichiers, en ligne quelque part.
