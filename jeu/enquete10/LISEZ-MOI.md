# L'enquête 10 en vrai — l'interface finale (8 décembre 2026)

**9 déc., 21 h — LES CHARGEMENTS QUI NE COINCENT PLUS, LE GO INSTANTANÉ (LE JEU LANCÉ DERRIÈRE L'ÉCRAN), PLUS DE TEXTES D'EXPLICATION,
« TOURNE TON TÉLÉPHONE » — EN LIGNE (`main`, commit `839a954`) — PAS ENCORE REJOUÉ PAR ROMAIN**
Romain, 18 h 47, à la voix : « j'ai des problèmes dans le chargement. Ça bloque au chargement. Ça arrive assez souvent […] il faut que tu
règles vraiment ce souci » ; « Quand on fait le Go ensemble […] pour lancer la phase 2 […] quand j'appuie sur Go, c'est pas instantané
[…] ce que tu peux faire, c'est déjà lancer le jeu et ensuite tu viens coller ce message dessus […] dès qu'on appuie, au moins, il y ait
0 seconde d'attente » ; « j'aimerais qu'on enlève tout ce qui est écriture de tutoriel dans tous les jeux. Je pense surtout à la phase 1,
au jeu du Barde […] Dans le jeu de l'alchimiste […] Enlève-moi aussi tous les textes écrits de Gros bec. Comme ça fera un peu de place.
Pour le sage aussi […] Sauf pour les sorts […] à chaque fois qu'on prend un parchemin. Ça, c'était bien […] à l'enquête 10, ils
connaissent tous les jeux ». 18 h 49 : « j'aimerais bien que tu dises qu'il faut tourner le téléphone en mode paysage avant que le jeu se
lance. Que ça soit dans un menu pour prévenir que le prochain jeu sera en paysage. »

### 1. Les chargements
**La cause n'est pas prouvée** (ça ne coince pas sur la machine, et Romain n'a pas dit à quelle phase ni sur quel appareil). Ce qui a été
trouvé en cherchant, et corrigé — tout ce qui pouvait attendre pour toujours a maintenant une limite et se relance SEUL :
- **400 lectures d'un coup à chaque lancement** : pour savoir ce que la boîte de la tablette contenait déjà, la coquille relisait CHAQUE
  fichier gardé (les 300 Mo passaient par la mémoire, juste avant de charger le combat). Mesuré dans le moteur de Safari (Playwright
  WebKit) : + 350 Mo, puis 960 Mo au moment du GO de la phase 1. Maintenant : la liste des noms (`keys()`) et un petit index des empreintes
  gardé dans la boîte (`__index.json`) — plus aucun fichier relu (700 Mo au même moment). La première fois avec cette version, l'index
  est refait une fois, deux fichiers à la fois (`reconstruireIndex`).
- **Le pont redemandé au réseau à chaque phase** : `pont.js` et `ponts/*.js` étaient « toujours redemandés au serveur », en tête de chaque
  page de combat — un wifi qui hésite à ce moment-là, et la page restait blanche. Ils sont maintenant dans le manifeste (groupes
  `coquille` et `ponts`), donc dans la boîte. Seuls `index.html` et `manifeste.json` vont au réseau (5 s au plus dans `sw.js`, puis la
  copie de la boîte).
- **Les polices demandées à Google** par six pages sur huit et par la coquille (une feuille de style en tête : tant qu'elle ne répond
  pas, la page n'affiche rien et ses programmes attendent). Elles sont dans le site (`src/polices/`, 17 fichiers, 0,35 Mo, licence OFL,
  prises dans les paquets `@fontsource/*`) ; `assembler.py` remplace les liens par des `@font-face` écrits dans la page
  (`polices_locales`, et la marque `<!--POLICES …-->` de la coquille). **Plus aucune demande hors du site.**
- **Le téléchargement** (`telecharger`, `lireFichier`) : un fichier dont plus rien ne vient pendant 12 s est abandonné et redemandé (cinq
  essais ; avant : attente sans fin) ; sa taille est vérifiée ; le manifeste : 8 s, trois essais, puis celui de la boîte ; la boîte qui ne
  s'ouvre pas (son service qui ne s'installe pas) : 12 s, puis on continue sans son service ; tout immobile 40 s : il repart de lui-même
  (trois fois) ; une erreur : trois reprises toutes seules avant de laisser « Réessayer ».
- **Dans chaque page** (`pont.js`) : chaque `fetch` de la page lit droit dans la boîte (sans passer par le « service worker ») et le
  fichier est lu en entier avant d'être donné à la page ; 8 s sans un octet : relu, une fois par la boîte puis par le réseau, quatre
  essais (`lireSolide`) ; une image qui ne vient pas en 10 s est redemandée (`suivreImage`).
- **Une page qui ne bouge plus** (`coince`) : rechargée UNE fois toute seule (« Ça coince un peu… On réessaie tout seul. »), et le bouton
  « Réessayer » seulement si elle recoince. Chaque adaptateur dit sa patience (`patience` : 20 s par défaut, 45 s pour la phase 2, 30 s
  pour le Pisteur et la phase 3) et ce qu'il attend (`diag`).
- **Le temps « vivant »** (`VIE`, dans la coquille et le pont) : toutes ces gardes comptent le temps passé à ATTENDRE, pas celui où la
  tablette travaille (une page qui déplie un gros modèle pendant 6 s n'est pas coincée). Sans ça, dans le moteur de Safari, 23 fichiers
  étaient relus pour rien pendant le chargement de la phase 2.
- **Le dernier souci est gardé** (`souci`, `localStorage` « e10-soucis ») et écrit en tout petit, gris, au bas de l'accueil
  (« dernier souci : 9/12 20 h 12 — phase 2 · 98 % · base 111111 · films 15/16 · … »). **Si Romain dit que ça recoince : lui demander
  une photo de cette ligne** (et de l'écran figé) — c'est ce qui dira enfin où.
- Au passage : la phase 2 arrive à son écran GO en 13 s sur la machine (40 s avant).

### 2. Le GO instantané : le jeu est lancé derrière l'écran
Avant, TOUT se faisait dans le toucher de GO : les films débloqués (une vingtaine, lancés et arrêtés d'un coup), le son réveillé — pour
le Pisteur, son moteur de son fabriqué à ce moment-là —, le combat créé. Maintenant (`pont.js` : `suivre`, `go` ; `adaptateur.armer`,
`arme`, `partir`) :
- quand la page est prête, **son combat est lancé derrière l'écran « 3, 2, 1… GO ! », retenu** ; l'écran est un voile (on voit le jeu
  derrière) ; pendant la demi-seconde où il se lance, le bouton GO tourne ;
- **le son reste fermé jusqu'au GO** (phases 2, 3, 4) : le moteur de son de la page est arrêté dès sa création et ses réveils sont
  retenus (`sonFerme`, `P.ouvrirSon`) — la musique et la voix demandées par le jeu lancé d'avance attendent, et partent au toucher ;
- **GO ne fait plus que lâcher** : phase 2 de ceux de devant, `partirCombat()` de l'essai (ajouté dans `essai-3d/src/main.js` :
  `demarrerCombat(tiers, true, enAttente)`, `P2.attente` — rien ne change pour la page d'essai seule) ; phase 2 du Pisteur, sa propre
  pause (`enPause`) levée, `p2Go0()` ; phase 3, son GO jaune touché (`jaune()`), et `caler()` en mode tout seul ;
- **les films** sont essayés SANS toucher pendant le chargement (permis pour un film muet sur la plupart des appareils) ; si l'appareil
  refuse (iPhone ou iPad en mode économie d'énergie), un premier écran avec un seul bouton jaune ▶ donne ce toucher, puis l'écran GO
  (`P.debloquer`, `P.refus`, état `toucher`) — c'est le seul cas où l'on touche deux fois, et ce n'est plus le même bouton.
- La phase 1 n'a pas de GO commun : rien de changé (son ▶). La toute fin (phase 4) est légère : rien à lancer d'avance.

### 3. Plus de textes d'explication (dans l'enquête 10 seulement)
Les pages des combats ne sont PAS changées dans leurs dossiers (leurs pages d'essai gardent leurs textes) : `assembler.py` retouche la
copie (`RETOUCHES` : chaque morceau doit s'y trouver exactement une fois, sinon l'assemblage s'arrête) et l'adaptateur décide.
- **Barde** (`ponts/barde.js`, `E10_TEXTE`) : sa fonction `texte()` ne laisse passer que les petits mots de réaction (Parfait !, Bien,
  Bong !, En boule !, Figé !, Renvoyé !, Fausse note !, ±1 cœur, Acte II, le titre de la chanson, MÉGA REFRAIN !, ENCORE UNE FOIS !,
  Ça monte…, le décompte, La musique est relancée !…). Enlevés : les conseils (golems, boutons nouveaux, décharge, relance), ce qui
  explique un geste raté (Trop loin…, Pas encore, Personne à repousser…), les petites phrases, tout ce que dit Grosbec par écrit.
- **Sage** (`ponts/sage.js`) : le cadre de texte ne montre plus que le sort choisi sur un parchemin (gardé, comme demandé) et le résultat
  d'un code ; toucher une carte montre toujours ce qu'elle fait ; plus de mots de Grosbec écrits au-dessus de lui.
- **Alchimiste** (`ponts/alchimiste.js`) : le bandeau du haut (#msg) est caché ; plus de bulle de Grosbec, plus de « tes fioles ne vont
  pas plus loin », plus de « Nouveau combo dans le carnet ! ». Restent : le nom de la vague, les gros mots de réaction, les chiffres.
- **Pisteur, phases 2 et 3** : rien à enlever (pas de texte d'explication ; les mots de Raban ne sont pas ceux de Grosbec).
- **[choix de Claude, à confirmer par Romain]** ce qui est gardé (les mots de réaction, le nom de la vague de l'Alchimiste, « une page
  t'attend ! » du Sage, les textes des écrans de chargement).

### 4. « Tourne ton téléphone ! »
`SENS` (dans `src/index.html`) : Pisteur phase 1, phase 2, phase 3 = couché ; Barde et Alchimiste phase 1 = debout (demandé seulement à
un téléphone : sur tablette ils ont leur mode large) ; Sage et toute fin : les deux sens. La page le reçoit (`&sens=`).
- Pendant le chargement déjà : un petit téléphone qui tourne et « Tourne ton téléphone : le prochain jeu se joue couché. » + 🔊.
- Avant le jeu (`pont.js`, vue « tourne ») : un écran plein, le téléphone qui tourne, « Tourne ton téléphone ! », « Le prochain jeu se
  joue téléphone couché. » + 🔊, un bouton jaune ▶. **Il s'en va tout seul dès qu'on a tourné** ; le bouton sert si l'écran est
  verrouillé (on ne le redemande plus ensuite). Sur un ordinateur, rien.

### Essais (tous sur la machine)
- `essais/parcours.py` (Barde seul, Pisteur à quatre « ipad », Sage seul, Alchimiste à quatre, de la phase 1 à la toute fin) : il
  vérifie maintenant « le jeu est déjà lancé derrière l'écran GO » et « aucun fichier relu ».
- `essais/coince.py` (nouveau) : le chargement saboté de cinq façons (deux fichiers muets, le manifeste muet, le service de la boîte qui
  ne s'installe jamais, la page figée à 50 %, un fichier coupé) : le jeu arrive seul à son écran, en 9 à 28 s.
- `essais/duree_go.py` (nouveau) : le temps passé d'un bloc dans le toucher de GO ; `essais/voir.py` (nouveau) : des photos d'une phase
  sur un écran de téléphone debout ou couché.
- Dans le moteur de Safari (Playwright WebKit, installé pour l'occasion : `python3 -m playwright install webkit`) : phases 1, 2 et 3
  jusqu'à l'écran GO, avec une boîte de l'ancienne version puis de la nouvelle.
- **Sur le vrai site, après la mise en ligne** (on peut l'ouvrir d'ici, par `curl` et par Chrome à travers le relais de la session :
  `essais/en_ligne.py`, nouveau) : 19 fichiers pris au hasard ont la taille et l'empreinte du manifeste ; la toute fin se charge en 3 s ;
  depuis la phase 2 (313 Mo téléchargés), l'écran GO en 36 s, le combat lancé derrière, aucun fichier relu, aucun souci noté.
- **Pas vérifié : un vrai iPhone, un vrai iPad, le vrai wifi, quatre tablettes ensemble.** Le gain du GO ne se mesure pas ici (Chrome
  sans écran fait tout ça en 4 ms) : c'est sur le téléphone de Romain qu'on verra.

**9 déc., 13 h 30 — EN LIGNE (`main`, commit `560c6e4`) : les vrais sons de banque de la phase 2 et des bruits de pas partout** (Romain,
12 h 57 : « ces sons, tu peux les appliquer […] sur l'enquête 10 […] tu publies »). Changé sur le site : `p2/` (le jeu, la page, 59 sons
dont les deux musiques de la danse), `p2-pisteur/` (`jeu.js`, ses quatre pas, sept sons de l'essai), `p1-pisteur/` (`jeu.js`, ses quatre
pas), `p3/` (`index.html`, huit pas), `manifeste.json`. Rien d'autre. Détail : `essai-3d/README.md` (première section). `assembler.py` :
les empreintes de `jeu.js` des deux pages du Pisteur et ses pas (`PAS_PISTEUR`) ; leur `combat3d.js` n'a pas changé (ne pas le reconstruire
sans essayer le combat : il vient d'un `main.js` plus ancien). Essais : `essais/parcours.py` Pisteur et Sage, TOUT BON.

**En ligne : https://esperidad-tech.github.io/brumeval/enquete10/** (branche `main`, dossier `brumeval/enquete10/` ; mis en ligne en c19223a, refait en 4992804 à 19 h 20, puis en 7f5a37a à 20 h 50).

**Dernier tour (Romain, 19 h 52, après avoir essayé ; en ligne à 20 h 50)** : phase 1 sans GO ; phase 2 qui part tout de suite au GO ; à la
fin de la phase 2, les explosions de l'armure et la cinématique dès la grosse ; la fin du premier combat contre Raban refaite (répliques,
30 s, la tempête d'éclairs, l'œil qui se ferme, la rune d'Odette, le deuxième combat qui part seul sur « Méfiez-vous du corbeau »). Détail
ci-dessous (points 3 à 5) et Bible § 18.50. **Les sons de la phase 2 (Barde, Sage, Alchimiste) : Romain donnera la liste.**

**9 déc., 10 h 30 (Romain, 9 h 09, sur l'ordinateur) — en ligne en 8578ed7** : la rangée « Phase 1 2 3 la fin » de l'accueil est
toujours là (avant : seulement avec `?essai=1`) ; `ponts/alchimiste.js` cache aussi « les règles » de la nouvelle pause de l'Alchimiste
(ses règles sont cachées ici). La phase 1 en grand sur ordinateur et tablette, les pauses de l'Alchimiste et du Sage, la secousse du
Barde sur tout l'écran : dans leurs pages (voir la passation).

**9 déc., 10 h (Romain, 8 h 38 : « tu as tout rendu sourd […] je veux des sons ASMR, des sons agréables ») — en ligne en 4fae8dd (9 h 35) : rien de changé ici ;
`essai-3d/outils/sons_asmr.py` a REFAIT les 69 bruitages de la phase 2 (souffles, glaçons, gouttes, feu de cheminée, bois, kalimba…) ;
`assembler.py` les recopie (p2 et p2-pisteur). Voir `essai-3d/README.md`.

**9 déc., 3 h (Romain, 2 h 01 : « encore trop de sons aigus […] les robots qui réparent, le sort de glace du Sage […] les sorts de
Grosbec […] et tous les autres bruits stridents ») — en ligne en 496b2f0 (9 déc., 8 h 30) : rien de changé ici ; `essai-3d/outils/adoucir_sons2.py` a refait 62 bruitages de la
phase 2 (et la cloche du Barde) ; `assembler.py` les recopie (p2 et p2-pisteur). Voir `essai-3d/README.md`.

**9 déc., 2 h (Romain, 1 h 40 : « tout ce qui est strident […] des sons un petit peu ASMR ») — en ligne en 2f5c2c2** : rien de changé
ici ; ce sont les sons de l'essai (`essai-3d/site/sons/`, refaits par `essai-3d/outils/adoucir_sons.py`) que `assembler.py` recopie dans
`p2/` et (pour ceux qu'il reprend) dans `p2-pisteur/`. Voir `essai-3d/README.md` et Bible § 18.50.

**9 déc., 0 h 30 (Romain, 8 déc., 23 h 45 : en paysage, « les jeux […] comme en 16/9. Et les boutons, ils sont pas bien sur les côtés du
téléphone ») — en ligne en 1e6922d** : `#scene iframe` prend tout l'écran (avant : posé dans la zone sûre → deux bandes noires en paysage).
Dans un cadre, `env(safe-area-inset-*)` vaut 0 : la coquille mesure les bords (`#sondeBords`, `window.E10_marges()`), et `pont.js`
(`P.bords()`) remplace chaque `env(safe-area-inset-…)` de la page par sa valeur en pixels — règles des feuilles de style (`cssText`, l'original
gardé dans une `WeakMap`), attributs `style` (oubliés si la page les change elle-même ensuite), ce qui est ajouté plus tard (`MutationObserver`,
coupé 6 s après le GO) ; refait à chaque `resize` (le téléphone tourne ; la coquille rappelle aussi `P.bords()`), puis un `resize` envoyé à la
page quand les bords ont changé (`P.recalage` évite la boucle). Essai : `essais/bords.py [héros…]` (une fausse encoche 47/47/21 px) →
`/tmp/e10-bords/`.

**23 h 20 (Romain, 22 h 35) — en ligne en 65b2cc8** :
- **Un seul GO** : plus d'écran « Je suis prêt ! » (`ponts/essai.js` : `etat` = 'pret' dès l'armure, les sons et le moteur prêts ; le toucher
  du GO débloque les films). C'était lui, « le mini chargement et on revient sur la page de Go ». `parcours.py` vérifie « un seul bouton ».
- **La phase 3** (sa version 25) : la cinématique d'Odette dans la page même (`ecrans.js` `cineOdette`, voir `phase3-raban/LISEZ-MOI.md`),
  puis de nouveau son GO jaune entre les deux combats (`ponts/raban.js` n'a rien à faire : c'est la page).
- **La phase 4, la toute fin** : `p4` = `jeu/maquettes/fin-raban/site` (copiée telle quelle, 7,4 Mo, dans la boîte avec le reste),
  `ponts/fin.js` : elle est prise en « 📱 Ma tablette » avec le héros de l'enquête (`fin-raban-choix`), son accueil, son chargement et son
  écran GO cachés ; dès qu'elle est là, son ▶ est touché par le pont (ses sons se chargent, décodés même son fermé) ; prête quand son écran
  GO à elle s'ouvrirait ; GO = son `bGo` (le son s'ouvre dans le toucher, la suite écrite part à l'heure du GO). Elle vient après la
  cinématique 3 (`finPhase` : `ouvrirPhase(c.n + 1)` jusqu'à 4 ; plus d'écran noir `#dernierGo` : il reste dans la page, plus servi). Pas de
  fin après elle. `?essai=1` : départ « la fin ».
- **La coquille prévenue tout de suite** : à la fin d'une page, le pont appelle `parent.E10_finPage()` (avant : la coquille regardait toutes
  les 200 ms).

**21 h 40 (Romain, 21 h 08, avec le Pisteur : « impossible de charger la phase 3 […] ça bloque à 90 % ou 92 ou 99 » ; « des explosions
dans son dos ») — en ligne en 2c5a6e9** :
- **Une phase coincée** (`src/index.html`, `coince()` / `relancerPhase()`) : si le pourcentage d'une page ne bouge plus pendant 20 s (ou si
  sa page ne répond pas), « Le chargement s'est coincé… On réessaie ? » + 🔊, le bouton jaune **Réessayer** (recharge cette phase seule,
  `&r=n`, l'ancienne vidée d'abord) et, en petit (`#cDiag`), ce que la page attend : `E10P.diag()` → l'adaptateur (`ponts/raban.js` :
  films n/27, modèles, fond, essai, fichiers en cours de lecture, relances, erreur). Essayé en bloquant la page exprès : l'écran apparaît
  au bout de 20 s, Réessayer → GO. **Si Romain retombe dessus : lui demander une photo de la petite ligne.**
- **La page de Raban** (`phase3-raban/jeu/src/monde.js`, `lire()`) : trois fichiers à la fois, un fichier immobile 15 s relu (4 essais),
  films et images en « blob » sans copie (le suspect : tout lu d'un coup, tous les films copiés en mémoire à la fois ; un seul raté = bloqué
  pour toujours). Pas prouvé que c'était ça : sur l'ordinateur, ça se chargeait déjà.
- **Le Pisteur, fin de la phase 2** (`ponts/p2pisteur.js`, `explosions()`) : à `PH2.fini`, 14 explosions dans le dos de Grosbec en 2,4 s
  (sprites feu et or du moteur de la page, `window.__moteur` ; étincelles ; lumières `prendre`/`rendreL` ; `secousse()` ; les boums :
  `sons/coupBoum*.mp3`, `rocheImpact*.mp3`, `eclateFeu.mp3` de la page, décodés au GO et joués dans SON mélangeur — `P.gains`, celui qui
  tourne ; son `son()` n'est pas joignable d'ici), puis la coupe à 2,75 s. La page elle-même n'est pas changée. `parcours.py pisteur …`
  force la victoire (`p2Victoire()`), le Pisteur posé juste derrière Grosbec, et photographie.
Pour essayer seul : **https://esperidad-tech.github.io/brumeval/enquete10/?essai=1** (choix de la phase de départ 1 / 2 / 3 sur l'accueil,
et un petit bouton « ⏭ passer » en haut à gauche pendant chaque combat).

## Ce que Romain a demandé (8 déc., 16 h 41, à la voix)
« Ce que je te propose, c'est de tout mettre en réel, comme si c'était vraiment le jeu final. […] j'aimerais que tu me crées l'interface
finale avec à chaque fois les chargements avec marqué les pourcentages […] quand on appuie sur Go, eh ben, toutes les tablettes démarrent
au quart de tour en même temps. Donc que tous les fichiers soient bien chargés […] Et qu'il n'y ait pas, après le Go, encore des
chargements, quoi. Ça, c'est très très important. Et donc, tu vas me créer à chaque fin de phase […] une petite cinématique rapide. Tu
fais ça vite fait en 2D, un truc un peu pourri. […] On fait la phase 1. Ensuite la phase 2, la phase 3. Et à la fin de la phase 3 […] une
petite cinématique avec Raban qui est vaincu. […] Raban il se transforme en boule d'énergie et il rentre dans nos têtes. […] la
cinématique est finie sur un fond noir. Donc là, tu fais apparaître le 3, 2, 1, go. Et ensuite, quand on appuie sur go en même temps, ça
fait écran noir. Et après, tu t'arrêtes là. […] Et moi, je vais aller tester à la fois sur l'ordinateur et sur le téléphone. »

## Le déroulé
1. **L'accueil** : « Enquête 10 — Le combat final — Qui es-tu ? », les quatre héros, « 👥 À quatre / 🧍 Tout seul », le bouton jaune ▶
   (le choix est gardé : `localStorage` « e10-choix »). Le ▶ met en plein écran (pas sur iPhone), garde l'écran allumé, ouvre le son.
2. **Le chargement** : « Chargement… 47 % » en gros. La première fois, **tout le combat du héros choisi entre dans la tablette**
   (phase 1 de son héros, sa phase 2, la phase 3, les images des cinématiques : ~310 Mo pour le Barde, le Sage, l'Alchimiste ; ~280 Mo
   pour le Pisteur) — ensuite, quelques secondes. Puis la page du combat se prépare (ses modèles, ses films, ses sons) : les derniers %.
3. **Chaque phase** : la page du combat dans un cadre ; quand elle est prête, **le même écran à chaque phase, à quatre comme tout seul**
   (Romain, 18 h 47 : « quand j'arrive en phase 2, il n'y a pas le 3, 2, 1, go ») : « Attends tes amis ! », en gros **« 3, 2, 1… GO ! »**,
   🔊 + « Quand le Pisteur crie « 3, 2, 1… GO ! », touchez GO tous en même temps. », le bouton jaune GO. Si la tablette refuse de
   préparer les films sans toucher (iPad, Safari, mode économie d'énergie), ce bouton dit d'abord **« Je suis prêt ! »** : ce toucher
   les débloque, ils prennent leur première image (une seconde), puis il devient GO.
   Au GO, le combat part tout de suite, à l'heure du GO : rien ne se charge après.
   **Sauf la phase 1** (Romain, 19 h 52 : « je veux pas qu'il y ait de go à la phase 1. La phase 1, chacun peut commencer quand il veut ») :
   seulement le bouton jaune ▶ (`P.phase === 1` dans `pont.js`).
   **La phase 2 des trois de devant** (Romain, 19 h 52 : « même après le go, même après tous les chargements, il y a eu quand même un
   ralentissement ») : au GO, `ponts/essai.js` lance le combat directement (`demarrerCombat`), sans l'attente de 4 s de l'écran de départ
   de l'essai ; et l'essai garde la finesse de l'écran d'une fois sur l'autre (`essai3d_qualite` ; sur tablette, il part prudent : 1,5 et
   ombres 512), pour ne plus la chercher en début de combat (c'est ce qui ralentissait).
   **La phase 3** : son GO d'entrée comme les autres ; **entre ses deux combats, plus de bouton** : le film d'Odette fini, le deuxième
   combat part seul (même instant sur toutes les tablettes).
4. **La fin d'une phase** : en phase 1, la page montre sa victoire (et le code à crier au Sage), puis un bouton jaune ▶ ; en phases 2 et 3,
   la suite vient seule (4 s et 3 s après la chute de Grosbec / de Raban). **Une chose à la fois** (Romain, 18 h 47 : « chaque
   cinématique, ça me fait bugger le téléphone […] fais une cinématique qui est légère ») : les sons de la page baissent en fondu,
   l'écran passe au noir ; la page est VIDÉE (`E10P.liberer` : ses dessins 3D rendus à la carte graphique, ses films et ses sons arrêtés,
   plus rien de redessiné) puis enlevée ; **la cinématique** (8 à 10 s) ; seulement ensuite, la phase suivante se charge (le pourcentage),
   puis son écran « 3, 2, 1… GO ! ». (Avant, 17 h 50 → 19 h 20 : la cinématique — une grande toile redessinée 60 fois par seconde —
   jouait PENDANT que la phase suivante se chargeait derrière, l'ancienne page encore en mémoire : le téléphone étouffait.)
   **La fin de la phase 2, sans noir** (Romain, 19 h 52 : « au moment où il y a les explosions de l'armure, paf, on passe à la cinématique
   instantanément ») : l'essai fait quatre explosions sur l'armure (0,3 / 0,75 / 1,15 s, puis la grosse à 1,5 s qui pose `P2.coupe`) ;
   `finie` répond « coupe » ; la coquille montre la cinématique 2 tout de suite, par-dessus (pas de fondu), et vide la page derrière elle
   (0,35 s après). Le Pisteur (`ponts/p2pisteur.js`) : « coupe » 1,2 s après sa fin. Mesuré : 362 ms entre la grosse explosion et la
   cinématique sur le navigateur d'essai, qui ne fait que 3 images par seconde (sur une tablette : une image ou deux).
5. **Les cinématiques 2D, légères** (« vite fait » ; quelques images posées dans la page — les fonds en 1280 de large, l'armure, Raban,
   des halos — que le téléphone fait bouger lui-même : des animations CSS qui déplacent, grandissent, font apparaître ; aucun dessin
   refait en JavaScript, pas de flou ; moins de 40 éléments, ~0,3 Mo d'images ; des petits sons fabriqués sur place) :
   - après la phase 1 : l'armure de Grosbec arrive en quatre morceaux sur la place de nuit, son cœur et ses yeux s'allument, un éclair ;
   - après la phase 2 : elle commence sur les explosions (des morceaux d'armure qui volent, quatre éclairs de feu), Grosbec (rajeuni,
     tout petit) s'enfuit en courant ; noir ; au fond, le cristal rouge pulse et explose : Raban se lève, dans une aura rouge ;
   - après la phase 3 : Raban vaincu tremble, se défait en étincelles qui forment une boule d'énergie ; elle monte, se divise en quatre
     éclats qui filent chacun dans une des quatre têtes (les quatre héros en bas) ; les têtes rougeoient ; tout finit sur du noir.
6. **La toute fin (pour l'instant)** : sur le noir, « Attends tes amis ! 3, 2, 1… GO ! » + 🔊 + GO ; GO → **écran noir, plus rien**. La suite (les
   questions de Raban dans nos têtes, Bible § 18.42) se fera dans une autre conversation : elle remplacera ce noir.

## Comment c'est fait
- **La coquille** (`src/index.html`) : l'accueil, le téléchargement, les cadres, les cinématiques (`Cine` : `<div id="cine">`, des animations CSS ;
  `Cine.voir(n, t)` pour les essais), la fin.
  `window.E10` pour les essais.
- **La boîte** (`src/sw.js`, un « service worker » pour ce dossier seulement) : chaque fichier des pages est servi depuis la tablette
  (boîte « e10-fichiers », avec son empreinte `x-e10-h`) ; les films lus par morceaux (Safari) reçoivent le morceau voulu. La coquille,
  le manifeste et le pont sont toujours redemandés au serveur (une mise en ligne arrive tout de suite). La boîte du jeu (`/brumeval/sw.js`)
  ne touche pas à ce dossier (la plus précise gagne) ; la toute première fois, la coquille télécharge par un petit cadre caché
  (`vide.html`) servi par la nôtre — sinon celle du jeu aurait recopié les 300 Mo dans sa propre boîte (vérifié : `essais/boite_du_jeu.py`).
- **Le manifeste** (`manifeste.json`, fait par `assembler.py`) : pour chaque page, chaque fichier, sa taille, son empreinte. Une nouvelle
  version d'une page ne fait retélécharger que ses fichiers changés ; ce qui n'est plus dans le manifeste est jeté de la boîte.
- **Les pages** : des COPIES des pages de chaque combat, telles que leurs conversations les ont faites (rien n'est changé dans leurs
  dossiers). `assembler.py` ajoute au début de chaque page `<script src="../pont.js"></script><script src="../ponts/<page>.js"></script>`.
  - `p1-pisteur` (combat-pisteur-3d), `p1-barde` (combat-barde), `p1-sage` (combat-sage/temple), `p1-alchimiste` (pieges-alchimiste.html,
    une page sans début : les quatre lignes de `deploy/deployer.sh` ajoutées), `p2` (essai-3d : le Barde, le Sage, l'Alchimiste),
    `p2-pisteur` (phase2-pisteur), `p3` (phase3-raban).
  - Les fichiers que les pages du Pisteur ont reçus d'ailleurs sont retrouvés par leur empreinte (listes `P1_PISTEUR`, `P2_PISTEUR`) ;
    leurs modèles « allégés » ne sont pas dans git : `assembler.py` les refait (`essai-3d/outils/alleger-anime.mjs`, comme
    `combat-pisteur-3d/construire.py` ; le 8 déc., les douze refaits avaient exactement l'empreinte de ceux en ligne) dans `.modeles-legers/`.
- **Le pont** (`src/pont.js`, dans chaque page, avant tout le reste) : `E10P` — le pourcentage, l'état (`charge` / `toucher` / `pret`),
  l'écran « Attends tes amis » + GO DANS la page (le toucher sur GO est un vrai toucher de la page : son et films permis sur iPad), la fin
  (`E10P.fini`, le ▶ de la phase 1), le fondu de tous les sons de la page (chaque son passe par un volume général), aucun plein écran depuis
  la page (il cacherait la coquille). Au toucher de « Je suis prêt ! » et de GO, chaque film de la page qui n'a jamais joué est lancé et
  arrêté aussitôt (permis pour toute la partie).
- **Les adaptateurs** (`src/ponts/*.js`) : pour chaque page, où est son chargement, son bouton de départ, sa victoire ; ce qu'on cache
  (écrans de départ, boutons d'essai, fins). Le héros et « seul / à quatre » sont posés dans les réglages de la page avant qu'elle démarre
  (`phase3-v2`, `brumeval_p2_aquatre`, `p2pisteur_aquatre`). La phase 3 à quatre : son propre GO jaune est touché aussitôt (c'est le même) ;
  son GO jaune entre ses deux combats (après le film d'Odette) reste le sien.

## Refaire, remettre en ligne
```
python3 jeu/enquete10/preparer_cine.py      # (seulement si les images des cinématiques changent)
python3 jeu/enquete10/assembler.py          # → jeu/enquete10/site/ (pas dans git) ; s'arrête si un fichier manque
# essayer :
python3 jeu/enquete10/serveur_essai.py /tmp/e10root 8777 /tmp/e10-journal.txt &   # (/tmp/e10root/brumeval/enquete10 → site/)
python3 jeu/enquete10/essais/parcours.py barde seul 1 [ipad] [victoire]   # tout le parcours ; « aucune demande au serveur après GO »
python3 jeu/enquete10/essais/cine.py                                     # les trois cinématiques, image par image → /tmp/apercu/
python3 jeu/enquete10/essais/boite_du_jeu.py                             # avec la boîte du jeu déjà installée
# en ligne (branche main) :
git fetch --depth=1 origin main && git update-ref refs/remotes/origin/main FETCH_HEAD && git worktree add --detach ../site-main origin/main
rm -rf ../site-main/brumeval/enquete10 && cp -r jeu/enquete10/site ../site-main/brumeval/enquete10   # puis commit, git push origin HEAD:main
```
Quand une conversation de combat change sa page : `assembler.py` reprend sa dernière version gardée dans git (pour le Pisteur : vérifier
que les empreintes de `P1_PISTEUR` / `P2_PISTEUR` sont toujours celles de sa page en ligne, `list_files` de sa page Claude).

## Vérifié (8 déc., sur la machine : Chrome sans écran)
- `parcours.py` : Barde (seul), Pisteur (à quatre, victoire), Sage (à quatre, iPad imité, victoire ; puis seul après sa version 34),
  Alchimiste (seul, victoire) : l'écran GO de chaque phase, le combat qui part au GO, **aucune demande au serveur après chaque GO**, les
  trois cinématiques, la fin noire. iPad imité : la phase 2 passe par « Je suis prêt ! », GO 0,5 s après.
- 20 h 50 : `parcours.py alchimiste seul 2` (les explosions → la cinématique : le parcours force la fin du tiers 3 et mesure dans le
  navigateur) et `pisteur quatre 1 ipad` : TOUT BON ; `barde seul 1 victoire` : bon partout (la mesure des explosions y était encore
  faite de l'extérieur, trop lente : refaite ensuite) ; aucune demande au serveur après GO. La phase 3 :
  `phase3-raban/jeu/tests/fin_c1.py` et `fin_c1_images.py`.
- Le téléchargement complet (~310 Mo) en ~8 s sur la machine (serveur local) — sur le wifi de la maison, compter quelques minutes la
  première fois.
- **Pas vérifié** : un vrai iPhone, un vrai iPad, Safari, le vrai wifi ; quatre tablettes ensemble.

## À savoir
- Le combat du Barde (phase 1) se joue téléphone debout (sa page le demande : « Tourne ton téléphone ») ; les phases 2 et 3, couché.
- Une tablette qui plante en plein combat : recharger l'adresse et rechoisir son héros (la reprise directe à une phase n'existe qu'avec
  `?essai=1`) — à proposer à Romain si besoin.
- Les pages restent aussi en ligne à part (pages Claude) pour les essais de chaque conversation.
