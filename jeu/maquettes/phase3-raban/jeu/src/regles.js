/* ==========================================================
   Phase 3 de l'enquête 10 — CONTRE RABAN (7 décembre : la salle du Pisteur explosée, en vraie 3D)
   Les règles de la version 4 contre Grosbec de lumière (Bible § 18.19), reprises telles quelles ; seule la salle change :
   un pas = un mètre du sol peint (outils/camera.py) ; x = X + 12, y = Z + 24 ; Raban sur le cristal rouge.
   (ancien en-tête : MAQUETTE, VERSION 4 (Bible § 18.19) : la vue World of Warcraft ; une seule faiblesse pour toute l'équipe (une partie
   de Grosbec, montrée sur une seule tablette), une seule attaque par héros, le sort qui rebondit revient sur celui qui l'a lancé.
   Les règles seules, sans dessin : ce fichier tourne aussi dans node (tests/).
   Distances en pas, durées en secondes (comme la phase 2 et le combat du Pisteur).
   (R) = décidé par Romain (§ 18.16) ; (C) = point de départ de Claude, à régler en jouant.

   Les quatre tablettes ne sont pas reliées. Chacune calcule LA MÊME suite des coups de Grosbec
   (aucun Math.random dans la suite), et ne simule que SON héros.
   (v16, R 8 déc. 12 h 36 → 12 h 40 : « que ça soit toujours le même combat, avec les mêmes attaques qui s'enchaînent, avec un ordre
   défini » ; « le côté hasard, c'est calculé à l'avance » ; « go […] que tout soit calibré et que ça soit exactement les mêmes ») :
   plus de numéro de partie : la suite est TOUJOURS celle de PARTIE_FIXE (choisie par tests/calibrer.js, Bible § 18.43).
   En mode seul, la tablette simule aussi trois robots (les amis), pour essayer sans quatre tablettes.
   ========================================================== */
(function (G) {
'use strict';

var ROLES = ['pisteur', 'alchimiste', 'barde', 'sage'];
// (v16, R) le combat écrit d'avance : toujours cette suite-là, partie, « Recommencer » et nouvelle partie (le « hasard » est calculé à
// l'avance). Choisie parmi 1000 par tests/calibrer.js (durée au milieu des autres, chacun crie autant, boules et endroits sûrs bien mêlés).
var PARTIE_FIXE = 586;   // (v16) 408 ; (v19) 743 ; (v20) 817 ; (v21) 586 ; (v22, 8 déc. 16 h : les doubles plus larges sauf la zone mortelle, les coins rognés, les quatre quarts à chaque cristal) tests/calibrer.js refait : 67 bien mêlées, 14 toujours gagnées ; la 586 reste la plus au milieu (pilote bon 4 min 52, moyen 8 min en comptant les « Recommencer »)
// (v19) les vidéos du corbeau et là où il se pose (v19/preparer.py → v19/videos.json ; recopié ici à la main)
var CORBEAUX = [
  {n: 'lanterne2', x: 6.66, y: 4.75, q: [0]},
  {n: 'v20hautgauche', x: 6.5, y: 6.0, q: [0]},
  {n: 'statue3', x: 15.2, y: 8.4, q: [1]},
  {n: 'statue', x: 14.84, y: 12.53, q: [2]},
  {n: 'fontaine', x: 17.5, y: 14.3, q: [2]},
  {n: 'fontaine2', x: 17.3, y: 13.8, q: [2]},
  {n: 'devantdroite', x: 15.0, y: 15.0, q: [2]},
  {n: 'v20basdroite', x: 14.0, y: 15.5, q: [2]},
  {n: 'arbre', x: 7.78, y: 12.45, q: [3]},
  {n: 'devantgauche', x: 9.0, y: 14.0, q: [3]},
  {n: 'lanterne', x: 8.62, y: 9.78, q: [0, 3]},
  {n: 'statue2', x: 16.5, y: 8.5, q: [1, 2]},
  {n: 'terrasse', x: 12.0, y: 5.5, q: [0, 1]},
  {n: 'centre', x: 12.06, y: 6.78, q: [0, 1]},
  {n: 'arbre2', x: 12.83, y: 4.96, q: [0, 1]},
  {n: 'v20bascentre', x: 12.0, y: 13.5, q: [2, 3]},
  {n: 'v20gauche', x: 11.2, y: 13.0, q: [2, 3]}
];
var REG = {
  salle: {L: 24, P: 16.6},                     // (C, v3) plus large que profonde, pour remplir l'écran d'un téléphone couché ; Grosbec au fond (y = 0)
  grosbec: {x: 12, y: 7.5, r: 1.5},            // (C, 7 déc.) Raban, au-dessus du cristal éclaté ; on ne passe pas dessous            // (C) son pied ; on ne marche pas dessus
  heros: {pv: 100, r: 0.22, vit: 3.2, x: 12, y: 12.2},   // (7 déc. 14 h 14) les héros deux fois plus petits dans la salle ; (C) 3,2 m/s   // (C, 7 déc.) 4 m/s : la salle est plus grande que celle de la v4   // (R) la course de la phase 2 : 3,6 pas par seconde
  sort: {lance: 3, vol: 0.5, retour: 0.55, rebond: 15},   // (R, v4) une seule attaque, lente (3 s sur place) ; sur la mauvaise partie, elle revient sur moi : 15
  soin: {lance: 2, rend: 50},                 // (R) le soin de la phase 2
  saut: {L: 3, dur: 0.32, recharge: 1.5},     // (R) le saut de la phase 2
  bouclier: {dure: 5, recharge: [20, 60], marge: 6, fenetre: 480},   // (v20) la recharge de chacun : voir rechargesBouclier()                        // (R) 3 s ; la recharge est dans les réglages (10 s de base) — (v7) 5 s : la boule est criée 2 s plus tôt, le bouclier levé au cri doit encore tenir à l'impact
  bouge: 0.25,                                // (C) au-delà de ce petit coup de pouce, on bouge (et le sort est coupé)
  // (v15, R 8 déc. 11 h 53 : « le héros meurt, le combat continue, mais il a plus aucune info […] on voit les 3 cœurs et hop, il y en a un qui
  // disparaît […] après une seconde […] un bouton revivre […] quand les 3 cœurs sont perdus […] un bouton recommencer ») : au deuxième combat,
  // trois cœurs ; à chaque mort, un cœur fait « pop » et s'en va, et 1 s après, « Revivre » (on repart là où on en est, sans revenir en arrière) ;
  // plus de cœur : « Recommencer » (le combat depuis le début, tout le monde ensemble au bouton jaune). Le premier combat garde l'attente de 20 s.
  // Les robots (mode seul) se relèvent seuls au bout de 2,5 s (le temps d'un enfant qui touche « Revivre »).
  mort: {attente: 20, intouchable: 3, coeurs: 3, revivre: 1.0, robot: 2.5},        // (R, 8 déc. 11 h 19 : « un timer de 20 secondes ») on revient tout seul après 20 s (avant : 15, et 10 encore avant) ; (C) 3 s intouchable — (R, 7 déc. 14 h 14) 15 s        // (R) on revient tout seul après 10 s ; (C) 3 s intouchable
  eclair: {tous: 2, montre: 0.55, tambour: 0.45},   // (R) des éclairs en permanence ; (C) un toutes les 2 s, 0,45 s pendant le tambour
  // (R, 8 déc. 19 h 52, pour l'enquête 10 en vrai : « le début du combat […] il faut qu'il soit beaucoup plus court parce que on s'ennuie […]
  //  il faut que ça dure juste 30 secondes. Et après, juste avant de s'énerver contre nous et de nous tuer, il faut qu'il dise je vais vous
  //  montrer ma réelle puissance […] il tende sa main […] comme Palpatine, 1 million d'éclairs qui partent vers nous. Et il y a notre vie qui
  //  fond. Et là […] on se fait projeter au sol ») : 30 s d'éclairs ; sa réplique (2,8 s, il se concentre, pas d'éclair) ; la tempête
  //  d'éclairs (2,4 s, la vie fond jusqu'à zéro) ; projetés au sol. (Avant : 60 s, puis 10 s de « tambour ».)
  combat1: {tenir: 30, puissance: 2.8, tempete: 2.4, eclairTempete: 0.06},
  film: 9,                                    // (C) l'œil qui se ferme, puis on rouvre les yeux sous la rune d'Odette (ecrans.js : oeilEtRune), avant le bouton jaune
  lancement: 2,                               // (C) après le bouton jaune : deux secondes de calme
  // les trois endroits sûrs (R : la fontaine, la lanterne, la statue cassée) ; (C) leur place et leur taille
  lieux: [{n: 'lanterne', x: 7.05, y: 6.24, r: 0.25, sur: 1.7}, {n: 'statue', x: 15.94, y: 9.17, r: 0.8, sur: 2.1}, {n: 'fontaine', x: 17.49, y: 14.27, r: 1.75, sur: 3.3}],
  lieuR: 0.45, surR: 1.4,   // (7 déc.) chaque lieu a sa taille : r (l'objet), sur (l'endroit sûr, depuis son centre) ; la statue = Elyra pétrifiée                    // l'objet (on ne marche pas dessus) ; l'endroit sûr autour de lui
  zone: {annonce: 6.5},                       // (R, v4) 6 s entre l'annonce et la frappe (4 s : « carrément trop court ») ; (R, 7 déc. 15 h 10) Raban s'y prépare tout ce temps : 6,5 s
  mega: {annonce: 4.8, prepa: 5},             // (R) moins de 3 s pour le bouclier ; (R, 7 déc. 15 h 10) Raban forme sa boule 5 s avant (tout le monde le voit, personne ne sait sur qui)
                                              // (R, 7 déc. 22 h 31 : « le temps est vraiment trop court… au moins 2 secondes de plus, pour qu'on ait le temps de réagir ») : criée 4,8 s avant
  infoMontree: 6,                             // (C) la partie faible bouge sur Grosbec pendant 6 s, sur la tablette qui doit la crier
  // la montée (R) : tranquille au début, puis ça se resserre en 3 ou 4 minutes, puis ça accélère doucement
  montee: {fin: 210, ajoutZones: 30, ajoutMega: 60,
    faible: {de: [22, 27], a: [18, 22]},      // (R) 15 à 20 s ; (C) 22 à 27 s au départ — (R, 7 déc. 23 h 31 : « à la fin du combat… ça change trop vite
                                              // les parties à cibler. Réduis-moi ça ») : 18 à 22 s, et elle n'accélère plus après 3 min 30 (avant : jusqu'à 12–14 s)
    zones: {de: [9, 12], a: [6, 9], mini: 7},     // (R) ; (C, v4) jamais moins de 7 s : avec 6 s d'annonce, un seul endroit sûr à la fois
    mega: {de: [18, 22], a: [13, 17], mini: 8},   // (ancien, avant le 7 déc. 15 h 10)
    sorts: {de: [9, 12], a: [3.5, 5.5], mini: 2.5},   // (R, 7 déc. 15 h 10 : un gros sort préparé à la fois, des éclairs entre) (C) le temps d'éclairs entre deux gros sorts
    apres: 0.065, plancher: 0.6},             // (C) ensuite, 6,5 % plus serré chaque minute, jusqu'à 60 %
  reprise: 30,                                // (R) un point de reprise toutes les 30 s environ
  coups: {court: 20, normal: 40, long: 57},   // (v15) 15/30/43 ; (v21, R 8 déc. 14 h 38 : « je pense que tu vas pouvoir mettre 40 coups. Parce que quand il y a les phases du cristal, on peut le taper ») 20/40/57
  // (v9, R 8 déc. 0 h 24 : « le cristal ») Raban enferme un héros dans un cristal, au centre (là où il était) ; une fois par héros, quatre fois
  // en tout, sans qu'on puisse l'éviter. Pendant ce temps tout le reste s'arrête : Raban vole en corbeau et pique sur un quart de la salle
  // (parfois deux d'un coup : il se dédouble) ; seul le prisonnier voit où, et le crie. Les tablettes ne se parlent pas : le cristal dure
  // un temps fixe (il se fissure, puis éclate) ; un sort qui le touche compte comme un coup juste sur Raban, sur la tablette de celui qui tire.
  // (v15, R 8 déc. 11 h 51 : « on va mettre un cristal toutes les 2 minutes » ; « c'est pas grave s'il y a pas tout le monde dans les cristaux »)
  //   à 2, 4, 6 et 8 min : avec 30 coups, le combat dure 3 min 30 à 4 min 30, donc un ou deux cristaux
  // (v18, R 8 déc. 12 h 59 : « 2 minutes c'était un peu long. Donc mets-moi toutes les 1 minute 15 ») : à 1 min 15, 2 min 30, 3 min 45, 5 min
  // (v21, R 8 déc. 14 h 38 : « la phase du cristal, elle arrive toutes les minutes. Mais […] au moment où le cristal il explose et qu'il revient, là ça dure
  // […] 50 secondes […] du moment où la phase du cristal est finie […] il faut le cibler avec les parties du corps. Et après, hop, tu remets un corbeau ») :
  // le premier cristal à 1 min, puis chacun 50 s après la fin du précédent (avant, v18 : toutes les 1 min 15 depuis le début de chacun)
  cristal: {premierCristal: 60, apres: 50, nombre: 4, jeu: 0,
    prise: 1.6, tenu: 37.9, retour: 2.0,            // (v21) 37,9 s : cinq piqués (avant 44,7 pour six) ; le dernier 4,2 s avant que le cristal éclate            // (v20) 44,7 s : le dernier piqué 4,2 s avant que le cristal éclate            // (v15) 36 s (avant : 25) ; (v16) 43,6 s : six piqués, le dernier 4,2 s avant que le cristal éclate              // (R) environ 25 s dans le cristal ; (C) 1,6 s pour l'enfermer, 2 s pour que Raban revienne
    // (v20, R 8 déc. 13 h 57 : « les zones en pointillé, elles s'affichent vraiment encore plus en avance, qu'elles s'affichent tout de suite ») : le rond
    // du piqué suivant se montre 0,3 s après la frappe du précédent (le premier : dès que le cristal est fermé) ; toujours un piqué toutes les 6,8 s
    premier: 1.6, annonce: 6.5, entre: 0.3,         // (avant, v16 : 3 ; 4 ; 2,8)         // (v15) 4,8 s de calme entre deux (avant : 1,2) ; (v16, R 8 déc. 12 h 52 : « les attaques, elles mettent trop
                                                    // de temps entre chaque attaque […] réduis de 2 secondes ») 2,8 s : un piqué toutes les 6,8 s (avant 8,8)         // (C) le premier piqué annoncé 3 s après le début ; 4 s entre ce que voit le prisonnier et le piqué ; 1,2 s de calme entre deux
    piques: 5, doubles: [2, 2, 2, 2],               // (v21, R 8 déc. 14 h 38 : « au lieu d'en mettre 6, t'en mets 5 ») : cinq, les deux derniers doublés               // (R) quatre piqués par cristal ; « de temps en temps il se dédouble » : (C) aucun au premier cristal, puis 1, 1, 2
                                                    // (v16, R 8 déc. 12 h 52 : « fais en sorte qu'il y ait 6 attaques. Et à la fin, les 2 dernières, tu fais des doubles zones ») : 6, les 2 dernières doublées
    degats: 60, marge: 0.8,                         // (v13, R 8 déc. 11 h 18 : « je préfère qu'on one-shot plutôt que 60 dégâts ») : le piqué TUE d'un coup (degats ne sert plus) ; (R) le rond dépasse un peu du quart
    // (v12, R 8 déc. 9 h 43 : « je veux qu'elles soient rondes […] tout le quart soit rempli […] c'est pas grave si ça déborde ») un ROND par quart :
    // le plus petit rond qui couvre tout le sol marchable du quart (x, y, rayon en m) ; il déborde sur les quarts voisins
    ronds: [[9.1, 5.7, 5.4], [16.15, 5.8, 6.16], [15.95, 13.0, 5.12], [9.15, 13.3, 4.17]],
    centre: {x: 12, y: 7.5}, sortie: {x: 12, y: 9.6},
    coupe: {x: 12, y: 10.3},                        // (R) la salle coupée en quatre : la bande d'or du milieu (x = 12) et le bord du temple (y = 10,3)
    // (v19, R 8 déc. 13 h 05 : « tes vidéos, elles sont valables, tu peux les mettre telles quelles […] sous le corbeau, on prend 100 dégâts. Quand on est
    // au milieu de la carte, on prend que 50. Et plus on s'éloigne, plus on descend […] si on s'éloigne bien de la zone, on prend 0 dégâts ») :
    // chaque piqué = UNE vidéo du corbeau, montrée entière ; les dégâts dépendent de la distance à l'endroit où il se pose DANS LA VIDÉO (mesuré par
    // v19/preparer.py, en m) ; (C) les paliers : moins de 3 m : 100 (on tombe) ; 3 à 5,5 m : 75 ; 5,5 à 8 m : 50 ; 8 à 10,5 m : 25 ; plus loin : rien.
    // (v23, R 8 déc. 16 h 05 : « augmenter un petit peu la zone à 100 et la zone à 75. Et faire en sorte qu'il faille vraiment bouger beaucoup pour se prendre
    // le 25 et 50 ») : 4 / 7 / 9 / 11 m (avant : 3 / 5,5 / 8 / 10,5) ; (C) les doubles ne s'élargissent plus (v22 : × 1,3) : tout a grandi
    paliers: [[4.0, 100], [7.0, 75], [9.0, 50], [11.0, 25]], doubleLarge: 1.0,
    departs: [[12, 11], [6.8, 6.6], [19, 15.5], [20.4, 6.6]],   // (v23) là où vise le premier piqué de chaque cristal : devant le cristal, le fond à gauche, devant à droite, le fond à droite
    // les vidéos : n (corbeau-<n>.mp4), x, y (là où il se pose) ; q (les quarts touchés : ceux à moins de 1,5 m de là où il se pose) — un seul quart :
    // un piqué simple ; deux ou plus (il se pose entre deux zones, ou au centre) : un piqué « double » (les deux derniers de chaque cristal)
    corbeaux: CORBEAUX}
};
// (v9, R) les quatre quarts de la salle : 0 la lanterne (au fond à gauche), 1 la statue (au fond à droite), 2 la fontaine (devant à droite), 3 l'arbre (devant à gauche)
var QUARTS = ['lanterne', 'statue', 'fontaine', 'arbre'];
function quartDe(x, y) { var C = REG.cristal.coupe; return x < C.x ? (y < C.y ? 0 : 3) : (y < C.y ? 1 : 2); }
function horsQuart(x, y, q) {   // la distance (en mètres) entre ce point et le quart q (0 dedans)
  var C = REG.cristal.coupe, droite = q === 1 || q === 2, fond = q === 0 || q === 1;
  var dx = droite ? Math.max(0, C.x - x) : Math.max(0, x - C.x), dy = fond ? Math.max(0, y - C.y) : Math.max(0, C.y - y);
  return Math.hypot(dx, dy);
}
function dansRond(x, y, q) { var R = REG.cristal.ronds[q]; return Math.hypot(x - R[0], y - R[1]) <= R[2]; }
// (v19) les dégâts du piqué à cet endroit : selon la distance à l'endroit où le corbeau se pose (REG.cristal.paliers)
// (v23) l'endroit marchable où un piqué fait le moins mal (à égalité : le plus loin de là où il se pose) — la grille du sol, tous les 0,5 m
var GRILLE_SOL = null;
function plusSur(p) {
  if (!GRILLE_SOL) { GRILLE_SOL = []; for (var x = 4; x <= 23; x += 0.5) for (var y = 4; y <= 17.5; y += 0.5) if (dansSol(x, y)) GRILLE_SOL.push([x, y]); }
  var best = null, bd = 1e9, bl = -1;
  GRILLE_SOL.forEach(function (g) { var d = degatsCorbeau(g[0], g[1], p), l = Math.hypot(g[0] - p.x, g[1] - p.y); if (d < bd || (d === bd && l > bl)) { bd = d; bl = l; best = g; } });
  return best;
}
// (v20, R 8 déc. 13 h 57 : « si l'épicentre il est au centre de la carte, bah là, il faut juste dire éloignez-vous du centre ») : à moins de 3,5 m du milieu
function auCentre(p) { return Math.hypot(p.x - 12, p.y - 8.5) < 3.5; }
// (v22, R 8 déc. 15 h 06, son choix : « les doubles frappent plus large ») : un piqué double (entre deux zones) frappe 1,5 fois plus loin
function largeur(p) { return p.quarts && p.quarts.length > 1 ? REG.cristal.doubleLarge : 1; }
// (la zone où l'on tombe garde ses 3 m : seuls les ronds de 75, 50 et 25 s'élargissent)
function degatsCorbeau(x, y, p) { var d = Math.hypot(x - p.x, y - p.y), k = largeur(p), P = REG.cristal.paliers; for (var i = 0; i < P.length; i++) if (d < P[i][0] * (i ? k : 1)) return P[i][1]; return 0; }
function dansPique(x, y, quarts) { for (var i = 0; i < quarts.length; i++) if (dansRond(x, y, quarts[i])) return true; return false; }   // (v12) les ronds
var DEFAUT = {
  mode: 'seul',       // 'seul' (trois robots) | 'quatre' (quatre tablettes)
  eclairs2: 10,       // (R : à régler en jouant) dégâts d'un éclair, deuxième combat : 0 | 5 | 10 | 15 | 20
  eclairs1: 30,       // (R : « 30 points toutes les deux secondes ») premier combat : 20 | 30 | 40
  recharge: 10,       // (R) la recharge du bouclier : 10 | 15 | 20 s
  vie: 'normal',      // court | normal | long
  robots: 0.95,       // en mode seul, la chance qu'un robot voie et crie une info : 0,95 | 0,9 | 0,75 | 0,6
  debut: 1,           // 1 : le premier combat ; 2 : le deuxième ; 3 : le deuxième, au plus dur (3 min 30)
  sons: true,
  role: 'barde',
  partie: 1
};
var PARTIES = ['tete', 'torse', 'brasG', 'brasD', 'jambeG', 'jambeD'];   // (R) six parties ; gauche et droite vues de l'écran
var MOTS = {tete: 'La tête !', torse: 'Le torse !', brasG: 'Bras gauche !', brasD: 'Bras droit !',
  jambeG: 'Jambe gauche !', jambeD: 'Jambe droite !', lanterne: 'La lanterne !', statue: 'La statue !', fontaine: 'La fontaine !', arbre: 'L\'arbre !', mega: 'Bouclier, vite !'};
var SYMS = ['🌙', '⭐', '☀️', '🔑', '🍄', '🐟', '🌳', '🔔', '🎩', '❤️', '🐱'];   // les symboles du jeu

/* ---------- le hasard partagé (le même sur les quatre tablettes) ---------- */
function hash(s) { var h = 2166136261 >>> 0; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } return h >>> 0; }
function rngDe(s) {
  var a = hash(String(s));
  return function () { a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function entre(r, a, b) { return a + (b - a) * r(); }
function entier(r, n) { return Math.floor(r() * n); }
function arr(x) { return Math.round(x * 100) / 100; }
function lerp(a, b, k) { return a + (b - a) * k; }
function cl(v, a, b) { return Math.max(a, Math.min(b, v)); }

/* l'écart entre deux coups d'une même sorte, au temps T du deuxième combat */
function ecart(r, sorte, T) {
  var M = REG.montee, s = M[sorte], t0 = sorte === 'zones' ? M.ajoutZones : sorte === 'mega' ? M.ajoutMega : 0;
  var k = cl((T - t0) / (M.fin - t0), 0, 1);
  var a = lerp(s.de[0], s.a[0], k), b = lerp(s.de[1], s.a[1], k);
  var f = T <= M.fin || sorte === 'faible' ? 1 : Math.max(M.plancher, 1 - M.apres * (T - M.fin) / 60);   // (v7) la partie à viser ne s'accélère plus à la fin
  return Math.max(s.mini || 0, entre(r, a, b) * f);
}

/* ---------- la suite des coups du deuxième combat (20 minutes, calculée une fois) ----------
   infos : {k:'info', quoi:'part'|'zone'|'mega', donneur, cible (null pour la partie et la zone : c'est pour tous), tA, tFin, val, ref}
   coups : {k:'faible', t, part, id} (v4 : la même pour toute l'équipe) ; {k:'zone', id, tA, tI, lieu, donneur} ; {k:'mega', id, cible, tA, tI, donneur} */
var CACHE = {};
// (v13, R 8 déc. 10 h 23 : « Raban, il attaque jamais 3 fois au même endroit. 2 fois, ok, mais pas 3. Et c'est valable pour toutes ces attaques […]
// et même pour le bouclier ») : x ne peut pas venir une troisième fois si les deux dernières attaques l'avaient déjà (h : les dernières, la plus récente d'abord)
function troisFois(h, x) { var dans = function (v) { return v === x || (v && v.indexOf && v.indexOf(x) >= 0); }; return h.length >= 2 && dans(h[0]) && dans(h[1]); }
function suite(partie) {
  if (CACHE[partie]) return CACHE[partie];
  var r = rngDe('phase3-v4|' + partie), FIN = 20 * 60, id = 0;
  var faibles = [], zones = [], megas = [], infos = [], cris = {pisteur: 0, alchimiste: 0, barde: 0, sage: 0};
  // (v9) les quatre cristaux, d'abord (un hasard à part) : qui est enfermé (chacun une fois), et les piqués du corbeau
  var cristaux = [];
  (function () {
    var K = REG.cristal, rc = rngDe('cristaux|' + partie), ordre = ROLES.slice(), hq = [], dernierV = -1, viseCorbeau = [K.sortie.x, K.sortie.y + 1.5], seqAvant = [];   // hq : les quarts des derniers piqués (d'un cristal à l'autre aussi)
    for (var i = ordre.length - 1; i > 0; i--) { var j = entier(rc, i + 1), x = ordre[i]; ordre[i] = ordre[j]; ordre[j] = x; }
    var finAvant = null;
    for (var n = 0; n < K.nombre; n++) {
      var t0 = arr((finAvant === null ? K.premierCristal : finAvant + K.apres) + (rc() * 2 - 1) * K.jeu), c = {k: 'cristal', id: ++id, n: n, t0: t0, prisonnier: ordre[n], piques: []};
      c.tenu = arr(t0 + K.prise); c.casse = arr(c.tenu + K.tenu); c.fin = arr(c.casse + K.retour);
      var tA = c.t0 + K.premier, nd = K.doubles[n] || 0;
      // (v23, R 8 déc. 16 h 05 : « tu fais pas d'aléatoire, et tu fais en sorte que si on reste au même emplacement, on est sûr de mourir […] les corbeaux, à chaque
      // fois, ils se mettent là où étaient les héros. Donc les héros sont obligés de bouger » ; les tablettes ne se parlent pas : le corbeau ne peut pas viser les
      // héros eux-mêmes) : chaque piqué tombe le plus près possible de L'ENDROIT LE PLUS SÛR DU PIQUÉ D'AVANT (là où l'on avait fui) ; rien n'est tiré au hasard.
      // Le premier piqué de chaque cristal vise un endroit différent (REG.cristal.departs).
      // Les deux derniers restent des doubles ; jamais une des deux vidéos d'avant ; jamais trois fois de suite le même quart (si on peut l'éviter).
      var seq = []; viseCorbeau = K.departs[n % K.departs.length];   // (v23) chaque cristal part d'un autre endroit de la salle (sinon, sans hasard, ils se ressemblent)
      for (var p = 0; p < K.piques; p++) {
        var double = p >= K.piques - nd, liste = [];
        K.corbeaux.forEach(function (v, i) { if ((v.q.length > 1) === double) liste.push(i); });
        if (!liste.length) liste = K.corbeaux.map(function (v, i) { return i; });
        var deja = seq.slice(-2).concat(dernierV >= 0 && !seq.length ? [dernierV] : [], seqAvant[p] !== undefined ? [seqAvant[p]] : []);   // (pas la même vidéo qu'au même rang du cristal d'avant)
        var ok = liste.filter(function (i) { return deja.indexOf(i) < 0 && !K.corbeaux[i].q.some(function (x) { return troisFois(hq, x); }); });
        if (!ok.length) ok = liste.filter(function (i) { return deja.indexOf(i) < 0; });
        if (!ok.length) ok = liste;
        ok.sort(function (i, j) { return Math.hypot(K.corbeaux[i].x - viseCorbeau[0], K.corbeaux[i].y - viseCorbeau[1]) - Math.hypot(K.corbeaux[j].x - viseCorbeau[0], K.corbeaux[j].y - viseCorbeau[1]) || i - j; });
        var vi = ok[0], V = K.corbeaux[vi]; seq.push(vi); hq.unshift(V.q.slice());
        viseCorbeau = plusSur({x: V.x, y: V.y, quarts: V.q});
      }
      dernierV = seq[seq.length - 1]; seqAvant = seq;
      seq.forEach(function (vi) {
        var V = K.corbeaux[vi];
        c.piques.push({id: ++id, tA: arr(tA), tI: arr(tA + K.annonce), quarts: V.q.slice(), v: V.n, x: V.x, y: V.y});
        tA += K.annonce + K.entre;
      });
      cristaux.push(c); finAvant = c.fin;
    }
  })();
  function fenetre(t, avant, apres) { for (var i = 0; i < cristaux.length; i++) { var c = cristaux[i]; if (t >= c.t0 - avant && t < c.fin + apres) return c; } return null; }
  // (R, v4) la faiblesse : UNE partie de Grosbec, la même pour toute l'équipe ; elle change toutes les 15 à 20 s (22 à 27 au début)
  (function () {
    var t = 2, av = null;
    while (t < FIN) {
      var p, cf = fenetre(t, REG.infoMontree, 0);
      if (cf) t = cf.fin + 0.5;                                       // (v9) pas de nouvelle faiblesse pendant un cristal : une neuve quand Raban revient
      do { p = entier(r, 6); } while (av && av.part === p);
      av = {k: 'faible', id: ++id, t: arr(t), part: p};
      faibles.push(av);
      t += ecart(r, 'faible', t);
    }
  })();
  // (R, 7 déc. 15 h 10) les gros sorts de Raban, UN À LA FOIS, chacun avec sa longue préparation, des éclairs entre deux :
  //  la grosse zone (il se concentre 6,5 s : c'est l'annonce ; la vague dure 3 s) — un seul endroit sûr pour toute l'équipe ;
  //  la boule d'énergie (il la forme 5 s ; le bouclier se crie 2,8 s avant) — jamais deux fois de suite sur le même.
  //  Avant 60 s, seulement des zones (le deuxième combat ajoute une chose à la fois) ; ensuite, zones et boules mêlées (C : jamais trois pareils de suite).
  var t = REG.montee.ajoutZones, der = [], hz = [], hm = [];   // (v13) hz : les derniers endroits des zones, hm : les dernières cibles des boules
  while (t < FIN) {
    // (v9) rien de gros pendant un cristal (ni sa préparation qui déborderait dessus) : il reprend 3 s après le retour de Raban
    var cz = null; for (var ic = 0; ic < cristaux.length; ic++) { var cc = cristaux[ic]; if (t - 1 < cc.fin && t + REG.zone.annonce + PREPA.zone[1] + 2 > cc.t0) { cz = cc; break; } }
    if (cz) { t = cz.fin + 3; continue; }
    var sorte =t < REG.montee.ajoutMega ? 'zone' : (der.length >= 2 && der[0] === der[1] ? (der[0] === 'zone' ? 'mega' : 'zone') : (r() < 0.5 ? 'zone' : 'mega'));
    var fin;
    if (sorte === 'zone') { var tIz = t + REG.zone.annonce, lz; do { lz = entier(r, 3); } while (troisFois(hz, lz)); hz.unshift(lz);
      zones.push({k: 'zone', id: ++id, tA: arr(t), tI: arr(tIz), lieu: lz}); fin = tIz + PREPA.zone[1]; }
    else {   // (v13, R) la boule : deux fois de suite sur le même, d'accord ; jamais trois (avant : jamais deux)
      var tIm = t + REG.mega.prepa, cand = ROLES.filter(function (x) { return !troisFois(hm, x); }), c = cand[entier(r, cand.length)]; hm.unshift(c);
      megas.push({k: 'mega', id: ++id, tA: arr(tIm - REG.mega.annonce), tI: arr(tIm), cible: c, tP: arr(t)}); fin = tIm + PREPA.mega[1];
    }
    der.unshift(sorte); der.length = Math.min(der.length, 2);
    t = fin + ecart(r, 'sorts', t);
  }
  // qui montre quoi : au hasard, jamais à soi-même, en équilibrant (R : pas de rôle fixe ; chacun crie à peu près autant)
  var tout = [];
  faibles.forEach(function (f) { tout.push({quoi: 'part', ref: f, t: f.t}); });
  zones.forEach(function (z) { tout.push({quoi: 'zone', ref: z, t: z.tA}); });
  megas.forEach(function (m) { tout.push({quoi: 'mega', ref: m, t: m.tA}); });
  tout.sort(function (a, b) { return a.t - b.t || a.ref.id - b.ref.id || (a.quoi < b.quoi ? -1 : 1); });
  tout.forEach(function (x) {
    var cible = x.quoi === 'mega' ? x.ref.cible : null;
    var ok = ROLES.filter(function (g) { return g !== cible; });
    var mini = Math.min.apply(null, ok.map(function (g) { return cris[g]; }));
    ok = ok.filter(function (g) { return cris[g] === mini; });
    var g = ok[entier(r, ok.length)];
    cris[g]++;
    var inf = {k: 'info', quoi: x.quoi, donneur: g, cible: cible, ref: x.ref.id, tA: x.t};
    if (x.quoi === 'part') { inf.val = x.ref.part; inf.tFin = arr(x.t + REG.infoMontree); x.ref.donneur = g; }
    else if (x.quoi === 'zone') { inf.val = x.ref.lieu; inf.tFin = x.ref.tI; x.ref.donneur = g; }
    else { inf.val = null; inf.tFin = x.ref.tI; x.ref.donneur = g; }
    infos.push(inf);
  });
  var S = {partie: partie, faibles: faibles, zones: zones, megas: megas, infos: infos, cris: cris, cristaux: cristaux};
  S.rechargesBouclier = rechargesBouclier(S);   // (v20)
  CACHE[partie] = S;
  return S;
}
/* (v9) le cristal en cours au temps T (de l'enlèvement jusqu'au retour de Raban), ou null */
function cristalA(su, T) { var l = su.cristaux || []; for (var i = 0; i < l.length; i++) { var c = l[i]; if (T >= c.t0 && T < c.fin) return c; } return null; }
function fenetreCristal(su, t, avant, apres) { var l = su.cristaux || []; for (var i = 0; i < l.length; i++) { var c = l[i]; if (t >= c.t0 - (avant || 0) && t < c.fin + (apres || 0)) return c; } return null; }
/* (v9) le piqué que le prisonnier voit en ce moment (annoncé, pas encore tombé), ou null */
function piqueVu(c, T) { if (!c) return null; for (var i = 0; i < c.piques.length; i++) { var p = c.piques[i]; if (T >= p.tA && T < p.tI) return p; } return null; }
function enPrison(S) { return !!(S.cristal && S.cristal.prisonnier === S.moi && S.T < S.cristal.casse); }
/* la faiblesse (la même pour tous) au temps T */
function faibleA(su, T) {
  var f = null;
  for (var i = 0; i < su.faibles.length; i++) { var x = su.faibles[i]; if (x.t <= T) f = x; else break; }
  return f;
}
/* les symboles de victoire (quatre différents) */
function symboles(partie) {
  var r = rngDe('symboles3|' + partie), l = SYMS.slice(), o = {};
  for (var i = l.length - 1; i > 0; i--) { var j = entier(r, i + 1), x = l[i]; l[i] = l[j]; l[j] = x; }
  ROLES.forEach(function (ro, i) { o[ro] = l[i]; });
  return o;
}

/* ---------- une partie sur une tablette ---------- */
function nouvelle(reglages, graine) {
  var reg = {};
  for (var k in DEFAUT) reg[k] = (reglages && reglages[k] !== undefined) ? reglages[k] : DEFAUT[k];
  var H = REG.heros, moi = reg.role;
  var S = {
    reg: reg, moi: moi, seul: reg.mode === 'seul',
    partie: (reglages && reglages.partieEssai) || PARTIE_FIXE,   // (v16) toujours le même combat ; partieEssai : seulement pour les essais (tests/)
    rnd: null,                                   // (v16) le hasard local (la main des éclairs, les robots) : lui aussi écrit d'avance (voir plus bas)
    combat: 1, etat: 'combat', T: 0, reel: 0, attente: 0,
    h: {x: H.x, y: H.y, pv: H.pv, dx: 0, dy: -1, lance: null, saut: null, sautT: 0, mort: 0, intouchable: 0, coupe: 0,
        bouclierFin: -1, bouclierPret: 0, bouge: false, prison: false},
    cristal: null,                               // (v9) le cristal en cours (null hors des cristaux)
    cible: 1,                                    // la partie visée : le torse au départ
    boss: 0, bossMax: 0, faible: null,
    vus: {}, tirs: [], prochainEclair: 1.5, eclairs: [],
    code: {}, symboles: null, symboleT: -1,
    amis: {}, cris: [], relais: {},              // mode seul : les robots, leurs cris pour moi, ce que j'ai crié
    villageois: {x: H.x - 1.0, y: H.y + 1.2, court: null}, bulle: null, dit: {},
    stats: {morts: 0, sorts: 0, justes: 0, rebonds: 0, soins: 0, zones: 0, zonesRatees: 0, megas: 0, megasRatees: 0, reprises: 0, relaisFaits: 0, relaisRates: 0, symboleT: null},
    evts: []
  };
  S.rnd = rngDe('local|' + moi + '|' + S.partie);   // (v16) le même à chaque partie (avant : l'heure)
  S.symboles = symboles(S.partie);
  S.su = suite(S.partie);
  S.bossMax = REG.coups[reg.vie] || REG.coups.normal; S.boss = S.bossMax;   // (au premier combat, la barre ne bouge presque pas : on ne sait rien)
  ROLES.forEach(function (ro) {
    if (ro === moi) return;
    S.amis[ro] = {role: ro, x: H.x + (ro === 'pisteur' ? 1.5 : ro === 'sage' ? 0 : -1.5), y: H.y + (ro === 'sage' ? -1.3 : 0.2), hist: [], delai: ro === 'pisteur' ? 0.15 : 0.3 + 0.25 * S.rnd(), prochainSort: 1 + 3 * S.rnd(),
      // le robot (mode seul)
      mort: 0, bouclierFin: -1, bouclierPret: 0, boss: 0, sait: {}, prochainCoup: 0, voix: 0, symboleCrie: -99, symbole: S.symboles[ro]};
  });
  if (reg.debut >= 2) allerC2(S, reg.debut === 3 ? REG.montee.fin : 0);
  return S;
}
function evt(S, type, o) { o = o || {}; o.type = type; o.t = S.reel; S.evts.push(o); if (S.evts.length > 120) S.evts.shift(); if (S.surEvt) S.surEvt(o); }
function dernier(S, type, depuis) { for (var i = S.evts.length - 1; i >= 0; i--) { var e = S.evts[i]; if (S.reel - e.t > depuis) return null; if (e.type === type) return e; } return null; }
function vivant(S) { return S.h.mort <= 0; }
function protege(S) { return S.h.intouchable > 0; }   // (v20) le bouclier ne protège plus que de la boule (avant : de tout, mais il ne se levait que contre elle)
function sousBouclier(S) { return S.h.bouclierFin > S.T; }

/* le deuxième combat (après le film d'Odette, ou tout de suite pour les essais) */
function allerC2(S, T0) {
  var H = REG.heros, h = S.h;
  S.combat = 2; S.etat = 'combat'; S.T = T0 || 0; S.attente = REG.lancement;
  S.rnd = rngDe('local2|' + S.moi + '|' + S.partie);   // (v16) « Recommencer » rejoue exactement le même combat, jusqu'aux robots
  var cf = fenetreCristal(S.su, S.T, 0, 0); if (cf) S.T = cf.fin + 1;   // (v9) jamais au milieu d'un cristal
  S.cristal = null; h.prison = false;
  S.debutC2 = S.T; S.coeurs = REG.mort.coeurs; S.mortReel = -99;   // (v15) le début du combat (pour « Recommencer ») ; les trois cœurs
  S.bossMax = REG.coups[S.reg.vie] || REG.coups.normal; S.boss = S.bossMax;
  h.pv = H.pv; h.mort = 0; h.intouchable = 0; h.lance = null; h.saut = null; h.x = H.x; h.y = H.y; h.bouclierFin = -1; h.bouclierPret = 0;
  S.vus = {}; marquerPasse(S); S.prochainEclair = S.T + 1.5;
  for (var ro in S.amis) { var a = S.amis[ro]; a.boss = S.bossMax; a.mort = 0; a.sait = {}; a.bouclierFin = -1; a.bouclierPret = 0; a.prochainCoup = 0; a.voix = 0; }
  S.cris = [];
  evt(S, 'combat2');
}
function marquerPasse(S) {   // tout ce qui a commencé avant S.T est considéré comme passé (après « On reprend »)
  var su = S.su;
  su.infos.forEach(function (x) { if (x.tA < S.T) S.vus['i' + x.ref + x.quoi] = 1; });
  su.zones.forEach(function (z) { if (z.tA < S.T) { S.vus['z' + z.id] = 1; S.vus['zi' + z.id] = 1; } });
  su.megas.forEach(function (m) { if (m.tA < S.T) { S.vus['m' + m.id] = 1; S.vus['mi' + m.id] = 1; } });
  su.faibles.forEach(function (f) { if (f.t < S.T) S.vus['f' + f.id] = 1; });
  (su.cristaux || []).forEach(function (c) {   // (v9)
    if (c.t0 < S.T) S.vus['k' + c.id] = 1; if (c.casse < S.T) S.vus['kc' + c.id] = 1; if (c.fin < S.T) S.vus['kr' + c.id] = 1;
    c.piques.forEach(function (p) { if (p.tA < S.T) S.vus['ka' + p.id] = 1; if (p.tI < S.T) S.vus['ki' + p.id] = 1; });
  });
  S.faible = faibleA(su, S.T);
}

/* ---------- le héros prend des coups ---------- */
function blesser(S, n, source) {
  var h = S.h;
  if (!vivant(S) || protege(S) || S.etat !== 'combat' || h.prison) return false;   // (v9) dans le cristal, rien ne le touche
  h.pv -= n; h.coupe = 0.35;
  evt(S, 'aie', {n: n, source: source});
  if (h.pv <= 0) mourir(S, source);
  return true;
}
function mourir(S, source) {
  var h = S.h;
  if (h.mort > 0) return;
  if (h.pv > 0) evt(S, 'aie', {n: h.pv, source: source, tue: true});   // (v13) ce qu'on perd d'un coup (zone, boule) se voit aussi
  h.pv = 0; h.mort = REG.mort.attente; h.lance = null; h.saut = null; S.bulle = null;
  if (S.combat === 2) { h.mort = 1e6; S.coeurs = Math.max(0, S.coeurs - 1); S.mortReel = S.reel; }   // (v15) au deuxième combat : un cœur de moins, on attend « Revivre »
  S.stats.morts++;
  evt(S, 'mort', {source: source, x: h.x, y: h.y});
}

/* ---------- les obstacles ---------- */
// (7 déc.) le sol marchable de la salle explosée : le temple (murs soufflés) et la place devant, jusqu'à la fontaine (outils/camera.py)
// (v22, R 8 déc. 15 h 06 : « quand on se met dans un coin en haut à gauche ou en haut à droite, on n'a aucun souci pour survivre » ; son choix : « coins du fond
// moins profonds ») : les deux coins du fond coupés en biais (des gravats) — avant : [6.3, 1.2], [17.8, 1.2], [19.16, 1.94] … [5.85, 1.94]
// (v23, R 8 déc. 16 h 05 : « on va annuler le fait qu'on puisse aller au fond de la salle […] juste derrière la lanterne, après, on peut plus y aller » ;
// « tout le fond des deux côtés » ; 16 h 06 : « est-ce que tu peux aussi ouvrir la zone du potager ? ») : le fond fermé juste derrière la lanterne (y = 5,8),
// des deux côtés ; le potager ouvert (devant à gauche, jusqu'au bas de l'image) — (v22 : les coins du fond rognés ; avant : [6.3, 1.2] … [5.85, 1.94])
var SOL = [[5.9, 5.8], [21.0, 5.8], [21.6, 6.6], [21.5, 8.84], [20.59, 9.8], [19.6, 11.6], [20.6, 13.2],
  [19.6, 16.35], [10.04, 16.35], [7.6, 16.4], [6.9, 14.6], [6.6, 13.2], [6.23, 10.24]];
var OBJETS = [];   // (v23) le potager est ouvert (avant : {x: 9.2, y: 15.3, r: 0.9}, le coin du potager)
function dansSol(x, y) {
  var d = false;
  for (var i = 0, j = SOL.length - 1; i < SOL.length; j = i++) {
    var a = SOL[i], b = SOL[j];
    if ((a[1] > y) !== (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]) d = !d;
  }
  return d;
}
function versSol(o, r) {   // le point du bord le plus proche, un peu à l'intérieur
  var best = null, bd = 1e9;
  for (var i = 0, j = SOL.length - 1; i < SOL.length; j = i++) {
    var a = SOL[j], b = SOL[i], ex = b[0] - a[0], ey = b[1] - a[1], L2 = ex * ex + ey * ey || 1;
    var k = cl(((o.x - a[0]) * ex + (o.y - a[1]) * ey) / L2, 0, 1), px = a[0] + ex * k, py = a[1] + ey * k, d = Math.hypot(o.x - px, o.y - py);
    if (d < bd) { bd = d; best = [px, py, -ey, ex]; }
  }
  var n = Math.hypot(best[2], best[3]) || 1, nx = best[2] / n, ny = best[3] / n;
  if (!dansSol(best[0] + nx * 0.01, best[1] + ny * 0.01)) { nx = -nx; ny = -ny; }
  o.x = best[0] + nx * (r + 0.02); o.y = best[1] + ny * (r + 0.02);
}
// (v21) le bord le plus proche : sa distance, et la normale vers l'intérieur
function bordProche(x, y) {
  var best = null, bd = 1e9;
  for (var i = 0, j = SOL.length - 1; i < SOL.length; j = i++) {
    var a = SOL[j], b = SOL[i], ex = b[0] - a[0], ey = b[1] - a[1], L2 = ex * ex + ey * ey || 1;
    var k = cl(((x - a[0]) * ex + (y - a[1]) * ey) / L2, 0, 1), px = a[0] + ex * k, py = a[1] + ey * k, d = Math.hypot(x - px, y - py);
    if (d < bd) { bd = d; best = [px, py, -ey, ex]; }
  }
  var n = Math.hypot(best[2], best[3]) || 1, nx = best[2] / n, ny = best[3] / n;
  if (!dansSol(best[0] + nx * 0.01, best[1] + ny * 0.01)) { nx = -nx; ny = -ny; }
  return {d: dansSol(x, y) ? bd : -bd, nx: nx, ny: ny};
}
function libre(x, y, r) {
  if (bordProche(x, y).d < r) return false;
  return ronds(r).every(function (c) { return Math.hypot(x - c.x, y - c.y) >= c.m; });
}
// (v21) avancer de (ddx, ddy) sans jamais quitter le sol : sinon glisser le long de ce qui bloque, sinon sur un seul axe, sinon rester
function deplacer(o, ddx, ddy, r) {
  var x1 = o.x + ddx, y1 = o.y + ddy;
  if (libre(x1, y1, r)) { o.x = x1; o.y = y1; return; }
  var nx = 0, ny = 0, bp = bordProche(x1, y1);
  if (bp.d < r) { nx = bp.nx; ny = bp.ny; }
  else ronds(r).forEach(function (c) { var dx = x1 - c.x, dy = y1 - c.y, d = Math.hypot(dx, dy); if (d < c.m && d > 1e-6) { nx = dx / d; ny = dy / d; } });
  var pn = ddx * nx + ddy * ny;
  if (pn < 0) { var tx = ddx - pn * nx, ty = ddy - pn * ny; if (libre(o.x + tx, o.y + ty, r)) { o.x += tx; o.y += ty; return; } }
  if (libre(o.x + ddx, o.y, r)) { o.x += ddx; return; }
  if (libre(o.x, o.y + ddy, r)) { o.y += ddy; return; }
}
function ronds(r) {
  var B = REG.grosbec;
  return [{x: B.x, y: B.y, m: B.r + r}].concat(REG.lieux.map(function (l) { return {x: l.x, y: l.y, m: (l.r || REG.lieuR) + r}; }), OBJETS.map(function (o) { return {x: o.x, y: o.y, m: o.r + r}; }));
}
// (R, 7 déc. 14 h 14) « le temps qu'il fasse sa préparation de l'attaque, il arrête de faire les éclairs […] dès qu'il a fini, bam, il reprend »
var PREPA = {zone: [REG.zone.annonce, 1.2], mega: [REG.mega.prepa, 0.8]};   // (R, 7 déc. 15 h 10) pas d'éclairs pendant qu'il prépare un gros sort (secondes avant / après l'impact)
function enPreparation(S, T) {
  if (S.combat !== 2) return false;
  var su = S.su, i;
  if (fenetreCristal(su, T, 0.5, 0.8)) return true;   // (v9) pendant un cristal, tout le reste s'arrête (R)
  for (i = 0; i < su.zones.length; i++) { var z = su.zones[i]; if (T > z.tI - PREPA.zone[0] && T < z.tI + PREPA.zone[1]) return true; if (z.tI > T + 10) break; }
  for (i = 0; i < su.megas.length; i++) { var m = su.megas[i]; if (T > m.tI - PREPA.mega[0] && T < m.tI + PREPA.mega[1]) return true; if (m.tI > T + 10) break; }
  return false;
}
function libreEn(x, y, r) {
  if (!dansSol(x, y)) return false;
  var R = ronds(r); for (var i = 0; i < R.length; i++) if (Math.hypot(x - R[i].x, y - R[i].y) < R[i].m) return false;
  return true;
}
function pousser(o, r) {
  var L = REG.salle, B = REG.grosbec;
  for (var pass = 0; pass < 3; pass++) {
    if (!dansSol(o.x, o.y)) versSol(o, r);
    ronds(r).forEach(function (c) {
      var dx = o.x - c.x, dy = o.y - c.y, d = Math.hypot(dx, dy);
      if (d < c.m) { if (d < 1e-6) { dx = 0; dy = 1; d = 1; } o.x = c.x + dx / d * c.m; o.y = c.y + dy / d * c.m; }
    });
  }
}
function aLAbri(x, y, lieu) { var l = REG.lieux[lieu]; return Math.hypot(x - l.x, y - l.y) <= (l.sur || REG.surR); }

/* ---------- les gestes ---------- */
function lancer(S, quoi) {
  var h = S.h;
  if (S.etat !== 'combat' || S.attente > 0 || !vivant(S) || h.lance || h.saut || h.prison) return false;
  if (h.bouge) return false;                                         // (R) on ne lance pas en courant
  if (quoi !== 'soin' && quoi !== 'sort') return false;
  if (quoi === 'sort' && S.boss <= 0 && S.combat === 2) return false;   // (R) en soutien, l'attaque est grise
  if (quoi === 'soin' && h.pv >= REG.heros.pv) return false;
  h.lance = {quoi: quoi, t: 0, dur: quoi === 'soin' ? REG.soin.lance : REG.sort.lance};
  evt(S, 'lance', {quoi: quoi});
  return true;
}
function sauter(S, mx, my) {
  var h = S.h;
  if (S.etat !== 'combat' || S.attente > 0 || !vivant(S) || h.saut || h.sautT > 0 || h.prison) return false;
  var n = Math.hypot(mx || 0, my || 0), dx = n > 0.2 ? mx / n : h.dx, dy = n > 0.2 ? my / n : h.dy;
  h.saut = {t: 0, dx: dx, dy: dy}; h.sautT = REG.saut.recharge;
  if (h.lance) { h.lance = null; evt(S, 'sortCoupe', {par: 'saut'}); }
  evt(S, 'saut');
  return true;
}
// (v13, R 8 déc. 10 h 23 : « le bouclier, il doit être disponible uniquement pour la grosse attaque. Pour les autres attaques, quand on clique dessus,
// ça fait rien. Mais dès qu'il est ciblé par la grosse attaque, on peut cliquer dessus ») : il ne se lève que si la boule me vise (de sa
// préparation à son impact) ; plus de recharge. Le bouton ne change pas d'allure : c'est toujours aux amis de crier « bouclier ! »
function bouleSurMoi(S) { var T = S.T; return (S.su.megas || []).some(function (m) { return m.cible === S.moi && T >= m.tP - 0.05 && T < m.tI + 0.05; }); }
// (v20, R 8 déc. 14 h 04 : « le fait qu'il soit pas actif et qu'on puisse pas appuyer dessus, du coup, à chaque fois qu'il fait son attaque, il suffit d'appuyer
// sur le bouclier et c'est bon, il n'y a pas besoin d'informations […] il faut un long timer […] si on appuie à un mauvais moment, il faut que ça soit payé
// par un cœur […] tu calcules le temps entre chaque bouclier pour chaque personnage […] si tu n'appuies pas dans le moment où il faut, le bouclier il soit en
// train de recharger ») : le bouclier se lève quand on veut ; il ne protège que de la boule ; puis il recharge longtemps. Chaque héros a SA recharge :
// un peu moins que le plus court écart entre deux boules qui le visent (rechargesBouclier) ; bien utilisé, il est toujours prêt ; levé au hasard, il ne l'est plus.
function rechargesBouclier(su) {
  var B = REG.bouclier, r = {};
  ROLES.forEach(function (ro) {
    var t = su.megas.filter(function (m) { return m.cible === ro && m.tI < B.fenetre; }).map(function (m) { return m.tI; }).sort(function (a, b) { return a - b; }), e = Infinity;
    for (var i = 1; i < t.length; i++) e = Math.min(e, t[i] - t[i - 1]);
    r[ro] = Math.round(Math.max(B.recharge[0], Math.min(B.recharge[1], e - B.marge)));
  });
  return r;
}
function rechargeBouclier(S) { return (S.su.rechargesBouclier || {})[S.moi] || REG.bouclier.recharge[1]; }
function bouclier(S) {
  var h = S.h;
  if (S.etat !== 'combat' || S.combat !== 2 || !vivant(S) || h.prison || h.bouclierFin > S.T || h.bouclierPret > S.T) return false;
  h.bouclierFin = S.T + REG.bouclier.dure; h.bouclierPret = S.T + rechargeBouclier(S);
  evt(S, 'bouclier');
  return true;
}
function viser(S, p) {
  if (!(p >= 0 && p < 6)) return false;
  S.cible = p; evt(S, 'vise', {p: p});
  var x = partMontree(S); if (x && x.val === p) relayerPart(S);   // (v4, mode seul) toucher la partie qui bouge, c'est aussi la crier à tous
  return true;
}

/* ---------- le code de la fin ---------- */
function taper(S, ami, sym) {
  if (!vivant(S) || S.combat !== 2 || ami === S.moi) return false;   // (R) on ne tape pas le code quand on est mort
  if (S.symboles[ami] !== sym) { evt(S, 'codeFaux', {ami: ami}); return false; }
  S.code[ami] = sym; evt(S, 'codeBon', {ami: ami});
  if (victoire(S)) { S.etat = 'fini'; evt(S, 'victoire'); }
  return true;
}
function victoire(S) {
  return S.combat === 2 && S.boss <= 0 && ROLES.every(function (ro) { return ro === S.moi || S.code[ro] === S.symboles[ro]; });
}

/* ---------- (v15) « Revivre » : un cœur de moins (déjà compté à la mort), on se relève là où on est, au moment présent ---------- */
function peutRevivre(S) { return S.combat === 2 && S.etat === 'combat' && S.h.mort > 0 && S.coeurs > 0 && S.reel - S.mortReel >= REG.mort.revivre; }
function revivre(S) {
  if (!peutRevivre(S)) return false;
  var h = S.h; h.mort = 0; h.pv = REG.heros.pv; h.intouchable = REG.mort.intouchable;
  S.stats.revies = (S.stats.revies || 0) + 1;
  evt(S, 'releve', {revivre: true});
  return true;
}
/* (v15) « Recommencer » : le deuxième combat depuis son début (Raban à pleine vie, trois cœurs, les codes à refaire) ; à quatre tablettes,
   tout le monde y va (les cœurs perdus, ou ↺) et repart ensemble au bouton jaune */
function recommencer(S) {
  if (S.combat !== 2) return false;
  var T0 = S.debutC2 || 0;
  S.T = T0; allerC2(S, T0);
  S.tirs = []; S.cris = []; S.bulle = null; S.dit = {}; S.relais = {}; S.code = {}; S.symboleT = -1; S.stats.symboleT = null;
  for (var ro in S.amis) S.amis[ro].symboleCrie = -99;
  S.stats.recommence = (S.stats.recommence || 0) + 1;
  evt(S, 'recommence');
  return true;
}

/* ---------- « On reprend » : le dernier point de reprise (toutes les 30 s), sans rien afficher ---------- */
function pointDeReprise(T, su) {
  var p = Math.floor(T / REG.reprise) * REG.reprise, c = su ? fenetreCristal(su, p, 1, 0) : null;
  return c ? Math.max(0, c.t0 - 2) : p;   // (v9) au milieu d'un cristal : on le reprend depuis son début
}
function reprendre(S) {
  if (S.combat !== 2) return false;
  var h = S.h, H = REG.heros;
  S.T = pointDeReprise(S.T, S.su); S.attente = REG.lancement; S.cristal = null; h.prison = false;
  h.pv = H.pv; h.mort = 0; h.intouchable = 0; h.lance = null; h.saut = null; h.bouclierFin = -1; h.bouclierPret = 0;   // (R) chacun garde la vie de Grosbec
  S.vus = {}; marquerPasse(S); S.prochainEclair = S.T + 1.5; S.tirs = []; S.cris = []; S.bulle = null; S.dit = {}; S.relais = {};   // (v9) ce qui revient après la reprise se remontre
  for (var ro in S.amis) { var a = S.amis[ro]; a.mort = 0; a.bouclierFin = -1; a.bouclierPret = 0; a.voix = 0; a.prochainCoup = S.T + 2 + 2 * S.rnd(); }
  S.stats.reprises++;
  evt(S, 'reprise');
  return true;
}

/* ---------- mode seul : je « crie » une info en touchant le portrait d'un ami (ou la bulle du villageois pour l'endroit sûr) ---------- */
function mesInfos(S) {   // les bulles de mon villageois : les infos dont MA tablette est le donneur, en ce moment
  if (S.combat !== 2 || !vivant(S) || S.etat !== 'combat') return [];
  return S.su.infos.filter(function (x) { return x.donneur === S.moi && x.tA <= S.T && S.T < x.tFin; });
}
function relayer(S, ami) {
  if (!S.seul) return false;
  var bu = S.bulle;
  if (!bu || bu.type !== 'villageois' || bu.x.cible !== ami || S.relais[bu.x.ref + bu.x.quoi]) return false;   // (v3) seulement ce que montre la bulle
  S.relais[bu.x.ref + bu.x.quoi] = 1; entendre(S, S.amis[ami], bu.x, S.T + 0.2); S.stats.relaisFaits++;
  evt(S, 'relais', {ami: ami});
  return true;
}
function relayerZone(S) {
  if (!S.seul) return false;
  var bu = S.bulle;
  if (!bu || bu.type !== 'villageois' || bu.x.quoi !== 'zone' || S.relais[bu.x.ref + 'zone']) return false;
  S.relais[bu.x.ref + 'zone'] = 1; for (var ro in S.amis) entendre(S, S.amis[ro], bu.x, S.T + 0.2); S.stats.relaisFaits++;
  evt(S, 'relais', {ami: 'tous'});
  return true;
}
/* (v4) la partie faible que MA tablette montre en ce moment (sur Grosbec), ou null */
function partMontree(S) { var l = mesInfos(S).filter(function (x) { return x.quoi === 'part'; }); return l.length ? l[l.length - 1] : null; }
function relayerPart(S) {
  if (!S.seul) return false;
  var x = partMontree(S);
  if (!x || S.relais[x.ref + 'part']) return false;
  S.relais[x.ref + 'part'] = 1; for (var ro in S.amis) entendre(S, S.amis[ro], x, S.T + 0.2); S.stats.relaisFaits++;
  evt(S, 'relais', {ami: 'tous', part: x.val});
  return true;
}
function aRelayer(S, ami) { var bu = S.bulle; return !!(S.seul && bu && bu.type === 'villageois' && bu.x.cible === ami && !S.relais[bu.x.ref + bu.x.quoi]); }

/* ---------- (v3, Romain : « une seule bulle à la fois ») : ce que montre l'écran, une chose à la fois ----------
   Les candidats : ce que montre mon villageois (à crier aux autres), et, en mode seul, ce que mes robots me crient.
   L'endroit sûr passe avant tout (il coupe la bulle en cours), puis le bouclier, puis le reste, du plus ancien au plus récent.
   Une bulle reste au moins 1,8 s (2,2 s pour un cri), puis laisse la place s'il y a autre chose à montrer ;
   l'endroit sûr et le bouclier disparaissent à la frappe ; en mode seul, une info relayée disparaît. */
function prioBulle(c) { var q = c.x ? c.x.quoi : 'sym'; return q === 'zone' || q === 'corbeau' ? 0 : q === 'mega' ? 1 : c.type === 'villageois' ? 2 : q === 'sym' ? 4 : 3; }
function candidatsBulle(S) {
  var l = [], T = S.T;
  mesInfos(S).forEach(function (x) {
    if (x.quoi === 'part') return;                                   // (v4) la partie faible ne passe pas par une bulle : elle bouge sur Grosbec
    var cle = 'v' + x.ref + x.quoi;
    if (S.dit[cle] || (S.seul && S.relais[x.ref + x.quoi])) return;
    l.push({cle: cle, type: 'villageois', x: x, age: x.tA, fin: x.tFin, mini: 1.8});
  });
  S.cris.forEach(function (c, i) {
    var cle = 'c' + (c.x ? c.x.ref + c.x.quoi : 's' + c.de + Math.round(c.t));
    if (T < c.t || T >= c.fin || S.dit[cle]) return;
    if (S.cristal && c.x && c.x.quoi === 'part') return;   // (v9) pendant un cristal, Raban n'est pas là : on ne crie pas une partie
    l.push({cle: cle, type: 'ami', de: c.de, x: c.x || null, sym: c.sym || null, age: c.t, fin: c.fin, mini: 2.2});
  });
  l.forEach(function (c) { c.prio = prioBulle(c); });
  l.sort(function (a, b) { return a.prio - b.prio || a.age - b.age; });
  return l;
}
function choisirBulle(S) {
  if (!vivant(S) || S.combat !== 2 || S.etat !== 'combat') { S.bulle = null; return; }
  var T = S.T, cur = S.bulle, l = candidatsBulle(S);
  if (cur) {
    var fini = T >= cur.fin || (cur.type === 'villageois' && S.seul && S.relais[cur.x.ref + cur.x.quoi]);
    if (!fini && !l.some(function (c) { return c.cle === cur.cle; })) fini = true;
    if (fini) { S.dit[cur.cle] = 1; cur = S.bulle = null; }
  }
  var autres = l.filter(function (c) { return !cur || c.cle !== cur.cle; });
  if (cur && autres.length) {
    var mieux = autres[0];
    if (mieux.prio <= 1 && mieux.prio < cur.prio) cur = S.bulle = null;                        // l'endroit sûr ou le bouclier coupe la bulle (elle reviendra)
    else if (T - cur.debut >= cur.mini) { S.dit[cur.cle] = 1; cur = S.bulle = null; }          // assez montrée : au suivant
  }
  if (!cur && l.length) {
    var n = l.filter(function (c) { return !S.dit[c.cle]; })[0];
    if (n) { n.debut = T; S.bulle = n; if (n.type === 'villageois') evt(S, 'bulle', {x: n.x}); }
  }
}

/* ---------- les robots (mode seul) ---------- */
function entendre(S, a, x, quand) {
  if (!a) return;
  a.sait[x.ref + x.quoi] = quand;
}
// un robot crie ce que son villageois lui montre (s'il est vivant), un cri à la fois ; on l'entend avec la chance « robots »
function finFaiblesse(su, x, debut) {   // (v3) un cri de partie reste valable jusqu'à la faiblesse suivante (12 s au plus)
  var f = null; su.faibles.forEach(function (y) { if (y.t > x.tA && (!f || y.t < f.t)) f = y; });
  return Math.min(f ? f.t : debut + 12, debut + 12);
}
function robotsCrient(S) {
  var su = S.su, T = S.T;
  su.infos.forEach(function (x) {
    if (x.donneur === S.moi || x.tA > T || S.vus['c' + x.ref + x.quoi]) return;
    var g = S.amis[x.donneur];
    if (T < x.tA + 0.3) return;
    S.vus['c' + x.ref + x.quoi] = 1;
    if (g.mort > 0) return;                                          // sa tablette ne montre plus rien
    if (x.quoi === 'zone') entendre(S, g, x, x.tA + 0.3);            // son villageois court : lui, il sait
    if (S.rnd() > S.reg.robots) return;                              // il ne l'a pas vue, ou pas criée
    var urgent = x.quoi === 'zone' || x.quoi === 'mega';            // l'endroit sûr et le bouclier : on les crie tout de suite, avant le reste
    var debut = urgent ? T + 0.2 + 0.5 * S.rnd() : Math.max(T + 0.3 + 0.7 * S.rnd(), g.voix), fin = debut + (x.quoi === 'mega' ? 0.6 : 1.0);
    g.voix = fin;
    var pour = x.quoi === 'mega' ? [x.cible] : ROLES.filter(function (ro) { return ro !== x.donneur; });   // (v4) la partie et l'endroit sûr : à tout le monde
    if (x.quoi === 'part') entendre(S, g, x, x.tA + 0.3);            // celui qui la voit bouger, lui, il sait
    pour.forEach(function (ro) {
      if (ro === S.moi) S.cris.push({de: x.donneur, x: x, t: debut, fin: urgent ? x.tFin : finFaiblesse(su, x, debut)});   // (v3) l'endroit sûr et le bouclier : jamais après la frappe ; la partie attend son tour tant qu'elle est vraie
      else if (S.rnd() < 0.95) entendre(S, S.amis[ro], x, fin + 0.2 + 0.4 * S.rnd());
    });
  });
}
function robotsJouent(S, dt) {
  var su = S.su, T = S.T;
  for (var ro in S.amis) {
    var a = S.amis[ro];
    if (a.mort > 0) { a.mort -= dt; continue; }
    if (S.combat !== 2) continue;
    var cr = S.cristal;
    if (cr && T < cr.casse) {   // (v9) pendant un cristal : les robots libres tapent le cristal (chaque coup compte)
      if (ro !== cr.prisonnier && T >= cr.tenu && a.boss > 0 && T >= a.prochainCoup) { a.boss -= 1; a.prochainCoup = T + 4 + 2.5 * S.rnd(); if (a.boss <= 0) { a.symboleCrie = -99; evt(S, 'robotSymbole', {ami: ro}); } }
      continue;
    }
    var f = faibleA(su, T);
    // il tape quand il connaît la partie faible (v4)
    if (f && a.boss > 0 && T >= a.prochainCoup) {
      var sp = a.sait[f.id + 'part'];
      if (sp !== undefined && sp <= T) {
        a.boss -= 1; a.prochainCoup = T + 4.5 + 2.5 * S.rnd();
        if (a.boss <= 0) { a.symboleCrie = -99; evt(S, 'robotSymbole', {ami: ro}); }
      } else a.prochainCoup = T + 0.5;
    }
  }
}
function robotZone(S, a, z) {
  if (a.mort > 0) return;
  var su = a.sait[z.id + 'zone'], course = 1.4 + 0.8 * S.rnd();
  if (su !== undefined && su <= z.tI - course) return;               // il a su à temps : il court à l'abri
  // (v13) plus de joker : le bouclier ne sert que contre la boule
  if (S.rnd() < 1 / 3) return;                                       // au bon endroit par chance
  robotMeurt(S, a, 'zone');
}
function robotMega(S, a, m) {
  if (a.mort > 0) return;
  if (a.bouclierFin > m.tI) return;
  var su = a.sait[m.id + 'mega'];
  if (su !== undefined && su <= m.tI - 0.25) { a.bouclierFin = su + REG.bouclier.dure; return; }   // (v13) plus de recharge
  robotMeurt(S, a, 'mega');
}
function robotMeurt(S, a, source) { a.mort = S.combat === 2 ? REG.mort.robot : REG.mort.attente; evt(S, 'robotMort', {ami: a.role, source: source}); }   // (v15) au deuxième combat, il « revit » vite

/* ---------- (v9) le cristal : l'enlèvement, les piqués du corbeau, le cristal qui éclate, Raban qui revient ----------
   Tout suit la suite partagée (les mêmes temps sur les quatre tablettes). Le prisonnier ne craint rien ; il voit où le corbeau va
   piquer et le crie. Les autres ne voient rien venir : pris dans le rond, ils tombent d'un coup (v13, R). */
function cristaux(S, T) {
  var su = S.su, h = S.h, K = REG.cristal;
  S.cristal = cristalA(su, T);
  (su.cristaux || []).forEach(function (c) {
    if (T < c.t0 - 0.01 || T >= c.fin + 1) return;
    var moi = c.prisonnier === S.moi;
    if (T >= c.t0 && !S.vus['k' + c.id]) {
      S.vus['k' + c.id] = 1;
      if (moi) { h.prison = true; h.mort = 0; h.pv = REG.heros.pv; h.intouchable = 0; h.lance = null; h.saut = null; S.bulle = null; }
      else if (S.amis[c.prisonnier]) S.amis[c.prisonnier].mort = 0;
      evt(S, 'cristal', {id: c.id, prisonnier: c.prisonnier, moi: moi});
    }
    c.piques.forEach(function (p) {
      if (T >= p.tA && !S.vus['ka' + p.id]) {
        S.vus['ka' + p.id] = 1;
        evt(S, 'corbeauVise', {id: p.id, quarts: p.quarts, moi: moi});   // (seule la tablette du prisonnier le montre)
        if (S.seul && !moi && S.amis[c.prisonnier] && S.rnd() <= S.reg.robots) {   // mode seul : le robot enfermé crie où le corbeau va piquer
          var debut = T + 0.3 + 0.5 * S.rnd();
          S.cris.push({de: c.prisonnier, x: {quoi: 'corbeau', val: p.quarts, centre: auCentre(p), ref: 'k' + p.id, tA: p.tA, tFin: p.tI}, t: debut, fin: p.tI});
          S.relais['crie' + p.id] = debut;
        }
      }
      if (T >= p.tI && !S.vus['ki' + p.id]) {
        S.vus['ki' + p.id] = 1;
        var n = degatsCorbeau(h.x, h.y, p), dedans = !moi && vivant(S) && n > 0, ok = !dedans || protege(S);
        if (!ok) { S.stats.corbeaux = (S.stats.corbeaux || 0) + 1; blesser(S, n, 'corbeau'); }   // (v19, R) selon la distance : 100 dessous (on tombe), puis 75, 50, 25, rien
        evt(S, 'corbeau', {id: p.id, quarts: p.quarts, ok: ok, moi: moi, touche: !ok, n: ok ? 0 : n});
        if (S.seul) for (var ro in S.amis) if (ro !== c.prisonnier) robotCorbeau(S, S.amis[ro], p, c);
      }
    });
    if (T >= c.casse && !S.vus['kc' + c.id]) {
      S.vus['kc' + c.id] = 1;
      if (moi) { h.prison = false; h.x = K.sortie.x; h.y = K.sortie.y; h.intouchable = 1.5; pousser(h, REG.heros.r); }
      evt(S, 'cristalCasse', {id: c.id, prisonnier: c.prisonnier, moi: moi});
    }
    if (T >= c.fin && !S.vus['kr' + c.id]) { S.vus['kr' + c.id] = 1; evt(S, 'rabanRevient', {id: c.id}); }
  });
  if (!S.cristal || T >= S.cristal.casse) h.prison = false;
}
// mode seul, je suis enfermé : toucher le quart qui s'allume, c'est le crier aux robots
function crierCorbeau(S, x, y) {
  if (!S.seul || !enPrison(S)) return false;
  var p = piqueVu(S.cristal, S.T); if (!p) return false;
  var q = quartDe(x, y); if (p.quarts.indexOf(q) < 0 || S.relais['kq' + p.id + '_' + q] !== undefined) return false;
  S.relais['kq' + p.id + '_' + q] = S.T; S.stats.relaisFaits++;
  evt(S, 'relais', {ami: 'tous', quart: q});
  return true;
}
function robotCorbeau(S, a, p, c) {
  if (a.mort > 0) return;
  var sait;
  if (c.prisonnier === S.moi) sait = p.quarts.every(function (q) { var t = S.relais['kq' + p.id + '_' + q]; return t !== undefined && t <= p.tI - 1.0; });
  else { var tc = S.relais['crie' + p.id]; sait = tc !== undefined && tc <= p.tI - 1.0 && S.rnd() < 0.95; }
  if (sait) return;
  // (v13) plus de joker : le bouclier ne sert que contre la boule
  if (S.rnd() < 1 / 3) return;                       // au bon endroit par chance (les ronds couvrent beaucoup : un tiers)
  robotMeurt(S, a, 'corbeau');                       // (v13, R) d'un coup
}

/* ---------- un pas de temps ---------- */
function pas(S, dt, entree) {
  S.reel += dt;
  var h = S.h;
  if (h.coupe > 0) h.coupe = Math.max(0, h.coupe - dt);
  if (S.etat === 'film') { S.attente -= dt; if (S.attente <= 0) { S.etat = 'go'; evt(S, 'go'); } return; }
  if (S.etat !== 'combat') return;
  if (S.attente > 0) { S.attente -= dt; suivre(S, dt); return; }      // les deux secondes de calme après le bouton jaune
  S.T += dt;
  var T = S.T;
  // le héros : la mort, le retour
  if (h.mort > 0 && S.combat !== 2) { h.mort -= dt; if (h.mort <= 0) { h.mort = 0; h.pv = REG.heros.pv; h.intouchable = REG.mort.intouchable; evt(S, 'releve'); } }   // (v15) au deuxième combat : « Revivre »
  if (h.intouchable > 0) h.intouchable = Math.max(0, h.intouchable - dt);
  if (h.sautT > 0) h.sautT = Math.max(0, h.sautT - dt);
  // se déplacer
  // (v21, R 8 déc. 14 h 38 : « quand on s'approche du bord […] il tremblait, comme s'il revenait en arrière sur place […] quand on longe le bord, on peut
  // même plus appuyer sur les sorts parce qu'il est comme bloqué ») : il ne sort plus jamais du sol (avant : il sortait, puis était renvoyé dedans à chaque
  // image) ; contre un bord, il glisse le long ; et il ne « court » que s'il avance vraiment (le pouce poussé contre un mur ne coupe plus les sorts)
  var mx = entree ? entree.mx || 0 : 0, my = entree ? entree.my || 0 : 0, m = Math.hypot(mx, my), veut = vivant(S) && !h.prison && m > REG.bouge;
  var x0 = h.x, y0 = h.y;
  if (h.prison) { var KC = REG.cristal.centre; h.x = KC.x; h.y = KC.y; h.lance = null; h.saut = null; }   // (v9) enfermé : il ne bouge plus
  else if (vivant(S)) {
    if (h.saut) {
      var v = REG.saut.L / REG.saut.dur;
      deplacer(h, h.saut.dx * v * dt, h.saut.dy * v * dt, REG.heros.r); h.saut.t += dt;
      if (h.saut.t >= REG.saut.dur) h.saut = null;
    } else if (veut) {
      var k = Math.min(1, m);
      deplacer(h, mx / m * k * REG.heros.vit * dt, my / m * k * REG.heros.vit * dt, REG.heros.r); h.dx = mx / m; h.dy = my / m;
    }
    pousser(h, REG.heros.r);
  }
  h.bouge = veut && Math.hypot(h.x - x0, h.y - y0) > REG.heros.vit * dt * 0.25;   // il avance vraiment (au moins un quart de sa course)
  if (h.bouge && h.lance) { h.lance = null; evt(S, 'sortCoupe', {par: 'bouge'}); }   // (R) seul le fait de bouger coupe un sort ou un soin
  // lancer
  if (h.lance && vivant(S)) {
    h.lance.t += dt;
    if (h.lance.t >= h.lance.dur) {
      var q = h.lance.quoi; h.lance = null;
      if (q === 'soin') { h.pv = Math.min(REG.heros.pv, h.pv + REG.soin.rend); S.stats.soins++; evt(S, 'soigne'); }
      else { var surC = !!(S.cristal && S.T < S.cristal.casse); S.tirs.push({quoi: q, x: h.x, y: h.y, t: 0, part: S.cible, cristal: surC}); S.stats.sorts++; evt(S, 'part', {quoi: q, cible: S.cible, cristal: surC}); }   // (v9) pendant un cristal, le sort part sur le cristal
    }
  }
  // l'attaque vole jusqu'à Grosbec : sur la partie faible, elle fait mal ; ailleurs, elle rebondit et revient sur moi (v4 : 15)
  var neufs = [];
  S.tirs = S.tirs.filter(function (s) {
    s.t += dt;
    if (s.retour) {
      if (s.t < REG.sort.retour) return true;
      if (blesser(S, REG.sort.rebond, 'rebond')) S.stats.retours = (S.stats.retours || 0) + 1;
      evt(S, 'retour', {part: s.part, x: h.x, y: h.y});
      return false;
    }
    if (s.t < REG.sort.vol) return true;
    // (v9, R) un sort qui touche le cristal compte comme un coup juste sur Raban (sur MA tablette) ; et si Raban n'est pas là, rien ne rebondit
    if (s.cristal || (S.cristal && T < S.cristal.casse)) {
      if (S.boss > 0 && S.combat === 2) {
        S.boss = Math.max(0, S.boss - 1); S.stats.justes++; S.stats.cristal = (S.stats.cristal || 0) + 1; evt(S, 'touche', {part: s.part, quoi: s.quoi, reste: S.boss, cristal: true});
        if (S.boss <= 0) { S.symboleT = S.reel; S.stats.symboleT = T; evt(S, 'symbole'); if (victoire(S)) { S.etat = 'fini'; evt(S, 'victoire'); } }
      }
      return false;
    }
    var f = S.combat === 2 ? S.faible : faibleA(suiteC1(S), T);
    var bon = f && f.part === s.part;
    if (bon && S.boss > 0) {
      S.boss = Math.max(0, S.boss - 1); S.stats.justes++; evt(S, 'touche', {part: s.part, quoi: s.quoi, reste: S.boss});
      if (S.boss <= 0 && S.combat === 2) { S.symboleT = S.reel; S.stats.symboleT = T; evt(S, 'symbole'); if (victoire(S)) { S.etat = 'fini'; evt(S, 'victoire'); } }   // les trois autres déjà tapés : c'est gagné
    } else {
      S.stats.rebonds++; evt(S, 'rebond', {part: s.part, quoi: s.quoi});
      if (vivant(S)) neufs.push({quoi: s.quoi, part: s.part, t: 0, retour: true});
    }
    return false;
  });
  if (neufs.length) S.tirs = S.tirs.concat(neufs);
  // les éclairs : en permanence, de sa main jusqu'au héros, impossibles à éviter (le bouclier les arrête)
  var C1 = REG.combat1, puissance = S.combat === 1 && T >= C1.tenir, tempete = puissance && T >= C1.tenir + C1.puissance;
  if (T >= S.prochainEclair && (enPreparation(S, T) || (puissance && !tempete))) S.prochainEclair = T + 0.25;   // (R, 7 déc.) il prépare une grosse attaque (ou sa « réelle puissance ») : pas d'éclairs, on souffle
  if (T >= S.prochainEclair) {
    S.prochainEclair = T + (tempete ? C1.eclairTempete : REG.eclair.tous);
    if (vivant(S)) {
      var deg = S.combat === 1 ? S.reg.eclairs1 : S.reg.eclairs2;
      S.eclairs.push({t: S.reel, main: S.rnd() < 0.5 ? -1 : 1, vers: 'moi', tp: tempete ? 1 : 0});
      if (deg > 0 && !tempete) blesser(S, deg, 'eclair');   // (la tempête : la vie fond d'un coup continu, plus bas — pas de « −10 » à chaque éclair)
    }
    // et sur les amis, pour l'image
    var ros = Object.keys(S.amis); S.eclairs.push({t: S.reel + (tempete ? 0.03 : 0.25), main: S.rnd() < 0.5 ? -1 : 1, vers: ros[Math.floor(S.rnd() * ros.length)], tp: tempete ? 1 : 0});
  }
  S.eclairs = S.eclairs.filter(function (e) { return S.reel - e.t < REG.eclair.montre; });
  // le premier combat : 30 s d'éclairs ; « Je vais vous montrer ma réelle puissance ! » ; la tempête d'éclairs, la vie qui fond ; tout le
  // monde projeté au sol ; puis l'œil qui se ferme et le film d'Odette (ecrans.js)
  if (S.combat === 1) {
    if (puissance && !S.vus.puissance) { S.vus.puissance = 1; evt(S, 'puissance'); }
    if (tempete && !S.vus.tempete) { S.vus.tempete = 1; S.pvTempete = Math.max(1, S.h.pv); S.h.lance = null; evt(S, 'tempete'); }
    if (tempete && vivant(S)) { S.h.lance = null; S.h.pv = Math.max(0, S.pvTempete * (1 - (T - C1.tenir - C1.puissance) / C1.tempete)); }   // (sa vie fond, le soin n'y peut rien)
    if (T >= C1.tenir + C1.puissance + C1.tempete) {
      if (vivant(S)) mourir(S, 'tempete');
      for (var r1 in S.amis) S.amis[r1].mort = 99;
      if (!S.vus.finC1) { S.vus.finC1 = 1; S.finC1 = S.reel; }
      if (S.reel - S.finC1 > 1.6) { S.etat = 'film'; S.attente = REG.film; evt(S, 'film'); }
    }
    suivre(S, dt);
    return;
  }
  // le deuxième combat : la suite des coups
  var su = S.su;
  su.faibles.forEach(function (f) {
    if (f.t > T || S.vus['f' + f.id]) return; S.vus['f' + f.id] = 1;
    S.faible = f;                                                      // (R) pas de signe : on le comprend quand l'attaque rebondit
  });
  su.infos.forEach(function (x) {
    if (x.tA > T || S.vus['i' + x.ref + x.quoi]) return; S.vus['i' + x.ref + x.quoi] = 1;
    if (x.donneur !== S.moi || !vivant(S)) return;
    evt(S, 'info', {x: x});
    if (x.quoi === 'zone') S.villageois.court = {lieu: x.val, fin: su.zones.filter(function (z) { return z.id === x.ref; })[0].tI + 0.6};
  });
  su.zones.forEach(function (z) {
    if (z.tI > T || S.vus['zi' + z.id]) return; S.vus['zi' + z.id] = 1;
    S.stats.zones++;
    var ok = !vivant(S) || protege(S) || aLAbri(h.x, h.y, z.lieu);
    evt(S, 'zone', {lieu: z.lieu, ok: ok, id: z.id});
    if (!ok) { S.stats.zonesRatees++; mourir(S, 'zone'); }           // (R) rater une zone, c'est tomber d'un coup
    if (S.seul) for (var ro in S.amis) robotZone(S, S.amis[ro], z);
  });
  su.megas.forEach(function (mg) {
    if (mg.tI > T || S.vus['mi' + mg.id]) return; S.vus['mi' + mg.id] = 1;
    if (mg.cible === S.moi) {
      S.stats.megas++;
      var ok2 = !vivant(S) || protege(S) || sousBouclier(S);   // (v20) le bouclier : seulement contre la boule
      evt(S, 'mega', {moi: true, ok: ok2});
      if (!ok2) { S.stats.megasRatees++; mourir(S, 'mega'); }        // (C) sans bouclier, on tombe
    } else {
      evt(S, 'mega', {moi: false, cible: mg.cible, vuIci: mg.donneur === S.moi && vivant(S)});   // le rayon ne se voit que chez celui qui a prévenu
      if (S.seul) robotMega(S, S.amis[mg.cible], mg);
    }
  });
  cristaux(S, T);
  if (S.seul) { robotsCrient(S); robotsJouent(S, dt); }
  S.cris = S.cris.filter(function (c) { return S.T < c.fin; });
  choisirBulle(S);
  // les robots qui ont fini crient leur symbole (et le redisent de temps en temps tant que je ne l'ai pas tapé)
  if (S.seul) for (var r2 in S.amis) {
    var a = S.amis[r2];
    if (a.boss <= 0 && a.mort <= 0 && !S.code[r2] && S.T - a.symboleCrie > 12) { a.symboleCrie = S.T; S.cris.push({de: r2, sym: a.symbole, t: S.T + 0.5, fin: S.T + 5}); }
  }
  // les relais que je n'ai pas faits à temps (pour les mesures)
  suivre(S, dt);
}
/* les coéquipiers et le villageois suivent mon héros, chacun avec son temps de réaction (R) */
var PLACES = [[-1.0, 0.1], [1.0, 0.1], [0.55, -0.9]];   // (7 déc.) plus serrés : les héros sont plus petits   // (7 déc.) en mètres   // (C) à côté et derrière moi, pour ne jamais cacher mon héros
// (v20, R 8 déc. 13 h 57 : « quand il y a quelqu'un qui est dans le cristal, que les autres personnages […] sur l'écran du gars qui est dans le cristal
// […] ils s'éloignent de la zone automatiquement, ils fassent comme si c'était les joueurs qui sont en train d'essayer de courir ») : chez le prisonnier,
// un peu après que le rond s'allume (le temps qu'il crie), chaque ami court vers l'abri le plus proche qui soit à plus de 8,5 m de là où le corbeau va se poser
var REFUGES = [[6.6, 6.4], [20.4, 6.4], [9, 6.4], [15.5, 6.4], [19.2, 16], [10.4, 16], [8.2, 15.8], [20, 9.5], [12, 15.5], [16, 15.8], [8, 13], [6.6, 9]];   // (v23) le fond fermé, le potager ouvert
function refuge(a, p, i) {
  var best = null, bd = 1e9, loin = null, ld = -1;
  REFUGES.forEach(function (r) {
    var de = Math.hypot(r[0] - p.x, r[1] - p.y), d = Math.hypot(r[0] - a.x, r[1] - a.y);
    if (de > ld) { ld = de; loin = r; }
    if (de >= 8.5 && d < bd) { bd = d; best = r; }
  });
  best = best || loin; var pl = PLACES[i % PLACES.length];
  return {x: best[0] + pl[0] * 0.7, y: best[1] + pl[1] * 0.7, p: p.id};
}
function suivre(S, dt) {
  var h = S.h, i = 0, pris = enPrison(S), pq = pris ? piqueVu(S.cristal, S.T) : null;
  if (!pris) for (var r0 in S.amis) S.amis[r0].fuite = null;
  for (var ro in S.amis) {
    var a = S.amis[ro], ia = i, pl = PLACES[i++];
    if (S.cristal && S.cristal.prisonnier === ro && S.T < S.cristal.casse) { var KC = REG.cristal.centre; a.x = KC.x; a.y = KC.y; a.hist = []; continue; }   // (v9) enfermé dans le cristal
    if (pris) {   // (v20) je suis dans le cristal : ils fuient le rond, comme des joueurs
      if (pq && S.T >= pq.tA + 0.9 + 0.35 * ia && (!a.fuite || a.fuite.p !== pq.id)) a.fuite = refuge(a, pq, ia);
      if (a.fuite) { var fx = a.fuite.x - a.x, fy = a.fuite.y - a.y, fd = Math.hypot(fx, fy), fv = REG.heros.vit * dt; if (fd > 0.05) { var fk = Math.min(1, fv / fd); a.x += fx * fk; a.y += fy * fk; } pousser(a, REG.heros.r); }
      a.hist = []; continue;
    }
    a.hist.push([S.reel, h.x, h.y]); while (a.hist.length > 2 && S.reel - a.hist[1][0] > a.delai) a.hist.shift();
    var cible = a.hist[0], tx = cible[1] + pl[0], ty = cible[2] + pl[1];
    var dx = tx - a.x, dy = ty - a.y, d = Math.hypot(dx, dy), v = REG.heros.vit * 1.05 * dt;
    if (d > 0.05) { var k = Math.min(1, v / d); a.x += dx * k; a.y += dy * k; }
    pousser(a, REG.heros.r);
    if (S.rnd() < dt / 4) a.delai = ro === 'pisteur' ? 0.1 + 0.1 * S.rnd() : 0.28 + 0.35 * S.rnd();   // (v16) plus de Math.random
  }
  var vg = S.villageois, cx, cy;
  if (vg.court && S.T < vg.court.fin && vivant(S)) { var l = REG.lieux[vg.court.lieu], ax = 12 - l.x, ay = 11 - l.y, an = Math.hypot(ax, ay) || 1, rr = (l.r || 0.4) + 0.55; cx = l.x + ax / an * rr; cy = l.y + ay / an * rr; }
  else { vg.court = null; cx = h.x - 0.7; cy = h.y + 0.85; }
  var ddx = cx - vg.x, ddy = cy - vg.y, dd = Math.hypot(ddx, ddy), vv = (vg.court ? 5.0 : 3.8) * dt;
  if (dd > 0.05) { var kk = Math.min(1, vv / dd); vg.x += ddx * kk; vg.y += ddy * kk; }
  pousser(vg, 0.3);
}
/* au premier combat, la faiblesse change aussi (on ne le sait pas) : une suite à part, partagée elle aussi */
function suiteC1(S) {
  if (S._c1) return S._c1;
  var r = rngDe('c1|' + S.partie), f = [], id = 0, t = 0;
  while (t < 80) { f.push({id: ++id, t: t, part: entier(r, 6)}); t += entre(r, 15, 20); }
  S._c1 = {faibles: f};
  return S._c1;
}
function demarrerC2(S) { if (S.etat === 'go') { allerC2(S, 0); return true; } return false; }

G.P3 = {PARTIE_FIXE: PARTIE_FIXE, REG: REG, DEFAUT: DEFAUT, ROLES: ROLES, PARTIES: PARTIES, MOTS: MOTS, SYMS: SYMS,
  hash: hash, rngDe: rngDe, suite: suite, faibleA: faibleA, symboles: symboles, ecart: ecart,
  nouvelle: nouvelle, pas: pas, lancer: lancer, sauter: sauter, bouclier: bouclier, viser: viser, taper: taper, victoire: victoire,
  reprendre: reprendre, mourir: mourir, rechargeBouclier: rechargeBouclier, sousBouclier: sousBouclier, revivre: revivre, peutRevivre: peutRevivre, recommencer: recommencer, pointDeReprise: pointDeReprise, mesInfos: mesInfos, choisirBulle: choisirBulle, candidatsBulle: candidatsBulle, relayer: relayer, relayerZone: relayerZone, aRelayer: aRelayer, relayerPart: relayerPart, partMontree: partMontree,
  QUARTS: QUARTS, degatsCorbeau: degatsCorbeau, largeur: largeur, plusSur: plusSur, auCentre: auCentre, troisFois: troisFois, bouleSurMoi: bouleSurMoi, quartDe: quartDe, horsQuart: horsQuart, dansRond: dansRond, dansPique: dansPique, cristalA: cristalA, fenetreCristal: fenetreCristal, piqueVu: piqueVu, enPrison: enPrison, crierCorbeau: crierCorbeau,
  allerC2: allerC2, SOL: SOL, dansSol: dansSol, enPreparation: enPreparation, PREPA: PREPA, demarrerC2: demarrerC2, dernier: dernier, vivant: vivant, protege: protege, aLAbri: aLAbri, libreEn: libreEn};
if (typeof module !== 'undefined') module.exports = G.P3;
})(typeof window !== 'undefined' ? window : globalThis);
