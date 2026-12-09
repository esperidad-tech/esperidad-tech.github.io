# Le combat du Pisteur en 3D (enquête 10, phase 1) — 2 décembre

**9 déc., 20 h 30 — SES PAS : LE TAPIS, LES CHAUSSONS, MOITIÉ MOINS FORT (en ligne dans l'enquête 10, phases 1 et 2 ; PAS ENCORE ÉCOUTÉ)** —
Romain, 19 h 53 : « en fonction de là où il marche […] soit c'est de la pierre, soit c'est un tapis […] ils changent de bruit quand ils marchent
sur le tapis […] quand il est en mode furtif, qu'il ait un bruit de chaussons […] vraiment tout étouffé, un tout petit bruit. Et […] réduire par
2 le son de quand il n'est pas en furtif. »
- `src/pas.js` : trois lots (`pas-` la pierre, `pas-t` le tapis, `pas-c` les chaussons ; `outils/pas_pisteur.py`) ; `FORCE` course 0,5 et marche
  0,35 (la moitié) ; furtif : les chaussons, × 0,3, coupés au-dessus de 900 Hz ; `surTapis(x, y)` : le long tapis rouge et le tapis rond de la
  salle de la phase 1, **repérés à l'œil sur la peinture** (`TAPIS`, en parts de l'image ; la caméra de `pisteur/salle.json`) — les bords sont
  à un demi-pas près. La phase 2 (le temple) n'a AUCUN tapis (tout en marbre) : `typeof PH2` → toujours la pierre (dit à Romain).
- `site/jeu.js` refait ici et dans `phase2-pisteur` ; `site/combat3d.js` remis de git (toujours le moteur validé). `enquete10/assembler.py` :
  les nouvelles empreintes. Essais : `tests/pas.py` (TOUT EST BON), `enquete10/essais/parcours.py pisteur seul 1` (TOUT BON).

**9 déc., 13 h 30 — LES BRUITS DE PAS DU PISTEUR (en ligne dans l'enquête 10, phases 1 et 2)** — Romain, 12 h 57 : « tu mets aussi la phase 1
du pisteur, la phase 2 du pisteur. Tu mets aussi les bruits de pas pour lui, tu lui fabriques ses bruits de pas à lui. »
- `src/pas.js` (ajouté à la fin de `jeu.js` par `construire.py`, ici et dans `phase2-pisteur`) : un vrai pas chaque fois qu'un de ses pieds se
  pose dans le film qu'il joue (marche, course, à pas de loup) ; les moments sont mesurés une fois dans la page d'essai
  (`__essai.posesDe`) et écrits dans `POSES` ; le moteur 3D dit où en est chaque film (`window.__essai.loco`). Niveau : celui des pas des
  héros de la phase 2 ; à pas de loup × 0,3. `SON.pour()` (retouche de `son.js` dans `construire.py`) lui prête le contexte et le moteur.
- `sons/pas-1…4.mp3` : ses pas à lui, les plus feutrés du lot de Kenney (CC0) — `outils/pas_pisteur.py`.
- ⚠ **`site/combat3d.js` n'a PAS été reconstruit** : `construire.py` le refait avec le `main.js` d'aujourd'hui (bien plus récent que celui du
  combat validé). Le 9 décembre, après `construire.py`, il a été remis tel qu'il était (`git checkout -- site/combat3d.js`), ici et dans
  `phase2-pisteur`. Avant de publier un `combat3d.js` neuf : rejouer tout le combat. (`enquete10/assembler.py` garde son empreinte.)
- Essai : `python3 -m http.server 8795 -d site &` puis `python3 tests/pas.py 8795` (pareil pour `phase2-pisteur/site`). TOUT EST BON.


Demande de Romain (28 novembre, puis « Ok attaque la suite », 2 décembre, 0 h 51) : les golems d'Elyra dans la salle peinte du Pisteur,
avec **toutes les règles du combat du Pisteur** (validé par Romain le 26 novembre : vagues, bandes remplacées, colères, colosse, bandages,
ombre, cartes dorées…) **et les zones rouges**.

En ligne, page à part (pas l'essai principal) : https://claude.ai/artifact/LGe7KZ5EuYhc7imbQyw8P2

## Comment c'est fait

- **Les règles ne changent pas** : ce sont les fichiers du combat 2D (`../combat-pisteur/src` : `base`, `son`, `pisteur`, `golems`,
  `vagues`, `ecrans`), recopiés par `construire.py` avec quelques retouches, toutes écrites dans `construire.py` :
  la taille de la salle (37,8 × 22,6 pas), les rondes des golems et les postes du mortier (la salle 2D posée sur la peinture :
  `essai-3d/outils/salle-pisteur/generer.py`, section 10 bis → `essai-3d/site/pisteur/monde.json` et `champs.png`), les deux portes
  peintes (les renforts en sortent), le point de départ du Pisteur (celui de l'essai), et deux fonctions déplacées dans `src/vue.js`.
- **La salle** (`src/monde3d.js`, `src/grille3d.js`) : les murs = le bord du plan vert de Romain ; les obstacles = les trous de son vert
  (un champ de distances au dixième de pas, recopié dans la page). Le Pisteur marche **au pixel près** sur son vert (comme dans l'essai :
  `pisteur/sol.png`) ; en l'air, il passe tout ce qui se saute (pas les 4 piliers ni les 2 grands murs). Les golems trouvent leur chemin
  sur une grille de cases d'un demi-pas, loin des murs et des obstacles. Un mur ou un objet arrête les regards.
- **« Un golem que le joueur n'a pas sous les yeux ne voit pas le Pisteur »** : l'écran est celui de la caméra 3D, posée autour du
  Pisteur immobile (`V3.surEcran`, dans `essai-3d/src/main.js`).
- **Ce qu'on voit** :
  - la salle, le Pisteur et ses gestes : le moteur de l'essai en vraie 3D (`essai-3d/src/main.js`, mode `window.COMBAT`) ; le jeu le mène
    (`src/rendu3d.js` : `COMBAT.piloter`) : marcher, courir, accroupi dans l'ombre (la silhouette violette), dague en trois temps,
    embuscade, assommer, saut, saut d'ombre, bandage, plaqué au sol ;
  - les golems : **depuis le 6 décembre, les neuf sont les modèles 3D de Tripo**, en pièces dures (voir à la fin : « Les neuf golems de
    Tripo dans le combat »). (Avant : les modèles d'Elyra du combat du Barde, le frondeur pour le mortier, des modèles voisins teintés
    pour le javelot, le cuirassé et le réparateur — plus chargés.)
  - leurs mouvements : la marche au pas de leurs pieds, le coup dont l'élan suit la zone rouge qui se remplit (le coup part quand elle se
    fige), touché, mort (le corps tombe, s'enfonce et s'efface) ; l'éclat blanc quand il est frappé ; le fantôme du faucheur en
    transparence ; derrière un mur, une silhouette pâle là où on l'a vu en dernier ;
  - **les zones rouges**, les regards, la piste flairée, les anneaux du bandage et de la cape : le dessin vu de haut du jeu 2D
    (`src/vue.js`, `dessinerSol`), posé sur le sol peint ; ce qui est devant (piliers, caisses, blocs…) le cache ;
  - au-dessus des têtes (canevas `#jeu` par-dessus la 3D) : vies, étoiles, « ! », « ? », tête de mort, bouclier du garde, marques
    des cartes, textes, l'interface et les boutons du jeu 2D, inchangés ;
  - ce qui vole : les javelots, les obus du mortier (en 3D) ; la dalle plantée ; les portes des renforts (l'œil rouge, puis elles s'ouvrent).

## Corrigé le 4 décembre (après les retours de Romain ; en ligne, version `1796396037-4310`)

- **Le corps du Pisteur dans les murs** : à pied, le milieu de ses pieds reste à 0,2 pas du bord du vert (`MARGE_P`, `dVert` dans
  `src/monde3d.js` ; la distance au bord est calculée par `construire.py` comme le moteur lit `sol.png`, escalier compris). En l'air,
  rien ne change. Tout le vert reste d'un seul tenant (environ 10 % de la surface en moins, le long des bords).
- **Les golems plus grands** (environ 30 %, `MOD3` dans `src/rendu3d.js`) : rôdeur 1,3 ; porte-dalle 1,9 ; faucheur 2,1 ; bélier 1,75 ;
  colosse 3,2 ; mortier 1,7 (le Pisteur : 1,55).
- **Leurs chemins** (`src/grille3d.js`) : des cases plus fines (0,35 pas) ; **une grille par carrure** (le rôdeur, le faucheur, le
  porte-dalle, le bélier, le colosse ne passent plus là où ils ne tiennent pas ; avant, tous prenaient celle du rôdeur et les gros
  poussaient contre les objets) ; quand le Pisteur est collé à un objet, on part de la case libre la plus proche **en y allant** (plus à vol
  d'oiseau, qui pouvait être de l'autre côté) ; en chasse, s'il ne peut pas aller tout droit, il suit le chemin et coupe au plus court
  (`suivreP`). Les règles ne changent pas.
- **Ce qui n'est pas un bug** (à dire à Romain) : derrière une caisse, un tonneau, un muret, le Pisteur est **caché** (règle du combat 2D :
  tous les objets arrêtent le regard). Les golems vont là où ils l'ont vu en dernier, puis cherchent. Dans la peinture, ces objets sont
  bas : **à lui de dire** si seuls les 4 piliers et les 2 grands murs doivent cacher (comme pour le saut). Et le Pisteur passe encore par
  des passages trop étroits pour eux : ils font le tour.
- Robot : 8 vagues en invincible ; sans, à terre vague 2 ou 5 selon la partie (avant : 3).

## Corrigé le 4 décembre au soir (2ᵉ retour de Romain ; en ligne, version `1796401947-e154`)

- **« Il marche carrément sur le mur » (le mur du bas, près des massifs de fleurs)** : ses découpes étaient bonnes, c'est le vert qui
  débordait. Son vert (calque 28) passe d'une bande d'environ 27 pixels (≈ 0,3 pas) sur le haut du muret du bas, que sa découpe
  `mur_bas` dit être du mur. Et `generer.py` (essai-3d/outils/salle-pisteur) retirait du mur le haut de toute colonne verte de moins de
  80 pixels : le haut du muret, et deux bandes dans les blocs à côté des jardinières, n'avaient plus de profondeur (le Pisteur s'y
  dessinait par-dessus ; « sa tête qui apparaît au milieu des objets »). Maintenant : toute la découpe `mur_bas` est du mur
  (profondeur partout), et le vert s'arrête au haut de la découpe entre les blocs (derrière un bloc, à la même ligne prise de part et
  d'autre ; une bande de moins de 40 colonnes — une caisse contre le mur, le coin d'une baignoire — ne compte pas) : 59 986 pixels de
  vert en moins, tous sur le haut des murets. Les autres découpes : 1 % de pixels sans profondeur, seulement au bord (l'anticrénelage).
  **Attention, piège** : `origine/salle-pisteur/romain-salle-pisteur.png` est une autre image (de jour, pas calée) ; les découpes et le
  vert de Romain sont calés sur `nuit2-droite.png`.
- **Sa « hitbox »** : `MARGE_P` 0,2 → **0,35 pas**. Le vert reste d'un seul tenant ; se ferment seulement des fentes de moins de 0,7 pas
  (la bande entre une jardinière et le muret, quelques coins).
- **Le rôdeur le suit à la trace** (`suivreTrace`, retouche de `golems.js` dans `construire.py`) : un rôdeur qui a vu le Pisteur et le
  perd derrière un objet suit ses traces depuis l'endroit où il l'a perdu (au lieu de s'arrêter là où il l'a vu, puis de chercher). Dans
  l'ombre, il perd la trace (la meute en colère, elle, flaire toujours : règles inchangées). Au plus 12 s après l'avoir vu.
- **Les chemins** (`src/grille3d.js`) : cases de 0,25 pas (au lieu de 0,35) ; une case est libre si **un de ses neuf points** l'est, et
  le golem vise ce point (`ptCel`, et `pasVers` le rend). Le passage en biais entre le muret et la caisse du bas (0,52 pas de marge au
  mieux) passait entre les milieux des cases : le rôdeur faisait le tour par le haut de la salle. Essai : le Pisteur tourne autour de la
  caisse du bas, le rôdeur le suit et le rattrape (avant : il partait dans l'autre sens, puis cherchait).
- **Les coups plus amples : proposition, pas gardée** (`essai-3d/outils/amplifier.mjs`) : les rotations du bras droit, des épaules et
  du buste, prises depuis la pose du début du morceau joué, tournent plus loin (l'angle × k ; l'avant-bras et la main un peu, pour ne
  pas tordre le coude). Les temps ne bougent pas. Deux réglages montrés à Romain (k 1,6 et 2,1) ; **le site garde les coups d'avant**
  tant qu'il n'a pas choisi.
- **Le rôdeur en 3D, Meshy contre Tripo** : `essai-3d/origine/golems/rodeur-3d/` (`meshy.glb` 38 crédits, `tripo.glb` 12 crédits,
  sans squelette tous les deux ; `rodeur-meshy-tripo.jpg`). À son choix : le découpage en pièces rigides, puis les mouvements.
- Robot (après) : 8 vagues gagnées en invincible, sans erreur ; sans invincible, à terre vague 4 ou 5 (graines 1 et 2).

## Les nouveaux coups (5 décembre ; EN LIGNE, version `1796471387-5906` ; VALIDÉS par Romain après les avoir essayés en jouant)

- [Romain, 5 décembre, à la voix] Les coups amplifiés : « c'est pas joli… c'est pas le côté ample, c'est le mouvement qui est moche ».
  Go pour de nouveaux mouvements (environ 32 crédits) : « il faut que ça soit joli en… je sais pas combien de secondes, des mouvements
  qui restent clairs ». Le rôdeur : Tripo choisi (« si tu dis que c'est mieux Tripo, moi ça me va »).
- Quatre mouvements de la bibliothèque (3d_rigging sur `pisteur-base.glb`, 1,5 m, 8 crédits chacun, 32 en tout), choisis sur leurs
  aperçus (gestes à une main ; ceux à deux mains ou au bouclier écartés) : `Charged_Slash` (242) → coup 1, le grand balayage en
  tournant ; `Weapon_Combo` (199, son 2ᵉ coup) → coup 2, de haut en bas ; `Weapon_Combo_2` (241, son 1ᵉʳ coup) → coup 3, la grande
  diagonale ; `Sword_Judgment` (102) → l'embuscade, il bondit et frappe en retombant. Le coup qui assomme ne change pas.
  Fichiers : `essai-3d/origine/glb/p-coup1…3.glb`, `p-embuscade.glb` (+ `-brut`), `essai-3d/site/p-coup1…3.json`, `p-embuscade.json`.
- **L'élan n'est plus coupé** : le coup du jeu part 0,08 s après l'appui (0,16 pour l'embuscade) ; avant, on ne jouait que les 0,18 s
  du film avant le coup (d'où « des tout petits bras »). Maintenant l'élan entier est joué en `t1` secondes (0,14 ; 0,22 pour
  l'embuscade), puis la suite à la vitesse `v` (`COUPS3` dans `src/rendu3d.js` ; `C.t1` dans `avancerCoup` d'`essai-3d/src/main.js`,
  sans effet sur l'essai). Morceaux mesurés sur la main droite (vitesse, hauteur) : coup 1 0,80 → 1,22 → 1,65 ; coup 2 1,80 → 2,25 →
  2,62 ; coup 3 0,55 → 1,15 → 1,60 (v 0,75) ; embuscade 0,55 → 1,07 → 1,60 (v 1,2). L'action `emb` ajoutée à `animerCoups`.
- Film avant / après envoyé à Romain (`nouveaux-coups-du-pisteur.mp4`). Robot : 8 vagues en invincible, sans erreur.
  [Romain, 12 h 49] « il faut que je le voie en jouant » → mis en ligne pour qu'il essaie. [Romain, 12 h 58] « Je te valide… pour les nouveaux coups. » **Validés.**

## Le rôdeur de Tripo, en pièces dures (5 décembre ; PAS ENCORE EN LIGNE — à montrer à Romain)

- [Romain] Tripo choisi ; « le rôdeur doit être le plus petit des golems, mais grand quand même » ; « que la tête du rôdeur soit à peu
  près au niveau de la tête du Pisteur ».
- Le modèle de Tripo (sans squelette, accroupi) : squelette posé à la main (25 os : bassin, poitrine, cou, tête, mâchoire, 4 pour la
  queue, 4 par patte), chaque sommet suit UN os (rien ne s'étire), mis debout, cinq mouvements calculés (repos, marche au trot, attaque
  : ramassé pendant la zone rouge puis le bond et la gueule qui claque, coup, mort). Tout est dans `essai-3d/outils/rodeur/` (LISEZ-MOI).
  Fichier du jeu : `modeles/rodeur.json` (2,3 Mo, ses mouvements dedans ; `construire.py` le copie et retire les `rodeur-*.json`
  de l'ancien).
- `src/rendu3d.js` : `PROPRES` (les mouvements pris dans son fichier par leur nom) ; `MOD3.chien` : `haut 1.45` (sa tête ≈ celle du
  Pisteur), `recul 0.45` (il est long : sa gueule à sa place dans le jeu, le corps derrière), `ombre [2.3, 0.9]` (une ombre longue qui
  tourne avec lui). Le réparateur provisoire (le rôdeur teinté vert) : `haut 1.6` (plus grand que le rôdeur). Sa place dans le jeu
  (`r`) ne change pas : il est long (≈ 2,6 pas) et peut déborder sur une caisse quand il la frôle.

## Le rôdeur : ses mouvements refaits (5 décembre ; EN LIGNE POUR ESSAI à 14 h 50, version `1796478621-6651` — Romain doit jouer pour valider)

- [Romain, à la voix, 13 h 50, sur le premier film] La taille : « a l'air bien ». Le modèle : « sympa ». **Les mouvements : « un gros
  problème… ses pattes sont dans du plâtre… le corps ne bouge pas comme il faut quand il saute… il faut un vrai saut de loup, une belle
  animation, pas un truc tout rigide ».**
- Ce qui n'allait pas : un seul film « attaque » servait à tout, et il **repartait de zéro au moment du saut** (le chien volait en pose
  accroupie, pattes figées) ; un trot à petits pas pour un chien de la taille d'un cheval.
- Refait (`essai-3d/outils/rodeur/mouvements.py`, LISEZ-MOI à côté) : chaque patte vise un point et se plie toute seule, le dos se creuse
  et s'arrondit, la tête reste droite, la queue suit. **Onze mouvements**, un par moment du jeu (`majRodeur` dans `src/rendu3d.js`) :
  `repos` ; `marche` (trot, quand il va lentement) et `course` (galop, dès 2,8 pas par seconde ; fondus entre 1,9 et 2,8) ;
  `guette` (état `vise` : placé selon la flèche rouge) ; `saut` (état `plaque` : placé selon le saut, 0,6 s ; le film ajoute de la
  hauteur) ; `reception` (plaquage réussi) ; `etale` (raté) ; `mord` (état `base`, se finit pendant `recup`) ; `bond` (état `bondit`) ;
  `coup` ; `mort`. Les règles du jeu ne changent pas.
- Vérifié (robots à l'image, `tests/rodeur_film_course.py`, `rodeur_film_saut.py`, `rodeur_etats.py` ; le site servi par `essai-3d/outils/serveur_csp.py ../combat-pisteur-3d/site 8770`) : course et morsure, guet, saut, plaquage, bond, coup, étalé,
  mort — aucune erreur. **Pas vérifié** : une partie entière avec les vagues (le robot sans écran ne passe pas par ces films), une tablette.
- À dire : plaqué, le chien est debout sur le Pisteur et le cache en partie.
- [Romain, à la voix, 14 h 43] « Les mouvements du rôdeur, ça a l'air OK… je ne peux pas te le valider, il faut vraiment que je joue…
  fais-moi une version où on peut jouer au moins la vague 1 et même la 2, je crois qu'il n'y a que des rôdeurs. » → **mis en ligne**
  (`combat3d.js`, `rodeur.json` ; les quatre `rodeur-*.json` de l'ancien retirés de la page ; avant : `1796471387-5906`, à republier s'il
  refuse). Vérifié avant : la vraie partie, vague 1, 30 secondes de jeu image par image (`tests/partie.py`) : il entre, court, guette,
  saute, plaque, mord — aucune erreur. Les autres golems n'ont pas changé (anciens modèles, anciennes tailles).

## Les huit autres golems en 3D, par Tripo (5 décembre ; MODÈLES VALIDÉS ET TAILLES CHOISIES PAR ROMAIN à 14 h 43 ; animés et dans le jeu depuis le 6 décembre : voir à la fin)

- [Romain, à la voix, 13 h 51] « Après tu enchaînes avec les autres golems. Et on voit si la taille, ça fait pas trop gros pour la scène. »
- Fait : les huit images validées (`essai-3d/origine/golems/famille/`) passées dans **Tripo H3.1, textures détaillées : 12 crédits
  chacune, 96 en tout** (890,7 → environ 795). Travaux Higgsfield : `essai-3d/origine/golems/tripo/travaux-higgsfield.txt` (les fichiers
  d'origine font 52 Mo et 1,4 million de triangles chacun : pas dans le dépôt ; on les retrouve par ces numéros). Dans le dépôt : les
  versions **allégées** (`essai-3d/outils/alleger-tripo.mjs` : 40 000 triangles, textures 1024 ; `npm install --no-save meshoptimizer`
  d'abord), `essai-3d/origine/golems/tripo/<nom>.glb` (1,4 Mo chacun). **Oubli à ne pas refaire : donner `face_limit` (≈ 30 000) à
  Tripo**, sinon il rend 1,4 million de triangles.
- **Le cuirassé** : l'image montrait ses deux formes ; le modèle aussi → coupé en deux (`essai-3d/outils/separer.mjs`) :
  `cuirasse-debout.glb` et `cuirasse-boule.glb`.
- **Où ils regardent** (pour les poser) : tous vers +x, sauf le mortier (+z) ; le rôdeur (retourné) vers +z.
- **Les tailles dans la salle** : `window.__statues([{f, haut, x, y, fa, tourne}])` pose des modèles immobiles dans la salle (essais ;
  le jeu ne s'en sert pas) ; `essai-3d/outils/revue-golems/tailles.py <port> <sortie.png> '<liste>' 1 17 12.5` (les fichiers `t-<nom>.json`
  = `englb.py` des `.glb` allégés, à poser dans `site/` le temps de la photo, **pas dans le dépôt ni dans la page**).
  Deux photos envoyées : (1) les tailles du combat du Barde (Bible § 18.25 × 1,49) : bélier 2,0 · porte-dalle 2,24 · réparateur 2,38 ·
  javelot 2,83 · faucheur 2,98 · mortier 4,0 · cuirassé 4,02 · colosse 4,77 → **trop gros pour cette salle** (le colosse, le cuirassé
  et le mortier bouchent tout, on ne voit plus le Pisteur) ; (2) **proposé par Claude** : rôdeur 1,45 · bélier 1,5 · réparateur 1,9 ·
  porte-dalle 2,0 · mortier 2,2 · javelot 2,3 · cuirassé 2,3 · faucheur 2,5 · colosse 3,4.
- **[Romain, à la voix, 14 h 43] DÉCIDÉ : les tailles plus petites (la photo 2)** — « c'est plus logique ; sinon ça fait vraiment trop
  gros et ce sera impossible de les faire se déplacer ». **Les huit modèles : « pour moi, ils ont l'air tous bons ».**
- Planche des huit : `les-huit-golems-en-3d.jpg` (`revue-golems/planche.py`, `planche.js`).
- **Ensuite (après son avis sur les modèles et les tailles)** : les animer, un par un. Pas de bibliothèque pour le bélier (quatre pattes)
  ni le mortier, le cuirassé, le réparateur (corps à part) : mouvements calculés comme le rôdeur. Pour ceux qui tiennent debout comme un
  homme (porte-dalle, faucheur, javelot, colosse) : à essayer, le squelette et les mouvements de la bibliothèque de Higgsfield (8 crédits
  par mouvement), **mais chaque sommet accroché à UN seul os** (pièces dures, rien ne s'étire).

## Construire, essayer

```
python3 construire.py          # → site/ (index.html, jeu.js, combat3d.js + les fichiers recopiés de essai-3d/site, de modeles/ et la dalle de combat-barde-3d/site)
cd ../essai-3d && python3 outils/serveur_csp.py ../combat-pisteur-3d/site 8767
```
`site/*.json` et `site/pisteur/` sont des copies (pas dans git) : `construire.py` les refait. Le frondeur allégé (plus utilisé depuis le 6 décembre) :
`modeles/frondeur.json` (`essai-3d/outils/alleger.mjs` puis `englb.py`, depuis `essai-3d/origine/golems/glb/frondeur-base.glb`).

Le robot du combat 2D (`../combat-pisteur/tests/robot.js`) joue aussi cette page (`__sim`) : le 2 décembre, partie entière gagnée en
invincible (8 vagues, 10 min) ; sans invincible, il tombe à la vague 3, comme dans le jeu 2D (vagues 3 et 4) : la salle peinte ne rend
pas le combat plus dur ni plus facile pour lui.

## Pas fait / ouvert

- (fait le 6 décembre : les neuf golems ont leur modèle 3D et leurs mouvements) ; reste : le faucheur debout (12 crédits), la dalle plantée (encore l'ancien modèle), un film de marche arrière pour le javelot et le réparateur ;
- les côtés de l'escalier comme cachette (Romain, 28 novembre) : ils arrêtent déjà le regard (ce sont des murs du plan vert) ; à voir avec lui ;
- un vrai téléphone, une vraie tablette (18 Mo à charger depuis le 6 décembre ; les golems n'ont qu'une tache d'ombre, pas d'ombre portée, pour alléger) ;
- les polices Cinzel et Nunito ne se chargent pas dans la page Claude (comme le combat 2D).

## Demandes de Romain en attente (5 décembre, 14 h 44 à 14 h 50, à la voix ; « déjà, occupe-toi de faire les rôdeurs ; après on verra »)

- **Le colosse** : les flammes au-dessus de ses tuyaux sont modélisées en dur (« je ne sais pas comment tu vas faire »). Proposé :
  couper ces flammes du modèle (`essai-3d/outils/separer.mjs`, à adapter : ici les morceaux se touchent), garder les tuyaux, poser à la
  place un petit feu qui bouge (deux ou trois images plates qui vacillent, comme les lueurs du décor) ; le four de son ventre : faire
  battre sa lueur. Lui montrer le colosse sans ses flammes avant d'aller plus loin.
- **Les lueurs du décor** : celles des cristaux, « c'est bien » ; celles des **braseros**, « bizarres… pas très joli » : il veut « plus
  simple, qui prenne moins de ressources » (« j'ai l'impression que ça va ramer »).
  **FAIT DANS LES SOURCES ET LE SITE DU DÉPÔT, PAS EN LIGNE (5 décembre, 15 h 15 ; film `braseros-avant-apres.mp4` envoyé ; attend son
  « oui » pour la mise en ligne — ça recharge la page, donc pas pendant qu'il essaie le rôdeur)** : dans `essai-3d/src/main.js`,
  (1) la lueur orange ne vacille plus vite : elle respire lentement, comme celle des cristaux ; (2) les flammes redessinées par-dessus
  le Pisteur : quatre petits carrés autour des quatre flammes au lieu d'un deuxième passage sur tout l'écran (environ cent fois moins
  de points), et elles ne vacillent plus. Vérifié : la scène se charge, aucune erreur (`tests/braseros_film.py`). Pas mesuré sur une
  tablette. **Fichier à publier : `combat3d.js`** (en ligne : `1796478621-6651`).

## Après son essai du rôdeur (5 décembre, 15 h 28 ; EN LIGNE, version `1796481728-1ef6`)

- [Romain, à la voix, après avoir joué] « Le chien est vraiment très impressionnant… si on se fait attraper par ce chien, ça doit faire
  très mal. » → **la morsure : « au lieu de 3, tu mets 10 »** (`REG.chien.morsure`, `combat-pisteur/src/pisteur.js` ; le saignement ne
  change pas : 2 par seconde pendant 4 s ; une morsure = 18 en tout, avant 11). Mesuré (`tests/morsure.py`) : un rôdeur collé au Pisteur
  immobile lui prend 60 points en 7 secondes. **Dit à Romain : c'est très dur pour la vague 1 ; à revoir après son essai.**
- **« J'aimerais la vraie vibration »** : `vibrer()` dans `pisteur.js` — l'appareil vibre quand le Pisteur prend un coup (plus fort
  selon les dégâts), quand il est plaqué, quand il tombe. Android : oui. iPhone : une astuce (un interrupteur caché qu'on bascule),
  **pas vérifiée**. iPad, ordinateur : rien (pas de moteur de vibration, et Safari ne sait pas le faire). **Dit à Romain.**
- **« Sur la caisse de gauche, le chien ne peut pas faire le tour de la caisse »** : le Pisteur se glisse entre le coin de la caisse
  (`caisse_av_g`) et le coin de la jardinière (`jardiniere_g`) : un demi-pas de large ; le rôdeur (rayon 0,38) y était repoussé et
  devait refaire tout le tour. Corrigé : `SERRES` dans `src/monde3d.js` (dans ce passage, les petits golems se font plus minces : rayon
  0,24 pour les heurts, le chemin et la vue libre). Vérifié (`tests/tour_caisse.py`) : il passe par le coin dans les deux sens et mord,
  d'où qu'il parte. Pas vérifié : un tour complet en courant (mes essais automatiques butaient sur le Pisteur lui-même).
  S'il trouve un autre endroit pareil : ajouter une ligne à `SERRES` (`tests/trou.py` mesure la largeur d'un passage).
- **Les braseros en plus simple** : mis en ligne avec le reste (la page se rechargeait de toute façon).
- Le rôdeur : pas de « je valide » en toutes lettres, mais « vraiment très impressionnant » après l'avoir joué.
- Avant : `1796478621-6651` (rôdeur seul), `1796471387-5906` (ancien rôdeur).

## Le porte-dalle de Tripo, en pièces dures (5 décembre, 17 h 05 ; EN LIGNE, version `1796486460-0f79` — attend l'avis de Romain en jouant, vague 2)

- [Romain, 16 h 35, par écrit] « C'est validé pour le rôdeur. Tu vas pouvoir attaquer faucheur et porte-dalle. »
- Fait : `essai-3d/outils/golems/` (LISEZ-MOI : la méthode pour tous les golems debout ; zéro crédit, pas de bibliothèque : la dalle et la
  faux sont soudées au corps). Modèle du jeu : `modeles/g-porte-dalle.json` (2,6 Mo, ses films dedans). `MOD3.dalle` : taille **2,0**
  (choisie par Romain). `majBipede` + `FILMS_B` dans `src/rendu3d.js` : `leve` suit le cercle rouge (1,2 s) puis s'abat, `frappe` pour
  son coup, `charge`, `marche`, `repos`, `mort`. Sa dalle disparaît de ses mains quand elle est plantée.
- Vérifié (`tests/golem_etats.py 8770 dalle x.jpg`, `tests/melange.py`) : seul puis avec javelot, rôdeur et un autre porte-dalle — il
  charge, lève, abat, cogne, meurt, avec et sans dalle ; aucune erreur. Pas vérifié : la vraie vague 2 en entier, une tablette.
- Retirés de la page : `porte-dalle.json` et ses quatre films (l'ancien modèle). Avant : `1796485015-fc0c`.
- **À dire / à faire** : la dalle plantée dans le sol est encore l'ancienne (pas la même gravure) ; ses mains sans doigts quand il n'a
  plus la dalle ; **le faucheur n'est pas fait** (voir le LISEZ-MOI des outils : sa pose demande un travail à part).
- Aussi en ligne depuis `1796485015-fc0c` : **l'image tremble un instant** quand le Pisteur prend un coup (`cameraSalle`,
  `essai-3d/src/main.js` : la secousse du jeu, pour les appareils qui ne vibrent pas ; Romain, 15 h 30 : « ouais, vas-y »).

## Le ralentissement quand un golem entre (5 décembre, 17 h 25 ; corrigé, EN LIGNE version `1796487539-fdae` — à vérifier par Romain sur son iPhone 16 Pro)

- [Romain, à la voix, 17 h 08] « Le porte-dalle est plutôt joli. » Mais : « quand il rentre, ça fait de gros ralentissements et toute
  l'image devient un peu floue » ; il ne sait pas si c'est le porte-dalle ou le javelot. Appareil : **iPhone 16 Pro**.
- Cause trouvée (mesurée : `tests/info_rendu.py`, le nombre de « programmes » de la carte graphique) : la première fois qu'une sorte de
  golem apparaît, la carte prépare son dessin et charge ses images **en plein jeu** (un pour le porte-dalle, deux pour le javelot) ;
  pendant ces arrêts le jeu compte moins de 27 images par seconde deux secondes de suite et rend l'image moins fine (`regler`, dans
  `essai-3d/src/main.js` ; elle ne redevient fine qu'après huit secondes à plus de 52). Les règles du jeu, elles, ne coûtent rien
  (0,03 à 0,07 ms par pas : `tests/cout.py`).
- Corrigé : `preparerDessins()` dans `src/rendu3d.js` — pendant le chargement, un golem de chaque sorte, vu et « pas encore vu », est
  dessiné une fois dans un seul point de l'écran (à l'écran, pas dans une image à part : sinon la carte prépare d'autres dessins).
  Mesuré : 22 programmes dès le début, et plus aucun nouveau quand le rôdeur, le porte-dalle, le javelot ou le faucheur apparaissent.
- Le porte-dalle allégé au passage : **18 000 triangles** au lieu de 40 000 (`origine/golems/tripo/porte-dalle-18.glb`), une seule face
  dessinée (deux faces = un dessin à part, en deux passes quand il est transparent).
- **Pas vérifié sur un vrai iPhone** : si ça rame encore, lui demander le chiffre en haut à gauche (images par seconde) à ce moment-là.

## Le faucheur : nouvelle image debout (5 décembre, 17 h 30 ; 2 crédits) — LE MODÈLE 3D N'A PAS PU ÊTRE FAIT : PLUS DE CRÉDITS

- [Romain, à la voix, 17 h 09] « Oui, vas-y, refais, refais » (une image du faucheur debout, de face, puis son modèle 3D).
- Fait : `essai-3d/origine/golems/debout/faucheur.jpg` (Nano Banana 2.1, d'après l'image validée ; travail Higgsfield
  `9babbd66-7818-4253-a181-bfdd0946f2df`) : debout, de face, jambes et bras écartés du corps, la faux droite dans sa main gauche, le
  bouclier au bras droit. Envoyée à Romain.
- **Bloqué** : Tripo a refusé (« out of credits ») : il reste **0,2 crédit** (les autres conversations en ont dépensé beaucoup dans
  l'après-midi : vidéos Seedance, etc. ; ici, aujourd'hui : 96 pour les huit modèles + 2 pour cette image). À faire dès qu'il y a des
  crédits : `tripo_h3_1_image_to_3d`, `texture_quality: detailed`, **`face_limit: 20000`**, l'image = le travail ci-dessus (12 crédits) ;
  puis `outils/golems` comme le porte-dalle.

## Fluide et net (6 décembre, 0 h 20 ; EN LIGNE, version `1796512766-f2e8` — ⚠ PAS VÉRIFIÉ SUR UN VRAI TÉLÉPHONE : attendre Romain)

Romain, 5 décembre, 23 h 26-23 h 32, iPhone 16 Pro : « c'est tout flou… un problème de fluidité vraiment énorme. Donc il faut revoir tout ça » ; « malgré l'écran flou, on est à moins de 20 images par seconde… il faut que ça reste net, et toujours à plus de 30 images ».

**Ce qui pesait à chaque image** (mesuré : `tests/fluidite_mesure.py`, où chaque chose est éteinte à son tour) :
- 24 lumières ponctuelles et 6 projecteurs de three.js dans la salle : chaque point de chaque personnage calculait les 31 lumières ;
- les 6 projecteurs redessinaient le Pisteur 6 fois (son ombre), même loin d'eux, où elle ne se voit pas ;
- les 78 formes invisibles qui reçoivent son ombre : dessinées 2 fois chacune, 6 × 16 lectures d'ombre par point, sur tout l'écran ;
- 30 000 triangles par golem (31 000 pour le Pisteur), pour 60 à 120 points de haut à l'écran ;
- le dessin du sol (zones rouges, regards), retourné et recalculé point par point avant d'être envoyé à la carte graphique : la plus grosse part du temps du programme (`tests/fluidite_script.py`).

**Ce qui est fait** (le moteur : `essai-3d/src/main.js`, chercher « une lumière LÉGÈRE » ; ici : `src/rendu3d.js`, `src/vue.js`, `construire.py`) :
1. **Les lampes légères (`LAMPES`)**. Les lampes de la salle sont des nombres (`lampeS`), three.js ne les connaît plus. Un personnage = `U = salle.eclairage()` ; chaque matière « standard » : `salle.eclairer(matière, U)`, une fois, **après** les autres retouches (`lueur`) ; à chaque image : `salle.majEclairage(U, x, y, z)` (un point vers sa poitrine). Les 4 lampes les plus fortes à cet endroit sont calculées avec la formule de three.js (lumière et reflets) ; les autres sont fondues (0,25 + 0,5 × le cosinus). Les lampes à ombre (4 cristaux des piliers, 2 grandes torches) n'éclairent que dans leur cône, qui suit le Pisteur, comme avant. **Une matière « standard » qui ne passe pas par `salle.eclairer` est presque noire.** Fait pour : le Pisteur et sa matière d'ombre, sa dague, les golems et ce qu'ils tiennent, javelots, obus, dalle plantée (`eclaire`, `fabJavelot`, `fabObus`, `fabDalle`), le mannequin de l'essai.
2. **L'ombre du Pisteur** : 2 projecteurs éteints (`salle.proj`), posés à chaque image sur les 2 lampes à ombre les plus proches ; la force de la 3e est retirée aux deux autres, pour qu'un échange ne se voie pas ; recalculés seulement quand leur ombre se voit. Seul le Pisteur fait une ombre. Les formes qui la reçoivent : une seule, dessinée une fois (`forceSinglePass`), cachée quand aucune ombre ne se voit ; la carte ne lit l'ombre qu'à moins de 6,5 pas du Pisteur (`uHeros`).
3. **Les modèles allégés** : `construire.py`, table `LEGER` → `essai-3d/outils/alleger-anime.mjs <entrée.json> <sortie.json> <triangles>`. Pisteur 14 000 ; rôdeur, porte-dalle (et le futur `g-faucheur`) 10 000 ; anciens modèles (faucheur, bélier, colosse, frondeur) 13 000 à 16 000 — leurs coutures empêchent de descendre ; ils seront remplacés par ceux de Tripo. `site/<nom>.leger` : la marque « déjà allégé » (date, taille, nombre). Les modèles d'origine ne changent pas. Comparé à l'œil à la taille du jeu : pas de différence.
4. **Le dessin du sol** : `solTex` part tel quel (`flipY = false`, `premultiplyAlpha = true`, pas d'espace de couleur) et une petite matière le pose (haut et bas remis, mélange « déjà multiplié »). L'image à l'écran est la même. 6,3 → 2,7 ms par image ici.
5. **Hors de l'image, un golem n'est pas dessiné** (`R.o.visible`).
6. **Le réglage automatique** (`regler`, dans le moteur) : voir la passation ; il ne rend plus l'image floue pour rien, et il rend la finesse.
7. **Rien n'est préparé pendant le jeu** : `preparerDessins` (golems vus et pas encore vus, javelot, obus, dalle plantée, lueur d'obus) ; l'ombre, pendant les 3 premières images. `tests/fluidite_dessins.py` doit ne rien afficher.

**Mesuré ici** (pas de carte graphique : le dessin est calculé par le processeur, ce qui pèse surtout les triangles) — mêlée de 5 golems, finesse 1 : 427 → 158 ms par image ; 97 → 20 dessins ; 179 000 → 77 000 triangles ; 31 → 4 lumières ; programme 11,9 → 7 ms. Neuf golems : 160 000 triangles au pire.

**Les essais** : `tests/fluidite_mesure.py [finesse]` (le coût d'une image, 4 situations) ; `fluidite_script.py` (où part le temps du programme) ; `fluidite_dessins.py` (ce qui est préparé en plein jeu) ; `fluidite_melee.py` (9 golems, 40 s : erreurs, triangles) ; `fluidite_vues.py <nom>` (5 photos de la salle, pour comparer avant / après) ; `ombres_pisteur.py` (son ombre à 4 endroits).

**Si ça rame encore chez Romain** : lui demander le chiffre en haut à gauche et le moment. Leviers restants, du plus sûr au moins sûr : envoyer le dessin du sol une image sur deux ; baisser encore les anciens modèles ; une ombre plus simple (4 lectures au lieu de 16) ; plafonner la finesse à 1,5 sur téléphone.

## La salle : le tas du haut enlevé, les jardinières traversables (6 décembre, 0 h 20 ; EN LIGNE, même version)

Romain, 23 h 27 : « le tas de débris qui est en haut, il faudrait l'enlever » ; « les massifs de fleurs, il faudrait pouvoir marcher dessus… tout le monde ». Fait dans `essai-3d/outils/salle-pisteur/` : `retirer_tas.py` (la peinture sans le tas : `origine/salle-pisteur/nuit2-droite-sans-tas.png`), `trace.py` (`PEINTURE`, `SOL_REBOUCHE`, `MARCHABLES`), `generer.py` relancé (16 obstacles au lieu de 19). Essai : `tests/marche_fleurs.py`. **La retouche de la peinture est calculée, pas peinte par Higgsfield (plus de crédits) : Romain ne l'a pas encore vue.**

## Les neuf golems de Tripo dans le combat (6 décembre, 1 h 25 ; EN LIGNE, version `1796516586-b235` — PAS ENCORE JOUÉ PAR ROMAIN)

Romain, 0 h 29 : « Ok, c'est mieux. Maintenant, tu m'intègres tous les modèles 3D qui sont disponibles. Tu fais attention à l'échelle. Et toujours, tu essaies d'optimiser au maximum pour que ça rame pas. »

**Fait.** Chaque golem du jeu a son modèle de Tripo, découpé en pièces dures et animé par calcul (`essai-3d/outils/golems`, zéro crédit). Dans `src/rendu3d.js` : `MOD3` (le fichier, la taille, la tache d'ombre), `NEUFS`, et `FILMS_B` (quel film pour quel moment du jeu). Les modèles : `modeles/g-<nom>.json` ; `construire.py` les allège (`LEGER` : 10 000 triangles, colosse 12 000, boule 5 000) et ne recopie plus les anciens (page : 25 → 18 Mo).

| golem du jeu | fichier | taille | ses films → les moments du jeu |
|---|---|---|---|
| rôdeur (`chien`) | `rodeur` | 1,45 | (les siens : `FILMS_R`) |
| porte-dalle (`dalle`) | `g-porte-dalle` | 2,0 | `leve` (zone, 1,2 s) · `frappe` (coup de base) · `charge` |
| javelot | `g-javelot` | 2,3 | `arme` (zone, 1,0 s : il vise, lance ; sa lance — l'os `Lance` — disparaît de 1,0 à 1,72 s, le temps d'en reprendre une) · `pique` (coup de base) · `recul` |
| bélier | `g-belier` | 1,5 | `gratte` · `charge` (en boucle) · `tete` (le coup de tête) — refait le 6 décembre au matin, voir à la fin |
| mortier | `g-mortier` | 2,2 | `tire` (la boule — l'os `Boule` — disparaît de 0,52 à 1,95 s : elle est partie, il recharge) |
| cuirassé | `g-cuirasse` + `g-boule` | 2,3 | `frappe` (coup de base) · `ramasse` ; quand il roule (`etat === 'roule'`), son corps est caché et c'est `g-boule` (son modèle en boule, même échelle) qui tourne selon le chemin parcouru |
| colosse | `g-colosse` | 3,4, puis **5,1** le 6 décembre au matin (voir à la fin) | `pilon` (toutes ses zones rouges : les poings levés pendant 1,0 s, puis ils tombent) · `chaine` ; l'os `Flammes` (les flammes de ses cheminées, modelées en dur) : caché depuis le 6 décembre au matin, remplacé par du vrai feu |
| réparateur (`repare`) | `g-reparateur` | 1,9 | `rayon` tant qu'il répare (`g.penche`) ; modèle animé par la conversation de l'essai en vraie 3D (`essai-3d/site/reparateur.json`, `essai-3d/outils/reparateur`) |
| faucheur | `g-faucheur` | 2,5 (faux comprise) | `fauche` (zone, 1,0 s : il se tord en arrière ; puis la faux balaie le demi-cercle) · `coupe` (coup de base, à 0,5 s) · `volte` (son bond) |

Tous ont aussi `repos`, `marche` (calée sur le chemin parcouru : `pas` = ce qu'il avance par tour de film), `coup` (touché), `mort` (le film `mort` n'est plus joué depuis le 6 décembre au matin : ils tombent en morceaux).

**Les tailles** : celles choisies par Romain le 5 décembre (photo « 2 — plus petits »). `python3 tests/tailles.py 8770 sortie.jpg` : la photo des neuf VRAIS golems du jeu autour du Pisteur, sur le sol libre du haut de la salle (envoyée à Romain le 6 décembre).

**Le faucheur** : c'est le modèle en pose de coup (le seul disponible). Ses bras, son bouclier et sa faux sont soudés : une seule pièce (`Faux`), qui ne peut presque pas bouger sans se décoller du torse. Donc c'est le bassin et le torse qui tournent pour faucher (il finit presque de dos), et ses pieds sont ramenés sous lui par calcul. **Si Romain ne l'aime pas : faire le modèle debout** (image prête, 12 crédits, voir plus haut « Le faucheur : nouvelle image debout » ; lui demander avant de dépenser).

**Fluidité** (mesurée ici, sans carte graphique — ⚠ pas sur un vrai téléphone) :
- `tests/fluidite_melee.py` (les neuf golems ensemble, 40 s de combat) : 97 600 triangles au plus, 23 à 32 dessins par image, 19 matières au début et 19 à la fin (rien n'est fabriqué en plein combat) ;
- `tests/fluidite_mesure.py` (5 golems, la scène de mesure habituelle) : 133 ms par image (158 avec les anciens modèles), 17 dessins (20), 65 600 triangles (77 000) ;
- aucun golem ne fait d'ombre portée (une tache au sol) ; hors de l'écran, il n'est pas dessiné.

**Défauts connus** : le javelot et le réparateur reculent avec leur film de marche vers l'avant ; quelques miettes flottent près du javelot et du colosse (des éclats du modèle restés à la mauvaise pièce) ; les sabots avant du bélier s'enfoncent parfois un peu ; le colosse et les autres ne prennent pas le reflet des lampes lointaines ; la dalle plantée est encore l'ancien modèle (`dalle.json`) ; dans `rendu3d.js`, le code qui animait les anciens modèles est resté (il ne sert plus).

**Essais** : `python3 tests/golem_vu.py 8770 <type> sortie.jpg [distance] [images] [pas] [code]` (un golem filmé de près, image par image ; exemples de code : `"G[0].cdS=0;"` pour qu'il lance tout de suite son grand coup, `"G[0].boule=true;"` pour le cuirassé) ; `tests/golem_etats.py`.

## Après l'essai de Romain du 6 décembre (10 h 25 ; EN LIGNE, version `1796548953-540e` — PAS ENCORE REJOUÉ)

Romain, à la voix, 9 h 08, après avoir joué avec les neuf golems (ses mots sont dans `PASSATION.md` et la Bible § 18.21) : les morts en miettes ; le bélier « se déplace de façon assez moche » ; le colosse 50 % plus grand au moins, imposant dans ses pas, ses cheminées animées ; embuscade et assommer de 50 % plus loin ; « des ralentissements quand le Pisteur a attaqué » ; « sinon tout le reste est pas mal ».

### Les morts : en morceaux (`src/rendu3d.js`, « la mort : il tombe en morceaux »)
- Chaque golem est fait de pièces dures, une par os. À sa mort (`eclater`), chaque os est détaché du squelette (`racine.attach(os)` : même place, même pose) et devient une pièce libre (`majEclat`) : une vitesse vers l'extérieur et vers le haut, plus la poussée du coup (loin du Pisteur) ; la pesanteur ; un rebond amorti ; puis elle se couche (son côté le plus mince se tourne vers le haut, sinon une jambe resterait plantée debout) ; elle reste au sol ; elle rétrécit jusqu'à rien, chacune à son tour. Puis le golem est oublié.
- `mesurerPieces` (au chargement) : pour chaque os, la boîte de ses sommets — d'où le centre et l'épaisseur de la pièce.
- Table `ECLAT` : `petit` (rôdeur, javelot, faucheur, réparateur : ils éclatent, 1,0 s au sol) ; `gros` (porte-dalle, cuirassé, mortier, bélier : ils s'effondrent presque sur place, du haut vers le bas, 2,6 s au sol) ; `colosse` (3,4 s).
- Le rôdeur a des articulations souples (948 triangles à cheval sur deux os) : ils s'étiraient en longues lames. À sa mort, sa forme est remplacée par la même sans ces triangles (`__morts`).
- Ce qui vole autour (cailloux, éclats, l'onde) : ce sont ceux du jeu 2D, dessinés par-dessus, comme avant. Aucune matière nouvelle.
- La lance déjà lancée du javelot reste cachée ; un cuirassé tué en boule : son corps réapparaît et tombe en morceaux.
- Vérifier : `python3 tests/mort_vue.py 8770 sortie.jpg chien javelot dalle …` (le colosse : `VUE=1,400,420` devant).

### Le colosse : 5,1, des pas de géant, des cheminées qui crachent
- `MOD3.colosse` : `haut: 5.1` (3,4 avant), `H3: 5.5` (la hauteur de sa barre de vie, au-dessus des cheminées), `lourd`, `cheminees`. **Ses règles n'ont pas changé** (rayon 1,05, zones rouges) : agrandir son rayon l'aurait coincé dans les passages (les chemins des golems ne comptent pas au-delà d'un rayon de 1,0) ; il déborde donc à l'image sur les murs qu'il longe, et le Pisteur qui le frappe est entre ses pieds.
- Ses pas (`essai-3d/outils/golems/colosse.py`, `marche`) : 0,34 × 5,1 = 1,73 pas du jeu par tour de film, soit un pas toutes les 0,58 s à sa vitesse (avant : quatre petits pas par seconde). Le corps s'enfonce d'un coup à chaque pied posé. Dans le jeu (`majBipede`, `D.lourd`) : à chaque demi-tour de film — c'est là que le pied se pose —, deux nuages de poussière sous le pied et une secousse de l'écran (plus forte quand il est près du Pisteur ; `JEU.secousse`, ajouté dans `src/vue.js`). Le son de ses pas (du jeu 2D) se règle sur la même longueur : `construire.py` remplace `pas:1.6` par `pas:1.734`.
- Ses cheminées : `MAT_FUMEE`, `fabFumee`, `majFumee`. Des POINTS ronds et flous (72 au plus, un seul dessin) : à la bouche de chaque tuyau (`cheminees`, dans le repère de l'os `Torse`), une lueur qui bat, des flammes (13 par seconde), des étincelles (3), de la fumée (6). La fumée cache, le feu s'ajoute (une seule matière : couleurs déjà multipliées). L'os `Flammes` est réduit à rien. Éteintes quand il meurt ou qu'on ne le voit pas.

### Le bélier : réanimé (`essai-3d/outils/golems/belier.py`, `quadrupede.py`)
Avant, chaque patte tournait comme un balancier : les pieds glissaient. Maintenant chaque pied vise un point du sol (`viser`), s'y pose et y reste pendant que le corps passe au-dessus (`allure`) ; les sabots avant restent à plat. Un trot enlevé pour marcher (`pas: 0.42`), un galop pour charger, il gratte le sol d'une patte, son coup de tête part des pieds plantés.

### Embuscade et assommer : de 50 % plus loin
`construire.py` : `embuscade:{…portee:2.2` → `3.3` (la même distance sert aux deux gestes). **Combat 3D seulement** : le combat 2D (`../combat-pisteur`, sur le site) garde 2,2.

### Les ralentissements quand le Pisteur attaque
- Mesuré : `python3 tests/fluidite_attaques.py` — il compte, image par image, les appels coûteux à la carte graphique (matières fabriquées, images et tampons envoyés, objets créés) pendant une suite de gestes : embuscade, trois coups de dague, assommer, saut, bandage, golems tués.
- Trouvé : à la première entrée dans l'ombre, 3 matières fabriquées en plein jeu (la silhouette violette du Pisteur, en deux passes, et sa dague) ; au premier coup, 2 de plus (la traînée de la lame, en deux passes) et une image (la fumée). Sur un téléphone, chaque matière fabriquée = un arrêt.
- Corrigé : `C3.chauffer` (`src/rendu3d.js`), appelé par `pret()` de `essai-3d/src/main.js` quand TOUT est chargé : le Pisteur dans l'ombre puis à découvert, la dague en main, la traînée, la fumée, la poussière et le feu du colosse sont dessinés une fois dans un seul point de l'écran. La silhouette de l'ombre, la traînée et les golems à moitié transparents : une passe au lieu de deux (`forceSinglePass`). La traînée ressert d'un coup à l'autre (avant : une forme et une matière neuves à chaque coup).
- Après : plus rien de fabriqué ni de créé pendant ces gestes. `tests/pisteur_vu.py` : le Pisteur de près (à découvert, dans l'ombre, embuscade, dague) — même image qu'avant.
- **Pas vérifié sur un vrai téléphone.** Reste, si Romain voit encore des à-coups : (1) le jeu fait EXPRÈS un arrêt sur image aux gros coups (`hitstop` : 0,09 s à l'embuscade, 0,06 s au 3ᵉ coup de dague et à l'assommer — règles du combat 2D) : le lui demander ; (2) une 2ᵉ ombre portée s'allume quand il passe entre deux lampes (le Pisteur dessiné une fois de plus) ; (3) le dessin du sol envoyé à chaque image.

### Défauts connus (en plus de ceux d'avant)
Le colosse géant passe à travers les murs à l'image quand il les longe (ses règles gardent son rayon de 1,05) ; ses poings frôlent le sol et s'y enfoncent d'un rien à chaque pas ; les pièces d'un mort peuvent traverser un mur ou un tonneau en tombant (elles ne connaissent que le sol).

