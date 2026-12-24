# Village 3D : les règles du dedans et du dehors (Romain, 23 et 24 décembre 2026)

**Iris est l'exemple à suivre pour toutes les maisons** (Romain, 16 h 40 : « c'est un exemple typique à faire sur absolument toutes les maisons »). Go donné pour les faire toutes.

## LA RÈGLE QUI PASSE AVANT TOUTES LES AUTRES (Romain, à la voix, dans la nuit du 23 au 24 décembre)
**Rester rustique, rester dans l'époque (un village du Moyen Âge).** « Il y a de la couleur partout, on a perdu le côté rustique, tout est un peu kitsch, et presque moderne. » « Je veux que ça soit tout aussi encombré », mais « reste raisonnable, pars pas dans des trucs de folie qui nous sortent du temps ».
- **Le test** : si un villageois ne peut pas le fabriquer lui-même ou l'acheter à Fortuné, ça n'entre pas dans la maison.
- **Les couleurs étaient rares et chères.** Pas de « papier peint » (frises répétées partout), pas de murs aux couleurs vives, pas de rose dans une écurie. La palette : **chaux blanche, torchis beige paille, ocre jaune, ocre rouge (terre ferreuse), un entre-deux, terre argile, gris de chaux et de suie, bois brut ou noirci par la fumée, murs en pierre apparente**. La **brique** : seulement les fours et les cheminées (forge, boulangerie, potière).
- **Les vraies couleurs** sont réservées à **Iris** (ses plantes) et à **Mélusine** (ses teintures). La **mosaïque de la potière** est « très jolie » : on la garde.
- **Ce qui est interdit** : plastique, ballons, affiches, quilles cirées, monocycle, chapiteau (la maison du cirque : « ce truc de clown ») ; jeu d'échecs, damier au sol (« qui pouvait se payer ça ? ») ; hamac et filets de décoration (« un peu loin ») ; tableaux encadrés, pendules, longue-vue, guirlandes de lampions, jouets modernes.
- **Une écurie est une écurie**, pas une maison où vivent des chevaux : bois brut, paille, stalles.
- **L'église** : modeste, plein de petites choses d'époque (bancs grossiers, bénitier, cierges, saint de bois usé, ex-voto), rien de riche.
- **Remplacé partout au petit matin du 24** : paquets en carton → ballots de toile, caissettes, paquets de cuir ; éviers blancs émaillés → pierre ou bois ; tapis bariolés → laine brute avec une seule teinture ; pots en verre à étiquette → grès et couvercle de toile ; dessins peints en couleur → gravés, au fer ou au charbon (`fusain`, chez Odette) ; tableau vert de l'école → planche noircie et craie ; sonnette, tampons et grille de laiton de la poste → clochette, sceaux, barreaux de bois ; signes peints des bancs de l'église → taillés dans le bois.
- Ce qui était fait au début (Iris, forge, taverne, mairie, Sage, crypte, Mélusine) était **« OK »** : c'est le ton à retrouver.

## Le dehors (Romain, même nuit) : FAIT dans la nuit du 24 décembre, avis de Romain pas encore connu
Ce qu'il a demandé :
- **On garde l'agencement du village** (« il est bien »). La maquette était « bonne », mais les maisons se ressemblaient trop.
- **Chaque bâtiment unique** : forme et couleur des volets, construction, matériaux. **Pierres de tailles inégales, bois un peu de travers et arrondi**, « comme à l'intérieur ».
- **Reconnaître chaque maison rien qu'en se promenant**, sans artifice de peinture : devantures, panneaux, enseignes en forme d'objet. La mairie doit être « claire et nette », l'herboriste aussi.
- **Plein d'objets logiques autour des maisons** : foin, pelles, tonneaux…

Ce qui a été fait :
- `facades.py` : **une recette par maison** (sa pierre, son torchis, ses poutres et leur dessin, la forme et la teinte de ses volets, sa porte, son toit, sa cheminée). Changer une maison = changer sa ligne dans `STY`.
- `devantures.py` : l'enseigne sculptée de chacun, les auvents, les étals, les lucarnes, le perron de la mairie. Les murs, portes et fenêtres n'ont pas bougé : le dedans tombe toujours juste.
- `autour.py` : ce qui est posé dehors, maison par maison (environ 400 objets, chacun à part et nommé « Dehors … »).
- La place : les ballons de couleur et les toiles vives sont partis ; des cordes de chanvre avec de vraies lanternes, des étals de toile écrue ou de planches.

| Maison | À quoi on la reconnaît du dehors |
|---|---|
| Mairie | grosses pierres blanches, perron couvert, **blason (une lanterne sur un pont), le mot MAIRIE taillé dans la poutre**, clocheton et cloche, planche d'annonces, bancs de pierre |
| Iris | longue treille où sèchent les bouquets, **bouquet géant**, mortier, plantes grimpantes, iris plantés sur le faîte du toit |
| Boulangerie | **grosse miche**, étal de pains sous un auvent de chaume, fagots, pelles à four, sacs |
| Taverne | **grande chope**, tonneaux, table dehors, porte sous un auvent, vigne |
| Forge | grande ouverture, **fer à cheval géant**, enclume, roues, charbon, barre pour attacher les chevaux |
| Mélusine | **grands ciseaux**, étoffes teintes pendues (la seule à avoir de vraies couleurs), linge |
| Potière | mosaïque autour de la porte, **grosse cruche**, pots, le four derrière |
| Boucherie | **cochon de bois**, jambons et saucisses sous l'auvent, cages à poules |
| Poste | **cor et lettre**, pigeonnier des pigeons voyageurs, poteau aux directions, boîte à lettres dans un tronc |
| Cirier | **chandelle géante**, chandelles qui sèchent, ruches |
| Écurie | portes à mi-hauteur, **tête de cheval**, auge, foin, fumier, porte à foin et poulie |
| École | cloche sur le toit et sa corde, **livre**, ardoise, cerceaux |
| Moulin | grande roue, **épi et meule**, sacs, vieille meule contre le mur |
| Tannerie | **botte**, peaux tendues, cuves, écorces |
| Ferme, grange | **tête de vache** ; fourche et fléau croisés ; foin, meules, charrettes |
| Église | grosses pierres, portail à trois arcs, petite rosace, toit de lauzes, vieille croix de pierre |
| Halle | derrière, **un large escalier de pierre descend vers la cour cachée** (avant, il y avait un vide d'un mètre et demi : on ne passait pas) |
| Odette | **chat de bois**, échelle à chats, vrais chats sur le banc et le toit |
| Tim | **hérisson de ramoneur**, grande échelle, volets dépareillés |
| Basile, Bastien, Silas | **chou**, courges et légumes ; **roues** partout ; **petit pont**, pierres taillées |
| Le voisin | **cadran solaire**, coq sur le toit, banc pour surveiller |
| Le Barde | **luth**, petite scène et bancs sur le côté |
| Le Sage, l'Alchimiste, le Pisteur | **lune** et tour ; chapeau de travers et cheminée tordue ; rondins, bois de cerf, peaux, canoë |
| m1 à m6 | **pantin** ; **poisson**, filets et barque ; **champignon** ; **quilles** ; **luge** et skis ; **lanterne** |

## Les règles
1. **Chaque pièce a son univers et sa déco à elle**, faite par celui qui y vit, avec ce qu'il a sous la main. Au sol, aux murs et au plafond.
   - **Le caractère décide** (Romain, 16 h 40) : certains sont désordonnés, avec des affaires partout ; d'autres rangent bien (Iris) ; d'autres n'ont aucun goût et n'ont que du rustique sans décoration. **Mais dans tous les cas, la pièce est bien remplie** (16 h 41).
   - Pour chacun, trouver son caractère, ses occupations et **une passion secondaire** (16 h 51).
2. **Objet unique** : jamais deux fois le même meuble ni le même objet, ni dans la pièce, ni d'une pièce à l'autre (tables, chaises, lanternes, balais, tapis…). « Tu récupères jamais une pièce qui vient d'ailleurs. »
3. **Bordel rangé** : pièces pleines du sol au plafond, tout à sa place, le sol libre pour marcher.
4. **Rien n'est droit** : poutres tordues, planches irrégulières, tout paraît taillé à la main. **Les ouvertures et l'encadrement des portes aussi** (l'entrée de la forge était « très droite, très propre, très nette »).
5. **Des plinthes dans toutes les pièces du village**, pour lier le sol et le mur (« j'aime pas trop quand les éléments ils sont posés »).
6. **Aucune collision**, y compris les cadres et ce qui est accroché aux murs.
7. **Un coin ménage** : un seau, des balais tous différents, des chiffons ; et par endroits une petite réserve de bocaux en verre vides.
8. Des tapis, des peaux de bête, des pans de mur différents (chaux, torchis, terre, pierre, planches) pour que les maisons ne se ressemblent pas ; **pas du jaune partout** (16 h 49). Depuis la nuit du 24 : plus de dessins peints aux murs, sauf chez Iris et Mélusine.
9. Rendu 3D dessin animé, comme les images avec les quatre héros.
10. **Une boutique est une vraie boutique** (Romain, 20 h 55 : « c'est censé être un magasin, on dirait juste un atelier de production ») : le comptoir face à la porte, les marchandises devant et derrière lui, l'atelier au fond.
11. **Le milieu de la pièce est meublé aussi**, pas seulement les murs (« la pièce est vide »). **« Je veux beaucoup de détails et plein d'objets partout, décorations partout »** (21 h 43). `vie.py` s'en charge : `milieu` (le centre), `bords` (le pied des murs), `comble` et `bouche` (les trous des murs).
12. ~~Des murs aux couleurs franches~~ : **annulé** par Romain dans la nuit du 24 décembre (voir la règle du haut). Reste vrai : des lampes chaudes contre le jour froid des fenêtres, jamais une pièce tout orange.
13. **Pas de bleu pour la boulangerie** (Romain, 21 h 37) : farine, chocolat, rouge brique.
14. **Ne plus lui demander, enchaîner** (20 h 09 : « arrête de me demander, choisis un caractère pour chacun, une passion ») ; mais **lui montrer les images à chaque maison**, pour qu'il dise si ça ne va pas.

## Ce qui est fait (scripts sur GitHub, `jeu/village-3d/`)
- **Iris** : la boutique et l'atelier (neuf postes de travail, murs brique et vert sauge, jardin peint, poutres colorées avec ses pigments, comptoir à bouquets) ; à l'étage, **sa chambre** : lit à colonnes, établi de peintre, table des couronnes de fleurs (sa deuxième passion, déjà dans l'enquête 3), coffre à tissus, balançoire, gradins de fleurs, plancher peint au pochoir. Romain : « on commence à être bon pour Iris ».
- **La forge** : entrée refaite à la main (troncs tordus, linteau qui ploie, pierres inégales) ; outils partout, arbre de bois et de fer au pignon (demandé par Romain), frise de fers et de flammes, peaux de bête, balais, plinthe de pierre.
- **La taverne de Margot** : refaite à 17 h (la première déco était « pas terrible »). Ocre rouge, terre de Sienne et terre verte ; lambris bas ; **une peau d'ours géante sous la longue table et la tête d'ours empaillée dans son cadre au-dessus de la cheminée** (demandées par Romain) ; vrai houblon sur les poutres, enseigne sculptée.
- **L'étage de la taverne, chez Margot** : son caractère (trouvé par Claude, d'après le jeu : elle connaît le tic de chaque menteur, donc elle observe les visages) ; sa passion : **dessiner la tête de tout le village sur un grand tableau** (idée de Romain, 16 h 51 ; les 16 villageois du jeu et un chat, d'après `persos.js`). Un joyeux bazar : lit clos, théâtre de marionnettes des villageois, petit bar, chopes de voyageurs, malle des fêtes, bain et linge qui sèche.
- **La mairie** : tapis rouge droit, grand bureau sur une estrade, portrait doré, ancêtres maires (tous le même nez), bannières des métiers, archives étiquetées, table du conseil, **maquette du village d'après le vrai plan** (`plan.js`). À l'étage (idée de Claude ; Romain, 18 h 22 : « ok, c'est pas mal, tu peux continuer ») : il dîne seul à une table de dix, et sa passion secrète, ce sont **les oiseaux** (Grosbec) : volière, cages, et des nichoirs en forme de maisons du village.
- **Le Sage** : en bas, la salle où il apprend à lire aux enfants (tableau noir, pupitres, carte de la vallée peinte) ; sous les toits, son bureau au ciel étoilé, relié à l'escalier de sa tour. Idées de Claude (classe, pierres à runes) : **avis de Romain pas encore connu**.

- **La crypte** (d'après son image, `references/crypte.jpg`) : grosses pierres rondes, voûtes à nervures, niche à la croix et ses bougies qui coulent, banc de pierre et lanterne carrée, rigole, double arc et trois marches, signes gravés, soupiraux et lumière de lune, grille rouillée à grosse serrure. **C'est le domaine d'Anselme**, le vieux sonneur (idées de Claude, avis de Romain pas encore connu) : il y range ses cordes, ses vieux battants et la cloche fêlée de son père ; **sa passion : il fait pousser des champignons dans le noir**. À côté, le tombeau du premier sonneur et son chat de pierre ; au fond, la source, une statue en capuche qui verse sa cruche. Rien n'y parle d'Elyra.
- **Mélusine** (d'après son image, `references/couture.jpg`) : en bas, l'atelier (grande table de coupe et veste rouge, cheminée de plâtre et ses fers, armoire verte, métier à tisser, casier aux laines, table à broder, écheveaux tordus pendus aux poutres). Elle peint ses murs comme elle brode, **au point de croix** (garance, bleu de guède). D'après le jeu : la caisse des banderoles de la fête, le panier d'écharpes pour tout le village, et, **derrière le rideau sous l'escalier, les étoffes bon marché de Fortuné qui déteignent en rose** (elle jure qu'elle tisse tout elle-même). À l'étage (idée de Claude, avis de Romain pas encore connu) : **sa passion, les costumes de la fête**, sous un chapiteau de toile rayée : un dragon qui tourne au plafond, un lit de théâtre, des masques, un costume d'ours, la grosse caisse, et **quatre tenues pour quatre héros** (vert, violet, bleu, rouge), clin d'œil aux tenues qu'elle leur donne dans l'enquête 3.

## Toutes les autres maisons (faites le soir du 23 décembre, **ramenées au rustique dans la nuit du 24**)
**Comment** : `rustique.py`. Toute couleur d'une maison marquée « terre » passe par `couleur()`, qui la ramène à ce qu'un villageois pouvait avoir ; `MURS` donne la recette des murs de chaque maison (pierre, torchis, chaux, planches). `objets3.py` et `objets4.py` : les objets d'époque.
Caractères et passions choisis par Claude, avec l'accord de Romain (20 h 09). Les images lui ont été envoyées une par une ; ce qu'il en a dit est noté.

| Maison | Qui | Sa passion, et ce qu'on y voit |
|---|---|---|
| Boulangerie | Gaspard | Des animaux en pâte à pain. Boutique devant, fournil derrière. **Repeinte sans bleu à la demande de Romain.** |
| Chez Odette | Odette, ancienne chercheuse | **Tout un monde de chats** (Romain : 7 chats), village des chats, pont de corde ; derrière le paravent, son coin de chercheuse et ses mystères (Romain). |
| Chez Tim | le petit ramoneur | Les cerfs-volants et les trésors trouvés sur les toits. |
| Poste | Victor | Les pays lointains : une grande carte sur peau, des baluchons, les pigeons voyageurs. (Plus de timbres ni d'horloge.) |
| École | Prune Virgule | Le théâtre de marionnettes. |
| Bougies et lanternes | Ambroise | Un village en cire. |
| Boucherie | Barnabé | Les oiseaux : il leur a bâti un château. |
| Poterie | Céleste | La mosaïque (Romain : « très joli », gardée), banc-tortue ; les pots sont en terre, miel, vert et brun. |
| Tannerie | Roch, cordonnier | Les masques de cuir. |
| Le Barde | | Il répare les vieux instruments ; lit en forme de luth. |
| Basile | jardinier | Les récoltes : courges, tresses d'ail, épis, graines. |
| Bastien | charretier | Les roues. |
| Silas | garde champêtre | Les maquettes de ponts ; tout au carré. |
| Le voisin | Anatole | Il compte les heures : horloge à eau, sabliers, chandelles à crans, bâtons taillés, un coq. (Plus de pendules.) |
| **L'Alchimiste** | | **Salle spéciale (Romain, 21 h 41)** : agrandie (la tour fait 12,4 × 11,8 m), avec Mimi ; meubles du jeu (`catalogue_labo.py`, mêmes noms que `atelier.js`), chacun un objet à part, place et angle notés dans `sortie/alchimiste-meubles.json`. **L'interface pour les poser et les changer vient plus tard.** |
| Le Pisteur | | Les moulages d'empreintes ; rondins, canoë au plafond. |
| m1 | une famille de bateleurs | Trois pantins de bois, un drap de lin, un tambour, des échasses. (Le cirque a été supprimé.) |
| m2 | le capitaine Barbotin | La pêche : barque, nasses d'osier, filet plié, poissons secs. |
| m3 | la mère Girolle | Les champignons (c'est elle qui fournit Anselme). |
| m4 | les frères Pion, jumeaux | Les jeux de cailloux : jeu du moulin gravé dans la table, osselets, quilles taillées au couteau. (Plus d'échecs ni de damier.) |
| m5 | Nils du Grand Nord | Traîneaux, luges et skis. |
| m6 | Ferdinand Lampyre | Les lucioles et les papillons ; il vit la nuit. |
| Moulin | Farinel, et Léo l'apprenti | Les épouvantails : il les habille et les invite à sa table pour ne pas manger seul. Les meules, la grande roue dentée dans sa fosse. En haut, le grain et les petits moulins à vent de bois de Léo (**rien ne trahit Léo**). |
| Ferme | Perrine Grelot | Les cloches de vaches, accordées ; l'étable avec Marguerite, le veau, la chèvre et l'immeuble des poules. |
| Grange | les enfants du village | **Leur repaire secret** : cabane de draps de lin, balançoire, fort de foin, carte des secrets. |
| Écurie | Pommette, la jument de Bastien | **Une vraie écurie** : stalles, paille, râtelier, auge, harnais. (Plus de chapeaux ni de coiffeuse.) |
| Église | tout le village, et Anselme au clocher | Un banc par habitant, avec son signe sculpté ; voûte de planches, autel de pierre, saints de bois, ex-voto, bénitier, tronc ; aux murs, croix de rameaux, petits saints dans des abris de planches, bougeoirs, chapelets, planchettes gravées ; gerbes et herbes pendues aux poutres ; deux dalles usées dans l'allée. Anselme connaît toutes les cloches par leur prénom. |
| Halle | Fortuné et les marchands | Le marchandage : sept étals. |
| Scierie | Honoré Copeau | Les jouets en bois, à côté de la scie de long. |
| Réserve de bois | Fagotin, le charbonnier | Les écureuils : quelques nichoirs dans les rondins. |
| Citerne | (Céleste l'a décorée) | Les poissons en mosaïque, la grenouille-fontaine. |

## À savoir
- **Le village et les maisons sont maintenant dans des fichiers séparés** : `build.py` fait le dehors (« Brumeval village.blend ») et note la place exacte de chaque maison (`sortie/lieux.json`) ; `maisons.py` fait **un fichier par maison** (`sortie/maisons/`), déjà à sa place dans le village (à importer dans Unreal en 0, 0, 0), où **chaque meuble est un objet séparé**, avec son nom. `INT=1 python3 build.py` remet tout dans un seul fichier (très lourd).
- `atelier.py <maison>` construit une maison seule et la regarde ; le même outil dit ce qui se gêne.
- Une maison pèse de 250 000 à 1,4 million de triangles (les plus lourdes : taverne, Iris, ferme, mairie, moulin, boulangerie) : c'est voulu pour l'instant (« construire d'abord, optimiser ensuite »), mais il faudra l'alléger pour une tablette.
- `ou_passe.py <maison>` dit où un héros de 66 cm de large est bloqué. `traverse.py` mesure les objets qui se traversent. Il reste de petits contacts de 1 à 4 cm (meubles contre les pierres du mur, tablettes encastrées), rien au-delà.
- Rien n'a été essayé dans Unreal.
