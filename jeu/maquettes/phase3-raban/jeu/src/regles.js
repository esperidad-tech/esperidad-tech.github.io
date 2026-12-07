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
   à partir du numéro de partie (aucun Math.random dans la suite), et ne simule que SON héros.
   En mode seul, la tablette simule aussi trois robots (les amis), pour essayer sans quatre tablettes.
   ========================================================== */
(function (G) {
'use strict';

var ROLES = ['pisteur', 'alchimiste', 'barde', 'sage'];
var REG = {
  salle: {L: 24, P: 16.6},                     // (C, v3) plus large que profonde, pour remplir l'écran d'un téléphone couché ; Grosbec au fond (y = 0)
  grosbec: {x: 12, y: 7.5, r: 1.5},            // (C, 7 déc.) Raban, au-dessus du cristal éclaté ; on ne passe pas dessous            // (C) son pied ; on ne marche pas dessus
  heros: {pv: 100, r: 0.22, vit: 3.2, x: 12, y: 12.2},   // (7 déc. 14 h 14) les héros deux fois plus petits dans la salle ; (C) 3,2 m/s   // (C, 7 déc.) 4 m/s : la salle est plus grande que celle de la v4   // (R) la course de la phase 2 : 3,6 pas par seconde
  sort: {lance: 3, vol: 0.5, retour: 0.55, rebond: 15},   // (R, v4) une seule attaque, lente (3 s sur place) ; sur la mauvaise partie, elle revient sur moi : 15
  soin: {lance: 2, rend: 50},                 // (R) le soin de la phase 2
  saut: {L: 3, dur: 0.32, recharge: 1.5},     // (R) le saut de la phase 2
  bouclier: {dure: 5},                        // (R) 3 s ; la recharge est dans les réglages (10 s de base) — (v7) 5 s : la boule est criée 2 s plus tôt, le bouclier levé au cri doit encore tenir à l'impact
  bouge: 0.25,                                // (C) au-delà de ce petit coup de pouce, on bouge (et le sort est coupé)
  mort: {attente: 15, intouchable: 3},        // (R, 7 déc. 14 h 14) on revient tout seul après 15 s (avant : 10) ; (C) 3 s intouchable        // (R) on revient tout seul après 10 s ; (C) 3 s intouchable
  eclair: {tous: 2, montre: 0.55, tambour: 0.45},   // (R) des éclairs en permanence ; (C) un toutes les 2 s, 0,45 s pendant le tambour
  combat1: {tenir: 60, tambour: 10},          // (R) une minute, puis 10 s de tambour, et tout le monde tombe
  film: 8,                                    // (C) le film d'Odette, avant le bouton jaune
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
  coups: {court: 22, normal: 45, long: 65}    // (C, v4) la vie de Grosbec, en attaques justes (environ 6 min pour « normal », d'après les robots)
};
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
  jambeG: 'Jambe gauche !', jambeD: 'Jambe droite !', lanterne: 'La lanterne !', statue: 'La statue !', fontaine: 'La fontaine !', mega: 'Bouclier, vite !'};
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
function suite(partie) {
  if (CACHE[partie]) return CACHE[partie];
  var r = rngDe('phase3-v4|' + partie), FIN = 20 * 60, id = 0;
  var faibles = [], zones = [], megas = [], infos = [], cris = {pisteur: 0, alchimiste: 0, barde: 0, sage: 0};
  // (R, v4) la faiblesse : UNE partie de Grosbec, la même pour toute l'équipe ; elle change toutes les 15 à 20 s (22 à 27 au début)
  (function () {
    var t = 2, av = null;
    while (t < FIN) {
      var p;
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
  var t = REG.montee.ajoutZones, avant = null, der = [];
  while (t < FIN) {
    var sorte = t < REG.montee.ajoutMega ? 'zone' : (der.length >= 2 && der[0] === der[1] ? (der[0] === 'zone' ? 'mega' : 'zone') : (r() < 0.5 ? 'zone' : 'mega'));
    var fin;
    if (sorte === 'zone') { var tIz = t + REG.zone.annonce; zones.push({k: 'zone', id: ++id, tA: arr(t), tI: arr(tIz), lieu: entier(r, 3)}); fin = tIz + PREPA.zone[1]; }
    else {
      var tIm = t + REG.mega.prepa, cand = ROLES.filter(function (x) { return x !== avant; }), c = cand[entier(r, cand.length)];
      megas.push({k: 'mega', id: ++id, tA: arr(tIm - REG.mega.annonce), tI: arr(tIm), cible: c, tP: arr(t)}); avant = c; fin = tIm + PREPA.mega[1];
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
  var S = {partie: partie, faibles: faibles, zones: zones, megas: megas, infos: infos, cris: cris};
  CACHE[partie] = S;
  return S;
}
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
    partie: reg.mode === 'seul' ? (graine || 1) : reg.partie,
    rnd: rngDe('local|' + (graine || 1) + '|' + Date.now()),   // le hasard local (les éclairs, les robots) : pas besoin d'être partagé
    combat: 1, etat: 'combat', T: 0, reel: 0, attente: 0,
    h: {x: H.x, y: H.y, pv: H.pv, dx: 0, dy: -1, lance: null, saut: null, sautT: 0, mort: 0, intouchable: 0, coupe: 0,
        bouclierFin: -1, bouclierPret: 0, bouge: false},
    cible: 1,                                    // la partie visée : le torse au départ
    boss: 0, bossMax: 0, faible: null,
    vus: {}, tirs: [], prochainEclair: 1.5, eclairs: [],
    code: {}, symboles: null, symboleT: -1,
    amis: {}, cris: [], relais: {},              // mode seul : les robots, leurs cris pour moi, ce que j'ai crié
    villageois: {x: H.x - 1.0, y: H.y + 1.2, court: null}, bulle: null, dit: {},
    stats: {morts: 0, sorts: 0, justes: 0, rebonds: 0, soins: 0, zones: 0, zonesRatees: 0, megas: 0, megasRatees: 0, reprises: 0, relaisFaits: 0, relaisRates: 0, symboleT: null},
    evts: []
  };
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
function protege(S) { return S.h.bouclierFin > S.T || S.h.intouchable > 0; }

/* le deuxième combat (après le film d'Odette, ou tout de suite pour les essais) */
function allerC2(S, T0) {
  var H = REG.heros, h = S.h;
  S.combat = 2; S.etat = 'combat'; S.T = T0 || 0; S.attente = REG.lancement;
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
  S.faible = faibleA(su, S.T);
}

/* ---------- le héros prend des coups ---------- */
function blesser(S, n, source) {
  var h = S.h;
  if (!vivant(S) || protege(S) || S.etat !== 'combat') return false;
  h.pv -= n; h.coupe = 0.35;
  evt(S, 'aie', {n: n, source: source});
  if (h.pv <= 0) mourir(S, source);
  return true;
}
function mourir(S, source) {
  var h = S.h;
  if (h.mort > 0) return;
  h.pv = 0; h.mort = REG.mort.attente; h.lance = null; h.saut = null; S.bulle = null;
  S.stats.morts++;
  evt(S, 'mort', {source: source, x: h.x, y: h.y});
}

/* ---------- les obstacles ---------- */
// (7 déc.) le sol marchable de la salle explosée : le temple (murs soufflés) et la place devant, jusqu'à la fontaine (outils/camera.py)
var SOL = [[6.3, 1.2], [17.8, 1.2], [19.16, 1.94], [20.21, 4.75], [21.6, 6.6], [21.5, 8.84], [20.59, 9.8], [19.6, 11.6], [20.6, 13.2],
  [19.6, 16.35], [10.04, 16.35], [9.75, 14.0], [7.86, 13.39], [7.0, 13.0], [6.23, 10.24], [5.9, 5.71], [5.85, 1.94]];
var OBJETS = [{x: 9.2, y: 15.3, r: 0.9}];   // (C) le coin du potager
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
function ronds(r) {
  var B = REG.grosbec;
  return [{x: B.x, y: B.y, m: B.r + r}].concat(REG.lieux.map(function (l) { return {x: l.x, y: l.y, m: (l.r || REG.lieuR) + r}; }), OBJETS.map(function (o) { return {x: o.x, y: o.y, m: o.r + r}; }));
}
// (R, 7 déc. 14 h 14) « le temps qu'il fasse sa préparation de l'attaque, il arrête de faire les éclairs […] dès qu'il a fini, bam, il reprend »
var PREPA = {zone: [REG.zone.annonce, 1.2], mega: [REG.mega.prepa, 0.8]};   // (R, 7 déc. 15 h 10) pas d'éclairs pendant qu'il prépare un gros sort (secondes avant / après l'impact)
function enPreparation(S, T) {
  if (S.combat !== 2) return false;
  var su = S.su, i;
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
  if (S.etat !== 'combat' || S.attente > 0 || !vivant(S) || h.lance || h.saut) return false;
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
  if (S.etat !== 'combat' || S.attente > 0 || !vivant(S) || h.saut || h.sautT > 0) return false;
  var n = Math.hypot(mx || 0, my || 0), dx = n > 0.2 ? mx / n : h.dx, dy = n > 0.2 ? my / n : h.dy;
  h.saut = {t: 0, dx: dx, dy: dy}; h.sautT = REG.saut.recharge;
  if (h.lance) { h.lance = null; evt(S, 'sortCoupe', {par: 'saut'}); }
  evt(S, 'saut');
  return true;
}
function bouclier(S) {
  var h = S.h;
  if (S.etat !== 'combat' || S.combat !== 2 || !vivant(S) || S.T < h.bouclierPret) return false;
  h.bouclierFin = S.T + REG.bouclier.dure; h.bouclierPret = S.T + S.reg.recharge;   // (R) 3 s, puis la recharge (10 s) — (v7) 5 s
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

/* ---------- « On reprend » : le dernier point de reprise (toutes les 30 s), sans rien afficher ---------- */
function pointDeReprise(T) { return Math.floor(T / REG.reprise) * REG.reprise; }
function reprendre(S) {
  if (S.combat !== 2) return false;
  var h = S.h, H = REG.heros;
  S.T = pointDeReprise(S.T); S.attente = REG.lancement;
  h.pv = H.pv; h.mort = 0; h.intouchable = 0; h.lance = null; h.saut = null; h.bouclierFin = -1; h.bouclierPret = 0;   // (R) chacun garde la vie de Grosbec
  S.vus = {}; marquerPasse(S); S.prochainEclair = S.T + 1.5; S.tirs = []; S.cris = []; S.bulle = null;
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
function prioBulle(c) { var q = c.x ? c.x.quoi : 'sym'; return q === 'zone' ? 0 : q === 'mega' ? 1 : c.type === 'villageois' ? 2 : q === 'sym' ? 4 : 3; }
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
  if (a.bouclierFin > z.tI) return;                                  // déjà sous le bouclier
  var su = a.sait[z.id + 'zone'], course = 1.4 + 0.8 * S.rnd();
  if (su !== undefined && su <= z.tI - course) return;               // il a su à temps : il court à l'abri
  if (z.tI >= a.bouclierPret && S.rnd() < 0.8) { a.bouclierFin = z.tI + 1; a.bouclierPret = z.tI + S.reg.recharge; return; }   // le joker
  if (S.rnd() < 1 / 3) return;                                       // au bon endroit par chance
  robotMeurt(S, a, 'zone');
}
function robotMega(S, a, m) {
  if (a.mort > 0) return;
  if (a.bouclierFin > m.tI) return;
  var su = a.sait[m.id + 'mega'];
  if (su !== undefined && su <= m.tI - 0.25 && su >= a.bouclierPret) { a.bouclierFin = su + REG.bouclier.dure; a.bouclierPret = su + S.reg.recharge; return; }
  robotMeurt(S, a, 'mega');
}
function robotMeurt(S, a, source) { a.mort = REG.mort.attente; evt(S, 'robotMort', {ami: a.role, source: source}); }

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
  if (h.mort > 0) { h.mort -= dt; if (h.mort <= 0) { h.mort = 0; h.pv = REG.heros.pv; h.intouchable = REG.mort.intouchable; evt(S, 'releve'); } }
  if (h.intouchable > 0) h.intouchable = Math.max(0, h.intouchable - dt);
  if (h.sautT > 0) h.sautT = Math.max(0, h.sautT - dt);
  // se déplacer
  var mx = entree ? entree.mx || 0 : 0, my = entree ? entree.my || 0 : 0, m = Math.hypot(mx, my);
  h.bouge = vivant(S) && m > REG.bouge;
  if (vivant(S)) {
    if (h.saut) {
      var v = REG.saut.L / REG.saut.dur;
      h.x += h.saut.dx * v * dt; h.y += h.saut.dy * v * dt; h.saut.t += dt;
      if (h.saut.t >= REG.saut.dur) h.saut = null;
    } else if (h.bouge) {
      var k = Math.min(1, m);
      h.x += mx / m * k * REG.heros.vit * dt; h.y += my / m * k * REG.heros.vit * dt; h.dx = mx / m; h.dy = my / m;
      if (h.lance) { h.lance = null; evt(S, 'sortCoupe', {par: 'bouge'}); }   // (R) seul le fait de bouger coupe un sort ou un soin
    }
    pousser(h, REG.heros.r);
  }
  // lancer
  if (h.lance && vivant(S)) {
    h.lance.t += dt;
    if (h.lance.t >= h.lance.dur) {
      var q = h.lance.quoi; h.lance = null;
      if (q === 'soin') { h.pv = Math.min(REG.heros.pv, h.pv + REG.soin.rend); S.stats.soins++; evt(S, 'soigne'); }
      else { S.tirs.push({quoi: q, x: h.x, y: h.y, t: 0, part: S.cible}); S.stats.sorts++; evt(S, 'part', {quoi: q, cible: S.cible}); }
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
  var tambour = S.combat === 1 && T >= REG.combat1.tenir;
  if (T >= S.prochainEclair && enPreparation(S, T)) S.prochainEclair = T + 0.25;   // (R, 7 déc.) il prépare une grosse attaque : pas d'éclairs, on souffle
  if (T >= S.prochainEclair) {
    S.prochainEclair = T + (tambour ? REG.eclair.tambour : REG.eclair.tous);
    if (vivant(S)) {
      var deg = S.combat === 1 ? S.reg.eclairs1 : S.reg.eclairs2;
      S.eclairs.push({t: S.reel, main: S.rnd() < 0.5 ? -1 : 1, vers: 'moi'});
      if (deg > 0) blesser(S, tambour ? Math.max(deg, 25) : deg, 'eclair');
    }
    // et sur les amis, pour l'image
    var ros = Object.keys(S.amis); S.eclairs.push({t: S.reel + 0.25, main: S.rnd() < 0.5 ? -1 : 1, vers: ros[Math.floor(S.rnd() * ros.length)]});
  }
  S.eclairs = S.eclairs.filter(function (e) { return S.reel - e.t < REG.eclair.montre; });
  // le premier combat : au bout d'une minute il tambourine, et en 10 s tout le monde tombe ; puis le film d'Odette
  if (S.combat === 1) {
    if (tambour && !S.vus.tambour) { S.vus.tambour = 1; evt(S, 'tambour'); }
    if (T >= REG.combat1.tenir + REG.combat1.tambour) {
      if (vivant(S)) mourir(S, 'tambour');
      for (var r1 in S.amis) S.amis[r1].mort = 99;
      if (!S.vus.finC1) { S.vus.finC1 = 1; S.finC1 = S.reel; }
      if (S.reel - S.finC1 > 1.5) { S.etat = 'film'; S.attente = REG.film; evt(S, 'film'); }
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
      var ok2 = !vivant(S) || protege(S);
      evt(S, 'mega', {moi: true, ok: ok2});
      if (!ok2) { S.stats.megasRatees++; mourir(S, 'mega'); }        // (C) sans bouclier, on tombe
    } else {
      evt(S, 'mega', {moi: false, cible: mg.cible, vuIci: mg.donneur === S.moi && vivant(S)});   // le rayon ne se voit que chez celui qui a prévenu
      if (S.seul) robotMega(S, S.amis[mg.cible], mg);
    }
  });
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
function suivre(S, dt) {
  var h = S.h, i = 0;
  for (var ro in S.amis) {
    var a = S.amis[ro], pl = PLACES[i++];
    a.hist.push([S.reel, h.x, h.y]); while (a.hist.length > 2 && S.reel - a.hist[1][0] > a.delai) a.hist.shift();
    var cible = a.hist[0], tx = cible[1] + pl[0], ty = cible[2] + pl[1];
    var dx = tx - a.x, dy = ty - a.y, d = Math.hypot(dx, dy), v = REG.heros.vit * 1.05 * dt;
    if (d > 0.05) { var k = Math.min(1, v / d); a.x += dx * k; a.y += dy * k; }
    pousser(a, REG.heros.r);
    if (Math.random() < dt / 4) a.delai = ro === 'pisteur' ? 0.1 + 0.1 * Math.random() : 0.28 + 0.35 * Math.random();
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

G.P3 = {REG: REG, DEFAUT: DEFAUT, ROLES: ROLES, PARTIES: PARTIES, MOTS: MOTS, SYMS: SYMS,
  hash: hash, rngDe: rngDe, suite: suite, faibleA: faibleA, symboles: symboles, ecart: ecart,
  nouvelle: nouvelle, pas: pas, lancer: lancer, sauter: sauter, bouclier: bouclier, viser: viser, taper: taper, victoire: victoire,
  reprendre: reprendre, pointDeReprise: pointDeReprise, mesInfos: mesInfos, choisirBulle: choisirBulle, candidatsBulle: candidatsBulle, relayer: relayer, relayerZone: relayerZone, aRelayer: aRelayer, relayerPart: relayerPart, partMontree: partMontree,
  allerC2: allerC2, SOL: SOL, dansSol: dansSol, enPreparation: enPreparation, PREPA: PREPA, demarrerC2: demarrerC2, dernier: dernier, vivant: vivant, protege: protege, aLAbri: aLAbri, libreEn: libreEn};
if (typeof module !== 'undefined') module.exports = G.P3;
})(typeof window !== 'undefined' ? window : globalThis);
