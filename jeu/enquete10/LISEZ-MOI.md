# L'enquête 10 en vrai — l'interface finale (8 décembre 2026)

**10 déc., 2 h 05 — EN LIGNE (`main` `e8f383b`), DANS L'ESSAI 🧪 : les films cassés (erreur 3).** La boîte noire de Romain (1 h 56,
phase 3, Alchimiste seul) : `film figé : corbeau-lanterne2.mp4 t=0 rs=1 img=0 ERREUR 3` (4 min 24 après le GO), puis rechargé, puis
plus rien. **L'erreur 3 = l'iPhone n'a pas su DÉCODER le film** ; le fichier est bon (décodé en entier ici, empreinte bonne, encodé
comme les autres : H.264 High 1920×824 niveau 4.0) → l'iPhone manquait de ressources (31 films chargés dans la page, 17 corbeaux en
1920 de large, chacun « amorcé » par la page). Le film cassé reste « en lecture » pour la page → place noire. Fait : `recharger()`
dans `src/pont.js` — un film en erreur est rechargé TOUT DE SUITE (évènement `error`, ou vu en erreur en jouant, ou en erreur au
moment où la page le lance), repris là où il devrait en être (le temps écoulé depuis son `play()`) ; s'il devrait déjà être fini, ou
après 3 rechargements en 20 s : arrêté (la peinture). La boîte noire compte les erreurs du téléphone et les films encore cassés. Essai :
`essais/figes.py` (erreur imitée) TOUT BON. **La vraie réparation, à proposer à Romain (pas de « go » encore)** : alléger la phase 3
(ne pas garder tous les corbeaux prêts à la fois — en préparer quelques-uns à l'avance, libérer les autres ; corbeaux en 1920×1128 →
plus petits). C'est la page `phase3-raban` (sa conversation) ou un adaptateur ici.

**10 déc., 1 h 45 — EN LIGNE (`main` `81e87c7`), TOUJOURS SEULEMENT AVEC L'ESSAI 🧪 ALLUMÉ : les films figés et la boîte noire.**
Romain, 1 h 21 (photo, phase 3, à quatre, mort, « Revivre ») : « À la phase 3 ça fait ça » — toute la place NOIRE, seul le ciel en
haut ; ses réponses : il n'avait PAS quitté le jeu, c'est arrivé pendant une attaque de Raban, et ça reste noir ; l'essai 🧪 : il ne
sait pas s'il était allumé. Lecture (pas prouvée) : les films d'attaque de la phase 3 (zones, corbeau : `zone-*.mp4`, `corbeau-*.mp4`,
calés sur la place) sont montrés par la page tant qu'ils « jouent » (`!paused && !ended` dans son moteur) ; un film qui dit jouer mais
n'avance plus — un décodeur de l'iPhone bloqué, 31 films en mémoire — laisse la place noire pour toujours. Fait dans `src/pont.js`
(bloc « LES FILMS FIGÉS, ET LA BOÎTE NOIRE », dans l'essai) : chaque film qui joue est regardé deux fois par seconde (ses images
comptées par `requestVideoFrameCallback`, seulement pour un film où on l'a déjà vu compter ; sinon son temps) ; figé 1,2 s → relancé
sur place ; encore → `load()` puis relancé ; encore → arrêté (la page remontre la peinture). Ce qu'on a tenté n'est oublié qu'après 5 s
où il avance. La boîte noire (`localStorage['e10-boite-noire']`, toutes les 2 s et à chaque film figé : la page, le héros, les films
qui jouent avec temps / readyState / images, le journal du pont) ; un film de la phase 3 est un « blob » : son nom est retrouvé par sa
taille dans `window.TAILLES`. `src/mesure.html` la recopie en tête de son texte. Essai : `essais/figes.py` (40 s d'un vrai combat
contre Raban sans fausse alerte, puis un film mis à vitesse 0 : vu, relancé, rechargé, reparti ; la boîte noire, la mesure) TOUT BON ;
`essais/reprise.py barde quatre 3` toujours TOUT BON. **Pas vérifié sur l'iPhone.**

**10 déc., 0 h 50 — EN LIGNE (`main` `da195a0`), ÉTEINT SAUF SUR L'IPHONE DE ROMAIN : l'essai « retour de pause ».** La mesure de Romain
(0 h 11, `claude/mesure-iphone-10-decembre.md` du projet) a prouvé que, quand on quitte le jeu quelques secondes, l'iPhone met le son en
« interrupted » et arrête les films, que rien ne repart seul, et qu'une relance par le code (même sans toucher) fait tout repartir.
Romain, 0 h 17 : « Ok, vas-y, lance » (puis « Et après, tu publies »). Ce qui change (trois fichiers de la coquille, **hors du manifeste :
rien à retélécharger**, la version reste `e41c11bdbf7a`) :
- `src/pont.js` (bloc « LE RETOUR D'UNE PAUSE ») : seulement si `localStorage['e10-reprise'] === '1'`. Il note ce que la page décide
  elle-même (`suspend` / `resume` / `close` de ses moteurs de son, `play` / `pause` de ses films) ; au retour (`visibilitychange`,
  `pageshow`, puis 0,4 / 1,2 / 2,5 / 5 s après, et au premier toucher en secours), il relance chaque moteur de son « interrupted » ou
  « suspended » qui avait tourné et que la page n'a pas mis en pause, et chaque film arrêté PAR LE TÉLÉPHONE (il jouait au départ, ou
  son arrêt n'est pas venu de la page et date du départ, ± 2 s). Rien n'attend la réponse. Les pages qui se mettent en pause d'elles-mêmes
  (le Barde, le Sage, Raban tout seul) gardent leur pause et leur bouton « Reprendre ». Journal : `E10P.journal` (« reprise (…) : sons n · films n »).
- `src/index.html` : avec l'essai allumé, la clé devient 🧪🔧 ; au retour, le son des cinématiques est relancé et le pont de la page prévenu.
- `src/mesure.html` (m3) : le bouton gris « 🧪 Essai « retour de pause » » allume ou éteint l'essai sur CE téléphone, puis recharge le jeu ;
  la mesure dit s'il est allumé. « Tout effacer » l'éteint aussi (clé `e10-`).
- Essai : `essais/reprise.py [heros] [quatre|seul] [phase] [eteint]` (le téléphone imité : la page cachée, ses films arrêtés et son son
  coupé par les vraies fonctions d'un autre cadre, puis le retour, deux fois — coupé après puis avant que la page se sache cachée).
  TOUT BON : Barde seul phase 2, Barde à quatre phase 3 (Raban), « eteint » (le défaut est toujours là, rien de branché) ; phase 1 du
  Barde : sa propre pause garde son son arrêté (voulu), seul son petit son muet en boucle repart.
- **Ce qui reste** : l'essai de Romain sur son iPhone ; s'il est bon, allumer pour tout le monde (enlever la condition `e10-reprise` dans
  `pont.js` et `index.html`). Le point (b) de la passation (« ne jamais attendre le son avant un toucher ») : rien à changer dans la version
  en ligne (aucun adaptateur n'attend `resume()` ; `ponts/essai.js` a sa porte de sortie à 40 s) — à tenir le jour où la branche
  `brumeval-e10-chargement` revient. Les fichiers de la phase 1 absents de la boîte de Romain : normal, il partait de la phase 2
  (`demarrer()` ne télécharge que les phases à partir de celle choisie).

**9 déc., 22 h 30 — ⚠ À LIRE D'ABORD : le chargement n'a PAS été refait.** Une réparation mise en ligne à 20 h 45 (index de la boîte, `pont.js`
qui lisait la boîte lui-même, polices dans le site, GO lancé derrière l'écran, textes enlevés, « Tourne ton téléphone ») a bloqué les phases
2 et 3 sur l'iPhone de Romain : elle est retirée (`main` `10eae7d`), et ce dossier est revenu à son état de 20 h 10 (`61351b5`). Tout ce
travail est sur la branche `brumeval-e10-chargement` (commit `d7175c4`) : **ne pas la remettre en ligne telle quelle** (voir `PASSATION.md`,
entrée du 9 décembre, 22 h 30 : les soupçons, et le piège des 10 minutes après un retour en arrière).
**Nouveau, hors du jeu : `src/mesure.html`** (en ligne, ouverte par le petit 🔧 en bas à droite de l'accueil, `#bMesure` dans `src/index.html`) :
elle mesure sur le téléphone lui-même ce que le jeu fait pour se charger (la boîte, le service, le réseau, les films et le son sans toucher
puis avec, 33 films en mémoire, le retour d'une pause) et donne un texte à copier ; son bouton « Tout effacer » remet le téléphone à zéro
(service, boîte, réglages `e10-`). Elle n'est pas dans le manifeste (la coquille n'y est jamais) : la version du site ne change pas.
**Rien de neuf sur le chargement ne va en ligne sans la mesure de Romain, puis son essai sur un vrai iPhone.**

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
