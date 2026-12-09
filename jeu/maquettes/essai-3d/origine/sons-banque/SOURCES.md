# Les sons pris dans des banques (9 décembre 2026)

Romain, 9 h 42 : « Est-ce qu'on peut aller chercher des sons dans une banque de données gratuite ou alors une banque de données payante
mais libre de droit, avec de la bonne qualité ? » — oui. Ici : d'où vient chaque son, sous quelle licence, et ce qu'on a le droit d'en faire.
Les recettes (quel morceau de quel fichier) : `outils/banque_sons.py`.

## 1. LEGIT Audio — « Fire Staff Sound Effects » (dans le jeu) — CC0, domaine public

- Page : https://opengameart.org/content/fire-staff-sound-effects — auteur : LEGIT Audio — licence affichée sur la page : **CC0**.
- Fichier : https://opengameart.org/sites/default/files/legit_audio_fire_staff_-_free_0.zip (29 Mo, 25 WAV, 96 kHz, 24 bits, stéréo) :
  de vrais enregistrements d'un bâton de feu (des souffles de flammes, courts et longs, et du feu qui brûle).
- CC0 : aucun crédit à écrire, aucune limite, on peut les mettre dans le dépôt public. (La notice du lot demande seulement, par politesse,
  un petit courriel si on s'en est servi : audiolegitimate@gmail.com. Pas fait ; à proposer à Romain.)
- Gardés ici, en mono 44,1 kHz 16 bits (`brut/legit-fire-staff-NN.flac`, le fichier entier) : 01, 03, 05, 06, 08, 11, 17, 18, 22, 24, 25.
- Ce qu'ils sont, mesuré (je n'entends pas) : 06, 07, 08, 11 : un souffle très court (0,4 à 0,9 s), qui frappe tout de suite ; 01, 03, 16,
  19 : un souffle d'une à deux secondes ; 17 : un long souffle qui tient 1,2 s ; 18 : un coup puis 4 s de feu qui retombe ; 02, 10, 13,
  15 : des passages ; 05 : 6 s de feu calme qui s'agite ; 22 et 24 : 12 s de feu qui brûle, régulier (24 plus clair) ; 25 : le bâton qui
  tourne (un souffle toutes les 0,8 s) ; 20 : un coup très grave ; 21 : plus clair, avec des craquements.

## 2. Mixkit (au choix dans la feuille des sons — PAS dans git)

- Page : https://mixkit.co/free-sound-effects/fire/ (28 sons de feu). Licence : https://mixkit.co/license/#sfxFree, lue le 9 décembre —
  « Mixkit Sound Effects Free License » : gratuit, projets personnels et commerciaux, sans crédit, **les jeux vidéo sont cités** ;
  interdit : redonner le son seul, comme banque, dans un outil ou un modèle, **ou avec des fichiers sources**, et le déposer à son nom.
- Donc : un son de Mixkit peut entrer **dans le jeu** (`site/sons/`), mais ni son fichier d'origine ni ses versions « au choix » ne vont
  dans ce dépôt public (`brut-mixkit/` et `choix-sons/mixkit/` sont ignorés par git). La feuille des sons, elle, est privée.
- Pris (le fichier est à `https://assets.mixkit.co/active_storage/sfx/<numéro>/<numéro>-preview.mp3`, MP3 stéréo ~250 kbit/s) :
  « Wizard fire woosh » 1326, « Long fire beam » 1336, « Fuel explosion » 1705, « Big fire magic swoosh » 1327 — à remettre dans
  `brut-mixkit/mixkit-<nom>-<numéro>.mp3` (les noms exacts : `outils/banque_sons.py`) si on refait les versions au choix.
- Les autres numéros de la page (au cas où) : Short fire whoosh 1345, Fire swoosh burning 1328, Soft woosh fire 1346, Fire explosion 1343
  (il met 2 s à monter), Fire match lighting 2590, Big fire flame burning 1331, Fire woosh 1348, Fireball spell 1347 (0,35 s de blanc au
  début, monte en 0,7 s), Ghost fire swoosh 1340, Intense long fire beam 1341, Small meteor falling 1337, Fast ignition fire 1349,
  Fire spell with explosion 1338, Big fire burning 1335, Big fire spell burning 1332, Aggressive fire flame 1333, Catapult fire whoosh
  1344, Zippo fire close 1334, Fire spell with thunder 1339, Big fire magic swoosh 1327, Ignition metal fire 1342, Campfire crackles 1330.
- **Les pages de mixkit.co refusent les robots** (une épreuve Cloudflare dès la deuxième page lue par programme) : la liste a été lue
  dans le Chrome de Romain (avec son accord : « Fais pour le mieux »), les fichiers pris ensuite sur le serveur de fichiers. Ne pas
  insister par programme sur mixkit.co.

## 3. Regardé, pas pris (tous CC0, OpenGameArt)

- « 80 CC0 RPG SFX » (rubberduck) : https://opengameart.org/content/80-cc0-rpg-sfx — `spell_fire_01` à `07` : très clairs (centre vers
  4 kHz), plutôt des sons de jeu que du vrai feu.
- « Fireball » (Julien Matthey) : https://opengameart.org/content/fireball-1 — un seul son qui monte puis retombe (2 s), très grave.
- « Flare ignition » (qubodup), « Catching fire » (themightyglider), « Fire Crackling » (AntumDeluge), « Explosions » (EZduzziteh : des
  raies nettes au spectre, donc fabriqués), « Fireplace Sound loop » (PagDev, 29 s de cheminée).

## 4. Les banques, ce qu'on sait (9 décembre)

- **OpenGameArt** : se lit et se télécharge d'ici, sans compte ; la licence est écrite sur chaque page (prendre CC0). Peu de choix.
- **Freesound** : le plus grand choix de vrais sons en CC0 ; d'ici il faut une clé (un compte gratuit de Romain) — pas encore donnée.
- **Mixkit** : voir plus haut.
- **Sonniss** (lots gratuits « GDC », qualité professionnelle, sans crédit) : pas joignable d'ici ; c'est Romain qui télécharge (7,5 Go
  pour le lot 2026).
- **Le catalogue de sons de Higgsfield (Epidemic Sound)** : chaque téléchargement y vaut pour une piste dans une vidéo — pas pour un jeu.
  Ne pas s'en servir pour le jeu.
- **Payant** : Soundsnap (sa formule « Pro » couvre les jeux), les lots de sons de jeu (Unity Asset Store, Fab) — prix pas regardés.

## 5. Les sons de midi (9 décembre, 11 h 42 – 12 h 40) et les pas (13 h)

Faits dans une autre conversation (« Sons et animations du jeu »), repris ici depuis la page d'essai : sa liste détaillée (les adresses
des pages) n'a pas été reprise. Elle a noté : « tous CC0, OpenGameArt, sauf la viande qui frémit (Freesound, CC0, prise sur l'écoute de
la page, sans compte) ». Le nom du son d'origine est gardé pour chaque fichier dans `site/sons/sons.json` (clé `banque`) :
- `qubodup-electric-spell` (gant, coque, orbe posée), `artisticdude-swish-09` (le sifflement avant le coup), `wolftech-portal` (portail),
  `rubberduck-bfh-rock-hit-01`, `rubberduck-rpg-gem-02/03`, `rubberduck-rpg-stones-04`, `rubberduck-sfx100v2-stones-01`,
  `rubberduck-bfh-hit-05` (pattes des réparateurs), `rubberduck-creature-bug-04` (leur mort), `ogrebane-teleport` (le drain),
  `rubberduck-bfh-rock-falling-03` (craquement des cristaux), `ignasd-ice-shatter-*` (bris des cristaux : « suite »),
  `rubberduck-sfx100-explosion`, `tillbehrend-glass-breaking` (explosions des mains), `legit-fire-staff-05`, `sketchman3-wind-woosh-loop`,
  `lukacafuka-meat-sizzling` (la viande qui frémit), `pfnienow-powerup` (orbe dans la lanterne), `qubodup-mech-stomp` (coup de pied),
  `starninjas-cave-in` (fêlures), `kodack-soda-fizz` (fin du soin du Sage).
- **Musique de la danse** : « Carnival Rides » de Buch (OpenGameArt, CC0) → `musique.wav` ; la polka de « 4 Music Box Tracks » de Mjorlaja
  (OpenGameArt, CC0) → `musique2.wav`.
- **Les pas** : « RPG sounds » de Kenney Vleugels (CC0, sa licence est dans le lot) — https://opengameart.org/content/50-rpg-sound-effects
  (`RPGsounds_Kenney.zip`, 0,7 Mo). Les dix pas sont gardés : `brut/kenney-footstep00.flac` … `09`. Héros de devant : 05, 07, 08, 02
  (`site/sons/pas*.mp3`) ; le Pisteur : 04, 09, 06, 00 (`combat-pisteur-3d/sons/pas-1…4.mp3`, `combat-pisteur-3d/outils/pas_pisteur.py`).

## 6. Pris le 9 décembre à 20 h (le sort et le soin de chaque héros contre Raban ; les pas du Pisteur) — tous CC0

| Fichier dans `brut/` | Page | Sert à |
|---|---|---|
| `paveroux-bow-drawn` | https://freesound.org/people/Paveroux/sounds/490556/ (Freesound, CC0, l'écoute de la page) | le Pisteur bande son arc |
| `saturdaysoundguy-longbow-release` | https://freesound.org/people/saturdaysoundguy/sounds/394179/ (Freesound, CC0) | la corde qui claque |
| `ali6868-bow-release` | https://freesound.org/people/Ali_6868/sounds/384917/ (Freesound, CC0) | en réserve |
| `theshuggie-footsteps-carpet` | https://freesound.org/people/theshuggie/sounds/371017/ (Freesound, CC0) | les pas du Pisteur sur le tapis |
| `bart-step-cloth-1…4` | https://opengameart.org/content/footsteps-leather-cloth-armor (CC0 ou OGA-BY 3.0 au choix : CC0 pris) | ses chaussons (furtif) |
| `kenney-cloth1…4` | https://opengameart.org/content/50-rpg-sound-effects (Kenney, CC0) | ses bandages |
| `jeanliu-*` (flèche, carquois, fiole qu'on remplit, bouchon, whoosh) | https://opengameart.org/content/fantasy-sound-effects-tinysized-sfx (Jean Liu, CC0) | l'arc, l'Alchimiste |
