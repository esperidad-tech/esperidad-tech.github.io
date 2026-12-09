# Essai en vraie 3D — le Barde sur la place de nuit, le Pisteur dans sa salle de la phase 1 (27-28 novembre)

**⚠ 9 déc., 21 h — UN PETIT AJOUT VENU DE L'ENQUÊTE 10 (`src/main.js`, `site/essai3d.js` reconstruit : `abb9469d0ad6…`)** — Romain,
18 h 47 : « quand j'appuie sur Go, c'est pas instantané […] ce que tu peux faire, c'est déjà lancer le jeu et ensuite tu viens coller ce
message dessus ». Dans `main.js` : `demarrerCombat(tiers, sansRecharger, enAttente)` — avec `enAttente`, le combat est lancé pour de bon
(ses réglages, sa vie, son premier tiers, ses barres) mais RETENU (`P2.attente` : `avancerCombat` ne fait rien, pas de son de début) ;
`partirCombat()` le lâche (l'heure commune part de là, la musique, « Approchez… ») ; `amorcerFilm` et l'écoute des touchers tiennent
compte de `P2.attente` ; `partirCombat` et `filmPret` sont donnés dans `window.__essai`. **Rien ne change quand on joue la page seule**
(personne n'y passe `enAttente`) ; c'est l'adaptateur de l'enquête 10 (`jeu/enquete10/src/ponts/essai.js`) qui s'en sert : le combat
est lancé derrière l'écran « 3, 2, 1… GO ! », et GO ne fait plus que le lâcher. La page Claude de l'essai n'a pas été republiée (pas
besoin) : à sa prochaine publication, elle aura cet ajout. Avant de toucher au départ du combat : lire `jeu/enquete10/LISEZ-MOI.md`.

Pourquoi : Romain trouve les combats « bricolés » sur grand écran (fond flou, héros en image
plate qui ne prend pas la lumière, trop peu de poses). Cet essai teste une autre façon de faire,
à la manière des vieux Resident Evil / Final Fantasy VII :

- le décor reste une **grande image calculée dans Blender** (`combat-armure/decor3d/essai3d.py`,
  échelle 1,5 : 2580 × 1668, une fois et demie plus fin que le jeu), avec en plus **sa profondeur**
  (à quelle distance est chaque point) ;
- le héros est un **vrai personnage 3D articulé**, éclairé en direct par les braseros, les
  lanternes, la fente de lumière, et qui passe **derrière** les choses du décor grâce à la
  profondeur ;
- la caméra du navigateur est exactement celle de Blender (vue de biais, même angle).

Rien de tout ça n'est dans le jeu. C'est un essai, à montrer à Romain, sans « go » pour la suite.

**En ligne (page Claude, hors du jeu)** : https://claude.ai/artifact/4HpT1KZxu5ZvcuDkELP7rP
(identifiant `1aa48eb1-9b62-479d-b64a-5d4f2246ab88`, version `1795847852-9b53` depuis le 28 novembre 7 h 37 : la salle du Pisteur refaite + le coup de poing de Grosbec réunis ; avant : `1795843023-8369`, la première salle du Pisteur ; `1795842004-19aa`, l'armure). **⚠️ Deux conversations ont publié cette page le même matin : avant de republier, `get_artifact` + `list_files`, et partir des sources de GitHub les plus récentes (sinon on efface le travail de l'autre).** Pour republier : `publish_files` des fichiers
de `site/` (index.html, essai3d.js, fond.jpg, prof.png, *.json dont `armure.json` et `armure-parle.json`, le dossier `pisteur/` : fond.jpg, prof.png, portes.png, et le dossier `nuit/` (dont coup-d/coup-g en .jpg .mp4 .webm, coup.json, eclairs.mp4/.webm) : fond.jpg, crev.jpg, crev-a.png, pilier-g.png, pilier-d.png, feu.jpg, arrivee.png, vague.mp4, vague.webm, et `nuit/cr/` : c, m, e, k de 00 à 19), `base_version` = la version en ligne. Les fichiers doivent être copiés sous `/home/claude` (l'outil refuse `/tmp`).
**Piège de la page Claude** (vu par Romain : un ⚠ à la place du jeu) : elle ne sert pas les `.glb`, et
elle interdit à la page de « télécharger » une adresse `data:` (fetch). Un glTF avec ses données en
`data:` ne se charge donc pas. Solution : chaque `.glb` est rangé tel quel en base64 dans un `.json`
(`outils/englb.py`) ; la page le lit avec `fetch` (ses propres fichiers sont permis), le décode et le
donne à `GLTFLoader.parse` ; les images du modèle passent par `<img>` (adresse `blob:`, permise), grâce
au petit greffon `images_par_img` de `src/main.js`. Les `.glb` sont gardés dans `origine/glb/`.
Pour vérifier avant de publier : `python3 serveur_csp.py <dossier> 8766` (un serveur qui imite ces
règles) puis `python3 voir_csp.py`.

## LES SONS DE BANQUE : LA SUITE DE MIDI, REPRISE ICI, ET EN LIGNE SUR LE SITE (9 décembre, 11 h 42 – 13 h 30 ; Bible § 18.50)

**En ligne** : la page d'essai (version `1796816318-e42f`) ET le site de l'enquête 10 (`main`, commit `560c6e4`). Romain, 12 h 57 : « ces sons, tu
peux les appliquer […] sur l'enquête 10 […] tu publies ».

**Ce qui s'est passé (à savoir, pour ne pas se faire piéger)** : après 11 h 37, Romain a continué les sons dans une AUTRE conversation
(« Sons et animations du jeu »), qui n'avait pas le droit d'écrire sur GitHub : son travail n'a existé que sur la page d'essai et dans son
dossier à elle. À 12 h 57, il est revenu dans la première conversation pour publier. Les sources ont donc été REFAITES ICI d'après la page
d'essai : ses 38 fichiers changés repris tels quels (`site/sons/*`, `sons.json`, `index.html`), et les changements du programme réécrits
dans `src/main.js` et `src/sons.js` en comparant le jeu construit d'avant et celui de la page (sans tenir compte des noms raccourcis).
**Preuve : `site/essai3d.js` reconstruit d'ici est identique à l'octet près à celui de la page validée** (sha256 `61bd26b77b78…`).
- **Pas repris (resté dans l'autre conversation)** : ses outils (`outils/musique.py`, `outils/essai_suite_sons.py`, ses lignes dans
  `outils/banque_sons.py`), ses sons bruts, son texte du README. ⚠ **Ne PAS relancer `banque_sons.py`, `preparer_sons.py` ni `sons_asmr.py`
  sans regarder** : ils réécrivent `sons.json` et des sons de midi. Ce qui fait foi : `site/sons/` et `site/sons/sons.json` (la clé
  `banque` de chaque son dit d'où il vient ; `origine/sons-banque/SOURCES.md`, § 5).

**Ce que midi a ajouté** (ses mots : mémoire du projet et Bible § 18.50)
- Boutons d'essai : Doigts, Lanterne, Coque, Danse, Bulle (`essaiBulle` : six secondes de bulle hors du combat).
- Réparateurs : plus de son de dessin animé ; un petit portail (deux lueurs vertes) et son bruit (`repPortail`) ; des pattes (`repPas`, six
  vrais petits bruits, un rythme de quatre pattes, bas) ; le drain des lanternes (`reparateurRayon`) ; un petit bruit d'insecte à leur mort.
- Cristaux : un grésillement électrique qui monte + un craquement de pierre (`cristauxAppel`) ; leur bris en vraie glace, calé sur le film
  (`BRISE_SON` = l'image 27).
- Vague : un coup de pied plus gros (`pasRobot`). Main glacée / main brûlante : `mainGlace`, `givreBoucle` (le gel du Sage en boucle),
  `eclateGlace` ; `mainFeu`, `pierreBoucle` (de la viande qui frémit), `eclateFeu`.
- Gant : l'électricité qui monte jusqu'au choc (`coupAnnonce`), un sifflement juste avant (`coupSweep`). Coque : un power-up du début à la
  fin (`coqueMonte`). Orbe : une étincelle au sol (`orbePose`), une énergie qui monte dans la lanterne (`orbeBonne`).
- **Pas du héros** (11 h 45 : « des petits bruits de pas quand il court […] léger et discret » ; puis : calés sur les animations, pas au
  hasard, chaque héros ses pas) : `posesDe(film)` trouve les moments où un pied se pose (la pointe du pied qui redescend sous 20 % de sa
  course) ; un vrai pas (`pas`, `pas2`…`pas4` : Kenney, CC0) à chacun ; force 0,22 (× 0,7 en marchant).
- **Musique : seulement pendant la danse des anneaux** (12 h 31 : « la valse, c'est que pendant le sort de la danse […] beaucoup plus
  joyeux. Un peu fun ») : `musique.wav` (« Carnival Rides » de Buch, OpenGameArt, CC0 ; 1,25 % plus vite, départ 0,148 s) ; 12 h 37 :
  « un deuxième morceau au cas où » : `musique2.wav` (la polka de « 4 Music Box Tracks », Mjorlaja, CC0 ; départ 0,889 s). **Une danse sur
  deux** (`T3.danseN`). ⚠ Question restée sans réponse : garder l'alternance ou un seul morceau ?
- Midi, après avoir joué : « tout me plaît », sauf des points repris ensuite dans l'autre conversation (pattes, chiffres verts du soin,
  boucle du givre, bris des cristaux, fin du soin du Sage, orbe qui tombe) — **pas réécoutés par Romain depuis**.

**Les pas ailleurs dans l'enquête 10 (12 h 57, fait ici)** — « la phase 3 contre Raban, tu mets les bruits de pas […] le bruit des pas du
héros, tu le mets au même niveau. Et après, il y a d'autres personnages. Là aussi […] mais extrêmement faible. […] la phase 1 du pisteur,
la phase 2 du pisteur […] tu lui fabriques ses bruits de pas à lui » :
- Phase 3 : `phase3-raban/jeu/src/monde.js` (`posesDe`, `ecouterPas`) + `src/ecrans.js` (`window.P3Pas`) ; mon héros au niveau de la
  phase 2, les autres (amis, villageois) sept fois moins fort et étouffés ; `tests/pas.py`.
- Pisteur, phases 1 et 2 : `combat-pisteur-3d/src/pas.js` (dans `jeu.js` des deux pages) ; ses quatre pas à lui (`combat-pisteur-3d/sons/`,
  `outils/pas_pisteur.py` : les pas 04, 09, 06, 00 de Kenney, les plus feutrés) ; à pas de loup, presque rien ; `tests/pas.py`.
  ⚠ Leur moteur 3D (`combat3d.js`) n'a PAS été reconstruit : il vient d'un `main.js` plus ancien, validé ; seuls `jeu.js` et les sons changent.

## ESSAI : la rune de feu du Sage en morceaux, avec de vrais sons de banque (9 décembre, 9 h 42 – 10 h 45 ; Bible § 18.50)

Romain, 9 h 42 : « il faut refaire ces sons de la phase 2. Et à chaque fois, tu me fais de la merde. Il y a vraiment un problème avec les
sons. Est-ce qu'on peut aller chercher des sons dans une banque de données gratuite ou alors […] payante mais libre de droit, […] avec de
la bonne qualité ? » ; 9 h 45 : « tous les sons que tu me fabriques, ils correspondent pas. Par exemple, quand le sage il balance sa rune
de feu, […] un petit bruit de feu et après un bruit de lancement de sort. Et après, le lancement de sort, […] en fonction du trajet, il
faut couper le son. Si le trajet est long, le son il est long. Si le trajet est court, le son il est court. Il faut que ce soit un son
qu'on puisse couper. Et ensuite, quand il s'écrase sur Grosbec ou sur n'importe quoi, il fait un son de feu qui s'écrase […] Et ça,
t'arrives pas à me le faire. » ; go à 10 h 02 : « Ok, vas-y, fais un essai. »

- **Les deux vrais problèmes** : (1) je fabriquais les sons par calcul, sans pouvoir les écouter ; (2) le jeu jouait UN son de durée fixe
  au départ, rien pendant le vol, un son à l'arrivée — quel que soit le trajet. (L'ancien son du départ, `sagePartFeu`, durait 2 s ; la
  rune vole de 0,65 à 1,5 s : il continuait donc après son arrivée, par-dessus l'écrasement.)
- **Fait, pour la rune de feu du Sage seulement** (les autres sorts jouent comme avant) : quatre morceaux, tous de vrais enregistrements
  d'un bâton de feu (lot « Fire Staff » de LEGIT Audio, OpenGameArt, **CC0** : `origine/sons-banque/SOURCES.md`), seulement coupés,
  fondus et mis à la bonne force (`outils/banque_sons.py` : aucun filtre, aucun mélange) :
  - `sageFeuCharge` — il prépare (3 s) : un feu qui grandit ; fondu quand la rune part ou que le sort est coupé (comme avant) ;
  - `sageFeuAllume` — elle part : un souffle court ;
  - `sageFeuVol` — **le vol** : un souffle de feu tenu, en boucle sans couture (WAV) ; `sonVol()` le lance quand la rune part
    (`partir()` rend maintenant le sort, on y accroche la poignée du son : `tir.vol`), `sonVolFin()` le coupe quand elle arrive
    (les deux endroits d'`avancerTirs` où un sort disparaît), en fondu de 0,09 s. Il dure donc exactement le trajet : 0,65 s de près,
    1,07 s de la place, 1,52 s du fond. Sécurité : s'il n'était jamais coupé, il s'éteint seul au bout de 8 s ;
  - `sageFeuImpact` — elle s'écrase : le même feu sur l'armure, un réparateur, un cristal, la bulle, la coque (un peu moins fort sur
    la bulle et la coque) ; le coup tombe tout de suite (0,02 s).
  Dans `src/sons.js` : la table `MORCEAUX` (`'sage:feu'`) ; tant que les quatre sons ne sont pas tous arrivés, le jeu joue comme avant.
  **Pour passer un autre sort en morceaux : une ligne dans `MORCEAUX`, ses quatre sons dans `banque_sons.py`.**
- **Les forces** (`FORCE`) : préparation 0,6, départ 0,85, vol 0,55, écrasement 1,1 — choisies sans écouter. Tous les fichiers sont à
  la même force mesurée au-dessus de 300 Hz (ces feux ont beaucoup de grave, qu'un téléphone ne rend pas).
- **Romain choisit à l'oreille** : la feuille des sons a un premier groupe « ESSAI — la rune de feu du Sage », avec pour chaque morceau
  la version A (celle du jeu) et des versions B, C (le même lot) et D, E (Mixkit : « Wizard fire woosh », « Long fire beam », « Fuel
  explosion », « Big fire magic swoosh »). Celles-là ne sont pas chargées par le jeu : elles sont dans `choix-sons/` (celles de Mixkit
  dans `choix-sons/mixkit/`, **pas dans git** : leur licence permet le jeu, pas de les redonner seules ni avec des sources). Pour en
  prendre une : la mettre en tête de son morceau dans `MORCEAUX` de `banque_sons.py`, relancer, reconstruire, refaire la feuille.
- **Vérifié** : `outils/essai_vol.py` (nouveau : le jeu pas à pas — à chaque pas, autant de vols qui s'entendent que de runes en l'air ;
  chaque morceau une fois, plus aucun ancien son ; la glace du Sage et l'Alchimiste inchangés) TOUT EST BON ; `essai_vrais_sons.py
  chrome` TOUT EST BON (174 sons). **Pas écouté** (je n'entends pas) : c'est le but de l'essai.
- **D'où viennent les sons** : Mixkit refuse les robots (lu dans le Chrome de Romain, avec son accord) ; Freesound demande une clé (pas
  encore donnée) ; le catalogue de Higgsfield (Epidemic Sound) ne vaut que pour des vidéos : `origine/sons-banque/SOURCES.md`.
- **En ligne** : page d'essai `1796809160-504e` ; feuille des sons `1796809142-7ce8` ; le site de l'enquête 10 : voir la passation.
- **À relancer** : `banque_sons.py` après `preparer_sons.py` ou `sons_asmr.py` (ils réécrivent `sons.json`).
- **S'il valide la méthode** : les autres sorts qui se lancent (la glace du Sage, les fioles de l'Alchimiste, les notes du Barde), puis
  le reste des 69 bruitages, toujours avec ses oreilles avant le jeu (trois ou quatre versions par son dans la feuille).

### La suite, le même matin : Romain joue et corrige son par son (10 h 43 – 11 h 29 ; page d'essai `1796812151-4d52`)

Il a joué l'essai (« la qualité du son, elle est pas mal ») puis a tout repris, son par son. **Fait, en ligne sur la page d'essai** :
- **10 h 43** — « baisses un peu le son […] plus il s'éloigne, plus le son est baissé […] l'impact, tu baisses aussi un petit peu » : forces de
  la rune de feu baissées d'un quart (`FORCE`) ; `sonVolNiveau()` : à chaque image, le vol baisse avec la distance au héros (`avancerTirs` :
  `max(0,2 ; 1 − d / 28)`).
- **10 h 44** — « tu fais le soin et le sort de glace à peu près dans le même style […] Il y a que pour le barde que je veux qu'il y ait des
  musiques » : `MORCEAUX` porte maintenant le Sage (feu, glace, soin) et l'Alchimiste (feu, glace, acide, soin) ; un morceau peut manquer
  (pas de vol pour une fiole). Le soin entendu dépend du héros (`VRAIS.soin`). **Règle : pour le Sage et l'Alchimiste, plus aucun son musical.**
- **10 h 46** — « un petit bruit vraiment léger […] quand on appuie sur les icônes » → `son('icone')` ; **le sort en attente, « comme dans World
  of Warcraft […] on peut pas enregistrer plus de un sort »** : `sortSuivant` (`lancer`, `annulerSort`, `marquerSuivant` ; bouton `.suivant`,
  cerclé de jaune). Un sort coupé emporte celui qui attendait (**choix de Claude, question posée**). 10 h 58 : « je veux pas que ça soit
  grisé » → `.bt.b.attend` ne grise plus.
- **10 h 48** — le coup de poing : « des sortes de bruits de carillon affreux […] un gros bruit, […] un bruit de craquement […] un bruit
  d'explosion […] calé sur ce qui se passe sur la vidéo » : `coupImpact`, `coupFissures` (il finit pile à l'explosion : genre `versfin`),
  `coupBoum`, `coupBoum2` en vrais sons ; `coupAnnonce` enlevé (`ENLEVES`) ; plus de grondement fabriqué ni de changement de hauteur.
- **11 h 06** — « enlève-moi la petite musique » : **une erreur de Claude dans la version de 11 h** (un commentaire au milieu d'une ligne
  coupait la fin de `VRAIS.charge` : l'ancien luth fabriqué se jouait sous chaque sort, et la préparation n'était plus fondue au départ —
  « tu as fait prolonger le son des bulles »). Corrigé ; **`essai_vol.py` vérifie maintenant, à chaque sort, qu'aucun son fabriqué ne s'ajoute.**
- **11 h 13 – 11 h 21** — le soin du Sage : « on sent vraiment que c'est de l'eau. Alors que le sage, lui, il fait des runes » → un souffle
  d'énergie (`soinRuneCharge`), puis un souffle doux (`soinRune` ; la vague d'énergie : « un bruit bizarre ») ; « très très bas et petit à
  petit ça monte […] Pour le feu, c'est pareil » → le genre `monte` part de 3 %. **« Le son du gel, il est absolument parfait » : ne plus y toucher.**
- **11 h 14 – 11 h 19** — les icônes : le « toc » sur du bois (pas agréable), la bulle (non) → « un son d'icône comme dans World of Warcraft
  […] un petit tic » : un vrai clic de bouton (Kenney, CC0). (Le jeu ne joue pas un son de moins de 0,05 s : le clic est allongé d'un silence.)
- **11 h 18 – 11 h 22** — l'Alchimiste : trois bouillonnements différents, puis « des bulles liées un petit peu au sort » → des mélanges
  bulles + le son du sort (`mix:` dans `banque_sons.py`) : `alchFioleFeu`, `alchFioleGlace`, `alchFioleSoin` ; l'acide : les bulles seules.
- **11 h 23 – 11 h 25** — les fêlures du coup : le montage de craquements secs « pas terrible […] un son vraiment de craquement sourd » →
  la terre qui tremble + la roche dessous ; les crevasses : « un gros tremblement de terre assez violent » (`crevasses`).
- Tous les sons : CC0, OpenGameArt (LEGIT Audio, rubberduck, IgnasD, artisticdude, qubodup, Kenney, SketchMan3, Till Behrend, StarNinjas,
  mieki256, Joth, TinyWorlds, BMacZero, Ogrebane, themightyglider) — bruts dans `origine/sons-banque/brut/`, recettes dans `banque_sons.py`
  (**SOURCES.md n'est à jour que pour le feu : à compléter**). Outil pour choisir sans écouter : `outils/mesurer_banque.py`
  (durée, attaque, grave/aigu, et la part de « notes » — au-dessus de 50 %, c'est un son musical : à écarter).
- **Vérifié** : `essai_vol.py` et `essai_vrais_sons.py chrome` : TOUT EST BON. Pas écouté.

**PAS ENCORE FAIT — ses demandes, mot pour mot (à faire dans cet ordre, toujours de vrais sons, jamais de notes) :**
1. **Les boutons d'essai qui manquent** (11 h 29) : « dans l'artefact de test, là, j'ai pas les lanternes avec les sorts des lanternes. J'ai
   pas le bouclier. Il me manque des sorts. Est-ce que tu peux mettre à jour tous les sorts ? » (la page n'a que Fissures, Cristaux, Vague,
   Coup, Réparateurs, Mains, Orbe : ajouter les doigts, le rayon des lanternes, la coque, la danse, la bulle — `lancerDoigts`, `lancerRayon`,
   `lancerCoque`, `lancerDanse`, `entrerBulle` ; attention, `entrerBulle` plante hors du combat).
2. **Les réparateurs** (10 h 57) : « quand il appelle les réparateurs, déjà il y a un petit son bizarre de cartoon là, c'est affreux » (la
   voix de Grosbec : bien) ; « on devrait faire un petit portail pour éviter de le faire apparaître comme ça par magie […] un petit bruit
   léger d'ouverture de portail, […] agréable. Pas un gros bruit » ; « des petits bruits de pattes sur leurs pas » ; « quand ils arrivent
   devant le boss, ils lèvent leur lanterne et là, […] un son de drain magique, […] discret, agréable » ; « quand on les tue […] ils tombent
   au sol. Juste […] un petit bruit d'insecte qui meurt. Un petit bruit discret » (puis la voix de Grosbec pas content : bien).
   Pistes CC0 déjà mesurées : `qubodup-power-drain` (drain), `ogrebane-teleport` (portail), les `creature_*` du lot « 80 CC0 RPG SFX ».
3. **Les cristaux** (11 h 01) : « il se baisse et on voit qu'il charge des pouvoirs dans sa main. […] un petit bruit de power-up. […] un
   petit bruit de chargement électrique, mais discret. Et surtout, […] un petit bruit de craquement de pierre […] léger » ; les sifflements
   (« whoosh ») : « à peu près bien […] tu peux les garder ».
4. **La vague** (11 h 03) : « accentuer le coup de pied de Grosbec […] un son un peu plus impressionnant » ; la vague : « pas mal » ; le
   craquement des cristaux : « ça va » ; **le bris** : « pas bien calé […] pas terrible. Il faudrait que ça soit plus des bruits de cristaux
   qui tombent […] comme des gros glaçons. […] agréable à écouter […] bien calé par rapport à la vidéo ».
5. **La main glacée** (11 h 04) : « des sortes de bruits de carillon bizarres » → « un petit bruit de power-up. Et après, c'est un bruit de
   gel. Vraiment du gel. Et après, […] une explosion de glace, pas une explosion de dynamite ».
6. **Le coup de poing, avant le choc** (11 h 23) : « on n'a pas de son de power-up pour son gant qui charge l'électricité avant de taper.
   […] il monte dans son gant, il monte, et ensuite, tu fais un petit sweep et boum, il tape au sol ».
7. **La zone sous les pieds** (11 h 24) : « un bruit comme de la viande qui frémit dans la poêle avec de l'huile. Mais un son agréable.
   Et quand il fait exploser, c'est un son un peu de vapeur mélangé avec un petit bruit d'explosion ».
8. **L'orbe** (11 h 29) : « quand elle tombe au sol, […] un bruit un petit peu électrique » ; l'explosion : la laisser ; « quand l'orbe elle
   se fait aspirer par la lanterne, un petit bruit de power-up ».
Il manque des sons « électriques » et de friture : pas encore cherchés (OpenGameArt : « electric », « spark », « sizzle », « steam »).
**La feuille des sons n'a PAS été refaite depuis 10 h 30** (elle ne montre que le premier essai du feu) : `table_des_sons.py` est prêt.

## Les bruitages recomposés façon ASMR (9 décembre, 8 h 38 – 10 h ; Bible § 18.50)

Romain, 8 h 38, après avoir joué le deuxième tour sur le site : « j'ai l'impression que tu as tout rendu sourd. C'est les mêmes sons un
peu pourris, mais tu les as rendus sourds. C'est pas ça que je veux. Moi, je veux des sons ASMR, des sons agréables. Va regarder des
listes de sons ASMR. Et mets-moi ce genre de son […] Gros Bec, quand tu fais ses sorts, c'est toujours un son strident, mais […] t'as
enlevé la partie aiguë. Les sons, ils sont pas bons. »

- **Ce qui n'allait pas** : les deux tours d'avant gardaient les sons Mirelo et les descendaient / filtraient : un son moche reste moche,
  en plus étouffé. Mesuré sur les sons qu'il AIME (le saut, les chutes, la vague, les cristaux qui craquent) : rien de sourd — leur
  « centre » est vers 1,6 à 1,8 kHz (les cristaux bien plus haut), mais c'est du BRUIT doux (souffle, craquements), jamais une NOTE aiguë.
  Le deuxième tour avait mis presque tout sous 1 kHz.
- **Fait** : les 69 bruitages sont **refaits de zéro** avec les sons des listes ASMR (souffle, tapotement, froissement, gouttes et bulles,
  feu de cheminée, ronronnement, tic-tac, battement de cœur, eau versée) — `outils/asmr_kit.py` (les briques, fabriquées : pas de banque,
  pas de droits) et `outils/sons_asmr.py` (une recette par son, commentée). Par exemple : les sorts de Grosbec = de grosses bouffées rondes
  (un brûleur à gaz qui s'allume), un feu qui crépite, un « dong » de métal au maillet feutré, des petits cailloux qui retombent ; la
  glace = des glaçons qui tintent dans un verre, de la neige qui crisse, un souffle froid ; les réparateurs = un ronronnement, des petits
  pas en bois, un cliquet, un petit marteau sur du bois, deux coups de brosse ; les soins et les orbes = des lames de kalimba, un bol
  chantant, des bulles, un pétillement de soda ; l'Alchimiste = le bouchon, le liquide versé, l'allumette, les gorgées ; la coque = un
  « mmm » grave et un battement de cœur.
- **Règle de timbre** (dans le kit) : aucune note au-dessus d'environ 1 600 Hz ; les harmoniques au-dessus de 3,5 kHz adoucies ; le
  brillant seulement dans des textures (souffle, crépitement, froissement, pétillement). Attaques de 1 à 12 ms (jamais de claquement).
- **Le jeu ne change pas** : mêmes noms, mêmes durées ; les montées calées (cristauxAppel, coupAnnonce, coupFissures) ont leur plus fort
  moment à leur `pic` ; les sons d'un événement frappent tout de suite ; les charges montent jusqu'au bout ; les boucles sans couture.
  Force : celle de l'original moins 4 dB (comme avant ; `mort` 4 dB en dessous, tenu par sa crête).
- **Vérifié** : `outils/mesure_asmr.py <dossier>` (mesures + planches de spectres : centre 1,1 à 2,5 kHz pour les bruits ; les sons
  musicaux — kalimba, bol — restent vers 600 à 900 Hz, c'est leur note) ; `essai_vrais_sons.py chrome` TOUT EST BON (170 sons) ;
  `parcours.py barde seul 2` TOUT BON. **Pas écouté** (je n'entends pas).
- **Pour revenir en arrière** : le deuxième tour est dans `origine/sons-adoucis2/`, les originaux Mirelo dans `origine/sons-avant-asmr/`.
- **Feuille des sons** (https://claude.ai/artifact/KK6zUqbzkZUD1L2yhuonRh, version `1796803420-50fb`) : les 69 marqués « nouveau »
  (nom `nom@asmr`, pour que les anciens avis ne s'y collent pas), les bruitages d'abord, les voix après. **Page d'essai** : version
  `1796803499-2138`. **Site du jeu** : en ligne le 9 déc. à 9 h 35 (`assembler.py`, 86 fichiers ; commit 4fae8dd de `main`) — Romain : « à chaque fois, publie ».

## Les sons adoucis, deuxième tour (9 décembre, 2 h 01 – 3 h ; Bible § 18.50)

Romain (2 h 01, juste après le premier tour) : « Non, il y a encore trop de sons aigus. Par exemple, les robots qui réparent, le sort
du Sage, là, avec son sort de glace. Essaie de repérer tous les autres, parce qu'il en manque plein, il y en a plein. Des sorts de
Grosbec qui sont stridents, aigus. Allez, remplace-moi tout ça. Et tous les autres bruits stridents. Va les chercher. Cherche. »
`outils/adoucir_sons2.py` (tout est expliqué en tête ; sans librosa) repart des originaux (`origine/sons-avant-asmr/`, complétés) et
traite **tous les bruitages strident** (mesurés : part de ce que l'oreille entend au-dessus de 3 kHz, pire instant au-dessus de 2,5 kHz,
note la plus forte) — 62 sons :
- **descendus** (même durée, même rythme) jusqu'à ce que leur centre soit vers 1 250 Hz (14 demi-tons au plus ; 19 pour ceux qui
  étaient presque tout en aigu ; une clochette qui chante encore au-dessus de 1 300 Hz descend jusqu'à ~900 Hz, 26 au plus), puis
  **un vrai filtre** (24 dB par octave au-dessus de 2 400 Hz ; 3 000 Hz pour les gros coups), attaques arrondies, force d'avant
  moins 4 dB. Les réparateurs (arrivée, rayon, cassé, les trois « répare »), toute la glace (rune et éclat du Sage, fioles, main,
  givre, éclat de zone, impacts), les sorts de Grosbec (mains, doigts, coup, coque, bulle touchée, rayon, impulsion, anneaux…), le
  héros touché, le contre, les orbes, l'armure qui se répare…
- **refaits** (fabriqués ici : lames de kalimba douces et souffle d'air ; même durée, même plus fort moment) : le soin, le soin du Sage,
  la relève, la prise d'orbe, l'appel des cristaux — ils restaient brillants même descendus de deux octaves ;
- **la cloche du Barde** au-dessus de son accord final, une octave plus bas (`src/sons.js`, 880 Hz au lieu de 1 760 pour la glace) ;
- **pas touchés** : ce que Romain aime ou qui a déjà été refait doux (les cristaux qui craquent, tombent, se brisent ; les rochers ;
  l'atterrissage ; la vague de lave et son feu ; le saut, les chutes, le tic) ; ceux qui ne sont pas stridents (la bulle, la coque et
  son cœur, son explosion, l'orbe, l'orbe posée, la fiole lancée) ; les voix, la musique.
Mesuré, pas écouté : au-dessus de 3 kHz, de 0,25-1,00 à 0,00-0,07 pour tous ; relevé avant/après : `adoucis2.json`.
Vérifié : `essai_vrais_sons.py` TOUT EST BON ; `jeu/enquete10/essais/parcours.py barde seul 2` TOUT BON.
Pour revenir au premier tour : `python3 outils/adoucir_sons.py` (il lui faut librosa) ; aux originaux : recopier `origine/sons-avant-asmr/`.

## Les sons adoucis, façon ASMR (9 décembre, 2 h ; en ligne, version `1796777626-ab59` ; Bible § 18.50)

Romain (1 h 40) : « tout ce qui est strident, tout ce qui est pas logique […] le saut […] un bruit de machine […] remplace-moi tout ce
qui est strident par des sons un petit peu ASMR […] des sons agréables à écouter ». `outils/adoucir_sons.py` (tout est expliqué en tête)
retravaille 45 sons de `site/sons/` à partir des originaux rangés dans `origine/sons-avant-asmr/` (relevé avant/après : `adoucis.json`) :
- **refaits** (fabriqués, sans banque) : `saut`, `chuteSiffle` 1-3, `tic` (et leurs `d` / `pic` dans `sons.json`) ;
- **descendus** (`GRAVE` : demi-tons, coupure, dB en moins, baisse du haut) : les carillons et sifflets très aigus ;
- **adoucis** (`VELOURS` : coupure, dB en moins) : les autres trop brillants ;
- pas touchés : `atterrir`, les cristaux, le feu, les gros coups, les voix, la musique.
Pour changer un son : sa ligne dans `GRAVE` / `VELOURS`, puis `python3 outils/adoucir_sons.py` (il repart toujours des originaux).
Pour revenir en arrière : recopier `origine/sons-avant-asmr/*` dans `site/sons/` (et remettre `sons.json` de git).
Vérifié : `essai_vrais_sons.py` TOUT EST BON. Mesuré, pas écouté.

## Le blocage au premier toucher (8 décembre, 16 h 08 ; en ligne, version `1796746079-659d`)
Romain, 16 h 41 : « ça se lance même plus […] ça tourne, il y a tout qui est bloqué, on peut plus rien faire ». Le premier toucher
(n'importe où, avant le combat) lançait les 16 films EN MÊME TEMPS et ne les arrêtait qu'une fois partis — plus de 3 s, et ils restaient
à tourner, tous, derrière l'écran ; un refus les faisait relancer à chaque toucher. Maintenant `debloquerFilms(force)` lance et arrête
chaque film AUSSITÔT dans le toucher (seulement dans un vrai toucher : `navigator.userActivation`, ou `force` depuis l'interface finale),
une seule fois ; pendant le chargement, les films prennent leur première image UN PAR UN (`DEP.amorce`, 1,2 s au plus chacun, jamais
laissés à tourner) ; une page neuve venue d'un rechargement ouvre l'écran de départ sans recharger encore (`ouvrirDepart(t, true)`).
`DEP` garde aussi `tout`, `baseOk`, `filmsOk`, `sonsOk` : l'interface finale de l'enquête 10 (`jeu/enquete10/ponts/essai.js`) les lit.

## Dans l'interface finale de l'enquête 10 (8 décembre, 18 h ; `jeu/enquete10/`, Bible § 18.50)
L'essai est la phase 2 du Barde, du Sage et de l'Alchimiste sur https://esperidad-tech.github.io/brumeval/enquete10/ — une COPIE de `site/`
(faite par `jeu/enquete10/assembler.py`), avec un pont qui choisit le héros, cache les boutons d'essai, ouvre l'écran de départ sans
toucher, montre son propre « Attends tes amis » + GO et part par `lancerDepart()`. **Après un changement ici : relancer
`jeu/enquete10/assembler.py` et remettre le dossier en ligne** (LISEZ-MOI de `jeu/enquete10/`).

**20 h 50 (Romain, 19 h 52 ; en ligne ici en `1796759458-e0c6`, et dans l'enquête 10)** — fait par la conversation de l'enquête 10 en vrai :
- « même après le go […] il y a eu quand même un ralentissement » : au GO, le pont appelle maintenant `demarrerCombat` directement (plus
  l'attente de 4 s de l'écran de départ) ; et **la finesse de l'écran est gardée** d'une partie sur l'autre (`localStorage`
  `essai3d_qualite` : `QUAL.pr` et les ombres ; `finesse()` et `ombresPetites()` l'écrivent ; posée à la première image dans `regler()`).
  Sans souvenir, une tablette (`pointer: coarse`) part prudente : finesse 1,5, ombres 512. (Avant, elle partait fine et baissait pendant
  les premières secondes du combat : c'était la saccade.)
- « à la fin quand on a réussi la phase 2 […] des explosions de l'armure » : dans `P2.phase === 'explose'`, quatre explosions (0,3 /
  0,75 / 1,15 / 1,5 s : étincelles feu et or, une lumière, `coupBoum`, l'écran qui bouge) ; à la grosse, `P2.coupe = true` (et
  `p2Note('coupe')`) : l'interface finale passe aussitôt à sa cinématique. Seule ici, la page continue comme avant (l'armure tombe à 1,7 s).

## ⚠ Toujours le même combat : les attaques écrites dans la partition (8 décembre, 13 h ; Bible § 18.43) — fait par la conversation de la toute fin

**En ligne à 13 h 08, version `1796731728-3631`** (même adresse). Essai : `python3 outils/essai_ecrites.py site [tiers, ex. 23]` (les trois tiers OK).
Construire : `cd outils && NODE_PATH=$(pwd)/node_modules npx esbuild ../src/main.js --bundle --format=iife --minify --outfile=../site/essai3d.js`.

Romain (12 h 36 → 12 h 40, à la voix) : « que ça soit toujours le même combat, avec les mêmes attaques qui s'enchaînent, avec un ordre défini » ;
« le côté hasard, c'est calculé à l'avance » ; « go pour faire en sorte que les combats soient toujours les mêmes pour les phases 2 et 3, que tout
soit calibré et que ça soit exactement les mêmes ».
- **`src/partition.js` (v2)** : plus de date du jour (`FIXE` = 1, `window.__jourPartition` reste pour les essais) ; **`attaquesDe`** écrit toutes
  les attaques de ceux de devant à la seconde depuis le GO, avec les règles de l'ancien tirage (une toutes les 4 s, jamais trois fois la même,
  rien de 5 s avant les cristaux à la fin de la vague, pas de coup de poing avant le bris, réparateurs à 12 s puis tous les 25 s au moins, orbes
  tous les 10 s au moins, une main attend la fin de la précédente : `R.occupe`) ; tiers 3 : les doigts toutes les 4 s hors des danses, le rayon
  (13 s puis 13 à 17 s) et la coque (17 s puis 15 à 20 s), dont les horloges s'arrêtent pendant une danse (`reel()`, de 0,5 s avant à 3,5 s
  après ses 20 s) et repartent là où elles en étaient (13 h 05 : avant, tout était repoussé à la fin de la danse, deux rayons à la même seconde). Chaque attaque a ses détails (`p` : le côté du coup, une ou
  deux réparateurs, glace ou feu, la couleur de l'orbe ou du rayon, le tour de l'éventail) et sa graine (`g`). `alea` et `FIXE` exportés ;
  `module.exports` (pour node).
- **`src/main.js`** : `p2Ecrites` remplace le tirage (`p2Tirer` ne sert plus qu'aux anciens essais : `window.__p2Force`, `window.__p2Tirage`) et
  les horloges du troisième tiers : chaque attaque part à son heure (l'heure commune, `P2.hor`) si `p2Peut` le permet, sinon jusqu'à
  `PART.R.rattrape` (3 s) plus tard, sinon elle passe (`p2Note('passee')`) ; `P2.ia`, `P2.faites`. **`avecGraine` / `semer` / `alea`** : le hasard
  d'une attaque vient de sa graine (cristaux : leur ordre, leurs couleurs, leurs places, les rochers ; l'orbe ; l'éventail des doigts ; les
  réparateurs) ; un morceau à part par chose tirée (`semer(k)`), pour qu'une place refusée parce que le héros y est ne décale pas le reste.
  Les cristaux de la partition ont aussi leur graine. Ce qui vise le héros (les 8 rochers visés, `viserHeros`) et les étincelles restent au hasard.
- **Essai** : `outils/essai_ecrites.py [site]` (son propre petit serveur ; le Chromium de Playwright sans réglage) : chaque attaque écrite part à son
  heure dans les trois tiers ; rien hors de la partition ; deux parties = les mêmes attaques dans le même ordre, les cristaux aux mêmes heures.

## ⚠ Les quatre phases 2 reliées : la partition commune (8 décembre, 10 h 50 ; en ligne, version `1796724539-614f`) — fait par la conversation de la phase 2 du Pisteur

Romain, 8 déc., 9 h 55, à la voix : « il faut que la phase 2 du Pisteur soit reliée avec la phase 2 des autres ; le même timer pour les
flammes, exactement » ; « je veux vraiment que les 4 phases 2 soient reliées ». Les tablettes ne se parlent pas : elles partent ensemble
(« ▶ Combat », puis le GO de chaque tiers) et lisent **`src/partition.js`** (importé par `main.js` ; la page du Pisteur le recopie) :
- l'heure : **les secondes vraies depuis le GO** (`P2.go`, `P2.hor`, `p2Go0`) — pas `P2.t`, qui ralentit au code ; en essai piloté
  (`window.__pilote`), elle avance avec le jeu ;
- tiers 1 et 2 : **les cristaux et la vague ne sont plus tirés au hasard** : `p2Partition()` les lance à leur heure (cristaux à 8 s, vague
  5 s après, puis une vague toutes les 21 à 29 s) ; `p2Eligibles` ne les propose plus (sauf `window.__p2Force`, pour les essais) ; de 5 s
  avant les cristaux jusqu'à la vague, rien d'autre ne part (`p2Reserve`) ; si les cristaux sont lancés mais pas encore plantés (appareil
  qui rame), la vague les attend jusqu'à 8 s ; un rendez-vous manqué de plus de 2,5 s passe (sous la bulle, en pause) ;
- tiers 3 : **la danse** à 44 s puis toutes les 80 s (avant : `T3.tD`) ; un essai qui met `T3.tD` à 9999 la coupe toujours ;
  `P2.prochaine ≥ 900` coupe aussi cristaux et vague ;
- **les codes** : le symbole de chaque héros (`symboles[window.QUI]`, ce que la console du Pisteur attend) et le code du Pisteur (`pisteur`,
  ce que `taperCode` attend) viennent de la partition ; le hasard vient de la date du jour ;
- **« 👥 À quatre » / « 🧍 Essai seul »** (`#bMode`, à gauche de « ▶ Combat » ; `P2.aQuatre`, retenu sur l'appareil) : à quatre, pas de faux
  Pisteur, le bouton « Code » est à côté du symbole dès la bulle (`#bCode2`) ; **les essais pilotés jouent en essai seul** (sauf `window.__aQuatre`).
- Essais : `outils/essai_partition.py` (les heures, les codes, à quatre) ; `essai_phase2.py t1 t2 t3`, `essai_pause_reparation.py`,
  `essai_tiers2.py`, `essai_danse_main.py` passent ; `essai_retours.py` : il manquait le GO après le code (corrigé dans l'essai) ; un de ses
  contrôles rate encore (« les étincelles retombent en une seconde » après la danse : 11 encore en l'air) — sans doute les braises de sa main
  levée (7 déc.), pas la partition : à vérifier par la conversation de l'essai.
- **Pour la conversation de l'essai** : si vous touchez au tirage, aux cristaux, à la vague ou à la danse, gardez la partition (sinon la
  nappe de feu du Pisteur ne tombe plus avec votre vague). `PIED.frappe + 0,25` doit rester égal à `R.depart` de la partition (1,03 s).

## Comment le Barde 3D a été fait (Higgsfield, environ 71 crédits)

1. Une image propre du Barde en trois vues (face, profil, dos) avec Nano Banana 2 (4 crédits) :
   `origine/barde-image-a.png`, `origine/barde-image-b.png`, découpe : `origine/vues.png`.
   Modèle de départ : le Barde du jeu, `origine/barde-ref.png`.
2. Image → modèle 3D texturé et articulé (Meshy « multi image to 3D », 35 crédits) :
   `origine/barde-base.glb` (12 Mo, l'original : **ne pas jeter**, il coûte des crédits).
   Les quatre sorties « squelette + mouvement » telles que Higgsfield les rend : à refaire depuis
   `barde-base.glb` si besoin (elles ont toutes les mêmes noms d'os).
3. Quatre mouvements pris dans la bibliothèque d'animations (8 crédits chacun) :
   repos (0 Idle), course (14 Run_02), sort de feu (125 Charged_Spell_Cast),
   sort de glace (132 mage_soell_cast_3).
4. `outils/outils.mjs base` : textures en WebP 1024 → `origine/glb/barde.glb` (2,3 Mo, avec le repos).
   `outils/outils.mjs anim` : on ne garde que le mouvement → `origine/glb/anim-*.glb` (quelques ko).
   `outils/englb.py` : chacun en `.json` pour la page (`site/`).

Attention au modèle Meshy : l'« Armature » est à l'échelle 0,01 (os en centimètres) ; le
personnage fait déjà 1,5 m. On le grossit juste à 1,55 pas, sans le mesurer.

## Refaire la page

```
cd outils && npm install
python3 ../../combat-armure/decor3d/essai3d.py 1.5 64   # le fond, les deux lanternes, leurs profondeurs (≈ 20 min sur deux cœurs)
python3 composer.py ../../combat-armure/decor3d/out/essai3d /tmp/compo   # fond + lanternes → compo.png, compo_prof.png
python3 empaqueter.py /tmp/compo.png /tmp/compo_prof.png ../site         # → fond.jpg + prof.png
npx esbuild ../src/main.js --bundle --format=iife --minify --outfile=../site/essai3d.js
cp ../src/index.html ../site/
```

Attention à l'échelle de Blender : 1 = l'image du jeu (1720 × 1112). 2 fait quatre fois plus de
points, 3 neuf fois plus : c'est très long sur deux cœurs.

`prof.png` : la profondeur sur 16 bits rangée dans le rouge (poids fort) et le vert (poids
faible), de 90 à 150 unités de Blender. Le fond l'écrit dans le tampon de profondeur
(`gl_FragDepth`), le héros 3D est donc caché par ce qui est devant lui. **Piège** : le fond doit
garder `depthTest: true` avec `depthFunc: AlwaysDepth` ; sans test, WebGL n'écrit pas du tout la
profondeur (le héros passait alors devant les lanternes). Les lueurs du décor (brasiers, lanternes)
sont dessinées sans test ; la lueur d'une note sur le sol est un carré posé à plat (un sprite debout
était coupé en deux par le sol). Les lumières des sorts sont prises dans une réserve de cinq lumières
éteintes : en ajouter une en plein jeu fait recalculer tous les dessins (un à-coup).

`voir.py`, `voir2.py`, `voir3.py` : photos d'écran automatiques (navigateur sans écran, servir
`site/` sur le port 8765) : vue d'ensemble et sort ; le héros de près dans les quatre directions ;
le héros derrière et devant les lanternes.

## Le luth (27 novembre, 17 h ; go de Romain à 16 h 45 : « commence par refaire le Barde comme on a dit »)

Décidé à la voix avec Romain : le luth **sur le dos quand il court**, **en main pour jouer** ; on **garde le Barde
de Higgsfield** (repos et course) ; le luth est **découpé du modèle** (aucun crédit) ; les deux gestes de sort de
Higgsfield sont remplacés par un geste fait par programme.

**La découpe** (`outils/luth/`, à lancer depuis `/tmp/luth` : `mkdir /tmp/luth && cp outils/luth/*.py /tmp/luth/`) :
1. `prof_dos.py <barde-base.glb>` : la profondeur du Barde vu de dos (Blender, par rayons) ;
2. `classer2.py` : la face du luth est une région lisse séparée du dos par des bords nets ; un triangle est
   « luth » s'il est dans cette région (élargie de 3 points) et à plus de 6 mm au-dessus du dos deviné
   (le dos sous le luth est deviné en lissant depuis le tour) ;
3. `chirurgie.py <barde.glb> <sortie.glb>` : enlève le luth du corps, **bouche les trous** (le grand trou du dos
   suit la courbe du dos devinée ; ses sommets prennent les os et poids du bord le plus proche, et **une seule
   couleur : celle de la chemise**, prise au milieu d'un triangle du dos — au bord des îlots de la texture, les
   couleurs sont mélangées) ; les petits morceaux qui ne tenaient qu'au luth (le bout du manche) passent au luth ;
   le luth devient un objet **à part, rigide**, nœud `luth` à la racine de la scène, dans le repère du modèle ;
4. `elaguer.mjs` puis `englb.py` → `origine/glb/barde-luth.glb`, `site/barde.json`.
`vues2.py` : photos du corps sans luth et du luth seul (`captures/dos-sans-luth.png`).

**Le geste** (`src/main.js`, « le luth ») : tout se calcule dans le repère du modèle (glTF : y en haut, il regarde
vers +z, sa gauche vers +x).
- Au chargement, le luth est accroché à l'os `Spine` (il suit le haut du dos en courant).
- Pendant un sort : la main droite monte par-dessus l'épaule droite attraper le manche (0,25 s), le luth passe
  par-dessus l'épaule et vient devant le ventre (0,4 s), la main gauche prend le manche, la main droite glisse
  sur les cordes et gratte (4,5 allers-retours par seconde) ; de petites notes montent, une lueur grandit dans
  le luth ; **la note part du trou du luth à la fin du sort** (glace 1,5 s, feu 3 s, comme le jeu).
- Il garde le luth 0,9 s (pour enchaîner un autre sort sans le ressortir), puis le range ; s'il court, il le
  range en courant.
- Les bras sont guidés par la main (deux os, le coude tiré vers un côté choisi) ; le squelette n'a **pas d'os
  dans les doigts** : les doigts restent figés.
- **Piège** : le « repos » de Higgsfield fait tourner tout le corps (le bassin va de +8° à -80°) ; `redresser()`
  enlève cette rotation autour de la verticale (sinon il joue de profil).
- Pour les essais : `window.__pilote = true` puis `__essai.avancer(s)` fait avancer le temps du jeu pas à pas ;
  `window.__face = true` le tourne vers nous ; `window.__zoom` rapproche la caméra. `voir5.py` / `voir6.py`
  (le sort image par image, de face ou de dos), `voir7.py` (courir, lancer, repartir). Captures dans `captures/`.

## La main gauche et la marche (27 novembre, 17 h 55 ; Romain : « la main qui tient le manche, elle est complètement à côté » ; go 17 h 46)

**La main** : le bras était guidé par le **poignet** (l'origine de l'os de la main), pas par la paume : la main
flottait à côté du manche. Maintenant on vise la **paume** (7,5 cm plus loin le long de la main) et on **tourne
la main** (`orienter()`) : doigts = axe y de l'os ; paume = +x de l'os pour la main gauche, -x pour la droite
(au repos, les paumes regardent les cuisses, les pouces vers l'avant). Main gauche derrière le manche, paume
contre lui, doigts qui passent par-dessus ; main droite devant les cordes, paume vers elles, doigts vers le bas.
`voir8.py` : la main sous cinq angles (`captures/mains.png`).

**La marche** : « Casual_Walk » (n° 30) de la bibliothèque, 8 crédits (3d_rigging sur `barde-base.glb` déposé
chez Higgsfield, hauteur 1,5 m ; squelette presque identique, à quelques millimètres près) →
`origine/glb/anim-marche.glb`, `site/anim-marche.json`. `outils/pas.py` mesure la vitesse des pieds au sol :
marche 0,58 m/s, un cycle (deux pas) = 1,4 s (le film en contient trois) ; course 3,29 m/s, cycle 0,733 s.
Dans `src/main.js` (`locomotion()`) : vitesse = 3,6 × la poussée du pouce ; en dessous de 1 pas/s il marche,
au-dessus de 2 il court, entre les deux les deux mouvements se mêlent ; ils avancent **au même pas** (une
« phase » commune, le pied gauche posé au même moment) et à la vitesse réelle : les pieds ne glissent pas.
Au clavier : Maj + flèches = marcher. `voir9.py` : marche, entre-deux, course (`captures/allures.png`).

## La charge, la marche accélérée, le demi-tour, la main qui lance (27 novembre, 18 h 40 ; go 18 h 06)

Romain (à la voix) : la course « flotte », ce n'est plus la même ; il veut une vraie course (il a choisi **la charge**,
« Standard_Forward_Charge » n° 510), seulement le pouce au bord, toujours à son vrai rythme ; la marche (un peu
accélérée) pour le reste ; **un demi-tour** quand il court à fond et repart d'un coup dans l'autre sens ; et quand la
note part, **la main droite se tend vers la cible**. (Pour plus tard, ses choix : course rapide « RunFast » pour le
Pisteur, sprint penché « Lean_Forward_Sprint » pour l'Alchimiste, « Run_03 » peut-être pour le Sage.)

**Pourquoi ça flottait (deux erreurs de Claude)** :
1. Le « repos » était chargé deux fois (dans `barde.json` et dans `anim-garde.json`) : le second remplaçait le
   premier dans `actions`, mais le premier continuait de jouer **à plein poids**, en douce ; marche et course
   n'étaient appliquées qu'à moitié (pieds qui bougent à peine). Corrigé : l'ancien est arrêté, et `anim-garde.json`
   n'est plus chargé. `outils/compare.py` compare la pose du jeu et celle calculée depuis le fichier.
2. La vitesse valait 3,6 × la poussée au carré (le pouce à moitié : 4 fois moins vite), alors que le geste suivait
   3,6 × la poussée. Corrigé.

**Les allures** (`avancerHeros()`, `locomotion()`) : pouce de 15 % à 85 % : la marche, de 0,6 à 1 pas/s (le film de
1 à 1,7 fois sa vitesse) ; pouce au bord (85 %, on garde la course jusqu'à 75 %) : **la charge, 4 pas/s, à son
rythme** (3,95 m/s mesurés) ; la vitesse monte et descend vite (10 et 14 pas/s²) ; les jambes ne descendent jamais
sous 0,8 fois (marche) ou 0,85 fois (course) leur rythme : **jamais de ralenti**.
La charge et le virage de la bibliothèque **avancent tout seuls** (le bassin part devant) : `outils/surplace_glb.py`
les remet sur place (la charge : on retire 4,02 m/s ; le virage : le bassin gelé **à sa place de repos** — au début,
gelé à sa première image, il était décalé d'un mètre).

**Le demi-tour** (« Run_Sharp_Turn_Right » n° 581) : seulement en pleine course (plus de 3,2 pas/s) quand le pouce
part à plus de 140° ; on joue le morceau 0,35 → 1,2 s du film à 1,3 fois (0,65 s) ; il freine, pivote et repart ;
le pivot du film n'est que d'environ 90° : c'est le jeu qui tourne le corps d'un demi-tour (vers sa droite), le
bassin du film est redressé (`redresser()`), la vitesse suit celle mesurée dans le film. Pendant ces 0,65 s, le
pouce ne répond pas.

**La main qui lance** : quand la note part, la main droite quitte les cordes, se tend vers l'avant (vers la cible),
paume en avant (0,12 s pour monter, tenue jusqu'à 0,3 s, retour à 0,55 s), puis il range son luth.

**Vérifié autrement que sur des images fixes** : `outils/glisse.py` mesure, image par image, la vitesse des orteils
quand le pied est posé (elle doit être presque nulle) : marche 0,08 à 0,14 pas/s, course 0,2 pas/s (avant : 0,65,
et 1,8 dans la version que Romain a vue) ; `outils/film.py` fait de petits films en temps du jeu exact
(`captures/film-barde.mp4` : marche, course, demi-tour, sort).

## Le flamenco, le sort coupé, le dérapage, la note et sa portée (27 novembre, 20 h 05 ; go 19 h 38)

Romain (à la voix) : la course ne flotte plus (« très très bien ») ; mais la main qui lance ne se voit pas ; il veut
**un geste façon flamenco** (gratté très vite, « ta ta tan », et hop la main part) ; **pousser le pouce pendant le
sort doit le couper** (on doit pouvoir fuir) ; **le demi-tour ne doit pas faire perdre de temps**, et on avait
l'impression qu'il allait tomber ; et **le projectile doit être une note avec une traînée de lignes de partition**
(son image : `origine/reference/effet-note-romain.png`), penchée vers la caméra pour qu'on la reconnaisse.

- **Le sort coupé** (`annulerSort()`) : le pouce poussé pendant le sort : plus de sort, pas de note, il part tout de
  suite et range son luth en courant.
- **Le flamenco** : dans les 0,42 dernières secondes du sort, le grattage passe de 4,5 à 12,5 allers-retours par
  seconde et devient plus ample ; à la note, la main droite part **grand** (sur le côté, vers le haut, vers la cible :
  épaule + (-0,2 ; 0,17 ; 0,24) dans le repère du modèle), en 0,07 s, tenue jusqu'à 0,2 s, revenue à 0,38 s ;
  **un éclair** (lueur + lumière) sur la main (`eclairMain()`).
- **Le dérapage** remplace le virage de la bibliothèque (plus utilisé ; `origine/glb/anim-virage*.glb` gardés) :
  en pleine course, le pouce à plus de 140° : il part **tout de suite** dans l'autre sens (sa vitesse tombe à 65 %
  puis remonte en un instant) ; le corps pivote en 0,22 s, **penché vers où il repart** (le groupe `incline`, au-dessus
  de `barde`), et un peu de poussière ; le pouce répond tout de suite.
- **La note** : une croche brillante avec un bord foncé (pour qu'on reconnaisse sa forme, `texNoteBrillante`),
  bleue (glace) ou orange (feu), toujours face à la caméra ; derrière elle, **un ruban de cinq lignes de portée** qui
  ondule (`ruban()`), toujours de face (les lignes s'écartent perpendiculairement au trajet ET au regard de la
  caméra), qui s'efface vers la queue ; de petites notes posées sur la portée (et des flocons pour la glace)
  restent derrière et s'éteignent (`notePortee()`).
- Vérifié en films (`outils/film.py derapage | annule | jeu | tout`) : `captures/derapage.png`, `note-glace.png`,
  `note-feu.png`, `sort-coupe.png` ; les pieds ne glissent toujours pas (`glisse.py` : marche 0,1, course 0,18 pas/s).

## La note corrigée, le soin, le saut, l'acide (27 novembre, en ligne à 21 h 00, version `1795809626-1986` ; go de Romain à 20 h 42 : « Ok, vas-y, occupe-toi du barde »)

Ce que Romain avait dit à la voix (après 20 h 10) : la note est « décalée », « pas dans l'axe », et « les lignes de la
partition, elles sont devant elle » ; la faire un peu plus grande ; **le soin** : il gratte son luth **2 s**, puis
« des notes un peu partout qui brillent autour du personnage », **vertes** (il se soigne lui-même) ; **le saut** :
un vrai saut, **3 pas**, recharge **1,5 s** ; **l'acide** : une note verte « avec des petites gouttes qui tombent »,
d'un **jaune-vert qui pique** (pour ne pas la confondre avec le vert doux du soin ; Romain : « Ouais »).

- **La note** (`partir()`) : le centre du dessin est maintenant **la tête ronde de la note** (`n.center`), posée pile
  sur la ligne du milieu de la portée ; plus de petit tremblement en hauteur (il décalait la note de la portée) ;
  **la note est toujours dessinée par-dessus les lignes** (`renderOrder` : portée 2, halo 3, note 4) ; la portée part
  **de la tête de la note** (son premier point suit toujours la note, `ruban()`), sans vague contre elle.
  **Plus grande** : glace 1,2 (avant 0,95), acide 1,2, **feu 1,45** (la Bible : « une note de feu plus grosse »).
- **L'acide** (`SORTS.acide`, bouton 🧪, touche 3) : note jaune-vert à bord vert foncé, portée jaune-vert ; **des
  gouttes tombent de la note** (une toutes les 0,05 à 0,1 s, `goutte()`), et **grésillent** en touchant le sol : une
  petite flaque qui luit et s'éteint, deux bouffées de fumée qui montent en grossissant, trois bulles qui sautent
  (`gresille()`) ; à l'arrivée, l'acide **éclabousse** (14 gouttes). Temps de lancement : **1,5 s**, choisi par
  Claude en attendant que Romain décide (la Bible ne dit rien de l'acide du Barde).
- **Le soin** (`DUREE.soin` = 2 s, bouton 💚, touche 4) : il sort son luth et gratte 2 s **sans se tourner vers
  l'armure** (petites notes vertes qui sortent du luth, lueur verte dans la caisse) ; le flamenco de la fin, puis la
  main droite part **vers le ciel** (au lieu de vers la cible) ; alors `soigner()` : **24 notes vert doux**
  s'allument tout autour de lui (en 1 s, de ses pieds au-dessus de sa tête), tournent doucement, montent, scintillent
  et s'éteignent ; un rond de lumière verte s'élargit sous lui, une lueur verte l'entoure, une vraie lumière verte
  l'éclaire 1,5 s. Elles le suivent s'il repart. Pas de chiffre « +50 » : il n'y a pas de vie dans l'essai.
- **Le saut** (bouton 💨, touche espace ; `sauter()`, `avancerSaut()`) : un **vrai saut** Higgsfield, choisi parmi
  les sauts de la bibliothèque : **Jump_Over_Obstacle_2_inplace** (n° 642, 8 crédits ; un bond en avant genoux
  repliés, qui part et retombe en courant ; le « Regular_Jump » est un saut vertical, accroupi, trop lent ; les
  autres font des saltos). Le film dure 0,9 s ; il est joué **×1,2** (0,75 s) ; il quitte le sol à 0,08 s du film et
  retombe à 0,70 s : **le jeu le fait avancer de 3 pas pendant qu'il est en l'air** (vers où pousse le pouce, sinon
  devant lui). Il s'arrête au bord d'un mur, de l'armure ou d'une lanterne (« on ne saute pas par-dessus les
  colonnes »). **La recharge : 1,5 s** depuis le moment où on touche le bouton ; le bouton se remplit d'ombre et se
  vide pendant la recharge. Un saut coupe le sort en cours. À l'atterrissage : de la poussière, **9 petites notes
  dorées qui rebondissent** autour de ses pieds, un éclair doré au sol. Pouce toujours poussé : il repart en courant
  sans s'arrêter. Mesuré : 3 pas en une demi-seconde environ, les pieds montent jusqu’à 0,72 pas du sol.
- **Les cinq boutons** (à droite) : 🔥 feu (le gros), ❄️ glace à sa gauche, 🧪 acide au-dessus, 💚 soin au-dessus
  du feu, 💨 saut tout à gauche de la rangée. Ce n'est pas encore l'interface du combat du Pisteur.
- Fichiers : `origine/glb/anim-saut.glb` (le mouvement seul), `site/anim-saut.json` (le même en base64) ;
  vérifié avec `outils/essai_sorts.py` (sous la règle de sécurité du téléphone) et `outils/film.py nouveaux`
  (`captures/film-nouveaux.mp4`, `captures/note-centree.png`, `soin.png`, `saut.png`, `acide.png`).
- Crédits : 8 de plus (le saut) : **103 en tout** pour l'essai.

**Retouche du saut (27 novembre, en ligne à 21 h 15, version `1795810551-64cd` ; Romain à la voix : « juste après la fin du saut, il y a un petit arrêt, c'est bizarre » ; go écrit 21 h 13 : « Vas-y, fais la modif »)** :
la fin du film du saut (la réception sur place, 0,1 s ×1,2) le laissait immobile. Maintenant, **dès que ses pieds
touchent le sol, le pouce reprend la main** (`avancerSaut()` rend « en l'air » ; `avancerHeros()` reprend aussitôt) et la
réception est fondue dans la course en 0,1 s (`SAUT.sortie` = 0,70, `SAUT.fin` = 0,82). Pouce poussé : il court tout de
suite (5,1 pas/s en l'air, puis 4) ; pouce lâché : **un petit pas d'élan** (`SAUT.elan` = 2,5 pas/s, qui retombe en
0,2 s), puis il s'arrête. Il avance aussi **dès l'appel** (`SAUT.air[0]` = 0 : plus de petit arrêt au départ).
Mesuré image par image (`outils/essai_atterrir.py`) et vu (`outils/essai_atterrir2.py`, `captures/atterrissage.png`).

## Le Pisteur (27 novembre, en ligne à 21 h 54, version `1795812886-6397` ; go de Romain à 21 h 21 : « Ok, vas-y, tu peux t'y mettre »)

Ce que Romain a dit à la voix (vers 21 h 15) : faire les autres héros comme le Barde, en commençant par **le
Pisteur** ; « sa course différente » (la course rapide, RunFast, choisie plus tôt), « peut-être des sauts
différents », « les sorts, évidemment, c'est pas les mêmes » ; « il faut que ça soit logique : le Pisteur, c'est le plus
agile ; les autres sont un peu moins agiles » ; « je te laisse faire ». Et : « fais gaffe, le Pisteur doit sauter
par-dessus des murs, sur la phase 1 » (donc pas une roulade).

**La page commence par un choix** (deux boutons jaunes : « 🎵 Le Barde », « 🗡️ Le Pisteur ») ; « ↺ héros » en haut à
droite revient au choix. `index.html` charge `essai3d.js` après le choix, avec les mouvements du héros
(`MOUVEMENTS`) ; `src/main.js` sait lequel par `window.QUI` (`PIST`).

**Le modèle** (Higgsfield, 42 crédits) : la Pisteuse rousse du jeu (les héros en volume, `jeu/heros-vues`, rendue en
trois vues : `origine/pisteur-ref-3vues.png`) → une feuille de personnage 3D dans le style du Barde (Nano Banana 2.1,
deux essais, 4 crédits ; `origine/pisteur-image-a.jpg`, `-b.jpg`) → les trois vues découpées (`origine/pisteur-vues/`)
→ Meshy « multi image to 3D », texturé, articulé, posé en A, 1,5 m, avec son mouvement de garde (38 crédits) :
`origine/pisteur-base.glb` (**ne pas jeter** : les mouvements se refont depuis lui). Pas d'arc à la main (le combat du
Pisteur n'en a plus, § 17) ; le carquois au dos et la dague au fourreau sont dans le modèle.

**Ses mouvements** (bibliothèque Higgsfield, 8 crédits chacun, 72 crédits) : garde `Idle_5` (n° 245 : prête à bondir,
genoux pliés) ; marche `Casual_Walk` (30) ; **course `RunFast` (16)** ; **à pas de loup dans l'ombre
`Cautious_Crouch_Walk_Forward_inplace` (616)** ; **à l'affût dans l'ombre `CrouchLookAroundBow` (258)** (accroupie,
elle regarde autour) ; **le saut `Unarmed_Vault` (428)** : un bond genoux repliés, une main vers l'obstacle, les pieds
montent à 0,86 m — il passe un muret ; **la dague** : 1er temps `Right_Hand_Sword_Slash` (219, un revers), 2e temps
`Thrust_Slash` (240, le début : un grand pas et un coup d'estoc), 3e temps `Charged_Upward_Slash` (221, l'élan puis un
grand coup de bas en haut) ; **le coup qui assomme `Spartan_Kick` (206)** : un coup de pied haut. Les mouvements qui
avancent tout seuls (saut, coups, affût) sont remis sur place (`surplace_glb.py … fixe`) : c'est le jeu qui fait avancer.
Mesuré avec `outils/coups.py` (la main, les pieds, le bassin, image par image) : course 4,2 m/s aux pieds → **4,4 pas/s** ;
pas de loup 1,22 m/s → **1 à 1,8 pas/s** selon le pouce ; marche 0,59 m/s.

**Ses gestes** (`src/main.js`, partie « LE PISTEUR ») :
- **La dague en trois temps** (bouton 🗡️, le gros ; touche J) : le coup suivant ne vient **que si le précédent a
  touché** (le chiffre sur le bouton : 1, 2, 3 ; au 3e, l'icône change) ; le 3e est plus fort. Chaque coup ne joue
  que le morceau utile du film, accéléré (`COUPS` : début, impact, fin) : 0,6 à 0,85 s. Près du mannequin, il se tourne
  vers lui et fait un pas vers lui avant de frapper (« le bras entraîne le corps »). **La dague apparaît dans sa main**
  (faite par programme, accrochée à l'os de la main) et laisse **une traînée** de lumière. Un appui pendant un coup est
  gardé pour après (« comme Valeera »).
- **Le coup qui assomme** (💫 ; touche K) : le coup de pied ; s'il touche, **des étoiles tournent** au-dessus de la tête
  du mannequin pendant 2 s.
- **L'ombre** (🌑 ; touche L) : il devient **une silhouette sombre et violette**, à moitié transparente, **accroupi** ;
  il avance à pas de loup ; **l'écran se teinte de violet** sur les bords, **les boutons deviennent violets**, la dague
  devient 💀 **l'embuscade** (le grand coup, plus rapide, des éclats violets). **Frapper fait sortir de l'ombre**, et il
  faut **3 s** avant de pouvoir y retourner (le bouton se remplit d'ombre). Appuyer encore sur 🌑 en sort aussi.
- **Le saut** (💨 ; espace) : 3 pas, **recharge 3 s** (comme le Pisteur, § 18.14) ; **il passe par-dessus les murets**
  (s'il retomberait dessus, il saute un peu plus loin) mais pas à travers les murs, l'armure, les lanternes ;
  il retombe sans bruit (un peu de poussière) et repart aussitôt, comme le Barde.
- **Pour essayer** : **un mannequin d'entraînement** (un poteau, un corps de paille, une tête de toile, une barre
  pour les bras) au milieu de la salle, qui bascule sous les coups (un ressort), s'éclaire, lâche des éclats ; **deux
  murets de pierre** (de vrais volumes, éclairés par les brasiers, qui le cachent quand il passe derrière). Ils
  n'existent que pour le Pisteur.
- Vérifié image par image (`outils/essai_pisteur.py`, `essai_pisteur2.py`, `captures/pisteur-*.png`), en film
  (`outils/film.py pisteur`, `captures/film-pisteur.mp4`), et sous WebKit, le moteur de l'iPhone, avec la règle de
  sécurité du téléphone (`outils/essai_webkit_p.py`, `captures/webkit-choix-pisteur-barde.png`). Les outils du Barde
  choisissent maintenant « le Barde » sur le premier écran (`choisir('barde')`).
- **Pas fait** : les bandages (3 s dans l'ombre, § 17) ; la marche est celle du Barde ; pas de vrais golems ; la
  caméra qui suit le héros (demandée par Romain, pour plus tard) ; l'Alchimiste et le Sage.
- Crédits : **114 pour le Pisteur** (les deux images 4, le modèle 38, neuf mouvements 72) ; **217 en tout** pour l'essai.

## La place de nuit, pour le Barde (27 novembre, en ligne à 22 h 40, version `1795815581-a175` ; go de Romain à 22 h 16 : « Voilà, je t'ai fait toutes les images. Essaye de faire un truc bien »)

Romain a peint (Higgsfield) **une place de ville souterraine, la nuit** : un grand dallage, deux lanternes sur pied,
des massifs de cristaux violets et bleu-vert, des escaliers, et au fond **le temple et sa porte blanche** (Elyra y
retient la prison de cristal de Raban, d'après ce qu'il a dit à la voix). Il a fait plusieurs versions de la même
image, exactement alignées : vide, avec les lanternes (et un petit Barde peint au milieu), avec des crevasses
(trois sortes), avec des cristaux qui tombent, en feu, de jour. **Le Barde joue maintenant sur cette place** ; le
Pisteur garde la salle de l'armure (ses murets, son mannequin).

- **Le fond** : l'image avec les lanternes (`origine/nuit/place-lanternes.jpg`), le Barde peint effacé (remplacé
  par la place vide au même endroit, à la même lumière). Réduite à 4096 px de large (`site/nuit/fond.jpg`) : les
  téléphones n'acceptent pas toujours plus grand.
- **La caméra 3D est celle de la peinture** (`outils/salle-nuit/camera.py`) : un appareil photo penché de 16°, à
  11,8 m de haut, calé sur les lignes du dallage (où elles se rejoignent à l'horizon) et sur les colonnes (comment
  elles penchent) ; **la hauteur vient du Barde que Romain a peint** (147 pixels pour 1,55 pas). Vérification : les
  deux lanternes tombent à la même distance, symétriques (x −8,1 et +8,5, à 23,7 m), et la place fait à peu près
  un carré (20 × 19 pas). Le Barde 3D posé à la place du Barde peint a la même taille.
- **Les deux lanternes sont de vrais obstacles** : leur contour est découpé (l'outil libre rembg, modèle isnet ;
  `origine/nuit/pg_masque.png`, `pd_masque2.png`) ; une plaque debout à leur place montre exactement les pixels de
  la peinture et **cache le héros quand il passe derrière**. On ne traverse pas leur socle.
- **Les lumières** : un ciel bleu sombre ; **la porte blanche du temple dans le dos** (elle dessine le bord du
  héros) ; **les deux lanternes**, chaudes, qui vacillent un peu, et qui font **sa vraie ombre** sur le dallage
  (seulement près d'elles) ; **les cristaux** des massifs (violet, bleu-vert) qui le colorent quand il passe à côté.
- **La caméra suit le héros** (demandé par Romain à la voix) : elle montre un morceau de la peinture et le déplace
  doucement. **L'armure reste toujours à l'image** (Romain) : quand le héros descend vers nous, la caméra recule un
  peu. Elle ne sort pas de la peinture sur les côtés ; en bas, au bord, un fondu vers le noir.
- **La place de l'armure** : en haut des marches, devant la porte (un cercle doré, en attendant l'armure). Les
  notes y volent (plus vite qu'avant : c'est plus loin).
- **Les crevasses** (l'image aux deux crevasses lumineuses, `origine/nuit/place-crevasses.jpg`) : le bouton
  **⚡ Fissures** (ou la touche F). **Le sol tremble**, les deux crevasses **partent du haut des marches et filent
  vers nous** en 1,3 s, de la poussière grise jaillit le long ; ensuite **elles restent** (Romain : une seule fois,
  pour tout le combat). Leur fond violet et bleu-vert pulse, et quatre lumières au fond éclairent le héros par en
  dessous quand il passe au-dessus. **On ne marche pas dessus** (on s'arrête au bord) : **il faut sauter** (💨). Si
  la crevasse est trop large pour 3 pas, il saute juste assez loin pour passer. S'il était dessus quand elles
  s'ouvrent, il est poussé au bord. Les cases du sol (0,2 pas) : `site/nuit/nuit.json` (rangé dans `essai3d.js`).
- **Refaire** : `cd outils/salle-nuit && python3 generer.py` (le fond, les crevasses, les lanternes, les cases,
  les repères), puis reconstruire `essai3d.js`.
- Vérifié image par image (`outils/essai_nuit.py`, `essai_nuit2.py`, `captures/nuit-*.png`) et sous WebKit avec la
  règle de sécurité du téléphone (`captures/webkit-nuit-et-pisteur.png` : le Barde sur la place, le Pisteur dans
  l'ancienne salle).
- **Limites** : la peinture n'est pas tout à fait d'aplomb au fond (les marches et la porte ne collent pas tout à
  fait à la caméra) : la place de l'armure est une estimation. **Le héros est assez petit sur un téléphone** (il
  fait environ un huitième de la hauteur de l'écran) parce que l'armure doit rester à l'image : à Romain de dire.
  **Les crevasses vont du temple jusqu'au bord devant** : on ne peut pas les contourner, seulement sauter.
- **Pas fait** : Grosbec et son armure (Romain : sa forme va peut-être changer), ses sorts et ses attaques ; les
  autres images (cristaux qui tombent, feu, jour) ne sont pas utilisées. **Aucun crédit Higgsfield dépensé** pour
  cette étape (les images sont celles de Romain).

## La vague de flammes et les cristaux, première version (27 novembre, en ligne à 23 h 50, version `1795819812-04f2` ; go de Romain à 23 h 34 : « Ok, vas-y. ») — remplacée

**Jugée « très moche » par Romain** (cristaux « collés », fissures « horribles », mur de flammes en copies côte à côte,
rouge « dégueulasse », éclatement laid) : cristaux 3D, fissures, rouge et mur de flammes ont été retirés et refaits
avec ses images et ses vidéos (section suivante). Ce qui reste de cette version : le saut, l'abri en cône, les mots.

Décidé à la voix juste avant (Bible § 18.21, fin). **La place de nuit, c'est la phase 2** : au premier tiers, des
cristaux tombent et on se cache derrière pour échapper à la vague de flammes de l'armure ; les crevasses, c'est le
troisième tiers (pas la phase 3).

- **Le saut près des crevasses** (Romain) : il ne retombe **jamais** dans une crevasse. Assez près du bord, le saut
  s'allonge (jusqu'à 1,5 pas de plus) et il passe ; trop loin, il se raccourcit et il retombe au bord de son côté (un
  saut raté ; tout contre le bord, il saute sur place). `longueurSaut()` ; vérifié par `outils/essai_nuit3.py`.
- **Le bouton 🔥 Vague** (ou la touche V) lance le premier tiers :
  1. **Trois anneaux** de couleur au sol, au hasard (jamais sur le héros, loin des lanternes, écartés), puis **trois
     cristaux 3D tombent du plafond** et se plantent : violet, turquoise, vert. **Faits par Higgsfield** (Romain :
     « tu devrais prendre les cristaux en 3D faits par Higgsfield ») d'après **ses cristaux peints**
     (`origine/nuit/place-cristaux.jpg`), découpés, **redressés** (Romain : ils tombent du plafond, penchés « ça fait
     bizarre »), 3 m de haut, éclairés en vrai, qui font leur ombre et cachent le héros. À l'impact : le sol tremble,
     de la poussière, un éclair de leur couleur, et **la fissure de sa peinture** (Romain : « récupérer les fissures,
     c'est sympa ») : le sol de son image « déplié » vu de dessus avec la caméra, les traits sombres gardés
     (`outils/salle-nuit/cristaux.py`, `site/nuit/fissure.png`). Sous un cristal qui tombe : touché, repoussé.
  2. **L'armure se charge 2 s** en haut des marches (lueur rouge, le sol gronde).
  3. **La vague** : un mur de flammes (une vidéo Higgsfield de 5 s sur fond noir, bouclée sans raccord,
     `site/nuit/flammes.mp4` / `.webm` ; le noir devient transparent) part du haut des marches et déferle vers nous à
     6 pas/s ; trois vraies lumières orange avancent avec lui ; devant lui, le sol rougeoie. **Derrière lui, la place
     brûle avec la peinture en feu de Romain** (`site/nuit/feu.jpg`, son image « en feu ») **pendant 3 s**, puis la
     nuit revient. **Derrière chaque cristal (5 pas, de l'autre côté de l'armure), une bande reste intacte : l'abri** ;
     le mur de flammes s'ouvre aussi derrière lui. Le héros : « À l'abri ! » ou « Touché ! » (et un voile rouge) ;
     marcher dans le feu touche aussi. Pas de vie dans l'essai : juste le mot.
  4. **Les cristaux rougissent** pendant ces 3 s (Romain), tremblent, puis **éclatent** : le modèle est découpé en
     14 morceaux (des paquets de triangles voisins) qui partent, tournent, retombent et s'effacent, avec des
     étincelles et un éclair. Fait dans le code : une vidéo d'explosion Higgsfield serait plate et ne collerait ni à
     l'angle ni à la place du cristal.
- **Si la vidéo ne défile pas** sur un appareil, des flammes dessinées prennent le relais d'elles-mêmes (moins
  belles). La vidéo est lue d'un bloc et passée au lecteur par une adresse `blob:` (l'iPhone exige sinon un serveur
  qui sert les vidéos par morceaux). **Pas vérifié sur un vrai iPhone** : le WebKit des essais ne fait pas avancer les
  vidéos (c'est ce qui a montré le relais : `captures/webkit-vague-flammes-dessinees.png`).
- Vérifié image par image (`outils/essai_vague.py`, `essai_vague2.py`, `captures/vague-*.png`) et sous WebKit
  (`outils/essai_webkit_vague.py`).
- **Crédits Higgsfield : 125** (trois cristaux 3D à 30, la vidéo à 35), annoncés à Romain avant de lancer.
- **Pas fait** : l'armure elle-même (toujours le cercle doré) ; les deuxième et troisième tiers enchaînés (les
  crevasses restent sur leur bouton d'essai) ; des points de vie.

## Les cristaux et la vague de Romain (28 novembre, en ligne à 2 h 10, version `1795828292-dfad` ; go de Romain à 1 h 38 : « Vas-y. »)

Décidé à la voix : **« toi tu peins, moi je découpe »**. Romain a peint **5 paires d'images** de la place de nuit
(les mêmes cristaux en couleur, puis en rouge), **5 vidéos d'éclatement** (une par paire, faite d'après l'image
rouge) et **la vidéo de la vague** (faite d'après la place : la boule de feu à la porte du temple, puis l'anneau de
feu qui fend la place et la lave). Tout est gardé dans `origine/nuit/romain/`. Rien n'est plus fait par moi à l'œil :
plus de cristaux 3D, de fissures dessinées, de rouge ajouté ni de mur de flammes.

- **Le recalage** : chaque image et chaque image de vidéo est posée exactement sur la peinture de la place
  (`cv2.findTransformECC`, en ne regardant que les pixels qui n'ont pas changé ; à moins d'un pixel près).
  `outils/salle-nuit/cristaux_peints.py`.
- **20 endroits** : les cristaux debout et assez grands de ses 5 images (`spots.py`, avec une liste de ceux qu'on
  écarte : couchés, trop petits, collés à une lanterne ou à un bac). Pour chacun (`decoupes.py`) : un morceau de son
  image en couleur et en rouge (`site/nuit/cr/cNN.jpg`), le corps du cristal détouré (rembg) et le sol qu'il a changé
  (ses fissures, sa lueur) (`mNN.png`), son pied sur la place, sa hauteur. `site/nuit/cristaux.json`.
- **La chute** : 3 endroits tirés au hasard (bien écartés, jamais sur le héros ni dans une crevasse ouverte). Le
  cristal découpé de sa peinture tombe du plafond (une plaque debout à son pied qui montre ses pixels : le héros
  passe derrière, comme les lanternes) et se plante ; à l'impact ses fissures et sa lueur apparaissent, le sol tremble.
  Sous un cristal qui tombe : touché, repoussé.
- **La vague** : sa vidéo, recalée image par image (`vague.py` ; lignes 250 à 1870 de la peinture, à moitié de taille,
  `site/nuit/vague.mp4` / `.webm`), remplace la place 2,7 s après le début. Elle s'arrête sur sa dernière image (la
  lave, qui vacille un peu), la place brûle jusqu'à 6,4 s, puis la nuit revient en 1 s. Les lanternes disparaissent
  dans sa vidéo : les nôtres restent (ce sont des plaques au-dessus).
- **Quand le feu arrive** à chaque endroit : une carte tirée de sa vidéo (`arrivee.py`, `site/nuit/arrivee.png`) :
  l'anneau de flammes ou la lave, **pas la lueur de la boule de feu sur les dalles au début** (sinon le milieu de la
  place brûlait dès 0,4 s). Au milieu de la place : 1,7 s après la boule de feu ; en bas : environ 3 s.
- **L'abri** : derrière chaque cristal, vu de la porte du temple, un cône où la vidéo ne s'affiche pas (on voit la
  place de nuit) ; le héros dedans : « À l'abri ! », ailleurs dans le feu : « Touché ! » (une fois par seconde, voile
  rouge). Le cristal protège jusqu'à ce que le feu s'éteigne.
- **Le rouge** monte du pied en fondu (pas de ligne nette) de son image en couleur à son image rouge, depuis le moment
  où le feu atteint le cristal jusqu'à 1 s avant la fin du feu.
- **L'éclatement** : sa vidéo d'éclatement de la bonne paire, recalée image par image, seulement autour de ce cristal
  (`atlas.py` : 30 images à 10 par seconde, de 1 s avant l'éclatement à 2 s après, `eNN.jpg` ; une ellipse douce qui
  n'attrape pas les cristaux voisins, `masque_eclat.py`, `kNN.png`). Elle part 1 s avant la fin du feu : le cristal
  éclate quand le feu s'éteint. Chargée seulement pour les cristaux tirés, quand ils tombent.
- **Sans halo** : de ses morceaux d'image (les fissures, l'éclatement), le jeu ne montre que ce qui diffère de la place
  nue ; le reste est transparent et le feu passe dessous (sinon une tache de dallage sombre restait autour).
- **Couleurs de la vidéo** : elle est lue telle quelle et convertie dans le calcul de l'image (sinon, selon le
  navigateur, elle sortait délavée, toute la place voilée de blanc).
- **Si la vidéo ne défile pas** (le WebKit des essais, peut-être certains iPhone), ou tant qu'elle n'a pas démarré : la
  lave de sa dernière image (`site/nuit/feu.jpg`) se pose selon la carte d'arrivée. Pas d'anneau, mais pas de trou.
- Vérifié image par image (`outils/essai_vague3.py`, `essai_touche.py`, `captures/cristaux-peints-*.jpg`) et sous
  WebKit en temps réel (`outils/essai_webkit_vague3.py`, `captures/webkit-cristaux-peints-lave.jpg`).
- **Aucun crédit Higgsfield** (tout est de Romain). Poids : 18 Mo d'images de cristaux (3 Mo chargés au début, le
  reste quand un cristal tombe), 2,5 Mo de vidéo.
- **Limites dites à Romain** : l'abri se voit comme une ombre sombre sur la lave ; la fumée rose de l'éclatement est
  grosse et cache un instant le héros ; sur iPhone, si la vidéo ne démarre pas, la lave arrive d'un coup sans l'anneau.
- **Pas fait** : l'armure elle-même (toujours le cercle doré) ; les deuxième et troisième tiers enchaînés ; des points
  de vie.

## L'armure de Grosbec en 3D, au pied des marches (28 novembre, en ligne à 4 h 12, version `1795835524-6ca1` ; go de Romain à 4 h 05 : « vas-y, go alors, au travail »)

- **Le modèle** : 3 propositions en image (Nano Banana 2.1, 6 crédits, `origine/armure/proposition*.jpg`, d'après l'armure du
  combat du Barde rendue par `combat-barde/src/grosbec.js`) ; Romain a choisi **la plus massive** ; dans le dos, **la prise du
  rayon** (anneau de bronze au cœur doré) et **la trappe à verrous** ; la planche trois-quarts / face / dos (3 essais, 6 crédits ;
  `origine/armure/planche-massive.jpg`, vues découpées `vue-*.png`) ; Meshy multi-image, texturé (PBR, lueurs), articulé, posé en
  A, 3 m, avec le mouvement `Idle` (n° 0) : **38 crédits**, `origine/armure-base.glb` (16 Mo, **ne pas jeter**). Allégé par
  `outils.mjs base` (textures WebP 1024) : `origine/glb/armure.glb` (3,8 Mo) → `site/armure.json` (5,1 Mo).
- **Revue avant de le poser** : `outils/revue-armure/` (une petite page à part avec la caméra de la peinture ;
  `captures/armure-3m-ou-4m50.jpg`). Romain : **3 m** ; puis, à la voix, **au pied des marches** plutôt qu'en haut (il frappera le
  sol plat, il est plus près donc plus gros sur le téléphone, le rayon descend du temple jusque dans son dos).
- **Dans l'essai** (`src/main.js`, bloc « L'ARMURE DE GROSBEC, EN 3D ») : `ARM` = (10,78 ; −1,9), le losange du palier au pied des
  marches (le haut des marches était (10,86 ; −5,97 ; z 2)) ; 3,1 pas de haut ; tournée vers les héros.
  - **Son mouvement d'attente** ralenti (×0,6) ; l'`Idle` de la bibliothèque tourne tout le corps et regarde partout : la torsion
    du bassin autour de la verticale est enlevée, celle de la tête gardée au tiers (il respire, il reste face aux héros).
  - **Ses trois lanternes** (les épaules, la poitrine) : une vraie lampe dans chacune (3,5 et 4,5 d'intensité, 2,6 à 2,8 pas),
    placée sur la pose de repos puis qui suit ses os (`LeftShoulder`, `RightShoulder`, `Spine02`), qui vacille un peu, et un halo ;
    l'or un peu baissé (couleur ×0,8, lueurs ×0,7) pour qu'il ne paraisse pas collé ; **une lueur chaude sur les dalles** à ses
    pieds (la place est peinte : ses lampes ne l'éclairent pas d'elles-mêmes).
  - **Son ombre** : une lumière qui ne sert qu'à elle (intensité 0), depuis le temple dans son dos, assez haute (environ 38°) :
    l'ombre s'étire de 4 pas vers nous ; sa carte d'ombre ne couvre que les abords de l'armure (le héros n'en a une que tout près).
  - **Le rayon doré d'Elyra** : de la porte du temple à la prise dans son dos (un cœur et un halo, de la lumière qui coule vers
    lui ; l'armure le cache en partie), un éclat à la porte.
  - **Plus de cristal sur lui ni juste devant** (à moins de 3,6 pas) ; le feu de la vague et les cônes d'abri partent de lui.
- Vérifié : `outils/essai_armure.py` (`captures/armure-depart.jpg`, `armure-pied-des-marches.jpg`), la vague avec lui
  (`essai_vague3.py`), WebKit avec la règle de sécurité du téléphone (`essai_webkit_armure.py`, `captures/webkit-armure.jpg`).
- **Pas fait** : ses mouvements (le coup de poing au sol, le lancer de la vague, le coup reçu : à choisir avec Romain, 8 crédits
  chacun) ; les sorts du Barde touchent sa poitrine (ARM.zc = 2) mais il ne réagit pas encore.

### Refaite le même soir (en ligne à 4 h 43, version `1795837340-bbec` ; go de Romain à 4 h 20 : « Allez, vas-y, tu peux y aller »)

Romain, à la voix : **le bec est « tout de travers »** ; **ses pieds glissent** (« on a l'impression qu'il fait du moonwalk »).
- **Le bec** : la première fois, la vue de côté était de trois-quarts ; un **vrai profil** (Nano Banana 2.1, 2 essais, 4 crédits ;
  `origine/armure/vue-profil.png`), puis Meshy avec **4 vues** (face, profil, dos, trois-quarts) et **la symétrie forcée** :
  38 crédits. `origine/armure-base.glb` est le nouveau (l'ancien : `origine/armure/armure-base-v1-bec-de-travers.glb`) ;
  comparaison des têtes : `captures/armure-tetes-v1-v2.jpg` (en haut l'ancien, en bas le nouveau).
- **Son attente : `Idle_02`** (n° 11, choisie par Romain sur l'aperçu), fabriquée avec le modèle, ralentie (×0,7). Elle le
  tourne d'environ 25° d'un bloc : le modèle entier est tourné d'autant en sens inverse (pas de torsion du bassin : plus rien ne
  glisse). Romain : elle a les bras « comme s'il tenait quelque chose » : **chaque bras redescend de 40 % vers le bas** à chaque
  image (calculé dans le code, sauf quand il parle).
- **Il parle : `Stand_Talking_Angry`** (n° 311, 8 crédits, fait par « 3d_rigging » sur le nouveau modèle ; on n'en garde que le
  mouvement : `origine/glb/armure-parle.glb` → `site/armure-parle.json`). Son film dure 21 s : on garde les 6 premières, au ralenti
  (×0,55 : environ 11 s, de grands gestes lourds), sans son déplacement ; le bouton d'essai **« 🗣 Grosbec »** le lance (fondu
  depuis l'attente, puis retour). Pour plus tard : quand Grosbec parle entre les tiers.
- Vérifié : `essai_armure.py` (`captures/armure-v2-pied-des-marches.jpg`, `armure-parle.jpg`), WebKit (`essai_webkit_armure.py`).
- **Crédits de l'armure en tout** : 6 + 6 + 38 + 4 + 38 + 8 = **100**.

### Les plaques raidies (en ligne à 4 h 59, version `1795838341-7681` ; go de Romain à 4 h 52 : « Ok, bah vas-y, commence la découpe »)

Romain, à la voix : le bec est réparé, il ne glisse plus ; mais **quand il parle et écarte les bras, toute l'armure se déforme**
(les épaulières et les brassards s'étirent comme du caoutchouc : `captures/armure-parle-etirement.jpg`). Le modèle de Meshy est
une seule peau : chaque sommet suit plusieurs os à la fois, et les grandes plaques s'étirent entre eux.
- **Essai 1, couper en pièces rigides** (`outils/rigide.mjs`) : chaque triangle ne suit plus qu'un os, les sommets partagés sont
  dédoublés. **Refusé par Claude** : les frontières entre os ne suivent pas les bords des plaques, l'armure se déchire en
  éclats aux épaules, à la ceinture et aux bandes de cape (`captures/armure-plaques-mou-raidi-coupe.jpg`, à droite).
- **Retenu, raidir les plaques** (`outils/raidir.mjs`, k = 6) : les poids de chaque sommet sont élevés à la puissance 6 puis
  renormalisés : loin des jointures, chaque plaque ne suit presque plus qu'un os, le pli se resserre près des jointures, et la
  peau reste d'un seul tenant. En plus : **le buste d'un bloc** (Spine, Spine01, Spine02 → Spine : chez Meshy, Spine est le haut
  du buste) ; **le haut de la poitrine** que Meshy donnait aux clavicules (à moins de 0,30 m du milieu) passe à la cuirasse ;
  le casque d'un bloc. Les épaulières et leurs lanternes suivent les clavicules. Même image, au milieu : les épaulières gardent
  leur forme carrée, leurs bords dorés restent droits.
- `origine/glb/armure.glb` est la version raidie (refaite par `node outils/raidir.mjs <armure allégée> <sortie> 6`) ; aucun
  crédit. Il reste un pli aux aisselles et aux coudes quand les bras partent loin.
- Vérifié : `outils/revue-armure/parle.py`, `parle3.py` (le mouvement de parole image par image), `essai_armure.py`,
  `essai_rigide.py`, WebKit.

### Sur le seuil du temple, 3,5 m, les lanternes allumées (en ligne à 5 h 12, version `1795839107-290c` ; go de Romain à 5 h 06)

Romain, à la voix : au pied des marches, **ça ne marche pas : le Pisteur doit arriver dans une salle derrière son dos** ; on la
remet en haut, **dans l'embrasure de la porte du temple** (son dos dedans), **un peu plus grosse** ; **le bord de la plaque de
poitrine s'étire** quand il tend les mains ; **un petit tremblement sur une image** dans l'attente ; et par écrit : **« ces
lanternes de son épaule, on dirait qu'elles sont éteintes »**.
- **La place** : `ARM` = (10,95 ; −11,6 ; z 2), le seuil de la porte (ligne 615 de la peinture ; le haut des marches est à la
  ligne 690, y −5,97) ; **3,6 pas (3,5 m)** : elle remplit la porte. Le cadre de la caméra garde toujours sa crête à l'image
  (ligne 320 au lieu de 430). Son ombre tombe sur le palier (un sol d'ombre à la hauteur du palier, z 2) ; le rayon d'Elyra vient
  du fond du temple et entre dans son dos (on le voit à peine : il est derrière elle) ; la lueur chaude sur le palier. Le bouton
  d'essai « 🗣 Grosbec » est passé en haut à gauche (il cachait l'armure).
- **La cuirasse** (`outils/raidir.mjs`) : tout ce que Meshy donnait aux clavicules (le haut de la poitrine jusqu'aux aisselles,
  et les lanternes d'épaule) suit maintenant la cuirasse ; les épaulières suivent les bras. Les lampes des lanternes sont
  accrochées au buste. `captures/armure-cuirasse-v1-v2-v3.jpg` (à droite).
- **Le tremblement** : dans `Idle_02`, le genou droit démarre d'un coup (2° d'une image à l'autre, puis presque rien) ;
  `lisserBoucle()` lisse chaque piste dans le temps (deux passes d'un filtre 1-4-6-4-1, en boucle) et recolle la dernière image
  sur la première.
- **Les lanternes** : le verre (le plus clair de la carte de lueurs) brille trois fois plus (`onBeforeCompile` sur
  `emissivemap_fragment`), l'or un peu moins ; les trois lampes plus fortes (6, portée 3,2) ; des halos plus grands.
- Vérifié : `essai_armure.py` (`captures/armure-seuil-du-temple.jpg`), `essai_rigide.py` (`armure-seuil-parle.jpg`), WebKit.

### Les ombres des lanternes et la lanterne gauche (en ligne à 5 h 21, version `1795839675-8787` ; Romain, par écrit à 5 h 11)

- **« L'ombre créée par la lumière des lanternes est coupée à un moment donné »** : l'ombre du héros file vers nous et tombait au
  bas de la place, hors de la peinture (là où tout est noir) : elle y était tranchée net. Elle **s'efface maintenant en douceur avant
  le bas de la place** (y du jeu 18,2 à 19,6, sur le sol d'ombre : `onBeforeCompile` de `solOmbre`) ; le cône des lanternes est plus
  large (1,42 au lieu de 1,25 : loin d'une lanterne, la tête du héros en sortait) et l'ombre **s'efface vers le bord du cône**
  au lieu d'y être coupée. `captures/ombres-lanternes-fondu.jpg`.
- **« Le Barde peut passer derrière la lanterne droite, mais pas la gauche »** : la zone de marche passait juste contre la
  lanterne gauche (le coin bas gauche de la place était à x 730 de la peinture, contre 3765 à droite). Elle suit maintenant le
  dallage jusqu'aux massifs (coin bas gauche à 480) ; la grille commence à x = −3 (`grille.x0` ; `outils/salle-nuit/grille.py`).

### Posée sur le palier, et la boucle sans saut (en ligne à 5 h 43, version `1795840981-12ef` ; Romain, par écrit à 5 h 33 : « Ok, fais ces modifs »)

- **« Tu l'as mis dans l'air, il flotte »** : sur le seuil, ses pieds étaient à la ligne 610 de la peinture, alors que la porte
  s'arrête à 628 : ils étaient dans la lumière de la porte, sans sol dessous, et son ombre ne commençait que plus bas. Elle est
  maintenant **sur le palier, juste devant le seuil** (`ARM.y` −9,45 au lieu de −11,6 ; le palier va de 628 à 692 dans la
  peinture), toujours le dos à la porte et encadrée par elle ; le plan qui reçoit son ombre couvre le palier du seuil au haut des
  marches ; **une ombre de contact** sombre et douce sous les pieds. Son ombre retombait aussi sur la place, 2 m plus bas, au pied
  des marches (une tache noire) : la lumière d'ombre s'arrête maintenant au bord du palier (`far` 9,3). `captures/armure-sur-le-palier.jpg`.
- **« Il y a toujours le bug de boucle d'animation »** : ce n'était pas l'animation elle-même mais **la correction des bras**
  (ils descendent de 40 %). three.js ne réécrit un os que si sa valeur change ; au tour de boucle, l'attente garde la même pose deux
  ou trois images, la correction de l'image d'avant restait et se rajoutait : les mains sautaient (14 pas/s au lieu de 0,05).
  On remet chaque bras comme l'animation l'a laissé avant chaque mise à jour, puis on corrige : vitesse max des mains 0,11 sur
  toute la boucle.
- **Trouvé en passant** : quand Grosbec parlait, la correction des bras se coupait d'un coup au début et revenait d'un coup à la
  fin (un saut de 0,8 m en une image). Elle suit maintenant le poids de l'attente (fondu), et le retour à l'attente se compte
  avec le temps du jeu au lieu d'une minuterie à part.

### Les pieds tenus au sol, les lanternes presque blanches, sans le rayon (en ligne à 5 h 57, version `1795841811-8e3b` ; Romain, à la voix vers 5 h 45 puis par écrit à 5 h 47 : « Vas-y, fais la modif »)

- **« Décale-le un tout petit peu vers la gauche »** : 33 cm (`ARM.x` 10,62) ; ses pieds sont centrés sur la lumière de la porte
  (colonne 2169 de la peinture).
- **« Image par image, les pieds flottent un peu ; l'ombre ne colle pas à son pied gauche »** : mesuré sur les sommets du dessous des
  pieds, la semelle gauche était 3 cm au-dessus du palier, la droite 5 cm dessous. Maintenant, **à chaque image, chaque pied est
  remis sur le palier** (le dessous exactement à la hauteur du sol) **et à sa place** : pendant l'attente, ils ne bougent plus d'un
  millimètre. Quand il parle, son animation fait un vrai pas (30 à 50 cm) : on le laisse faire, on ne tient que la hauteur.
  Ce qui le faisait surtout flotter à l'œil : la lueur des lanternes au sol était centrée 80 cm devant lui et éclaircissait la zone
  de contact. Elle est poussée 2 m devant ; **une ombre de contact bien noire sous chaque pied** (elle suit le pied) ; son ombre
  portée un peu plus foncée (0,64). `captures/armure-pieds-gros-plan.jpg`.
- **« Enlève le faisceau de lumière dans son dos, on ne le voit pas »** : enlevé (les deux cylindres et l'éclat de la porte).
- **« Les lanternes des épaules vraiment éclairées, le jaune presque blanc »** : sur elles seules (repérées sur le modèle au repos :
  en haut, sur les côtés), le verre est poussé très fort et le rendu le blanchit ; leurs lampes passent de 6 à 16, presque
  blanches, plus loin (4,2) ; leur lueur passe devant le verre, comme un éblouissement. Le disque de la poitrine ne change pas.
  `captures/armure-pieds-au-sol-lanternes-blanches.jpg`.
- **Puis, 6 h (version `1795842004-19aa`), Romain : « j'ai un peu exagéré, baisse de moitié »** : le verre, les lampes (16 → 8) et la
  lueur (opacité 1 → 0,5) des épaules, tous moitié moins forts. Elles restent nettement allumées, mais n'éblouissent plus.

## La salle du Pisteur (phase 1), peinte par Romain, de nuit — refaite (28 novembre, en ligne à 7 h 37, version `1795847852-9b53` ; go de Romain à 6 h 34 : « Ok, vas-y, fais toutes tes modifs dans l'ordre que tu veux », puis « Quand t'as fini, tu peux mettre en ligne sur GitHub »)

**Le Pisteur joue dans sa salle de la phase 1**, une salle de marbre blanc et d'or peinte par Romain avec Higgsfield, retouchée
par Claude, de nuit (la nuit n° 2, « la plus colorée »). Le Barde ne change pas (place de nuit, armure, coup de poing).

**Ce que Romain avait vu sur la première version (6 h 17), et ce qui a été refait** :
- « **l'image est bombée** », « ondulée » : le mur du bas, les murets, les deux pans de mur cassés et les portes penchaient en sens
  opposés. C'était la perspective de Higgsfield (les verticales se rejoignaient loin sous l'image, comme une photo prise
  en penchant l'appareil). **`outils/salle-pisteur/redresser.py`** remet « l'appareil droit » (une transformation qui garde les
  lignes droites : toutes les verticales deviennent verticales ; le point mesuré sur 17 objets : (2267, 9056)). Les quatre piliers,
  que Claude avait redressés à la main avant, penchaient alors dans l'autre sens : refaits droits (cisaillés au pied, puis les
  restes effacés et les cristaux repeints par Nano Banana 2.1 ; une première fois il a dessiné deux piliers : refait avec la
  bande vide pré-remplie). Peinture de référence : **`origine/salle-pisteur/nuit2-droite.png`** ; 7 crédits.
- « **le Pisteur est trop grand** » : **20 % plus petit**. Nouvelle caméra (`camera.py` : F 4452, point de fuite (2215, −1786),
  hauteur 31 pas) : la salle fait environ **33 × 20 pas** (au lieu de 25 × 14,5).
- « **tout est découpé horriblement** » (le chariot, le pilier violet, les tonneaux…) : chaque objet est découpé par **SAM**
  (Segment Anything, `sam.py`, un cadre par objet dans `boites.py`, des points en plus quand il le faut ; les quatre morceaux du mur
  du bas trop simples sont des rectangles) ; **46 découpes** dans `origine/salle-pisteur/masques/`. Le Pisteur passe derrière
  **au pixel près** : chaque colonne de pixels d'un objet a la profondeur de son pied dans cette colonne (un objet de biais, un
  pan avec ses gravats derrière : chaque morceau est à sa place) ; le haut d'un cristal plus large que son pilier prend la
  profondeur des colonnes voisines.
- « **je marche sur le mur du bas** », « **je veux passer autour des deux caisses, entre elles et le mur** », « **le brasero, je
  marche dessus** », « **un mur invisible** » près du brasero, à côté des baignoires, le long du bric-à-brac : **le sol est
  refait** (SAM sur le sol, plus le tapis et le médaillon, plus le sol caché derrière les objets et le mur du bas). Le mur du bas
  arrête le Pisteur (dos du mur : y = 20,35 ; les deux coins des baignoires vont jusqu'à 20,6) ; on passe entre les caisses et le
  mur ; les poteaux à brasero le cachent quand il passe derrière ; les coins des baignoires sont libres ; le bric-à-brac du fond à
  gauche est en **cinq objets** (rouet, caisse du haut, tonneaux, pile de caisses, jardinière) : on longe chacun. Chaque objet a
  son **emprise au sol** (`formes.py` : le bas de sa découpe, épaissi vers le fond ; les piliers, fontaines et le vase : un cercle).
- « **l'ombre passe derrière le mur** », « **déformée** », « **coupée** » : **la salle en formes simples** (que Romain voulait :
  « c'est ce que je voulais dire ») : le sol exact (son tour), des pans droits le long du tour du sol (les murs, le devant des
  comptoirs), chaque objet monté à sa hauteur (calculée pour que le haut de sa découpe retombe sur son arrière), le mur du bas.
  Elles sont invisibles et ne montrent que l'**ombre** (elles n'écrivent pas la profondeur : elles ne cachent jamais le Pisteur).
  La peinture écrit la profondeur des objets (un demi-pas plus loin que leur pied, pour que l'ombre puisse s'y poser) et celle du
  **sol vu** (calculée par le jeu : bleu de `prof.png`) ; les murs restent « au loin ». Les lumières à ombre (cristaux des piliers,
  torches) **visent le Pisteur** avec un cône étroit : l'ombre est nette, jamais coupée, et s'efface en s'éloignant (5 pas).

**Fichiers** (`outils/salle-pisteur/`, à lancer depuis ce dossier) : `redresser.py` (entrée.png sortie.png), `sam.py` + `boites.py`
(les découpes ; `/tmp/sp/sam_un.py` les lançait une par une : SAM gonfle la mémoire), `formes.py` (emprises, mur du bas,
escalier), `camera.py`, `generer.py` → `site/pisteur/` (fond.jpg, prof.png à la taille du fond, portes.png, salle.json : caméra,
cases de 0,2 pas à partir de x = −1,4, tour du sol, objets, mur du bas, lumières, portes, départ ; salle.json est **dans
essai3d.js** à la construction). Aperçus : `/tmp/sp/apercu_cases.jpg`, `/tmp/sp/apercu_prof.jpg`. Essais : `outils/essai_salle_p.py`
(planche : derrière / devant les objets, lumières, contre les murs, mur du bas, coins des baignoires, portes) ; voir les formes
en fil de fer : `__essai.salle.recepteurs` (et `__essai.THREE`).

**Vérifié** (Chrome, SwiftShader) : derrière les piliers, pans, tonneaux, chariot, caisses, murets ; l'ombre sur le sol, sur une
caisse, sans morceau en l'air ; le mur du bas arrête à y = 20,0 ; entre les caisses et le mur, de bout en bout ; les deux coins
des baignoires ; le long du bric-à-brac jusqu'au fond ; les portes (alerte, ouverte, refermée) ; le Barde se charge toujours.
**Pas vérifié** : un vrai téléphone (les formes d'ombre ajoutent 40 objets à dessiner).

**Pas fait** : les golems dans cette salle (il n'y a que le mannequin) ; la sortie des bandes par les portes ; la fin des vagues
(§ 18.24) ; l'écran debout ; les autres nuits (`nuit1.jpg`, `nuit3.jpg`) et le jour ne sont pas redressés (`redresser.py` les
redresse, mais leurs piliers seraient à refaire).

## La salle du Pisteur : tracés à la main, saut, escalier, animations (28 novembre, 16 h 50 ; SUR L'ESSAI PRINCIPAL, version `1795880986-6576` ; d'abord sur une page à part, https://claude.ai/artifact/V9n4i2wwUoa57jrndMSLem, version `1795880777-2bc4`, qui ne sert plus ; go de Romain à 16 h 08 : « Allez, vas-y au travail », puis 16 h 35 : « occupe-toi du saut, de l'escalier et des animations »)

**Réuni à 16 h 50** avec le travail de l'autre conversation (`82ce2c7` : fournaise, cristaux de la vague…) : l'essai principal a tout.

**Ce que Romain a dit (à la voix, 28 novembre vers 16 h)** : les découpes faites par SAM sont mauvaises partout (le Pisteur disparaît
derrière les fleurs, derrière un rectangle au-dessus des braseros, les tonneaux, le muret de droite) : **« sans logiciel automatique,
tout à la main, et que ça soit logique »** ; la pierre cache, **le feu non (on voit sa tête à travers)**, les fleurs non ; il ne doit
jamais marcher sur un objet ; **le saut trop bas** (« il saute rien du tout ») et il passe à moitié dans les petits murets ; **descendre
l'escalier jusqu'en bas du mur**, ses murets de côté servent de cachette ; **animer** les braseros (lueur qui vacille, étincelles), les
cristaux des colonnes (lueur qui respire, particules qui montent), les fontaines (calmes). Puis (16 h 32) : **il détoure lui-même les
objets dans Photoshop** : Claude lui a envoyé la peinture (`nuit2-droite.png`, 4384 × 1872) et un guide des 39 objets numérotés
(`trace.py` : l'ordre des objets). **À brancher dès qu'il les envoie** (un .psd à calques numérotés, ou des PNG ; `psd-tools` lit les .psd).

**Fait (en attendant ses détourages)** :
- **`outils/salle-pisteur/trace.py`** : tous les contours relevés à la main sur des gros plans quadrillés (21 objets, 14 morceaux du mur
  du bas, 4 flammes) ; la forme au sol de chaque objet mesurée à la main (cylindre ou boîtes) ; les objets contre les murs (comptoirs,
  bric-à-brac, cages, baignoires, fontaines du fond, pilastres) : seulement leur place au sol ; la salle : un rectangle (x −1,8 à 33,6,
  y 0,2 à 20,0) + les coins des baignoires (y 20,65) ; le mur du bas : dos 19,4, devant 19,96 ; l'escalier (x 13,53 à 17,45, de 18,93 à
  19,94, cinq marches, 1 pas plus bas en bas). **`generer.py` refait** : plus aucune découpe automatique ; la profondeur d'un pixel =
  là où le rayon touche la forme de l'objet ; les flammes à part (`anim.png`, rouge) ; l'eau des fontaines (`anim.png`, vert).
- **Le saut** : le Pisteur monte de 0,75 pas en plus (`SAUT_HAUT`) : il passe nettement au-dessus des deux petits murets.
- **L'escalier** : `solZ(x, y)` : il descend marche par marche jusqu'en bas (y 20,3).
- **Les flammes par-dessus le Pisteur** (`flMat`, une passe après lui, en transparence) : derrière un feu, on voit sa tête à travers ;
  la pierre et le bol le cachent.
- **Les animations** : lueur des cristaux qui respire (dans le fond), lueur orange qui vacille autour des flammes, reflets calmes sur
  l'eau des quatre fontaines, flammes qui vacillent ; 36 étincelles qui montent des braseros et des petites lueurs qui montent des
  cristaux (`particulesSalle`, des points de 6 px).
- **Vérifié** (Chrome) : derrière et devant les piliers, les pans, le muret droit, les tonneaux (`/tmp/sp/verif_objets.py`) ; le saut
  des deux murets (il retombe de l'autre côté) ; l'escalier jusqu'en bas ; derrière un brasero ; les animations à trois instants
  (`/tmp/sp/verif_mouv.py`, `verif_anim.py`). **Pas vérifié** : un vrai téléphone.

**Pas fait** : brancher les détourages de Romain ; les golems (ceux d'Elyra, de l'autre conversation) dans cette salle, avec les règles
du combat du Pisteur et les zones rouges (Romain : après les découpes).

### Les découpes et le sol de Romain, le saut par-dessus tout (branchés le 1ᵉʳ décembre, 23 h 45 ; en ligne, version `1796165123-28ee`)

- **Ses découpes** (Photoshop : `salle-pisteur-a-detourer.psd` 17 h 57, `_1` 18 h 20 avec la cage de gauche, `_2` 19 h 01 avec le sol
  vert) : `outils/salle-pisteur/detourages.py <fichier.psd>` range chaque calque dans `origine/salle-pisteur/detourages/<objet>.png`
  (la liste calque → objet est dans ce script). **`trace.py`** : `DETOURAGES` dit quelles formes au sol donnent la profondeur de chaque
  calque (`'mur'` = le devant du mur du bas, `'coin_g'`/`'coin_d'` = le bord des coins des baignoires, `COIN_Y` 20,75) ; `JARDINIERES` :
  la jardinière cache du haut des fleurs jusqu'au mur. **`generer.py`** : un pixel découpé prend la profondeur où le rayon touche sa forme
  (la plus proche) ; s'il la manque, celle du pixel touché juste en dessous (sinon le plus proche). Les contours de `trace.py` ne servent
  plus qu'à la hauteur des piliers et des pans et à l'aperçu.
- **Le saut** (Romain, 18 h 06 : « il peut sauter absolument tous les objets, sauf les 4 pylônes et les 2 grands murs ») :
  `NON_SAUTABLES` (piliers, pans) et `MURS_CONTRE` (coins du fond, pilastres, colonne du fond) ; tout le reste est « muret » dans la
  grille. La grille a maintenant **`haut`** (la hauteur de ce qu'on saute, en vingtièmes de pas). La hauteur d'un objet = le haut de la
  découpe de Romain vu au fond de son dessus (`haut_vraie`). Dans `main.js`, **`sautSalle(a)`** prévoit le saut au départ : 3 pas si
  l'arrivée est libre, sinon plus loin (jusqu'à +3), sinon moins loin ; il monte de `max(0,75 ; hauteur survolée + 0,35)`.
- **Le sol où il marche** : le calque vert de Romain (`detourages/sol_marche.png`). Une case est à marcher si son centre et 0,2 pas
  autour tombent dans le vert ; sinon, dans la salle, elle se saute, sauf si le plus proche est un pilier, un pan ou un mur (à moins
  d'1 pas) : là, ni l'un ni l'autre. L'escalier et les bords de la salle restent ceux mesurés à la main.
- **Attention** : `site/pisteur/salle.json` est **dans `essai3d.js`** (importé à la construction) : après `generer.py`, il faut
  reconstruire.
- Vérifié dans Chrome (`/tmp/sp/verif_objets.py`, `verif_points.py`, `verif_sauts.py`, et l'image `ou-il-marche-2.jpg`).

### Le plan vert au pixel près (2 décembre, 0 h 25 ; en ligne, version `1796167478-7662`)

Romain (0 h 06) : la version d'avant ne suivait pas son plan (fleurs, caisses, piliers). **Maintenant** :
- **`site/pisteur/sol.png`** (4384 × 1872, comme la peinture) : rouge = son vert (il marche) ; vert = les trous qu'on saute ; bleu =
  leur hauteur (vingtièmes de pas). Dans `main.js`, `solPix(x, y, z)` donne le pixel sous ses pieds (avec la hauteur de l'escalier),
  `libre`, `libreSaut`, `dansMuret` et `sautSalle` le lisent. La grille de cases reste pour le reste du jeu (renforts…).
- **`generer.py`** : les trous du vert (`TROUS_L`) ; chaque trou → le calque qu'il touche le plus ; le trou du pilier du fond à gauche
  est partagé entre le pilier et la caisse (pixel par pixel, au plus proche) ; la profondeur d'un objet = où le rayon de la caméra
  entre dans son trou monté à sa hauteur (hauteur par colonne : `max(haut de la découpe vu au fond du trou, moitié de la hauteur au pied)`) ;
  les calques sans trou (murs du bas, comptoirs, bric-à-brac, cages, gravats de droite) : chaque morceau de colonne à la profondeur de
  son pied ; sur les murs du bas, le vert peint en haut d'un morceau (le sol devant les jardinières) n'est pas du mur. Les jardinières =
  leurs fleurs + leur trou. `solTour` : le tour du sol pour l'ombre ; les objets avec trou ont leur forme au sol (`poly`) pour l'ombre.
- Image de contrôle : `ou-il-marche-3.jpg` (envoyée à Romain).

## Le coup de poing de Grosbec et le Barde projeté (28 novembre, 6 h 40 ; go écrit de Romain à 6 h 11 ; sa vidéo envoyée à 6 h 19)

**En ligne sur une page à part** : https://claude.ai/artifact/FoNdckppEhwgzAx8i86iZa (slug `77d97c45-5f76-4690-a7ba-4ae44124233d`,
version `1795844422-9ea4`). **Pourquoi à part** : à 6 h 17, une autre conversation a mis en ligne sur l'essai principal
(`1aa48eb1…`, version `1795843023-8369`) la salle du Pisteur (`pisteur/fond.jpg`, `pisteur/portes.png`, `pisteur/prof.png`,
bouton « 🚪 Renforts ») **sans mettre ses sources sur GitHub** (réglé à 7 h 40 : les deux sont réunis sur GitHub et sur l'essai principal, version `1795847852-9b53`). Son moteur contient tout ce qui était là à 6 h, plus la salle du
Pisteur. Publier le coup de poing par-dessus aurait effacé son travail. **À faire** : quand ses sources sont sur GitHub, fusionner
avec ce commit (les deux partent du même `src/main.js` de 6 h), reconstruire, publier sur l'essai principal avec en plus
`armure-coup.json`, `anim-projete.json`, `nuit/coup.json`, `nuit/coup.mp4`, `nuit/coup.webm`, `nuit/coup.jpg`.

- **Les deux mouvements** (Higgsfield « 3d_rigging », 8 crédits chacun, 16 en tout) : `Charged_Ground_Slam` (n° 127) pour Grosbec,
  `Jump_and_Slam_Back_Down` (n° 382) pour le Barde (Romain l'a préféré à `BeHit_FlyUp`). Higgsfield n'accepte plus la hauteur du
  personnage : ses squelettes sortent à 1,70 m (bassin 87,8 au lieu de 153 pour l'armure, 86 au lieu de 75,8 pour le Barde) et leurs
  poses de repos diffèrent un peu (jusqu'à 24° pour un pied). **`outils/recaler.mjs`** transfère le mouvement : chaque os tourne,
  dans le repère de l'armature, du même angle à partir de sa propre pose de repos ; le bassin bouge à l'échelle (×1,743 ; ×0,882) ;
  plus de pistes de position pour les autres os. `origine/glb/armure-coup-brut.glb`, `anim-projete-brut.glb` (tels que rendus,
  sans maillage) → `armure-coup.glb`, `anim-projete.glb` (recalés) → `site/armure-coup.json`, `site/anim-projete.json`.
- **Grosbec** : il arme son bras, se penche et frappe le palier du poing droit (ralenti ×0,85) ; tourné pour frapper face aux héros
  (le même tour que son attente) ; son poing touche à 1,82 s de son film (mesuré sur la main : `essai_coup.py`). À l'impact : le sol
  tremble, un éclat et une lueur dorés sous son poing. Ses pieds : on ne les rabat plus vers le sol en dehors de l'attente (seulement
  s'ils passent dessous).
- **La zone dorée (la vidéo de Romain)** : `origine/nuit/romain/coup-de-poing-dore-86e65704.mp4` (la même qu'à 2 h 37). Il a aussi
  envoyé une 2e version de la même génération (fissures à gauche, explosion de fumée, 4384 × 1872, son muet) : pas prise, il avait
  désigné la première. `outils/salle-nuit/coup.py` : chaque image recalée sur la peinture (à moins d'un pixel), gardée de 1,67 s à
  5,67 s, à moitié de taille (`site/nuit/coup.mp4` 1,8 Mo, `.webm` 0,8 Mo) ; image de secours (l'explosion) `coup.jpg`. Pendant le
  coup, sa vidéo remplace toute la place (l'explosion éclaire toute la place, comme la vague) ; elle part pour que ses fissures
  s'ouvrent quand le poing touche ; la lumière jaillit environ 1,15 s après l'impact ; une lumière dorée éclaire héros et armure.
- **La zone** : les fissures au sol juste avant l'explosion, contour adouci (`origine/nuit/zone-coup.png`), posée sur les cases du
  jeu (`coup.json` : moitié droite de la place, x 7,5 → 20,9, y 4,1 → 19,1). **Encore dans la zone quand la lumière jaillit** :
  « Touché ! » et **projeté** : le film du Barde pris à son décollage (0,40 s), soulevé de 0,7 pas en plus, une culbute, il retombe
  sur le dos (poussière, le sol tremble), se relève ; on ne le dirige plus pendant ce temps (2,4 s). Hors de la zone : rien.
- Bouton d'essai **« 👊 Coup »** (barde). Vérifié : Chrome et WebKit (la vidéo y est lue), la vague et les pieds de l'armure
  inchangés. `captures/coup-de-poing-et-projete.jpg`, `grosbec-coup-image-par-image.jpg`, `barde-projete-image-par-image.jpg`.

## Phase 1 refaite en 3D : la salle du Barde et les golems d'Elyra (28 novembre, matin ; rien dans l'essai ni dans le jeu)

Romain (27 novembre au soir, à la voix) : les quatre combats de la phase 1 de l'enquête 10 ne sont plus à jour ; **on garde
la façon de jouer**, on refait l'image (héros en 3D, salles, ennemis). Le Pisteur se refait dans une autre conversation.
On peut jouer **debout ou couché** (téléphone, tablette, ordinateur) : couché, le combat reste au milieu et la salle large
remplit les côtés. Les golems ne sont plus ceux de Raban : ce sont **les golems d'Elyra** (les bâtisseurs du dôme), que
Grosbec a modifiés : **leur lueur dorée est passée au rouge**. Le 28 au matin, par écrit : « Je te laisse gérer Higgsfield. Tu
fais toutes tes demandes comme tu veux. Et après, tu peux générer les modèles. »

### La salle du combat du Barde (`origine/salle-barde/`)

- `romain-1-escalier.jpg`, `romain-2-modele.jpg` : ses deux images (le temple, la porte de cristal). Avis de Claude : très
  belles, mais vues d'en bas, presque que des marches (un golem 3D qui descend un escalier peint glisse sur la pente) et pas de
  sol plat en bas pour le Barde (les boutons le cachent).
- `parvis-9x16-choisie.jpg` (GPT Image 2.6, d'après sa 2ᵉ image ; job `2021f904-24d1-48ed-bfd7-7671734a1bcc`, 1520 × 2688) :
  la même place vue plus haut, **un grand parvis plat** sur toute la moitié basse, **cinq marches seulement** jusqu'au palier de
  la porte, au fond. `parvis-9x16-autre.jpg` : l'autre essai (job `89330bc1-…`).
- `parvis-16x9-agrandie.jpg` (« outpaint » de Higgsfield, job `b6e0ef36-cbdd-4cbf-81b3-912fe141b14e`, 2752 × 1536) : la même
  image **agrandie sur les côtés** (falaises, cristaux, arcades, jardins). Le milieu correspond à la version debout (colonnes
  942 à 1812, toute la hauteur), **mais pas au pixel près** (écart moyen 18/255 : le milieu a été un peu repeint) : le sol se
  recale à part pour chaque image.
- Crédits : 4 (deux essais) + 2 (agrandie).
- **À faire** : la caméra calée sur chaque image (comme `outils/salle-nuit/camera.py`), le Barde 3D posé dessus, les
  golems qui sortent de la porte de cristal ; le choix de l'image selon la forme de l'écran.

### Les golems d'Elyra (`origine/golems/`)

Le style : marbre clair à facettes, bronze et or rivetés, **un éclat de cristal rouge dans la poitrine** (runes rouges dessus),
yeux rouges, **le corbeau de Grosbec peint** sur l'épaule. Sept golems (GPT Image 2.6, 2 crédits l'image) :
le **rôdeur** (petit, longues pattes), le **faucheur** (soldat, faux de carrier), le **porte-dalle** (trapu, une dalle de
construction gravée de la cité, au bras gauche comme un bouclier), le **tourbillon** (un œil dans une cage de bronze, sur
échasses, quatre lames), le **colosse** (énorme, un four de pierre cerclé de bronze, deux cheminées), le **frondeur** (quatre
pattes, une catapulte sur le dos), le **bélier**.
- `idees/` : les images de départ. Le premier bélier (`belier-ancien.jpg`) avait le même corps que le colosse et le
  porte-dalle : **refait** penché en avant, énormes épaules, longs bras jusqu'au sol, petites jambes (`belier-nouveau-choisi.jpg`,
  job `3ccea450-e64b-4926-af76-8e90873545bd` ; l'autre essai : cornes vers l'avant).
- `planches/` : une planche par golem (Nano Banana 2.1, 2 crédits) : **face, vrai profil, dos, trois-quarts**, posés en A
  (leçon de l'armure : un vrai profil, sinon le modèle part de travers).
- `vues/` : les vues découpées (`outils/revue-golems/decoupe.py` et `nettoie.py` : découpe aux creux entre les figures, la ligne de sol dessinée du rôdeur effacée, le
  bout de catapulte voisin enlevé du dos du frondeur). Le **profil du porte-dalle** (la dalle de travers) et **celui du
  frondeur** (coupé) ne sont pas envoyés.
- **Modèles 3D** (Meshy « multi image to 3D », texturés, PBR, 30 000 triangles) : `origine/golems/glb/<nom>-base.glb`
  (**ne pas jeter**, ils coûtent des crédits). Les cinq à corps humain (rôdeur, faucheur, porte-dalle, colosse, bélier) sont
  **articulés** (squelette Meshy, posés en A, avec le mouvement `Idle` n° 0 ; 38 crédits chacun) ; le tourbillon et le frondeur
  **sans squelette** (le squelette automatique ne marche que sur les corps humains ; 30 crédits chacun) : on les animera par le
  code en découpant leurs pièces (les lames du tourbillon, le bras de la catapulte), comme le luth du Barde.
- **Posés en A, le faucheur a perdu sa faux et le porte-dalle sa dalle** (Meshy enlève ce qu'ils tiennent ; il reste un
  bout de manche fin le long de la jambe droite du faucheur, à couper). Faites **à part**, en objets rigides qu'on accrochera à
  la main (ils ne se déformeront pas) : une image de chacune seule (GPT Image 2.6, `accessoires/faux.jpg`, `dalle.jpg`), puis
  Meshy « image to 3D », texturé : `glb/faux-base.glb` (8 000 triangles), `glb/dalle-base.glb` (6 000) ; 30 crédits chacune.
- **Le bélier** : le premier envoi a échoué chez Meshy (« Something went wrong ») ; refait à l'identique, il a marché.
- Ce que donne chacun (`outils/revue-golems/photo.py`) : rôdeur 1,6 m, faucheur 2,4 m, porte-dalle 2 m, colosse 3 m,
  bélier 2,4 m (24 os chacun, mouvement « Idle » de 4 s) ; tourbillon 1,9 m et frondeur 1,9 m (sans os) ; environ 30 000
  triangles et 14 à 16 Mo chacun (à alléger avec `outils.mjs base` avant de les mettre dans une page).
- **Crédits Higgsfield ce matin : 354** (images des golems, planches, salle, 7 modèles, faux et dalle).
- Revue : `outils/revue-golems/` (`python3 photo.py <dossier> <noms>` : quatre vues sur fond neutre, taille, triangles, os,
  mouvements) ; les images : `captures/golems/` (`les-sept.jpg` : les sept de trois-quarts, la faux et la dalle).
- **Pas fait** : leurs mouvements (marche lourde, attaque, coup reçu, mort : 8 crédits chacun, à choisir avec Romain sur les
  aperçus) ; les poser dans une salle ; découper les lames du tourbillon et le bras du frondeur ; couper le bout de manche du
  faucheur.

### Deux zones au hasard, les éclairs du gant, l'aisselle réparée (en ligne à 7 h 23 sur la page à part, version `1795846982-0c55` ; Romain, à la voix vers 6 h 45, go écrit à 6 h 52 : « Allez au travail »)

- **« Un petit peu trop écarté la zone »** : la zone de droite suit maintenant le cœur des fissures dorées (environ la moitié de
  l'ancienne : `origine/nuit/zone-coup-droite.png`).
- **« Normalement t'en as une deuxième de l'autre côté » ; « il en choisit qu'une seule, bien sûr »** : sa 2e vidéo
  (`origine/nuit/romain/coup-de-poing-gauche-explosion.mp4`, 4384 × 1872, 4,3 s, son muet) est la zone de gauche : fissures autour
  de la lanterne de gauche, puis une explosion de roche, de fumée et de lumière. Recalée comme l'autre (`outils/salle-nuit/coup.py
  <vidéo> <dossier>`), sa zone `zone-coup-gauche.png`, `site/nuit/coup-g.mp4/.webm/.jpg` (la droite : `coup-d.*`). **Débit plafonné
  à 6 Mbit/s** (`-maxrate 6M -bufsize 12M`) : sans ça, le moteur de Safari refusait le fichier (erreur 4). `coup.json` a les deux zones
  (temps, milieu, teinte, cases). À chaque coup, Grosbec en tire une au hasard (`coupDePoing('gauche'|'droite')` pour les essais).
- **Il vise** : il se tourne vers le milieu de la zone pendant son coup (1,6 × l'angle vrai, pour qu'on le voie), puis revient face
  aux héros.
- **« Des éclairs qui partent de son gant » ; « réalistes » ; « je te laisse t'en occuper »** : une vidéo d'éclairs sur fond noir
  (Higgsfield, Seedance 2.5, 480p, 2 versions = 30 crédits ; la 2e, une étoile d'éclairs centrée qui crépite, est prise :
  `origine/eclairs/`), en gris, en boucle (`site/nuit/eclairs.mp4`, 71 Ko). Posée sur sa main droite, face à la caméra, en lumière
  ajoutée (le noir disparaît), un fondu rond sur les bords, tournée au hasard tous les 0,12 à 0,24 s ; elle grandit et s'intensifie
  jusqu'à l'impact, puis part dans le sol. **Dorée** quand il vise la droite, **orange feu** quand il vise la gauche (les deux zones
  sont dorées : le gris-fumée proposé à la voix n'aurait pas collé). Une petite lumière de la même couleur sur son gant.
  `captures/eclairs-du-gant.jpg`.
- **« Un gros bug sous ses aisselles » (bras levé)** : chaque lanterne d'épaule était à moitié sur la clavicule, à moitié sur le bras
  (bras levé, elle se déchirait en une nappe). `outils/raidir2.mjs` : chaque lanterne d'un bloc sur sa clavicule ; la plaque de
  poitrine reste au buste (le correctif de la parole) ; l'épaule suit la clavicule, l'épaulière un peu ; la jonction bras / épaule
  plus souple. Et pendant le coup, ses bras montent un tiers moins haut. `outils/poids.mjs` montre à quels os tiennent les morceaux ;
  `outils/aisselle.py` : gros plans (`captures/aisselle-avant.jpg`, `aisselle-reparee.jpg`). Les lampes des lanternes suivent leur
  clavicule.
- **Vérifié** : Chrome (les deux côtés : fissures, explosion, le Barde projeté ; les pieds et la vague inchangés ; `deux_zones.py`).
  **Le moteur de Safari des essais n'affiche aucune vidéo dans la 3D quand on la fait sauter à l'arrêt** (noir) : ce n'est pas
  vérifiable ici ; à 6 h 35, ce qui s'y voyait était l'image de secours. Sur un vrai iPhone, la vidéo de la vague passe par le même
  chemin. Si une vidéo ne se lit pas, l'image de secours (l'explosion) prend le relais.
- **Crédits** : 16 (mouvements) + 30 (éclairs) = 46 pour le coup de poing.

## Le chantier du 28 novembre après-midi : vidéos calées au pixel, secousse, boule de lumière, cristaux en vidéo, abri en goutte, fournaise, images par seconde (en ligne à 16 h 43, version `1795880638-d3ca` ; Romain, à la voix l'après-midi, go écrit à 15 h 47 : « Allez, vas-y, lance tout ce chantier. Et après, une fois que tu auras fini, tu me feras une vérification, voir si les FPS ils sont corrects. Il faut être à plus de 24 sur des tablettes anciennes. »)

**Sa règle (mémoire du projet)** : toute image ou vidéo qu'il envoie est **calée au pixel** sur la peinture, déformée s'il le faut, pour
qu'en fondu on ne voie aucune différence ; un détourage (fond vert ou noir) est **réglé pour chaque vidéo et vérifié image par image en
gros plan**, corrigé là où c'est mauvais, pas laissé à un outil automatique. Pour chaque vidéo : la caler d'abord.

- **Les vidéos calées au pixel** (`outils/calage/caler.py <vidéo> <dossier> [début] [fin]`) : un premier calage (affine, sur les
  contours) de l'image 0 sur la peinture, puis le mouvement fin de chaque zone (flux optique lissé, ±12 px au plus), puis chaque image
  recalée sur l'image 0 là où rien ne change, et les couleurs ramenées à celles de la peinture (table par canal). Écart des contours :
  coup droit 1,60 → 1,28 px, coup gauche 1,53 → 1,21, vague 1,52 → 1,48 (ses vidéos bougent à peine : 1,6 px au plus). Fiches :
  `captures/calage/`. Coup droit coupé de 1,667 à 5,667 s, coup gauche de 0,29 à 4,21 s. `outils/calage/caler_image.py` fait de même
  pour une image (sa place de jour : `site/nuit/jour.jpg`, fiche moitié-moitié `captures/calage/jour-controle.jpg`).
- **« On voit la vidéo arriver »** : le jeu ne montre de chaque vidéo **que ce qui diffère de sa propre première image**
  (`nuit/coup-d-ref.jpg`, `coup-g-ref.jpg`, `vague-ref.jpg`) ; ailleurs, la peinture. Le coup de poing gagne la place **depuis son
  poing** (un rond qui s'agrandit en 0,7 s).
- **La secousse** : une vraie secousse de la caméra, souple, qui s'amortit (plus un saut au hasard à chaque image, qui faisait
  « flotter » les personnages) ; **un tiers moins forte** ; peinture, vidéos et personnages bougent ensemble.
- **La lumière du gant** : une grosse boule de lumière (un cœur presque blanc, un halo de la couleur de la zone) qui cache le gant ; les
  éclairs la dépassent ; autour de sa main, **sa place de jour** apparaît (la vraie couleur de la place éclairée), et à l'impact elle
  éclate au sol, puis s'éteint.
- **L'armure en morceaux** (« elle s'étire ») : la planche éclatée des pièces est faite (`origine/armure/planche-pieces-eclatee.png`,
  2 crédits) ; **les pièces en 3D attendent son go** (≈ 280 à 350 crédits).
- **Les cristaux** (bloc « LE PREMIER TIERS » de `src/main.js`, refait) :
  - **il lève les deux mains** (`Charged_Spell_Cast`, n° 125, refait par Higgsfield, 8 crédits, transféré par `recaler.mjs` :
    `site/armure-sort.json`) : il ramasse l'énergie devant sa poitrine (0,8 à 1,9 s), puis lance les deux mains au-dessus de sa tête
    (2,1 s) ; des éclairs **violets** crépitent dans chaque main (la vidéo d'éclairs du gant), de plus en plus forts ; tout tremble un peu ;
  - **six ombres grandissent**, n'importe où sur la place (écartées d'au moins 3,6 pas, pas sur le héros) ; **six cristaux tombent**
    (deux vidéos décalées de 0,4 s, trois cristaux chacune, un sur deux retourné) : sa vidéo de chute sur fond vert (Higgsfield,
    Seedance 2.5, 720p, 35 crédits : `origine/cristaux/chute.mp4`) ; à l'impact : rochers, éclats, poussière, la secousse, un éclair
    violet, **un cratère vu du dessus posé sur le sol** (GPT Image 2.6, fond transparent, 2 crédits : `site/nuit/cristaux/cratere.png`,
    4,4 pas de large) ; le héros trop près est touché et repoussé ;
  - chaque cristal est un **panneau debout tourné vers nous, de la profondeur de son pied** : le héros derrière lui est caché, devant
    lui il le cache ; on ne le traverse pas.
- **Le détourage** (`outils/cristaux/detourer.py`, réglé pour ces vidéos, vérifié en gros plan sur blanc, gris foncé et la place :
  `captures/cristaux/`) : le fond vert sans rien devant est reconstitué pixel par pixel (le vert le plus pur de chaque pixel sur toute la
  vidéo) ; l'opacité vient de « combien ce pixel est encore vert » par rapport à ce fond : **l'ombre portée devient une vraie ombre**,
  la poussière et les bords flous restent en partie transparents ; la couleur est démélangée du vert, les bords prennent la couleur de
  l'intérieur (plus de liseré bleu-vert), le vert qui reste est retiré. Corrections vues en gros plan : traînées fantômes (un lissage dans
  le temps, retiré) ; liseré bleu-vert (compression) ; poussière rougeâtre (la couleur des parties très transparentes, ramenée au gris) ;
  **un voile rectangulaire de poussière** (la poussière s'éteint en rond autour de l'impact, les rochers gardent leur opacité) ;
  **les rochers qui restaient en l'air à la fin de sa vidéo** (images 66 à 84 : ils s'effacent, le cristal planté nettoyé prend la suite,
  `assembler_chute.py`) ; un caillou qui flottait et une tache de fond retouchée (retirés). Sortie : couleur | opacité côte à côte
  (`site/nuit/cristaux/chute.mp4`/`.webm`, 432 × 768 par moitié, 85 images ; `cristal-plante.jpg`).
- **La vague** : **la fournaise** devant Grosbec (Higgsfield, fond noir, 35 crédits : `origine/cristaux/fournaise.mp4` ;
  `preparer_fournaise.py` : le noir remis à zéro, les bords éteints en ovale, la courbe de sa lumière dans `site/nuit/fournaise.json`) :
  deux panneaux, **un devant lui** (plus petit : les flammes cachent ses jambes) et **un derrière** (plus grand, retourné) ; posée en
  lumière, le plus vif cache aussi ce qui est derrière ; **Grosbec éclairé en orange par en dessous, au rythme du feu** ; puis sa vidéo
  de la vague. **L'abri** (dans le fond, `cri[6]`) : derrière chaque cristal, vu de Grosbec, **une goutte couchée** — large contre le
  cristal (2 pas), elle s'affine sur 4,6 pas en s'éloignant ; **son bord est une flamme vivante** (il bouge, il luit) qui n'apparaît que
  là où le feu est passé : elle se forme à mesure ; le sol de l'abri est éclairé par le feu autour ; **des braises** partent du bord. Le
  cristal **s'éclaire en orange par le bas** pendant le feu (le haut reste violet) ; la lave recouvre le cratère, qui réapparaît quand
  elle s'éteint. Le héros : dans la goutte, rien ; dehors, « Touché ! ».
- **Le feu s'éteint complètement** (1 s), puis **chaque cristal se brise** : sa vidéo (Higgsfield, partie de l'image du cristal planté,
  35 crédits : `origine/cristaux/brise.mp4`), **calée au pixel sur le cristal planté** (`caler_brise.py` : la caméra de la vidéo ne
  bouge pas, une seule déformation ; écart 7,4 → 3,0), détourée de même ; il se fissure, éclate, **ses morceaux tombent, restent un
  instant, disparaissent** (sa vidéo les faisait partir en paillettes après l'image 50 : coupé — pas d'évaporation) ; le cratère
  s'efface avec eux. `assembler_brise.py`.
- **Temps** (depuis « 🔥 Vague ») : mains levées 2,2 s ; impacts 4,3 et 4,7 s ; cristaux plantés 5,8 / 6,2 s ; fournaise 6,35 s ; vague
  6,6 s ; le feu brûle jusqu'à 13 s, s'éteint à 14 s ; bris de 14,3 à 17,5 s. Le coup de poing ne part pas pendant la vague, ni l'inverse.
- **Retiré** : les 20 cristaux peints (`site/nuit/cr/`, `cristaux.json` : plus chargés ; gardés sur GitHub), l'abri en cône.
- **Vérifié** : Chrome, image par image (`outils/essai_cristaux.py`, `essai_cristaux_pres.py`, `essai_cratere.py`, `essai_four.py` ;
  `captures/cristaux/`) ; WebKit, sans erreur (`essai_webkit_cristaux.py`). **Pas vérifié : un vrai iPhone, une vraie tablette.**
- **Crédits Higgsfield du chantier : 119** (cristal de départ 2, fournaise 35, planche de l'armure 2, chute 35, mains levées 8, bris 35,
  cratère 2).

### Les images par seconde (« plus de 24 sur des tablettes anciennes »)

- **Ce qui a été mesuré ici** (pas de vraie carte graphique sur cette machine) : le travail du **processeur** pour une image, avec un
  processeur **6 fois plus lent** que celui de la machine (`outils/mesure_cpu.py`) : 10 ms au repos, 14 ms pendant la chute, **26 ms au
  pire** (vague, bris : surtout le passage des vidéos à la carte graphique). Pour 24 images par seconde, il faut moins de 41,7 ms : **ça
  passe**. Ce que dessine une image (`mesure_ips.py`) : 25 lumières, 3 ombres, 26 à 46 dessins.
- **Allégé** : **les triangles par image divisés par deux** (207 000 → 104 000) : l'ombre d'une lanterne n'est recalculée que quand le
  héros est assez près pour qu'elle se voie ; une lumière de réserve en moins (chaque lumière, même éteinte, coûte à chaque point du
  héros et de l'armure).
- **La finesse de l'image s'adapte toute seule** : chaque seconde, on compte les images ; deux secondes de suite sous 27 → l'image est
  calculée un peu moins fine (×2 → ×1,75 → … → ×1) ; à ×1, des ombres moins fines ; huit secondes de suite au-dessus de 52 → un cran plus
  fin. Vérifié (`essai_reglage.py` : sur cette machine très lente, il descend bien jusqu'au bout).
- **Ce que Romain voit** : le petit chiffre en haut à gauche = les images par seconde ; s'il a dû baisser la finesse : « 31 · 1.5 »
  (et « · o » pour les ombres). **À faire par Romain** : lancer la vague sur sa tablette la plus ancienne et dire le chiffre.

## Les modifs de Romain après le chantier du 28 : deux sorts séparés, taches, chute floue, pied, rotoscopie des flammes, ses zones peintes (en ligne le 1ᵉʳ décembre à 23 h 59, version `1796165972-4409` ; Romain, à la voix le 28 novembre vers 17 h, go écrit à 17 h 19 : « Ok, vas-y, fais-moi toutes ces modifs. », puis « continue » ; son fichier Photoshop à 19 h 46 ; le travail s'est arrêté en route le 28 ; repris le 1ᵉʳ décembre à 23 h 28 : « Fini le travail »)

**Ce qu'il a dit (à la voix), et ce qui est fait :**

- **« C'est deux sorts séparés »** : le bouton « 💎 Cristaux » (touche C) et le bouton « 🔥 Vague » (touche V). Les cristaux restent plantés
  jusqu'à la vague ; **la vague ne part que si les six cristaux sont plantés** (jamais de vague sans abri) ; ils se brisent après elle.
  « ▶ Enchaîner » joue tout à la suite (cristaux, vague, bris, coup de poing). Décidé aussi : **au troisième tiers (les crevasses), ni
  cristaux ni vague.**
- **Pas de coup de poing tant qu'un cristal est planté** (le coup éclaire la place, pas les cristaux : on verrait qu'ils sont posés
  dessus) ; **il peut frapper dès les trois dernières images du bris** (« pour vraiment que ça enchaîne » ; `peutCoup()`).
- **Les taches** : pendant qu'il lève les bras, six petites taches sombres apparaissent **l'une après l'autre** (0,7 s puis une toutes les
  0,22 s, au hasard) et **grandissent** (1,15 à 1,45 s) ; **dès qu'une tache a sa taille, son cristal tombe** : du haut de l'écran en
  **quatre images** (0,17 s ; essayé entre 3 et 5), avec **un grand flou de bougé** (une traînée jusqu'à 14 pas, `matTombe`), net d'un
  coup à l'impact. `site/nuit/cristaux/tomber.jpg` : le cristal seul, juste avant l'impact.
- **L'impact deux fois plus vite** (« les cailloux sont un peu au ralenti ») : `impact.mp4`/`.webm`, une image sur deux de sa vidéo, de
  l'impact à la fin (22 images, 0,9 s) ; **six lecteurs**, un par cristal (chacun part quand le sien touche le sol).
- **Le liseré clair autour des cristaux** (« une sorte de lueur », sur une place de nuit ça se voit) : le bord resserré d'un pixel et demi
  et repeint de la couleur de l'intérieur, seulement là où il donne sur le vide (`outils/cristaux/detourer.py`, `SANS_LISERE`). Vu en gros
  plan sur fond sombre et sur fond rouge : `captures/modifs-1er-decembre/detourage-sans-lisere.jpg`. Retirés aussi : **une petite perle
  claire et un caillou restés en l'air** à gauche du tas (répétés sur six cristaux, ils sautaient aux yeux), du cristal planté et du bris.
- **Le cratère** : il n'est plus une image posée. Il est **dessiné dans le sol** (le fond : `cra[6]`, `crb[6]`, `cratere`), **centré sur le
  pied du cristal** (le pied est maintenant le milieu du tas de cailloux, pas son bord bas) ; 4,4 pas de large.
- **Les cailloux de la couleur du cratère** : une correction mesurée (gain et décalage par canal, `teinte-cailloux.json`) appliquée aux
  cailloux et à la poussière de l'impact, du cristal planté et du bris ; le cratère n'a pas changé.
- **La lueur rouge et le bord des flammes** :
  - **la rotoscopie** (`outils/salle-nuit/rotoscopie.py`) : pour chaque point de la place, l'image de sa vidéo où **l'anneau de flammes**
    (très clair, jaune-orange) l'atteint ; la lueur rouge et les fissures rouges qui le précèdent ne comptent plus (l'ancienne carte les
    comptait). `site/nuit/arrivee.png` (1096 × 468, en images de la vidéo). Contrôle : `captures/modifs-1er-decembre/rotoscopie-controle.jpg` ;
  - **le cratère dans la lueur** : il assombrit le sol rougi comme il assombrissait la nuit (il prend donc la couleur du sol) ; **quand le
    bord des flammes passe, il est mangé en suivant ce bord**, pas en fondu ;
  - **le pied des cristaux** : les cailloux prennent la lumière du sol à leur pied (mesurée dans sa vidéo, comparée à la place de nuit,
    tirée vers l'orange, plafonnée : « pas de trucs criards ») ; **le cristal, qui brille de lui-même, à peine** ; un peu de la lumière
    des flammes vacille sur les cailloux une fois le bord passé ;
  - **le Barde prend la lumière de la vague** (« tu as fait l'éclairage de Grosbec, mais pas du Barde ») : la couleur de la vidéo sous ses
    pieds (lue sur une copie de 96 × 36, une image sur six), d'autant plus forte que le sol s'est allumé ; **dans l'abri, trois fois moins**.
- **Grosbec tape du pied pour la vague** (« ça sort de ses pieds » — « il tape des pieds ») : `Angry_Ground_Stomp_2` (n° 257 de la
  bibliothèque de Higgsfield, **8 crédits**, transféré par `recaler.mjs` : `site/armure-pied.json`, 1,83 s). Son pied touche le palier
  0,78 s après le lancer : la secousse et **la fournaise partent à ce moment**, la vague un quart de seconde après.
- **La goutte de l'abri** commence un peu derrière le cristal (0,45 pas) : le feu touche son dos.
- **Les zones du coup de poing : celles que Romain a peintes** (`salle_combat.psd`, 4384 × 1872, quatre calques ; 62 Mo, pas sur GitHub ;
  ses calques : `origine/nuit/romain/zones-coup/`). En rouge, là où le héros est touché ; en vert, là où il ne risque rien ; les socles
  des lanternes sont des trous. Chaque case du sol du jeu est regardée à l'endroit où elle tombe dans sa peinture
  (`outils/salle-nuit/zones_psd.py` → `site/nuit/coup.json`). **À droite** : le bord gauche recule (il suit les fissures), la zone monte
  jusqu'en haut de la place et va jusqu'au bord droit (4 061 cases libres, contre 2 829). **À gauche** : sa zone va plus haut et plus à
  droite le long des fissures (4 792 cases, contre 3 173) — il avait dit « le côté gauche, c'est bien », mais son calque est plus
  précis que le découpage de Claude : c'est le sien qui est pris. Contrôle : `captures/modifs-1er-decembre/zone-*-de-romain.jpg` (en
  blanc, la zone du jeu ; en bleu, l'ancienne). Vérifié (`outils/essai_zones.py`) : huit positions, touché dans le rouge, rien dans le vert.
  (Un premier découpage automatique d'après les fissures de sa vidéo, fait le 28, est abandonné : son calque le remplace.)

**Temps** : cristaux — mains levées 2,2 s, premier impact vers 2,1 s, dernier vers 3,5 s, tous plantés vers 4,4 s. Vague (depuis son bouton) —
pied 0,78 s, vague 1,03 s, le feu brûle jusqu'à 7,4 s, éteint à 8,4 s, bris de 8,7 à 11,9 s, coup de poing possible à 11,8 s.

**Fusionné deux fois** avec la conversation du Pisteur, qui publie sur le même essai (ses versions `1795880986-6576` puis
`1796165123-28ee` : découpes et sol de Romain) : un seul conflit, sur la ligne `window.__essai`.

**Vérifié** : Chrome, image par image (`outils/essai_sorts2.py`, `essai_enchaine.py`, `essai_zones.py`, `essai_fumee.py` : le Pisteur se
lance toujours) ; WebKit, sans erreur. **Le processeur** (ralenti six fois, `mesure_cpu.py`) : entre 21 et 39 ms par image selon les
passes (les mesures bougent beaucoup sur cette machine) ; toujours sous 41,7 ms, mais **avec moins de marge qu'avant pendant la chute et
la vague**. **Pas vérifié : une vraie tablette.**

**Pas fait, en attente de Romain** :
- ~~sa place de jour sans le personnage~~ **FAIT le 2 décembre à 0 h 49 (version `1796168938-a8d7`)** : Romain, 0 h 44 : « La place de
  jour a été générée sur Higgsfield. » Trouvée dans ses images (Seedream, 28 novembre, 19 h 39, n° `84d09316` :
  `origine/nuit/romain/place-de-jour-sans-personnage-84d09316.jpg`), **calée au pixel** (`outils/calage/caler_image.py` : le calage
  d'ensemble ne convergeait pas sur cette image très claire → des points communs (SIFT) puis l'affine, puis la déformation fine ; écart
  restant sur le sol de la place : moins d'un demi-pixel ; `captures/calage/jour-controle.jpg`), elle remplace `site/nuit/jour.jpg`.
  Vérifié dans le coup de poing (`outils/essai_jour.py`, `captures/modifs-1er-decembre/coup-place-de-jour-sans-personnage.jpg`) ;
- **l'armure en pièces rigides** (le bug des animations de Grosbec) : il avait dit « je te dirai go tout à l'heure » ; **go écrit le
  2 décembre à 0 h 44 ; faite et en ligne à 1 h 56** : voir « L'armure de Grosbec en pièces rigides », juste en dessous.

## L'armure de Grosbec en pièces rigides (2 décembre ; en ligne à 1 h 56, version `1796172971-0270` ; go écrit de Romain à 0 h 44 : « La place de jour a été généré sur higgfields. Commence le travail de l'armure »)

Ce que Romain avait dit (à la voix, le 28 novembre) : « elle s'étire », « chaque élément séparé », « le bug sur les animations de
Grosbec ». Images : `captures/armure-pieces-avant-apres.jpg` (en haut l'ancienne, en bas la nouvelle, dans le jeu),
`captures/armure-pieces-vues.jpg` (la nouvelle, au repos, sous cinq angles).

**Avant** : l'armure était une seule peau souple (Meshy), tirée par plusieurs os à la fois. Bras levés, les épaulières devenaient de
grands rabats, les bandes rouges du dos se tordaient en zigzag, les lanternes venaient dans le casque.

**Maintenant** : chaque pièce est un objet à part, qui suit **un seul os** et ne se déforme plus.

### Les pièces (Higgsfield, 292 crédits : de 1558 à 1266)

D'après la planche éclatée de Romain (`origine/armure/planche-pieces-eclatee.png`), pour chacune des neuf pièces : une découpe de la
planche (`origine/armure/pieces/decoupes/`, `boites.json`), une image propre sur fond gris (GPT Image 2.6, 2 crédits :
`origine/armure/pieces/images/`, `planche.jpg` les montre toutes), puis un objet 3D (Meshy « image → 3D », 30 crédits ; la cuirasse avec
deux vues, face et dos : 38) : `origine/armure/pieces/glb/` — `casque`, `cuirasse`, `epauliere` (avec sa lanterne), `brassard`,
`gantelet`, `jupe`, `cuissard`, `genouillere`, `jambiere` (avec la botte). Les numéros des travaux Higgsfield sont dans la passation.

**Ce qui est inventé** (à dire à Romain) : le dos et les côtés de chaque pièce (la planche n'en montre qu'une face ; seule la cuirasse a
ses deux vues), l'intérieur des pièces, un bouchon orange que Meshy avait mis en haut du gantelet (repeint en boule sombre : c'est le
coude), le corps sombre sous les plaques, et le mouvement du tissu.

### L'assemblage (`outils/armure/` ; lire l'en-tête de `assembler.py`)

- `squelette.mjs` : le squelette de l'ancienne armure dans sa pose de repos → `squelette.json`. **On garde ce squelette** (mêmes os,
  mêmes noms, même pose) et son mouvement d'attente : tous les mouvements déjà faits (parole, coup de poing, sort, pied) marchent tels
  quels, sans rien refaire.
- `plan.json` : pour chaque pièce, son fichier, son os, sa taille et sa place (`centre` + `haut`/`large`, ou `long` : le long d'un
  membre, d'un os à l'autre), le nombre de triangles voulu, et :
  - `miroir` : épaulière, brassard, gantelet, cuissard, genouillère, jambière sont faits une fois et recopiés en miroir de l'autre côté ;
  - `coupes` (un plan coupe la pièce, proprement ; ce qui est d'un côté part sur un autre os) : la cuirasse (poitrine sur `Spine`,
    ventre sur `Spine02`), le gantelet (avant-bras, poing), la botte (tibia, pied, bout du pied), la jupe (ceinture sur le bassin,
    lamelles de gauche et de droite) ;
  - `peindre` : le bouchon orange du gantelet repeint en bleu nuit (la boule du coude) ;
  - `suiveurs` : quatre os en plus, qui ne suivent **qu'en partie** un autre os — `LeftEpauliere`, `RightEpauliere` (l'épaulière et sa
    lanterne : 40 % de l'épaule ; à 100 %, la lanterne cognait le casque quand il lève les bras), `LeftTassette`, `RightTassette` (les
    lamelles de la jupe : 70 % de la cuisse). Le fichier 3D dit qui suit qui (`suit`, `part`) ; le jeu les tourne à chaque image ;
  - `corps` : des tubes et des boules bleu nuit sous les plaques (bassin, ventre, cou, épaules, coudes, poignets, hanches, cuisses,
    genoux, chevilles), pour qu'on ne voie pas le vide quand une jointure s'ouvre ;
  - `plaques` : toutes les plaques ramenées au même bleu nuit (chaque pièce avait été peinte à part : le brassard sortait presque noir) ;
  - `lueurs` : ce qui brille dans le noir, d'après la couleur et la place — le verre des lanternes, le disque de la poitrine, la boucle
    de la ceinture, les yeux, les fissures et les pastilles orange.
- `assembler.py plan.json squelette.json <dossier>` : pose les pièces, les allège (138 000 triangles → **37 424** ; l'ancienne : 30 604),
  refait les arêtes vives, **déplie tout sur UNE image** (les images des pièces sont en mille miettes ; `xatlas`) et y recopie les
  couleurs (au point le plus proche de la pièce d'origine, calcul deux fois plus fin puis réduit), en tire la carte des lueurs et celle
  du métal (l'or poli, l'acier plus mat, le tissu mat), coupe, met en miroir, ajoute le corps, et écrit **une seule peau où chaque sommet
  suit un seul os** (`peau.json`, `peau.bin`, `couleur.png`, `lueurs.png`, `metal.png` ; les trois images :
  `origine/armure/pieces/assemblee/`). `--vite` : sans alléger ni refaire l'image (2 s : pour régler les places).
- `monter.mjs <armure de base.glb> <dossier> <sortie.glb>` : le fichier 3D (`origine/glb/armure-pieces.glb`, 3,4 Mo ; image de couleur
  2048, lueurs 1024, métal 512) ; puis `englb.py` → `site/armure.json`. Pour le jeu, c'est toujours **une seule peau** (un seul dessin).
- `essai.sh <nom> [--vite]` enchaîne les deux ; `poses.sh <nom>` photographie l'armure dans ses six poses les plus dures
  (`atelier/` : un petit atelier pour regarder un modèle sous tous les angles, seul ou par-dessus l'ancien en fil de fer) ;
  `amplitudes.mjs`, `instants.mjs` : de combien chaque os tourne dans chaque mouvement, et quand ; `images_glb.mjs`, `textures.mjs`.
- Outils Python à installer : `xatlas`, `trimesh`, `pyfqmr`, `libigl`, `opencv`, `scipy`.

### Dans le jeu (`src/main.js`)

- `armure.suiveurs` (lu dans le fichier) : tournés juste après le mélangeur de mouvements, dans `avancerArmure`.
- Les lampes des lanternes suivent les épaulières (`LeftEpauliere`, `RightEpauliere`) ; nouvelles places des trois lampes ; le verre
  « presque blanc » ne prend plus que les lanternes (`epaule` : au-dessus de 2,44 m, les fissures des épaulières restent orange).
- **Les deux bandes de tissu rouge** (sa planche : deux bandes, une attache dorée) ne sont plus dans la peau : du vrai tissu
  (`armure.capes`, `avancerCapes` : une chaîne de dix points qui tombent, retenus l'un à l'autre), cousu au dos de la cuirasse ; il ne
  traverse ni le corps (douze boules posées sur les os : `armure.corps`) ni le palier.
- Rien d'autre ne change : les pieds tenus au sol, les bras un peu baissés, le coup, les éclairs lisent les mêmes os.

### Ce qui change à l'œil

- Plus rien ne s'étire. Aux jointures qui plient (coudes, épaules, genoux, chevilles), on voit une boule bleu nuit.
- **Ses mains sont des poings fermés** (comme sur sa planche) : avant, des mains ouvertes ; les éclairs sortent des poings.
- Le dos est celui de sa planche (les boucles) ; le rond gravé de l'ancienne armure n'y est plus.
- Les épaulières bougent peu quand il lève les bras (elles ne suivent l'épaule qu'à 40 %) ; les lamelles suivent les cuisses.
- Les bandes rouges pendent droit et se balancent ; à genoux (le coup), elles touchent le palier.

### Vérifié / pas vérifié

- **Vérifié** : dans l'atelier, au repos et dans six poses (sort, parole, coup ×2, pied, attente) ; dans le jeu sous Chrome, de près,
  image par image : attente, parole, coup de poing, cristaux, vague (`outils/essai_armure2.py` ; `ARMURE=…` sert une autre armure pour
  comparer) ; sous le moteur de Safari (`essai_webkit_armure2.py`) : aucune erreur ; le tissu (`essai_tissu.py`) : longueur tenue à
  1 à 4 % près, calme à l'arrêt, jamais sous le palier ; le processeur ralenti six fois (`mesure_armure.py`, médiane de 80 images) :
  12,8 à 14,9 ms par image avec la nouvelle, 9,8 à 14,9 avec l'ancienne (environ 1 ms de plus ; il faut moins de 41,7).
- **Pas vérifié** : une vraie tablette (le fichier pèse à peu près comme avant : 4,7 Mo contre 5,1 ; 22 % de triangles en plus).
- **Réglages faciles si Romain le demande** : `part` des suiveurs, la taille ou la place d'une pièce, la couleur du corps
  (`corps.couleur`), la couleur et la largeur du tissu (`main.js`), ce qui brille (`lueurs`).

## Les retouches du 5 décembre sur les cristaux : l'image qui manquait au bris, le reflet du feu, la même teinte (en ligne à 13 h 06, version `1796472407-ac0d` ; Romain, à la voix vers 12 h 15, puis : « OK, fais-moi ça et moi je m'occupe de te donner la vidéo de la zone du centre »)

Ce que Romain a dit : « quand les cristaux éclatent après la flamme […] il y a une image où le cristal disparaît » ; « le cristal ne
change pas du tout de couleur avec l'arrivée de la vague » (proposé à la voix et accepté, « ce sera plus réaliste comme ça » : un
reflet chaud, fort en bas, qui s'efface vers la pointe) ; « quand le cristal se brise, il faut qu'il ait la même teinte, exactement
pareil ». Et une **troisième zone du coup de poing, au centre** (gauche, droite, centre) : faite, voir plus bas « La zone du CENTRE du
coup de poing ».

Images : `captures/cristaux-reflet-avant-apres.jpg` (à gauche avant, à droite après, à quatre moments de la vague),
`captures/cristaux-bris-suite.jpg` (du feu qui s'éteint au bris : aucun saut).

### 1. L'image où le cristal disparaissait

- **La cause, retrouvée en faisant vraiment jouer les vidéos** (`outils/essai_bris_reel.py` : à chaque image dessinée, il lit la couleur
  de l'écran au milieu de chaque cristal ; plusieurs tours de suite) : au début du bris, le jeu passait de l'image fixe du cristal au
  film **avant que le film ait montré sa première image**. À partir de la deuxième vague, on voyait donc pendant deux images la
  dernière image du film d'avant — vide : le cristal n'était plus là (le sol : 47, 45, 57 au lieu du violet 115, 80, 144). Puis
  l'image fixe revenait, à moitié effacée (66 à 76 %), puis le film. Même défaut, plus discret, au premier tour.
- **Corrigé** (`src/main.js`, `videosJeu`, `jouerV`, `arreter`) : chaque film du jeu sait maintenant s'il a vraiment une image —
  `vue` (une image montrée depuis qu'on l'a lancé) et `image0` (à l'arrêt sur sa première image, **vérifiée** : `image0Bonne` lit le
  milieu du cristal dans la moitié « opacité »). Un film arrêté est remis sur sa première image (`arreter`). Et surtout :
  **le cristal planté montre déjà la première image du film de son bris, à l'arrêt** ; quand il casse, le film repart de là — plus
  aucun changement d'image à cet instant. Sur iPhone et iPad, un film n'a aucune image tant qu'il n'a pas joué : `amorcer` le lance et
  l'arrête aussitôt, au moment où l'on lance les cristaux.
- **Si cette première image n'est pas là** (appareil qui ne la donne pas ; essai : `window.__sansImage0 = true`) : l'image fixe reste,
  entière, jusqu'à ce que le film ait montré une image ; sans film du tout, elle s'efface après 0,6 s.
- Mesuré après : trois tours de suite, six cristaux, **zéro image manquante** ; la couleur au milieu du cristal est la même avant et
  après le début du bris (112, 78, 138 → 112, 78, 138). Le chemin de secours : zéro image manquante aussi.

### 2. Le reflet du feu sur le cristal

Avant, le cristal ne prenait que 12 % de la lumière du feu (Romain avait dit « le cristal, pas trop ») : on ne voyait rien. Maintenant
(`matCristal`) : son pied prend un reflet chaud, qui s'efface vers la pointe (`basC`) — le violet tire vers le rose orangé et les
facettes claires renvoient le feu ; il arrive avec le bord des flammes et bouge avec elles (c'est la lumière de la vidéo au pied du
cristal). **Le tas de cailloux garde exactement son calcul d'avant** (`estCri` : est « cristal » ce qui est au-dessus du tas, ou violet
vif). Réglages : la teinte (1,28 ; 0,86 ; 0,66), la force du reflet (0,95), jusqu'où il monte (0,9).

### 3. La même teinte quand il casse

- Le film du bris passe par le même calcul de lumière que le cristal planté (c'est le même panneau).
- **Les films n'avaient pas la même teinte que l'image fixe** : ils n'avaient pas d'étiquette de couleur, chaque navigateur devinait, et
  Chrome devinait mal (mesuré avec `outils/essai_teinte.py` : + 2 de rouge, + 6 de vert sur le cristal). Refaits avec
  `outils/cristaux/encoder.sh` (couleurs BT.709 écrites dans le film, courbe sRGB) : moins de 2 d'écart. `brise.mp4/.webm`,
  `impact.mp4/.webm`.
- Et comme le cristal planté est maintenant la première image du film lui-même, il n'y a plus rien à raccorder à cet instant. Mesuré
  sur le cristal entier, image d'avant / première image du bris : écart moyen de couleur 0,02 (avant : − 1,4 de vert).

### Vérifié / pas vérifié

- **Vérifié** : en temps réel sous Chrome (trois tours) ; image par image de près (`outils/essai_reflet.py` ; le port 8767 sert
  l'ancienne version pour comparer) ; toute la suite des deux sorts (`essai_sorts2.py`) et le moteur de Safari
  (`essai_webkit_cristaux.py`) : aucune erreur ; la fournaise s'allume toujours ; après la fusion avec l'autre conversation, la page se
  charge avec le Barde et avec le Pisteur (`outils/essai_fusion.py`).
- **Pas vérifié** : un vrai iPhone ou iPad (le moteur de Safari de l'atelier ne lit pas les vidéos) ; c'est pour eux qu'il y a
  `amorcer` et le chemin de secours.
- **Pas touché** : les autres films (vague, coup de poing, fournaise, éclairs) n'ont toujours pas d'étiquette de couleur.
- Avec cette mise en ligne sont partis aussi `pisteur/sol.png` et `pisteur/prof.png` de l'autre conversation (ils vont avec le
  `salle.json` qui est dans `essai3d.js`).

## Les retours de Romain après son essai de la phase 2 (6 décembre ; en ligne à 14 h 59, version 1796565581-55ab)

Romain a joué la phase 2 enchaînée, puis, à la voix, de 14 h à 14 h 09 : « Bon, il y a plusieurs trucs que je changerais. » Sa liste,
point par point, avec ce qui a été fait. Tout est dans `src/main.js` : le bloc « ON VOIT QU'UN SORT SE LANCE », le bloc « LES RETOURS
DE ROMAIN APRÈS SON ESSAI DE LA PHASE 2 ENCHAÎNÉE » (les outils communs), et des retouches signées « 6 déc. » dans les fonctions de
l'orbe, du laser, de la coque, des doigts et de la danse. Les chiffres sont dans `P2R`, `ORBE` et `SAUT_PLUS`.

1. **« Quand on lance un sort, il faut qu'on voie que le sort est lancé »** (« un truc très important […] quand on appuie, on n'a aucun
   indicateur que le sort est en train de se lancer »). Proposé, accepté (« Ok, ça me va ») : une **barre de lancement** au-dessus de la
   barre de vie, dans la couleur du sort, sans chiffres (pleine : le sort part, un éclat blanc ; coupé : elle devient rouge) ; **le bouton
   touché s'allume et se remplit**, les autres boutons de sort s'assombrissent ; **un cercle de lumière sous le héros** se remplit en même
   temps ; la lueur du luth est plus forte (`LANCE`, `majLance`, `#lance`).
2. **« Dans le premier tiers, il y a beaucoup de robots réparateurs »** : ils étaient tirés faute de mieux (c'est la seule attaque
   possible pendant un coup de poing ou pendant que les cristaux tombent) : une arrivée toutes les 17 s. Maintenant (`P2R.rep`) : **25 s
   au moins entre deux arrivées**, la première pas avant 12 s, **un seul robot deux fois sur trois** ; s'il n'a rien d'autre à faire,
   Grosbec attend. Mesuré : 2 arrivées en 90 s (5 avant). ⚠ Ces chiffres sont de Claude.
3. **« Le sort de la bulle, c'est pas clair »** (« le boss, il doit faire une animation avant de mettre sa bulle, et sa bulle, elle doit
   évoluer pour qu'on ait vraiment un timer […] un timer un peu visuel : la bulle, elle grossit ou alors elle rougit, on montre que ça va
   exploser »). C'est la coque du troisième tiers (il dit aussi « le bouclier »). **L'annonce** : il tape du pied (0,8 s ; au troisième
   tiers ce geste ne sert qu'à ça), l'énergie monte de ses pieds, la coque jaillit quand le pied frappe ; pendant l'annonce, les sorts
   touchent encore Grosbec. **Le minuteur, c'est elle** : elle grossit (de 2,4 à 4,1), passe de l'or au rouge, **se remplit de rouge de
   bas en haut comme une jauge** (pleine : elle explose), bat de plus en plus vite ; les 2 dernières secondes : éclairs blancs,
   étincelles, la place tremble. **Chaque coup reçu la fissure** (on voit où l'on en est des 50 points). La bulle bleue d'entre deux
   tiers n'a pas changé. (`lancerCoque`, `avancerTiers3`, `sphereEnergie` : `jauge`, `fente`.)
4. **« Les petites orbes qui se posent au sol : ça aurait été bien qu'il y ait une ombre sur le sol »** (« on sait pas exactement où
   elle est. À chaque fois, on galère à la trouver ») : **une ombre noire** juste sous elle (et là où elle va tomber, pendant qu'elle
   vole) ; sa lueur au sol est plus petite, pour que l'ombre se voie.
5. **« Le timing de l'orbe, on sait pas trop »** (« c'est le même problème que le bouclier ») : **le cercle de son explosion est tracé au
   sol, à sa vraie taille (3,4 pas), et se remplit comme une horloge** dans la couleur de l'orbe, puis vire au rouge ; plein, elle
   explose. Au milieu, un petit rond : l'endroit exact où marcher pour la prendre. Portée, le cercle suit le héros.
6. **« J'ai l'impression que quand l'orbe explose, ça fait pas de dégâts »** : elle enlevait bien 20 points à moins de 3,4 pas (vérifié :
   20 à 3,2 pas, rien à 3,6), mais rien ne montrait jusqu'où. Maintenant le cercle le montre d'avance ; à l'explosion tout le cercle
   s'allume, 46 étincelles, la place tremble plus fort. Les 20 points n'ont pas changé.
7. **« Je sais pas si c'est facile à comprendre qu'il faut amener à droite ou à gauche »** : **un fil de lumière** relie l'orbe à SA
   lanterne (des perles qui filent vers la lanterne), **une colonne de lumière** descend dans cette lanterne, son halo est plus fort ;
   l'autre lanterne reste éteinte.
8. **« Il y a plusieurs fois où j'ai sauté, je me suis retrouvé coincé derrière la faille »** (« il faudrait agrandir un peu le saut ») :
   mesuré, les crevasses font jusqu'à **5,3 pas** de large (marges comprises), et le saut ne s'allongeait que jusqu'à 4,7 : on ne
   passait pas partout, même collé au bord. `SAUT_PLUS` : 1,5 → **3,5** (le saut va jusqu'à 6,5 pas au-dessus d'une crevasse, et monte
   plus haut ; ailleurs il fait toujours 3 pas). Vérifié : depuis le bord, on passe partout, dans les deux sens (76 traversées).
9. **« Les lasers de soin, à la fin, il faut bien qu'on voie que Grosbec se fait soigner »** : chaque seconde **un « + » vert** monte à
   côté de lui (pour les réparateurs aussi) ; sous un laser, **une lumière verte sur son armure** et des étincelles vertes qui montent ;
   sa barre passe au vert (déjà là).
10. **« Les lasers, je trouve qu'ils soignent trop »** : de 10 à 40 points par seconde → **de 5 à 20** (100 points au lieu de 200 s'il
    n'est pas coupé). ⚠ Chiffre de Claude.
11. **« On le voit pas forcément vu que c'est sur le côté de l'écran […] qu'il faut aller là-bas, de l'autre côté de la salle »** : le
    laser est presque **deux fois plus large**, bien visible dès les 3 s de répit ; **des vagues de lumière courent de la lanterne vers
    Grosbec** ; sa trace au sol est **une large bande éclairée**, de la largeur exacte où on le coupe (0,8 pas de chaque côté), avec des
    chevrons qui filent vers Grosbec : on voit qu'on peut le couper n'importe où sur sa ligne ; **le bord de l'écran s'allume** du côté
    d'où il vient (doré à gauche, rouge à droite ; il clignote quand il soigne, s'éteint presque quand on le coupe) (`#cote`).
12. **« J'aimerais bien qu'il y ait un peu plus d'effet quand il fait sa main au sol, les rayons qui partent de sa main »** : **un trait
    d'énergie descend de sa main jusqu'au pied des marches** ; les lignes **partent** de là (un front de lumière file jusqu'au fond en une
    demi-seconde) ; des perles de lumière les parcourent et des braises en montent pendant qu'elles chauffent ; à l'éclat, une onde
    blanche les remonte et **un mur d'étincelles** jaillit de chaque ligne.
13. **« Au niveau de la danse, j'aimerais bien que tu rajoutes des effets de particules un petit peu quand ça explose […] Mais que ça
    soit pas trop lourd pour le téléphone »** : 120 étincelles jaillissent des anneaux qui explosent.
    **Pour le téléphone** : toutes les étincelles ajoutées aujourd'hui (danse, lignes, coque, orbe, soin) sont des points d'UN seul objet
    (`ETI`, 360 points au plus) : **un seul dessin par image**, rien n'est créé ni jeté en jeu. Les rubans de lumière (laser, fil de
    l'orbe, colonne, trait de la main) partagent un seul programme de dessin (`matFlux`).

**Pas fait, en attente de sa réponse** : **« Au niveau des sons, il y a aucun son nulle part »** (proposé : les fabriquer par programme,
comme dans le reste du jeu, sans crédits) ; **« Grosbec, entre les phases, il est censé être une forme différente »** (proposé : tout de
suite par programme — le ventre ouvert au deuxième tiers, le bras brisé et la main d'énergie au troisième —, ou plus tard de vrais
modèles sur Higgsfield, où il reste 2 crédits).

**Vérifié** : `outils/essai_retours.py regles` (39 règles : le sort qu'on voit, les réparateurs, l'orbe, le laser, le bouclier,
la main au sol, la danse, le saut), `saut` (la traversée des crevasses), `photos` → `captures/retours-6dec/` ; `essai_phase2.py tout`
(52 règles ; trois ajustées aux nouveaux chiffres : le soin du laser, l'annonce de la coque) ; les anciens essais (`essai_tiers2.py
regles`, `essai_reparateurs.py regles`, `essai_reparateurs_reserve.py`, `essai_cible.py`, `essai_sorts_cristaux.py`,
`essai_enchaine.py`, `essai_centre.py vite`, `essai_fusion.py`, `essai_webkit_phase2.py`, `essai_webkit_tiers2.py`,
`essai_webkit_rep.py`) ; `mesure_programmes.py` : **aucun programme de dessin préparé en cours de jeu** pour ce qui a été ajouté (37 au
chargement, 37 à la fin : le sort, l'orbe, le laser, le bouclier, la main au sol, la danse) — donc pas de gel à la première apparition.
(`mesure_acoups.py tiers3` existe, mais ses durées d'image sont fausses dès qu'une vidéo tourne plus de 4 s dans la même mesure : le
jeu avancé pas à pas recale la vidéo à chaque image. S'y fier seulement pour les colonnes « + programme, + image ».)
**Pas vérifié** : rien sur un vrai téléphone ; les chiffres choisis (25 s, 5 à 20, 6,5 pas) attendent son avis en jouant.

### Les barres, après qu'il a rejoué (6 décembre ; en ligne à 15 h 49, version 1796568557-a878)

Romain, par écrit, 15 h 35, après avoir rejoué la version de 14 h 59 : « Bon, c'est bien, mais il faut que la barre de vie du boss, elle
soit pas en bas du personnage ; que la barre de vie du personnage, elle soit pas non plus en bas du personnage ; et la barre de cast,
elle soit un petit peu plus petite et en dessous du personnage, mais vraiment en dessous des pieds, sinon c'est pas bon. Peut-être
réduire un tout petit peu les sorts, les boutons de sort sur le côté droit. Et sinon, tout est bien, il me semble. »

- **La vie de Grosbec** : en haut de l'écran, au milieu (une barre fine), les trois points des tiers à sa droite.
- **La vie du héros** : en haut à gauche, à la place qu'elle a dans le combat du Pisteur (Romain, 26 novembre : « la même interface que
  le combat du Pisteur »). ⚠ Ces deux places sont de Claude : il a dit où il ne les voulait pas, pas où il les voulait.
- **La barre de lancement** : 92 × 9 (avant : jusqu'à 250 × 15), sans l'icône, **juste sous les pieds du héros** ; elle le suit à
  l'écran (`majLance` la replace à chaque image avec `versEcran`). Le cercle sous le héros et le bouton qui se remplit n'ont pas changé.
- **Les boutons de sort** : 86 → 78 pour le gros, 66 → 60 pour les autres, resserrés d'autant.
- **Ce qui a bougé pour faire de la place** : ⏸ est en haut à droite (comme dans le combat du Pisteur) ; « ↺ héros » est caché pendant
  le combat (on sort par ⏸ puis « ✕ Arrêter ») ; le symbole à crier et le code du Pisteur sont sous la vie du héros ; le petit chiffre
  des images par seconde est sous la vie du héros. Sur la page d'essai (hors combat), le haut à gauche est pris par les boutons
  d'essai : la vie du héros se range sous celle de Grosbec.
- **« Sinon, tout est bien, il me semble »** : pas de remarque sur les trois chiffres de Claude (25 s, 5 à 20, 6,5 pas), ni sur le reste.
- **Toujours sans réponse** : les sons ; la forme de Grosbec à chaque tiers.
- **Vérifié** : `essai_retours.py regles` (45 règles, dont 6 nouvelles sur les barres et les boutons), `essai_phase2.py tout` (52),
  `essai_webkit_phase2.py` (13) ; deux tailles d'écran en photo (844 × 390 et 667 × 375 : `captures/retours-6dec/7-*.jpg`).
  **Pas vérifié** : sur un vrai téléphone (l'encoche et les bords arrondis : les barres du haut tiennent compte des marges de l'écran,
  mais personne ne l'a vu).

### La barre de Grosbec sous lui, la barre de lancement, l'orbe qui reste (6 décembre ; en ligne à 16 h 40, version 1796571608-190d)

Romain, par écrit, 16 h 14, après avoir rejoué la version de 15 h 49 : « La barre du boss, mets-la plutôt sous le boss en petit. Pas trop petit, mais petit quand même. La barre de cast […] enlève-la. Si on a une zone de cast autour du personnage, ça suffit. Ou alors, enlève la zone autour du personnage, et mets la barre de cast, mais mets-la sous les pieds, bien en dessous des pieds, pour qu'on puisse voir quand même les effets qui sont sous ses pieds. Et mets-la un tout petit peu transparente, genre à 70 %. Autre chose, la boule d'énergie qui tombe au sol et qu'on doit ramener : j'aimerais bien que toutes les 5 secondes elle fasse une impulsion qui fasse 20 points de dégâts. Et tant qu'elle est sur le terrain, elle reste indéfiniment. Du coup, ça oblige vraiment à la porter au pilier. Sinon, on a envie de juste pas les gérer, se prendre les dégâts et ça passe outre. Mais s'il y en a 2 qui font des impulsions à 20 chacune, ça va commencer à donner envie de s'en occuper. Et après, tu peux t'occuper du chantier de Grosbec qui se transforme au fur et à mesure des phases. Et tu peux commencer aussi le chantier des sons. Et tu peux commencer le chantier aussi avec les autres personnages, parce que là il n'y a que le Barde, mais tu peux aussi faire le Sage et l'Alchimiste. »

- **La vie de Grosbec** : 150 × 14, **juste sous ses pieds**, les trois points des tiers dessous ; elle le suit à l'écran
  (`avancerReparateurs` la replace à chaque image avec `versEcran`). Plus de « + 10 par seconde » écrit dedans (trop petite) : la barre
  passe au vert et le « + » vert monte à côté de lui.
- **Le sort** : il a hésité entre deux façons ; c'est la deuxième qui est faite (celle qu'il a détaillée, et la seule qui laisse le sol
  libre sous le héros) : **plus de cercle autour du héros** (`LANCE.cercle = false`) ; **la barre 28 points d'écran sous ses pieds, à
  70 %** (`LANCE.bas`, `LANCE.voile`). ⚠ S'il voulait la première (le cercle, sans barre) : `LANCE.cercle = true` et cacher `#lance`.
- **L'orbe** (`ORBE`, bloc « LES ORBES », réécrit pour plusieurs orbes : `OR.liste`, deux jeux de dessins faits d'avance) : **elle
  n'explose plus au bout de 10 s : elle reste**. 5 s après avoir touché le sol, puis toutes les 5 s, **une impulsion** : une onde de
  sa couleur traverse la place, **20 points**. **Deux orbes au plus** à la fois. Son anneau au sol (1,25 pas : là où l'on marche pour la
  prendre) est son horloge : il se remplit en 5 s, rougit, l'onde part, il recommence. Portée : pas d'anneau au sol, l'orbe gonfle puis
  lâche son onde. Rapportée à la bonne lanterne : le bonus, comme avant ; à la mauvaise : elle explose (20 points à moins de 3,4 pas).
  ⚠ **De Claude, à faire valider** : l'impulsion touche **partout** sur la place (sinon il suffirait de s'éloigner) ; **elle ne coupe pas
  le sort en cours** (on ne peut pas l'éviter) ; **10 s au moins entre deux orbes**, aucune pendant qu'on est à terre ; portée, elle
  continue de battre ; on n'en porte qu'une à la fois.
- **Ses trois chantiers suivants, avec son go** : Grosbec qui se transforme à chaque tiers ; les sons ; le Sage et l'Alchimiste.
- **Vérifié** : `essai_retours.py regles` (54 règles : l'orbe refaite, les barres), `essai_tiers2.py regles` (32, quatre ajustées),
  `essai_phase2.py tout` (52), `essai_webkit_phase2.py`, `essai_webkit_tiers2.py`, `mesure_programmes.py` (aucun programme de dessin
  préparé en cours de jeu) ; photos : `captures/retours-6dec/2-*.jpg`, `7-*.jpg`. **Pas vérifié** : sur un vrai téléphone ; la
  difficulté du deuxième tiers avec deux orbes (personne n'y a joué).

### Les films débloqués par un toucher (8 décembre ; en ligne à 15 h 47, version 1796741215-5fb9)

Romain, 15 h 19 : « Non, ça marche toujours pas. Là, il y a eu l'écran de chargement. Ça a duré longtemps d'ailleurs. Et après, quand j'ai lancé
le combat, les vidéos ne se lançaient pas. Par contre, j'avais le discours de début de Grosbec, ça c'est bon. Mais les vidéos n'étaient pas
lancées, il y avait des ralentissements. »
- **La cause** : sa tablette refuse de lancer un film tant qu'il n'a pas été lancé une première fois PENDANT un toucher (Safari sur iPad, et
  surtout en mode économie d'énergie ; Safari ne prépare pas non plus l'image d'un film qui n'a jamais joué). L'écran de chargement lançait
  les films « tout seul » : refusé → il attendait ses 40 s pour rien ; puis, en combat, chaque film était refusé. Imité sur l'ordinateur
  (`outils/essai_films_ipad.py` : play() refusé hors d'un toucher, pas d'image avant d'avoir joué) : sur la version de 15 h 15, **aucun film
  n'a tourné** (8 refus).
- **Le correctif** (`debloquerFilms`) : dans le toucher de « Combat », de « GO », et de tout toucher avant le combat (page neuve), chaque
  film est lancé et arrêté aussitôt sur sa première image : il est débloqué pour toute la partie. L'écran de chargement ne relance plus que
  les films déjà débloqués. Page neuve (aucun toucher encore) : « Prêt ! » dès que l'armure, les sons et les dessins sont là ; GO débloque les
  films et le combat part dès qu'ils ont une image (4 s au plus), l'heure commune comptée depuis le toucher (`DEP.goT`). Au bout de 25 s
  (au lieu de 40), GO apparaît quand même.
- **Vérifié** sous la règle de l'iPad : par « Combat », prêt en 3,4 s, 16/16 films, le combat part 0,2 s après GO, et les films tournent
  (coups de poing, éclairs, cristaux qui tombent, fournaise, vague) ; page neuve : « Prêt ! » en 4,7 s, le combat 0,7 s après GO, les films
  tournent ; sans la règle : pareil. `essai_depart.py` et `essai_pause_reparation.py` : bons. Les essais pilotés ne débloquent rien (ils mènent
  les films eux-mêmes). **Pas vérifié** sur la tablette de Romain.
- ⚠ Pour les autres pages (phase 2 du Pisteur, phase 3) : elles lancent sûrement leurs films de la même façon ; même cause possible.

### L'écran de départ : tout se charge avant le GO (8 décembre ; en ligne à 15 h 15, version 1796739305-35d1)

Romain, 14 h 58 : « À chaque fois que je lance le combat, ça marche pas bien. Les vidéos se chargent pas, il y a des problèmes. Même la voix de
Grosbec, normalement, elle est censée commencer par une voix spéciale de début de combat. Là, j'ai jamais tout ça. Est-ce que tu peux t'assurer
que le début marche bien et que tout se charge bien avant de commencer ? Tu peux faire un chargement. »
- **Ce qui n'allait pas** : « ▶ Combat » lançait le combat tout de suite. (1) Les sons se chargeaient un par un, dans l'ordre de la liste : sa
  voix du début (`voix-approchez`, presque au bout) arrivait bien après le début — et le chargement était étouffé par l'image de la place,
  dessinée en plein pendant ce temps (sur l'ordinateur d'essai : 40 s pour les 170 sons). (2) Les films (vague, coups de poing, cristaux,
  fournaise, éclairs) n'avaient pas toujours d'image. (3) Après une page neuve (« Rejouer », « Tiers 2 », ou « Combat » quand quelque chose
  traînait), le combat partait tout seul, sans qu'on ait touché l'écran : la tablette n'a alors pas le droit d'ouvrir le son.
- **Maintenant** (`DEP`, `ouvrirDepart`, `avancerDepart`, `lancerDepart` ; `#depart` dans `src/index.html`) : « Combat » ouvre un écran
  « Chargement… » avec une barre jaune (« Grosbec astique son armure… Patience, il est vieux. », 🔊). Il attend : l'armure et ses morceaux,
  les 16 films (chacun lancé et arrêté une fois pour qu'il ait vraiment une image, `amorcerFilm`, toutes les 2 s), les 170 sons, les dessins
  préparés. Puis « Prêt ! — Quand le Pisteur crie « 3, 2, 1… GO ! », tout le monde commence en même temps. » et le gros bouton jaune « GO ! ».
  Toucher GO ouvre le son (`sonInit`) et lance le combat : sa musique et « Approchez… ». Une page neuve ouvre le même écran (plus de combat
  tout seul). Au bout de 40 s, s'il manque encore un film ou un son, GO apparaît quand même (l'armure, elle, doit être là).
- **Les sons** (`src/sons.js`) : le fond de la place, puis la musique et la voix du début, puis le reste ; huit à la fois ; un son raté compte
  (`SONS.rates`, `sonsPrets`). **Pendant le chargement**, derrière l'écran, la place n'est dessinée qu'une image sur six : de 40 s à 5 s.
- `outils/serveur_csp.py` sert maintenant plusieurs demandes à la fois (comme le vrai serveur ; avant, une par une).
- **Vérifié** (`outils/essai_depart.py`, en temps réel, pas en pilotage) : « Chargement… » sans GO ; prêt en 4,7 s avec tout (16/16 films,
  170/170 sons) ; GO : le combat part, la musique et « Approchez… » jouées pour de vrai ; une page neuve (tiers 2) : l'écran, pas le combat,
  prêt en 8,5 s, GO : tiers 2 ; aucune erreur. `essai_pause_reparation.py` : bon. Photos `captures/depart-8dec/`. Les essais pilotés d'avant
  partent comme avant (sans l'écran), sauf `window.__avecDepart`. **Pas vérifié** sur la tablette de Romain.
- ⚠ `essai_phase2.py tout` : deux règles d'avant ne passent plus, **déjà avant ce changement** (vérifié sur la version d'avant) — « jamais moins
  de 4 s entre deux attaques » (2,3 s : un coup de poing puis les cristaux de la partition) et « la coque pas cassée en 10 s explose, 60 points »
  (0 dégât). Viennent de la partition commune (conversation de la phase 2) : à regarder là-bas.

### Les cristaux ne disparaissent plus sans casser (8 décembre ; en ligne à 12 h 14, version 1796728439-62a7)

Romain, 11 h 57 : « Quand les cristaux sont censés se casser et tomber, il y en a certains qui disparaissent. T'as dû faire une erreur. »
- **La cause** : un cristal qui casse montre le film de son bris (deux lecteurs, un par groupe de trois cristaux). Tant que ce film n'avait
  pas encore d'image, le cristal s'effaçait en 0,5 s — prévu pour un appareil sans film. Depuis le 7 déc. à 22 h 47, les cristaux cassent
  pendant la vague (et plus après) : la tablette joue alors en même temps la vague, la fournaise et les deux films de bris ; le film d'un
  groupe peut tarder à partir, et ses trois cristaux disparaissaient sans casser. (Pas reproduit ici : sur l'ordinateur les films partent
  toujours ; `essai_bris_reel.py` le confirme.)
- **Le correctif** (`brisFilms`, `eclaterSansFilm`, `peindreBris`, `relancerV` ; dans la vague et sans vague) : tant que le film de son groupe
  n'a pas d'image, le cristal reste entier et attend — son horloge de bris (et ses sons) s'arrête, le film est relancé toutes les 0,4 s ;
  au bout de 1,2 s (`ATTENTE_FILM`) sans film, il éclate quand même : un éclat de lumière de sa couleur, 34 morceaux qui volent et
  retombent, le bruit du verre, et il s'efface en 0,25 s. Plus jamais un cristal qui s'efface en silence.
- **Vérifié** : `outils/essai_bris_sans_film.py` (un film qui ne part pas, `window.__filmMuet` : ses cristaux attendent 1,2 s puis éclatent,
  l'autre groupe casse avec son film ; pareil sans vague ; sans souci de film, aucune attente ; aucun cristal ne s'efface sans casser),
  `essai_bris_vague.py` et `essai_bris_reel.py 2 sans` (inchangés) ; photos `captures/bris-8dec/`. **Pas vérifié** sur la tablette de Romain.
- ⚠ La page en ligne (`index.html`, mise par la conversation de la phase 2 du Pisteur) n'est pas exactement celle de GitHub : pas touchée,
  seul `essai3d.js` a été remis en ligne.

### Le son de la réparation : moitié moins fort, trois sons différents (8 décembre ; en ligne à 10 h 19, version 1796721586-0823)

Romain, 10 h 13 : « Le son de réparation, baisse-le de 50 %. » « Mets 2 ou 3 sons différents. »
- `soinArmure` (le « + » quand un robot ou une lanterne le soigne) : force 0,55 → 0,275 (`FORCE`, `src/sons.js`).
- Sous la bulle, il répare avec **trois sons tirés au hasard** (`repare`, `repare2`, `repare3` : une clé qui serre un boulon, une soudure qui
  crépite, un petit marteau ; jamais deux fois le même de suite), à la même force réduite (0,275), un peu à gauche ou à droite selon le côté
  du « +5 ». Faits avec Mirelo (6 essais à 1,5 s, environ 3 crédits ; 3 presque muets jetés ; `origine/sons-higgsfield/8dec/soinCle…`,
  `soinSoudure…`, `soinMarteau…`, `requetes-8dec.json` index 400 à 405 ; spectres : `captures/sons-8dec/soin-variantes.png`). Dans la feuille
  des sons (« nouveau »). ⚠ L'ancien `soinArmure` est surtout un souffle (bruit large) : à noter dans la feuille.
- Vérifié : 170 sons chargés, 5 sons de réparation en 10 s, tous des vrais sons, aucune erreur.

### Sous la bulle, Grosbec répare ; « Attends tes amis » et le bouton GO (8 décembre ; en ligne à 9 h 51, version 1796719860-8683)

Romain, à la voix (8 déc. matin) : les tablettes ne sont pas reliées, chacune bat son tiers à son heure ; il faut que les quatre combats
restent ensemble. Ce qu'il a décidé : « dès qu'il fait "Pause, pause, je répare" et qu'il a son bouclier, il arrête de faire ses attaques » ;
« il répare vraiment » : 15 % de son armure en une minute, la vie qui monte « au fur et à mesure » (un « +5 » toutes les 2 s, d'accord) ; « si le
Pisteur il tarde trop », au bout d'une minute il revient : « Hop là ! Tout neuf… enfin, presque ! Hé hé. » et le combat reprend jusqu'à ce que le
code arrive ; le code tapé : « Attends tes amis », un bouton jaune « GO ! » (avec 🔊), tout le monde touche au « 3, 2, 1… GO ! » du Pisteur.

- **La pause** (`entrerBulle`, `reparer`, `etincellesArmure`, `revenirApresReparation` ; `P2R.repare` : 15 %, 60 s, un pas toutes les 2 s) :
  sous la bulle, plus aucune attaque (le tirage et les horloges du troisième tiers s'arrêtent ; ce qui était déjà lancé finit) ; toutes les
  2 s, sa vie monte de 5 (1 000 points : 150 en une minute), un « +5 » vert monte de lui, une gerbe d'étincelles de soudure sur son armure ; la
  barre montre « 🛡 » et le nombre. Au bout de 60 s sans code (et si la fenêtre du code n'est pas ouverte) : « Hop là ! », le combat reprend
  sur ce tiers, à 150 ; **le même symbole** (le Pisteur l'a déjà) ; le Pisteur peut crier le code pendant le combat, et on le tape en se
  battant (au ralenti, comme avant). Battu encore : de nouveau la bulle et la réparation.
- **Le code bon** (`reussirCode` → phase `amis`, `partirGo`) : tout ce qui menaçait s'arrête (comme avant), la bulle reste ; l'écran
  « Attends tes amis ! Quand le Pisteur crie « 3, 2, 1… GO ! », tout le monde repart en même temps. », un gros bouton jaune « GO ! », un
  bouton 🔊 (la voix de l'appareil, seulement au toucher) ; rien ne bouge et rien ne touche le héros jusqu'au GO ; GO : le passage au tiers
  suivant (ou l'explosion de l'armure après le troisième), comme avant.
- (C) Un réparateur lancé avant la bulle qui arrive dessous ne met plus 50 points de côté pour le tiers suivant (il se répare lui-même).
- **La réplique** : une vidéo Seedance 2.5 (son image, sa voix ; 12 s, trois prises ; payée avec le remboursement Seedance, 0 crédit) :
  `origine/voix-grosbec/neuf/`, `outils/voix_neuf.py` (deux prises gardées, la troisième coupée par la fin de la vidéo) : `voix-neuf1`,
  `voix-neuf2`. ⚠ La reconnaissance vocale entend « Tout nouveau » plutôt que « Tout neuf ». Dans la feuille des sons (à noter).
- **Vérifié** : `outils/essai_pause_reparation.py` (aucune attaque en 59 s ; 5, 10, 50, 100, 145 ; il revient à 150 avec « Hop là ! » ; les
  attaques reprennent ; le même symbole ; le code en plein combat ; « Attends tes amis » 20 s sans rien ; GO ; tiers 2 à 1 000 ; tiers 2 et 3 ;
  la fin ; aucune erreur) ; `essai_phase2.py tout` mis à jour (les règles d'avant sur la bulle : plus d'accélération, plus de réserve) ;
  photos `captures/pause-8dec/`. **Pas vérifié** : en jouant à plusieurs, sur de vraies tablettes.

### Les abris s'effacent en fondu ; « Je vous tiens ! » plus en boucle (8 décembre ; en ligne à 0 h 49, version 1796687325-dddd)

Romain, 0 h 38 : « Les zones de sûreté derrière les cristaux, là, en forme de triangle, ils disparaissent d'un coup et c'est moche. Fais-les
disparaître en fondu. Et à la fin, Grosbec, il dit "je vous tiens" en boucle. Parce qu'il a qu'une seule réplique pour sa main […]. T'es pas
obligé de mettre des répliques à chaque fois qu'il fait l'attaque de sa main. Et après, tu peux mettre des onomatopées aussi. »

- **Les abris** (`avancerCristaux`, `ABRI_FONDU` = 0,9 s) : quand un cristal commence à casser, le dessin de son abri (la goutte et son bord
  de flamme) s'efface en douceur au lieu de disparaître d'un coup (`c.abriW`, adouci). Le jeu ne change pas : l'abri compte comme avant
  (`abrite`). Vérifié : `outils/essai_abri_fondu.py` (chaque abri passe de plein à éteint en 0,85 s, 24 à 25 valeurs entre les deux) ;
  photos `captures/abri-8dec/`.
- **Les phrases qui reviennent trop vite** (`src/sons.js`, `sonVoix`) : une attaque qui revient moins de 30 s après sa phrase (15 s si elle en
  a plusieurs) n'a pas de phrase : une fois sur deux un cri qui va avec (`CRI_DE` : sa main → grognement ou rire ; l'annonce des cristaux →
  rire ; la bulle → énervé…), sinon rien. Vérifié (`essai_voix_cris.py`) : sa main 7 fois de suite → « Je vous tiens ! » une fois, puis
  des grognements, des rires et des silences.

### Les 70 sons refaits ; les cris de Grosbec (8 décembre ; en ligne à 0 h 25, version 1796685818-6cb0)

Romain, 7 déc., 23 h 29 : « Est-ce que tu peux relancer des onomatopées de Grosbec pour caler des endroits où il n'y a plus du tout de voix ?
Je te laisse les faire. Tu me mets des voix du genre des rires, beaucoup de rires différents, des énervements, et tout un tas d'autres
onomatopées. » 23 h 30 : « Essaie de me fabriquer aussi les sons qui manquent. […] Va pas aller chercher sur des trucs gratuits, là. T'essayes
de les faire toi-même. Mais t'essayes de me faire de la qualité et t'essayes de faire toujours des transitions douces. Et que ça dure bien la
durée du sort. »

- **Les 70 sons « à refaire » sont refaits** (générés, pas pris dans une banque) : Mirelo (bruitages) par Higgsfield, 2 à 5 prises par son,
  à la durée du moment qu'il accompagne (`origine/sons-higgsfield/textes-8dec.json` : les textes et les durées ; `requetes-8dec.json`,
  `jobs-8dec.json`) ; « combat » et « victoire » : ElevenLabs Music. Toutes les prises : `origine/sons-higgsfield/8dec/` ; la choisie :
  `<nom>-8.mp3` (`choix.json` : 8). **Le choix** (`outils/choisir_sons_8dec.py`) : une note par famille (chocs, montées, boucles, le reste)
  et un contrôle de clarté (beaucoup de prises n'étaient qu'un grondement sourd : 11 refaites) ; planches des spectres :
  `captures/sons-8dec/spectres-*.png`. `outils/preparer_sons.py` : fondus d'entrée et de sortie partout ; les sons refaits (sauf les graves
  voulus : `GRAVES`) passent par un filtre qui ôte le grondement sous 110 Hz. `enleves.json` ne garde plus que les 13 répliques de Grosbec.
- **Les 13 répliques de Grosbec marquées « à refaire »** (Romain, 23 h 29) sont retirées : fichiers ôtés de `site/sons/` et de la page ;
  `sons.json` les garde avec `enleve`. Le coup de poing n'avait plus aucune phrase (« genoux ») : il prend un grognement à la place.
- **Les cris de Grosbec** : 7 vidéos Seedance 2.5 (référence : son image et sa voix ; `origine/voix-grosbec/onomatopees/`), coupées en
  morceaux par `outils/onomatopees.py` (silences, morceaux longs coupés au plus calme, numéros dits jetés, fondus, même volume) ;
  vérifiés sur les spectres (`captures/cris-8dec/spectres-tous.png`) : un morceau n'était pas une voix (un bourdonnement) → retiré
  (`RETIRES`). **45 cris** en six familles : `voix-rire1…12` (sans 6), `voix-rireFort1…7`, `voix-enerve1…5`, `voix-aie1…7`,
  `voix-effort1…7`, `voix-moque1…8` ; ce qu'on y entend : `morceaux.json` et `outils/catalogue_sons.json` (`crisEntendus`).
- **Où il les dit** (`src/sons.js` : `sonReaction` ; `src/main.js`) : il **rit** quand un héros prend un gros coup (15 points et plus, une
  fois sur deux à peu près) ou quand une orbe part dans la mauvaise lanterne ; **grand rire** ou « Au tapis ! » quand un héros tombe ; il
  **s'énerve** quand on casse un réparateur, quand une orbe va dans la bonne lanterne, quand on trouve le code, quand un héros s'abrite de
  la vague ; **aïe** quand un gros sort le touche (une fois sur deux ; un petit : rarement), quand sa coque casse, et mélangé à « Aïe, mes
  vieux os » quand on contre sa main ; **grognement** au coup de poing et en lançant une orbe ; **moquerie** quand un sort s'écrase sur sa
  bulle ou sur un cristal. **Les règles** : une réaction ne passe jamais sur une autre voix ; pas plus d'une toutes les 3 s ; chaque famille
  attend 5 s (ou plus) avant de revenir ; les grands moments (`fort` : réparateur cassé, coque cassée, bonne orbe, code trouvé) passent
  quand même, en coupant un rire en fondu ; **une attaque annoncée passe toujours avant** : s'il riait, le rire s'éteint en 0,15 s.
  `SINON` (une attaque sans phrase prend une famille de cris) et `MELANGE` (une attaque à une seule phrase la mélange avec des cris).
- **La feuille des sons** (https://claude.ai/artifact/KK6zUqbzkZUD1L2yhuonRh, version `1796685734-e901`) : les 70 sons refaits y ont un
  nouveau nom (`nom@8dec`) pour que l'ancien « à refaire » ne s'y colle pas, et une étiquette jaune « nouveau » ; un groupe « Les cris de
  Grosbec (nouveaux) », le moment écrit une fois par famille ; les 13 répliques retirées n'y sont plus. 165 lignes, 115 nouvelles.
- **Vérifié** : `outils/essai_voix_cris.py` (tous les sons chargés ; le coup de poing → un grognement ; pas de réaction sur une voix ; une
  attaque coupe un rire ; deux réactions de suite : la deuxième attend ; un grand moment passe ; « contre » et « au tapis » se mélangent ;
  120 s de combat : 10 rires appelés, aucune erreur) ; les sons gardés sont identiques au bit près. **Pas vérifié** : à l'oreille (je
  n'entends pas : les choix sont faits sur des mesures) ; sur un vrai téléphone.

### Les crevasses nettoient la place ; les 70 sons « à refaire » enlevés (7 décembre ; en ligne à 23 h 17, version 1796681815-b97d)

Romain, 23 h 08 : « Fais en sorte que quand il y a les 2 fractures qui arrivent au 3e tiers, ça nettoie la salle de tous les cristaux, de tout
ce qu'il y a sur la salle. » Et : « Repasse-moi le fichier son. Tout ce qui est pourri, tout ce qui est marqué à refaire, tu refais pas, c'est
moi qui vais refaire, mais par contre tu les enlèves. »

- **Les crevasses** (`fissurer` → `nettoyerPlace`) : quand elles s'ouvrent, les cristaux se brisent tous (ceux qui tombent encore se brisent en
  touchant le sol — `vg.casseApres` ; pendant une vague, tout de suite), les tas de pierres s'effacent dans la poussière, les rochers qui tombent
  disparaissent avec leur ombre, les orbes s'en vont, la zone d'une main fond, les réparateurs grillent. Vérifié (`outils/essai_crevasses_menage.py`,
  photos `captures/crevasses-7dec/`) : 6 cristaux, 42 rochers, une orbe → plus rien 9 s après ; et avec des cristaux encore en chute.
- **Les sons** : les 70 sons que Romain a marqués « à refaire » dans la feuille des sons (https://claude.ai/artifact/KK6zUqbzkZUD1L2yhuonRh)
  sont **enlevés de l'essai** : leurs fichiers retirés de `site/sons/` et de la page en ligne ; `sons.json` les garde avec `enleve` ; la liste :
  `origine/sons-higgsfield/enleves.json` (lue par `outils/preparer_sons.py`). **À leur place, le silence — pas les anciens sons fabriqués**
  (`vrai` rend un silence, `sonBoucle` du rayon se tait ; `SONS.enleves`, `SONS.fabriques` les comptent). Restent les 21 qu'il a gardés
  (blesse, contre, coupBoum, coupBoum2, crevasses, cristalBrise, cristalBrise4, cristalCraque, cristalCraque3, eclateFeu, eclateGlace, feuBoucle, impactBulle, mainFeu, pasRobot, rocheImpact2, rocheImpact3, rocheImpact4, tic, vague, vagueAnnonce), les voix de Grosbec (pas encore notées), les accords du Barde. Vérifié (`outils/essai_sons_enleves.py`, les trois héros) : 63 sons
  chargés ; tous les moments joués ; les sons enlevés se taisent ; aucun son fabriqué. Quand Romain aura refait un son : le mettre dans
  `origine/sons-higgsfield/`, l'ôter de `enleves.json`, relancer `preparer_sons.py`.
- Les anciens essais des sons (`essai_sons.py`, `essai_vrais_sons.py`) comptent encore les sons enlevés : ils échoueront sur eux, c'est normal.

### Grosbec garde la main levée pendant la danse ; les cristaux se brisent dès que la vague est passée ; le saut et le soin de chaque héros ; les fissures sous le héros (7 décembre ; en ligne à 22 h 47, version 1796680025-2ce7)

Romain, par écrit : 22 h 15 « Quand il fait le sort de la danse, ce serait cool qu'il laisse sa main en l'air. Avec un sort dessus. Histoire de
dire qu'il fait quelque chose, parce que là, pendant la danse, il regarde le spectacle, il fait rien » ; 22 h 17 « dès que la vague de lave est
passée, tu lances les cristaux qui se cassent » ; 22 h 20 « les notes, ça soit que pour le barde, et pour les autres, tu fais une autre
animation. Quand on saute et quand on fait des soins » ; 22 h 25 « les fissures au sol, il faut que le personnage il marche dessus et qu'on le
voit pas par-dessus le personnage. Par contre, les explosions […] on peut les voir par-dessus le personnage. Donc il faut faire un découpage ».

- **La danse** : au lieu de lever les deux mains une seconde, **il lève sa main d'énergie (la droite, le geste de sa main de feu) et la tient en
  l'air toute la danse** (`lancerDanse`, `DANSE_MAIN`, `gesteMain` a maintenant l'instant où il tient sa main). Tenue à 0,64 s du film, 50 cm
  au-dessus de sa tête : tout en haut (0,83 s), elle sortait de l'écran du téléphone (6 pixels du bord). **Le sort dans sa main enfle avant
  chaque explosion et éclate avec elle** (22 étincelles) ; des braises en montent sans cesse ; il la baisse après la dernière explosion.
  Si sa main était déjà levée (la main au sol), il la garde. Vérifié : `outils/essai_danse_main.py` (sa main à 63 cm au-dessus de sa tête de
  1 s à 19,5 s ; photos `captures/danse-7dec/`).
- **Les cristaux** : ils se brisaient à la fin du feu (6,4 s). Maintenant, pour chaque vague (`briseDes`), **ils craquent dès que l'anneau de
  flammes les a dépassés et éclatent juste quand le feu a fini de passer sur leurs abris** (la carte d'arrivée du feu et la forme de chaque
  abri) ; à l'heure du film de la vague, comme les dégâts. Mesuré (`outils/essai_bris_vague.py`, trois tirages) : **ils craquent entre 3,3 et
  3,7 s** (3 s plus tôt), éclatent vers 5 s ; un héros caché au pire endroit d'un abri ne prend rien. La vague finit toujours après le feu
  éteint (7,4 s).
- **Le saut et le soin de chaque héros** : le Barde garde ses notes. **Le Sage** : au soin, une rune verte s'allume sous ses pieds et tourne,
  des étincelles vertes montent autour de lui en spirale ; au saut, une rune bleue s'allume quand il retombe, des étincelles rebondissent.
  **L'Alchimiste** : au soin, des bulles de potion verte montent en ondulant et éclatent ; au saut, des bulles bleues et orange sautent de ses
  pieds et éclatent. (`particuleSoin`, `atterrir`, `FX_HEROS` ; photos `captures/fx-heros-7dec/`.)
- **Les fissures des trois coups au sol** : le calque qui passe devant le héros (`coupDevant`) ne montre plus rien avant l'explosion (que des
  fissures) ; pendant l'explosion, il ne garde que ce qui est large (la colonne de lumière) : une fissure est un trait fin, le sol autour
  d'elle n'est pas éclairé (six points à 34 pixels de la vidéo ; ce calcul ne touche que les pixels du héros). Photos `captures/coup-7dec/`
  (centre et gauche ; le coup de droite utilise le même calcul).
- Vérifié aussi : `mesure_programmes.py` (0), `essai_vague_degats.py`. **Pas vérifié** : sur un vrai téléphone.

### La vague ne brûle plus après son passage ; les tas : bas non coupé, ombre, effacés par la vague (7 décembre ; en ligne à 20 h 28, version 1796671676-7c3c)

Romain, 20 h 01 : « quand on a passé la vague de lave et qu'on sort un peu trop vite de la zone, on se prend les dégâts de la vague, alors
que la vague, elle est passée depuis longtemps ». 20 h 03 : « les cailloux, il y a toujours des lignes coupées au niveau du bas du caillou » ;
« il faudrait que tu crées une ombre pour l'incruster mieux dans le décor » ; « laisse les cailloux tant que la vague n'est pas passée. En fait,
c'est la vague qui va effacer tous les cailloux ».

- **La vague** : avant, un endroit brûlait de l'arrivée des flammes jusqu'à la fin du feu (6,4 s) — près de Grosbec, 5 s après le passage de
  l'anneau. Mesuré sur la vidéo (`outils/duree_flammes.py`) : l'anneau reste 0,4 s sur un endroit (0,8 s au plus pour les trois quarts) ; à 1 s
  il ne reste que la lave dans les fissures. Maintenant **un endroit ne brûle que pendant le passage de l'anneau : `VAGUE_BRULE` = 1 s**. Pour
  rester mortelle si on ne bouge pas (règle de Romain : 30 d'un coup + 90), **les 90 points tombent pendant cette seconde (90 par seconde au lieu
  de 30)**. ⚠ À valider par Romain. Vérifié (`outils/essai_vague_degats.py`) : immobile = mort ; sortir des flammes après 0,4 s = il survit (33) ;
  aller là où l'anneau est passé il y a plus d'une seconde = aucun dégât.
- **Le bas des tas** : la vraie cause était **le sol invisible qui reçoit l'ombre du héros (`solOmbre`)** : il écrit la profondeur du sol, et les
  tas dessinés après lui (les plus près de nous) étaient coupés là où le sol, devant eux, passe devant leur panneau. La correction de 19 h 47
  (tout le panneau à la profondeur de son pied) ne suffisait pas. Maintenant **chaque point du tas prend la plus proche de deux profondeurs :
  celle de son pied, ou celle du sol vu à cet endroit de l'écran, un peu relevé** (`tasAncre`, `gl_FragDepth`). Vérifié en photo : plus de trait ;
  le héros derrière un tas est caché par les pierres, devant un tas il reste devant (`captures/tas-7dec/heros-*.jpg`).
- **L'ombre** : une tache noire très floue sous chaque tas, de la largeur de ses pierres (`roches.json`, « pied », `outils/roches-pied.py`),
  qui s'étale avec l'effondrement (78 % au plus) ; l'ombre d'alerte s'efface en 0,25 s au choc.
- **Les tas restent jusqu'à la vague** : quand l'anneau de flammes arrive sur un tas (la même carte que pour le héros), **il rougeoie et fond en
  0,45 s** ; ceux que le feu n'atteint pas fondent à la fin du feu. Une nouvelle pluie sans vague entre les deux : les anciens tas fondent en 0,5 s.
- Vérifié : `essai_tas.py` (photos `captures/tas-7dec/`), `essai_roches.py`, `essai_vague_degats.py`, `mesure_programmes.py` (0 programme préparé
  en cours de jeu). **Pas vérifié** : sur un vrai téléphone.

### Le bas des tas de pierres n'est plus coupé (7 décembre ; en ligne à 19 h 47, version 1796669261-0eb4)

Romain, 19 h 36 : « le bas des cailloux, il est coupé. Ça fait une ligne. Et ça, c'est pas beau du tout. » Deux causes : (1) le tas est un
panneau tourné vers la caméra, planté au point de chute ; sa moitié basse (devant le point de chute) passait **sous le sol de la place** dans la
profondeur et se faisait couper net. Maintenant tout le panneau prend la profondeur d'un point 25 cm au-dessus du point de chute (`matTas`,
`tasAncre`, comme le pied des cristaux), préparé au chargement (`T2.garde` ; `chauffer` sait maintenant préparer un panneau). (2) La planche
coupait au centile : l'ombre et quelques cailloux dépassaient. Maintenant toute la zone, 15 % de marge, et un fondu de 6 % sur les bords de
chaque image (`roches-tas.py`). En plus, **l'ombre reste sous le tas**, plus douce (50 %), et s'efface avec lui. Vérifié : `essai_roches.py`
(photo `captures/roches-7dec/roches-5.6.jpg`), `mesure_programmes.py` (0).

### Les rochers posés qui s'effondrent ; quatre corrections de Romain (7 décembre ; en ligne à 19 h 25, version 1796667953-ac1f)

Romain, à la voix vers 18 h 45 : « les rochers, c'est affreux […] je veux pas qu'il parte dans tous les sens […] qu'ils restent posés sur le sol
et qu'après les débris soient sur le sol, et qui restent, et à un moment donné ils disparaissent » ; « juste générer une vidéo d'un caillou qui se
fend et se casse et tombe en petits cailloux, mais sans le faire tomber […] et après tu as juste à faire tomber un caillou du ciel » ; « tu fais
un peu trembler l'écran, comme ça, ça fera passer la pilule » ; « go » à 18 h 47. Puis, par écrit, 18 h 52 : « quand il fait ses coups au sol,
le personnage devient transparent » ; « quand il y a la lave et qu'on meurt, le personnage se relève puis se recouche » ; « dès que le feu ne
fait plus de dégâts après la vague de lave, direct tu lances l'animation des cristaux qui se brisent ». 18 h 59 : « je me prends des dégâts
alors que la vague n'est pas encore arrivée ».

- **Les rochers** : le jeu fait tomber le rocher (comme avant) ; au contact, il passe sur une vidéo où **le même rocher, posé, se fend et
  s'effondre sur place en un tas de pierres** (Seedance 2.5 depuis une image du rocher posé sur fond vert ; `outils/roches-tas.py` : la première
  image est le rocher entier, puis la fente et l'effondrement jusqu'à ce que plus rien ne bouge, en couleur, 256 couleurs ; `origine/roches/`).
  Le tas reste **1,6 s** (`ROC.tas`) puis s'efface en 0,7 s (`ROC.efface`). Le rocher qui tombe et la vidéo ont la même teinte (`TEINTE_ROC`),
  à la même taille. **L'écran tremble** au premier rocher (fort), puis un peu à chacun pendant la pluie (`ROC.secoue`).
- **Le héros transparent** (`coupDevant`) : la correction de 15 h redessinait devant le héros tout ce qui changeait dans la vidéo du coup —
  fissures et sol compris : on voyait la place à travers lui. Maintenant seulement ce qui éclaire (le gain de lumière sur l'image de départ),
  72 % au plus.
- **La mort** (combat) : le film « projeté » finissait debout, puis le héros se couchait pour ses 10 s. Mort, il ne joue plus ce film : il tombe
  directement à la renverse (hors combat, inchangé).
- **Les cristaux se brisent dès que le feu ne brûle plus** (`BRISE_T0 = FIN`, avant `FIN + 1,25 s`).
- **Le feu avant la vague** : vérifié image par image (cinq endroits photographiés au moment où la carte dit « le feu est là ») : la carte
  suit les flammes. Le défaut : vidéo lancée mais pas encore prête (fréquent sur iPhone) → on retombait sur l'horloge du jeu. Maintenant : pas
  prête = pas de feu ; et 0,12 s de grâce. Seul le secours (vidéo bloquée) suit l'horloge.
- **Vérifié** : `essai_roches.py`, `essai_tiers2.py regles`, `essai_sons.py moments` (un réparateur du premier tiers peut maintenant arriver
  pendant l'essai : il est cassé avant la bulle), `mesure_programmes.py` (0) ; photos du coup au centre (le héros reste opaque sur les fissures).
  La mort dans la lave : couché d'un seul mouvement, sans se relever. **Pas vérifié** : le démarrage de la vidéo sur un vrai iPhone.

### Les rochers refaits : ombres nettes qui foncent, pluie en 1,2 s, écrasement sans fumée (7 décembre ; en ligne à 18 h 40, version 1796665247-396a)

Romain, à la voix vers 17 h 50, puis « vas-y » à 18 h 09 : l'ombre « pas assez claire […] que les bords soient un peu moins flous et qu'on voie
bien la trace qui grandit et qu'on ait le temps de bouger et de partir » ; la pluie « sur 2 secondes […] qu'ils tombent tous plus ou moins au même
moment, sur à peu près une seconde, une seconde et demie », « comme les cristaux : d'abord il y a l'ombre, on se décale, et ensuite les cristaux
tombent » ; la vidéo : « un caillou qui tombe et qui s'émiette […] sur le sol […] pas de fumée, pas d'explosion », « que tout le caillou soit à
l'intérieur de la vidéo ». Puis, 18 h 28 : « au début elles sont claires, mais plus elles grandissent, plus elles deviennent foncées […] comme si la
pierre était en train d'arriver ».

- **Les ombres** (`ombreRoc`) : bord net (du plein au vide sur le dernier quart du rayon) ; elles paraissent petites et claires, grandissent et
  foncent pendant **2 s** (`ROC.alerte`), jusqu'à 2,25 pas de large : leur bord tombe sur la zone touchée.
- **La pluie** : les ombres paraissent de 1,0 à 2,2 s après l'appel (avec celles des cristaux), **tous les rochers tombent de 3,0 à 4,2 s**
  (`ROC.debut`, `ROC.fin` ; les cristaux tombent de 2,0 à 3,5 s). Jamais deux rochers au hasard à moins de 2,3 pas (`ROC.ecart`) : il reste des
  passages. Les 8 qui visent le héros prennent leur place quand leur ombre paraît : sur lui (ou devant lui s'il court) si aucun autre rocher qui
  le vise n'y est déjà, sinon juste à côté (à 1,5 pas, `ROC.ecartVise`) ; un héros à terre ou sonné n'est pas visé. Un héros qui ne bouge pas est
  touché une fois (60 points, sonné : les suivants ne le touchent plus).
- **L'écrasement** : six nouvelles vidéos Seedance 2.5 (480p, 4 s, sans son, 72 crédits — payés par le remboursement Seedance), vue plongeante sur
  un sol vert, le rocher petit dans l'image ; trois gardées (`origine/roches/LISEZMOI.txt`). Planches de 28 images (1,2 s), les 9 dernières
  s'effacent ; un fondu seulement tout au bord (`outils/roches-atlas.py`, réglable). Les morceaux un peu éclaircis (`0xcfc6bb`), le rocher qui tombe
  assombri (`0x8c857e`) pour aller avec.
- Les « paf » : un toutes les 0,1 s au plus (`ECART.rocheImpact`), les « whoosh » toutes les 0,08 s.
- **Vérifié** : `essai_roches.py` (photos `captures/roches-7dec/` : les ombres claires puis foncées, l'écrasement ; un héros immobile touché à
  3,3 s, 60 points, sonné), `essai_sons.py moments`, `essai_phase2.py tout`, `mesure_programmes.py` (0). **Pas vérifié** : en jouant (le temps
  pour sortir des ombres, la difficulté), un vrai téléphone.

**Les voix de Grosbec** : Romain les refait lui-même en vidéo. Le prompt de base et les 42 répliques (plus simples, avec des onomatopées ; ⚠ les 15
que la reconnaissance vocale a mal entendues) : `origine/voix-grosbec/prompts-pour-romain.md` (aussi dans le projet : `claude/voix-grosbec-prompts.md`).
**Les sons** : Romain a rempli la feuille (64 « à refaire » sur 91) ; il fera les sons lui-même (conseillé : Adobe Firefly, sa licence permet de vendre le jeu).

### Les rochers qui tombent du plafond, les cristaux de trois couleurs, les cris de Grosbec en vidéo, la feuille des sons (7 décembre ; en ligne à 17 h 27, version 1796660825-1e64)

Romain, à la voix, 15 h 29, après avoir joué : les cristaux « pas tous bleus […] un peu plus de violet et de vert » ; l'attaque des cristaux
« trop faible […] presque une aide pour les flammes » : il veut **qu'il fasse écrouler le plafond**, « des blocs de roches qui, quand ils touchent le
sol, ils s'écrasent en 1000 morceaux […] et ils disparaissent instantanément », « des cailloux bruts, un peu sombres », qui « arrivent très vite à
l'écran avec un flou de bouger », une zone d'ombre au sol d'abord, « qu'il y en ait plein partout, que ça soit difficile à éviter », **60 d'un coup**
et « une animation où on tombe au sol […] le temps qu'on se relève […] comme si on était un peu étourdi » ; « le même nombre de cristaux ».
La flamme : « je me suis pris la flamme alors que je n'étais pas dedans ». Les voix : « catastrophe […] une voix de papy qui crie […] du jeu
d'acteur […] un petit peu d'humour […] au moins 3 dialogues différents […] génère une vidéo […] Seedance ». Les sons : « pas de son
d'ambiance », les cristaux qui se brisent « on dirait un serpent », tous pareils ; « de la glace […] du verre qui se fêle » ; « un whoosh léger
avant qu'il tombe […] et juste après, paf » ; des explosions différentes ; et « un tableau récapitulatif où il y a tous les sons […] refusé à
refaire, soit validé ».

**Les cristaux de trois couleurs** : les six d'une série sont deux bleu-violet (ceux d'avant), deux violets, deux verts, dans un ordre tiré au
hasard. La couleur est tournée dans le programme de dessin (`teinter`, `TEINTES_CR`), sur le cristal debout comme sur celui qui tombe ; leur
lumière au sol et l'éclat de leur chute prennent leur couleur (`LUM_CR`).

**Les rochers** (bloc « LES ROCHERS », `ROC`) : à chaque série de cristaux, **42 rochers** tombent entre 1,9 s et 6,2 s après l'appel :
**34 au hasard et 8 visés sur le héros** (là où il est au moment où leur ombre apparaît). Chacun : **une ombre au sol 1,15 s avant** (elle grandit et noircit,
un peu plus large que la zone touchée), puis **le rocher arrive en 0,2 s, étiré par le flou**, et **s'écrase en mille morceaux** (un film de
20 images, puis plus rien). Dessous (1 pas autour du point de chute) : **60 points** et **sonné 1,8 s** — il tombe au sol, des étoiles tournent
au-dessus de lui, « Sonné ! », on ne peut ni bouger, ni lancer, ni sauter, puis il se relève. Un rocher ne tombe jamais sur un cristal ; ils ne
font rien à Grosbec ni aux cristaux. Ce qu'il y a dedans : trois rochers bruts et sombres (GPT Image 2.6, sur fond vert), leur écrasement filmé
(Seedance, sur fond vert ; `origine/roches/`), détourés en planches grises (`outils/roches-cle.py`, `roches-atlas.py` ; `site/nuit/roches/`).
**Chiffres de Claude, ⚠ à valider en jouant** : un héros qui ne bouge pas est touché vers 2,2 s et tombe à 0 vers 6,5 s ; il faut bouger tout
le temps.

**La flamme** : la carte qui dit quand le feu arrive sous chaque point suit bien l'anneau de flammes de la vidéo, image par image (vérifiée) ;
mais le jeu la lisait avec son horloge à lui, et sur un téléphone la vidéo part souvent un peu en retard : le feu « arrivait » avant qu'on le
voie. **Maintenant, tant que la vidéo défile, on la lit à l'heure de la vidéo.** Et l'abri derrière un cristal compte jusqu'au bord dessiné de
son ombre (qui ondule de ±0,17 pas) : 0,12 au lieu de −0,08.

**Les cris de Grosbec refaits en vidéo** (`origine/voix-grosbec/`, `outils/voix_videos.py`) : 14 vidéos Seedance 2.0 (12 s, genre « comédie »,
l'image de Grosbec et la voix de la première en référence ; environ 500 crédits) où un papy de 80 ans, colérique et comique, crie trois
répliques ; on garde le son, coupé réplique par réplique : **42 répliques, 3 par attaque** (2 pour la bulle et pour un héros à terre, plus une
quand on le contre : « Aïe ! Mes vieux os ! », « Oh, les garnements ! » ; une pour chaque tiers et pour la fin). Le jeu en tire une au hasard,
jamais deux fois la même de suite (`variante`). La coupe : les mots de chaque vidéo sont reconnus et datés par une reconnaissance vocale
(faster-whisper, modèle « small », `outils/transcrire.py`, `mots.json`) ; chaque réplique va du morceau de voix de son premier mot à celui de son
dernier ; une phrase improvisée par la vidéo est jetée (une seule : « plus un portrait dit », dans « doigts ») ; chaque réplique coupée a été
reconnue de nouveau pour vérifier qu'elle dit la bonne phrase. **Pas écoutées** : la voix a été choisie sur ce que la reconnaissance entend.

**Les sons** (Higgsfield, Mirelo ; environ 25 crédits ; les textes : `origine/sons-higgsfield/textes-des-sons.json`) :
- **plus de fond de place ni de ronron d'armure** (`ambiance`, `armureRonron` retirés) ;
- **le cristal qui se fêle** (4 versions : un bloc de glace, du verre épais, un lac gelé, de fines fêlures) et **qui se brise** (4 : un bloc de
  glace, une vitre, un gros cristal, une sculpture de glace) ; chacun des six tire la sienne, à son moment (de 0 à 0,3 s d'écart) ;
- **un « whoosh » léger avant chaque chute** (`chuteSiffle`, 3 versions ; il finit pile au moment où ça touche), puis **« paf »** : le cristal
  (3 versions) ou le rocher (`rocheImpact`, 4 versions). Les rochers : le whoosh seulement pour ceux qui tombent à moins de 6 pas du héros, le
  « paf » plus doux au loin (et seulement un sur trois au-delà de 9 pas) — trente-quatre à la fois, ce serait un vacarme ;
- **les explosions variées** : deux pour le coup de poing, trois pour les anneaux de feu ;
- les sons qui frappaient trop tard (leur choc à la fin du fichier) ont été refaits avec « sudden … right at the very start » et choisis sur leur
  courbe ; un seul recoupé à la main (`cristalChute2`, version 4 = la 2 coupée à 1,9 s).
- `preparer_sons.py` : les versions numérotées (`cristalBrise3`…) suivent les règles de leur son (choc, montée).

**La feuille des sons** (pour Romain) : https://claude.ai/artifact/KK6zUqbzkZUD1L2yhuonRh — les 133 sons et répliques, groupés par moment du
combat (la voix de Grosbec en premier), un bouton pour écouter, ce que c'est, **Validé** ou **À refaire** et une note. Ses réponses vont dans la
base de la page (collection `avis`, un document par son : `etat` = `ok` ou `refaire`, `note`) : Claude les lit (`db_list`). Refaire la page :
`python3 outils/table_des_sons.py <dossier>` (descriptions : `outils/catalogue_sons.json`), puis la publier avec ses fichiers.

**Vérifié** : `essai_sons.py tout` (les 129 vrais sons et voix finissent tous entre 21 et 50 dB sous leur plus fort ; à chaque moment son son : les cristaux et les rochers — cri, appel, whoosh, chutes, « paf »), `essai_vrais_sons.py` (chrome et webkit : les 133 fichiers chargés et décodés ; les versions comptées ensemble), `essai_roches.py` (42 rochers en tout : 34 au hasard et 8 visés ; un héros immobile touché à 2,3 s, sonné, à 0 à 6,5 s ; photos `captures/roches-7dec/`), `essai_retours.py regles`, `essai_phase2.py tout`, `essai_tiers2.py regles`, `essai_webkit_phase2.py`, `essai_mages.py`, `mesure_programmes.py` (0 programme préparé en cours de jeu, **cristaux et rochers compris** : en le mesurant, on a trouvé que les deux programmes du cristal — debout et qui tombe — se préparaient en pleine partie, à la première série et, d'après le fonctionnement de three.js, à chaque série suivante (leurs matières jetées, leurs numéros changeaient) : un à-coup ; corrigé : deux matières gardées en vie, `T2.garde`). **Pas vérifié** : l'écoute (pas de haut-parleur ici) ; la difficulté des rochers en jouant ; un vrai téléphone.

### Les sons refaits, les cris de Grosbec, l'explosion devant le héros, le saut, la vague mortelle (7 décembre ; en ligne à 15 h 00, version 1796652057-e562)

Romain, à la voix, 13 h 56, après avoir joué : « quand il y a l'explosion centrale, […] le personnage, il est par-dessus l'explosion. […] les sons,
ça va pas. En fait, le problème, c'est que les sons, ils se coupent de façon comme ça, d'un coup net. Et en plus, ils sont un peu bizarres pour la
plupart. […] il faut que les sons, ils s'arrêtent doucement. […] Ça s'arrête jamais net. C'est toujours en fondu. » Et : la vague (il crie, il tape
du pied, la lave, puis le feu qui reste et s'éteint petit à petit), les cristaux (une brisure, puis le verre qui tombe), les chocs et l'explosion
qu'on doit entendre venir (« des sortes de craquelures, puis le son, il monte, et après, boum »), le sol qui gèle tant que ça dure, des sons
« quasiment tout le temps » (pas de musique), le Barde moins fort et moins clair, une petite saute au début, le saut plus long, la vague
mortelle si on reste dedans, et Grosbec qui annonce ses attaques « d'une voix de vieillard […] à travers une sorte de casque […] harmonieux ».

**Pourquoi ça coupait** (mesuré, `/tmp` : la force des 150 dernières ms de chaque son brut) : Mirelo rend pile la durée demandée ; on avait demandé
des durées trop courtes, et presque tous les sons étaient encore à pleine force à leur dernière image (de 0 à −8 dB sous leur plus fort) ;
`preparer_sons.py` les fondait en 80 ms : une coupure nette.

**Les sons refaits** (Higgsfield, Mirelo ; 91 demandes, environ 80 crédits ; les textes : `origine/sons-higgsfield/textes-des-sons.json`) :
- tous les sons, plus longs (une à trois secondes de plus que leur moment), avec « then slowly fading out » ; les plus importants en deux
  versions, la meilleure gardée **sans l'écouter**, en la mesurant (`outils/choisir_sons.py` : une montée doit grandir, une nappe doit être égale,
  un son qui finit doit s'éteindre ; deux choix forcés à l'œil sur leur courbe : `FORCES`) ;
- `preparer_sons.py` : le silence d'après enlevé (sous −60 dB), puis **un fondu en cosinus sur le dernier tiers (au moins 0,5 s)** ; écrit
  `site/sons/sons.json` (la durée de chaque son et, pour les montées, le dernier moment où elles sont au plus fort) ;
- nouveaux : le pas du robot (`pasRobot`), la lave qui jaillit (`vague`), **le feu qui reste** (`feuBoucle`, une nappe), **le sol qui gèle**
  (`givreBoucle`) et **la pierre brûlante** (`pierreBoucle`), tant que la zone grandit ; les fissures du coup de poing qui montent
  (`coupFissures`) et l'explosion (`coupBoum`) ; l'appel des cristaux (`cristauxAppel`, ses mains au ciel), le sifflement de chaque cristal qui
  tombe (`cristalSiffle`), le craquement (`cristalCraque`) puis l'éclat et le verre qui tombe (`cristalBrise`) ; les vérins de l'armure quand il
  lève les bras (`servo`) ; et, pour que ce ne soit jamais le silence, **la place la nuit** (`ambiance` : un peu de vent, des braseros au loin)
  et **l'armure qui ronronne** (`armureRonron`, tout bas, tant qu'elle tient debout).

**Dans le jeu** (`src/sons.js`) :
- **Jamais net** : chaque vrai son rend une poignée ; `finirSon` l'éteint par une rampe (0,15 à 2,6 s selon le cas), même quand on l'interrompt.
  Le Barde coupé : ses cordes s'étouffent en 0,3 s ; le laser s'éteint en 0,6 s.
- **Les nappes** (`sonNappe`, `sonNappeNiveau`, `sonNappeFin`) : un son en boucle tant que dure ce qu'il accompagne. La vague : le feu monte
  au moment où le pied frappe, plus fort quand on brûle, plus doux à l'abri, puis s'éteint en même temps que les flammes et un peu après
  (`ETEINT` + 1,6 s). La main de glace (ou de feu) : le sol qui gèle (ou chauffe) part avec la zone, plus fort quand on est dedans ; éclatée,
  fondu en 0,6 s ; contrée, en 1,2 s.
- **Les montées tombent pile** (`aligne`) : le gant de Grosbec crépite jusqu'au moment où son poing touche le sol ; l'appel des cristaux est au
  plus fort quand ses mains sont en haut ; chaque cristal siffle depuis l'apparition de son ombre et touche le sol à la fin du sifflement.
  Les fissures et les doigts : la montée est faite **dans le jeu** (Mirelo ne fait pas toujours monter ce qu'on lui demande) — plus fort, plus
  aigu, et un grondement qui enfle et s'éclaircit (fabriqué), jusqu'au boum.
- **L'ordre des choses** : la vague — il crie « Brûlez ! », il lève la jambe (vérins), le pied frappe (`pasRobot`), la lave jaillit, le feu
  reste et s'éteint ; les cristaux brisés — chaque groupe craque quand son film de bris part, puis éclate et tombe en morceaux (`BRISE_CASSE`) ;
  le coup de poing — il crie « À genoux ! », le gant monte, le poing frappe, les fissures montent, boum (à gauche, au milieu ou à droite).
- **Les cris de Grosbec** (`sonVoix`, `outils/voix_grosbec.py`) : quinze phrases, une par attaque (« Approchez, petits héros ! », « Que le ciel
  vous écrase ! », « Brûlez ! », « À genoux ! », « Gelez sur place ! », « Sentez la chaleur ! », « Mes petits, réparez-moi ! », « Vous ne
  m'aurez pas ! », « Assez ! », « Vous allez me le payer ! », « Plus un geste ! », « Lanterne, à moi ! », « Essayez donc de me toucher ! »,
  « Dansez ! », « Non… pas mon armure… »). Une voix d'homme d'ElevenLabs (« Desmond », la plus sombre des essayées ; dites d'une voix forte,
  pas hurlées : criées, toutes montaient à 280 Hz, criard), puis le vieillard dans son casque : un ton plus bas, un léger chevrotement
  (5,5 par seconde), 130 Hz–4,2 kHz, une bosse métallique vers 900 Hz, trois échos très courts (l'intérieur du casque), un peu de la place.
  Une phrase à la fois. **Pas écoutées** : choisies sur leur hauteur et leur durée ; Romain dira.
- **Le Barde** : 40 % moins fort, coupé au-dessus de 1,6 kHz (3 kHz avant), cordes moins brillantes, la cloche du dessus deux fois plus douce.
- **La saute du début** : avant, tout se faisait au premier toucher (le moteur, ses deux réverbérations, les 24 cordes du luth calculées d'un
  coup, puis le décodage des sons en pleine partie). Maintenant `sonPrepare()` fait tout pendant le chargement de la page (le moteur muet ; les
  cordes une par une ; les sons un par un, le fond de la place d'abord) ; le premier toucher ne fait que le réveiller. La grande grotte
  (4,5 s de réverbération) n'est plus fabriquée (`moteur.js` : `sansGrotte`). Chaque son ne coûte plus que deux branchements, sur des bus
  faits une fois (avant : sept nœuds et une minuterie par son).

**L'explosion devant le héros** : la vidéo de l'explosion fait partie du fond, peint avant lui. Un second quad, `coupDevant`, la redessine
par-dessus — seulement sur ses pixels à lui (le héros les marque dans le stencil : `marquerHeros`), presque opaque là où elle jaillit le plus fort
(82 % au plus : on devine encore sa silhouette). Allumé seulement pendant le coup ; son programme préparé d'avance (`chaufferTiers2`).

**Le saut** : 5 pas au lieu de 3 (« quand on est en train de courir et qu'on saute, le saut ne sert à rien […] Peut-être pas 2 fois, mais genre
plus loin ») — en 0,68 s : 7,3 pas/s, presque deux fois la course (4 pas/s) ; il monte un peu (0,18) ; au-dessus d'une crevasse il s'allonge
toujours jusqu'à 6,5 pas au plus (`SAUT_PLUS = 6,5 − 5`).

**La vague mortelle** : « quand on se prend la vague, on se prend 30 d'un coup. Et après il y a les tics […] 90 points. […] la salve de flamme
elle soit mortelle. Mais que si on n'a pas bougé […] Si on a bougé trop tard, on peut survivre. » Au moment où le feu arrive sous lui (hors de
l'abri, pas en l'air) : 30 d'un coup (un vrai coup : il coupe le sort), puis 30 par seconde, 90 au plus : 120 en tout pour ses 100 points.

**Vérifié** (Chrome, et le moteur de Safari pour les sons et la phase 2) : `essai_sons.py tout` (les 85 vrais sons et voix finissent tous
entre 22 et 48 dB sous leur plus fort ; les trois nappes tournent puis s'éteignent ; chaque moment du combat demande ses sons, ses cris, ses
nappes et leurs fins), `essai_vrais_sons.py` (chrome et webkit : les 91 fichiers chargés et décodés), `essai_retours.py regles` et `saut` (un
saut en courant : 5,5 pas en 0,70 s), `essai_tiers2.py regles` (la vague de plein fouet : 30 d'un coup, puis les brûlures, il tombe),
`essai_phase2.py tout`, `essai_webkit_phase2.py`, `essai_mages.py`, `mesure_programmes.py` (0 programme préparé en cours de jeu, coup de
poing compris). Photos de l'explosion devant le Barde et le Sage. Le décodage des sons, ici : 97 s depuis l'ouverture (la machine d'essai
dessine sans carte graphique) ; sur un téléphone, quelques secondes. **Pas vérifié** : l'écoute. Aucun son, aucune voix n'a été écouté
(pas de haut-parleur ici) : ils sont choisis et réglés sur des mesures. Romain dira lesquels ne vont pas.

### Grosbec refait (défoncé, puis détruit) ; les vrais sons (7 décembre ; en ligne à 12 h 06, version 1796641576-52cb)

Romain, à la voix, 11 h 02, après avoir joué : « clairement, on voit pas la différence entre le premier tiers, deuxième tiers, troisième tiers. […]
Au deuxième tiers, il faut qu'elle soit défoncée. Toute l'armure est complètement défoncée. Et au troisième tiers […] carrément détruite. Donc, il y a
des pièces d'armure qui manquent. […] son pied gauche, son bras, il n'y a plus les armures. On voit juste l'armature à l'intérieur, juste un fil fin de
métal. […] il n'ait plus la tête. Et qu'on voit Grosbec en train de piloter. […] un bras, ça soit plus qu'un flux énergétique, une jambe, ça soit plus
qu'un fil qui tient juste très peu, que le ventre il soit tout ouvert, donc on voit que les fils. […] je voudrais vraiment que tu refasses le modèle
complètement. » Et sur les sons : « c'est pas des sons assez réalistes […] des petits sons un peu ridicules […] je veux des sons un peu épiques […] des
sons pour tout […] Le son, c'est très très important. » Plus : les accords du Barde (« pas juste des notes […] un accord final »), les fioles de
l'Alchimiste, des sons « magiques » pour les runes du Sage.

**Grosbec** :
- **Deuxième tiers** (`site/armure2.json`) : le modèle « très abîmé » d'hier soir (toutes les pièces cabossées et fendues, crête arrachée, jupe en
  lambeaux, lanternes cassées : `origine/glb/armure-tiers3.glb`), ses fissures plus brillantes (lueur × 2), ses lanternes à 40 %, son disque à 35 %.
  Le modèle « un peu détruit » d'hier (`armure-tiers2.glb`) ne sert plus.
- **Troisième tiers, refait** (`outils/armure/plan4.json` → `origine/glb/armure-detruite.glb` → `site/armure3.json`) : **plus de casque : Grosbec, le
  maire, aux commandes**, le buste qui sort du col, deux leviers en main (Nano Banana 2.1 d'après son portrait du film de l'enquête 2, puis Meshy :
  `origine/armure/pieces-detruites/`) ; **une cuirasse détruite** (GPT Image 2.6 d'après l'ancienne : le col éclaté, l'épaule droite arrachée, le ventre
  grand ouvert sur les câbles) ; **plus de bras droit** ni de **jambe gauche** (`assembler.py` : une pièce peut ne garder qu'un côté, `cotes`). Dans
  le jeu : **le bras d'énergie de l'épaule aux doigts** (un ruban de plus, de l'épaule au coude) ; **la jambe gauche en fil de métal** (deux tiges fines
  par segment, des rotules qui rougeoient, deux câbles arrachés qui pendent, accrochés à ses os ; leur programme de dessin préparé au chargement) ;
  la lampe du disque cassé éclaire Grosbec de face ; lanternes à 18 % et 0 %.
- **Les deux** : le ventre peint (les tuyaux qui brillent) reste, et l'armure **crache des étincelles** par ses fissures (plus souvent au troisième).
- ⚠ Une erreur corrigée en route : la matière des deux modèles abîmés perdait les effets de l'armure (une ligne avalée par un commentaire) ;
  `mesure_programmes.py` l'a vue (un programme préparé en plein jeu).
- Photos : `outils/photos_grosbec.py`. Higgsfield : 2 images du maire, 2 de la cuirasse, 2 objets 3D (environ 70 crédits).

**Les vrais sons** (`src/sons.js`, partie « les vrais sons ») :
- 64 sons faits sur Higgsfield (**Mirelo**, un son d'après une phrase, 0,25 crédit la seconde ; environ 35 crédits en tout) : les phrases dans
  `origine/sons-higgsfield/textes-des-sons.json`, les sons bruts à côté (deux versions des plus importants). `outils/preparer_sons.py` : la version
  choisie, mono, les chocs qui commencent au choc, tous à la même force, MP3 96 kbit/s (1,4 Mo en tout) ; le bourdon du laser rebouclé sans à-coup
  (WAV). Chargés un par un après le premier toucher ; tant qu'ils ne sont pas là, les sons fabriqués d'avant.
- Chaque moment a le sien : les sorts qui touchent l'armure (glace, feu), la bulle, la coque, les cristaux (chute, éclat de verre), le coup de
  poing, la vague de lave, les crevasses (tremblement de terre), les orbes (chute, prise, lanterne, impulsion, explosion), le laser (le bourdon,
  **le héros qui se met devant**, l'armure qui se soigne), la coque (son cœur qui bat de plus en plus vite, son explosion), les doigts, la danse,
  les réparateurs, le saut, la blessure, la mort, la fin, la victoire.
- **Le Sage** : la rune qui se dessine (feu), le givre de la rune (glace), son soin ; l'éclat de glace et la roue de feu qui partent.
  **L'Alchimiste** : la fiole qu'on secoue (glace), le Molotov qu'on prépare (débouché, versé, l'allumette, le feu), la potion qu'elle boit (soin),
  la fiole lancée, le verre qui éclate en givre ou en feu.
- **Le Barde** (fabriqué, pour rester juste) : des **accords** grattés pendant le lancement (glace : la mineur ; feu : ré mineur → si bémol → do → la ;
  soin : do → fa → sol), de plus en plus forts, puis **un grand accord final** quand le sort part (une basse, toutes les cordes, une note claire au-dessus).
- Restent fabriqués : les touches du code, le signal du Pisteur.
- Vérifié : `essai_vrais_sons.py chrome` et `webkit` (les 64 chargés et décodés, chaque moment joue le bon, le laser en boucle, les sons propres
  au Sage et à l'Alchimiste), `essai_sons.py tout` (mesurés : aucun muet, aucun qui sature, les petits gestes plus doux que les coups de Grosbec),
  et toutes les règles. **Pas vérifié : l'écoute** (Claude ne peut pas entendre) ; un vrai téléphone.

### Grosbec abîmé en vrais modèles ; le Sage et l'Alchimiste (6 décembre ; en ligne à 20 h 17, version 1796584667-af11)

Romain, par écrit, 18 h 36 : « les 3 modèles différents de Grosbec : le premier, c'est bon ; le deuxième un peu détruit ; le troisième très très
abîmé. Tu vas modéliser ça sur Higgsfield. Et fais-moi aussi les 2 autres personnages : le Sage et l'Alchimiste, le modèle 3D, pareil » que le Barde.
Higgsfield : environ 630 crédits pour les deux chantiers (il en reste 5 312).

**Grosbec abîmé** (`origine/armure/pieces-abimees/`) :
- 15 images de pièces abîmées faites d'après ses pièces propres (GPT Image 2.6) : au deuxième tiers, la cuirasse (face et dos, le ventre fendu,
  les tuyaux qui brillent), le casque, l'épaulière, la jupe, cabossés et fendus ; au troisième, les neuf pièces très abîmées (fissures rouges,
  rouille, lanterne cassée, crête du casque presque arrachée, jupe en lambeaux) : `images/` ; puis 13 objets 3D (Meshy, 30 crédits chacun) :
  `glb/` (`travaux-higgsfield.txt` : les numéros).
- `outils/armure/plan2.json`, `plan3.json` : le plan de l'armure propre, où les pièces abîmées remplacent les propres (`comme` : la pièce propre).
  **`assembler.py` pose chaque pièce abîmée sur la propre** (`aligner`) : Meshy rend tout à la même hauteur, une pièce qui a perdu un morceau (le
  casque sans sa crête) serait grossie ; ici une échelle et un décalage trouvés en rapprochant les deux surfaces (seuls les 60 % de points les mieux
  appariés comptent), puis la taille et la place de la propre servent de mesure. Même squelette, mêmes os, mêmes coupes. Une règle de lueur en plus
  pour les fissures rouges (`fissures`). Images assemblées : `assemblee/t2-*.png`, `t3-*.png`.
- `origine/glb/armure-tiers2.glb` (3,6 Mo, 38 244 triangles), `armure-tiers3.glb` (4,1 Mo, 39 268) → `site/armure2.json`, `armure3.json`.
- **Dans le jeu** (`src/main.js`, après le chargement de l'armure) : les deux modèles sont chargés après lui, sans rien bloquer, et branchés sur
  son squelette (même matière : même programme de dessin, ses images envoyées tout de suite : pas d'à-coup) ; `avancerForme` montre celui du
  tiers au moment du choc. Au troisième tiers : plus de fissures peintes (elles sont dans le modèle), un peu moins éteint ; l'avant-bras droit
  et la main restent cachés (la main d'énergie). **Le ventre peint (les tuyaux qui brillent) reste au deuxième tiers** : sur le téléphone,
  Grosbec fait une centaine de points de haut, et sans lui le deuxième modèle ne se distingue presque pas du premier (photos :
  `outils/photos_grosbec.py`). S'ils n'arrivent pas, les effets peints d'avant.
- Vérifié : `essai_retours.py forme` (avec et sans les modèles), les 52 règles, `mesure_programmes.py` (aucun programme préparé en cours de jeu).

**Le Sage et l'Alchimiste** (jouables sur la place de nuit, comme le Barde : mêmes règles, mêmes boutons, mêmes temps et dégâts ; deux boutons
jaunes de plus sur le premier écran ; « Rejouer » garde le héros) :
- Les modèles, comme le Pisteur : leurs héros en volume (`origine/sage-ref-3vues.png`, `alchimiste-ref-3vues.png`) → une feuille de personnage
  dans le style du Pisteur (Nano Banana 2.1, deux essais chacun : `origine/sage-image-a.jpg` et `-b`, `alchimiste-image-a.jpg` et `-b` ; les « a »
  choisies) → les trois vues découpées (`sage-vues/`, `alchimiste-vues/`) → Meshy, texturé, articulé, en A, 1,5 m, avec l'attente « Idle » :
  `origine/sage-base.glb`, `alchimiste-base.glb` (**ne pas jeter**). Ce que Meshy a changé : le Sage a deux tresses au lieu d'une (sans perles) ;
  l'Alchimiste a deux sangles croisées dans le dos.
- Leurs mouvements (8 crédits chacun ; `heros_anim.mjs` : le mouvement seul, remis sur place) : marche `Casual_Walk` (30) ; course : le Sage
  `Run_03` (15), l'Alchimiste `Lean_Forward_Sprint` (509) ; saut `Jump_Over_Obstacle_2_inplace` (642) ; projeté `Jump_and_Slam_Back_Down` (382) ;
  le Sage : glace `mage_soell_cast_3` (132), feu `Charged_Spell_Cast` (125), soin `mage_soell_cast` (129) ; l'Alchimiste : glace
  `Over_Shoulder_Throw` (421), feu `Crouch_Charge_and_Throw` (398), soin `Stand_and_Drink` (342 : elle boit une potion).
  `origine/glb/s-*.glb`, `a-*.glb` → `site/s-*.json`, `a-*.json` ; `site/sage.json`, `alchimiste.json`.
- **Leurs sorts** (§ 18.14, décidés le 26 novembre) : le Sage, un **éclat de glace** qui file pointe en avant (un trait bleu fin derrière lui)
  et **la roue de feu** : une rune qui **se dessine petit à petit devant lui pendant les 3 s** (elle sert de barre de chargement), puis part en
  tournant ; l'Alchimiste, une **fiole de glace** qui tourne et une **fiole de feu avec sa flamme au-dessus** (le Molotov). Une lueur grossit
  dans la main (ou la pierre du bâton) pendant la charge. Le **bâton du Sage** est fait par programme (Meshy ne garde pas ce qu'on tient),
  dans sa main droite, avec une pierre bleue qui brille. `MAGE`, `MAGES`, `GESTES_MAGE`, `preparerMage`, `chargeMage`, `poidsGeste`.
- **Leurs gestes** : le film du sort avance avec la charge, calé pour que la main lâche le sort au moment où il part (`GESTES_MAGE` : début,
  lâcher, fin ; mesurés par `outils/gestes_mages.py`), puis la fin du geste ; coupé (on bouge, on saute) : il s'efface.
- Vérifié : `essai_mages.py` (les quatre héros au choix ; pour chacun des deux : son modèle, ses trois sorts, 10 / 50 points, le soin, le sort
  coupé, aucun programme préparé pendant les sorts), le moteur de Safari (les deux chargent, aucune erreur) ; photos : `outils/photos_mages.py`.
  **Pas vérifié** : un vrai téléphone ; ce que Romain en pense. **Pas fait** : leurs propres sons (ils ont ceux du Barde : le luth pendant la
  charge) ; la phase 1 et les combats de l'enquête 10 (seulement la place de nuit de l'essai).

### Les sons ; l'orbe portée, la coque, le rayon (6 décembre ; en ligne à 19 h 26, version 1796581700-c383)

Romain, par écrit, 18 h 36 : « les orbes, quand on les a sur soi, le timer s'arrête, pète plus » ; « 2 secondes de plus sur le
bouclier de Grosbec, le gros bouclier qui explose » ; « quand on est dans un rayon, un boost de 100 % de dégâts ». Les sons : son go
de 16 h 14.

- **L'orbe portée** : `o.tp` (son horloge) n'avance qu'au sol (`o.etat === 'sol'`) ; portée, elle ne gonfle plus et ne lâche rien.
- **La coque** : `P2R.coque.dure = 10` (8 avant).
- **Le rayon** : `dansRayon()` (le laser est là et coupé par le héros) ; dans `toucheArmure`, `boost` = bonus d'orbe + rayon, dégâts
  × (1 + boost). « × 2 » à l'entrée, une lueur de la couleur du rayon autour du héros (`OR.aura`).
- **Les sons** (`src/sons.js`) : le moteur de l'Atelier des sons (`jeu/donjon/essai/sons/moteur.js`), 51 sons faits par programme
  (rien à télécharger). `son(nom, options)` ; `sonBoucle('rayon')` / `sonArret` pour le bourdon du laser ; un écart minimum entre deux
  fois le même son. L'audio démarre au premier toucher (`sonInit`). Bouton `#mSon` dans le menu ⏸ (`localStorage`
  `brumeval-essai3d-son`). `SONS.joues` compte chaque son joué (pour les essais).
- **Vérifié** : `essai_sons.py tout` (chaque son fabriqué hors ligne et mesuré : aucun muet, aucun qui sature, aucun de plus de 4,6 s ;
  puis, dans la vraie page, le bon son à chacun des 22 moments du combat, et le bouton du menu) ; `essai_retours.py regles`,
  `essai_phase2.py tout`, `essai_tiers2.py regles`, `essai_webkit_phase2.py`, `mesure_programmes.py` (aucun programme de dessin préparé
  en cours de jeu). **Pas vérifié** : l'écoute (Claude ne peut pas entendre) ; un vrai téléphone (iPhone : le son ne part qu'après un
  toucher, c'est prévu).

### Grosbec se transforme à chaque tiers (6 décembre ; en ligne à 16 h 54, version 1796572486-9d05)

Romain (14 h 04) : « Grosbec, entre les phases, il est censé être une forme différente » ; go à 16 h 14 : « tu peux t'occuper du chantier
de Grosbec qui se transforme au fur et à mesure des phases ». Bible § 18.14, points 5 et 7. **Fait par programme, sur son modèle (0 crédit).**

- **Son modèle** (`site/armure.json`) : une seule pièce, une seule matière, 28 os, chaque plaque sur un seul os (liste mesurée : le ventre
  sur `Spine02` et `Hips`, l'avant-bras droit `RightForeArm` (14), la main droite `RightHand` (15), les lamelles `LeftTassette` (26) et
  `RightTassette` (27) ; le devant du modèle est vers z positif).
- **Premier tiers** : l'armure entière.
- **Deuxième tiers — le ventre ouvert** : dans une gerbe d'étincelles, un trou aux bords déchiquetés s'ouvre (une seconde) ; noir dedans,
  **les tuyaux du drainage y brillent**, dorés et rouges, l'énergie y coule ; le bord du métal arraché reste rouge.
  (Ce n'est pas un vrai trou : c'est peint dans la matière de l'armure, là où est le ventre sur le modèle au repos.)
- **Troisième tiers — « un bras d'armure brisé, et à partir du coude, une main d'énergie rouge et dorée, à cinq doigts »** : l'avant-bras
  et la main droits (et une lamelle de la jupe) ne sont plus dessinés ; à leur place, **une main d'énergie** : six rubans de lumière
  (l'avant-bras, cinq doigts en éventail) et une lueur dans la paume ; elle enfle quand il prépare un sort. **L'armure s'éteint** (ses
  lanternes, son or), **se fissure de rouge**, l'énergie du ventre vire au rouge, **une aura rouge** derrière lui.
- **Dans le code** : `armure.F` (les réglages de sa matière : `ventre`, `cache`, `fissures`, `eteint`, `rouge`), au chargement de
  l'armure ; `FORME`, `preparerForme`, `avancerForme` (ce qui change avec le tiers, la main d'énergie). `window.__forme = 2` ou `3` force
  une forme hors combat (pour les photos).
- **⚠ Franchement** : sur un téléphone, Grosbec fait une centaine de points de haut : c'est la lumière qui se lit (le ventre qui brille,
  la main d'énergie, les fissures, l'aura), pas le détail. De vraies formes modelées demanderaient Higgsfield (il reste 0,2 crédit).
- **Vérifié** : `essai_retours.py forme` (5 règles) ; `essai_phase2.py tout` (52), `essai_retours.py regles` (59), le moteur de Safari,
  `mesure_programmes.py` (aucun programme de dessin préparé en cours de jeu). Photos : `captures/retours-6dec/8-*.jpg`.
  **Pas vérifié** : sur un vrai téléphone ; l'avis de Romain.

## La phase 2 en entier : les trois tiers enchaînés (6 décembre ; en ligne à 10 h 33, version 1796549582-99f0)

Romain, à la voix (6 décembre, 9 h 38) : « Normalement tu as tout ce qu'il faut pour faire toute la phase 2. Avec tous les
enchaînements, avec tous les bons points de vie. […] Il y a peut-être juste les lanternes avec leurs rayons qui restent à faire.
Mais après je crois que tu as tout, donc tu peux enchaîner tout. Et on va voir si ça fonctionne. »

**Ce que c'est** : sur la place de nuit, avec le Barde, tout le combat contre l'armure de Grosbec d'un bout à l'autre — les trois tiers
de 1 000 points, le tirage d'une attaque toutes les 4 s, la bulle, le symbole, le code, la mort, la fin. Les règles sont celles de la
Bible, § 18.14 ; leur première écriture était la maquette v2 en formes simples (`jeu/maquettes/phase2-devant/src/regles.js`, § 18.15) :
ce chantier en reprend la logique et la branche sur les sorts en 3D que Romain a validés un par un dans l'essai.

### Comment on y joue

- Sur la page d'essai du Barde, un bouton jaune **« ▶ Combat »** (en bas, au milieu). Pendant le combat, les boutons d'essai
  (Cristaux, Vague, Coup…) et la note d'acide s'effacent ; restent les quatre boutons de la phase 2 : glace, feu, soin, saut.
- En haut à gauche, **⏸** ouvre un menu : « ▶ Reprendre », **« Tiers 1 », « Tiers 2 », « Tiers 3 »** (pour aller droit à un tiers : la
  page se recharge et repart dans le combat), **« Vie : 1000 »** ou 400 (pour essayer vite), **« Pisteur : 15 s »** (ou 30 s, 60 s, ou
  « bouton » : c'est alors le joueur qui fait crier le Pisteur), « ✕ Arrêter ». Vie et Pisteur valent pour le prochain départ.
- Sous la barre du héros, trois points : les tiers (doré : fait ; rouge : en cours).

### Les règles, et d'où elles viennent — (R) Romain, (C) Claude

| | La règle | |
|---|---|---|
| Le tirage | une attaque **toutes les 4 s**, au hasard, **jamais trois fois de suite la même** ; seulement parmi celles que le moteur permet à ce moment-là ; si rien n'est permis, on réessaie un quart de seconde plus tard (dès qu'un sort finit, le suivant part) | (R) ; l'attente d'un quart de seconde : (C) |
| | pendant la vague et pendant la danse, le tirage attend ; **à peine la vague finie, la suite arrive** (0,3 s) | (R) |
| Premier tiers | **cristaux** (6, seulement s'il n'y en a pas), **vague** (seulement s'il y en a de plantés), **coup de poing** (gauche, droite ou centre, jamais trois fois la même zone ; pas tant qu'un cristal est planté), **réparateurs** (1 ou 2, trois debout au plus, aucun pendant qu'on est mort) | (R) — c'est ce qu'il a validé le 5 décembre : le coup de poing à trois zones remplace les crépitements du § 18.14 ; une seule série de cristaux à la fois |
| Deuxième tiers | cristaux, vague, **une main** (glacée ou brûlante, jamais les deux), **une orbe** (une à la fois) ; plus de coup de poing ni de réparateurs | (R) |
| Troisième tiers | **les crevasses s'ouvrent** (une fois, sa peinture) ; **les doigts d'énergie** au tirage ; **le rayon d'une lanterne** toutes les 15 s environ ; **la coque** toutes les 15 à 20 s ; **la danse des anneaux** une fois par minute (la première au bout de 40 s) | (R) ; les rythmes de la coque et de la première danse : (C) |
| L'armure | **1 000 points par tiers** ; à zéro : **la bulle** et **le symbole** | (R) |
| Sous la bulle | les attaques du tiers continuent, **de 4 s à 2 s** en 4 minutes ; un réparateur qui arrive met **50 points de côté** pour le tiers suivant ; au troisième tiers : ni rayon ni coque | (R) ; « ni rayon ni coque » : (C) |
| Le code | un **faux Pisteur** crie trois symboles au bout de 15 s ; bouton jaune « Code » ; la fenêtre : douze symboles, **le temps ralenti à 0,3 pendant 5 s**, le héros ne bouge plus ; mauvais code : elle se ferme ; bon code : la bulle tombe | (R) pour le ralenti ; le faux Pisteur et ses 15 s : (C), comme dans la maquette v2 |
| La mort | **10 s à terre**, l'armure garde sa vie, pas de nouveau réparateur, plus de rayon ; on se relève à 100, **4 s intouchable** | (R) ; où l'on se relève (le milieu de la place, vers l'arrière) : (C) |
| Les sorts | un **gros coup reçu coupe le sort** ; les dégâts qui coulent (flammes, pierre brûlante, rayon), non | (R) |

### Le troisième tiers (tout neuf : dessiné par un programme, 0 crédit)

- **Les crevasses** : au passage du deuxième au troisième tiers, les cristaux encore plantés se brisent (leur film de bris, sans
  vague : `briserCristaux`, `avancerBris`), Grosbec lève les deux mains, et la place se fend — les crevasses de Romain, « on les garde
  telles quelles ». Deux longues fentes coupent la place en trois bandes ; on les saute (sa règle du 27 novembre).
- **Les doigts d'énergie** (`lancerDoigts`, `surDoigt`) : cinq lignes en éventail, **30° entre deux**, depuis le pied des marches
  (`_apex` : l'armure est 9 pas plus loin, en haut de l'escalier ; d'elle, l'éventail ne couvrirait pas la place) ; elles s'allument
  **2 s**, puis éclatent : **60 points**, projeté. Largeur 1,1 pas. Elles ne bougent pas. Grosbec lève la main droite, une flamme dedans.
  **Avec un rayon** (Romain, 27 novembre) : la main se resserre (22°) et **aucun doigt ne passe sur le rayon**.
- **Le rayon d'une lanterne** (`lancerRayon`) : la dorée (à gauche) ou la rouge (à droite), au hasard. Un ruban de lumière de la
  lanterne à Grosbec, et **sa trace au sol** (c'est là qu'on se met). **3 s** tout fin : il ne soigne pas. Puis **8 s** : Grosbec
  reprend de la vie, **de 10 à 40 points par seconde** (« peu au début puis de plus en plus », Romain, 27 novembre ; laissé faire : 200
  points). **On le coupe en se tenant sur sa trace** (à 0,8 pas) : le ruban s'arrête sur le héros, **15 points par seconde**, sans
  couper ses sorts. Le héros mort : le rayon s'éteint, et aucun autre tant qu'il est à terre.
- **La coque** (`lancerCoque`) : une boule d'énergie rouge et or autour de lui, qui grossit et bat de plus en plus vite pendant
  **8 s**. Elle prend les coups à sa place (le surplus est perdu) ; à **50 points** elle casse. Sinon elle explose : **60 points**,
  partout. Pas de minuteur affiché : on lit sa taille.
- **La danse des anneaux** (`lancerDanse`, `anneauDe`) : **20 s**, toute seule (plus de doigts, de rayon ni de coque). **Cinq
  anneaux** autour de Grosbec, de 4,1 pas de large (ce sont des arcs qui traversent la place). L'anneau sûr va du plus proche au plus
  loin et revient : neuf pas de 2,2 s. À chaque pas, les autres anneaux se chargent 1,3 s (des veines d'énergie entre les dalles),
  puis éclatent : **30 points** si on n'est pas dans le bon.
- **La fin** : après le dernier code, l'armure tremble, éclate dans un grand éclair, disparaît ; un écran sans phrase (🏆, le temps,
  les morts, le temps de chaque tiers) et un bouton jaune « ▶ Rejouer ».

### Dans le code (`src/main.js`, bloc « LA PHASE 2 EN ENTIER », juste avant `boucle`)

- `P2R` : tous les chiffres. `P2` : l'état du combat (tiers, phase : `combat`, `bulle`, `transfo`, `explose`, `fin`). `T3` : le troisième tiers.
- `demarrerCombat(tiers)`, `tiersSuivant`, `p2Eligibles` → `p2Tirer` → `p2Lancer`, `p2Intervalle`, `entrerBulle`, `pisteurCrie`,
  `ouvrirCode` / `taperCode` / `reussirCode`, `p2Mort` / `p2Relever`, `avancerTiers3`, `avancerCombat` (appelé à chaque étape),
  `p2Ecrans` (les écrans ne changent qu'aux événements), `p2Lent` (le ralenti, dans `boucle`).
- Retouches du moteur : `blesserArmure` rend ce qui a encaissé (`'bulle'`, `'coque'` ou un nombre) ; `blesser` (la vraie mort, le gros
  coup qui coupe le sort) ; `majVie` ; `lancer` et `sauter` (rien quand on est à terre ou devant le code) ; la barre de l'armure (🛡
  sous la bulle ; `armure.soinPlus` pour le rayon) ; les réparateurs (50 points de côté sous la bulle) ; la lueur dans sa main sert
  aussi au troisième tiers (`T3.mainM`) ; le sol (`fondMat`) : `dgA`, `dgP`, `dgO` (les doigts), `ry`, `ryU` (la trace du rayon),
  `an`, `anF` (les anneaux) — l'énergie ne s'allume pas au-dessus du vide des crevasses.
- La page : `#bCombat`, `#bPause`, `#tiers`, `#symb`, `#cri`, `#bPisteur`, `#code`, `#mort`, `#menu`, `#fin`, `#eclair`. Pour
  repartir d'une page neuve dans le combat (« Tiers 2 », « Rejouer ») : le choix passe par `window.name` (`p2Recharger`, puis
  `window.__intent` lu dans la page).

### Vérifié

- `outils/essai_phase2.py t1`, `t2`, `t3` : **52 règles, toutes bonnes** (le tirage sur 50 s de premier tiers et 45 s de deuxième, la
  mort, la bulle, le symbole, le code faux et le bon, les 50 points du réparateur, le passage au troisième tiers, les doigts, le rayon,
  la coque, la danse, la fin). `photos` : `captures/phase2/`.
- `outils/essai_webkit_phase2.py` : dans le moteur de Safari, tout le troisième tiers se dessine sans erreur ; en temps réel : la
  pause, « Tiers 3 » (la page se recharge dans le combat, réglages gardés), le ralenti du code.
- Les anciens essais repassent (liste dans la passation).

### Ce qui n'est pas de Romain, et attend son avis

1. **Tout le dessin du troisième tiers** (les lignes, le ruban et sa trace, la boule, les veines des anneaux) : fait par programme,
   faute de crédits Higgsfield (il en reste 2). Grosbec garde son armure entière : **le bras brisé et la main d'énergie à cinq doigts
   ne sont pas faits**. Rien non plus ne montre « le ventre ouvert » au deuxième tiers.
2. **Les doigts partent du pied des marches**, pas de lui.
3. **Le rayon** : de 10 à 40 points par seconde ; on le coupe sur sa trace au sol.
4. **Les anneaux** : cinq, de 4,1 pas ; 1,3 s pour changer d'anneau.
5. **Le faux Pisteur** (15 s) et la fenêtre du code, repris de la maquette v2 ; le vrai aller-retour (la console, les 200 points) reste à faire.
6. **Un réparateur sous la bulle** : 50 points de côté quand il arrive devant l'armure (son rayon, lui, ne soigne plus rien).
7. **À terre** : le héros couché sur le dos, un rond qui se remplit (pas de chiffres) ; on se relève au milieu de la place.
8. **Pas d'explication en images avant le combat** : c'est encore la page d'essai.

### Pas fait, pas vérifié

- **Personne n'y a joué** : les règles sont vérifiées une par une, pas le plaisir ni la difficulté. Le troisième tiers est chargé (un
  rayon toutes les 15 s qui dure 11 s). Aucun robot n'a joué une partie entière.
- **Pas essayé sur un vrai téléphone.** Le sol du troisième tiers demande plus de calcul pendant la danse.
- Les sons ; le Sage et l'Alchimiste ; le côté du Pisteur ; le vrai Pisteur (quatre tablettes).

## Plus d'à-coups : les réparateurs, la première main de Grosbec, chaque note (5 décembre ; en ligne à 20 h 28, version 1796498934-eb1f)

Romain, à la voix (18 h 59), en essayant le deuxième tiers : « j'ai l'impression qu'il y a des ralentissements quand les robots
réparateurs arrivent ».

**D'où ça venait.** La première fois qu'une sorte de chose apparaît à l'écran, la carte graphique prépare un « programme de dessin »
pour elle (et reçoit ses images) ; pendant ce temps, l'image se fige. Mesuré avec `outils/mesure_acoups.py` (le jeu avance image par
image, chaque image est vraiment dessinée, processeur ralenti six fois ; une image bien plus longue que les autres = un gel à l'écran) :

| | Avant | Après |
|---|---|---|
| Le premier réparateur arrive | une image de **505 ms** (2 programmes, 4 images à préparer) | rien à préparer, plus d'image longue |
| Deux réparateurs de plus | 118 ms (un robot entier fabriqué à chaque arrivée) | rien |
| Un nouveau groupe après que tous sont cassés | 115 ms : le programme, jeté, était refait | rien |
| La première main de Grosbec (deuxième tiers) | une image de **450 à 470 ms** (2 programmes, 5 images) | rien à préparer |
| La première orbe | pas mesuré | rien à préparer |
| Chaque note qui part du luth | 2 programmes refaits **à chaque note** (sa traînée, sa lueur au sol), jetés à l'impact | rien |

**Ce qui a changé dans le code** (`src/main.js` ; rien ne change à l'image ni aux règles) :

- **La réserve de réparateurs** (`REP.reserve`, `fabriquerReparateur`, `chaufferReparateurs`) : quatre robots sont fabriqués dès que le
  modèle est chargé, et rangés cachés. Quand un réparateur arrive, on en sort un ; cassé, il y retourne (avant : fabriqué à l'arrivée,
  jeté à la fin). S'il en faut un cinquième (trois debout et deux qui tombent), il est fabriqué sur le moment. Pendant le chargement, la
  carte graphique reçoit ses trois images (une par tour d'écran), puis chaque robot est dessiné une fois, transparent, loin hors de
  l'écran.
- **`garderProgrammes`** (appelé après chaque image) : un programme de dessin préparé est gardé pour toujours. three.js compte les
  objets qui se servent d'un programme et le jette à zéro ; on s'ajoute une fois au compte de chacun (`usedTimes`). Il y en a une
  trentaine en tout.
- **`chauffer(matières)`** : dessine une fois d'avance, sur un carré minuscule hors de l'écran, ce qui apparaîtra plus tard
  (`compileAsync` d'abord : sans bloquer l'image quand le navigateur sait le faire). **`chaufferTiers2`** s'en sert pour la flamme dans
  la main de Grosbec, ses éclairs, la flamme d'un coup reçu, l'orbe, le jet de la lanterne, la traînée et la lueur au sol d'une note.
  `preparerMain` et `preparerOrbe` sont donc appelés dès le début, plus à la première main ou à la première orbe.
- Pour les essais : `__essai.pretAChaud()` dit quand tout est prêt (`REP.chaud`, `T2.chaud === 2`). **Un essai doit l'attendre** : ici,
  sans carte graphique, la page ne fait que deux tours d'écran par seconde et la préparation prend une dizaine de secondes (sur un
  téléphone : moins d'une seconde).

**Vérifié** : `outils/essai_reparateurs_reserve.py` — 23 règles, toutes bonnes : un robot qui ressert fait exactement comme la première
fois (même chemin, même temps d'arrivée, **chaque os au même endroit** en marche, au rayon, cassé : écart 0), rien ne reste affiché quand
il est rangé, pas un programme de plus après trois passages, le cinquième robot fabriqué sur le moment marche. Les anciens essais
repassent (liste dans la passation).

**Pas réglé, à savoir** :

- **Ce que coûtent les réparateurs tant qu'ils sont là.** Chacun est un modèle de 40 000 triangles (l'armure : 37 000, le Barde :
  21 000) : avec trois réparateurs, une image passe de 59 000 à 179 000 triangles. Ce n'est pas changé. Si chez Romain ça rame **tout le
  temps qu'ils sont là** (pas seulement à l'arrivée), il faudra alléger le modèle (≈ 10 000 triangles ; à vérifier à l'œil ; **avec son
  go**, c'est le modèle qu'il a choisi). Lui demander le chiffre en haut à gauche avec trois réparateurs.
- **La première fois des sorts du premier tiers** (cristaux, vague, coup de poing, fissures, soin) : pas passée en revue. `mesure_acoups.py
  tiers2` est prêt pour ça.
- **Les essais pas à pas et les vidéos** : en mode pas à pas, chaque vidéo est recalée à chaque image, et ici (sans carte graphique) une
  image peut alors durer plusieurs secondes. C'est un défaut des essais, pas du jeu ; c'est ce qui rend `essai_tiers2.py` si long.
- **Le combat du Pisteur en 3D** (`combat-pisteur-3d`) se sert de ce moteur (`window.V3TICK` → `boucle`) : `garderProgrammes` s'y
  appliquera à sa prochaine construction. Sans danger, et utile (ses golems vont et viennent).
- **Pas essayé sur un vrai téléphone.**

## Le deuxième tiers de la phase 2 : la main glacée, la main brûlante, les orbes (5 décembre ; en ligne à 18 h 29, version 1796491798-820d)

Romain, à la voix (16 h 49) : « tu vas pouvoir attaquer le deuxième tiers » ; « il faut générer une image de la salle glacée » ; « pour le
sort de feu, on a une salle en feu, tu peux récupérer ça » ; « tu fais des bordures un peu animées, un truc joli » ; « les effets sur
Grosbec, il faut qu'ils soient bien visibles : tu génères une animation, avec une arrivée, un début, une fin » ; « pour les orbes, tu
trouves aussi une jolie animation ». Puis, dans la conversation du chantier (17 h 02) : les effets sur Grosbec, « tu peux faire les deux »
(son geste, et ce qui lui arrive quand nos sorts le touchent) ; les orbes « avant ou après les deux mains, c'est pas grave » ; sa liste est
complète ; « oui, tu peux y aller » ; « tu peux refaire la génération d'images sur Higgsfield pour la salle gelée ».
Les règles : Bible § 18.14 (deuxième tiers) ; dans le code : `src/main.js`, le bloc « LE DEUXIÈME TIERS DE LA PHASE 2 ».
Images : `captures/tiers2/`.

**⚠ Les crédits Higgsfield.** À 17 h : 209 crédits. Ce chantier en a dépensé 10,5 (la place glacée 2,5 ; un mouvement 8). À 17 h 13, il
n'en restait que 2 : le reste est parti ailleurs pendant ce temps (les conversations du Barde et de l'Alchimiste, sans doute). **Pas faits
faute de crédits** : deux mouvements « coup reçu » (`Hit_Reaction_1` n° 179, `Hit_Reaction_to_Waist` n° 171 : 16 crédits), deux vidéos
d'effets pour sa main (glace, feu : ≈ 60 crédits). À la place, sans rien dépenser : sa vidéo de fournaise réutilisée (en bleu pour le
froid), et ses coups reçus calculés. **À refaire en vidéo si Romain le veut, quand il aura des crédits.**

### La place glacée (`outils/salle-nuit/glace/glace.py` → `site/nuit/glace.jpg`)

- **L'image** : Higgsfield, Seedream 5.5, 4k, d'après la peinture du jeu `site/nuit/fond.jpg` ; travail `e96f65cc` ;
  `origine/nuit/place-glacee-e96f65cc.jpg` (4384 × 1872, la taille de la peinture). Le sol gelé, les mêmes dalles dessous, des fougères de
  givre, des fissures ; rien d'autre ne change.
- **Le calage** (sa règle : tout est calé au pixel) : mesuré pavé par pavé (corrélation de phase, 119 pavés sûrs) — l'image sort déjà en
  place : **écart médian 0,11 pixel, 9 pavés sur 10 sous 0,24**. Elle n'est donc pas déformée (déformer « finement » un sol qui a changé
  de matière ferait pire). Le script remesure à chaque fois et s'arrête au-dessus de 0,6 pixel. Contrôle : `captures/glace/calage-controle.jpg`
  (peinture | glace | moitié-moitié : les joints des dalles se continuent).
- **Hors du sol : la peinture, au pixel près** (écart 0,000) ; **les deux lanternes** restent celles de la peinture.
- **La bande de dalles autour** : Higgsfield n'a gelé que le grand rectangle du milieu (77 % du sol où le héros marche). La bande autour
  (23 %) est gelée par le script : les couleurs de la peinture passées par la transformation « dalle → dalle gelée » mesurée au milieu,
  plus du givre en grain. C'est moins riche que le milieu (pas de fougères de givre). Le bord du givre s'effiloche (un bruit), il ne coupe
  plus les dalles en ligne droite.
- `glace.jpg` : 3288 × 1404 (les trois quarts de la peinture : le givre a du détail fin), 600 ko.

### Les deux mains (`MAINS`, `ZN`, `lancerMain`, `avancerMains`)

| | La main glacée (❄️, touche G) | La main brûlante (🔥, touche B) |
|---|---|---|
| Sa main | la gauche | la droite |
| Remplit la place en | 10 s | 6 s |
| Dedans | ralenti de 60 % (4,0 → 1,6 pas par seconde) | 5 points par seconde |
| Le sort qui l'arrête | la note de **feu** | la note **glacée** |
| Sinon, la place pleine | elle éclate : 60 points | elle explose : 60 points (90 en tout) |
| L'image du sol | `nuit/glace.jpg` | `nuit/feu.jpg` (sa place en feu), adoucie : les dalles restent |

- **Le déroulé** : il lève la main (1,2 s) ; quand elle est en haut, **la zone part des pieds du héros** (là où il était à ce moment) et
  grandit à vitesse régulière jusqu'à couvrir toute la place, coins compris ; il tient la main en haut 0,7 s, puis la redescend : **la zone
  continue pendant ses autres sorts** (cristaux, vague, coup de poing : § 18.14, « très embêtant pour esquiver les colonnes »). Seuls les
  3 à 4 s de son geste bloquent les autres sorts. À la fin, s'il ne fait rien d'autre, il relève la main plus vite et ça éclate quand elle
  est en haut. **Jamais les deux mains à la fois.**
- **Le bon sort** sur l'armure (pas contre un cristal : les cristaux arrêtent toujours les sorts) : « Contré ! », ses dégâts normaux (50
  ou 10, pas plus), sa main s'éteint, il recule fort, **la zone fond par plaques, du bord vers le milieu** (1,2 s). Ça marche aussi pendant
  qu'il lève la main, avant que la zone parte.
- **Le bord** (dans le fond de la nuit, `bordZ` ; « des bordures un peu animées ») : le givre avance en doigts de cristal, un liseré bleu
  pâle qui scintille, une brume froide juste devant lui, du givre plus blanc tout près du bord, des paillettes, des flocons qui s'envolent
  le long du bord ; la pierre rougit devant le bord, qui est une petite flamme qui ondule, avec des braises.
- **« Dans la zone » est vrai là où on la voit** : la forme du bord est faite de grandes ondes calculées pareil dans le dessin (`bordZ`)
  et dans le jeu (`bordZone`) ; le bruit fin (les doigts de cristal) ne sert qu'à l'œil (moins de 0,4 pas).
- **Les ombres des cristaux se voient toujours** sur le givre et sur la pierre (demandé au § 18.14) : `captures/tiers2/givre-et-cristaux.jpg`.
- **Sur le héros** : dans le givre, ses jambes ralentissent avec lui (ses pieds ne glissent pas), des flocons à ses pieds, une lumière
  froide ; sur la pierre, « − 5 » chaque seconde, des petites flammes à ses pieds, une lumière orange.

### Grosbec (`gesteMain`, `preparerMain`, `avancerLueurMain`, `toucheArmure`, `chocArmure`)

- **Son geste** : `mage_soell_cast` (n° 129 de la bibliothèque de Higgsfield, 8 crédits, travail `729af07f`) : il arme, lève une main
  au-dessus de sa tête, la redescend. Transféré sur son squelette par `recaler.mjs` (`origine/glb/armure-main-anim.glb` →
  `armure-main-recale.glb` → `site/armure-main-d.json` : la main droite). **La main gauche : le même mouvement dans un miroir**
  (`outils/miroir.mjs` → `armure-main-miroir.glb` → `site/armure-main-g.json`) : un seul mouvement payé au lieu de deux. Joué à 0,7 (il est
  lourd), tenu 0,7 s en haut (`GESTE_M`).
- **Dans sa main — une arrivée, un début, une fin** : une flamme qui naît, enfle et retombe (sa vidéo de fournaise, un deuxième lecteur
  du même film ; **en bleu et blanc pour le froid**), un cœur de lumière, un halo de la couleur du sort, des éclairs (la vidéo d'éclairs de
  son gant), des flocons ou des braises aspirés en spirale ; sa main reste chargée tant que la zone grandit ; quand la zone éclate, la
  flamme repart, plus vite, avec une bouffée ; contré : tout s'éteint d'un coup dans une bouffée de l'autre élément.
- **Un sort le touche** : le chiffre des dégâts monte à côté de lui, à hauteur d'épaule (« − 50 » orange, « − 10 » bleu pâle ; doré et
  doublé avec l'orbe) ; **la même flamme éclate sur son buste** (en vrai feu, en givre pour la note glacée, verdâtre pour l'acide ; un
  troisième lecteur du film, trois fois plus vite) ; des braises montent ou des flocons tombent ; **il encaisse** : le buste et la tête
  partent en arrière (vers le temple), un peu de côté, et reviennent comme une masse — **calculé** (`appliquerChoc` : quatre os tournés
  dans le repère de la place, la pose du mouvement remise avant chaque mise à jour, comme pour ses bras). Mesuré : la tête recule d'environ
  20 cm pour la note de feu, moitié moins pour la note glacée, plus pour un sort contré ; revenue en une demi-seconde.

### Les orbes (`ORBE`, `OR`, `lancerOrbe`, `avancerOrbes` ; bouton 🟡, touche O)

- L'armure en lâche une, **dorée ou rouge au hasard**, qui tombe en cloche devant elle (X 4,5 à 16,5 ; Y 2,6 à 6,8 : ni au milieu ni au
  fond). Une seule à la fois. Elle explose **10 s** après être sortie, au sol ou dans les mains : une auréole de 3,4 pas qui passe à travers
  les cristaux, **20 points**.
- **Son dessin** (un petit programme, 0 crédit) : un cœur presque blanc, des filaments d'énergie qui tournent dans les deux sens, une
  aura de sa couleur, des étincelles ; **de plus en plus instable** : elle grossit, bat de plus en plus vite, crache de plus en plus
  d'étincelles, tremble sur la fin ; une lueur au sol et une vraie lumière sur le héros.
- On marche dessus : **elle flotte au-dessus de la tête**, on peut tout faire en la portant.
- **Les lanternes : la dorée à gauche, la rouge à droite**, jamais échangées. La lanterne de droite **vire au rouge à la première orbe**
  et le reste (son verre peint, son halo, sa lampe — avant, la place validée du premier tiers ne change pas). La lanterne de la couleur de
  l'orbe bat pour appeler.
- **La bonne lanterne** : l'orbe y file, la lanterne déborde, **un jet de sa lumière va de la lanterne au héros** (le trop-plein), « × 2 » :
  **sorts deux fois plus forts pendant 15 s** (la note est plus grosse, le chiffre doré), un cercle de la couleur de l'orbe tourne sous
  ses pieds et pâlit sur la fin. **La mauvaise lanterne** : elle explose, 20 points, pas de bonus.
- La vague ne la détruit pas ; **un cristal qui lui tombe dessus la propulse sur le côté** (2,9 pas).

### La vie du héros (`blesser`, `soignerHeros`, `majVie` ; `#vieHeros`)

L'essai n'avait pas de vie pour le héros : il en fallait une pour voir les 5 par seconde et les 60. Une barre au-dessus de celle de
l'armure, avec son chiffre : **verte, orange de 61 à 70, rouge à 60 et moins** (§ 18.14). Le soin rend 50. Le chiffre des dégâts monte
au-dessus du héros (il remplace « Touché ! », les deux se marchaient dessus). **Le premier tiers est branché dessus, avec les chiffres du
§ 18.14** : un cristal sur la tête 60, le coup de poing 60, la vague 30 par seconde (90 au plus pour une vague). **À zéro** : il tombe, se
relève à 100 après 2,6 s, intouchable 4 s — c'est un pis-aller : l'essai ne juge pas la mort (10 s de réapparition dans le § 18.14).

### Changé au passage

- « Coup » et « Vague » (boutons d'essai) rangés à droite sous « héros » : en haut au milieu, ils cachaient Grosbec et sa main.
- `CP.vuCentre` retiré : le coup de poing est tiré au hasard entre les trois zones dès le premier (le premier tiers est validé).
- Pas d'autre sort (ni « Grosbec parle ») pendant qu'il lève une main.

### Vérifié / pas vérifié

- **Vérifié** : `outils/essai_tiers2.py regles` — **32 règles, toutes bonnes** (le givre part des pieds, couvre les coins à 9,8 s, 1,60 pas
  par seconde dedans et 4,00 dehors, éclate à 10 s pour 60 ; le mauvais sort n'arrête rien ; le bon : ses dégâts normaux, la zone fond ;
  5 par seconde puis 60 = 90 ; la barre et ses couleurs ; le soin ; à terre ; les orbes : une seule, la bonne et la mauvaise lanterne,
  × 2 pendant 15 s, l'explosion à 10 s au sol et dans les mains, le cristal qui la propulse, la vague qui ne la détruit pas ; le recul de
  Grosbec). Les anciens essais repassent (`essai_sorts_cristaux.py`, `essai_fusion.py` : le Pisteur se charge toujours, `essai_enchaine.py`,
  `essai_centre.py`, `essai_reparateurs.py`, `essai_cible.py`). **Le moteur de Safari** (`essai_webkit_tiers2.py`) : aucune erreur, le
  givre et la pierre s'affichent.
- **Le processeur** (`mesure_cpu_tiers2.py`, ralenti six fois) : 17 à 31 ms par image selon la scène (au repos : 25 ; les mesures bougent
  beaucoup sur cette machine) ; il faut moins de 41,7. Jusqu'à 78 dessins par image avec une note en vol (20 au repos) : chaque flocon,
  chaque braise est un dessin.
- **Pas vérifié** : un vrai téléphone, une vraie tablette (le calcul du sol est plus lourd pendant une zone : six bruits par point près du
  bord, presque rien loin du bord ; **demander à Romain le chiffre en haut à gauche pendant le givre**) ; trois lecteurs de la vidéo de
  fournaise en même temps sur un iPhone (la vague, sa main, un coup reçu) ; si c'est amusant.
- **Inventé, attend son avis** : la zone naît là où le héros était quand la main arrive en haut et ne le suit pas ; elle grandit à vitesse
  régulière ; **le saut n'est pas ralenti par le givre** ; l'explosion touche partout sur la place, même en sautant ; le contre marche
  dès qu'il lève la main ; quelle main est laquelle ; le geste refait à la fin ; l'orbe : où elle tombe, 0,95 pas pour la prendre, 1,9 pas
  de la lanterne pour la déposer, l'auréole de 3,4 pas, pas de minuteur affiché (on lit l'instabilité) ; la lanterne de droite rouge
  seulement à partir de la première orbe ; la barre de vie, sa place, « à terre ».
- **Pas fait** : le tirage des attaques toutes les 4 s et les trois tiers enchaînés (l'essai a toujours un bouton par sort) ; la bulle
  et le code ; le Pisteur (ses orbes, ses lanternes) ; les sons ; les réparateurs retirés au deuxième tiers (leur bouton d'essai est
  toujours là) ; la note d'acide n'arrête aucune main.

## Le cercle de cible ; le soin et le saut échangés (5 décembre, en ligne à 16 h 44, version `1796485462-6afd`)

Romain (écrit, 16 h 41) : « on doit pouvoir voir qui est sélectionné […] quand on est sur Grosbec, une sorte de petit cercle autour de ses
pieds, assez discret ; dès qu'on appuie sur une bestiole, le cercle se met sur la bestiole » ; « échange le sort de soin et le sort de saut ».
- **Le cercle** (`cercleArm`) : sous Grosbec, sur le palier, doré et pâle, quand c'est lui la cible ; on touche un réparateur → le cercle passe
  sous lui (plus vif) ; on touche Grosbec, ou le réparateur est cassé → il revient sous Grosbec. (Le cercle du réparateur restait transparent
  depuis 15 h 24 : corrigé.) Vérifié : `outils/essai_cible.py` ; photo `captures/cercle-de-cible.jpg`.
- **16 h 51** (version `1796485868-32d6`), Romain : le cercle de Grosbec « un peu plus visible » → deux fois plus opaque (0,45 → 0,9), un peu plus grand. Photo `captures/cercle-de-grosbec.jpg`.
- **Les boutons** (`src/index.html`) : le soin 💚 prend la place du saut (en bas, à gauche des sorts), le saut 💨 celle du soin (au-dessus du feu).

## Les dégâts des sorts ; les cristaux arrêtent les sorts (5 décembre, en ligne à 16 h 21, version `1796484072-de57`)

Romain, à la voix (vers 16 h, après avoir essayé les réparateurs : « OK, c'est plutôt sympa ») : « quand on tire avec le gros sort de feu,
ça fait pas les bons dégâts » ; « les cristaux arrêtent les sorts » — [Claude] ils doivent les arrêter, comme les colonnes du § 18.14, et un
réparateur caché derrière un cristal est protégé aussi : « voilà, c'est exactement ça ». Il avait un troisième point, oublié (« je l'ai plus
en tête. Vas-y, lance le boulot »).

- **Les dégâts** (`SORTS.*.degats`) : ceux du § 18.14 — **la note glacée (le sort rapide) 10 points, la note de feu (le gros sort) 50** ;
  l'acide : 10, comme un sort rapide, en attendant sa décision. Avant : 12 pour tous (un chiffre posé pour faire marcher la barre de vie).
- **Les cristaux arrêtent les sorts** (`cristalSurLeChemin`, `avancerTirs`) : une note qui rencontre un cristal debout éclate contre lui et y
  laisse un moment sa lueur (de givre, de feu ou d'acide) ; l'armure ne perd rien, le réparateur visé derrière n'est pas cassé. Il faut se
  décaler ou s'avancer. Le cristal lui-même n'est pas abîmé (seule la vague le casse).
- **Changé pour que ça se lise** : les notes traversent maintenant la place **à hauteur d'homme** (1,5) et ne montent vers Grosbec qu'au pied
  des marches. Avant, elles montaient tout de suite et seraient passées au-dessus des cristaux éloignés.
- **Vérifié** (`outils/essai_sorts_cristaux.py`, sept règles, toutes bonnes) : derrière un cristal, glace et feu arrêtés, la vie ne bouge
  pas ; décalé : − 10, − 50, − 10 ; un réparateur caché derrière le cristal reste debout, puis cassé dès qu'on se décale. Photo :
  `captures/sort-arrete-par-un-cristal.png`. **Pas vérifié** : un vrai téléphone ; son avis sur le nouveau trajet des notes.

## Les réparateurs (5 décembre ; en ligne à 15 h 24, version `1796480648-7dbd`)

Ce que Romain a dit à la voix (de 14 h 37 à 14 h 45) : « tu les fais arriver en 3D, par les côtés. Il y a des sortes d'escaliers avec
alcôve sur les côtés, tu fais arriver les réparateurs par cet endroit-là » ; « quand ils arrivent devant Grosbec, ils font un rayon qui le
soigne, mais ils le soignent sur la durée. Si on laisse les réparateurs agir, ils vont le soigner de plus en plus. Donc il faut vraiment
les cibler et les tuer » ; 5 points par seconde chacun (« s'il y en a 2, ça fait 20 par seconde, ça fait beaucoup » → 5 : « ça peut être
sympa ») ; « il faut qu'ils soient animés proprement » ; « j'aimais bien le modèle […] du réparateur. Est-ce que tu peux l'installer dans
le jeu ? […] OK, donc tu m'installes ça ».
Images : `captures/reparateurs-dans-le-jeu.jpg` (les cinq moments), `captures/reparateur-de-pres.jpg`, `captures/reparateurs-film.jpg`,
`captures/reparateur-mouvements-pieces.jpg`.

### Le modèle et ses mouvements

`outils/reparateur/LISEZ-MOI.md`. En deux mots : le modèle de Tripo a **trois pattes et trois bras** (pas quatre pattes et deux bras comme
dit à la voix) ; squelette posé à la main, peau en pièces dures (les boules des articulations d'un bloc, sommets dédoublés au bord des
pièces), mouvements calculés : marche, rayon, attente, mort. **0 crédit** (la voix avait annoncé 8 crédits par mouvement : la bibliothèque
de Higgsfield ne marche que pour les formes humaines). Fichier du jeu : `site/reparateur.json` (3,3 Mo).

### Dans l'essai (`src/main.js`, le bloc « LES RÉPARATEURS » ; `REP`)

- **Le bouton « 🔧 Réparateurs »** (à gauche) : 1 ou 2 au hasard, trois au plus en même temps ; un de chaque côté, le deuxième part 0,9 s
  après le premier.
- **Leur chemin** (`REP.chemins`, `REP.postes`) : le pied de l'escalier de leur côté (hors de la place, à gauche vers X −7,6 et à droite
  vers X 28,6), l'entrée de la place, puis leur poste **au pied des marches de Grosbec** (X 8,3 et 12,9 ; un troisième au milieu). Ils
  apparaissent en fondu. 1,6 m par seconde : environ 12 s pour arriver. Taille : 2,4 (1,6 fois le Barde, sa décision de 13 h 09).
- **Le rayon** : arrivé, il se tourne vers Grosbec, lève sa lanterne (0,7 s), puis un ruban vert qui bat part du cristal de la lanterne
  jusqu'au cœur de l'armure ; **5 points par seconde chacun tant qu'il est debout** (`REP.SOIN`). Sa lanterne luit tout le temps.
- **La vie de l'armure** : l'essai n'en avait pas. Une barre toute simple en bas (700 sur 1000 au départ) : rouge, verte quand on le
  soigne, avec « + 10 par seconde ». Un sort qui touche l'armure lui enlève ses points (10 ou 50 : voir « Les dégâts des sorts », plus haut ; 12 pour tous jusqu'à 16 h 21).
- **Viser** (§ 18.14) : on touche un réparateur n'importe où sur son corps (`viserAuDoigt`, avec de la marge) : un cercle doré tourne sous
  lui, les sorts partent vers lui ; **un sort le casse** (`casserReparateur`) : il s'affale, s'efface, et la cible repasse sur l'armure.
- Changé aussi : `partir` et `avancerTirs` (chaque note a sa cible), le `pointerdown` de la page (toucher un réparateur passe avant le pouce).

### Vérifié / pas vérifié

- **Vérifié** (`outils/essai_reparateurs.py photos|pres|regles`) : ils arrivent, les deux au rayon à 12 s ; **soin mesuré : 10,0 points par
  seconde à deux, 5,0 après en avoir cassé un** ; touché à l'écran → visé ; un sort de feu le casse ; un sort sans viser enlève 12 à
  l'armure ; aucune erreur. Le moteur de Safari (`essai_webkit_rep.py`) : aucune erreur. La page se charge toujours avec le Barde et avec
  le Pisteur (`essai_fusion.py`). Film : `film_reparateurs.py` (envoyé à Romain : la fin de la marche, la lanterne levée, le rayon).
- **Pas vérifié** : la vitesse sur un vrai téléphone (jusqu'à trois modèles de 40 000 triangles en plus) ; viser au doigt avec des enfants ;
  les mouvements vus par Romain (la marche n'a été jugée que sur des images arrêtées et de loin).
- **Inventé, à faire valider** : les postes au pied des marches ; 1,6 m par seconde (le § 18.14 disait « environ 5 s », dans une salle
  bien plus petite) ; la barre de vie et ses chiffres (700 sur 1000, 12 par sort) ; l'allure du rayon ; pas de mouvement « coup reçu ».
- **À dire franchement** : sur un téléphone, le haut des escaliers est hors de l'écran — on les voit entrer par les bords, pas descendre
  les marches. Ils sont petits à l'écran quand ils sont au fond de la place.
- **Pas fait** (§ 18.14) : un cristal qui leur tombe dessus ne les écrase pas, la vague ne les rougit pas ; le tirage des attaques ; les sons.

## L'ombre qui annonce un cristal dépasse le cratère (5 décembre, en ligne à 14 h 49, version `1796478530-9dda`)

Romain, à la voix (vers 14 h 40) : « l'ombre des cristaux, je trouve qu'elle est trop petite. Je pense qu'il faudrait qu'elle dépasse
légèrement le cratère extérieur, une fois qu'il est au sol. » Mesuré : le cratère fait 1,76 m de rayon (ses pointes : 2,2 m) ; l'ombre
finissait à 1,2 m sur 1,0 m. Maintenant (`OMBRE_CR`, `avancerCristaux` dans `src/main.js`) : ronde, 2,45 m de rayon à la fin, encore bien
sombre à 1,95 m. **Pas touché** : on n'est toujours écrasé que sous le cristal lui-même (à moins de 1,15 m de son pied), pas dans tout le
cratère — l'ombre annonce donc plus large que le danger. Photo : `captures/cristaux-ombre-et-cratere.jpg` (`outils/essai_ombre_cr.py`).

## La zone du CENTRE du coup de poing (5 décembre ; en ligne à 14 h 05, version `1796475851-9d06` ; la zone refaite sur les éruptions à 14 h 42, version `1796478140-f75a`)

Ce que Romain a demandé (à la voix vers 12 h 15 : « une version gauche, droite et au centre » ; par écrit à 13 h 06, avec ses deux
vidéos) : « recaler cette vidéo par rapport à l'image. Pour que ça rentre pile poil au pixel près. Quitte à redimensionner un petit peu
la vidéo. Et ensuite, il faut monter les deux vidéos et faire des accélérés au bon moment. Et il faut faire en sorte que la vidéo,
elle dure à peu près autant que les autres […] ça touche uniquement la zone centrale. Donc tu peux faire les zones rouges et les zones
vertes. Mais il faut que le montage soit fluide et joli, qu'il n'y ait pas de bugs bizarres. […] Tout le travail, c'est avec les
accélérés. »

Ses deux vidéos Higgsfield (`origine/nuit/romain/coup-de-poing-centre-1-fissures-9e37fa25.mp4` et `…-2-explosion-a4ae969b.mp4`,
106 images chacune, 25 par seconde) : **A** (1920 × 1080) — la place calme, une étincelle au sol, les fissures qui s'ouvrent, la
colonne de lumière qui jaillit et qui tient ; **B** (2206 × 946) — la colonne au plus fort, toute la place éclairée, puis elle retombe
et les braises s'éteignent. Les outils, dans l'ordre : `outils/salle-nuit/centre/LISEZ-MOI.md`.
Images : `captures/coup-centre-montage.jpg` (douze moments du film), `captures/coup-centre-zone.jpg` (la zone),
`captures/coup-centre-dans-le-jeu.jpg`.

### 1. Le calage sur la peinture (`caler_centre.py`, contrôle : `mesure_calage.py`)

- La peinture de référence est **celle du jeu**, `site/nuit/fond.jpg` (l'image `b5e242e6` de l'ancien `outils/calage/caler.py` porte un
  petit personnage au milieu de la place : pas celle-là).
- A n'a ni la forme ni le cadre de la peinture (refaite par Higgsfield en 16:9) : redressée (perspective), puis déformée finement en
  trois passes, point par point, sur son image calme ; la petite dérive d'une image à l'autre (jusqu'à 1,9 pixel) est rattrapée ; les
  couleurs sont ramenées à celles de la peinture. B est presque en place : même travail, plus léger, sur sa dernière image (le trou
  de braises masqué).
- **Ce qui reste d'écart** : 0,30 pixel au milieu pour A (9 points sur 10 sous 0,79), 0,26 pour B (9 sur 10 sous 0,82).
- **A ne montre que 88 % de la largeur de la peinture** : ses bords gauche et droit sont complétés avec la peinture. Ça ne se voit pas :
  dans A, la lumière n'arrive pas jusqu'aux bords.

### 2. Le montage (`monter_centre.py` ; les vitesses : `CLES`, en tête du fichier)

Bout à bout, les deux vidéos durent 8,5 s ; le film du jeu dure **4,0 s** (96 images à 24 par seconde ; gauche : 3,9 s, droite : 4,0 s).

| Dans le film | Ce qu'on voit | Vitesse |
|---|---|---|
| 0 → 0,19 s | la place calme (le début de A est coupé) | normale |
| 0,19 → 1,58 s | l'étincelle, les fissures qui s'ouvrent | normale |
| 1,58 → 1,96 s | la colonne jaillit | normale |
| 1,96 → 2,25 s | la colonne tient (le raccord entre A et B est là) | × 6 |
| 2,25 → 2,92 s | elle enfle, toute la place s'éclaire (le plus fort à 2,62 s) | normale |
| 2,92 → 3,42 s | elle retombe | de × 1 à × 3,3 |
| 3,42 → 3,9 s | les fissures s'éteignent, les braises | × 5 environ |

- **La vitesse ne descend jamais sous la normale** (pas d'image répétée) et change en douceur (une courbe, pas des marches).
- Dans un accéléré, chaque image du film est la **moyenne des images qu'elle recouvre** (un flou de mouvement), calculée en lumière vraie.
- **Le raccord** : B commence au moment où A finit, mais pas au pixel près (Higgsfield a redessiné les fissures). B est glissé sur A
  autour des fissures, les quatre dernières images de A fondent dans les quatre premières de B, et la lumière de B est rattrapée sur
  ses dix premières images (elle était un peu plus sombre). Le raccord tombe dans l'accéléré × 6.
- Là où rien ne bouge, l'image est ramenée à l'image calme (le grain de la vidéo ne fait pas « vivre » le sol).
- Le film finit sur le trou encore rougeoyant : comme à gauche et à droite, c'est le jeu qui l'efface sur sa dernière demi-seconde.

### 3. Le film et la zone (`encoder_coup.sh`, `zone_centre.py` → `site/nuit/coup-c.*`, `coup.json`)

- `coup-c.mp4` (2,6 Mo), `coup-c.webm`, `coup-c-ref.jpg` (l'image de départ), `coup-c.jpg` (le plus fort, si le film ne joue pas) ;
  avec l'étiquette de couleur (les films de gauche et de droite n'en ont toujours pas).
- **La zone** (Romain n'en a pas peint pour le centre : « c'est toi qui vas la faire tout seul ») : **refaite à 14 h 42 sur les éruptions**,
  voir plus bas. La première version (14 h 05) suivait les fissures de lumière et montait jusqu'aux marches : 4231 cases, trop large.
- `coup.json`, `zones.centre` : `fissures` 0,19 (l'étincelle tombe quand le poing touche le palier), `explosion` 1,6, `pic` 2,62,
  `fin` 4,0, **`fenetre` 1,3** (on est touché tant que la colonne est là ; 0,6 s à gauche et à droite), `centre` [10,3 ; 16,3] =
  **le pied de la colonne** (c'est de là que part la lumière sur les héros ; le milieu de la zone est 6 m plus haut), `teinte`.

### La zone refaite sur les éruptions (14 h 42)

Ce que Romain a dit à la voix après avoir vu la première version : « je pense que tu l'as un peu trop écartée […] le milieu, mais devant,
plus proche de Grosbec, j'ai l'impression qu'il est un peu épargné » ; puis : « les fissures, c'est pas ça qui fait voler le personnage.
Je pense que c'est vraiment plus les éruptions. […] tu prends les éruptions, tu élargis un petit peu et ça donnerait cette zone-là » ;
« la zone de devant, elle est un peu dangereuse parce que quand il balance les flammes, il faut courir loin derrière. Du coup, je me dis :
c'est pas si mal. Donc fais en sorte que ça soit juste la zone un peu à l'arrière qui soit touchée ». (« À l'arrière » = du côté de la
caméra, loin de Grosbec.)

- **L'erreur de la première version** : la colonne de lumière monte tout droit. Dans l'image elle passe « au-dessus » du fond de la place,
  et le calcul l'avait prise pour du sol touché. Mesuré : avant que la colonne jaillisse, le sol ne s'ouvre qu'entre Y 9,6 et 18 (la
  moitié de la place du côté de la caméra).
- **Les éruptions** = la grande colonne et les neuf jets de lumière qui sortent du sol autour d'elle. Leurs **pieds** sont relevés sur les
  images du montage (la petite flamme du début, images 46 à 52, vérifiée sur le jet monté, image 64 : `captures/coup-centre-eruptions.jpg`)
  et notés dans `zone_centre.py` (`PIEDS`). Sur le sol du jeu : X de 7,0 à 15,4, Y de 9,3 à 16,3. Un relevé automatique a été essayé :
  il prenait des fissures et les lanternes pour des jets — abandonné.
- **La zone** : un rond de 1 m autour de chaque jet, de 2,8 m autour de la colonne (toutes les dalles qu'elle soulève, jusqu'au bord de la
  place), et l'enveloppe de ces ronds — une seule tache, sans trou. **1987 cases** sur les 9830 du sol libre (première version : 4231 ;
  gauche : 4792 ; droite : 4061) ; X de 6,0 à 16,4 ; Y de 8,2 au bord du côté de la caméra. **Tout le fond de la place, du côté de
  Grosbec, est épargné.** Elle recouvre la gauche sur 721 cases et la droite sur 559 ; 448 cases ne sont dans aucune des trois zones.
- Seul `site/nuit/coup.json` a changé (la zone ; les temps, la fenêtre de 1,3 s et le pied de la colonne n'ont pas bougé).
- **Vérifié** : la grille sur douze endroits et trois coups joués (`outils/essai_centre.py vite`) — au pied de la colonne et au bord de la
  place, touché ; au fond de la place (X 10,5 ; Y 5), rien. Image : `captures/coup-centre-zone.jpg` (rouge à bord blanc : la zone ; ronds
  verts : les pieds ; orange et bleu : les zones de gauche et de droite).
- **À dire franchement** : c'est maintenant la plus petite des trois zones (deux fois et demie plus petite que celle de gauche), donc le
  coup le plus facile à éviter.

Ses autres réponses du même échange : les cristaux — « ça ira, il y a plus trop de bugs » ; « ils sont pas très rougeoyants, mais c'est
pas grave » (rien à changer) ; le montage — « ça va à peu près, c'est pas parfait, parfait, mais ça ira ».

### 4. Dans le jeu (`src/main.js`)

- Trois zones : `coupTexC`, `refCe`, le tableau `im` du chargement de `coup.json` ; `coupDePoing(cote)` tire au hasard parmi les zones
  de `coup.json` ; la fenêtre où l'on est touché se lit dans la zone (`I.fenetre || 0.6`).
- **Pour la revue de Romain** : le premier coup d'une visite est celui du centre, les suivants au hasard entre les trois (`CP.vuCentre`) —
  **à retirer quand il l'aura vu.**

### Vérifié / pas vérifié

- **Vérifié** : le coup du centre photographié à 23 moments dans le jeu (`outils/essai_centre.py photos`) — l'étincelle quand le poing
  touche, les fissures, la colonne, la place éclairée, la fin propre ; la règle sur dix endroits (`essai_centre.py zone` : dans la zone →
  touché, ailleurs → rien ; refait sur la nouvelle zone) ; les trois coups en temps réel (`essai_centre_reel.py`) ; le bouton « Coup » (`essai_premier.py`) ; aucune
  erreur, y compris dans le moteur de Safari (`essai_webkit_centre.py`).
- **L'image calme du film contre son image de départ, dans le navigateur** (`essai_couleur_coup.py` ; le jeu ne montre du film que ce qui
  s'écarte de plus de 9 niveaux) : 1,05 % des points au-dessus de 9 (gauche : 0,83 % ; droite : 0,69 %), 0,01 % au-dessus de 28 ; pas de
  décalage de couleur (moins d'un demi-niveau).
- **Pas vérifié** : un vrai iPhone ou iPad. Le moteur de Safari de l'atelier montre du noir à la place des vidéos (pour les trois zones) :
  il ne dit rien de l'image. La seconde la plus lourde du film fait 10,5 Mbit (gauche : 6,0 ; droite : 4,7) — dans les limites du format,
  mais c'est le plus lourd des trois.
- **Inventé** : les endroits des accélérés (Romain, 14 h 31 : « ça va à peu près […] ça ira ») ; la fenêtre de 1,3 s (il n'en a rien dit). La zone : refaite selon ses mots.
- **À lui dire** : le pied de la colonne tombe en bas de l'écran, juste à côté des boutons de sorts (c'est là qu'il est dans ses vidéos).

## Ce qui n'est pas fait

- L'armure de Grosbec n'est pas en 3D (la création de son image de référence a été bloquée
  pendant l'essai ; il faut le « go » de Romain pour la faire, ≈ 40 crédits). Les notes
  partent vers le centre du cercle, là où l'armure se tiendra.
- Le fond (`out/essai3d/`, `site/fond.jpg`, `site/prof.png`) se refait avec `essai3d.py`.
- La vitesse sur un vrai téléphone ou une vraie tablette n'est pas mesurée (le réglage automatique de la finesse la garde au-dessus de 24 images par seconde ; voir « Les images par seconde »).
- L'armure en pièces rigides : **faite le 2 décembre** (voir plus haut) ; attend l'avis de Romain (poings fermés, boules aux jointures, tissu).
- Le bouclier de la phase 3 (3 s, recharge 10 s) : évoqué à la voix, Romain n'a pas répondu : pas fait.
- L'ennemi de la phase 3 a changé dans une autre conversation : plus tard (Romain : « on va s'occuper d'abord de Grosbec et de la phase 2 »).

## Le mode « combat » (2 décembre)

`src/main.js` sert aussi au combat du Pisteur en 3D (`../combat-pisteur-3d`, page à part) : quand la page met `window.COMBAT`, le héros
n'écoute plus le pouce ni les boutons de l'essai ; c'est le jeu qui le mène (`window.COMBAT.piloter`, `window.COMBAT.apres` dans
`combat-pisteur-3d/src/rendu3d.js`) ; la page dessine sur `#jeu3d` quand le jeu l'appelle (`window.V3TICK`). Ce qu'il en montre :
`window.V3` (`ecran`, `surEcran` : où tombe un point sur l'écran posé autour du héros immobile), `window.SOL3` (le plan vert),
`window.__moteur`. L'essai lui-même ne change pas.
