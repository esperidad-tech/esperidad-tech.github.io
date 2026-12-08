# La toute fin : Raban dans vos têtes — maquette (8 décembre 2026)

**En ligne, page à part, hors du jeu : https://claude.ai/artifact/7yEhHZ8Mfw8VVXYaJmwexu** (version 2, `1796754329-9c0b`, 8 décembre, 19 h 26 ;
la version 1, `1796754213-0582`, n'avait pas le « 3, 2, 1… GO ! » en gros de l'écran GO de l'enquête 10).
Go de Romain, 18 h 53 : « Ok, commence à me faire une maquette de tout ça. » Le texte (version 3, travaillé avec lui de 16 h 45 à 17 h 58) :
`claude/fin-raban-dans-les-tetes-texte.md` dans le projet ; la forme : Bible § 18.42 ; la maquette : Bible § 18.51.

## Ce que fait la page
- **Accueil** : « 📱 Ma tablette » (on choisit son héros, comme l'enquête 10) ou « 🖥️ Les 4 tablettes ici » (les quatre écrans côte à côte, chacun
  avec son son un peu à gauche ou à droite : pour essayer seul). « Commencer : au début / aux questions / à la question 8 / au choix » (pour essayer
  vite). « Effacer la fin déjà vue sur cette tablette » (la fin est gardée).
- **Chargement** (le pourcentage), puis **« Attends tes amis ! »** et le GO jaune, comme la fin de `jeu/enquete10/` (`bDernierGo`) : c'est là que
  cette page viendra se brancher.
- **La suite, écrite d'avance, la même sur les quatre tablettes** (`plan()` dans `src/index.html`), lue à l'heure de l'horloge du son :
  1. **le noir et le silence** (7 s), puis le grave (une nappe sans rythme, un peu plus haute ou plus basse selon la tablette), un craquement de
     cristal, un cœur lent (sur la tablette du Sage seulement : un rythme sur quatre tablettes décalées sonnerait faux), la fumée rouge ;
  2. **il arrive** (≈ 30 s → 1 min 10) : huit répliques coupées d'une tablette à l'autre, son visage sur une seule à la fois, qui sort du flou ;
  3. **les huit questions** (1 min 18 → 7 min 30), deux par héros : la voix pose la question sur la tablette du héros, quatre réponses à toucher
     (« C'est moi » toujours là), **10 s** ; pendant ce temps, une autre tablette chuchote (un « doute ») avec ses yeux ; Raban répond dès qu'on a
     touché (ou à la fin des 10 s) : « Oui. Exact. » / « Non. C'était … » / « Moi ? Non… pas cette fois. C'était … » / « Tu ne sais pas ? C'était … »,
     puis sa révélation. La suite est réglée sur la réponse la plus longue : les tablettes restent calées quoi qu'on touche. Question 8 :
     « Regarde. », l'image du mur vide (le gant, les traces), « Qui a disparu ? » ; puis « Moi. » (Sage) et « Il n'y a plus que moi. » (Barde) ;
  4. **les villageois** au loin, de plus en plus fort, d'une tablette à l'autre : « Ne l'écoutez pas ! » ; puis Raban, à bout, son visage qui
     tremble sur les quatre : « Je n'ai plus de force. Tuez-moi… et Grosbec aura gagné. » (≈ 7 min 47) ;
  5. **le choix** (≈ 7 min 57) : « L'épargner » / « Le tuer » ; le bouton donne un symbole ; on touche le portrait de chaque ami pour taper le sien ;
     tous pareils → la fin ; pas pareils → « Ha… Vous n'êtes même pas d'accord… », les boutons reviennent, « Essai 2 » (les symboles changent à
     chaque essai : `ESSAIS`) ; un symbole qui n'existe pas à cet essai = une faute de frappe : la case se secoue et se vide. Toucher « Essai N »
     change le numéro (pour remettre une tablette au même essai que les autres). **La fin vue est gardée** (`localStorage` `fin-raban-vue`) :
     rejouée, plus de boutons, la même fin.
  6. **Les deux fins sont des places réservées** : « on le tue » = « Non… NON ! », l'explosion, un éclair blanc ; « on l'épargne » = ses yeux qui
     s'éteignent. Une petite ligne dit ce qui reste à faire.

## Les fichiers
- `src/index.html` : toute la page (le style, la suite écrite, les tablettes, le choix). `python3 construire.py` → `site/index.html` (il y recopie
  les durées des répliques, `site/durees.json`).
- `repliques.json` : le texte de chaque réplique. `urls.txt` : où Higgsfield a rangé chaque réplique brute ; `./telecharger.sh` les remet dans
  `brut/` (pas dans git).
- `voix.py` : brut → `site/v-*.mp3` (la voix « dans la tête » : tout près, une deuxième voix une octave dessous très discrète, un souffle
  chuchoté collé à la voix, un peu de grain, une petite réverbération sombre ; les villageois : au loin, deux voix + deux montées ou descendues).
- `ambiance.py` : le grave, le cœur, le souffle (fabriqués ici, aucune banque de sons) ; le craquement repris de la phase 3 (`son-cristal-casse.mp3`).
  `son-v-defaite.mp3` et `son-explosion.mp3` sont copiés de `phase3-raban/jeu/site/`.
- `transcrire.py` : vérifie chaque réplique mot à mot (faster-whisper ; `pip install faster-whisper librosa`).
- `outil-plan.js` : imprime la suite (qui parle, où, quand) sans navigateur : `node outil-plan.js`.
- `essai.py [questions|choix|tout] [dossier des photos]` : l'essai dans Chromium (la vue à quatre) ; 8 décembre : **TOUT EST BON**.
- `origine/` : les images brutes de Higgsfield, la prise de référence de la voix.

## Comment c'est fait (Higgsfield, 8 décembre)
- **La voix** : Seed Audio 1.0 (`seed_audio`, 0,3 crédit la réplique), **clonée sur la voix de Raban du combat** (16 premières secondes de
  `phase3-raban/origine/sons/voix/A.mp3` → `origine/ref-raban.mp3`, média `07806fb2-b3db-4eee-94b8-609b6520f9dc`), vitesse −20 (−25 pour les
  chuchotements). Une réplique refusée par erreur (« J'ai vu tout ce qu'elle a vu… », marquée « nsfw ») : réécrite « Tout ce qu'elle a vu, je l'ai
  vu. Tout ce qu'elle savait. » Les villageois : voix toutes faites (Arthur, Élodie) ; Céline ne parlait pas français (écartée).
- **Changé dans le texte pour l'oreille** (dit à Romain) : r3 « Votre maire est devenu un monstre » s'entendait « votre mère » → « Grosbec est devenu
  un monstre » ; r8 finissait coupé (« qui sait le combat ») → « …qui sait le combattre. Une seule. » ; q8 « Qui manque ? » mal compris → « Qui a
  disparu ? ».
- **Les images** : GPT Image 2.6 (`auto`), 1,5 crédit, référence `06f5282d` (son visage de la phase 3) : `visage-a` (la moitié du visage dans le
  noir), `visage-b` (de face, bas du visage dans la fumée), `visage-c` (les yeux et les pics dans la fumée rouge) ; `mur` (le mur où Grosbec est
  tombé, un gant par terre, des traces qui s'en vont). La fumée rouge : `fumee-*.png`, fabriquées ici.
- Crédits Higgsfield : environ 113 au départ ; ~20 dépensés.

## À voir avec Romain
- La voix (clonée, lente, chuchotée) : assez proche de Raban, assez flippante, compréhensible ? (personne ne l'a écoutée : Claude ne peut pas
  entendre ; vérifiée seulement à la reconnaissance de la parole).
- Le visage : il fait peur (un crâne de cristal qui sourit) ; pour 11 ans, à juger.
- La question écrite en petit au-dessus des réponses (en plus de la voix) : à garder ?
- Le chuchoteur, la tablette du cœur, celle qui dit la dernière phrase (le Sage) : des choix de Claude.
- Les deux fins (à écrire) ; le feu d'artifice.
