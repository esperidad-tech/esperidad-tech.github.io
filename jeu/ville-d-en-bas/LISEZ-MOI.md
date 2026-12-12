# La ville d'en bas : le plan du quartier visité et la maquette 3D en blocs

Fait le 10 décembre 2026 avec Romain (à la voix). **Rien de tout ça n'est dans le jeu.** Les décisions et les idées sont dans la Bible (§ 18, « La ville d'en bas à visiter façon Myst »).
À quoi ça sert : préparer la visite de la ville d'en bas « façon Myst » (des vues à 360° reliées par des chemins), en gardant un quartier logique.

## Le principe
1. **Le plan** (`plan/plan.html`) dit où est chaque chose : relief, canal, maisons, grands lieux, 44 arrêts et les 61 chemins entre eux.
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
- Le canal est à 0 m ; le parvis du temple d'Elyra à +21 m, les deux terrasses de côté à +24 m, le socle du temple à +24,3 m (le plus haut) ; l'observatoire à +21 m, le belvédère à +16 m, la place de l'Étoile à +13 m.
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
- `maquette3d/mesure_chemins.py [35]` : vérifie chaque chemin de la maquette avec les règles (réécrit le 10 décembre à 22 h : il lit `chemins.json`,
  écrit par `build.py` — les arrêts et la ligne qu'on suit en marchant — et relève le sol où l'on marche : marches, paliers, places, terrain, en traversant
  arbres et jardinières) : règle 1 (pente la plus forte sur 2 m), règle 3 (montée entre deux paliers), règle 4 (bosses), règle 6 (arrêt sur du plat,
  dans un rond de 1 m). Il détaille le trajet refait, puis liste le reste de la ville. Mesuré de la même façon, la maquette d'avant le grand escalier
  avait 37 chemins trop raides, 14 presque verticaux, 31 sans palier, 26 bosses ; après : 30, 11, 25, 22 (le reste n'a pas été touché).
- `maquette3d/render_trajet.py <dossier> <x> <y> <taille> [vue=nom:x,y,z,vx,vy,vz] [arret=cle:cap] [dessus=non]` : des images de contrôle rapides
  (Workbench) : une vue de dessus, des vues en biais, des vues à hauteur d'yeux depuis un arrêt.
- **La mesure d'avant (ancienne méthode, seulement les dalles des allées, en ligne droite d'un arrêt à l'autre). Le 10 décembre à 20 h 20 : sur 60 chemins
  mesurés, 30 ont un passage à plus de 35°, 21 à plus de 45°, 11 à plus de 60° (presque à la verticale), et 21 montent puis redescendent.**
  Les pires : `s2`–`s3` (81°), `m4`–`s3` (80°), `c`–`s3` (79°), `o`–`o2`, `s5`–`s6`, `b1`–`n1`, `s4`–`s6`, `b1`–`b2`. Romain l'a vu dans Blender :
  « la maquette Blender, elle est affreuse », « des escaliers dans tous les sens », « des murs de partout qui ressemblent à rien », « sur des
  montées quasiment à la verticale, tu peux pas mettre des escaliers ». Cause : les escaliers sont posés tout seuls en ligne droite d'un arrêt à
  l'autre, quelle que soit la pente. **Il demande des RÈGLES** (« on peut pas établir des règles ? les escaliers, c'est de tel degré à tel degré
  maximum… si tu veux monter haut, il faut poser les escaliers de façon qu'on puisse monter »). **Règles proposées à Romain, PAS ENCORE VALIDÉES,
  rien de construit** : (1) un escalier ne dépasse jamais 35° (un bel escalier fait environ 30°) ; en dessous de 8°, une allée sans marches ;
  (2) si c'est trop haut pour la ligne droite, le chemin fait des lacets avec des paliers, ou il contourne ; (3) un palier tous les 3 m de montée
  et à chaque tournant ; (4) entre deux arrêts, un chemin monte ou descend, jamais les deux ; (5) des escaliers droits, dans l'axe de l'endroit
  où ils mènent ; (6) un arrêt tombe toujours sur un endroit plat qu'on reconnaît ; (7) après chaque construction, ce programme vérifie tous les
  chemins. **(8) ajoutée par Romain à 21 h 19 : « chaque immeuble, chaque entrée d'immeuble doit être accessible par un escalier ou par un
  chemin »** — aujourd'hui les chemins ne relient que les arrêts : aucun ne va jusqu'à une maison ; sur les 62 maisons du plan, 35 ont leur
  centre à moins de 6 m d'un chemin, 22 entre 6 et 12 m, 5 à plus de 12 m (15 m au plus). Il faudra donc : une porte par bâtiment, du côté du
  chemin le plus proche, un petit accès jusqu'à elle (dans les règles 1 à 4), et rapprocher ou enlever les bâtiments qu'on ne peut pas desservir.
  **(9) ajoutée par Romain à 21 h 24 : « il faut une entrée à chaque bâtiment »** (une porte visible sur chaque volume, maisons comprises). Autres idées dites à la voix le même soir, **pas tranchées** : dépouiller la maquette (la richesse vient de la peinture, pas des
  blocs) ; refaire d'abord un seul petit trajet ; ou une dizaine de grands lieux en relief au lieu du pas à pas (Romain : « je trouvais ça génial,
  le déplacement pas à pas », « j'aimerais bien encore y croire »).
- **Les lanternes sur pied et les murets des allées (10 décembre, 21 h 25)** : Romain, 21 h 20 : « tu enlèves tous les pylônes » → **fait** : plus
  de lanternes sur pied le long des allées ni dans le sol libre (`LANTERNES_SUR_PIED = False` dans `build.py`). Restent les deux pylônes à lanterne
  du parvis (ils sont sur l'image des combats) et les grands piliers de la voûte (ils sont sur son image de référence) : **à lui confirmer**.
  Puis : « et les escaliers, tu mets pas de petits murs à côté ? », « à chaque fois, tu as mis des rambardes ? des murets autour ? » : c'était
  une **question**. Réponse : oui, un muret de 95 cm était posé tout seul le long d'une allée ou d'un escalier dès que le sol à côté était plus
  bas de 90 cm, et sur les ponts ; d'où les « murs de partout ». **Romain, 21 h 22 : « c'est des murs un peu compliqués à gérer, donc pour
  l'instant, enlève-les »** → enlevés (`MURETS_DES_ALLEES = False` ; les parapets des ponts restent). Et encore : « tu m'enlèves aussi tous les
  petits pylônes lumineux, tu en as mis partout, et n'importe où surtout », « il va falloir tous les enlever, ils sont tous posés n'importe
  comment ». Les remettre plus tard, bien placés, reste à décider.
  **Les blocs roses (les massifs de fleurs)** : Romain, 21 h 23 : « il y a énormément de blocs roses… il va falloir tous les enlever, ils sont
  tous posés n'importe comment » ; 21 h 28 : « ouais, vas-y » → **tous enlevés** (`MASSIFS_ROSES = False` dans `build.py`) : les fleurs seront
  demandées à la peinture. Les jardinières de marbre et leurs buissons restent. **Le « go » pour les neuf règles est donné (Romain, 21 h 32 : « les 2 ») : refaire d'abord UN
  seul trajet avec elles (conseillé : la montée du Grand marché au parvis, `mk` → `m4` → `k` → `y1`), le lui faire juger dans Blender.** **Fait le
  10 décembre à 22 h 15 : voir « Le grand escalier du temple », plus bas.**
- `maquette3d/render_enchainement.py 1344 18 dossier b4:v v:e` : des vues « à la Riven », depuis un arrêt vers l'arrêt suivant, à hauteur d'yeux ; il dit
  aussi où tombe l'arrêt suivant dans l'image (l'endroit où cliquer). Détail : `essais-peinture/LISEZ-MOI.md`, essai 7.
- `maquette3d/render_vue.py b1 178 1024 24 dossier [depth]` : une vue normale (pas à 360°) depuis un arrêt, cap en degrés (0 = nord, 180 = sud).
  En plus, si on veut : `x=364 y=78.5` (se décaler, en unités du plan), `dz=2` (monter, en mètres), `plonge=4` (regarder vers le bas, en degrés),
  `focale=30` (24 par défaut ; 70 = un zoom), `nom=…` (le nom du fichier).
- `maquette3d/export_glb.py` : la copie `.glb` (pour un Blender plus ancien : Fichier > Importer > glTF 2.0 ; sans les caméras à 360°).
- Les images sortent en `Arret_NN_clé_Nom_blocs.png` et `…_profondeur.png` (blanc = près, noir = loin ; valeur = 1 / (1 + distance / 6 m)).
  **Les 44 vues à 360° ne sont pas dans le dépôt** : 31 avaient été calculées sur une maquette plus ancienne, à refaire quand la maquette sera densifiée.
- `essais-peinture/` : l'image de référence de Romain, les deux essais de peinture, le texte exact donné à Nano Banana 3.

## Pour changer quelque chose
- **Un lieu, une maison, un arrêt** : changer `plan/plan.html`, puis `export.py`, `build.py`, et refaire les vues des arrêts touchés.
  Les grands bâtiments sont écrits deux fois : leur dessin dans `plan.html` et leur volume dans `build.py` (mêmes coordonnées du plan).
- `build.py` pousse tout seul les maisons qui gênent un chemin ou un arrêt, et enlève les arbres plantés dessus.
- **Les couleurs de la maquette sont un code**, pas des couleurs à peindre : boîtes beiges = bâtiments ; blanc = marbre (colonnes, balustrades,
  jardinières, le temple) ; **sol gris = du rocher ; gris foncé sur ce qui monte (pentes, murs) = du rocher en pente** (jusqu'au 11 décembre, 18 h 09, c'était
  du vert, des jardins en terrasses et en espalier ; Romain : « je veux pas que Nano Banana il prenne ça pour de l'herbe… c'est des rochers… mets-moi du gris ») ;
  cônes verts = cyprès et arbres en pointe ; toits bleu nuit = ardoise ; jaune pâle qui brille = lanternes, braseros, portes éclairées ; bleu foncé = dômes ; jaune d'or = dorures ; boules vert foncé = arbres et buissons ; petits blocs
  roses = massifs fleuris ; pointes turquoise, violettes, ambre = cristaux ; petites boules jaunes = lanternes ; dalles beige clair = allées et
  escaliers ; grandes colonnes à anneaux dorés = piliers de la voûte ; bleu = eau.
- Dans `build.py` : les chemins sont calculés d'abord (`make_path`, `carve` : le sol est taillé le long de chaque allée, les pentes deviennent
  des marches) ; les petites formes sont réunies par couleur (`Batch`) ; le sol libre est meublé à la fin (grille `OCC` = ce qui est déjà pris).

## Les réparations autour de la maison ronde ; ce qui était étiré ; tous les vides comblés de jardins (12 décembre, 21 h 47 → 22 h 30) — À LIRE EN PREMIER
- **Romain (21 h 47)** : « répare tous les bugs autour de la maison ronde… il est entouré de murs, je sais pas trop pourquoi… enlève tout ça » ; « quand tu as
  reculé le palais, tu as élargi certains trucs, remets-les normalement » ; « toutes les zones où il n'y a rien, tu combles, tu mets des terrasses, des
  arcades… des massifs de fleurs… il faut que tous les trous soient comblés ».
- **La maison ronde** : la bande du recul (`RECUL_BANDE`) passe maintenant juste au sud d'elle (de son coin arrondi, de ses balustrades) : plus rien
  d'étiré ; ses murs de soutènement (qui montaient jusqu'à 18 m contre ce qui restait de l'ancienne falaise) ne sont plus faits ; au sud, la bande S1
  (x 404 à 480, jusqu'aux terrasses) est au niveau de la terrasse 2, qu'elle prolonge : une fontaine, des parterres rouges, des arbres ; la terrasse de la
  maison la domine de 66 cm (balustrades, deux petits escaliers) ; à l'ouest, au-dessus de la terrasse 1, et au nord de E2 : des murs à arcades ; à l'est,
  contre le plateau de la ville de l'est, un mur à arcades (« AUTOUR DE LA MAISON RONDE »).
- **Ce qui était étiré** par le recul (des jardinières, des haies, de petits arbres, des balustrades, des étals, dans les bandes de l'ouest et de l'est) : ils
  sont enlevés au lieu d'être déformés (`DECOR_COL_`, `DECOR_NOMS_`), et leur place est regarnie. La terrasse est du temple, dont le coin nord-est était
  dans la bande, n'y est plus : son dessus ne penche plus.
- **Les vides comblés** (« LES VIDES COMBLÉS », à la fin, avant les caméras) : la maquette est regardée d'en haut tous les 40 cm ; partout où l'on voit le sol nu
  (rocher à plat ou en pente douce, pas une paroi), à 40 cm au moins de tout le reste, des jardins : chaque coin de jardin a sa couleur de fleurs (ni bleu ni
  blanc) et des parterres tous pareils, en rangs, une fontaine au milieu s'il est grand, de petits arbres et de petits massifs dans ce qui reste ; sur une
  pente, un socle de marbre (une petite terrasse). Environ 1 300 parterres, 860 petits arbres, 26 fontaines. Rien de ce qu'on verrait sur l'image des
  combats. Pas de maison (chaque maison doit avoir sa porte et son chemin : règles 8 et 9).
- **Vérifié** : les règles des chemins (tout passe sauf y1 → y2, connu) ; l'image des combats : un trait fin le long du bord de la terrasse est, à gauche
  (son dessus ne penche plus) — `essais-peinture/Reparations - image des combats avant apres.jpg`.
- **À voir avec Romain** : les jardins en rangs sont peut-être trop réguliers (ou trop nombreux) ; les parois et la roche trop raide restent nues ; des
  maisons à la place de certains jardins (il faudrait leur faire une porte et un chemin).
- **Fichiers** : `essais-peinture/Reparations et vides combles.jpg` ; `essais-peinture/codes/` ; la maquette (`.blend`, `.glb`). La construction prend
  maintenant environ 2 min 40 (le regard d'en haut).

## Le tour des terrasses : à gauche, le ravin remplacé par leur prolongement ; à droite, trois terrasses sur la gorge du canal, l'eau passe dessous (12 décembre, 21 h 03 → 21 h 43) — FAIT (voir au-dessus)
- **Romain (21 h 03)** : « fais en sorte que les terrasses, elles fassent le tour. Carrément le tour, et qu'elles aillent à droite et à gauche du temple. Et
  pour le côté droit, c'est là où il y a l'eau. L'eau, elle pourrait passer sous les terrasses. » ; proposé (21 h 10) : à droite, remplacer la voûte de rocher
  au-dessus du canal (l'entrée de la grotte) par des terrasses sur des arches, le canal dessous ; à gauche, remplir le ravin de roche, sans toucher aux
  maisons ni aux chemins ; rien ne change sur l'image des combats → **« ouais, vas-y »** (21 h 23).
- **À gauche** (`E_RECTS`, ajoutés à `T_RECTS`) : les terrasses se prolongent jusqu'à x 496 : E2 (à côté de la terrasse 2, au niveau de la 3 : un mur à arcades
  au-dessus de la 2), E3 (la 3 prolongée), E4 (la 4 prolongée jusqu'au mur nord de la terrasse est, y 640). Vers l'est, un mur à arcades descend vers la
  ville de l'est (pas de talus : il monterait sur le chemin e4 → s6) ; au nord et au sud, la roche monte. Jardins : un kiosque et des parterres violets sur
  E2 + E3, une fontaine, des statues et des parterres jaunes sur E4, de petits arbres. Ce qui était dans le ravin (murets, fleurs, petits arbres) est enlevé
  (`vider_`).
- **À droite, côté de l'eau** (`WX`, `WZ`, `W_RECTS`) : trois terrasses descendent vers l'ouest depuis la terrasse ouest du temple (18,07 m) : W1 au niveau
  du parvis (15,27 m), W2 (12,63 m), W3 (9,99 m), de y 607 à 655, au-dessus de la gorge du canal, là où était l'entrée de la grotte (la voûte de rocher, les
  stalactites, le petit canal du bassin et sa chute sont enlevés à cet endroit ; plus au sud, le rocher de la grotte reste, avec le grand bassin). Le mur
  nord et le mur ouest de la plus basse : trois étages d'arcades (grandes en bas, les pieds dans la gorge) ; **le canal passe dessous** et sort par les grandes
  arches ; **l'eau du bassin passe sous W2 et W1 et tombe en cascade** par une arche du mur nord, dans le canal. D'un niveau à l'autre : une volée de 17
  marches le long du mur, un palier en haut (la balustrade de la terrasse ouest est ouverte en haut de la première). Jardins : parterres (orange, jaune,
  violet), fontaines, une statue, de petits arbres ; pas de kiosque (il dépasserait le parvis).
- **Vérifié** : l'image des combats ne change pas (identique à la livraison de 20 h 27) ; les règles des chemins : comme avant (tout passe sauf y1 → y2).
- **Pas fait / à voir** : derrière le temple, rien (la roche monte jusqu'à la paroi, comme Romain l'a demandé à 18 h 29) ; entre E4 et la terrasse est, un coin
  de rocher reste (x 405–460, y 607–640, tout près du parvis : pas touché, par prudence pour l'image des combats) ; le mur nord des terrasses
  de l'eau est très haut (22 m depuis le fond de la gorge) : à voir si Romain le trouve trop massif.
- **Fichiers** : `essais-peinture/Le tour des terrasses.jpg` (la planche) ; `essais-peinture/codes/` ; la maquette (`.blend`, `.glb`).

## La montée du palais en terrasses, comme l'image de référence : recul de 20 m, palais baissé de 6 m, quatre terrasses à arcades et un grand escalier droit (12 décembre, 18 h 28 → 20 h 27) — FAIT (voir au-dessus)
- **Romain (18 h 28 – 18 h 41, à la voix, au retour de l'étape 1)** : 25 m, « peut-être un peu trop reculé » → **20 m** ; **baisser le palais** (« ouais » à 6 m) ;
  « je veux pas qu'on ait l'impression que le palais soit posé sur un carré en hauteur », « pas de mur droit », « derrière le palais… ça continue de monter
  vers la roche du mur », à gauche et à droite « une descente douce de montagne », la grotte « plus loin… pas collée au palais » ; puis, sur son image de
  référence de la ville d'Elyra : **« des grands espaliers balconnés, avec des grandes terrasses, et un escalier un peu droit »**, « sur le côté… des sortes
  d'aqueducs… où les gens marchent dessus » ; **« Vas-y, lance tout ça… bien dense… tu respectes bien toutes les règles… des jolis jardins, des kiosques, des
  trucs jolis sur les balcons, avec les aqueducs sur le côté »**.
- **Le recul** : `RECUL` = 100 unités (20 m) ; **`BAISSE` = 6 m** : tout ce qui recule descend aussi, dans la même proportion (au sud de la bande : 6 m, dans
  la bande : de 0 à 6 m) ; la caméra de l'image des combats recule et descend avec le parvis.
- **La montée en terrasses** (« LES TERRASSES DU PALAIS ET LE GRAND ESCALIER », après le recul) : du marché (2,1 m) au parvis (15,3 m), **quatre terrasses**
  de 6,4 m de profondeur, 2,6 m l'une au-dessus de l'autre ; devant chacune, un mur de marbre à arcades aveugles et une balustrade (avec des vasques fleuries
  sur un pilier sur deux) ; au milieu, dans l'axe du temple, **un grand escalier droit** de cinq volées de 17 marches (15,4 cm sur 30 cm, 27°), des paliers
  de 1,6 m. Sur chaque terrasse : une rangée de grands parterres à bordure de marbre (**une couleur de fleurs par terrasse** : rose, rouge, violet, jaune),
  une deuxième rangée de parterres plus petits, des **kiosques ronds à coupole** (terrasses 1 à 3 ; pas sur la 4ᵉ : aucun toit ne dépasse le parvis, le plus
  haut est à 14,7 m), des fontaines, des statues dorées, de petits arbres en bac, des bancs, et au pied du mur arcadé du fond une rangée de jardinières
  fleuries. À l'est, les terrasses 2 à 4 s'élargissent jusqu'à x 460 (de grands parterres, une fontaine ; une loggia à colonnes et toit fleuri sur la 3ᵉ).
  **L'aqueduc** : à l'ouest, au-dessus du canal, les terrasses 2 à 4 sont portées par deux étages d'arches (grandes en bas, les pieds dans l'eau ; petites en
  haut) ; sur le dessus, le long de la balustrade, une rigole où l'eau coule d'une terrasse à l'autre en petites cascades.
- **Derrière le palais** : le creux entre le temple et la paroi est comblé, la roche monte jusqu'à la paroi (jusque juste sous ce qu'on voit sur l'image des
  combats). **Le hangar des golems** : sa porte de pierre, dans un portail de marbre (pilastres, fronton, médaillon doré), est dans le mur du pied, à l'ouest de
  l'escalier, au niveau du marché ; un couloir sous les terrasses rejoint l'ancien.
- **Les arrêts de la montée** : `m4` (au pied, sur le marché) ; `gW` et `k` sur les terrasses 2 et 4, juste à l'est des paliers (sur le palier même, à 1 m de
  l'arrêt on serait sur une marche) ; `gA` sur le parvis, 1,6 m après la dernière marche.
- **Les chemins qui traversent la bande** (à l'ouest vers g3, à l'est vers s6 et p4, et les petits chemins d'entrée voisins) : avec la baisse, ils penchaient.
  Maintenant chaque chemin est **dessiné dans le plan d'après** (sa vraie longueur, ses vraies hauteurs), puis ramené dans le plan d'avant point par point,
  relevé de ce que le recul lui fera descendre (`recul_inv`, `recul_coudes`, `vers_avant_w`) ; le terrain de la bande est retaillé sous les chemins sur le
  terrain d'après ; les petits chemins d'entrée sont cherchés avec les longueurs, les hauteurs et les angles d'après. Loin de la bande, rien ne change.
  `chemins.json` a maintenant un point par unité du plan d'après (avant, dans la bande, un point pour six unités : la vérification sautait des marches).
- **Vérifié** : **les règles des chemins passent toutes** (61 chemins, 61 petits chemins d'entrée, les arrêts à plat) sauf l'exception connue (l'escalier du
  temple, y1 → y2) ; **l'image des combats** : la même que l'étape 1 sauf la bande tout en bas (sous la balustrade du parvis : le haut du grand escalier) et
  le coin en bas à droite (la tour de l'eau enlevée, demandé) ; un trait fin à gauche (le bord d'un mur) — voir `essais-peinture/Montee du palais - image des
  combats avant apres.jpg`.
- **Pas encore fait** (à voir avec Romain) : **la grotte plus loin du palais** (sa cascade est en haut à droite de l'image des combats : la déplacer change
  l'image) ; **les descentes douces sur les côtés** : à l'ouest, le canal longe les terrasses (c'est l'aqueduc qui fait le côté) ; à l'est, au-delà de
  l'élargissement, la roche descend encore raide vers le cratère de la maison ronde ; des maisons en terrasses sur les flancs.
- **Fichiers** : `essais-peinture/Montee du palais en terrasses.jpg` (la planche) ; `essais-peinture/codes/` ; la maquette (`.blend`, `.glb`).

## L'essai « Street View » du belvédère au kiosque du pont (12 décembre, 18 h 49 → 19 h 35) — dans `street-view/LISEZ-MOI.md`
- Une vue tous les 5 m sur `b1 → b2 → b4`, peintes en chaîne par Nano Banana 3 : la peinture d'une vue est reportée sur la suivante avec les
  positions 3D de la maquette, il ne repeint que ce qui n'était pas visible. En ligne hors du jeu : https://claude.ai/artifact/SfS2co1nP3GJs2LBXDPv4J.
  La maquette n'a pas changé.

## Le recul du palais, étape 1 : le sud recule de 25 m, la crevasse devient une montagne, une montée en lacets ; la porte du hangar dans un éperon (12 décembre, 17 h 03 → 18 h 19) — FAIT (voir au-dessus)
- **Romain (17 h 03, sur le plan proposé : 25 m, la caméra des combats reculée avec, en deux étapes)** : **« Ok, vas-y, fais-moi ça. »** Il n'a pas répondu
  pour le plateau de l'est : **tout le sud recule, sur toute la largeur de la caverne** (le plateau de l'est aussi, au sud d'une ligne qui passe entre ses
  maisons), pour que la caverne, la voûte et la ville au loin reculent d'un bloc et que le fond de l'image des combats reste le même.
- **Comment c'est fait** (`build.py`, `RECUL_PALAIS`, `RECUL` = 126 unités = 25,2 m, un nombre pair pour que les rangées du terrain retombent pile) : toute la
  maquette est encore calculée sur le plan d'avant (`plan.json`, et tout le code d'avant) ; puis, juste avant les caméras (« LE RECUL, APPLIQUÉ »), tout ce
  qui est au sud de la bande `RECUL_BANDE` (des points (x, N, S) : au nord de N rien ne bouge, au sud de S tout recule de 126) est poussé vers le sud ;
  dans la bande, le décalage va de 0 à 126. Le terrain, la voûte, l'eau, les allées et les escaliers s'étirent point par point ; un bâtiment d'un seul
  tenant (moins de 70 unités, dans les maisons, les grands bâtiments ou la ville au loin) recule d'un bloc, avec ce qui est posé dessus ; le reste, morceau
  par morceau (un morceau de plus de 4 unités dans la bande s'étire, pour rester le long de son chemin) ; les objets placés (cristaux, golems) : leur place.
  Le terrain est refait à l'avance avec des rangées régulières dans le plan d'après (`grid_mesh`). La bande passe par le flanc nord de la colline de la
  grotte, le pied de la falaise du grand escalier (468 → 506), entre la maison ronde et la terrasse est, puis à travers le plateau de l'est (572 → 610).
  Pourquoi pas « décaler pour de bon toutes les coordonnées » (l'idée de 15 h 23) : des milliers de coordonnées écrites dans `build.py` ; le recul calculé à
  chaque construction garde tout ensemble. **Les coordonnées de `chemins.json` et des vues (`render_trajet.py`…) sont celles d'après le recul** ; `plan.json`
  et `entrees.json` restent dans le plan d'avant.
- **La montagne** (« LA MONTAGNE ET SA MONTÉE ») : elle remplit la crevasse de x 279 (la rive du canal) à 492 (le bout de l'escalier de l'est), de ce qui ne
  bouge pas au nord (le marché, le bord du cratère de la maison ronde) à ce qui a reculé au sud (le parvis, la terrasse est) ; au milieu, du niveau du marché
  (y 468) au niveau du parvis (y 632) : une pente qui se raidit vers le haut (16° au pied, 37° en haut, 30° en moyenne), des croupes et des ravines qui
  descendent la pente en serpentant (± 1,5 m). Les carreaux raides sont en roche nue. Ce qui était dans la bande et se retrouvait dans la montagne (des
  fleurs et des jardinières étirées du bord du cratère) est enlevé ; le grand escalier en lacets d'avant et la tour de l'eau sont enlevés.
- **La montée** : du marché (une esplanade au niveau du marché, l'arrêt `m4` « Pied de la montée du palais ») au parvis (`gA`, dans l'axe du temple), quatre
  rampes en lacets à 55° de la pente, de tournant en tournant (des ronds de 2,8 m, un « cou » de 2,4 m vers chaque volée), 7 volées de 17 marches de 16 cm
  sur 30 cm, un palier de 1,2 m au milieu des rampes de deux volées ; tournants en (373, 487), (317, 525) = `gW`, (373, 564) = `k`, (317, 602), (345, 628).
  La roche est taillée autour (au-dessus des marches : une coupe raide ; au-dessous : un talus). Des balustrades de marbre tout le long et autour des
  tournants (pas du côté du parvis : ça se verrait en bas de l'image des combats).
- **Le hangar des golems** : sa porte (la même arche de pierre) s'ouvre au palier du milieu de la deuxième rampe (10,4 m, comme l'ancien palier 3), sur une
  petite terrasse taillée dans un éperon de roche ; un couloir de 15 m sous la montagne rejoint l'ancien (la salle et les golems ne changent pas).
- **Vérifié** : l'image des combats est la même (la caméra recule de 25,2 m avec le parvis) sauf la bande tout en bas (sous la balustrade du parvis : la
  montagne au lieu des murs du grand escalier) et le coin en bas à droite (la tour de l'eau enlevée, demandé) ; les règles des chemins : comme avant (une
  seule exception connue, l'escalier du temple) ; la montée : 16 cm, 30°, un palier toutes les 17 marches.
- **Pas encore fait (étape 2)** : les maisons, les kiosques, les petits monuments dans le style de l'image de référence, sur la montagne et dans les bandes
  étirées des côtés (à l'ouest, le canal passe maintenant dans une gorge ; à l'est, les jardins du plateau sont un peu étirés). Les maisons que Nano Banana
  copie-colle : à voir avec Romain plus tard.
- **Fichiers** : `essais-peinture/Recul du palais - etape 1.jpg` (la planche) ; `essais-peinture/codes/` (les images codes refaites : la tour de l'eau n'est
  plus dans la légende) ; la maquette (`.blend`, `.glb`).

## Retour à la maquette d'avant la montée en deux étages ; à venir : reculer le palais et faire une vraie pente de montagne (12 décembre, 15 h 14 → 15 h 23) — FAIT (voir au-dessus)
- **Romain (15 h 14, avec son image de référence de la ville d'Elyra)** : **« ça ne fonctionne pas. La paroi est toujours trop haute. Moi, je veux vraiment un
  truc naturel… La pierre, elle est jamais naturellement droite comme ça »** ; **« repartir sur la sauvegarde d'avant et vraiment élargir énormément pour faire
  une pente beaucoup plus douce… avec un escalier qui monte le long et l'escalier dans la roche. Après, il y a plein de maisons »** ; **« tu recules énormément
  le palais. Tu pousses tout, ça va créer une sorte d'énorme crevasse à combler… on repousse aussi la grotte qui est à sa droite… de pas mal de mètres »** ;
  **« sur la montagne que tu vas créer en pente douce… tu fais monter un escalier, tu mets encore des jolis monuments… des petits kiosques… toujours dans
  l'architecture de l'image de référence, c'est très important »** ; **« le palais d'Elyra, la grotte qui est à droite et aussi tout ce qui est à gauche, tu le
  gardes, c'est juste que tu le repousses. Et après tu combles. Mais je veux vraiment que ça soit une pente naturelle de montagne. »**
- **Fait** : la maquette revient à celle du 11 décembre, 20 h 19 (commit `e0f2448` : `maquette3d/`, `essais-peinture/codes/`) ; la montée en deux étages est
  enlevée (sa planche reste pour mémoire).
- **Proposé à Romain, en attente de son « go »** (planche `essais-peinture/Recul du palais - plan.png`) : reculer d'environ 25 m tout ce qui est au-dessus de
  la falaise (le parvis et le palais, la grotte et la colline de droite avec le bassin, la cascade et la grande falaise, la terrasse est et son escalier, et
  tout ce qui est derrière jusqu'au fond de la caverne) ; la caméra de l'image des combats recule avec, donc l'image ne change pas ; combler la crevasse par
  une pente de montagne (environ 30°, sans paroi droite), un escalier qui monte le long et dans la roche, des maisons, des kiosques et de petits monuments
  dans le style de l'image de référence. Question : le plateau de l'est (les quartiers à gauche, après l'escalier est) recule-t-il aussi ?

## La montée du temple en deux étages : la petite place au milieu, des maisons dans la pente ; la tour de l'eau enlevée (12 décembre, 13 h 07 → 13 h 53) — REFUSÉ, ENLEVÉ (voir au-dessus)
- **Romain (à la voix, après ses essais de peinture avec Nano Banana)** : **« la falaise, là où il y a l'escalier pour monter au temple, la falaise droite comme ça,
  il n'arrive pas à me faire un truc joli… c'est vraiment très moche »** ; **« que cet endroit soit plus large, qu'on puisse faire même un petit endroit
  intermédiaire, que ce soit une pente un peu plus douce… on pourra peut-être mettre des maisons »** ; **« l'horrible bâtiment que tu m'as fait sur le côté…
  celui avec tous les étages… il faut l'enlever »**. Il proposait de reculer le temple ; ça aurait changé l'image des combats (son bas, c'est le bord du parvis) et
  déplacé la moitié de la ville. Proposition A (le temple et le parvis ne bougent pas, la place est prise au sud du marché et à la tour) : **« ok, vas-y, essaye la A »** (13 h 20).
- **Fait (`build.py`, « LA MONTÉE EN DEUX MURS », « LES MAISONS DE LA PENTE », « LES MAISONS DU QUAI »)** :
  - **Le marché finit à y = 458** (`MARCHE_Y1`, avant 468 : 2 m de moins) ; plus d'esplanade sous la colonnade.
  - **Trois rangées au lieu d'un seul mur de 19 m** : **la rangée du bas** (y 458 → 470), du pied (au bout du marché, à l'est) vers l'ouest, 3 volées jusqu'à
    **la petite place, à 10,4 m** (x 292 → 344,5, y 470 → 495) et sa terrasse (jusqu'à x 409, le long de la rangée du milieu) ; **la rangée du milieu** (y 483 → 495),
    de la petite place vers l'est, 2 volées jusqu'au palier du cratère ; **la rangée du haut** (y 495 → 507) : comme avant, jusqu'au parvis dans l'axe du temple.
    Les murs : 8 m sous la petite place, 11 m au-dessus (au lieu de 19 d'un coup).
  - **Des maisons dans la pente** : deux sous les volées de la rangée du bas (leur porte sur le pont du marché), deux dans le mur du fond de la petite place (de
    part et d'autre, la porte du hangar des golems reste libre), une sur le canal contre le mur ouest de la petite place (sa porte d'eau) ; façades, bandeau
    d'étage, fenêtres, balcon, petit toit d'ardoise.
  - **La tour de l'eau est enlevée** (`TOUR_EAU = False`) ; à sa place, au pied du mur de la terrasse ouest, **deux maisons du quai** l'une sur l'autre (jusqu'à 13,9 m).
  - Les arrêts : **`m4` (le pied) au bout du marché (393, 453)**, **`gW` sur la petite place (316, 480)** (« La petite place du grand escalier »), `k` et `gA` comme avant.
  - Sous le bord du parvis (caché), le terrain d'avant est remis tel quel (`terrain_bord_parvis.npz`) : sans lui, les murs du haut du grand escalier changeaient
    tout en bas de l'image des combats.
- **Vérifié** : règles des chemins (1 seul passage trop raide, connu ; 60 chemins d'entrée bons ; tous les arrêts sur du plat). **L'image des combats** : ne
  change que le coin en bas à droite (le toit de la tour de l'eau n'y est plus ; on voit la terrasse ouest derrière) ; **nouvelle référence : `combat_apres54`**.
- **Planche** : `essais-peinture/Montee du temple en deux etages petite place - vues.jpg` (avant / après, et quatre vues).
- **En attente de Romain** : son avis (et ses essais Nano Banana sur ces nouvelles vues) ; les maisons que Nano Banana copie-colle (« on verra ensemble plus tard »).

## L'horloge des deux roues refaite ; le grand laboratoire élargi et refait ; les golems du Pisteur dans le hangar ; le sol en gris (11 décembre, 18 h 03 → 20 h 18)
- **Romain (à la voix)** :
  - **l'horloge** (17 h 52, puis son image « Creating_watermill_clock_building » à 18 h 03) : **« un clocher… pas du tout dans le bon style »** ; **« les moulins à eau,
    qu'il y en ait un sur la rivière de droite et un autre sur la rivière de gauche »** ; **« le bâtiment tout en largeur… là où il y a la porte »** ; **« le moulin…
    quasiment collé au bâtiment qui est juste à côté de lui… un petit peu au-dessus »** ; **« créer sans doute une entrée, avec un nouvel escalier qui mène à la porte »** ;
  - **l'atelier d'alchimie** (17 h 54, puis son image « Creating_large_alchemist_building ») : **« que tu élargisses l'atelier d'alchimie… qui est derrière la serre…
    jusqu'à ce qu'il touche quasiment les autres bâtiments qui sont à sa droite et à sa gauche »** ;
  - **les golems** (18 h 05 et 18 h 07) : **« tu t'étais trompé de modèle de golem… les nouveaux modèles… on les avait utilisés pour la phase 1 et 2 du Pisteur de
    l'enquête 10 »** ; **« que tu mettes les grands de part et d'autre de l'escalier. Et plus on va au fond de la salle, plus c'est les petits »** ;
  - **le sol** (18 h 09) : **« une autre couleur que le vert pour tout ce qui est au niveau du sol… je veux pas que Nano Banana il prenne ça pour de l'herbe… c'est
    des rochers… mets-moi du gris plutôt »**.
- **Fait (`build.py`, `prepare_golems.py`, `mesure_chemins.py`, `image_code.py`)** :
  - **L'horloge des deux roues** (`HORLOGE_EAU`, `HE_X0…`) : un bâtiment tout en largeur entre les deux ruisseaux (x 220 → 240, y 304 → 332), à colonnes et fenêtres
    cintrées (30 fenêtres), sa porte à l'est sous un fronton, **un perron et un escalier de 11 marches** jusqu'à l'allée en boucle (refaite pour finir au pied de
    l'escalier) ; la tour à deux grosses horloges dorées (est et ouest) et à engrenages, pinacles d'or, dôme ; deux ailes ; **une roue à eau sur chaque ruisseau**
    (nord, collée à la maison voisine du dessus ; sud), avec leur axe et leur engrenage contre le pignon. De 3,25 à 25 m.
  - **Le grand laboratoire** : **élargi du nord au sud** (y 447 → 513 au lieu de 465 → 504, x 31 → 99), presque jusqu'à ses deux voisins ; **refait d'après
    l'image** : marbre blanc et or ; **une galerie de 5 arches** au rez-de-chaussée et une **terrasse à balustres** dessus ; un étage à fenêtres cintrées (clés
    d'or) ; **un avant-corps à deux colonnes, médaillon d'or et fronton** au milieu ; un grand toit d'ardoise bleu-gris ; **un grand dôme sur un tambour à
    12 colonnes** ; deux tourelles à dôme aux coins ; **la grande cheminée de marbre à trois anneaux d'or, sa lueur verte et sa fumée** (28 m) ; trois petites
    cheminées de laiton ; **une cour à balustres devant, avec quatre alambics**. Sa porte est au milieu de la façade est (vers la serre), sous l'arche du
    milieu ; son chemin d'entrée traverse la cour (`LAB_COUR`) et rejoint l'allée. La maison qui s'était collée devant sa façade se colle maintenant au sud.
  - **Les golems du hangar** : ce sont maintenant **les neuf golems de Tripo du combat du Pisteur** (rôdeur, bélier, réparateur, porte-dalle, mortier, javelot,
    cuirassé, faucheur, colosse : `prepare_golems.py`, tournés pour regarder l'entrée — vérifié sur une image de face ; leur peau refaite fermée, sinon leur
    ombre faisait des traînées sur le parvis des combats). **Les deux colosses (13 m) de chaque côté de l'escalier, puis des rangs de plus en plus petits jusqu'au
    fond** : faucheurs (3,6 m), cuirassés et javelots (3,2 m), mortiers et porte-dalles (2,9 et 2,7 m), béliers et réparateurs (2,1 et 1,9 m), rôdeurs (1,45 m).
    Chaque golem est vérifié point par point sous la voûte (40 cm de marge). **70 golems** (avant : 156 ; les nouveaux modèles sont bien plus massifs).
  - **Le sol en gris** : le terrain plat en **gris rocher**, ce qui monte (pentes, murs en espalier) en **gris foncé** — plus de vert au sol (les arbres, les
    buissons et les massifs restent verts).
- **Vérifié** : règles des chemins (comme avant : 1 seul passage trop raide, connu ; 60 chemins d'entrée, tous bons). **L'image des combats** : rendue avec les
  anciennes couleurs, **pas un pixel ne bouge** ; seule la couleur du sol change (gris) : **nouvelle référence : `combat_apres53`**. Les images codes
  (« Vue ensemble », « Camera de l image des combats ») refaites.
- **Planche** : `essais-peinture/Horloge labo golems du Pisteur sol gris - vues.jpg`.
- À savoir : le `.glb` fait maintenant 75 Mo (la limite de GitHub est 100 Mo par fichier).

## L'étage de la maison ronde : les alcôves de la petite maison jusqu'au grand mur, le petit arc de cercle ; la tour de l'eau sur toute sa hauteur (11 décembre, vers 18 h → 19 h 11)
- **Romain (à la voix, vers 18 h, avec l'image « question_pente »)** : **« les arcades, elles doivent partir du bâtiment au-dessus des 3 arbres… il y a déjà les
  3 fenêtres de dessinées, mais elles sont cachées par la texture du terrain… il faut que tu enlèves la texture du terrain »** ; **« tu les prolonges un petit
  peu plus sur la gauche, au moins une arcade de plus, voire 2 »** ; **« tu la fais prolonger pour qu'elle rejoigne les arcades du deuxième étage du grand
  mur… pour que les 2 se rejoignent, il faut faire un petit arc de cercle… qu'elles soient à peu près au même niveau »** ; **« au-dessus de cette arcade, une
  surface plane, et tu viens poser le grand bâtiment rond… tu le décales un petit peu »** ; **« fais gaffe aux bugs de terrain… que les abords soient propres…
  la règle des jardins autour du bâtiment »** ; pour la falaise, la cascade **et la tour**, que le bord droit de l'image des combats change : **« oui, j'accepte »**.
- **Fait (`build.py`)** :
  - **Sous la petite maison** (la maison 101, au-dessus des 3 arbres du balcon) : le talus qui cachait ses alcôves est enlevé (le sol au niveau de la voie
    sacrée, jusque sous le plein de marbre) ; **le mur à alcôves est prolongé de 2 baies vers le nord** (de y = 380 à 432 : 5 alcôves en tout).
  - **L'étage de la maison ronde** (`MR_ARC`) : la rangée d'alcôves continue de la petite maison, le long du marché et du balcon sud, puis **tourne en un petit
    quart de cercle** (rayon 3 m, trois alcôves) **et rejoint le bout du grand mur du grand escalier** ; dans le quart de cercle, devant l'esplanade, **les deux
    rangs, comme sur le grand mur, aux mêmes niveaux** (2,21 → 4,93 → 7,65 m) ; balustrade tout du long. Devant le quart de cercle, l'esplanade du pied du grand
    escalier continue ; le balcon sud a son bord et sa balustrade de ce côté.
  - **La maison ronde un peu décalée vers les alcôves** (`MR_C` = (452, 492)), posée sur la terrasse à 8 m ; sous le dallage, un plein de marbre (le terrain ne
    perce plus) ; **les murs de soutènement autour sont des petits jardins en espalier** (vert, la règle des pentes) avec une couvertine de marbre ; des
    jardinières et des petits arbres autour de la maison.
  - **La tour de l'eau** : plus d'aile basse ; **le bâtiment entier monte jusqu'à 21,4 m** (x 252 → 283, cinq étages, quatre fenêtres par étage).
- **Vérifié** : règles des chemins (comme avant). **L'image des combats** : changent seulement le fond en haut à droite (la falaise et sa cascade) et, dans le
  coin en bas à droite, **le toit de la tour de l'eau** : accepté par Romain ; **nouvelle référence : `combat_apres52`**.
- **Planche** : `essais-peinture/Etage de la maison ronde arc vers le grand mur tour de l eau - vues.jpg`.
- **En attente de Romain** : **son image de référence du clocher** (pas encore reçue : seule l'image « question_pente » est arrivée) pour refaire l'horloge des
  deux roues (un moulin à eau sur la rivière de droite, un sur celle de gauche ; le bâtiment tout en largeur là où il y a la porte ; le moulin presque collé
  au bâtiment juste à côté, un peu au-dessus ; une nouvelle entrée et un escalier jusqu'à la porte) ; son image de l'atelier d'alchimie (à élargir).

## La grande falaise jusqu'au bassin, sa cascade, le petit pont, l'eau par-dessus la grotte ; la tour de l'eau ; la maison ronde sur son étage ; moins d'alcôves ; les cristaux jusqu'au plafond (11 décembre, 17 h 43 → 18 h 54)
- **Romain (à la voix, 17 h 43 – 17 h 51)** : **« les cristaux… fais-les arriver jusqu'en haut, jusqu'au plafond »** ; **« le bassin d'eau, je voulais qu'il soit relié
  à une cascade qui sortait de la falaise… tu rapproches la falaise, quitte à enlever certains bâtiments… tu fais attention à ne pas toucher aux piliers et au
  temple… le bassin, je veux qu'il soit beaucoup plus grand »** ; **« un petit bout de falaise… qui sort de nulle part, c'était pas ça que je voulais, c'était la
  grande falaise qui est derrière le temple… tu la fais venir jusqu'au bassin »** ; **« elle vient glisser le long de la falaise jusqu'au bassin… il est censé
  passer sous l'escalier… via une sorte de petit pont… et l'eau tombe par-dessus la grotte, pas par en dessous »** ; **« enlève toutes les galeries… garde juste
  les 2 premières, du bas… arrête-les au premier palier de l'escalier »**, **« les alcôves en bas, près de la rivière, tu les enlèves, et celles sur le côté
  droit »** ; **« une tour ou un bâtiment qui vient du bas, de là où il y a l'eau, jusqu'en quasiment en haut… ça comblerait tout le mur »** ; (la maison ronde)
  **« c'est pas du tout ce que je voulais… au pied de ce bâtiment-là, des alcôves… il y a une descente escarpée, enlève-la… qu'elles aillent jusqu'au deuxième
  étage des alcôves du mur, avec le grand escalier… il faut que tu crées un étage, et la tour ronde tu peux la poser sur cet étage »**. À voice-Claude :
  « même chose » sur les murs des terrasses du temple et le long de l'escalier de l'est : **« oui »** ; l'image des combats qui change sur son bord droit,
  pour la falaise et sa cascade : **« oui, c'est bon »**.
- **Fait (`build.py`)** :
  - **Les cristaux des deux piliers** partent du plafond (`PILIERS_CRISTAUX` : leur point d'attache = `CEIL_F` + 1,5 m).
  - **Le grand escalier du temple** : seulement les deux rangs d'alcôves du bas (`GE_ARC_KMAX = 1`), et seulement à l'est du premier palier (`GE_ARC_X0 = 338`) ;
    plus d'alcôves sur le mur nord de la terrasse ouest. **Les murs de la colline du temple** (terrasse est, mur est le long de l'escalier de l'est, mur sud,
    derrière le temple) : seulement les deux rangs du bas (`mur_arcades(…, n_rangs=2)`) : 40 → 25 arches.
  - **« LE GRAND BASSIN D'ELYRA », refait** (`LAC_ELYRA` ; `LAC_P`, `LAC_Z = 17,8 m`, `lac_pt(s, o)` le long de l'escalier s2 → g4, `LAC_PONT`, `LAC_CANAL`,
    `LAC_FALAISE`) :
    - **La grande falaise de derrière le temple avance**, sur le côté ouest, jusqu'au bord sud du bassin (`CAVE` passe par (257, 752), (251, 704), (244, 668),
      (150, 702) ; plus raide : `CAVE_K` 0,9 m par unité au lieu de 0,55). Le temple et les deux piliers ne bougent pas. **Le petit bout de roche de l'ouest est
      enlevé.** Les 5 maisons « au loin » qui étaient dans la nouvelle roche sont enlevées ; **le reste de la ville au loin ne bouge pas** (`LOIN_VIEUX` : le
      hasard est tiré comme avant dans ce coin, sinon toute la ville au loin d'après bougeait, jusque sur le bord gauche de l'image des combats).
    - **Le bassin, deux fois plus grand** (environ 18 m sur 17 m) : du long escalier à la falaise, jusqu'à x = 150 ; l'eau baissée à 17,8 m pour que l'escalier
      passe au-dessus. **La cascade sort d'une bouche noire, 17 m haut dans la falaise** (34,8 m), entourée de blocs de roche, **et glisse le long de la roche
      jusque dans le bassin**. Au nord et à l'ouest, là où le sol est plus bas, le mur du bassin a deux rangs d'alcôves (25) ; une balustrade sur la margelle
      (pas là où elle se verrait sur l'image des combats) ; la galerie à arcades de l'est est gardée.
    - **Le petit pont** : l'escalier s2 → g4 passe au-dessus de l'eau sur une arche en plein cintre (2,4 m d'ouverture, de 2 à 14 unités après l'arrêt s2), ses
      deux faces, sa clé, ses culées ; **l'eau passe dessous** et suit **un canal à ciel ouvert, taillé dans le dessus de la colline** (au-dessus de la grande
      grotte), entre deux murs de marbre, **puis tombe en rideau par-dessus le bord de la voûte de la grotte**, devant la droite de son entrée, jusque dans le grand
      canal. L'ancien passage dans l'ombre sous l'escalier et l'ancienne chute sont enlevés. Le sol sous le pont, dans le canal et dans le bassin est recreusé
      après les chemins (`LE CANAL DU BASSIN`, juste avant la grotte) : les talus de l'escalier l'avaient repris.
  - **« LA TOUR DE L'EAU »** (`TOUR_EAU`, nouveau) : contre le mur nord de la terrasse ouest du temple (y = 518), au-dessus du canal qui entre dans la grotte :
    **un haut bâtiment de cinq étages** (x 252 → 270, fenêtres en plein cintre, bandeaux, corniche à 21,4 m, balustrade), **une aile de quatre étages** (x 270 → 283,
    toit-terrasse à 17,9 m, la porte sur le quai) et **une tour ronde à dôme, les pieds dans le canal** (une porte sur l'eau). L'aile est plus basse parce
    qu'au-dessus de 19,25 m, à l'est de x = 271, elle se verrait sur l'image des combats (dans le coin en bas à droite : mesuré).
  - **« L'ÉTAGE DE LA MAISON RONDE »** (`MAISON_RONDE`, refait ; `MR_Z = GL[2] + 0,35 = 8,0 m`, `mr_terrasse()`) : **plus de gradins ni de pente** : une terrasse
    à 8 m (le haut du 2e rang d'alcôves du grand escalier est à 7,65 m), du pied de la maison 101 jusqu'après la maison ronde, et sur le talus raide entre le
    balcon sud du marché et le palier du cratère ; **sur ses faces qui donnent sur le marché et sur le balcon sud : un rang d'alcôves (aux niveaux du grand
    escalier, 4,93 → 7,65 m) et une balustrade** ; ailleurs, des murs de soutènement ; **la maison ronde posée dessus**, des jardins autour. Le pont vers le palier
    du cratère est enlevé (le palier retrouve sa balustrade côté est).
  - `image_code.py` : la tour de l'eau a sa couleur (`#ff1493`) ; la maison ronde, sa nouvelle description. Images codes refaites : la vue d'ensemble et l'image
    des combats (pas la vue depuis le belvédère ni la vue de dessus).
- **Vérifié** : règles des chemins (1 défaut connu, y1 → y2, comme avant ; règle 2 : 0 ; 60 chemins d'entrée bons). **L'image des combats** : seul le fond en
  haut à droite change (la falaise et sa cascade à la place de la ville au loin) : accepté par Romain (17 h 49) ; **nouvelle référence : `combat_apres50`**.
- **Planche** : `essais-peinture/Grande falaise bassin pont tour de l eau maison ronde sur son etage - vues.jpg`.
- **Pas joli, à revoir si Romain le dit** : à l'ouest du pont, entre l'escalier et le mur du bassin, le sol est en dents de scie ; les murs de soutènement
  derrière la maison ronde sont nus.
- **En attente de Romain** : **ses images de référence** pour (B) **refaire le clocher** (l'horloge des deux roues : un moulin à eau sur la rivière de droite, un
  sur celle de gauche ; le bâtiment tout en largeur là où il y a la porte ; les moulins presque collés au bâtiment juste à côté, un peu au-dessus ; une nouvelle
  entrée et un escalier jusqu'à la porte) et (C) **élargir l'atelier d'alchimie** derrière la serre jusqu'à toucher presque ses voisins.

## Les couleurs codes des bâtiments et l'image code pour la peinture (11 décembre, 17 h 33 → 17 h 37)
- **Romain (à la voix, vers 13 h 11)** : **« chaque bâtiment ait une identité… la liste des bâtiments… des couleurs un peu différentes, parce que Nano Banana
  va avoir du mal à différencier… ça aidera à la description »** ; d'accord pour une couleur code par bâtiment et **une deuxième image, l'image code**.
- **Fait** : **`maquette3d/image_code.py`** — la liste `BATIMENTS` (35 : le nom, ce qu'on cherche dans le nom des objets, la couleur, ce que c'est) ; il ouvre
  la maquette, **peint chaque bâtiment à plat dans sa couleur** (le reste en gris, le sol en gris foncé, l'eau en bleu sombre ; les dômes, colonnes et
  balustrades partagés restent en gris), et rend les vues demandées, à la même place que l'image en blocs :
  `python3 image_code.py <dossier> "camera=Vue ensemble" "camera=Camera de l image des combats" "vue=nom:x,y,z,vx,vy,vz" "dessus=x,y,taille_m"`.
  Il écrit aussi **`legende.png`** et **`couleurs-codes.md`** (le tableau, pour la demande au peintre : « sur l'image code, chaque couleur est un bâtiment »).
- **Rendu** dans `essais-peinture/codes/` : la vue d'ensemble, l'image des combats, la vue depuis le belvédère, la vue de dessus, la légende, le tableau ;
  la planche : `essais-peinture/Couleurs codes des batiments - planche.jpg`.
- **La liste de 14 h 30 – 14 h 34 est finie.**

## L'observatoire sur son socle à arcades ; le grand bassin d'Elyra, sa cascade et ses arcades (11 décembre, 17 h 01 → 17 h 33)
- **Romain** : (14 h 30) **« sous l'observatoire, dans la montagne, au lieu d'avoir une montagne aussi haute, on pourrait y avoir aussi une rangée de
  balustrades… comme ça »** ; (13 h 46) **« rapprocher un petit peu la paroi de la montagne et faire sortir une cascade de là… tout l'espace à droite, au lieu
  de la colline, un grand espace d'eau bien délimité avec des rebords… elle passe sous l'escalier et ensuite elle tombe en cascade là où il y a la grotte
  ouverte avec les stalactites »** ; (14 h 30) **« là où tu vas faire le grand lac, à la droite du palais… une sorte de balustrade… tout arcadé comme sur
  l'image »**.
- **Fait (`build.py`)** :
  - **« L'OBSERVATOIRE : LE SOCLE »** (`OBS_ARCADES`, `OBS_SOCLE`) : **la butte sous le parvis est abaissée de 5,6 m tout autour** ; le parvis est porté par
    **un socle rond à deux rangées d'arcades l'une sur l'autre** (54 arches en relief, comme un petit Colisée) ; les chemins qui montent au parvis passent.
  - **« LE GRAND BASSIN D'ELYRA »** (`LAC_ELYRA`, `LAC_P`, `LAC_Z`, `LAC_X`, `in_poly()`) : **sur la colline au-dessus de la grande grotte, au sud du long
    escalier** (à droite du temple quand on le regarde du belvédère), **un grand bassin** (12 m sur 8 à 15 m, l'eau à 19 m) bordé d'une margelle ;
    **à l'ouest, une paroi de roche rapprochée** d'où **la cascade sort d'une bouche noire** et tombe dans le bassin ; **le long de l'escalier, une arcade à
    jour avec sa balustrade** ; **à l'est, une galerie à arcades** contre la pente de la terrasse ouest du temple (son toit au niveau de la terrasse) ;
    **au nord, le canal de sortie passe sous l'escalier** (deux arches dans l'ombre, de chaque côté) **et tombe devant la grotte ouverte aux stalactites**,
    jusque dans le grand canal.
  - **Ce qui se voyait sur l'image des combats n'est pas fait** : la paroi était d'abord au sud du bassin (elle se voyait : passée à l'ouest) ; pas d'arcade au
    bord sud, pas de balustrade sur le toit de la galerie de l'est.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part ; la paroi ne touche pas le long escalier) ; **vue des combats identique au
  pixel près**. Images : `essais-peinture/Observatoire a arcades et grand bassin d Elyra - vues.jpg`.
- **Reste de la liste** : les couleurs codes des bâtiments (et une image code pour la peinture).

## Le cratère enlevé : la maison ronde aux arcades ; les balcons du marché ; sous la petite maison (11 décembre, 16 h 37 → 17 h 01)
- **Romain** (14 h 30 et 14 h 34, avec une capture vue du marché vers l'est ; le texte exact plus bas, « Demandé ensuite ») : enlever le cratère, une maison
  très originale à sa place, des arcades en arrondi dessous avec des jardins et une deuxième rangée ; les arcades aussi sous la petite maison ; à la place de
  la colonnade est du marché, des petites arcades dans la pente qui portent un balcon fleuri qu'on rejoint depuis la route, des deux côtés de l'escalier.
- **Fait (`build.py`)** :
  - **`CRATERE_ENLEVE`** : plus de cuvette (ni le premier creux, ni la forme, ni le fond brûlé). **Pour l'histoire : le cratère n'existe plus dans la maquette.**
  - **« LA MAISON RONDE AUX ARCADES »** (`MAISON_RONDE`, `MR_C`, `MR_SECT`) : à la place du cratère, au niveau du **palier du cratère** du grand escalier
    (15,8 m), qui y donne de plain-pied par un petit pont. Un podium rond ; du côté du marché (le « côté arrondi »), **deux gradins en arc de cercle : deux
    rangées d'arcades l'une au-dessus de l'autre** (18 arches, une galerie derrière chacune), **un jardin sur chaque gradin** (jardinières fleuries, petits
    arbres, balustrades). **La maison** : une loggia de dix arches autour d'un noyau, un étage rond à hublots éclairés, une terrasse à balustrade, un dôme et
    sa lanterne, une petite tour à flèche derrière. Les anciennes terrasses en arc, au bas de la pente, sont enlevées.
  - **« LES BALCONS DU MARCHÉ »** (`BALCONS_MARCHE`) : **la colonnade est du marché est enlevée** ; à sa place, **des deux côtés de l'escalier de la voie
    sacrée, une rangée de petites arcades** (8 arches, une galerie au niveau du marché derrière) **qui porte un balcon au niveau de la route** (4,9 m) : des
    jardinières fleuries, des petits arbres, une balustrade au-dessus du marché et du côté de l'escalier ; **on y entre de plain-pied depuis la voie sacrée**
    (au nord) et depuis le palier du bas de la voie sacrée (au sud) : plus de barrière entre la route et le balcon.
  - **`ARCADES_MAISON101`** : **sous la petite maison à dôme** (la maison 101, à l'est de la voie sacrée), un mur plein sous son portique, et une rangée
    d'arcades en relief côté route (3 arches).
  - Deux outils de plus : `secteur()` (un morceau de couronne), `jardiniere_fleurs()`.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; **vue des combats identique au pixel près**. Images :
  `essais-peinture/Maison ronde aux arcades et balcons du marche - vues.jpg`.

## L'horloge des deux roues à eau ; les arcades de la grande falaise (11 décembre, 15 h 26 → 16 h 37)
- **Romain (à la voix, 15 h 26)** : **« allez, au travail alors. Si tu as des questions, n'hésite pas, et vas-y, lance toute cette liste »** (la liste de 14 h 30 –
  14 h 34, plus bas). Fait ici les points 1 et 2 ; les points 3, 4, 5 et les couleurs codes suivent, dans cet ordre.
- **Fait (`build.py`)** :
  - **« L'HORLOGE DES DEUX ROUES À EAU »** (`HORLOGE_EAU`, `HE_O`, `HE_TH`) : sur la colline vide entre les deux ruisseaux, à l'ouest de la boucle du jardin
    (« derrière le U »), le long du ruisseau du sud : au milieu **une tour carrée à grosse horloge** (un cadran au nord, un au sud), **deux grandes roues
    dentées dorées** à l'est et à l'ouest, un clocheton à dôme ; de chaque côté **une petite aile à arcade**, puis **un moulin** (une maison à toit d'ardoise)
    avec **sa grande roue à eau dans le ruisseau** (3 m de diamètre, aubes, rayons, axe). La porte du moulin de l'est donne sur la boucle du jardin. La place
    est réservée (`DECO_ZONE`). L'atelier à l'horloge et aux moulins à vent reste (« c'est joli »).
  - **Trois outils pour toutes les arcades à venir** : `arcades()` (une arcade libre, avec ou sans galerie derrière), `mur_arcades()` (des rangs d'arcades en
    relief sur un mur), `roue_a_eau()` et `engrenage()`.
  - **« LES ARCADES SUR LES MURS »** : **sur les grands murs du grand escalier** (`MURS_ARCADES`, `GE_MURS`) et **sur les murs de la colline du temple**
    (`MURS_ARCADES_TEMPLE` : la terrasse ouest, la terrasse est au nord, au sud et à l'est, derrière le temple), **des rangs d'arcades empilés** : piliers à
    chapiteau, arches en plein cintre, le fond de chaque arche dans l'ombre, un bandeau par rang. **Les rangs sont à la même hauteur partout (un rang = une
    volée du grand escalier, 2,72 m)** : ils se suivent d'un mur à l'autre, et l'escalier les longe (l'escalier de l'est passe devant eux). **Les petits jardins
    accrochés aux murs (les « jardinières ») sont enlevés**, sauf **20 qui se voient sur les bords de l'image des combats** (les murs nord des deux terrasses,
    et les deux petits murs de chaque côté du parvis) : l'image ne doit pas changer, ils restent, et aucune arcade ne s'y voit. 154 arches.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; **vue des combats identique au pixel près**. Images :
  `essais-peinture/Horloge des deux roues et arcades de la falaise - vues.jpg`.
- **À dire à Romain** : les 20 petits jardins gardés (sur les bords de l'image des combats) : s'il les veut partis aussi, l'image des combats changera.

## Le hangar des golems agrandi ; les cristaux des deux piliers ; la bouche de la cascade ; le chemin de la citerne (11 décembre, 14 h 17 → 14 h 58)
- **Romain (à la voix)** :
  - 14 h 20 : **« pour le hangar sous le palais d'Elyra… la salle est toute petite et il n'y a pas assez de golems, et il me faut vraiment le triple de ça. Et
    l'échelle aussi des golems : les gros, ils sont 10 fois plus hauts normalement »** ;
  - 14 h 17 : **« il faut que les cristaux ils viennent du plafond. Toujours, les cristaux ils viennent du plafond… ils viennent se poser contre les gros piliers.
    Et c'est des énormes cristaux, plus gros que la plupart des autres… je veux pas de couronne de cristaux comme t'as fait, je veux juste des énormes cristaux
    qui sont posés sur les deux gros piliers, et qui débordent un peu, de façon naturelle »** ;
  - 14 h 17 – 14 h 21 : le petit kiosque sans accès, **« celui qui est entre la place de l'Étoile et la rivière… il est tout petit »**, **« celui qui est au
    centre de l'image »** (sa capture : c'est **la rotonde de la citerne**, en 430, 298) ; (13 h 43) **« juste un petit chemin… pas des escaliers »**, **« des
    petits cailloux autour du petit chemin »** ;
  - (13 h 06) **« un beau trou dans la roche pour la cascade principale, histoire que ça soit bien fait, logique, pour qu'ils comprennent mieux »**.
- **Fait (`build.py`)** :
  - **« LE HANGAR DES GOLEMS SOUS LE PALAIS (refait) »**, juste après la mise en objets (`for b in Batch.ALL: b.flush()`) : **la salle prend tout le dessous du
    parvis et du temple** (`GROTTE_C`, `GROTTE_A`, `GROTTE_B` : un rectangle aux coins arrondis de **32 m sur 40 m, 18 m sous la voûte**, le sol au niveau du
    marché, à 2,2 m). Les blocs pleins qui étaient là-dessous (le parvis, le socle et les terrasses du temple : ils descendaient jusqu'à -3 m) sont **découpés**
    (`GROTTE_CUTS`, jusqu'à 20,5 m) : leur dessus et leurs côtés du dehors ne bougent pas ; les petits morceaux tout entiers sous la salle sont enlevés
    (`dans_grotte` : pas au bord, où l'on voit la terre et les buissons). Le couloir part de la porte du palier 3 et arrive sur **un balcon de roche à 10,4 m**
    (balustrades), puis **un grand escalier de 51 marches** descend au milieu. **156 golems** (il y en avait 48) en rangs face à l'entrée, une allée au milieu,
    les petits devant, les gros derrière (`TAILLES_GOLEMS`) : **124 rôdeurs (1,6 m), 10 frondeurs (2,6 m), 8 tourbillons (3 m), 6 porte-dalles (4 m),
    4 faucheurs (5,6 m), 2 béliers (7 m), 2 colosses (13 m)**. Le colosse n'est pas « 10 fois » (30 m) : la salle ne peut pas monter plus haut que le dessous
    du parvis.
  - `prepare_golems.py` : les modèles moins allégés (`FACES` : 3 000 faces pour le rôdeur… le colosse entier, 30 000) — à 13 m, trop allégés, ils se voyaient
    en éclats.
  - **« LES CRISTAUX DES DEUX PILIERS DE L'ARCHE »** (`PILIERS_CRISTAUX`, dans « LE PLAFOND PLUS BAS » : ils suivent le plafond) **à la place de la couronne**
    (`ARCHE_CRISTAUX = False`) : sur chaque pilier, **12 cristaux à six pans qui sortent de la roche de la voûte** (vers 56-61 m) **et viennent s'appuyer sur le
    haut du pilier** : trois très gros au milieu (3 m de rayon), d'autres qui **débordent par-dessus le bord** et pendent jusque vers 40 m. Testés un par un
    contre l'image des combats (2 raccourcis, aucun enlevé).
  - **« CASCADE_BOUCHE »** : **le trou de la grande cascade**, en (447, 21) : la montagne percée, du noir au fond, une arche de rochers autour, le seuil sous
    l'eau ; l'eau en sort. (Un bout de rocher reste au milieu du ruisseau, juste devant.)
  - **« CHEMIN_CITERNE »** : de l'allée b4-v à la rotonde de la citerne, **un petit chemin de gravier (2,9 m) bordé de petits cailloux** (81) ; la place est
    réservée (`DECO_ZONE`).
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; **vue des combats identique au pixel près** (la référence : celle de 14 h 45,
    qui ne diffère de la précédente que d'un bord de 2 pixels, invisible) ; vu d'au-dessus, la ville ne change pas (une fente au-dessus de la porte du hangar,
    qui laissait voir le couloir, est bouchée). Images : `essais-peinture/Hangar agrandi cristaux des piliers bouche de la cascade - vues.jpg`.
- **Demandé ensuite (14 h 30 et 14 h 34, à faire dans cet ordre, annoncé à Romain)** — Romain, avec une image de référence (une galerie d'arcades à
  balustrade, deux étages, des orangers) : **« dans l'image de référence, il y avait aussi des sortes de balustrades, comme des arcades. J'aimerais bien qu'on en
  rajoute »** :
  1. **l'horloge aux deux moulins à EAU** : **« une petite incompréhension : moi je voulais le faire derrière, là où il y a le bâtiment avec le moulin à eau…
     une colline un peu vide… entre deux petites rivières… un bâtiment un peu original avec une grosse horloge et de chaque côté 2 moulins à eau. Pas des
     moulins à vent. Mais ce que t'as fait là, tu peux le laisser, c'est joli »** ;
  2. **la grande falaise du marché jusqu'au temple** (celle du grand escalier) : **« sur le côté gauche et le côté droit, il y a des sortes de jardinières
     horribles… tu pourrais les enlever et peut-être mettre des arcades qui s'empilent les unes sur les autres tout le long… et peut-être que l'escalier, il
     pourrait rejoindre ces sortes d'arcades »** ;
  3. **le cratère** : **« on va enlever cette histoire de cratère, on trouvera autre chose dans l'histoire… mettre une jolie maison très originale là… et en
     dessous de la maison, il y a toutes des arcades jolies, avec des jardins »** ; **« sous le cratère… un côté un petit peu arrondi… des arcades en arrondi,
     en épousant bien la zone »** ; (14 h 34, avec une capture : la maison à colonnes au-dessus de la falaise, l'escalier qui monte du marché, deux portiques à
     colonnes près des étals) **« tu peux les faire aussi continuer sous la petite maison… et après tu peux en mettre une autre rangée. Tu enlèves les arcades du
     marché, les sortes de… colonnes du marché, et à la place tu incrustes dans le sol… des jolies petites arcades, de sorte que ça fasse un balcon… sur l'arcade
     il y a un espace où on peut marcher avec des fleurs… tu peux enlever la barrière qu'il y a au bord de la route… qu'on puisse accéder au balcon qui donne
     sur le marché. Et tu fais ça des deux côtés de l'escalier »** ;
  4. **l'observatoire** : **« au lieu d'avoir une montagne aussi haute, on pourrait y avoir aussi une rangée de balustrades… comme ça »** ;
  5. **le grand lac à droite du palais** (avec la nouvelle cascade de 13 h 46) : **« une sorte de balustrade… tout arcadé comme sur l'image »**.
  Puis : les couleurs codes de chaque bâtiment.

## Le jardin des thermes ; le temple de l'amour et la petite île du bassin du parc (11 décembre, 13 h 36 → 14 h 20)
- **Romain (à la voix)** : **« sur la partie en dessous… il manque encore plein de trucs. C'est vide et c'est pas très joli »**, **« la partie qui est en dessous
  des thermes »** ; et (13 h 10, d'accord avec ce que Claude a proposé à la voix pour la mare) : **« ses statues, son petit temple au bord de l'eau, des allées
  d'arbres taillés, des bassins à jets, une gloriette et une petite île »**.
- **Fait (`build.py`)** :
  - **« LE JARDIN DES THERMES »** (`JARDIN_THERMES`, `JT_*`) : sous le mur sud des thermes, un jardin à la française mis à plat (x 22-74, y 232-298, à 5,8 m),
    sur l'axe des thermes (x 50) : le sol en gazon, une allée dallée sur l'axe et deux en travers ; **au nord, un buffet d'eau** contre le mur des thermes (un
    long bassin, trois filets d'eau sous trois coquilles dorées, deux vases Médicis) ; **au milieu, un parterre de broderie** : quatre carrés bordés de buis,
    un losange de buis dedans, des fleurs de deux couleurs, autour d'un **bassin rond à jet** ; des ifs en cône aux coins ; **au sud, un miroir d'eau à trois
    petits jets entre deux allées doubles de 20 arbres taillés** (en boule sur tige, dans des bacs de marbre) ; **au bout de l'axe, une gloriette** (six
    colonnes, une coupole, un banc) ; le mur des thermes et celui de la terrasse du bassin en pierre ; une balustrade sur le bord sud, ouverte sur **un escalier
    de 7 marches vers le chemin du parc**.
  - **au bassin du parc** : **la petite île** (la fontaine posée sur un îlot de gazon cerclé de fleurs) ; **le temple de l'amour** (une rotonde de huit colonnes
    sur trois marches, une coupole, une statue de l'Amour au milieu) au bord ouest de l'esplanade, au-dessus du jardin des thermes ; les statues, ifs et bancs
    trop près du temple sont enlevés.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; vue des combats identique au pixel près (à la référence de 14 h).
  Images : `essais-peinture/Jardin des thermes temple de l amour petite ile - vues.jpg`.
- **Encore à faire** : le chemin du petit kiosque (lequel ?) ; le trou de la cascade principale ; la cascade à droite du palais ; les couleurs codes.

## La pointe redressée ; la grande horloge de l'atelier des golems ; la grotte des golems sous le palais ; les cristaux de l'arche (11 décembre, 13 h 37 → 14 h 05)
- **Romain (à la voix, 13 h 37 – 13 h 49)** :
  - la pointe : **« c'est pas droit et les éléments, ils se rentrent l'un dans l'autre »** ; **« c'est pas trop massif, c'est juste que les barrières au-dessus,
    elles étaient pas droites »** ;
  - la grotte du hangar : **« modélise-la, parce qu'après c'est là où on va faire les effets de lumière… tu fais vraiment la salle sous le palais… tu prends les
    modèles 3D existants et tu les ranges bien »** ; **« tu as qu'à mettre les petits devant et les gros derrière »** ;
  - à la place de l'ancien hangar : **« un atelier des golems, pourquoi pas »** ; **« tu me fais un bâtiment un petit peu original, avec une horloge, et 2 moulins
    de chaque côté, ça peut être sympa »** (la bibliothèque est remplacée) ;
  - **« l'arche derrière le temple… est-ce que tu peux mettre des énormes cristaux là, qui soient jolis, un peu en forme d'arche, pour que vraiment on mette en
    valeur encore plus le temple d'Elyra »** ; **« ils sont derrière… là où il y a les 2 piliers »**.
- **Fait (`build.py`)** :
  - **la pointe** refaite : un rectangle droit dans l'axe de la vallée entre les deux ruisseaux (calculé sur eux : 13 x 15 unités, tourné de 11,4°), et une pointe
    symétrique (7 unités) ; elle mord sur le rond du bout du chemin ; la fontaine ronde et sa statue au milieu, le banc en travers devant la pointe ; les
    balustrades en lignes droites sur les deux grands côtés et la pointe ; plus de parterres (pas la place sans qu'ils touchent la balustrade). Rien ne se touche.
  - **« LA GRANDE HORLOGE DE L'ATELIER DES GOLEMS »** (à la place de la bibliothèque, l'arrêt ne1 s'appelle « La grande horloge des golems ») : une longue halle
    basse (son toit en jardin), au milieu de sa façade ouest une tour carrée de 14,5 m à grande horloge dorée (cadran, anneau, douze heures, deux aiguilles ;
    deux petites horloges au nord et au sud), un clocheton à colonnes et un dôme ; à chaque bout de la façade, un moulin : tour ronde, toit en cône, quatre
    ailes de bois tournées vers l'ouest ; deux grandes portes d'atelier. L'atelier des golems voisin, au sud, en fait partie.
  - **« LE HANGAR DES GOLEMS SOUS LE PALAIS : LA GROTTE »** : le parvis n'est plus un bloc plein : une dalle de 1,7 m dessus (le même dessus, au même endroit),
    des blocs autour ; dessous, **une grotte de 18,4 m sur 20,8 m et 8,6 m sous la voûte** (`GROTTE_G`), parois et voûte irrégulières en roche, 34 stalactites,
    des stalagmites au pied des parois ; **le couloir** de la porte du palier 3 à la salle (sous la rampe du haut, 5 m, de 1,3 à 2,4 m de large, de 2,45 à
    3,6 m de haut, en arc) ; le terrain caché dessous est **percé** (pas abaissé : ses pentes traversaient la salle et ses bords se voyaient à côté du parvis).
    **48 golems d'Elyra, les vrais modèles 3D** (`prepare_golems.py` → `golems_maquette.blend` : les sept modèles Meshy de l'essai 3D, allégés à 2 500 faces,
    sans texture, à leur vraie taille, tournés vers l'entrée ; chaque fichier contenait une « Icosphere » en trop, laissée de côté), **en rangs face à l'entrée,
    une allée au milieu, les petits devant, les gros derrière** : rôdeurs (1,6 m, deux rangs), tourbillons, frondeurs (1,9 m), porte-dalles (2 m), faucheurs,
    béliers (2,4 m), colosses (3 m) au fond. Collection « 13 Hangar des golems (sous le palais) ».
  - **« LES CRISTAUX DE L'ARCHE »** : une couronne de 39 grands cristaux (turquoise, violets, dorés) sur le dessus de l'arche derrière le temple, par grappes de
    trois, tournés vers l'extérieur comme des rayons, les plus grands en haut (jusqu'à 9 m) ; une gerbe de six au pied de chacun des deux piliers. Testés un
    par un : aucun ne se voit sur l'image des combats.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; vue des combats :
  686 pixels qui changent d'au plus 7 sur 255, invisibles, tout en bas (le terrain percé sous le haut du grand escalier) : nouvelle référence de la vérification.
  Images : `essais-peinture/Pointe horloge grotte des golems cristaux de l arche - vues.jpg`.
- **Encore à faire (demandé à la voix)** : le chemin bordé de cailloux vers le petit kiosque (question posée : lequel ?) ; le parc de la mare (petit temple,
  gloriette, petite île, allées d'arbres taillés) et le jardin sous les thermes ; le trou dans la roche de la cascade principale ; la nouvelle cascade à droite
  du palais (la paroi rapprochée, un grand bassin à rebords à la place de la colline, l'eau sous l'escalier, la chute dans la grotte aux stalactites) ; une
  couleur code par bâtiment.

## Le haut du grand escalier ; la pointe des deux ruisseaux ; le hangar des golems sous le palais ; la bibliothèque ; le grand bassin du parc (11 décembre, 13 h 06 → 13 h 35)
- **Romain (à la voix, 13 h 05 – 13 h 11)** :
  - sur le dernier bout du grand escalier (visible tout en bas de l'image des combats) : **« ouais, on la met quand même, c'est pas grave »** ;
  - le chemin tout droit du kiosque de la place du pont vers le moulin « sert à rien » : **« on peut mettre quelque chose entre les 2 rivières, au bout du chemin,
    que ça mène à quelque chose… un petit truc joli »** ; d'accord pour ce que Claude a proposé à la voix : une petite pointe en terrasse, avec une fontaine et
    une statue, des parterres et un banc, d'où on regarde les ruisseaux rejoindre le canal ;
  - **« je l'aurais bien mis dans l'escalier qui part du marché et qui monte vers le palais. Là, tu ouvres un trou sur un endroit où c'est plat, et tu fais
    une sorte de porte qui va sous le palais, et là il y a le hangar qui est sous le palais… c'est pas une pièce carrée… l'intérieur, c'est un peu de la
    grotte »** ; **« la porte de l'entrée, tu la fais un petit peu en pierre, en forme d'arche en pierre, une porte assez petite… c'est ouvert… juste l'arche
    d'entrée, plein de morceaux de pierre, et là on peut rentrer là-dedans et on rentre dans une immense grotte avec plein de golems »** ; l'intérieur :
    **« on le dira dans le prompt, je pense que ça suffit »** ; **« et du coup, là où il y a le hangar, tu mets autre chose »** ;
  - **« dans la partie jardin, là où il y a la grande mare, je trouve que c'est très pauvre… j'aimerais bien qu'on mette des décos dignes des plus grands
    jardins, tout ce qu'on peut trouver dans des jardins luxueux »** ; **« voilà, fais ça »**.
- **Fait (`build.py`)** :
  - **le haut du grand escalier** : `GE_HAUT_COMBAT = True` : la balustrade côté vide va jusqu'au parvis. **L'image des combats change de 654 pixels, tout en bas**
    (accepté par Romain) : la nouvelle image de référence de la vérification est celle-là (`scratchpad/combat_avant.png` refait ; l'ancienne :
    `combat_avant_jusqu_a_13h.png`). Côté parvis (le mur), toujours rien (8 900 pixels).
  - **« LA POINTE DES DEUX RUISSEAUX »** (`POINTE`) : au bout du chemin b4-m2, de plain-pied avec lui (3,18 m), entre le ruisseau du nord et celui du parc :
    une terrasse dallée calculée bande par bande entre les deux ruisseaux (à 4,6 unités de leur axe), posée sur un mur de marbre, qui finit en pointe vers le
    canal (de x 303 à 326,5) ; au milieu, une fontaine ronde, sa statue et six petits jets ; deux parterres du côté du chemin ; un banc tourné vers la pointe ;
    une balustrade tout autour, sauf du côté du chemin. Vue du canal, son mur fait un bastion de 3 m : à revoir si Romain le trouve trop massif.
  - **« LE HANGAR DES GOLEMS SOUS LE PALAIS »** (`HANGAR_SOUS_PALAIS`) : la porte est sur le **palier 3** du grand escalier (le palier droit de la rampe du milieu,
    à 10,38 m, presque dans l'axe du temple), dans le mur du fond qui monte de 10 m jusqu'au jardin du haut : une arche en plein cintre de grosses pierres
    (`pierre_arche`) — des piédroits en blocs empilés, neuf claveaux dont la clé, deux pierres d'angle —, **1,3 m de large, 2,4 m de haut, ouverte, le noir
    derrière**. Le mur s'ouvre là (`HG_*`), la balustrade du fond de ce palier est enlevée. **L'intérieur n'est pas dans la maquette** (Romain : « on le dira
    dans le prompt ») : pour la peinture, derrière l'arche, **une immense grotte sous le palais, pas une salle carrée, de la roche, et plein de golems d'Elyra
    endormis, marqués du corbeau de Grosbec**.
  - **« LA BIBLIOTHÈQUE D'ELYRA »** : à la place de l'ancien hangar (choix de Claude, Romain a dit « tu mets autre chose ») : un grand bâtiment à deux dômes, sa
    colonnade à l'ouest, sa porte là où était celle du hangar (la même allée), un jardin sur le toit. L'arrêt ne1 s'appelle « Porte de la bibliothèque ».
    Les golems de l'ancien hangar sont enlevés.
  - **« LE GRAND BASSIN DU PARC »** (`BASSIN_LUXE`) : la mare devient un bassin en ellipse (8,8 m sur 5,6 m) ; autour, le sol est mis à plat sur 1,8 m (une
    esplanade 15 cm sous la margelle), puis rejoint l'ancien sur 1,6 m ; une **margelle de marbre** tout autour, ouverte là où arrivent les petites cascades et
    là où part le ruisseau ; au milieu, **une fontaine à deux vasques, un grand jet doré au sommet, quatre petits jets autour** ; **22 nénuphars** (certains
    fleuris) ; sur la rive, **6 statues et 4 vases Médicis fleuris** sur leurs piédestaux, en alternance ; entre eux, **19 ifs taillés en cône et buis en boule
    sur tige** ; **3 bancs de marbre** face à l'eau. Rien sur un chemin, une allée, un ruisseau ; deux places de la rive sud-ouest (en pente, près du ruisseau)
    sont restées vides. `DECO_ZONE` : le bassin et la pointe sont réservés (pas de parterre, de terrasse, d'étal ni de jardin dessus).
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; vue des combats :
  654 pixels changés tout en bas (accepté), puis identique à la nouvelle référence. Images :
  `essais-peinture/Bassin pointe porte du hangar bibliotheque - vues.jpg`.

## Balustrades sur les paliers des escaliers du palais, jusqu'en haut ; la balustrade du belvédère (11 décembre, 12 h 45 → 13 h 05)
- **Romain (12 h 45)** : **« pour l'escalier qui monte vers le palais, depuis le marché, et même l'autre côté aussi, les rambardes, tu les mets même sur le sol
  plat, pour éviter que les personnes qui montent tombent »** ; **(12 h 46)** : **« et tu fais arriver la rambarde jusqu'en haut ; là, tu t'es arrêté à
  moitié »** ; **(12 h 49)** : **« pour le belvédère, tu remplaces les murets qui entourent le belvédère par une rambarde avec des colonnes, et tu fais bien en
  sorte que les rambardes arrivent bien jusqu'à l'escalier, que ça soit symétrique à l'escalier »**.
- **Fait (`build.py`)** :
  - **les paliers** (`GE_PALIERS_BALU`, dans le bloc des balustrades du grand escalier) : pour chaque palier, ses côtés qui ont une balustrade, dans le
    prolongement de celles des volées : les paliers droits des deux côtés ; les paliers tournants (canal, cratère, tournant de l'escalier de l'est) tout le tour
    sauf le côté où arrivent les volées ; le haut de l'escalier de l'est côté vide ; le haut du grand escalier côté vide. Pas le pied ni ce qui donne de plain-pied
    sur le marché, le parvis, la terrasse ou le quartier.
  - **jusqu'en haut** : avant, on enlevait tout bout de balustrade qui tombait dans le cadre de l'image des combats **avec une marge de 15 % autour** : 17 bouts
    enlevés, la balustrade s'arrêtait bien avant le haut. Maintenant : le cadre seul (on teste les deux bouts, le milieu, du pied au haut de la balustrade) ;
    **l'escalier de l'est entier est vérifié au rendu (aucun pixel changé) et va jusqu'en haut** ; il reste 4 bouts enlevés, tous en haut du grand escalier :
    2 côté parvis (le mur ; ils changeraient 8 900 pixels) et 2 côté vide (la dernière volée et le palier du haut, 4,8 m) : **ceux-là changent 654 pixels tout en
    bas de l'image des combats** (deux bouts de pilier dans l'ouverture du muret du parvis) → `GE_HAUT_COMBAT = False`, **question posée à Romain**
    (`essais-peinture/QUESTION haut du grand escalier sur l image des combats.jpg`). `True` les pose.
  - **le belvédère** (`BELV_BALU`) : les murets pleins enlevés ; la même balustrade que partout (socle, balustres, main courante, un pilier tous les 2,5 m) sur
    les trois bords (pas au fond : la colonnade et la roche) ; devant, elle s'arrête de chaque côté **pile sur la balustrade de l'escalier qui descend** (calculé
    sur le chemin b1-b2 : x 330,25 et 343,43, à 6,59 de son axe des deux côtés) ; sur le côté est, elle s'ouvre là où arrive le passage dans la roche. 18 bouts.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; vue des combats
  identique au pixel près. Images : `essais-peinture/Balustrades belvedere et paliers du palais - vues.jpg`.

## Le plafond remonté ; la vue dégagée du belvédère sur le temple et son arche (11 décembre, 12 h 23 → 12 h 42)
- **Romain (12 h 23)** : **« Remonte un petit peu le plafond quand même. Mais laisse le côté vraiment irrégulier par certains endroits. L'idée, c'est que du
  belvédère jusqu'au palais d'Elyra, on ait vraiment la vue dégagée. »** Première version (12 h 30), puis **(12 h 38)** à la question « garder l'arche visible
  en entier, ou baisser le centre ? » : **« je préfère garder l'arche visible »** ; et **(12 h 39)** : **« ce que j'aimerais, c'est que tu remontes un petit
  peu le plafond pour que depuis le belvédère, on voie bien l'arche, qu'on voie bien le temple d'Elyra. »**
- **Fait (`build.py`, dans « LE PLAFOND PLUS BAS »)** :
  - le plafond remonte de `PB_PLUS` = 7 m en moyenne ; des bosses et des creux en plus (`PB_BOSSES` = 3 m : un bruit d'une douzaine de mètres de large, fort
    par endroits, presque rien ailleurs) ; jamais à moins de 7 m de ce qui est dessous.
  - **la vue du belvédère** : de l'arrêt b1 (à hauteur d'yeux, 18,2 m) jusqu'à 10 m au-dessus du haut de l'arche du fond derrière le temple (65 m), le plafond
    reste au moins 3 m au-dessus de la ligne de vue (`vue_req`), dans un couloir qui s'élargit (4 m + 13° de chaque côté : le temple, ses terrasses, l'arche
    et un peu plus) ; hors du couloir, il redescend doucement (0,35 m par mètre) ; derrière l'arche, il redescend vers le fond de la grotte. Dans ce couloir
    seulement, il peut passer au-dessus de l'ancien plafond (la voûte aussi). Ça fait une grande nef qui monte vers le palais : **plafond de 26,5 m à 67,9 m ;
    40,6 m au-dessus du centre de la ville, 63,5 m au-dessus du temple.** On voit le temple, l'arche et la roche qui descend sur elle, du belvédère et de
    l'escalier du belvédère.
  - les cristaux du plafond ne descendent pas sous la ligne de vue dans ce couloir (`vue_min`) ; 7 ont été déplacés (à 40 m au plus). Toujours 33 ; toujours
    3,5 m au moins au-dessus de ce qui est dessous.
- **Romain (12 h 39)**, sur les balustrades des escaliers qu'on voit sur l'image des combats : **« Non, non, ne change pas ça. »** → ils restent sans balustrade.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; 60 chemins d'entrée, tous bons ; vue des combats identique au pixel près
  (la voûte n'y est pas). Images : `essais-peinture/Plafond remonte arche visible - avant apres.jpg` (et la première version :
  `Plafond remonte vue du belvedere - avant apres.jpg`).

## Toits végétalisés, jardins du belvédère, balustrades jusqu'au palais, plafond plus bas (11 décembre, 11 h 54 → 12 h 20)
- **Romain (11 h 54)** : **« on va végétaliser absolument tous les toits… toute la terrasse ouverte, je veux qu'elle soit remplie de petits arbres, de petits
  buissons, de fleurs. On met rien sur le dôme, bien sûr, mais tout ce qui est autour du dôme… dès qu'on peut poser sur un bâtiment, sur un truc plat, tu
  poses dessus. Pareil sur le belvédère : là, tu me fais plein de jardins avec des jardinières, tu fais un truc joli, un peu symétrique. J'aimerais que tu
  mettes aussi des rambardes sur toute la montée pour aller au palais d'Elyra, sur tout l'escalier qui monte… un peu tous les escaliers pour monter jusqu'au
  palais. J'aimerais aussi que tu me baisses le plafond, qu'il soit beaucoup plus bas… les cristaux, ils sont presque au niveau des bâtiments. Fais bien
  attention à ce qu'aucun cristal ne soit rentré à l'intérieur d'un bâtiment. »**
- **Fait (`build.py`)** :
  - **« LES TOITS VÉGÉTALISÉS »** (`toit_jardin`, avant les maisons ; appelé pour chaque maison et dans `building()`) : sur chaque toit plat, une bande de
    fleurs contre la balustrade, un petit arbre à chaque coin, des buissons et des touffes de fleurs en quinconce partout ailleurs ; rien sur un dôme, un étage,
    une tourelle, une pergola, une jardinière déjà là, la cheminée de la forge. **50 toits (43 maisons, 9 grands bâtiments, sauf 2 qui se voient sur l'image des
    combats) : 80 petits arbres, 394 buissons, 3 313 touffes de fleurs.** Pas encore les toits des bâtiments à part (thermes, observatoire, hangar, tour…).
  - **« LES JARDINS DU BELVÉDÈRE »** (`BELV_JARDINS`, les anciens massifs enlevés) : symétriques autour de l'axe (fontaine, arrêt, escalier) : de chaque côté une
    grille de 4 x 4 parterres à petits murets et piliers (une couleur par rang, la même des deux côtés) ; le chemin de la cascade traverse en diagonale : son
    passage est laissé libre, et le même en miroir de l'autre côté (une allée en diagonale) — 16 parterres ; devant, contre la balustrade, 6 petits arbres et des
    jardinières ; au fond, entre les colonnes, des buissons.
  - **les balustrades jusqu'au palais** : sur les chemins autour du palais (arrêts k, gA, y1, y2, s1, s2, s4, s5, sE, sT), la balustrade court tout du long, vide
    ou pas ; **le grand escalier et l'escalier de l'est** : une balustrade sur les deux grands côtés de chaque volée, et sur le bord du vide des paliers du canal
    et du cratère (45 bouts ; 11 enlevés parce qu'ils se verraient sur l'image des combats). 801 m de balustrades en tout.
  - **ce qui se voit sur l'image des combats** est maintenant calculé pour de bon : `profondeur_combat.py` (une fois, sur la maquette de référence) fait
    `vue_combats_profondeur.npz`, la distance jusqu'à ce qu'on voit, pixel par pixel ; `vu_combat(x, y, z)` dit si un point serait dans le cadre et pas caché.
    Les escaliers du parvis qu'on voit sur l'image des combats (devant le temple, à gauche, à droite) n'ont donc pas de balustrade.
  - **« LE PLAFOND PLUS BAS »** (à la fin, avant la voûte) : on mesure la hauteur de tout ce qui est posé, sur une grille de 4 m (pas la roche des parois ni
    de la montagne, qui montent jusqu'à lui) ; la voûte passe 9 m au-dessus de cette hauteur lissée, jamais à moins de 5 m, jamais plus haut qu'avant : **de
    20,6 m à 48,5 m (avant : 62 m au centre ; maintenant 24 m au-dessus du centre de la ville)**. Les 4 grands piliers vont jusqu'à elle (`ceil_z` la suit).
    Les cristaux du plafond pendent jusqu'à 3,5 m au moins au-dessus de ce qui est dessous, dans tout leur rayon : **aucun n'entre dans un bâtiment** ; 15 ont été
    déplacés (à 40 m au plus) parce qu'il n'y avait pas la place juste là. 33 cristaux.
  - pour voir la voûte : `render_trajet.py … voute=oui` (sans les ombres, sinon la voûte assombrit tout).
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; vue des combats
  identique au pixel près. Images : `essais-peinture/Toits belvedere escaliers plafond - vues.jpg`.

## Balustrades posées sur les escaliers, tout du long ; les ponts à arches (11 décembre, 11 h 36 → 11 h 50)
- **Romain (11 h 36)** : **« les petites barrières de colonnade aux abords des escaliers… il faut qu'elles soient collées à l'escalier et pas posées au sol,
  parce que ça crée des bugs : des fois, il y a les piliers qui descendent très bas »** ; **« la création de tout ce qui est pont : sous l'escalier, tu vas créer
  des jolies arches élégantes pour faire des ponts ; tout ce qui passe au-dessus de l'eau, tu fais des jolies colonnades pour tenir le pont ; et sur chaque
  pont, de chaque côté, des barrières en colonnade, toujours les mêmes »** ; **« il peut pas y avoir de toutes petites barrières… à chaque fois qu'il y a une
  barrière, il faut que ça soit tout le long de l'escalier jusqu'à la prochaine jonction »** ; « ok, fais-moi ça ».
- **Fait (`build.py`, « LES BALUSTRADES AU BORD DU VIDE »)** :
  - **posées sur le chemin** : la balustrade est maintenant SUR le bord du chemin ou de l'escalier (`vl_ = W / 2 - 0.45`), son socle sur les marches ; plus rien
    ne descend jusqu'au sol (avant, son socle et ses piliers descendaient jusqu'à 5 m plus bas) ;
  - **tout du long** : dès qu'un bout du bord donne sur le vide, la balustrade court sur tout ce côté du chemin, jusqu'à la prochaine jonction (`barr` : un autre
    chemin, une place, un pont, un étal, une maison, à 80 cm du bout du chemin) ; rien de moins de 3 m ;
  - **les ponts** (`arcade`) : sous chaque passage au-dessus du canal ou d'un ruisseau, des arches en plein cintre (moins hautes s'il n'y a pas la place)
    entre des piles ; une pile au milieu de l'eau = des colonnes de marbre à base et chapiteau (deux, trois si le chemin est large) sous une imposte ; sur la
    berge, une pile pleine ; sous la place ronde du kiosque, 16 colonnes en cercle et une poutre de marbre ; **sur chaque pont, une balustrade de chaque côté**
    (les vieux parapets pleins au-dessus des ruisseaux sont enlevés) ;
  - **105 tronçons de balustrade (77 au bord du vide, 28 sur les ponts), 704 m ; 107 bornes devenues piliers ; 15 arches, 24 colonnes sous les ponts.**
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; vue des combats
  identique au pixel près. Images : `essais-peinture/Ponts a arches et balustrades - vues.jpg`.
- **Franchement** : sous le grand pont du canal, comme le chemin passe en biais au-dessus de l'eau, les colonnes font une longue rangée dans le canal (on dirait
  un aqueduc) ; les balustrades posées sur le bord rétrécissent un peu le chemin (18 cm de chaque côté).

## Les balustrades toujours au bord de l'escalier, jamais derrière un parterre (11 décembre, 11 h 22 → 11 h 30)
- **Romain (11 h 22)** : **« nouvelle règle pour les petites rambardes en colonnade : il faut qu'elles soient toujours au bord d'un escalier et pas derrière une
  jardinière… vraiment toujours collées à un escalier, sur le bord d'un escalier. Et la jardinière, elle est derrière les colonnes. Il faut jamais qu'elle
  soit derrière un petit parterre. Donc tu me modifies toutes celles qui sont derrière un parterre, tu les enlèves et tu les remets devant le parterre, contre
  l'escalier »**.
- **Fait (`build.py`, « LES BALUSTRADES AU BORD DU VIDE »)** : plus aucune balustrade sur le bord du fond d'un parterre (`grand_parterre`). Le long d'un chemin
  ou d'un escalier, quand un grand parterre est entre le chemin et le vide, on regarde le vide derrière le parterre (`ob_` : là où il finit) ; la balustrade
  reste **au bord du chemin, contre l'escalier**, devant le parterre (son socle prend la place du petit trottoir du parterre). Ailleurs, rien ne change.
  **77 tronçons, 255 m de balustrades, toutes au bord des chemins ; 23 bornes devenues piliers.** Le bord du fond d'un parterre au-dessus d'un sol plus bas
  reste un petit muret blanc (sans balustrade).
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; vue des combats
  identique au pixel près. Images : `essais-peinture/Balustrades au bord des escaliers - avant apres.jpg`.
- L'essai des jardins suspendus (ci-dessous) attend toujours l'avis de Romain ; il n'est pas dans la maquette.

## ESSAI : les jardins suspendus sur les pentes raides (11 décembre, 11 h 20) — PAS DANS LA MAQUETTE
- **Romain, à la voix** : les zones vertes où il n'y a rien, « qu'est-ce qu'on fait là ? » ; Claude a proposé des jardins suspendus sur les pentes trop raides
  pour des terrasses ; **Romain : « tu peux me montrer ce que ça pourrait donner ? Tu peux faire un essai ? »**.
- **Fait (`build.py`, règle 7 bis, seulement avec `ESSAI_SUSPENDUS=1 python3 build.py`)** : sur les pentes raides libres (plus de 40°, pas sur les terrasses,
  les parterres, les maisons, ni dans l'image des combats), des rangs qui suivent les courbes de niveau, tous les 50 cm de hauteur : un petit rebord vert vif,
  des tiges qui pendent dessous, une fleur sur deux dessus, une couleur par rang (19 545 bouts de rang). **La maquette livrée n'en a pas** : rien n'est changé
  tant que Romain n'a pas dit oui. Images (avant / essai) : `essais-peinture/ESSAI jardins suspendus - avant apres.jpg`.
- **Franchement** : ça remplit bien le vert vide et ça ressemble à des cultures en terrasses étroites ; mais vu de près, ça fait plutôt des « rubans » de fleurs
  que des plantes qui retombent ; il reste quelques petits bouts isolés au bord des chemins. Si Romain dit oui : nettoyer les bouts isolés, puis le mettre.

## Derrière l'amphithéâtre : le sol devant les maisons ; les colonnes du kiosque (11 décembre, 10 h 41 → 11 h 10)
- **Romain, à la voix** : (10 h 41) **« derrière l'amphithéâtre, dans les bâtiments qui sont en bas, il y a des bugs devant les bâtiments… le relief qui passe
  devant la maison. Donc ça, tu me répares et tu me mets des parterres à la place »** ; (10 h 42) sur le kiosque : **« j'aimerais qu'il y ait 2 colonnes sur
  chaque zone où il n'y a pas d'accès… devant chaque petit muret, il faut qu'il y ait des colonnes ; là, il y a un petit muret sans colonne… tu me mets
  2 colonnes »** ; (10 h 43) sur les parterres en pente le long des escaliers : **« non, c'est bien ce que tu as fait »** (on les garde).
- **Fait (`build.py`)** :
  - **le relief devant les maisons** : c'était sous les colonnades (les maisons du bas, derrière l'amphithéâtre, ont leur colonnade côté rue) : le sol n'y
    était pas taillé (talus). Maintenant, sous chaque colonnade et 1,2 m devant les colonnes, le sol est **mis à plat à la hauteur de la maison** (« porche »,
    dans `PARTERRES`) ; **devant les colonnes, des parterres** (1,2 m, ou 0,8 / 0,6 m faute de place), coupés par le chemin de la porte. Partout en ville, pas
    seulement là. (La zone interdite aux parterres sous une colonnade s'arrête aux colonnes : `COLM_`.)
  - **plus de balustrade ni de muret collés au mur d'une maison** : derrière un parterre, le bord ne descend en muret (et la balustrade n'est posée) que là où
    le fond ne touche pas une maison ou un bâtiment (`MAIS_M`, `maison_`) ; pareil pour « le vide » le long des chemins.
  - **le kiosque** : exactement **deux colonnes devant chaque bout de balustrade** (entre deux chemins), au quart de la place libre ; devant le muret de l'est
    (entre le chemin de l'est et celui du sud-est), trop étroit, **deux colonnes jumelles** serrées l'une contre l'autre (leur fût reste à 14 cm du passage).
    Entre les chemins du sud-ouest et de l'ouest, il n'y a pas de balustrade (trop près l'un de l'autre) : pas de colonnes. 8 colonnes en tout (7 avant).
  - 167 parterres le long des chemins, 135 contre les façades (dont ceux devant les colonnades), 254 m de balustrades.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; vue des combats
  identique au pixel près. Images (avant / après) : `essais-peinture/Maisons derriere l amphitheatre et kiosque - vues.jpg`.
- **Ensuite (demandé à la voix)** : un essai pour les zones vertes vides (des « jardins suspendus » sur les pentes trop raides pour des terrasses).

## Les balustrades au bord du vide (11 décembre, 10 h 40 → 10 h 50)
- **Romain, à la voix (10 h 40)**, après les grands parterres (« bon, c'est pas mal ») : **« on va établir une nouvelle règle : toutes les routes qui donnent sur
  une pente très escarpée, ou voire carrément une falaise, tu mets les petites rambardes en forme de colonnes, comme sur l'image de référence »**. (Le 10 décembre,
  22 h 57, il avait fait enlever les parapets de TOUS les chemins : cette règle ne les remet qu'au bord du vide.)
- **Fait (`build.py`, « LES BALUSTRADES AU BORD DU VIDE », règle 1 bis 0, avant les bornes)** :
  - le long de chaque chemin et escalier, de chaque côté (pas sur les ponts ni les places, ni dans le rocher), là où le sol tombe à pic juste à côté : plus bas
    qu'une pente à 45° partant du bord (de 30 cm au moins) et plus d'1 m plus bas à 2 m du bord ; les trous de moins de 60 cm bouchés, les bouts de moins
    d'1 m enlevés ; elle s'ouvre là où part un autre chemin (`autre_chemin`) ;
  - la balustrade (`balustre_seg`) : un socle de marbre au bord du chemin, qui descend jusqu'au sol en mur blanc (5 m au plus) ; des balustres renflés
    (petites colonnes) tous les 18 cm ; une main courante à 90 cm ; un pilier tous les 2,5 m ; **là où tombait une borne, la borne devient le pilier, son
    cristal posé dessus** (`BALU_BORNES`) ; elle suit le chemin (à plat sur un palier, en pente le long d'une volée) ;
  - là où un grand parterre est entre le chemin et le vide (plus d'1 m sous lui) : la balustrade est posée sur le bord du fond du parterre ;
  - rien dans ce que voit l'image des combats (x 200–470, y > 470).
  - **38 tronçons le long des chemins (117 m), 282 m en tout avec ceux derrière les parterres ; 1 568 balustres ; 21 bornes devenues piliers.** Le grand
    escalier du belvédère (b1–b2) en a des deux côtés.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; vue des combats
  identique au pixel près. Images : `essais-peinture/Balustrades au bord du vide - vues.jpg`.
- **Pas fait (à demander)** : les ponts (au-dessus du canal) n'ont toujours pas de balustrade ; les maisons au bord d'un à-pic non plus (la règle parle des routes).

## Les grands parterres : le sol taillé dessous (11 décembre, 9 h 54 → 10 h 40)
- **Romain, à la voix** : **« c'est pas des jardinières, c'est des grands parterres »** ; **« je veux que ce soit comme sur l'image de référence… tes petites
  jardinières, il faudrait les agrandir… plus grandes »** ; **« là, ça fait vraiment créneau de château, et en plus elles se touchent pas forcément… il y en a
  plein, c'est pas très joli »** ; **« je préfère que tu modifies le sol plutôt que tu adaptes les jardinières… les gens, ils modifient leur terrain pour poser
  des grands parterres, plutôt que de construire des bacs qui s'adaptent au terrain »** ; **« les petits murets, tu regardes l'image de référence… des fois,
  c'est juste des petits trottoirs »**.
- **Fait (`build.py`)** :
  - **« LES GRANDS PARTERRES »** (avant les terrasses, `GRANDS_PARTERRES`) : on décide où vont les parterres (`PARTERRES`), les bornes (`BORNES_PREVUES`) et les
    étals des routes (`ETALS_PREVUS`), puis on **taille le sol** dessous (au niveau du chemin, ou de la maison ; un talus autour ; derrière, si le sol est plus
    bas, on n'y touche pas : c'est le bord du parterre qui descend en muret). Les terrasses ne viennent plus sur les parterres (`PZONE`).
  - le long de chaque chemin et escalier, des deux côtés, **de borne en borne, un parterre d'un seul tenant** (4,2 m), collé au chemin, de 1,8 m de profondeur
    (1,2 m ou 0,8 m là où il n'y a pas la place : `PRT_DS`) ; il suit le chemin : **à plat le long d'un palier, en pente régulière le long d'une volée** (les
    coudes du chemin : `coudes_`), jamais en marches ; rien sur les ponts et les places ;
  - le bord, comme sur l'image de référence : **un petit trottoir de marbre** (16 cm de large, 10 cm au-dessus du chemin), un petit pilier aux coins sauf
    là où il y a une borne ; de la terre, des rangs de légumes et de fleurs (une couleur par rang) ; **là où le sol derrière est plus bas, le bord descend
    jusqu'au sol en petit muret blanc** (`Batch.pente`, une boîte qui suit la pente) ;
  - **contre les façades** des maisons et des grands bâtiments (pas sous une colonnade ni devant un portique ; pas la serre) : un parterre à plat, à la hauteur
    de la maison, bordé d'un **petit muret de 40 cm** à piliers, qui fait le tour (il s'arrête aux portes, aux chemins, aux voisins). Le côté de la colonnade de
    chaque maison est décidé avant de tailler le sol (`MAISON_SGN`), sinon il changeait ;
  - **les étals des routes** prennent la place d'un parterre, entre deux bornes, là où le chemin ne monte pas de plus de 80 cm sur 2 m (un tous les 10 m au plus
    de chaque côté) ; les étals du marché et le « sol libre meublé » qui tombaient sur un parterre ne sont plus dessinés (tirés au sort quand même : rien
    d'autre ne bouge).
  - **161 parterres le long des chemins, 109 contre les façades, 12 étals des routes, 219 bornes ; 1 764 m² de sol taillé.**
  - la zone de l'image des combats est plus large pour les parterres et les terrasses (x 200–470, y > 470) : un bout de muret de terrasse se voyait au fond,
    à droite de l'image (16 pixels) depuis les terrasses ; il est enlevé.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; **vue de la caméra des
  combats identique au pixel près à l'image de référence**. .glb : 38 Mo. Images : `essais-peinture/Grands parterres - vues.jpg`.
- **Franchement** : le long des escaliers, les parterres sont en pente (comme une rampe plantée) : c'est lisse, mais pas « à plat » ; pour les avoir à plat, il
  faudrait des terrasses à côté des escaliers. Il y a moins d'étals des routes qu'avant (12 contre 22) et des trous dans les rangées de parterres là où un autre
  chemin, une maison ou l'eau est trop près.

## Les étals au bord des routes (11 décembre, vers 11 h 10)
- **Romain, à la voix** : **« sur l'image de référence, des petits étals avec plein de fruits et tout ça, il y en a un peu partout »** ; **« au bord des routes,
  quoi »**.
- **Fait (`build.py`, « LES ÉTALS AU BORD DES ROUTES », règle 1 ter, avant les jardinières)** : le long de chaque chemin et escalier (pas sur les ponts ni les
  places), un petit étal de 1,6 m sur 1,2 m (`petit_etal` : une toile sur quatre poteaux, un comptoir de fruits face au chemin), collé au chemin, à la place
  d'une jardinière, au plus un tous les 10 m de chaque côté (les deux côtés en quinconce) ; seulement sur un sol assez plat (50 cm), à moins de 80 cm de la
  hauteur du chemin, et où il y a la place (un étal peut être contre un mur). **22 étals au bord des routes**, en plus des 22 du marché ; tous ont maintenant
  des petits tas de fruits de couleur sur leur comptoir.
- **Vérifié** : chemins dans les règles (sauf l'escalier du temple), rien en travers ; vue des combats identique ; .glb : 49 Mo.
  Images : `essais-peinture/Etals au bord des routes - vues.jpg`.
- **Franchement** : 22, c'est peu pour « un peu partout » : la plupart des bords de route sont en pente, ou déjà pris par une maison, un autre chemin, l'eau.

## Les jardinières autour des bâtiments (11 décembre, vers 10 h 40)
- **Romain, à la voix** : **« autour de tous les bâtiments, j'aimerais bien qu'il y ait des jardinières »** ; **« même quand c'est dans une pente, il faut faire
  en sorte que les jardinières, elles soient adaptées un peu à la pente »**.
- **Fait (`build.py`, « LES JARDINIÈRES AUTOUR DES BÂTIMENTS », règle 2 bis)** : contre chaque façade des maisons et des grands bâtiments (sauf la façade à
  colonnade d'une maison, `MAISON_COL`, et celle du portique d'un grand bâtiment, `BAT_COTE` ; pas la serre), une rangée de jardinières pareilles à celles des
  chemins (1,6 m sur 0,6 m, `jardiniere(..., D=3.0)`), à 4 cm du mur ; pas devant une porte, un chemin, une autre maison, l'eau. Chaque jardinière reste à plat :
  si le sol penche de plus de 35 cm sous elle, elle est coupée en deux et les deux moitiés descendent en petits gradins (jusqu'à 80 cm de pente sous une moitié ;
  au-delà, rien). **313 jardinières contre les bâtiments** (820 en tout avec celles des chemins).
- **Vérifié** : chemins dans les règles (sauf l'escalier du temple), rien en travers ; vue des combats identique ; .glb : 48 Mo.
  Images : `essais-peinture/Jardinieres autour des batiments - vues.jpg`.
- **Franchement** : là où la pente est forte, beaucoup de façades n'ont rien (194 places refusées : plus de 80 cm de pente) ; et quand une jardinière descend
  jusqu'au sol sur une pente, son côté bas fait un petit mur sombre.

## La place du pont ronde et son kiosque (11 décembre, 9 h 07 → 10 h 10)
- **Romain, à la voix (9 h 07)** : à la croisée des chemins, « une sorte de carré au-dessus de l'eau » : **« j'aimerais bien peut-être qu'il soit un peu rond,
  pas carré, et mettre un grand kiosque dessus »** ; **« et tu vois, faire en sorte qu'il soit joli »**.
- **Fait (`build.py`)** : la place du pont (l'arrêt `b4`, au-dessus du grand canal) est ronde : `PONT_ROND` (8,4 m de diamètre, pas plus grande que l'ancien
  losange vers l'ouest : plus grande, le chemin de l'ouest raccourcissait et son escalier devenait trop raide). Le kiosque (« LE KIOSQUE DE LA PLACE DU PONT ») :
  6 m de diamètre, une colonne de marbre tous les 15° sur son cercle sauf devant les cinq chemins (on passe dessous sans rien heurter : 7 colonnes), chapiteaux
  dorés, un anneau de marbre et sa frise dorée, une coupole bleue, une lanterne à huit colonnettes avec sa flèche dorée ; au sol, un cercle de marbre et une
  étoile dorée à huit branches ; au bord de la place, au-dessus de l'eau, une balustrade entre les chemins.
- **Attention** (mesure des chemins) : un dessin posé à plat sur une place doit être un peu au-dessus (2 cm) : sinon la sonde du sol le traverse et rate la place.
- **Vérifié** : tous les chemins dans les règles (sauf l'escalier du temple, à part) ; rien en travers ; vue des combats identique. Images :
  `essais-peinture/Kiosque de la place du pont - vues.jpg`.
- **À faire ensuite (demandé à la voix)** : des jardinières autour de tous les bâtiments, adaptées à la pente (en petits gradins à plat) ; des étals au bord des
  routes, comme sur l'image de référence.

## Les jardinières le long des chemins, tout mis à niveau (11 décembre, 9 h 04 → 9 h 40)
- **Romain, à la voix (9 h 04)**, en réponse à la question des pentes raides : **« comme sur l'image de référence… elle est vraiment entourée de petits jardins,
  même quand il y a des pentes et des creux, des bosses, ils ont tout mis un peu droit et ils ont fait en sorte de mettre des petites jardinières un peu partout
  collées aux routes »** ; **« c'est des tout petits murets avec des petits piliers à chaque bord, et là ils ont mis toute une variété de légumes »**.
- **Fait (`build.py`)** :
  - **les jardinières** (« LES JARDINIÈRES LE LONG DES CHEMINS », à la place de la lavande et des haies) : des deux côtés de chaque chemin et escalier, collées au
    chemin, 1,8 m sur 0,8 m : un muret de marbre de 40 cm, un petit pilier à chaque coin, de la terre, deux rangs de légumes de deux couleurs ; deux jardinières
    entre deux bornes, de la même couleur de part et d'autre de la borne et des deux côtés du chemin ; le long des escaliers, des demi-jardinières en marches ;
    une demi-jardinière là où il n'y a pas la place ; rien sur les ponts, les places, devant les portes. **507 jardinières.** Les bornes sont passées dans
    leur alignement.
  - **tout mis à niveau** : les terrasses vont maintenant aussi sur les pentes et les bosses (`bon_` : jusqu'à 2,4 m à creuser ou remblayer ; les murets sont
    alors plus hauts, de 1 à 3 m) ; il ne reste que les vraies falaises. **1 641 m² en terrasses sur 3 930 m² libres** (729 avant) ; le reste : les bords des
    chemins et des maisons, les petits bouts isolés, le jardin du moulin.
  - la zone de l'image des combats est un peu plus large (x 248–440, y > 490) : une jardinière entrait au bord de l'image ; **la vue de la caméra des combats
    est identique au pixel près**.
- **Vérifié** : 61 chemins, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons. Le .glb fait 42 Mo.
  Images : `essais-peinture/Jardinieres et terrasses - vues.jpg`.
- **Franchement** : le long des escaliers, les demi-jardinières en marches font un peu « créneaux de château » ; et là où la pente était forte, les murets des
  terrasses montent à 2 ou 3 m, comme des remparts. À montrer à Romain.

## Les bornes à cristal et les terrasses (11 décembre, 8 h 17 → 8 h 50)
- **Romain, à la voix** : (8 h 17) **« au bord de tes routes… on va établir la règle que tu vas mettre un petit pylône avec un joli cristal, un peu comme sur la
  photo de référence… un petit piquet le long des routes, tous les 5 mètres »** ; (8 h 19) **« tu n'as qu'à mettre des petits ronds de toutes les couleurs »**
  (pour les fleurs), structurer toutes les zones vides en terrasses avec des petits murets ; **« pour pas que tu mettes des terrasses n'importe comment, n'importe
  où, peut-être qu'il faut établir quelques règles »** ; (8 h 22) **« OK, vas-y, fais avec ces règles, on verra bien »**. Règles validées à la voix : terrasses
  à niveau qui suivent la pente ; environ 1 m de haut entre deux, au moins 2 à 3 m de profondeur ; murets tous pareils, alignés sur le chemin ou les maisons ;
  jamais en travers d'un chemin ou d'une porte ; fleurs en bandes, une couleur par terrasse, pas au hasard ; pas de terrasses sur les pentes trop raides.
- **Les bornes (`build.py`, « LES BORNES À CRISTAL », dans « LES JARDINS PARTOUT »)** : comme sur son image de référence (`reference-style-romain.jpg`) : un
  pilier carré de marbre blanc (socle, fût, chapiteau, 1,07 m) et un cristal ambre lumineux à six pans, en pointe (55 cm). Des deux côtés de chaque chemin et
  escalier, face à face, tous les 5 m ; pas sur les ponts ni les places ; pas à moins de 2,4 m d'une borne d'un autre chemin. **202 bornes.** La lavande
  s'interrompt à leur pied.
- **Les terrasses (`build.py`, « LES TERRASSES », juste avant la scène ; murets et fleurs dans « LES JARDINS PARTOUT », règle 8)** : chaque bout de terrain libre
  appartient au chemin le plus proche ; il est découpé en cases alignées sur ce chemin : des bandes de 2 m parallèles au chemin (`TER_PROF`), coupées en tronçons
  de 3,2 m au plus le long du chemin (`TER_SEG`, et un nouveau tronçon chaque fois que le chemin a monté de 1 m). Chaque case est mise à niveau, à un nombre
  entier de mètres (`TER_PAS`) : deux terrasses voisines sont au même niveau ou à 1 m l'une de l'autre, et entre elles, **un muret de pierre claire, toujours le
  même** (44 cm d'épaisseur, une couvertine à 20 cm au-dessus de la terrasse du haut), parallèle ou perpendiculaire au chemin. **Les fleurs** : sur chaque
  terrasse, deux bandes de petits ronds parallèles au chemin (deux rangs en quinconce chacune), **toute la terrasse d'une seule couleur** (rouge, jaune, bleu,
  blanc, orange, rose, violet : la couleur suit la bande et le tronçon, deux terrasses voisines n'ont jamais la même). Pas de terrasse : sur les chemins et leur
  bord, les places, les maisons et leur devant, l'eau, le jardin du moulin, ce que voit l'image des combats ; ni là où il faudrait creuser ou remblayer de plus
  de 1,3 m (trop raide, règle 6) ; ni en petit groupe isolé (moins de 24 m²). Les massifs jaunes et les rangées de buissons ne vont plus sur les terrasses.
- **Vérifié** : 61 chemins, 51 arrêts, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers ; 60 chemins d'entrée, tous bons ; la vue de la
  caméra des combats n'a pas changé d'un pixel. Compte : 202 bornes, 836 morceaux de muret, ~2 150 petits ronds de fleurs. Le .glb fait 35 Mo.
  Images : `essais-peinture/Bornes a cristal et terrasses - vues.jpg`.
- **Franchement** : avec ces règles, **seulement un cinquième environ du terrain libre devient des terrasses** (729 m² sur 4 377 m²) : la ville est en pente
  presque partout, et sur les pentes plus raides que 27° une terrasse de 2 m de profondeur demanderait plus de 1 m de muret (règle 6 : on n'y touche pas, elles
  gardent leurs rangées de buissons). Là où les terrasses sont petites, des murets ressortent comme des dalles plantées dans la pente : pas beau. À décider avec
  Romain : des murets plus hauts (1,5 m) pour faire des terrasses aussi sur les pentes raides, ou adoucir les collines, ou garder comme ça.

## Les jardins partout (11 décembre, vers 4 h 25)
- **Romain, à la voix** : (2 h 00) **« pour les jardins, tu peux remettre des petits arbres… tu mets plein de petits buissons, de petits arbres »** ; (2 h 04)
  **« il va falloir commencer à fabriquer les jardins, mais absolument partout sur la carte »**, « fais ça en dernier » ; (3 h 19) **« Ouais, tu peux lancer, mais
  essaye de m'en mettre vraiment partout, mais pas désordonné. Tu essaies de me les mettre proprement, quoi »**, même sur les toits.
- **Fait (`build.py`, « LES JARDINS PARTOUT », `JARDINS_PARTOUT = True`)** : rien n'est posé au hasard, chaque plante suit une règle, et chaque sorte de plante a
  **sa couleur fixe** (pour que le peintre la retrouve d'une vue à l'autre) :
  1. **8 grands arbres repères** (vert bleuté), toujours aux mêmes endroits, chacun avec un nom (`JARDIN_REPERES`) : l'arbre de la Fonderie, de l'Amphithéâtre,
     de l'Observatoire, du Parc, du Moulin, du Canal, de l'Étoile, de la Serre (choisis parmi les endroits les plus dégagés de chaque quartier :
     `REPERES=1 python3 build.py` les liste) ;
  2. **une bordure de lavande** (violet clair : une touffe tous les 30 cm) des deux côtés de chaque chemin et de chaque escalier, là où le sol est de plain-pied
     (pas sur les ponts ni sur les places ; pas de bout de moins d'un mètre) ;
  3. **une haie basse taillée** (vert sombre) à la place de la lavande, là où le sol tombe à côté d'un chemin plat, par morceaux d'au moins 4 m (pas le long des
     escaliers) ;
  4. **le jardin du moulin** (`JARDIN_ZONE`, du moulin à l'amphithéâtre) : une allée de petits arbres (vert moyen, tronc brun) et de buissons (vert tendre) en
     alternance le long des allées du jardin, des buissons le long des ruisseaux, un petit verger en quinconce dans le reste ;
  5. **des massifs fleuris** (jaune d'or, cadre de buis vert sombre : 2,2 m sur 1,2 m) en rangées le long des chemins (trois rangées au plus), et sur le plat
     libre loin des chemins, sur un quadrillage fixe ;
  6. **sur les pentes douces** : des rangées de buissons (vert tendre) qui suivent la pente (une courbe de niveau tous les 1,2 m de hauteur) ; pas sur les murs
     trop raides ;
  7. **sur les toits plats des maisons** : une jardinière de marbre fleurie (lavande) le long de chaque grand côté ; rien sur les maisons à dôme.
  Rien sur les places, les chemins, l'eau, les étals, ni dans ce que voit l'image des combats (vérifié : la vue de la caméra des combats n'a pas changé d'un pixel).
- **Ajouté par Claude, à faire confirmer** : la règle 6 (rangées sur les pentes) n'était pas dans la liste proposée à Romain ; sans elle, les pentes (la plus
  grande partie de la ville) restaient vides. Si ça ne lui plaît pas : `RANG_OK` (ou enlever le bloc « 7. les pentes »).
- **Vérifié** : 61 chemins, 51 arrêts, tout dans les règles sauf l'escalier du temple (à part) ; rien en travers d'un chemin ; 60 chemins d'entrée, tous bons.
  Compte : 8 grands arbres, ~3 000 touffes de lavande, 57 morceaux de haie, 20 petits arbres, 48 buissons, 50 massifs, ~4 500 buissons en rangées, 64 jardinières.
  Le fichier .glb passe de 23 à 31 Mo. Images : `essais-peinture/Jardins partout - vues.jpg`.
- **Franchement** : les bordures de lavande sont partout le long des escaliers : de loin, ça fait des lignes violettes qui peuvent rappeler les petites rambardes
  enlevées le 10 décembre. Si ça gêne : les garder seulement le long des chemins plats (les volées d'escalier sont déjà repérées dans le code).

## La route de la serre au moulin (11 décembre, vers 3 h 50)
- **Romain, à la voix (3 h 43)**, à la question posée plus bas : **« si tu veux, tu peux enlever une des deux maisons, oui. Et la porte du moulin, ouais, c'est tourné
  vers la serre. Enfin, l'entrée est côté serre. »**
- **Fait (`build.py`)** : des deux maisons entre la serre et le moulin, celle qui était sur la ligne (vers 262,8 ; 404,3) est enlevée, l'autre reste ; la porte du
  moulin est sur sa face sud, côté serre (292 ; 379), sous ses colonnes ; une route droite (« Allee de Moulin », 9 unités = 1,8 m de large, 11,2 m, 2,40 m de
  descente en marches de 16 cm) va de cette porte à l'arrêt `c`, juste au bout de la petite place de la serre. La maison du meunier garde sa porte et son escalier,
  à côté. Le bloc est dans la boucle des entrées (`if nom == 'Moulin'`).
- **Vérifié** : 61 chemins, 51 arrêts ; tout dans les règles sauf l'escalier du temple (à part) ; 60 chemins d'entrée, tous dans les règles, rien en travers ;
  43 maisons. Images : `essais-peinture/Route de la serre au moulin - vues.jpg`.
- **Franchement** : les deux escaliers (moulin et maison du meunier) descendent côte à côte vers l'arrêt `c` ; ça se lit bien, mais on peut les réunir si ça gêne.
- **Ensuite** : la végétation partout (go de Romain à 3 h 19 : « vraiment partout, mais pas désordonné… proprement »).

## L'arche du fond et la caverne qui se referme autour de la ville (11 décembre, vers 3 h 20)
- **Romain, à la voix (2 h 58 – 3 h 07)** : derrière le temple, **« il y a plus trop de ville, c'est la grotte, la fin de la grotte »** ; **« une sorte d'arche de roche
  naturelle, une arche qui fait bien la symétrie avec le temple, qui passe derrière »** ; **« tout l'arrière du temple, il faut prolonger le caillou… dans les parois de la
  grotte… parce qu'il y a tous les bâtiments qu'on peut pas visiter, le fouillis de bâtiments »** ; **« derrière le temple, tu mets 2 grands piliers de roche et tu fais
  venir le dôme sur ces piliers de roche, et après derrière ça vient se terminer, la grotte se referme ; et après tu englobes la totalité de la ville dans cette
  roche ; et ensuite on va passer au jardin »**.
- **Fait (`build.py`, « LA CAVERNE SE REFERME AUTOUR DE LA VILLE », « L'ARCHE DU FOND »)** : derrière le temple, une alcôve avec deux grands piliers de roche,
  symétriques par rapport au temple (22 m d'écartement), une arche de roche de l'un à l'autre et des masses de roche qui la relient à la voûte ; derrière, l'alcôve se
  referme. Tout autour, la paroi de la caverne en roche nue monte jusqu'à la voûte (`CAVE`, `cave_dedans`, `CAVE_D`).
- **Corrigé à 3 h 17 (Romain : « j'aurais préféré que tu laisses les bâtiments qui étaient à droite et à gauche du temple, toute la forêt de bâtiments » ; « repousse un
  petit peu les roches sur le côté droit et gauche, histoire qu'on revoie les bâtiments »)** : la ville au loin est revenue ; la paroi passe une vingtaine de mètres
  derrière elle, et n'avance jusqu'au temple que derrière lui.
- **Derrière le moulin (3 h 20)** : **« tu m'enlèves les escaliers un peu en triangle qui servent à rien, qui passent sur la petite rivière qui vient de la fontaine ; tu
  laisses que les petits chemins annexes qui se baladent dans les jardins »** : `m2`–`a` et `ab`–`m2` enlevés ; les allées du jardin redessinées (et leur pente
  calculée autrement : aller-retours, 12 % au plus).
- **Question posée (réglée à 3 h 43, voir plus haut)** : **« tu as changé le sens de l'entrée du moulin, je préférais qu'elle soit dans l'autre sens »** ; **« entre la serre et le moulin, il y
  a 2 bâtiments, tu me les pousses un petit peu et tu fais une route droite qui part des serres jusqu'au moulin »**. Essayé : une route droite de la serre à la porte
  du moulin passe en biais à travers les deux maisons ; il faudrait les écarter d'environ 4 à 5 m chacune (l'une finirait au bord du canal), ou en enlever une ; et la
  maison du meunier est collée au côté ouest du moulin. Défait, en attendant son choix.
- **Franchement** : l'histoire de fond dit que la cité était « une capitale de la taille de Paris » ; la ville au loin derrière la paroi garde cette idée.
- **Vérifié** : chemins et entrées inchangés, tout dans les règles. Images : `essais-peinture/Arche du fond et caverne fermee - vues.jpg`.
- **Ensuite (Romain)** : « on va passer au jardin » — la végétation partout, avec des règles strictes.

## Fontaine de la scène, escaliers de la scène, thermes, entrée du temple, bassin miroir (11 décembre, vers 3 h 40)
- **Romain, à la voix (2 h – 2 h 59)** : **« derrière la scène, une grosse fontaine… elle part d'un côté sous l'escalier comme tu as fait et de l'autre elle peut se
  déverser dans le lac… des petites cascades »** ; **« l'eau qui vient du lac, qu'on voie bien la liaison jusqu'au ruisseau »** ; **« l'escalier qui mène à la scène,
  c'est un peu bizarre… enlever cet escalier-là »**, **« un escalier sur le côté de la scène… entre la scène et le bâtiment… qui rejoint l'autre escalier qui monte
  depuis en bas »**, **« sur le côté droit, vers la maison voisine »** ; **« un escalier qui parte du côté gauche de la scène pour aller vers les thermes, parce que les
  thermes, ils ont pas vraiment de chemin propre à eux »** ; **« les thermes, le bâtiment, il vole »** ; devant le temple : **« deux carrés posés dans l'entrée du
  temple, vraiment en plein milieu de l'entrée »**, **« un autre carré un peu derrière, sur la gauche »** ; **« la rivière qui part de l'observatoire… une petite zone
  d'eau »** → bassin miroir proposé, **« ouais, ok »**.
- **Fait (`build.py`)** :
  - **La fontaine de la scène** (`FONT_C`, `FONT_CASC`, `CASC`) : derrière la scène, un grand bassin rond (4,4 m), une vasque à deux étages et un jet ; à l'est part le
    ruisseau (il passe sous l'escalier de la sortie de la Lyre) ; au sud-ouest, quatre petits bassins en cascade descendent jusqu'au lac du parc.
  - **Le lac relié au ruisseau** : le ruisseau du sud part maintenant du bord du lac (il commençait 3 m plus loin).
  - **Les escaliers de la scène** : celui qui partait du milieu de la scène par derrière (`a2`–`a`) est enlevé ; un nouvel arrêt `aS` (« À côté de la scène »), entre la
    scène et la maison voisine, d'où un escalier descend vers la sortie de la Lyre ; le chemin qui arrivait par le côté (`n4`–`a2`) y passe.
  - **Les thermes** : ils « volaient » à cause d'un calcul (la variable de leur hauteur était réutilisée ailleurs) ; ils sont maintenant posés sur le plateau de
    l'amphithéâtre, et leur porte est reliée au côté gauche de la scène par une allée (leur ancien chemin vers le nord est remplacé).
  - **L'entrée du temple dégagée** : les trois « carrés » étaient des boîtes de la ville au loin (le décor lointain) tombées dans le temple ; plus aucune n'est posée
    autour du temple.
  - **Le bassin miroir** (`MIROIR`) au pied de l'observatoire, 4,4 m sur 2,8 m, eau lisse ; le ruisseau de l'observatoire en part (il partait de dessous son parvis).
  - Le boyau de la grotte a un plafond voûté (plus naturel).
- **Vérifié** : 63 chemins, 51 arrêts, tout dans les règles (sauf l'escalier du temple, à part) ; 60 chemins d'entrée ; 43 maisons. Images :
  `essais-peinture/Fontaine de la scene, thermes, entree du temple - vues.jpg`.
- **Demandé ensuite (2 h 58 – 2 h 59), PAS ENCORE FAIT** : derrière le temple, **« la roche, elle est pas juste derrière, il y a une sorte d'arche de roche naturelle,
  une arche qui fait bien la symétrie avec le temple, qui passe derrière ; et après, plus loin, la grotte se resserre et c'est la fin de la grotte »** ; **« tout
  l'arrière du temple, il faut prolonger le caillou pour que ce soit la fin de la grotte »**, **« dans les parois de la grotte »**, **« parce qu'il y a tous les
  bâtiments qu'on peut pas visiter là, le fouillis de bâtiments »**.

## L'utilité de chaque bâtiment — PROPOSITION (11 décembre, vers 3 h 30)
- **Romain, à la voix (1 h 58)** : **« à chaque maison une utilité… des fois il y a des maisons juste parce que c'est des maisons… la plupart, il faut qu'ils aient
  vraiment une utilité dans le village »**, puis **« une utilité à chaque bâtiment »**.
- **Proposé, rien de construit** : `UTILITE-DES-BATIMENTS.md` (les grands bâtiments et les 42 maisons, quartier par quartier, autour des quatre guildes — Oeil,
  Chaudron, Lyre, Étoile ; 8 simples maisons d'habitation) et le plan numéroté `essais-peinture/Utilite des maisons - plan numerote.jpg`. **En attente de son avis.**

## La grotte plus profonde (11 décembre, vers 3 h 10)
- **Romain, à la voix (vers 2 h)** : **« augmente la profondeur de la grotte, qu'on voie que la grotte, elle se prolonge beaucoup plus loin. Et comme ça, ça finira en
  fondu au noir »** ; **« on voit que ça s'arrête tout de suite devant l'entrée. Le trou. »**
- **Fait (`build.py`, `GR_TUNNEL`, `gr_tunnel`, `GR_EPZ`, `GR_NOIR`)** : au fond de la grande salle, un boyau continue sous la colline, dans l'axe de l'arrivée du
  canal puis en s'écartant un peu, 16 m de plus (la grotte fait maintenant environ 35 m de profondeur depuis l'entrée) ; il rétrécit (6,4 m → 3,2 m de large) et son
  plafond descend (14 m → 5 m) ; le canal continue dedans jusqu'au bout ; sa roche et son eau deviennent de plus en plus sombres, jusqu'au noir. Au-dessus du boyau,
  la roche est épaisse : on peut y poser des choses (seule la grande salle reste interdite). 30 stalagmites, 40 stalactites. Chemins : rien n'a bougé (vérifié).
- Images : `essais-peinture/Grotte plus profonde - vues.jpg`.
- **Question posée à Romain** : devant le temple, quels sont les « trois carrés de travers » ? (image numérotée `essais-peinture/Devant le temple - quels carres.jpg` :
  1 et 2 = les deux pavillons tournés à 45° sur les terrasses — mis là d'après l'image des combats —, 3 et 4 = les rangées de blocs carrés le long du parvis, 5 = les
  socles, 6 = les jardinières au pied de l'escalier du temple.) Et à l'amphithéâtre, quel est « le bâtiment » à côté de la scène, pour l'escalier sur le côté ?

## Marché étalé, pont du marché, passage dans la roche, allées du jardin (11 décembre, 1 h 50 → 2 h 45)
- **Romain, à la voix (1 h 50 – 1 h 56), en regardant la maquette** : l'amphithéâtre : **« enlève les 4 colonnes avec le panneau. Mets juste la scène et c'est
  tout »** ; **« au niveau de la cascade à côté du belvédère, je t'avais dit de me faire un petit chemin qui passe à l'intérieur de la roche »** ;
  **« l'observatoire est encore un peu trop large… il dépasse encore un peu trop de la montagne. Donc réduis-le encore un peu »** ; le marché « un peu petit » :
  **« étaler les étals sur toute la zone… qu'il soit pas juste sur une place »**, **« peut-être même qu'il aille jusqu'à la serre »** ; le pont « qui passe
  devant la serre… et qui donne sur rien » : **« tu peux l'enlever »** ; **« tu fais juste un pont… il partirait du milieu du marché et il irait tout droit
  jusqu'à la serre »** ; **« les 4 côtés du marché, il y a un escalier qui part »** ; **« tu mets des étals un peu partout… sur la route à côté de la serre,
  un petit peu au-dessus, en dessous du cratère, sur les hauteurs, à droite à gauche… tu agrandis vraiment la zone du marché »** ; **« à côté du moulin… un
  escalier qui sert un peu à rien, derrière le moulin. Il passe au-dessus de l'eau de façon bizarre… enlève-le tout simplement »** ; **« derrière le moulin…
  du moulin jusqu'à l'amphithéâtre, tout ça c'est les jardins. Des petits chemins secondaires, pas avec des escaliers… qui se promènent dans le jardin »**.
- **Fait (`maquette3d/build.py`)** :
  - **La scène de l'amphithéâtre** seule (les 4 colonnes, le linteau et le fronton enlevés).
  - **Le passage dans la roche** (`pR`–`b1`, `ROCHE`, `carve(roche=True)`) : un nouvel arrêt `pR` « Entrée du passage de la roche », sur le chemin de la chute
    d'eau au hangar (`w1`–`ne1` passe par lui) ; de là, un escalier de 1,2 m de large entre dans la paroi à l'est de la cascade, passe derrière le haut de la
    chute, et débouche au coin nord-est du belvédère. C'est une fente taillée à pic, à ciel ouvert (le terrain ne sait pas faire de vrai tunnel) : vue de la
    ville, une fissure discrète dans la roche. L'arrêt `w1` garde sa hauteur (`ZS_TENUS`).
  - **L'observatoire** : son parvis passe de 9 m à 7,4 m de rayon (`OBS_R` 37), la tour, les colonnes et le dôme réduits d'autant.
  - **Le pont qui ne menait à rien enlevé** (`c`–`s3`, et l'arrêt `s3`), **et l'escalier en biais sur le canal derrière le moulin aussi** (`c`–`v`, l'ancien chemin
    du moulin à la voie sacrée).
  - **Le pont du marché** (`mk`–`sr`) : du milieu du marché, tout droit vers l'ouest (2,4 m de large), il passe le canal et arrive à l'arrêt `sr`, devant la porte est
    de la serre, dans son axe (la porte est forcée là). La barque a descendu le canal de quelques mètres.
  - **Le marché ouvert sur ses quatre côtés** : à l'ouest le pont, au nord un escalier tout droit entre la halle et le four à pain jusqu'à l'arrêt `mN` (« Haut du
    marché », sur l'ancienne ligne `c`–`v`, d'où l'on continue vers la voie sacrée), à l'est l'escalier de la voie sacrée, au sud le grand escalier.
  - **Le marché étalé** (« LE MARCHÉ ÉTALÉ ») : 7 étals sur la grande place (autour de la fontaine, hors des quatre allées) ; **une petite place pavée devant la
    serre** (`PSERRE`, 7,2 m × 10,8 m, « Petit marché de la serre ») avec 4 étals ; et 11 étals tout autour, chacun tourné vers la rue la plus proche (sur la
    route de la serre, au-dessus du marché, le long de la voie sacrée…), avec un socle de pierre quand le sol penche. Franchement : **le quartier est déjà plein**
    (chemins, maisons, canal, pentes) ; pour beaucoup plus d'étals, il faudrait enlever des maisons ou faire d'autres petites places.
  - **Les allées du jardin** (« LES ALLÉES DU JARDIN », `JARDIN_VIAS`) : trois allées de gravier d'1 m, sans une marche (12 % au plus), le sol taillé dessous : du parc de
    la Lyre vers l'est le long du ruisseau ; une boucle autour du parterre bas (depuis l'arrêt `m2`) ; au sud du ruisseau jusqu'à la maison voisine du moulin. Ce ne
    sont pas des chemins du trajet (pas d'arrêt).
- **Vérifié** (`mesure_chemins.py tout`) : 62 chemins, 50 arrêts ; tous dans les règles sauf l'escalier du temple (l'image des combats, à part) ; rien en travers ;
  59 chemins d'entrée dans les règles ; 42 maisons. Images : `essais-peinture/Marche etale, passage dans la roche, allees du jardin - vues.jpg`.
- **Demandé ensuite à la voix (vers 2 h), PAS ENCORE FAIT, dans cet ordre** : la grotte beaucoup plus profonde (« qu'on voie qu'elle se prolonge beaucoup plus
  loin… ça finira en fondu au noir ») ; une utilité pour chaque maison et chaque bâtiment (« la plupart, il faut qu'ils aient vraiment une utilité dans le village »,
  quelques simples maisons) ; devant le temple, les trois « carrés de travers » à enlever (ils ne viennent pas de l'image des combats, d'après Romain) ; derrière la
  scène de l'amphithéâtre, une grosse fontaine dont l'eau part d'un côté sous l'escalier (le ruisseau) et de l'autre se déverse dans le lac du parc par de petites
  cascades (« qu'on voie bien la liaison ») ; l'escalier qui arrive de face sur la scène enlevé, remplacé par un escalier sur le côté de la scène, entre la scène et le
  bâtiment, qui rejoint l'escalier qui monte d'en bas ; un bassin miroir au pied de l'observatoire, d'où part la rivière (proposé par Claude, Romain : « ouais, ok ») ;
  **en tout dernier** : des petits arbres, des buissons, des jardins « absolument partout sur la carte » (« fais ça en dernier, ça va être très compliqué »), posés
  par des règles strictes pour que le peintre ne les invente pas différemment d'une vue à l'autre.

## Jardins enlevés, grande grotte, rue de la tour, lavoir, bassin de l'Étoile, ruisseaux, piliers (11 décembre, 0 h 43 → 1 h 26)
- **Romain, à la voix (0 h 43 – 0 h 59), en regardant la maquette dans Blender** : les jardins (« carrés verts ») : **« on va les enlever »** ; **« les cristaux du
  plafond, il faut les remettre »** ; la serre « pas bien placée », **« enlève la maison à côté de la serre et mets la serre sur toute la zone »** ; deux grands piliers
  « sur la route » (entre l'observatoire et l'Étoile, et à droite du temple) ; **la tour des guetteurs « un peu en dehors » : « un accès direct à la place de
  l'Étoile », « reliée par des grands chemins », « le bâtiment principal de la place », « faut la mettre en valeur »** ; devant son entrée, **« plein de bâtiments
  tous attachés ensemble », « une vraie rue qui mène à la tour »** ; le petit bâtiment à dôme près du grand à deux dômes (l'arsenal) : **« je voudrais qu'il soit
  collé »** ; l'eau qui sortait de la place « au milieu de nulle part » : un **bassin « assez grand » autour des cristaux, « mais qu'on voie l'étoile »**, le cours
  d'eau « jusqu'au canal principal », « qu'il suive l'escalier », « il passe sous l'escalier, ça fait un petit pont » ; **« ça va être ta mission : tous les cours d'eau,
  tu les fais mieux passer, avec des petits ponts […] qu'ils soient bien tracés »** ; **la grotte : « qu'on puisse voir l'intérieur, beaucoup plus grand, une immense
  grotte, très haute, et dedans des stalagmites »**, pas de chemin dedans (« non ») ; **l'« abri dans les airs » à droite du temple (le lavoir) : « l'enlève pas,
  adapte-le un petit peu, on mettra des jardins autour »** ; **« le belvédère, qu'il soit collé à la roche, tu l'as pas fait coller par derrière »** ; un chemin de la
  grotte au belvédère, « un petit chemin un peu discret, peut-être carrément dans la roche ? » (pas tranché) ; puis « tu me fais toutes ces modifs ».
- **Fait (`build.py`)** : `JARDINS = False` (jardins, potagers, vergers) ; `CRISTAUX_PLAFOND = True` (les cristaux qui pendent de la voûte reviennent, sauf
  dans la montagne) ; `SERRE` = (148 ; 425 ; 211 ; 479), la maison voisine enlevée, le chemin `g2`–`t` enlevé (il traversait la serre) ; les arrêts `p3` et `p4`
  écartés des piliers, `o2`–`e2` et `p3`–`g4` font le tour du socle (`REG_LIGNES`) ; **la tour** : porte à l'ouest sur la place, au niveau de la place, par une
  allée de 2,8 m ; porte au sud, au bout de la rue, avec un perron de 11 marches jusqu'à `e3` ; son socle ne dépasse plus le niveau de la place ; **« LA RUE DE LA
  TOUR »** : le chemin `e3`–`e4` est bordé de 5 maisons collées (2 d'un côté, 3 de l'autre ; arsenal et école empêchent le reste), façade et porte sur la rue
  (`RUE`, `ent_rue`) ; une maison à moins de 3 m d'un grand bâtiment vient se coller contre lui (`COLLE_BAT`, servie en premier pour sa porte) ; **le bassin de
  l'Étoile** : 4,6 m de large (`ET_R`), les branches de l'étoile partent de son bord, une rigole dans le dallage (`ET_A` = 117°, entre deux branches) jusqu'au bord
  de la place ; le chemin `e2`–`e` entre sur la place plus au nord pour ne pas le frôler ; **les ruisseaux** : tracés arrondis (`arrondi`), celui du parc passe
  au nord du moulin, celui de l'Étoile part du bassin ; leur lit est creusé à la fin (« RUISSEAUX CREUSÉS ») et descend toujours : sous un chemin il passe 1,3 m
  plus bas, la dalle ou les marches font le pont ; **« LA GRANDE GROTTE »** (`GR_C`, `GR_R`, `gr_front`, `gr_dans`, `GR_LIGNE`) : le terrain ne sait pas faire de
  plafond, donc le sol est creusé seulement pour le dessin (`ZC` ; `hz()` garde le dessus de la colline) et le dessus de la colline devient une dalle de 1,2 m
  (« Grotte : la voûte ») ; entrée en arc, 10 m de large, 17 m de haut ; plafond jusqu'à 22,6 m ; 24 stalagmites, 30 stalactites, 3 colonnes, rien juste derrière
  l'entrée (on voit dedans) ; le canal continue jusqu'au fond ; **le lavoir** : il flottait de 2 à 5 m ; il est posé sur une terrasse de 11,6 × 9,6 m (place des
  jardins), à 14,1 m, et son chemin rejoint `p3` ; **le belvédère** : `MONT_PIED` passe 1,5 unité dans sa terrasse et la roche part de son niveau (`MONT_BASE`).
- **Vérification** : `mesure_chemins.py` vérifie maintenant aussi **la règle 2 : rien en travers du chemin** (un rayon à 1,2 m au-dessus du sol, tous les 25 cm :
  pilier, mur, maison, colonne ; les portes ne comptent pas). Résultat : 58 chemins (57 dans les règles, l'escalier du temple à part), 48 arrêts sur du plat,
  58 chemins d'entrée, tous dans les règles, **rien en travers**. 41 maisons. Images : `essais-peinture/Grotte, rue de la tour, lavoir - vues.jpg` et `- vu de dessus.jpg`.
- **PAS FAIT, à trancher avec Romain** : le chemin discret de la grotte au belvédère (proposé : un chemin de halage au ras de l'eau le long du canal, qui passe sous
  les ponts — il faut creuser le canal plus profond —, puis un escalier taillé dans la paroi à côté de la cascade jusqu'au belvédère) ; les maisons près du moulin.
- Fichier Blender envoyé à 1 h 26 ; **avis pas connu.**

## La pente douce à droite du temple et la grotte du canal (11 décembre, 0 h 12 → 0 h 21)
- **Romain, à la voix, 23 h 51 – 23 h 53** : **« quand on est de face au palais d'Elyra, le côté droit, j'aimerais bien que la montagne descende doucement,
  qu'elle soit pas abrupte comme les autres faces […] et que l'eau qui passe soit sous la colline et que ça fasse une sorte de grotte »** ; « ça va
  éliminer pas mal d'immeubles, mais c'est pas grave, tu les enlèves » ; « on écrème un petit peu et après on remettra ». (Il avait dit « je te redirai »
  parce que la file d'attente de la voix était pleine ; ses messages sont arrivés quand même, donc c'est construit.) Face au temple, la droite = l'ouest
  du plan = le côté du canal.
- **Choisi par Claude, à faire confirmer** : la pente est vraiment douce (27°), donc elle couvre **tout le quartier sud-ouest** jusqu'au bord ; au nord, la
  colline reste une falaise (70°) pour ne pas enterrer la serre, le grand laboratoire et l'arrêt des serres ; le canal ne ressort plus dans le quartier.
- **Comment (`build.py`, « LA PENTE DOUCE À DROITE DU TEMPLE ET LA GROTTE DU CANAL », au début)** : `PENTE_K` = la crête (le bord ouest de la terrasse ouest,
  puis le mur ouest du temple), `PENTE_G` = 0,51 (27°), `PENTE_YN` = 510 (la ligne de la falaise nord), `GROTTE` = (237,7 ; 520) : le canal à ciel ouvert
  s'arrête là (`D['canal']` est coupé : ponts, berges, parcelles et eau ne connaissent plus que lui) ; un trou noir en arche marque la grotte. Les deux
  ruisseaux du sud-ouest sont enlevés ; un replat pour le pilier sud-ouest et pour le lavoir ; l'arrêt `s3` (Rive du temple) déplacé en (272 ; 499), face
  à la grotte ; **un chemin ajouté `s1`–`s2`** : de la terrasse ouest, on descend la pente à pied (la balustrade ouest s'ouvre là) ; plus de jardinières
  ni de cascade sur l'ancien mur ouest de la terrasse (il n'y a plus de mur). Chemins et maisons se sont recalculés tout seuls sur la pente.
- **Vérifié** : 59 chemins (58 dans les règles, l'escalier du temple à part), 48 arrêts sur du plat, 56 chemins d'entrée tous dans les règles ; **40 maisons**.
  Images : `essais-peinture/Pente douce et grotte - vues.jpg` et `- vu de dessus.jpg`. Fichier Blender envoyé à 0 h 21 ; **avis pas connu.**
- **Questions posées à Romain, sans réponse** : enlever les jardins (les « carrés verts ») ? ; la pente sur tout le quartier, ça lui va ? ; regarnir en maisons.

## La montagne et la cascade derrière le belvédère, le moulin redressé (10 décembre, 23 h 45 → 11 décembre, 0 h 10)
- **Romain, à la voix (pendant que le reste se construisait)** : **« le belvédère, je voudrais qu'il soit un peu intégré dans une montagne. Tout ce qui est
  derrière le belvédère, tu m'as fait une continuité de ville : tu peux enlever tous les bâtiments et faire en sorte que c'est la roche qui est là. Et là, on
  va mettre une cascade. »** ; à la question « roche brute ou paroi travaillée ? » : **« c'est la paroi nue de la roche »** (la seule roche nue de la ville).
  Le moulin à eau : « tout de travers, il rentre à moitié dans le pont », « le remettre un peu droit par rapport à son moulin » ; « tout le pack de maisons,
  ce petit quartier, il faut qu'elles soient bien remises dans l'ordre » ; **la règle des groupes : « t'es pas obligé de faire toutes les maisons droites
  les unes par rapport aux autres, comme un lotissement, mais chaque groupe de maisons, que ça soit un peu logique, qu'il soit bien mis »** ; le chemin de
  la tour des guetteurs vers le temple : « toutes les maisons sont de travers, il faut me remettre tout ça droit par rapport au chemin ». Les « carrés
  verts avec une sorte de tuyau et du bleu » qu'il ne reconnaît pas = les jardins (une dalle verte, une vasque, de l'eau) : question posée, pas tranchée.
- **La montagne (`build.py`, « LA MONTAGNE DERRIÈRE LE BELVÉDÈRE », tout au début)** : `MONT_PIED` = le pied de la paroi (juste derrière le belvédère, un
  éperon qui avance jusqu'au bassin de la chute, puis derrière le hangar) ; au nord, le sol monte à 70° jusqu'à la voûte ; couleur à part (« roche nue »,
  gris) ; la ville au loin et les piliers lointains sont enlevés dans la montagne ; plus de balustrade au fond du belvédère. **La cascade** dévale la paroi
  sur l'éperon (25 m) puis tombe dans le bassin du canal (objets « Cascade sur la paroi » et « Chute d'eau »).
- **Le moulin** : reculé de 3 m vers le nord (282–316 ; 353–379), il ne touche plus le pont ; sa roue est droite, contre son mur, dans le canal ; 5,5 m de haut.
- La pente douce à droite du temple et la grotte : faites ensuite (partie du dessus).
- **Vérifié** : 58 chemins d'entrée sur 58 dans les règles, 57 chemins sur 58, 48 arrêts sur du plat ; 42 maisons. Images refaites :
  `essais-peinture/Maisons rangees - vues.jpg` et `- vu de dessus.jpg`. Fichier Blender envoyé à 0 h 10 ; **avis pas connu.**

## Les maisons rangées, l'observatoire réduit, le cratère refait, plus de cristaux (10 décembre, 23 h 37 → 23 h 59)
- **Romain, à la voix, en regardant la maquette dans Blender** : « les maisons, c'est un peu chaotique, est-ce qu'on peut pas ranger un peu plus ? ». Proposé :
  des rangées le long des chemins — **refusé** : « non, j'aime bien le côté où chaque maison est bien intégrée dans le décor, un décor un peu de montagne ».
  Ce qu'il veut : « certaines maisons se rentrent l'une dans l'autre » ; « des fois elles sont proches d'une autre, mais sans être collées, ça laisse un petit
  espace, c'est un peu étrange » ; **« quitte à avoir deux maisons très proches, autant les mettre collées, qu'elles fassent vraiment un tout »** ; « des
  maisons un peu de travers, on sait pas pourquoi […] un peu plus droites par rapport à l'allée » ; « des maisons très hautes, on sait pas pourquoi » (celles
  autour de la place de l'Étoile, et un bâtiment presque collé à l'observatoire) ; « l'observatoire est plus grand que la montagne […] le réduire en taille » ;
  **« enlève-moi aussi tous les cristaux », « sauf celui de l'Étoile, c'est sympa »** ; « le cratère, faut que ça soit plus clair que c'est un cratère ».
- **Les maisons (`build.py`, « LES MAISONS RANGÉES », dans le bloc des entrées)** : elles restent où elles étaient, mais (1) chacune se met droite par rapport
  à l'allée la plus proche (grand côté le long de l'allée) ; (2) deux maisons qui se touchent ou presque : la seconde se COLLE à la première (même sens, mur
  contre mur, 3 au plus par bloc) ; sinon un vrai passage de 2 m au moins (`ECART_MAISONS`) ; (3) chaque maison et chaque grand bâtiment est posé sur une
  **terrasse** taillée dans la pente, à la hauteur de sa porte (`terrasse()`), et sa hauteur part de sa porte : plus de mur de 15 m du côté bas ; (4) les
  maisons font de 3,2 à 5,2 m de haut (5 à 8,2 m avant), plus un étage pour certaines. Résultat : 57 maisons redressées, 13 collées (10 blocs de 2 ou 3),
  18 écartées, 9 retirées faute de place, 5 sans chemin possible, 1 devant l'escalier de l'observatoire : **il reste 43 maisons** (58 avant ce soir).
- **L'observatoire** : `OBS_R = 45` (parvis de 9 m de rayon au lieu de 12) ; la tour, les colonnes, l'anneau et le dôme réduits d'autant (`OBS_K`), la tour
  9 m de haut au lieu de 11. Son escalier arrive toujours de l'arrêt `ne2`.
- **Le cratère** : sa forme est posée à la fin (centre `CRAT` = (456 ; 500)) : une cuvette bien ronde de 4,4 m de rayon, 6 m de creux, à fond plat et brûlé
  (disque sombre), un bourrelet de 1,4 m tout autour ; les blocs de gravats posés autour sont enlevés.
- **Les cristaux (`CRISTAUX = False`)** : enlevés partout — petits cristaux au sol, grands cristaux des places, du parvis et du temple, ceux des piliers de
  la voûte, **ceux qui pendent du plafond**. Restent : le bouquet au centre de la place de l'Étoile, l'œil de l'observatoire, Elyra et Raban dans leur
  cristal au fond du temple. À dire à Romain : ceux du plafond et ceux du parvis (image des combats) sont partis aussi.
- **Vérifié** : `mesure_chemins.py` : 59 chemins d'entrée sur 59 dans les règles ; 57 chemins sur 58 et les 48 arrêts comme avant. Images :
  `essais-peinture/Maisons rangees - vues.jpg` et `- vu de dessus.jpg`. Pas regardé maison par maison. Fichier Blender envoyé à 23 h 59 ; **avis pas connu.**

## Plus d'arbres ni de petits murets ; une porte et un chemin d'entrée pour chaque bâtiment (10 décembre, 22 h 51 → 23 h 35)
- **Romain, à la voix** : avant 22 h 51 : « Ok, c'est bien pour les escaliers » (les escaliers sont validés). **22 h 51 : « tu vas retirer tous les arbres
  et tous les petits murets bizarres », « et tu vas faire en sorte que chaque bâtiment ait une entrée avec un chemin pour y aller depuis un escalier ».
  22 h 57 : « tu retires tous les petits murets, les petites rambardes autour des chemins », « et fais aussi des entrées pour chaque bâtiment ».**
- **Enlevé (`build.py`, deux interrupteurs en haut : `ARBRES = False`, `PETITS_MURETS = False`)** : tous les arbres (ceux du plan, les petits arbres posés au
  hasard, les cyprès, ceux du belvédère, du parvis, des terrasses et de derrière le temple), les haies et les buissons en boule (vus de haut, ce sont des
  arbres) ; les jardinières de marbre posées au hasard sur les pentes, les niches dans les talus, les bancs, les bordures des jardins, **tous les parapets
  le long des chemins, même sur les ponts**, les deux bouts de balustrade devant l'école et l'arsenal. **Restent** : les balustrades des places et des toits,
  les jardinières et leurs buissons sur le parvis et les terrasses du temple (ils sont sur l'image des combats), les massifs plats des potagers.
  À dire à Romain : les arbres des terrasses du temple étaient sur l'image des combats ; ils sont enlevés aussi (il a dit « tous »).
- **Les entrées (`build.py`, bloc « LES ENTRÉES », juste après les chemins)** : chaque maison et chaque grand bâtiment a **une porte** (battant de bois sombre,
  cadre de marbre : objet « Portes des maisons et des batiments ») et **un chemin d'entrée** (une « venelle », 1,2 m de large ; 1,8 m pour les grands
  bâtiments) qui va de la porte à un endroit PLAT d'un chemin de la ville (un palier, un arrêt, une allée douce — jamais au milieu d'une volée).
  Le programme essaie les quatre côtés de chaque maison (et trois portes par façade pour les grands bâtiments, toujours entre deux colonnes), garde le
  chemin le plus court qui ne traverse ni une maison, ni une place, ni le canal, ni un autre chemin, et le dessine avec les mêmes règles que les autres
  (`reg_profil` : palier devant la porte, marches de 16 à 18 cm, paliers, 35° au plus). La porte est à la hauteur du sol devant la maison, un peu plus haut
  ou plus bas s'il le faut. La colonnade d'une maison fait le porche de sa porte quand elles sont du même côté ; celle d'un grand bâtiment passe du côté de sa porte.
- **56 chemins d'entrée** : 40 maisons, 10 grands bâtiments (auberge, forge, fonderie, moulin, école, maison du conseil, atelier des golems, arsenal,
  grand laboratoire, serre) et 6 bâtiments à part : le **hangar** (son portail), les **thermes** (par la colonnade), la **tour des guetteurs** (une porte
  au-dessus du socle, baissé de 2,5 m à 1,55 m, une volée de marches jusqu'à l'arrêt `e3`), **l'observatoire** (une porte sur la tour, et enfin un escalier :
  il descend du parvis le long du bastion jusqu'à l'arrêt `ne2`), le kiosque et le lavoir. Longueur moyenne 5,4 m, le plus long 16,7 m (maison 58).
  Sans porte, exprès : le temple et les bâtiments de ses terrasses (ils ont déjà leurs portes éclairées, sur les places), la halle et le four du marché,
  la citerne, l'amphithéâtre, l'entrée du dédale (un trou, pas un bâtiment).
- **Ce qui a bougé pour ça (« tu bouges les trucs au fur et à mesure »)** : des parcelles sont RETIRÉES (elles restent dans `plan.json`, `build.py` les saute) :
  20 qui étaient à cheval sur une place, un grand bâtiment, la tour ou un pilier (dont 12 maisons — une était posée sur la halle du marché), 9 jardins pris
  sous une maison, 5 parcelles traversées par un chemin d'entrée (une maison devant l'escalier de l'observatoire, 4 jardins), **5 maisons qu'on ne pouvait
  pas relier**. Il reste **40 maisons** (58 avant) et 34 jardins. Le quartier est donc moins serré : à dire à Romain.
- **Vérifié** : `mesure_chemins.py` mesure maintenant aussi les chemins d'entrée (règles 8 et 9) : les **56 sont dans les règles** (pente la plus forte 31°,
  palier plat devant chaque porte, arrivée de plain-pied) ; les 58 chemins et les 48 arrêts : comme avant (seul écart, l'escalier du temple). Regardé sur des
  images : `essais-peinture/Entrees des batiments - vues.jpg` et `- vu de dessus.jpg`. **Pas regardé porte par porte** (une dizaine seulement).
- **Outils** : `build.py` écrit aussi `entrees.json` ; `python3 plan_entrees.py image.png` en fait un dessin vu de dessus (maisons, parcelles retirées en
  rouge, chemins, chemins d'entrée) ; `ENT_DEBUG=<bout de nom> python3 build.py` dit pourquoi un chemin d'entrée est refusé.
- **Pas fait** : le plan 2D (toujours celui d'avant les escaliers) ; les 48 vues à 360° ; les essais de peinture d'avant sont dépassés.

## TOUS les escaliers de la ville refaits avec les règles (10 décembre, 22 h 20 → 22 h 47) — cette partie l'emporte sur celles d'en dessous
- **Romain, 22 h 18, sur le grand escalier** : « c'est pas mal, l'escalier est propre », « l'escalier, c'est très bien » ; la paroi derrière est « vraiment
  raide », « après, ça peut être une falaise » (proposé pour la peinture, pas tranché : une paroi de marbre taillé avec des jardins suspendus, pas de roche nue).
  **22 h 19 : « refaire absolument tous les escaliers de la ville avec cette règle-là. Et tu modifies, tu bouges les trucs au fur et à mesure que tu as besoin. »**
- **Comment (`build.py`, bloc « TOUS LES CHEMINS DE LA VILLE REFAITS AVEC LES RÈGLES »)** : avant, un chemin suivait le terrain en ligne droite. Maintenant
  chaque chemin est DESSINÉ et le terrain le suit (taillé ou remblayé, avec un talus à côté, jamais un mur) :
  - sous 8° : une allée en pente douce, sans marches ; au-dessus : des volées droites (16 cm sur 30 cm ; 18 cm au plus quand la place manque, soit 31°),
    jamais plus de 2,9 m de montée par volée, un palier de 1,5 m au moins entre deux volées ;
  - un palier rond à chaque arrêt et à chaque tournant ; entre deux arrêts on monte OU on descend ; un pont plat au-dessus du canal ;
  - à un arrêt, deux chemins qui partent presque dans la même direction restent de plain-pied tant qu'ils se touchent (`REG_ARR`) ;
  - **les hauteurs des arrêts qui ne sont pas sur une place sont rapprochées** jusqu'à ce que chaque chemin tienne (`ZS`) : `b2` 6,5 → 8,1 m ; `v` 4,9 → 7,5 ;
    `fg` 1,6 → 5,8 ; `a` 13,0 → 11,7 ; `n1` 3,2 → 4,3 ; `n4` 11,4 → 10,4 ; `pk`, `m2` : + 0,6. Le sol est taillé autour.
  - `REG_LIGNES` : les chemins qui font un détour ; `REG_ENLEVES`, `REG_AJOUTES` ; `REG_SERRES` (affiché) : les chemins où ça ne tient pas (aucun aujourd'hui).
- **Ce qui a bougé** :
  - **la voie sacrée** n'est plus un chemin à part posé à côté des autres : ce sont les chemins `b1`–`b2`–`b4`–`v`–`v2`, larges de 2,8 m. L'arrêt `vT` est
    supprimé : `v2` (« Voie sacrée bas ») est sur le palier en haut des marches de l'est du marché ;
  - **l'escalier de l'est** (liste `GE`, comme le grand escalier) : de la terrasse est du temple (24,07 m) au quartier du temple (11,4 m), deux rampes en lacets
    contre le mur est, 5 volées de 17 marches de 14,9 cm (26°). Arrêts : `sE` (en haut, nouveau), `sT` (au tournant, nouveau), `s6` (déplacé au pied).
    Il remplace `s4`–`s6` et `s5`–`s6`, qui tombaient du mur. `s4`–`sE` et `s5`–`sE` suivent la terrasse ; une ouverture dans la balustrade est ;
  - **arrêts déplacés** : `s1` (en haut de l'escalier de la terrasse ouest, dans son axe), `e` (SUR la place de l'Étoile : il était au pied, deux chemins
    passaient par-dessus la place), `a` (à 3 m du ruisseau, il était dans son lit), `a2` (au milieu de la scène), `s3` (sur la rive, hors du lit du canal) ;
  - **détours** : `o`–`o2` par le sud du bastion de l'observatoire (il passait par-dessus : 13 m de bosse) ; `a2`–`a` longe le ruisseau puis le traverse ;
    `n4`–`a2` arrive sur la scène par le côté ;
  - **chemins enlevés** : `b1`–`n1` (une falaise de 13 m sous le belvédère : on y monte par la voie sacrée) ; `p1`–`a2` (il passait par-dessus le mur du fond
    de l'amphithéâtre ; pas la place entre ce mur et les thermes) ; `s2`–`s3` (à travers le coin de la terrasse ouest) ; `e`–`v2` ; `g2`–`g3` (il passait sur
    l'arrêt `lb` : doublon, enlevé tout seul) ; **ajouté** : `s2`–`g4`, un pont sur le canal vers le pied de la cascade. **58 chemins, 48 arrêts.**
- **Vérifié** (`mesure_chemins.py`, réécrit : il mesure tous les chemins et tous les arrêts ; `tout` les liste, `profil a b` montre le sol le long d'un chemin) :
  **57 chemins sur 58 respectent les règles 1, 3 et 4, et les 48 arrêts sont sur du plat.** Avant : 30 trop raides, 25 sans palier, 22 bosses.
  **Le seul qui dépasse : `y1`–`y2`, l'escalier du temple (36°, marches de 24 cm de giron)** : il vient de l'image des combats, on n'y touche pas.
- **Pas fait** : les règles 8 et 9 dans toute la ville (une entrée à chaque bâtiment, un accès jusqu'à elle) ; l'observatoire n'a toujours pas de chemin jusqu'à
  son parvis ; le plan 2D (`plan/plan.html`) n'est pas refait : `build.py` l'emporte pour les arrêts et les chemins ; les 44 vues à 360° ; les essais de
  peinture d'avant sont périmés (le sol a bougé). **L'avis de Romain sur la ville entière n'est pas connu.**
- Images : `essais-peinture/Tous les escaliers refaits - vu de dessus.jpg` et `… - vues.jpg`.

## Le grand escalier du temple : le premier trajet refait avec les neuf règles (10 décembre, 21 h 40 → 22 h 15)
- **Le go** : Romain, 21 h 32, « les 2 » (enlever les blocs roses ET refaire un premier trajet avec les règles) ; 21 h 33 : « vas-y, continue la
  maquette Blender ». Le trajet : la montée du Grand marché (2,21 m) au parvis du temple (21,27 m) : **19 m à monter, et seulement 7,8 m entre le
  bord sud du marché (y 468) et le mur nord du parvis (y 507)**. Une ligne droite à 30° demanderait 33 m : d'où des lacets.
- **Le dessin** (`build.py`, bloc « LE GRAND ESCALIER DU TEMPLE », interrupteur `GRAND_ESCALIER`) : trois rampes de 2,4 m de large, l'une au-dessus
  de l'autre, contre le mur nord du parvis. 7 volées de 17 marches (16 cm de haut, 30 cm de giron : **28°**, 2,72 m par volée), un palier entre deux
  volées, un palier à chaque tournant. Tout est décrit par la liste `GE` (paliers, volées, jardin) ; le reste (marches, terrain dessous, murs) en sort tout seul.
  - rampe 1 (y 471-483) : de l'esplanade au pied (2,21 m) vers l'ouest, 2 volées → **le palier du canal** (7,66 m, x 292-304, au-dessus du quai) ;
  - rampe 2 (y 483-495) : vers l'est, 3 volées → **le palier du cratère** (15,83 m, x 409-427, au bord du cratère) ;
  - rampe 3 (y 495-507) : vers l'ouest, 2 volées → **le haut du grand escalier** (21,27 m, x 339-351) : on entre sur le parvis par une ouverture dans
    la balustrade nord, **dans l'axe du temple** (x 345) ;
  - à l'ouest de l'arrivée, entre la rampe 2 et le parvis : un jardin à 0,9 m sous le parvis (une haie basse, rien qui dépasse dans l'image des combats).
- **Les murs** entre les rampes et autour des paliers : verticaux, en vert foncé (= petits jardins en espalier, le code des couleurs), posés tout seuls
  du côté le plus bas de chaque bord. **Pas de muret ni de rambarde** au-dessus des marches (Romain, 21 h 22 : « pour l'instant, enlève-les ») :
  les rampes 2 et 3 ont donc des bords à pic (5 à 8 m) sans garde-corps. Des rangs de jardinières sur ces murs ont été essayés puis enlevés
  (`JARDINIERES_ESCALIER = False`) : des boîtes blanches partout, l'escalier ne se lisait plus.
- **Les arrêts du trajet, chacun sur un palier** : `mk` Grand marché (la fontaine) → `m4` **Pied du grand escalier** (368 ; 477, sur l'esplanade au
  sud du marché ; il était sur la pente, à 7,4 m) → `gW` **Grand escalier, palier du canal** (nouveau) → `k` **Grand escalier, palier du cratère**
  (déplacé de 424 ; 500 à 418 ; 495, il est maintenant à 15,83 m au lieu de 12,9) → `gA` **Haut du grand escalier** (nouveau) → `y1` Cour d'Elyra.
  Entre deux arrêts on suit une rampe en ligne droite : on voit toujours la volée devant soi et le palier où l'on va.
- **La fin de la voie sacrée** : elle traversait toute la pente en biais jusqu'au parvis (avec un mur de 7 m à la fin). Elle s'arrête maintenant sur
  un palier à 4,93 m (x 427-441, y 433-447) d'où **une volée droite descend dans le marché par l'est** (une ouverture dans la colonnade est ; l'étal
  du rang de la fontaine à l'est est enlevé pour laisser passer l'allée). Nouvel arrêt `vT` **Entrée est du marché** sur ce palier ; `mk`–`vT` suit
  la volée ; `vT`–`v2` relie au bas de la voie sacrée (`v2` n'a pas bougé). La voie descend vers ce palier par le creux du vallon (x 424).
- **Chemins enlevés** (ils escaladaient la pente n'importe comment ; le grand escalier les remplace) : `m4`–`k` (55°), `k`–`y1` (58°), `m4`–`s3` (80°),
  `mk`–`v2` (53°), `v2`–`k`, `s4`–`k` (66°). **Ajoutés** : `m4`–`gW`, `gW`–`k`, `k`–`gA`, `gA`–`y1`, `mk`–`vT`, `vT`–`v2`. 61 chemins, 47 arrêts.
  Les trois nouveaux arrêts sont numérotés après les anciens (45 `gW`, 46 `gA`, 47 `vT`) : les numéros des caméras des autres arrêts ne bougent pas.
- **Aussi enlevé** : la colonnade sud du marché (le grand escalier monte juste derrière ; le marché s'ouvre au sud sur l'esplanade). Ajouté (règle 9) :
  une porte éclairée au four à pain du marché (la halle est ouverte). Aucune maison ne touche le trajet (vérifié : aucune maison entre le canal,
  le marché, le cratère et le parvis) : les terrains qui tombaient sur la pente sont poussés plus loin ou enlevés (`GE_ZONE`).
- **Vérifié** (`mesure_chemins.py`) : les 6 chemins du trajet et les 7 arrêts respectent les règles 1, 3, 4 et 6 (pente la plus forte 29°, jamais
  plus de 2,72 m sans palier, aucune bosse, chaque arrêt sur du plat). La fin de la voie sacrée : 33° au plus. Images : `essais-peinture/Grand escalier
  du temple - vues.jpg` et `… - vu de dessus.jpg`. **La vue de la caméra des combats ne change presque pas** : en bas de l'image, la balustrade nord est
  maintenant entière sauf l'ouverture de l'arrivée, au milieu ; un pot du parvis qui était caché le reste (l'image des combats n'en a pas).
- **Ce que ça change autour (pas refait)** : `v`–`v2` et `e`–`v2` arrivent maintenant dans le creux de la nouvelle fin de la voie sacrée (43° chacun,
  ils faisaient 42° et moins de 35° avant). Le petit hasard des cristaux a changé une fois (les gravats du cratère tirent maintenant toujours le même
  nombre de tirages : plus de décalage la prochaine fois).
- **Pas refait** : le plan 2D (`plan/plan.html`) — dans ce coin, `build.py` l'emporte sur lui (arrêts, chemins, fin de la voie sacrée) ; l'escalier
  `b4`–`v`–`e` de l'essai des deux vues (sa bosse) ; tout le reste de la ville. **Attendre l'avis de Romain** sur ce trajet avant de toucher au reste.
- **À lui demander** : le grand mur de 19 m vu du marché (vert foncé dans les blocs, des jardins en espalier à la peinture) ; les rampes de 2,4 m
  sans garde-corps ; des arrêts en plus sur les paliers du milieu (la rampe 2 fait 25 m d'un seul clic) ; la colonnade sud du marché enlevée.

## Le temple d'Elyra = le temple des combats (10 décembre, 17 h 20, demandé par Romain)
- Romain : « le temple d'Elyra doit avoir la même forme que celle où on fait le combat », « il faut que tu modélises ça aussi en 3D ».
- Le modèle : son image des combats, `jeu/maquettes/combat-barde/images/temple.jpg` (large) et
  `jeu/maquettes/essai-3d/origine/salle-barde/temple-romain/debout-9x16.jpg` (debout, la plus lisible).
- Dans `build.py` (« Cour d'Elyra = le parvis des combats ») : la façade haute à **quatre colonnes en deux paires** (chapiteaux dorés), le **fronton**
  au médaillon d'or, la **porte de cristal en arche** au cadre doré, **une statue** dans chaque paire, le socle à balustrade, **l'escalier de 14 marches**
  entre deux limons, quatre braseros, les massifs à cristaux violets et **les deux cyprès**, la petite balustrade du pied ; à l'ouest (à droite sur
  l'image) **le pavillon aux trois arches**, à l'est **le petit édicule à quatre colonnes** ; deux tourelles fines à toit sombre ; deux ailes basses
  derrière ; sur le parvis **les deux grands pylônes à lanterne** ; deux piliers de la voûte derrière (les « troncs » de l'image).
  Le temple est 13 % plus grand que sur l'image (façade 9,2 m, 12 m de haut avec le socle). `essais-peinture/temple-combat-et-maquette.jpg` : les deux côte à côte.
- **Ce qui ne colle pas encore** : le parvis de la maquette fait 20 m × 11 m (celui du combat : environ 24 m × 20 m) ; les palais à arcades et à dômes
  des deux côtés du parvis sont encore les maisons ordinaires du plan ; **le dessin du temple dans `plan/plan.html` n'est pas refait** (seul son volume l'est).
- **Une seule entrée** : le chemin qui sortait du temple par le côté est (vers « Derrière le temple est ») est enlevé du plan (63 chemins) ;
  « Dans le temple » ne se rejoint que par la porte de cristal ; « Derrière le temple est » devient un cul-de-sac.
- **La colline du temple** (Romain : « même si c'est des roches, ils ont creusé dans la roche pour faire des mini-jardins, tout est rempli ») :
  des jardinières accrochées en rangs décalés sur tous les murs du parvis et des terrasses (`wall_garden`), des jardinières dans les vrais murs
  ailleurs, et tout ce qui monte est vert foncé (voir le code des couleurs).

## Le haut de la colline agrandi pour ressembler à l'image des combats (10 décembre, 17 h 51 → 18 h 20)
- **Pourquoi** (Romain) : « quand on joue dans la phase 2, on voit bien le décor, et là, côté gauche et côté droit, il y a pas la place de mettre tous les
  bâtiments qu'il y a normalement » ; « on va pas refaire toute la phase 2, donc je pense que ce serait bien » (agrandir). Puis, sur la première version :
  le temple « est plus en hauteur, il faudrait l'étirer vers le haut » ; « il y a un temple qui est à 45 degrés » ; « sur le côté gauche il y a un escalier,
  sur le côté droit il y a un escalier » ; « tu m'as mis une tour devant, alors qu'il n'y a pas de tour » ; « il y a des petites jardinières ».
- **Ce qui est construit** (`build.py`, de « Cour d'Elyra = le parvis des combats » jusqu'aux « murs de la colline du temple ») :
  le **parvis** 24 m × 15 m (x 285–405, y 507–601), ses deux pylônes à lanterne, ses jardinières (cristaux, buissons taillés, petits arbres, cyprès,
  grands pots) ; le **temple plus haut** (socle à 3 m, 17 marches, colonnes de 7,4 m : le faîte à 14,7 m au-dessus du parvis) ; **deux terrasses de côté**
  à +2,8 m : à l'est (à gauche sur l'image) le grand escalier qui monte vers la gauche, le pavillon à colonnes **tourné à 45°**, la rotonde à dôme, le
  bâtiment à arcades du fond, le mémorial (déplacé là) ; à l'ouest (à droite) l'escalier le long du mur, le pavillon tourné à 45°, la rotonde à deux
  étages, le bassin et **la cascade du temple** qui tombe vers le canal ; derrière le pavillon aux trois arches, le palais à arcades.
  Tous les murs portent des rangs de jardinières (le grand mur nord fait de 2 à 16 m).
- **Dans le plan** (`plan.html`) : les zones réservées et le dessin suivent ; arrêts déplacés : `s1` (terrasse ouest), `s4` (terrasse est), `s3` (rive du
  canal), `s2` (devient le pied de la cascade, relié à `s3`), `s5` (sous les murs, au sud-est), `m4` ; le lien `s3`–`y1` est enlevé (trop raide) : 61 chemins.
- **La « tour » que Romain a vue** : une maison ordinaire poussée à cheval sur le mur de la terrasse (elle montait de 5 m à 30 m). `build.py` enlève
  maintenant les maisons qui touchent les murs du temple (`TEMPLE_REC`).
- **Le hasard des maisons ne se redistribue plus** : dans `plan.html`, le type d'un terrain (maison, jardin, verger…) ne dépend plus que de sa place.
  Avant, changer un coin du plan changeait maisons et jardins partout. (Ce changement a redistribué les types une dernière fois.)
- **Ce qui ne colle pas encore à l'image** : le parvis fait 15 m de profondeur (environ 20 sur l'image) : plus au nord la colline tombe trop vite ;
  l'escalier de gauche est plus au fond que sur l'image (devant, il y a le cratère) ; l'escalier de droite longe le mur au lieu de partir en biais
  (la terrasse ouest n'a que 7 m de large, le canal est juste dessous) ; le damier du sol n'est pas dans la maquette (ce sera de la peinture).
- **La cour à l'intérieur du temple** (idée de Romain, pas tranchée) : pas construite ; il a voulu voir d'abord ce que donne le temple dehors.

## Ce qui n'est pas fait
- L'avis de Romain sur la version corrigée du haut de la colline (envoyée le 10 décembre à 18 h 20).
- **Avant de peindre pour de bon : ne plus toucher au plan**, ou alors seulement par endroits (chaque changement déplace des maisons autour).
- Un essai de peinture sur la nouvelle vue (`essais-peinture/essai4-belvedere-vers-le-temple-blocs.png` est prête ; seulement s'il le demande).
- Du belvédère, les grands bâtiments des deux côtés prennent les deux tiers de l'image et le temple est loin (105 m) : à voir avec Romain
  (baisser trois ou quatre bâtiments, ou un point de vue plus haut).
- L'essai de **deux vues voisines** (la même maison a-t-elle la même tête ?), puis une vue à 360°.
- La **version éteinte** de la ville (intacte, propre, mais sombre) ; la version éclairée d'abord.
- Les 44 vues à 360° à refaire ; les intérieurs (temple, observatoire, hangar…) : seulement des boîtes.
