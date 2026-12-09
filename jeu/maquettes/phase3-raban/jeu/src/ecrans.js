/* Les écrans de la version 4 : le départ (seul ou à quatre), le combat sur tout l'écran, le pouce gauche (courir, le bouclier au-dessus),
   le pouce droit (l'attaque de mon héros, le soin, le saut), le groupe en haut à gauche, le code, « On reprend », le film d'Odette, la fin, les sons, la boucle. */
(function () {
'use strict';
var P3 = window.P3, REG = P3.REG, Dessin = window.Dessin;
var VERSION = 'contre Raban, version 23 : le fond fermé, le potager ouvert, le corbeau qui vise l’endroit le plus sûr (8 décembre)';
var $ = function (id) { return document.getElementById(id); };
var cv = $('c'), ctx = cv.getContext('2d');
var S = null, pause = false, finMontree = false, fige = false, enJeu = false;
var W = 0, H = 0, DPR = 1, vue = {T: 40, ox: 0, oy: 0}, dctx = {infos: [], boites: []};

/* ---------- les réglages, gardés d'une partie à l'autre ---------- */
var reglages = {};
for (var k in P3.DEFAUT) reglages[k] = P3.DEFAUT[k];
try { var mem = JSON.parse(localStorage.getItem('phase3-v2') || '{}'); for (k in mem) if (k in reglages) reglages[k] = mem[k]; } catch (e) {}
var numero = String(reglages.partie || '');
function garder() { try { localStorage.setItem('phase3-v2', JSON.stringify(reglages)); } catch (e) {} }

/* ---------- l'horloge : les quatre tablettes partent ensemble (le bouton jaune) et suivent l'heure, pas les images ---------- */
var horloge = {zero: 0, reel0: 0, pauseT: 0};
function caler() { horloge.zero = performance.now(); horloge.reel0 = S ? S.reel : 0; }

/* ---------- la mise en page (v3, v4) : la salle sur tout l'écran ; à gauche, courir et le bouclier ; à droite, l'attaque, le soin, le saut ---------- */
var BOUTONS = ['bBouclier', 'bAttaque', 'bSoin', 'bSaut'];
var sonde = document.createElement('div');   // les bords de l'iPhone (l'encoche, les coins ronds) : env(safe-area-inset-*)
sonde.style.cssText = 'position:fixed;left:0;top:0;visibility:hidden;pointer-events:none;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)';
document.body.appendChild(sonde);
function marges() { var cs = getComputedStyle(sonde); return {h: parseFloat(cs.paddingTop) || 0, d: parseFloat(cs.paddingRight) || 0, b: parseFloat(cs.paddingBottom) || 0, g: parseFloat(cs.paddingLeft) || 0}; }
function place(id, x, y, d) { var el = $(id); el.style.width = el.style.height = d + 'px'; el.style.left = (x - d / 2) + 'px'; el.style.top = (y - d / 2) + 'px'; el.style.fontSize = (d * 0.36) + 'px'; }
var QUAL = 2, qualT = 0;   // (v4) la qualité baisse toute seule si l'appareil n'arrive pas à suivre (2 : belle ; 1 ; 0 : vieille tablette)
function taille() {
  var rc = cv.getBoundingClientRect(); W = Math.round(rc.width) || innerWidth; H = Math.round(rc.height) || innerHeight;
  // (v6, R 7 déc. 19 h 46 : « sur l'ordinateur, c'est pas fluide, alors que sur l'iPhone, c'était fluide ») : un grand écran d'ordinateur
  // en haute définition faisait dessiner 4 fois plus de points qu'un iPhone (5 millions au lieu de 1,3) ; on plafonne le nombre de points
  // dessinés (un iPhone n'est pas touché : il reste sous le plafond)
  var BUDGET = [1.0e6, 1.6e6, 2.3e6][QUAL];
  DPR = Math.min([1, 1.5, 2][QUAL], window.devicePixelRatio || 1, Math.max(QUAL ? 1 : 0.75, Math.sqrt(BUDGET / Math.max(1, W * H))));
  cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR);
  if (window.Monde) Monde.placer(W, H, DPR, marges().h);
  var L = REG.salle, K = Dessin.K, sa = marges();
  // la salle aussi grande que l'écran le permet : le sol touche le bas, Grosbec touche presque le haut ; le mur et le sol continuent sur les côtés
  var u = Math.min(H, 0.5 * W, 450);   // la taille des pouces : la hauteur d'un téléphone couché (un pouce reste un pouce : plafonnée sur tablette)
  var T = Math.min(H / (Dessin.DESSUS + L.P * K), (W - 2 * u * 0.12) / L.L);   // sur une tablette, on garde un bord de chaque côté pour les pouces
  vue.T = T; vue.ox = (W - L.L * T) / 2; vue.oy = H - L.P * T * K;
  // (v4) à droite : la grosse attaque près du coin ; le soin à sa gauche, le saut au-dessus
  var A = u * 0.29, p = u * 0.2, px = W - sa.d - u * 0.04 - A / 2, py = H - sa.b - u * 0.05 - A / 2, R1 = A / 2 + p / 2 + u * 0.035;
  place('bAttaque', px, py, A);
  [['bSoin', 140], ['bSaut', 88]].forEach(function (b) { var a = b[1] * Math.PI / 180; place(b[0], px + Math.cos(a) * R1, py - Math.sin(a) * R1, p); });
  // à gauche : le pouce qui court (en bas), le bouclier juste au-dessus
  joy.R = Math.max(40, Math.min(80, u * 0.13));
  joy.rx = sa.g + u * 0.06 + joy.R * 1.1; joy.ry = H - sa.b - u * 0.1 - joy.R;
  var g = u * 0.24; place('bBouclier', Math.max(sa.g + u * 0.04 + g / 2, joy.rx), joy.ry - joy.R - u * 0.05 - g / 2, g);
  if (window.GB) GB.construire(vue.T, DPR, QUAL);
  if (window.Eff) Eff.qualite(QUAL);
  dctx.evite = BOUTONS.map(function (id) { var el = $(id), d = parseFloat(el.style.width); return {x: parseFloat(el.style.left) + d / 2, y: parseFloat(el.style.top) + d / 2, r: d / 2}; });   // la bulle ne passe pas dessous
}
addEventListener('resize', taille);
addEventListener('orientationchange', function () { setTimeout(taille, 250); setTimeout(taille, 800); });
if (window.visualViewport) visualViewport.addEventListener('resize', function () { setTimeout(taille, 60); });

/* ---------- les sons (v8, R 7 déc. 23 h 31 : « des sons dignes d'Hollywood… toute la durée du sort… des fondus comme il faut ») ----------
   Montés à part (sons/fabriquer.py : des prises professionnelles superposées et recalées sur les temps du jeu) ; ici on les joue au bon
   moment : les grosses zones et la boule suivent l'horloge du combat (on peut les prendre en route, avec un fondu), le reste suit les
   événements. Tout passe par des fondus ; la voix de Raban (R, 23 h 42) baisse un peu le reste pendant qu'il parle. */
var AC = null, SONS = {}, BUS = {};
var NOMS_SONS = ['zone-lanterne', 'zone-statue', 'zone-fontaine', 'boule', 'explosion', 'bouclier-impact', 'eclair-1', 'eclair-2', 'eclair-3', 'eclair-4',
  'sort', 'touche-1', 'touche-2', 'touche-3', 'rebond-1', 'rebond-2', 'aie', 'soin', 'bouclier', 'mort', 'releve', 'zone-touche', 'victoire', 'ambiance',
  'corbeau-pose', 'cristal-prise', 'cristal-casse',
  'sort-pisteur', 'sort-barde', 'sort-sage', 'sort-alchimiste', 'soin-pisteur', 'soin-barde', 'soin-sage', 'soin-alchimiste',   // (9 déc., 19 h 53) le sort et le soin de chaque héros (sons/sorts_roles.py)
  'pas-1', 'pas-2', 'pas-3', 'pas-4', 'pasp-1', 'pasp-2', 'pasp-3', 'pasp-4'];   // (9 déc.) quatre vrais pas (les mêmes que dans la phase 2 : Kenney, CC0) ; pasp : ceux du Pisteur (combat-pisteur-3d/sons)   // (v12) le corbeau géant qui se pose, le cristal qui se referme, le cristal qui éclate (sons/corbeau_cristal.py)
var VOIX = {zone: ['v-zone-1', 'v-zone-2', 'v-zone-3', 'v-zone-4'], boule: ['v-boule-1', 'v-boule-2', 'v-boule-3'], touche: ['v-touche-1', 'v-touche-2', 'v-touche-3', 'v-touche-4'],
  rebond: ['v-rebond'], rire: ['v-rire'], corbeau: ['v-corbeau'], defaite: ['v-defaite'],
  quoi: ['v-quoi'], fragiles: ['v-fragiles'], puissance: ['v-puissance'],   // (R, 8 déc. 19 h 52) le premier combat : sons/voix_c1.py
  aie: ['v-aie-1', 'v-aie-2', 'v-aie-3', 'v-aie-4', 'v-aie-5', 'v-aie-6', 'v-aie-7', 'v-aie-8', 'v-aie-9', 'v-aie-10', 'v-aie-11', 'v-aie-12']};   // (v10) ses cris de douleur, sans paroles (sons/cris.py)
function creerAC() {
  if (AC) return AC;
  try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { AC = null; return null; }
  var comp = AC.createDynamicsCompressor(); comp.threshold.value = -14; comp.knee.value = 10; comp.ratio.value = 3; comp.attack.value = 0.004; comp.release.value = 0.25;
  // (v12, R 8 déc. 9 h 43 : « que les sons, ils deviennent tous sourds » dans le cristal) : un filtre sur tout, grand ouvert d'habitude
  BUS.sourd = AC.createBiquadFilter(); BUS.sourd.type = 'lowpass'; BUS.sourd.frequency.value = 20000; BUS.sourd.Q.value = 0.8;
  BUS.maitre = AC.createGain(); BUS.maitre.connect(BUS.sourd); BUS.sourd.connect(comp); comp.connect(AC.destination);
  [['sorts', 0.9], ['actions', 0.75], ['voix', 1.0], ['ambiance', 0.3]].forEach(function (b) { BUS[b[0]] = AC.createGain(); BUS[b[0]].gain.value = b[1]; BUS[b[0]].connect(BUS.maitre); BUS[b[0]].base = b[1]; });
  var tous = NOMS_SONS.slice(); for (var k in VOIX) tous = tous.concat(VOIX[k]);
  tous.forEach(function (n) {   // tout est décodé d'avance (le contexte peut rester en veille jusqu'au bouton jaune)
    fetch('son-' + n + '.mp3').then(function (r) { if (!r.ok) throw new Error(n); return r.arrayBuffer(); })
      .then(function (b) { return new Promise(function (ok, ko) { AC.decodeAudioData(b, ok, ko); }); }).then(function (buf) { SONS[n] = buf; }).catch(function () {});
  });
  return AC;
}
function audio() { creerAC(); if (AC && AC.state === 'suspended') AC.resume(); return AC; }
creerAC();
function jouer(nom, o) {
  o = o || {};
  if (!AC || !SONS[nom] || (S && S.reg && !S.reg.sons)) return null;
  if (!o.sansJournal) { journalSons.push([S ? +S.T.toFixed(1) : 0, nom, +(o.offset || 0).toFixed(2)]); if (journalSons.length > 200) journalSons.shift(); }
  var b = SONS[nom], t = AC.currentTime + (o.retard || 0), off = Math.max(0, o.offset || 0);
  if (!o.boucle && off >= b.duration - 0.1) return null;
  var src = AC.createBufferSource(); src.buffer = b; if (o.vitesse) src.playbackRate.value = o.vitesse;
  if (o.boucle) { src.loop = true; src.loopStart = 0.05; src.loopEnd = b.duration - 0.05; }
  var g = AC.createGain(), v = o.gain === undefined ? 1 : o.gain;
  if (o.loin) { var f = AC.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 2400; src.connect(f); f.connect(g); } else src.connect(g);
  g.connect(BUS[o.bus || 'actions']);
  var fi = o.fondu !== undefined ? o.fondu : (off > 0.05 ? 0.4 : 0.005);   // pris en route : il arrive en fondu
  g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + fi);
  src.start(t, off % b.duration);
  var h = {nom: nom, fin: false, fin_t: t + (b.duration - off) / (o.vitesse || 1), arreter: function (d) {
    if (h.fin) return; h.fin = true; d = d || 0.3; var n = AC.currentTime;
    try { g.gain.cancelScheduledValues(n); g.gain.setValueAtTime(Math.max(0.0001, g.gain.value), n); g.gain.linearRampToValueAtTime(0.0001, n + d); src.stop(n + d + 0.05); } catch (e) {}
  }};
  src.onended = function () { h.fin = true; };
  return h;
}
/* (Romain, 9 déc., 12 h 57 : « tu mets les bruits de pas […] le bruit des pas du héros, tu le mets au même niveau. Et après, il y a d'autres
   personnages. Là aussi, tu mets le bruit de pas, mais extrêmement faible. ») monde.js appelle P3Pas chaque fois qu'un pied se pose.
   Mon héros : le niveau de la phase 2 (là-bas 1,6 × 0,22 en courant, × 0,7 en marchant, sous un volume général de 0,75 : comme le bus « actions »
   d'ici). Les autres (les trois amis, les villageois) : sept fois moins fort, étouffés, et jamais deux en moins d'un dixième de seconde. */
var pasD = {moi: 0, autres: 0, n: -1}, pasJoues = {moi: 0, autres: 0};
window.P3Pas = function (moi, course, role) {
  if (!AC || AC.state !== 'running' || !S) return;
  var t = AC.currentTime, qui = moi ? 'moi' : 'autres'; if (t - pasD[qui] < (moi ? 0.12 : 0.1)) return; pasD[qui] = t;
  var n; do { n = 1 + Math.floor(Math.random() * 4); } while (n === pasD.n); pasD.n = n;
  var g = (course ? 0.352 : 0.246) * (moi ? 1 : 0.14);
  if (jouer((role === 'pisteur' ? 'pasp-' : 'pas-') + n, {bus: 'actions',   // (le Pisteur a ses pas à lui, plus feutrés)
     gain: g, vitesse: 0.92 + Math.random() * 0.16, loin: !moi, sansJournal: true})) pasJoues[qui]++;
};
var journalSons = []; window.__sons = function () { return {n: Object.keys(SONS).length, voix: Object.keys(SONS).filter(function (k) { return k.indexOf('v-') === 0; }).length, ac: AC && AC.state, cues: Object.keys(cues), journal: journalSons.slice(-60), pas: {moi: pasJoues.moi, autres: pasJoues.autres}}; };   // (pour les essais)
function niveau(bus, x, d) { if (!BUS[bus]) return; var n = AC.currentTime; BUS[bus].gain.cancelScheduledValues(n); BUS[bus].gain.setValueAtTime(BUS[bus].gain.value, n); BUS[bus].gain.linearRampToValueAtTime(x, n + (d || 0.3)); }
// la voix de Raban : jamais deux répliques l'une sur l'autre, jamais la même deux fois de suite ; le reste baisse un peu pendant qu'il parle
var voixEnCours = null, derniereVoix = -99, dernierePhrase = {};
function parler(sorte, force) {
  if (!AC || !S) return;
  var maintenant = AC.currentTime;
  if (voixEnCours && !voixEnCours.fin && maintenant < voixEnCours.fin_t) { if (!force) return; voixEnCours.arreter(0.15); }
  if (criEnCours && !criEnCours.fin) criEnCours.arreter(0.12);   // (une réplique passe avant un cri)
  var l = VOIX[sorte].filter(function (n) { return SONS[n] && n !== dernierePhrase[sorte]; }); if (!l.length) l = VOIX[sorte].filter(function (n) { return SONS[n]; }); if (!l.length) return;
  var n = l[Math.floor(Math.random() * l.length)]; dernierePhrase[sorte] = n;
  voixEnCours = jouer(n, {bus: 'voix', retard: 0.05}); if (!voixEnCours) return;
  derniereVoix = maintenant; var d = SONS[n].duration;
  var parle = Math.max(1, d - 2.2);   // (la fin du fichier, c'est l'écho de la salle : on remonte le reste dès que les mots sont dits)
  ['sorts', 'ambiance', 'actions'].forEach(function (b) { niveau(b, BUS[b].base * 0.5, 0.2); setTimeout(function () { niveau(b, BUS[b].base, 0.8); }, parle * 1000); });
  voixEnCours.fin_t = maintenant + parle;
}
// (v10, R 8 déc. 1 h 13 : « des cris quand il se prend des dégâts… ça rendra le truc plus vivant ») un cri de douleur : jamais pendant une
// réplique, jamais deux de suite trop près (1,4 s), jamais le même deux fois de suite ; un peu plus ou moins grave à chaque fois
var criEnCours = null, dernierCri = -99;
function crier() {
  if (!AC || !S) return; var maintenant = AC.currentTime;
  if ((voixEnCours && !voixEnCours.fin && maintenant < voixEnCours.fin_t) || maintenant - dernierCri < 1.4) return;
  var l = VOIX.aie.filter(function (n) { return SONS[n] && n !== dernierePhrase.aie; }); if (!l.length) return;
  var n = l[Math.floor(Math.random() * l.length)]; dernierePhrase.aie = n;
  criEnCours = jouer(n, {bus: 'voix', gain: 0.8, retard: 0.07, vitesse: 0.96 + Math.random() * 0.08}); if (criEnCours) dernierCri = maintenant;
}
// ce qui suit l'horloge du combat : les grosses zones (de l'annonce jusqu'à ce que l'énergie reparte), la boule, les éclairs, l'ambiance
var cues = {}, ambiance = null, sortEnCours = null, bouclierSon = null;
var LIEUX_SON = ['lanterne', 'statue', 'fontaine'];
function majSons(S) {
  if (!AC || !S || !S.su || AC.state !== 'running') return;
  var T = S.T, enCombat = S.etat === 'combat', k, z, m, cle;
  if (enCombat && !ambiance) ambiance = jouer('ambiance', {bus: 'ambiance', boucle: true, fondu: 4});
  var c2 = enCombat && S.combat === 2;   // (8 déc.) les gros sorts n'existent qu'au deuxième combat (avant, leurs sons partaient aussi au premier, dès 30 s)
  for (k = 0; k < S.su.zones.length; k++) {
    z = S.su.zones[k]; if (z.tA > T + 1) break; cle = 'z' + z.id;
    var dansZ = T >= z.tA && T < z.tA + 11;
    if (dansZ && !cues[cle] && c2) { cues[cle] = jouer('zone-' + LIEUX_SON[z.lieu], {bus: 'sorts', offset: T - z.tA}) || {fin: true}; if (T - z.tA < 0.6) parler('zone', true); }
    else if (!dansZ && cues[cle] && T < z.tA) { if (cues[cle].arreter) cues[cle].arreter(0.4); delete cues[cle]; }
  }
  for (k = 0; k < S.su.megas.length; k++) {
    m = S.su.megas[k]; if (m.tP > T + 1) break; cle = 'm' + m.id;
    var dansM = T >= m.tP && T < m.tI + 0.4;
    if (dansM && !cues[cle] && c2) { cues[cle] = jouer('boule', {bus: 'sorts', offset: T - m.tP}) || {fin: true}; if (T - m.tP < 0.6) parler('boule', true); }
    else if (!dansM && cues[cle] && T < m.tP) { if (cues[cle].arreter) cues[cle].arreter(0.4); delete cues[cle]; }
  }
  // (R, 8 déc. 19 h 52) ce qu'il dit au premier combat : « Qu'est-ce que vous voulez ? », puis « Vous êtes fragiles. Vous ne pouvez rien contre
  // moi. », puis, avant sa tempête d'éclairs, « Je vais vous montrer ma réelle puissance. » ; au deuxième combat, il commence par
  // « Méfiez-vous du corbeau… »
  if (enCombat && S.combat === 1) {
    if (T >= 1.2 && !S.vus.vQuoi) { S.vus.vQuoi = 1; parler('quoi', true); }
    if (T >= 13 && !S.vus.vFragiles) { S.vus.vFragiles = 1; parler('fragiles', true); }
  }
  if (enCombat && S.combat === 2 && !S.vus.vCorbeau2) { S.vus.vCorbeau2 = 1; parler('corbeau', true); }   // (dès la première image du combat, pendant ses deux secondes de calme)
  (S.eclairs || []).forEach(function (e) {   // un éclair toutes les 2 s : courts, variés, plus doux quand il vise un ami
    if (e._s || e.t > S.reel) return; e._s = 1;
    if (e.tp) { if (AC.currentTime - (majSons.tp || 0) < 0.16) return; majSons.tp = AC.currentTime; }   // (la tempête : un éclair sur trois s'entend, sinon c'est une bouillie)
    var moi = e.vers === 'moi'; if (moi && !P3.vivant(S)) return;
    jouer('eclair-' + (1 + Math.floor(Math.random() * 4)), {bus: 'sorts', gain: moi ? 0.5 : 0.25, loin: !moi, vitesse: 0.93 + Math.random() * 0.14});
  });
  // (v9) le cristal : l'enlèvement (le cri du corbeau géant, le cristal qui se lève ; « Méfiez-vous du corbeau… »), chaque piqué (la puissance
  // qui monte 4 s — la même partout : le son ne dit pas où —, le coup, le cri et les ailes), le cristal qui éclate, Raban qui revient
  (S.su.cristaux || []).forEach(function (c) {
    if (T < c.t0 - 1 || T > c.fin + 2 || !c2) return;
    var pose = function (cle, debut, fin, nom, o) {
      var dedans = T >= debut && T < fin;
      if (dedans && !cues[cle]) { o = o || {}; o.offset = (o.offset || 0) + (T - debut); o.bus = o.bus || 'sorts'; var h = jouer(nom, o) || {fin: true}; h.finCue = fin; cues[cle] = h; }
      else if (cues[cle] && !cues[cle].fin && T >= cues[cle].finCue && cues[cle].arreter) cues[cle].arreter(0.4);
      else if (!dedans && cues[cle] && T < debut) { if (cues[cle].arreter) cues[cle].arreter(0.3); delete cues[cle]; }
    };
    // (v12, R 8 déc. 9 h 43 : « des sons […] dignes d'Hollywood […] à chaque fois qu'il se pose, ça fait un énorme bruit […] un énorme bruit de
    // cristal quand il se fait prendre ») : le cristal qui se referme (son impact à 1,6 s = quand le cristal est fermé), le corbeau géant qui se
    // pose (son impact pile sur le piqué ; avant, la puissance qui monte, la même partout), le cristal qui éclate
    var pris = c.prisonnier === S.moi;
    pose('kc1' + c.id, c.t0, c.t0 + 2.6, 'zone-lanterne', {offset: 4.85, gain: 0.55});
    pose('kc2' + c.id, c.t0, c.t0 + 6.5, 'cristal-prise', {gain: pris ? 1.0 : 0.75});
    if (T >= c.t0 + 0.9 && T < c.t0 + 2 && !cues['kv' + c.id]) { cues['kv' + c.id] = {fin: true}; parler('corbeau', true); }
    c.piques.forEach(function (p) {
      pose('kp' + p.id, p.tA, p.tI - 0.35, 'zone-lanterne', {offset: 4.72 - P3.REG.cristal.annonce, gain: 0.6});
      pose('kq' + p.id, p.tI - 1.5, p.tI + 6, 'corbeau-pose', {gain: 1.0});
    });
    pose('kx' + c.id, c.casse - 0.1, c.casse + 4.9, 'cristal-casse', {gain: 1.0});
    pose('kr' + c.id, c.fin - 1.2, c.fin + 0.6, 'zone-lanterne', {offset: 4.9, gain: 0.55});
  });
  // (v12) dans le cristal : tous les sons deviennent sourds (le filtre se ferme quand le cristal est fermé ; il se rouvre d'un coup quand il éclate)
  var crA = P3.cristalA ? P3.cristalA(S.su, T) : null, sourd = !!(crA && crA.prisonnier === S.moi && T >= crA.t0 + 1.6 && T < crA.casse && enCombat);
  if (sourd !== !!BUS.estSourd) { BUS.estSourd = sourd; BUS.sourd.frequency.cancelScheduledValues(AC.currentTime); BUS.sourd.frequency.setTargetAtTime(sourd ? 650 : 20000, AC.currentTime, sourd ? 0.25 : 0.04); }
  // un long silence de Raban, hors des gros sorts : il nargue (« Méfiez-vous du corbeau… »)
  if (c2 && AC.currentTime - derniereVoix > 32 && Math.random() < 0.004 && !Object.keys(cues).some(function (c) { return cues[c] && !cues[c].fin; })) parler('corbeau');
}
function couperSons(d) { for (var c in cues) if (cues[c] && cues[c].arreter) cues[c].arreter(d || 0.5); cues = {}; if (sortEnCours) sortEnCours.arreter(0.2); if (bouclierSon) bouclierSon.arreter(0.3); }
function sonsPause(p) {
  if (!AC) return;
  if (p) { niveau('maitre', 0.0001, 0.25); setTimeout(function () { if (pause && AC.state === 'running') AC.suspend(); }, 300); }
  else { AC.resume().then(function () { niveau('maitre', 1, 0.45); }); }
}
function surEvt(e) {
  if (!AC) return;
  var t = e.type;
  /* (Romain, 9 déc., 19 h 53 : « est-ce que tu peux mettre le soin de chacun ? Et le pisteur, tu lui fais le son de ses bandages. […] pour le tir du
     pisteur, […] un bruit d'arc avec une corde qui se tend […] pour le barde, […] son petit banjo […] pour l'alchimiste, tu mets un glouglou […]
     puis […] un whoosh. Et pour le sage, tu crées un son de sort ») : chaque héros a son sort et son soin à lui (son-sort-<héros>, son-soin-<héros> :
     la préparation dure le temps du lancement, le départ ou le soin tombe à la fin) ; pas encore chargé : le son commun d'avant. */
  if (t === 'lance') { if (sortEnCours) sortEnCours.arreter(0.1); var qs = e.quoi === 'soin' ? 'soin' : 'sort', ns = qs + '-' + (S && S.moi); sortEnCours = jouer(SONS[ns] ? ns : qs, {gain: qs === 'soin' ? 0.9 : 0.85}); }
  else if (t === 'sortCoupe') { if (sortEnCours) sortEnCours.arreter(0.15); sortEnCours = null; }
  else if (t === 'touche') { jouer('touche-' + (1 + Math.floor(Math.random() * 3)), {gain: 0.9, vitesse: e.cristal ? 1.25 + Math.random() * 0.1 : 0.95 + Math.random() * 0.1}); if (!e.cristal) { if (Math.random() < 0.3 && AC.currentTime - derniereVoix > 7) parler('touche'); else if (Math.random() < 0.65) crier(); } }   // (v9) sur le cristal : plus aigu, et Raban (en corbeau) ne parle pas ni ne crie
  else if (t === 'corbeau' && e.touche) jouer('zone-touche', {bus: 'sorts', gain: 0.8});
  else if (t === 'rebond') { jouer('rebond-' + (1 + Math.floor(Math.random() * 2)), {gain: 0.8}); if (Math.random() < 0.35 && AC.currentTime - derniereVoix > 10) parler('rebond'); }
  else if (t === 'aie') jouer('aie', {gain: 0.7, vitesse: 0.95 + Math.random() * 0.1});
  else if (t === 'bouclier') { if (bouclierSon) bouclierSon.arreter(0.1); bouclierSon = jouer('bouclier', {gain: 0.8}); }
  else if (t === 'mega' && (e.moi || e.vuIci)) {
    jouer(e.ok ? 'bouclier-impact' : 'explosion', {bus: 'sorts', gain: e.moi ? 1 : 0.55, loin: !e.moi});
    if (e.moi && e.ok && bouclierSon) { var bs = bouclierSon; setTimeout(function () { bs.arreter(0.25); }, 1400); }   // il éclate à 1,45 s
  }
  else if (t === 'zone' && !e.ok) jouer('zone-touche', {bus: 'sorts', gain: 0.9});
  else if (t === 'mort') { if (sortEnCours) sortEnCours.arreter(0.1); jouer('mort', {gain: 0.9}); if (AC.currentTime - derniereVoix > 3) setTimeout(function () { parler(e.source === 'tempete' || Math.random() < 0.7 ? 'rire' : 'corbeau'); }, 900); }   // (la tempête : il rit ; « Méfiez-vous du corbeau » est gardé pour le début du deuxième combat)
  else if (t === 'robotMort' && Math.random() < 0.25 && AC.currentTime - derniereVoix > 12) parler('rire');
  else if (t === 'releve') jouer('releve', {gain: 0.8});
  else if (t === 'reprise' || t === 'recommence') couperSons(0.6);
  else if (t === 'puissance') parler('puissance', true);   // (R, 8 déc. 19 h 52) « Je vais vous montrer ma réelle puissance. »
  else if (t === 'tempete') { jouer('zone-touche', {bus: 'sorts', gain: 0.85}); jouer('explosion', {bus: 'sorts', gain: 0.5, vitesse: 0.8}); }
  else if (t === 'film') couperSons(1.2);
  else if (t === 'victoire') { couperSons(1.2); niveau('ambiance', 0.0001, 3); parler('defaite', true); setTimeout(function () { jouer('victoire', {gain: 0.9}); }, 1900); }
}

/* ---------- une partie ---------- */
function nouvelle() {
  S = P3.nouvelle(reglages, 1);   // (v16, R 8 déc. 12 h 40) toujours le même combat : plus de numéro de partie à taper (P3.PARTIE_FIXE)
  couperSons(0.3); if (ambiance) { ambiance.arreter(0.5); ambiance = null; } voixEnCours = null; derniereVoix = -99;   // (v8) une nouvelle partie : les sons repartent de zéro
  S.surEvt = surEvt; S.attente = Math.max(S.attente, REG.lancement);
  finMontree = false; $('fin').classList.remove('on'); fermerSymboles(); Dessin.nouvellePartie();
  var bA = $('bAttaque'), RR = Dessin.ROLES[S.moi]; bA.querySelector('b').textContent = RR.ic; bA.style.borderColor = RR.c;
  construireGroupe();
  caler();
}
function pleinEcran() { var d = document.documentElement; try { var f = d.requestFullscreen || d.webkitRequestFullscreen; if (f && !document.fullscreenElement && !document.webkitFullscreenElement) { var r = f.call(d); if (r && r.catch) r.catch(function () {}); } } catch (e) {} }
function demarrer() {   // le bouton jaune du départ
  MES.length = 0;   // (v6) les mesures d'images par seconde repartent de zéro
  enJeu = true; $('debut').classList.remove('on'); pleinEcran();
  audio(); nouvelle();
  if (S.seul) { cacherJaune(); return; }
  montrerJaune('GO', true, function () { caler(); S.attente = REG.lancement; });
  fige = true;
}

/* ---------- le pouce gauche (il se pose où il veut, sur la moitié gauche), et toucher Grosbec pour viser ---------- */
var joy = {id: null, bx: 0, by: 0, vx: 0, vy: 0, mx: 0, my: 0, R: 60, rx: 0, ry: 0};
cv.addEventListener('pointerdown', function (e) {
  e.preventDefault(); audio();
  if (!S || pause || !enJeu || S.etat !== 'combat') return;
  // mode seul : toucher la bulle de mon villageois, c'est la crier (l'endroit sûr à tous, le reste à l'ami concerné)
  for (var i = 0; i < dctx.boites.length; i++) { var b = dctx.boites[i]; if (e.clientX >= b.x - 6 && e.clientX <= b.x + b.w + 6 && e.clientY >= b.y - 6 && e.clientY <= b.y + b.h + 6) {
    if (S.seul) { if (b.info.quoi === 'zone') P3.relayerZone(S); else P3.relayer(S, b.info.cible); }
    return; } }
  if (P3.enPrison(S)) { if (S.seul) { var sol = Monde.versSol(e.clientX, e.clientY); if (sol) P3.crierCorbeau(S, sol[0], sol[1]); } return; }   // (v9) enfermé : on ne bouge pas ; seul, on « crie » en touchant le quart
  var p = Dessin.partieSous(e.clientX, e.clientY);
  if (p >= 0 && P3.vivant(S)) { P3.viser(S, p); return; }
  if (e.clientX < W * 0.55 && joy.id === null) {
    joy.id = e.pointerId; joy.bx = e.clientX; joy.by = e.clientY; joy.vx = joy.vy = joy.mx = joy.my = 0;
    try { cv.setPointerCapture(e.pointerId); } catch (_) {}
  }
}, {passive: false});
cv.addEventListener('pointermove', function (e) {
  if (e.pointerId !== joy.id) return; e.preventDefault();
  var R = joy.R, dx = e.clientX - joy.bx, dy = e.clientY - joy.by, d = Math.hypot(dx, dy);
  if (d > R * 1.2) { joy.bx += dx / d * (d - R * 1.2); joy.by += dy / d * (d - R * 1.2); dx = e.clientX - joy.bx; dy = e.clientY - joy.by; d = Math.hypot(dx, dy); }
  var m = Math.min(1, d / R); joy.vx = d > 0 ? dx / d * m : 0; joy.vy = d > 0 ? dy / d * m : 0;
  var wx = dx, wy = dy / Dessin.K, n = Math.hypot(wx, wy) || 1; joy.mx = wx / n * m; joy.my = wy / n * m;
}, {passive: false});
function finDoigt(e) { if (e.pointerId === joy.id) { joy.id = null; joy.vx = joy.vy = joy.mx = joy.my = 0; } }
['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (n) { cv.addEventListener(n, finDoigt); });
cv.addEventListener('contextmenu', function (e) { e.preventDefault(); });

/* ---------- le clavier (sur ordinateur) ---------- */
var touches = {};
addEventListener('keydown', function (e) {
  var kk = e.key.toLowerCase(); touches[kk] = true;
  if (!S || !enJeu) return;
  if (kk === 'escape') { basculerPause(); return; }
  if (pause) return;
  if (kk === '1' || kk === 'a') geste('bAttaque'); else if (kk === '2' || kk === 'h') geste('bSoin');
  else if (kk === ' ') { e.preventDefault(); geste('bSaut'); } else if (kk === 'b' || kk === 'enter') geste('bBouclier');
});
addEventListener('keyup', function (e) { touches[e.key.toLowerCase()] = false; });
function entreeClavier() {
  var x = (touches.arrowright || touches.d ? 1 : 0) - (touches.arrowleft || touches.q || touches.a ? 1 : 0);
  var y = (touches.arrowdown || touches.s ? 1 : 0) - (touches.arrowup || touches.z || touches.w ? 1 : 0);
  var n = Math.hypot(x, y); return n ? {mx: x / n, my: y / n} : null;
}

/* ---------- les quatre boutons ---------- */
function refus(el) { el.classList.remove('non'); void el.offsetWidth; el.classList.add('non'); }
function geste(id) {
  if (!S || pause || !enJeu) return;
  var el = $(id), ok = false;
  if (id === 'bAttaque') ok = P3.lancer(S, 'sort');
  else if (id === 'bSoin') ok = P3.lancer(S, 'soin');
  else if (id === 'bSaut') { var kb = entreeClavier(); ok = P3.sauter(S, kb ? kb.mx : joy.mx, kb ? kb.my : joy.my); }
  else if (id === 'bBouclier') ok = P3.bouclier(S);
  if (!ok) refus(el);   // (v20) le bouclier aussi : quand il recharge, le bouton secoue (avant, v13 : il ne faisait rien hors de la boule)
  else { el.classList.add('appui'); setTimeout(function () { el.classList.remove('appui'); }, 120); }
}
BOUTONS.forEach(function (id) { $(id).addEventListener('pointerdown', function (e) { e.preventDefault(); e.stopPropagation(); audio(); geste(id); }); });

/* ---------- le groupe, en haut à gauche : les portraits, la case du symbole à côté (le code de la fin) ---------- */
var cadres = {};
function construireGroupe() {
  var g = $('groupe'); g.innerHTML = ''; cadres = {};
  [S.moi].concat(P3.ROLES.filter(function (r) { return r !== S.moi; })).forEach(function (ro) {
    var R = Dessin.ROLES[ro], b = document.createElement('button');
    b.className = 'cadre'; b.dataset.r = ro; b.setAttribute('aria-label', ro);
    b.innerHTML = '<span class="tete" style="background:' + R.c + '">' + R.ic + '</span>' + (ro === S.moi ? '<span class="vie"><i></i><span></span></span>' : '') + '<span class="sym"></span>';
    if (ro !== S.moi) b.addEventListener('pointerdown', function (e) { e.preventDefault(); e.stopPropagation(); toucherAmi(ro, b); });
    g.appendChild(b); cadres[ro] = b;
  });
}
function toucherAmi(ro, b) {
  if (!S || pause || S.etat !== 'combat') return;
  if (S.seul && P3.aRelayer(S, ro)) { P3.relayer(S, ro); b.classList.add('fait'); setTimeout(function () { b.classList.remove('fait'); }, 400); return; }   // mode seul : « crier » à cet ami
  if (S.combat !== 2 || !P3.vivant(S) || S.code[ro]) { refus(b); return; }
  ouvrirSymboles(ro, b);
}
var symAmi = null;
(function () {
  var f = $('symboles');
  P3.SYMS.forEach(function (s) {
    var b = document.createElement('button'); b.textContent = s; b.setAttribute('aria-label', s);
    b.addEventListener('pointerdown', function (e) {
      e.preventDefault(); e.stopPropagation(); if (!S || !symAmi) return;
      var ro = symAmi; fermerSymboles();
      if (!P3.taper(S, ro, s)) refus(cadres[ro]);
    });
    f.appendChild(b);
  });
  var x = document.createElement('button'); x.textContent = '✕'; x.setAttribute('aria-label', 'Fermer');
  x.addEventListener('pointerdown', function (e) { e.preventDefault(); e.stopPropagation(); fermerSymboles(); }); f.appendChild(x);
})();
function ouvrirSymboles(ro, b) {
  symAmi = ro; var f = $('symboles'), r = b.getBoundingClientRect();
  f.classList.add('on'); f.style.left = (r.right + 8) + 'px'; f.style.top = Math.max(6, Math.min(H - f.offsetHeight - 6, r.top - 10)) + 'px';
}
function fermerSymboles() { symAmi = null; $('symboles').classList.remove('on'); }

/* ---------- le gros bouton jaune (« 3, 2, 1 », tous ensemble) ---------- */
var apresJaune = null;
function montrerJaune(txt, ferme, fn, amis) { $('bJaune').textContent = txt; $('bJauneFerme').hidden = !ferme; cls($('jaune'), 'amis', !!amis); $('jaune').classList.add('on'); apresJaune = fn; }   // (amis : l'écran « Attends tes amis ! 3, 2, 1… GO ! »)
function cacherJaune() { $('jaune').classList.remove('on', 'amis'); apresJaune = null; try { speechSynthesis.cancel(); } catch (e) {} }
$('bJLire').addEventListener('pointerdown', function (e) {   // 🔊 (jamais tout seul : seulement au toucher)
  e.preventDefault(); e.stopPropagation();
  try { speechSynthesis.cancel(); var u = new SpeechSynthesisUtterance('Attends tes amis ! Quand le Pisteur crie : 3, 2, 1, GO !, touchez GO tous en même temps.'); u.lang = 'fr-FR'; u.rate = 0.95; speechSynthesis.speak(u); } catch (er) {}
});
$('bJaune').addEventListener('pointerdown', function (e) { e.preventDefault(); audio(); var fn = apresJaune; cacherJaune(); fige = false; if (fn) fn(); });
$('bJauneFerme').addEventListener('pointerdown', function (e) { e.preventDefault(); var depart = fige; cacherJaune(); if (depart && S && S.T === 0 && !S.seul) { enJeu = false; fige = false; $('debut').classList.add('on'); } });
/* ---------- (v15, R 8 déc. 11 h 53) à terre : les trois cœurs, « Revivre », « Recommencer » ----------
   À chaque mort, un cœur fait « pop » et s'en va ; 1 s après, « Revivre » : on se relève là où on est, le combat n'a pas attendu.
   Plus de cœur : « Recommencer » → « Attends tes amis ! » (le combat repart de son début) ; les amis y viennent avec ↺ ; GO tous ensemble. */
var COEUR_D = 'M50 90 C 18 67 3 47 3 30 C 3 14 15 4 29 4 C 39 4 46 10 50 18 C 54 10 61 4 71 4 C 85 4 97 14 97 30 C 97 47 82 67 50 90 Z';
var COEURS = [], coeursVu = null, popFait = true;
(function construireCoeurs() {
  var rang = $('rangCoeurs');
  for (var i = 0; i < P3.REG.mort.coeurs; i++) {
    var d = document.createElement('div'); d.className = 'coeur';
    d.innerHTML = '<svg viewBox="0 0 100 94"><defs><radialGradient id="gc' + i + '" cx="38%" cy="30%" r="75%"><stop offset="0" stop-color="#ff8a96"/><stop offset=".45" stop-color="#f22a44"/><stop offset="1" stop-color="#9c0c22"/></radialGradient></defs>' +
      '<path d="' + COEUR_D + '" fill="rgba(0,0,0,.28)" stroke="rgba(255,255,255,.3)" stroke-width="3.5" stroke-dasharray="7 6"/>' +
      '<g class="plein"><path d="' + COEUR_D + '" fill="url(#gc' + i + ')" stroke="#4d0410" stroke-width="3"/><ellipse cx="31" cy="27" rx="11" ry="7" fill="rgba(255,255,255,.55)" transform="rotate(-28 31 27)"/></g></svg>';
    for (var k = 0; k < 9; k++) { var a = k / 9 * 6.283 + 0.3, e = document.createElement('i'); e.className = 'eclat'; e.style.setProperty('--dx', (Math.cos(a) * 9).toFixed(2) + 'vmin'); e.style.setProperty('--dy', (Math.sin(a) * 9).toFixed(2) + 'vmin'); d.appendChild(e); }
    rang.appendChild(d); COEURS.push(d);
  }
})();
function popSon() {   // un petit « pop » (fait ici, pas de fichier)
  if (!AC || !BUS.maitre) return;
  try {
    var t = AC.currentTime, o = AC.createOscillator(), g = AC.createGain();
    o.type = 'sine'; o.frequency.setValueAtTime(900, t); o.frequency.exponentialRampToValueAtTime(170, t + 0.22);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.5, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.3);
    o.connect(g); g.connect(BUS.maitre); o.start(t); o.stop(t + 0.33);
  } catch (e) {}
}
function majCoeurs() {
  var reste = S.coeurs, dt = S.reel - S.mortReel;
  if (coeursVu !== S.mortReel) {   // une nouvelle mort : les cœurs qui restent, et celui qu'on perd (encore plein, il va faire « pop »)
    coeursVu = S.mortReel; popFait = false;
    COEURS.forEach(function (el, i) { el.classList.remove('pop'); cls(el, 'vide', i > reste); });
  }
  if (!popFait && dt >= 0.2) { popFait = true; var el = COEURS[reste]; if (el) { void el.offsetWidth; el.classList.add('pop'); popSon(); } }
  var pret = dt >= P3.REG.mort.revivre;
  cls($('bRevivre'), 'on', pret && reste > 0); cls($('bRecomMort'), 'on', pret && reste <= 0);
}
$('bRevivre').addEventListener('pointerdown', function (e) { e.preventDefault(); audio(); if (S) P3.revivre(S); });
$('bRecomMort').addEventListener('pointerdown', function (e) {
  e.preventDefault(); audio(); if (!S || S.combat !== 2 || S.etat !== 'combat') return;
  montrerAmis();
});
$('bReprise').addEventListener('pointerdown', function (e) {
  e.preventDefault(); if (!S || S.combat !== 2 || S.etat !== 'combat') { refus($('bReprise')); return; }
  montrerAmis();   // (v15) ↺ : pour rejoindre un ami qui recommence (tout le monde repart du début, ensemble)
});
function montrerAmis() { $('amis').querySelector('p').hidden = S.seul; $('amis').classList.add('on'); fige = true; }
function cacherAmis() { $('amis').classList.remove('on'); try { speechSynthesis.cancel(); } catch (e) {} }
$('aGo').addEventListener('pointerdown', function (e) { e.preventDefault(); audio(); cacherAmis(); fige = false; P3.recommencer(S); caler(); coeursVu = null; });
$('aFerme').addEventListener('pointerdown', function (e) { e.preventDefault(); cacherAmis(); fige = false; if (S && S.seul) caler(); });
$('aLire').addEventListener('pointerdown', function (e) {   // 🔊 (jamais tout seul : seulement au toucher)
  e.preventDefault();
  try { var t = ['#amis .titre', '#amis p'].map(function (q) { var el = document.querySelector(q); return el && !el.hidden ? el.textContent : ''; }).join(' ');
    speechSynthesis.cancel(); var u = new SpeechSynthesisUtterance(t.replace(/[«»↺]/g, '').replace(/en haut à droite/, 'la flèche en haut à droite')); u.lang = 'fr-FR'; u.rate = 0.95; speechSynthesis.speak(u); } catch (er) {}
});

/* ---------- chaque image : les boutons, le groupe ---------- */
function cls(el, c, v) { if (el.classList.contains(c) !== !!v) el.classList.toggle(c, !!v); }
function majInterface() {
  var en = S && enJeu && S.etat === 'combat', h = S && S.h, viv = S && P3.vivant(S), pris = S && P3.enPrison(S);
  var aTerre = !!(en && S.combat === 2 && !viv && !finMontree && !$('amis').classList.contains('on') && !$('jaune').classList.contains('on'));   // (v15) les cœurs
  cls($('coeurs'), 'on', aTerre); if (aTerre) majCoeurs();
  BOUTONS.forEach(function (id) { cls($(id), 'on', en && viv && !pris); });   // (v9) enfermé dans le cristal : plus de boutons (on regarde, on crie)
  cls($('groupe'), 'on', en);   // (7 déc. 14 h 14) mort : on continue de tout voir (le groupe aussi) ; seules les bulles d'info disparaissent
  cls($('bPause'), 'on', enJeu && !finMontree); cls($('bReprise'), 'on', en && S.combat === 2);
  // (R, 7 déc. 14 h 14) plus de noir et blanc à la mort : le combat continue sous nos yeux, le héros est à terre, 15 s
  if (!S || !en) return;
  var c1 = S.combat === 1, sout = S.combat === 2 && S.boss <= 0;
  cls($('bBouclier'), 'on', en && viv && !c1 && !pris);   // (R) au premier combat : pas de pierre de protection
  [['bAttaque', 'sort'], ['bSoin', 'soin']].forEach(function (b) {
    var el = $(b[0]); cls(el, 'eteint', b[1] !== 'soin' && sout);
    el.style.setProperty('--p', h.lance && h.lance.quoi === b[1] ? (h.lance.t / h.lance.dur).toFixed(3) : 0);
    el.style.setProperty('--c', b[1] === 'soin' ? '#5fe07a' : Dessin.ROLES[S.moi].c);
  });
  $('bSaut').style.setProperty('--r', h.sautT > 0 ? (h.sautT / REG.saut.recharge).toFixed(3) : 0);
  var bq = $('bBouclier'), att = Math.max(0, h.bouclierPret - S.T);
  cls(bq, 'leve', h.bouclierFin > S.T); bq.style.setProperty('--r', h.bouclierFin > S.T ? 0 : (att / P3.rechargeBouclier(S)).toFixed(3));   // (v20) la recharge de mon héros
  cls($('bSoin'), 'appel', h.pv <= 40 && !h.lance && !(c1 && S.vus.tempete));   // (8 déc.) pendant la tempête, le soin n'y peut rien : pas d'appel
  // le groupe
  var mc = cadres[S.moi];
  if (mc) { var pv = Math.max(0, Math.round(h.pv)), vi = mc.querySelector('.vie i'); vi.style.width = pv + '%'; vi.style.background = pv > 70 ? '#5fe07a' : pv > 40 ? '#ffa23a' : '#ff4a3a'; mc.querySelector('.vie span').textContent = pv;
    var ms = mc.querySelector('.sym'), t1 = sout ? S.symboles[S.moi] : ''; if (ms.textContent !== t1) { ms.textContent = t1; cls(ms, 'plein', !!t1); } cls(mc, 'crie', sout && S.reel - (S.symboleT || 0) < 6); }
  for (var ro in cadres) {
    if (ro === S.moi) continue;
    var cd = cadres[ro], s2 = cd.querySelector('.sym'), t2 = S.code[ro] || '';
    if (s2.textContent !== t2) { s2.textContent = t2; cls(s2, 'plein', !!t2); }
    cls(cd, 'mort', S.seul && S.amis[ro].mort > 0);
    cls(cd, 'crie', S.seul && P3.aRelayer(S, ro));   // mode seul : il y a quelque chose à lui crier
  }
  cls($('bReprise'), 'appel', !viv && S.seul && Object.keys(S.amis).every(function (r) { return S.amis[r].mort > 0; }));
}

/* ---------- la pause, les réglages ---------- */
function basculerPause() {
  if (!enJeu) return;
  pause = !pause; $('pause').classList.toggle('on', pause);
  sonsPause(pause);   // (v8) les sons s'éteignent en fondu pendant la pause, et reviennent en fondu
  if (pause) { majMenu(); horloge.pauseT = performance.now(); fermerSymboles(); }
  else if (S && S.seul) horloge.zero += performance.now() - horloge.pauseT;   // en mode seul, le temps s'arrête ; à quatre, non
  joy.id = null; joy.mx = joy.my = 0;
}
$('bPause').addEventListener('click', basculerPause);
$('bReprendre').addEventListener('click', function () { if (!enJeu) { $('pause').classList.remove('on'); $('debut').classList.add('on'); return; } basculerPause(); });
document.querySelectorAll('.choix[data-r]').forEach(function (g) {
  g.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    var r = g.dataset.r, v = b.dataset.v;
    reglages[r] = r === 'sons' ? v === 'true' : (r === 'vie' ? v : +v);
    if (S && r !== 'debut' && r !== 'vie') S.reg[r] = reglages[r];
    garder(); majMenu();
  });
});
$('bRecommencer').addEventListener('click', function () { pause = false; $('pause').classList.remove('on'); demarrer(); });
$('bAccueil').addEventListener('click', function () { pause = false; enJeu = false; S = null; $('pause').classList.remove('on'); cacherJaune(); $('debut').classList.add('on'); });
function majMenu() {
  document.querySelectorAll('.choix[data-r]').forEach(function (g) {
    var r = g.dataset.r; g.querySelectorAll('button').forEach(function (b) { b.classList.toggle('choisi', String(reglages[r]) === b.dataset.v); });
  });
  $('noteQuatre').hidden = !(S && !S.seul && enJeu);
  var moy = MES.length ? Math.round(MES.reduce(function (a, b) { return a + b; }, 0) / MES.length) : ips, bas = MES.length ? Math.min.apply(null, MES) : ips;
  var iz = window.Monde && Monde.infoZones ? Monde.infoZones() : null, tz = '';
  if (iz) { tz = ' · zones ' + iz.px + ' px' + (iz.voulu !== iz.niv ? ' (→ ' + [2880, 1920, 1280][iz.voulu] + ')' : '') + (iz.essai && iz.essai.ms !== null ? ' (essai ' + iz.essai.ms + ' ms, suivi ' + Math.round(iz.essai.suivi * 100) + ' %)' : '') +
    (iz.derniere ? ' · dernière zone ' + iz.derniere.ips + ' images/s, retard ' + iz.derniere.retard + ' s' : ''); }
  $('mesures').textContent = 'Phase 3, ' + VERSION + ' · combat : ' + moy + ' images par seconde (au plus bas ' + bas + ') · écran ' + W + '×' + H + ' ×' + (+DPR.toFixed(2)) + ' · qualité ' + QUAL + tz + (S ? ' · partie ' + S.partie : '');
}

/* ---------- avant de jouer : son héros, seul ou à quatre ---------- */
var roles = $('roles');
P3.ROLES.forEach(function (r) {
  var b = document.createElement('button'), R = Dessin.ROLES[r];
  b.style.background = R.c; b.textContent = R.ic; b.dataset.r = r; b.setAttribute('aria-label', r);
  b.addEventListener('click', function () { reglages.role = r; garder(); majDebut(); if (window.Monde) Monde.changerRole(r); });
  roles.appendChild(b);
});
$('modes').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; reglages.mode = b.dataset.m; garder(); majDebut(); });
'1234567890'.split('').forEach(function (d) { var b = document.createElement('button'); b.textContent = d; b.addEventListener('click', function () { if (numero.length < 3) numero += d; majDebut(); }); $('pave').appendChild(b); });
(function () { var b = document.createElement('button'); b.textContent = '⌫'; b.setAttribute('aria-label', 'Effacer'); b.addEventListener('click', function () { numero = numero.slice(0, -1); majDebut(); }); $('pave').appendChild(b); })();
function majDebut() {
  roles.querySelectorAll('button').forEach(function (b) { b.classList.toggle('choisi', b.dataset.r === reglages.role); });
  $('modes').querySelectorAll('button').forEach(function (b) { b.classList.toggle('choisi', b.dataset.m === reglages.mode); });
  cls($('numero'), 'on', false);   // (v16) plus de numéro à taper : le combat est toujours le même
  // (7 déc.) on ne lance pas tant que tout n'est pas chargé (modèles, vidéos) : rien ne se charge en plein combat
  var pr = window.Monde ? Monde.progres() : 1, pret = pr >= 1;
  $('bGo').disabled = !pret; $('bGo').style.opacity = $('bGo').disabled ? 0.45 : 1;
  var txt = pret ? '▶' : '⏳ ' + Math.floor(pr * 100) + ' %'; if ($('bGo').textContent !== txt) $('bGo').textContent = txt;
}
setInterval(function () { if (!enJeu) majDebut(); }, 250);
majDebut();
$('bGo').addEventListener('click', function () { if (!$('bGo').disabled) demarrer(); });
$('bReglages').addEventListener('click', function () { $('debut').classList.remove('on'); $('pause').classList.add('on'); majMenu(); });

/* ---------- (R, 8 déc. 19 h 52) la fin du premier combat : l'œil qui se ferme, puis on rouvre les yeux sous la rune d'Odette ----------
   « il faudrait […] que l'écran […] se ferme comme si on était en vue […] comme s'il y avait un œil qui se fermait et ça devient tout noir […]
   Et là, tout de suite, cinématique. Et en fait, dans la cinématique, on verra les yeux du Pisteur se réouvrir […] on verra qu'il est protégé
   par la rune d'Odette. » (19 h 52 → 22 h 35 : deux paupières aux arcs à l'envers, puis le jeu lui-même avec les villageois qui marchent :
   refusé, voir ci-dessous.) */
/* (R, 8 déc. 22 h 35, après l'avoir vue) « tu m'as fait l'inverse d'un œil. Tu m'as fait 2 arcs de cercle, mais dans le mauvais sens […]
   ils se ferment. Et là, c'est noir. Et là, il y a une cinématique. Il n'y a pas de petits personnages qui arrivent à l'écran, les villageois
   […] Non, non, là c'est la cinématique […] Et après, à la fin de la cinématique, il y a de nouveau un Go. Et là, on lance le combat contre
   Raban […] Les personnages, ils arrivent dans la cinématique. »
   cineOdette (10,5 s = REG.film), une petite cinématique 2D, sans un mot, posée par-dessus le jeu (des images que le téléphone déplace
   lui-même : des animations CSS, rien de redessiné) :
   0 → 1,05 s  l'œil se ferme sur le combat : une ouverture en amande (les deux paupières en arc, le bon sens : plus ouvert au milieu) qui se
               referme, se rouvre un peu (on lutte), se ferme ; 1,05 → 2,5 s : le noir ;
   2,5 → 4,6 s l'œil se rouvre en clignant, la vue floue qui revient : couché au sol, on voit Raban au-dessus du cratère ; devant nous,
               Odette, bras ouverts, les mains bleues : sa rune, un grand cercle de runes bleues qui tourne, nous protège ;
   5,2 et 5,9  deux éclairs rouges de Raban s'écrasent sur la rune (elle tient) ;
   5,4 → 8,4   les villageois accourent (Gaspard et Mélusine par la gauche, Tim et Victor par la droite) ;
   8,6 → 9,4   on se relève (la vue monte) ; 9,4 → 10 : noir ; 10 → 10,5 : le jeu revient, le bouton jaune GO (le deuxième combat).
   Les images (site/cine-*.webp, cine-place*.jpg : outils/preparer_cine_odette.py) : ~300 Ko. */
var D_CINE = 10.5;
var CINE_IMG = ['cine-place.jpg', 'cine-place-flou.jpg', 'cine-raban.webp', 'cine-odette.webp', 'cine-gaspard.webp', 'cine-melusine.webp', 'cine-tim.webp', 'cine-victor.webp'];
CINE_IMG.forEach(function (n) { var i = new Image(); i.src = n; });   // (prêtes bien avant : elles sont dans la tablette)
function kf(nom, pas) {   // des étapes en secondes → @keyframes en pour cent de D_CINE
  return '@keyframes ' + nom + '{' + pas.map(function (p) { return (Math.min(100, p[0] / D_CINE * 100)).toFixed(2) + '%{' + p[1] + '}'; }).join('') + '}';
}
var oeil = {partie: null, el: null, fin: 0};
function cineOdette() {
  if (!oeil.el) {
    var A = 'animation:', L = ' ' + D_CINE + 's linear both';
    var st = document.createElement('style');
    st.textContent = '#cineO{position:fixed;inset:0;z-index:30;pointer-events:none;overflow:hidden;display:none;' + A + 'cRacine' + L + '}#cineO.on{display:block}' +
      '#cineO div,#cineO img{position:absolute}' +
      '#cineO .sc{inset:0;background:#05060c;' + A + 'cScene' + L + '}' +
      '#cineO .place,#cineO .flou{left:0;top:0;width:100%;height:100%;object-fit:cover;object-position:50% 40%;transform:scale(1.5);transform-origin:50% 42%}' +
      '#cineO .flou{' + A + 'cFlou' + L + '}' +
      '#cineO .som{inset:0;background:radial-gradient(ellipse 70% 60% at 50% 48%,rgba(0,0,0,0) 40%,rgba(2,2,10,.75) 100%),linear-gradient(rgba(10,6,30,.35),rgba(10,6,30,.35))}' +
      '#cineO .aura{left:50%;top:0;width:56vh;height:56vh;margin-left:-28vh;border-radius:50%;background:radial-gradient(circle,rgba(255,40,30,.55),rgba(160,0,0,.18) 45%,rgba(0,0,0,0) 70%);' + A + 'cPouls 1.6s ease-in-out infinite alternate}' +
      '#cineO .raban{left:50%;top:3%;height:42vh;transform:translateX(-50%);' + A + 'cFlotte 3s ease-in-out infinite alternate}' +
      '#cineO .ecl{left:45%;top:21%;width:8vh;height:19vh;margin-left:-4vh;background:linear-gradient(#fff,#ff5040 40%,rgba(255,40,30,0));clip-path:polygon(40% 0,70% 0,52% 38%,80% 38%,30% 100%,45% 55%,20% 55%);opacity:0;transform-origin:50% 0}' +
      '#cineO .e1{transform:rotate(10deg);' + A + 'cEclair1' + L + '}#cineO .e2{left:55%;transform:rotate(-10deg) scaleX(-1);' + A + 'cEclair2' + L + '}' +
      '#cineO .imp{top:39%;width:44vh;height:44vh;margin:-22vh 0 0 -22vh;border-radius:50%;opacity:0;background:radial-gradient(circle,#fff,rgba(160,225,255,.9) 18%,rgba(80,170,255,.35) 42%,rgba(0,0,0,0) 68%)}' +
      '#cineO .i1{left:43%;' + A + 'cEclair1' + L + '}#cineO .i2{left:57%;' + A + 'cEclair2' + L + '}' +
      '#cineO .rune{left:50%;top:95%;width:0;height:0;' + A + 'cRune' + L + '}' +   // (un grand cercle devant nous, en bas : on est dessous, couchés)
      '#cineO .rune div{left:-56vh;top:-56vh;width:112vh;height:112vh;border-radius:50%}' +
      '#cineO .rf{background:radial-gradient(circle,rgba(110,190,255,.05) 30%,rgba(110,190,255,.22) 62%,rgba(150,220,255,.5) 70%,rgba(0,0,0,0) 72%)}' +
      '#cineO .rr{border:.6vh solid rgba(150,215,255,.9);box-shadow:0 0 3vh rgba(80,170,255,.8),inset 0 0 3vh rgba(80,170,255,.6)}' +
      '#cineO .rt{' + A + 'cTourne 9s linear infinite}#cineO .rt span{position:absolute;left:50%;top:50%;width:6vh;margin:-3vh 0 0 -3vh;text-align:center;font:700 5vh/6vh serif;color:#cfeeff;text-shadow:0 0 1.6vh #4aa8ff}' +
      '#cineO .rc{background:radial-gradient(circle,rgba(170,230,255,.12) 40%,rgba(190,240,255,.55) 64%,rgba(255,255,255,.95) 70%,rgba(0,0,0,0) 73%);' + A + 'cChoc' + L + '}' +
      '#cineO .od{left:2vw;bottom:-9vh;height:84vh;' + A + 'cOdette' + L + '}#cineO .od img{position:relative;height:100%;display:block}' +
      '#cineO .main{width:16vh;height:16vh;margin:-8vh 0 0 -8vh;border-radius:50%;background:radial-gradient(circle,rgba(200,240,255,.95),rgba(80,170,255,.55) 35%,rgba(0,0,0,0) 70%);' + A + 'cPouls .5s ease-in-out infinite alternate}' +
      '#cineO .vg{bottom:6vh;height:36vh}#cineO .vg img{position:relative;height:100%;display:block}' +
      '#cineO .vg img{' + A + 'cPas .3s ease-in-out 8 alternate both;' + '}' +
      '#cineO .g1{' + A + 'cV1' + L + '}#cineO .g2{' + A + 'cV2' + L + '}#cineO .g3{' + A + 'cV3' + L + '}#cineO .g4{' + A + 'cV4' + L + '}' +
      '#cineO .g1 img{animation-delay:5.4s}#cineO .g2 img{animation-delay:5.9s}#cineO .g3 img{animation-delay:5.6s}#cineO .g4 img{animation-delay:6.2s}' +
      '#cineO .bleu{inset:0;background:radial-gradient(circle at 50% 60%,rgba(120,200,255,.45),rgba(60,120,255,0) 70%);opacity:0;' + A + 'cBleu' + L + '}' +
      '#cineO .oeil{left:50%;top:50%;width:170vw;height:230vh;transform:translate(-50%,-50%);border-radius:50%;box-shadow:0 0 0 160vmax #000,inset 0 0 9vh 5vh rgba(0,0,0,.9);' + A + 'cOeil' + L + '}' +
      '#cineO .noir{inset:0;background:#000;opacity:0;' + A + 'cNoir' + L + '}' +
      kf('cRacine', [[0, 'opacity:1'], [10, 'opacity:1'], [10.5, 'opacity:0']]) +
      kf('cScene', [[0, 'opacity:0;transform:translateY(0)'], [1.1, 'opacity:0;transform:translateY(0)'], [1.2, 'opacity:1;transform:translateY(0)'], [8.6, 'opacity:1;transform:translateY(0)'], [9.4, 'opacity:1;transform:translateY(7vh)'], [10.5, 'opacity:1;transform:translateY(7vh)']]) +
      kf('cOeil', [[0, 'height:230vh'], [0.45, 'height:55vh'], [0.65, 'height:80vh'], [1.05, 'height:0'], [2.5, 'height:0'], [2.9, 'height:20vh'], [3.15, 'height:3vh'], [3.7, 'height:70vh'], [3.95, 'height:52vh'], [4.6, 'height:230vh'], [10.5, 'height:230vh']]) +
      kf('cFlou', [[0, 'opacity:1'], [3.3, 'opacity:1'], [5, 'opacity:0'], [10.5, 'opacity:0']]) +
      kf('cOdette', [[0, 'opacity:0;transform:translateX(-14vw)'], [2.4, 'opacity:0;transform:translateX(-14vw)'], [3.4, 'opacity:1;transform:translateX(0)'], [10.5, 'opacity:1;transform:translateX(0)']]) +
      kf('cRune', [[0, 'opacity:0;transform:scale(.5)'], [3.3, 'opacity:0;transform:scale(.5)'], [4.1, 'opacity:1;transform:scale(1)'], [8.8, 'opacity:1;transform:scale(1.02)'], [9.4, 'opacity:0;transform:scale(1.15)'], [10.5, 'opacity:0;transform:scale(1.15)']]) +
      kf('cChoc', [[0, 'opacity:0'], [5.2, 'opacity:0'], [5.27, 'opacity:1'], [5.6, 'opacity:0'], [5.9, 'opacity:0'], [5.97, 'opacity:1'], [6.3, 'opacity:0'], [10.5, 'opacity:0']]) +
      kf('cEclair1', [[0, 'opacity:0'], [5.12, 'opacity:0'], [5.18, 'opacity:1'], [5.4, 'opacity:0'], [10.5, 'opacity:0']]) +
      kf('cEclair2', [[0, 'opacity:0'], [5.82, 'opacity:0'], [5.88, 'opacity:1'], [6.1, 'opacity:0'], [10.5, 'opacity:0']]) +
      kf('cBleu', [[0, 'opacity:0'], [3.4, 'opacity:0'], [3.9, 'opacity:1'], [4.9, 'opacity:.25'], [8.8, 'opacity:.2'], [9.4, 'opacity:0'], [10.5, 'opacity:0']]) +
      kf('cV1', [[0, 'transform:translateX(-30vw)'], [5.4, 'transform:translateX(-30vw)'], [7.8, 'transform:translateX(0)'], [10.5, 'transform:translateX(0)']]) +
      kf('cV2', [[0, 'transform:translateX(-36vw)'], [5.9, 'transform:translateX(-36vw)'], [8.3, 'transform:translateX(0)'], [10.5, 'transform:translateX(0)']]) +
      kf('cV3', [[0, 'transform:translateX(40vw)'], [5.6, 'transform:translateX(40vw)'], [8, 'transform:translateX(0)'], [10.5, 'transform:translateX(0)']]) +
      kf('cV4', [[0, 'transform:translateX(34vw)'], [6.2, 'transform:translateX(34vw)'], [8.6, 'transform:translateX(0)'], [10.5, 'transform:translateX(0)']]) +
      kf('cNoir', [[0, 'opacity:0'], [9.4, 'opacity:0'], [10, 'opacity:1'], [10.5, 'opacity:1']]) +
      '@keyframes cPas{from{transform:translateY(0) rotate(-2deg)}to{transform:translateY(-2.2vh) rotate(2deg)}}' +
      '@keyframes cPouls{from{opacity:.75}to{opacity:1}}@keyframes cFlotte{from{margin-top:0}to{margin-top:-1.5vh}}@keyframes cTourne{to{transform:rotate(360deg)}}';
    document.head.appendChild(st);
    var e = document.createElement('div'); e.id = 'cineO';
    var runes = 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃ'.split('').map(function (c, i) { return '<span style="transform:rotate(' + (i * 30) + 'deg) translateY(-50vh)">' + c + '</span>'; }).join('');
    e.innerHTML = '<div class="sc"><img class="place" src="cine-place.jpg" alt=""><img class="flou" src="cine-place-flou.jpg" alt=""><div class="som"></div>' +
      '<div class="aura"></div><img class="raban" src="cine-raban.webp" alt="">' +
      '<div class="vg g1" style="left:20vw"><img src="cine-gaspard.webp" alt=""></div><div class="vg g2" style="left:31vw"><img src="cine-melusine.webp" alt=""></div>' +
      '<div class="vg g3" style="left:63vw"><img src="cine-tim.webp" alt=""></div><div class="vg g4" style="left:74vw"><img src="cine-victor.webp" alt=""></div>' +
      '<div class="ecl e1"></div><div class="ecl e2"></div><div class="imp i1"></div><div class="imp i2"></div>' +
      '<div class="rune"><div class="rf"></div><div class="rr"></div><div class="rt">' + runes + '</div><div class="rc"></div></div>' +
      '<div class="od"><img src="cine-odette.webp" alt=""><div class="main" style="left:3%;top:57%"></div><div class="main" style="left:97%;top:57%"></div></div>' +
      '<div class="bleu"></div></div><div class="oeil"></div><div class="noir"></div>';
    document.body.appendChild(e); oeil.el = e;
  }
  var el = oeil.el; el.classList.remove('on'); void el.offsetWidth; el.classList.add('on');   // (les animations repartent de zéro)
  // les sons, à l'horloge de la cinématique (les sons du combat ont été coupés au début du film)
  clearTimeout(oeil.fin); (oeil.sons || []).forEach(clearTimeout);
  oeil.sons = [[3.4, 'bouclier', 0.9], [5.2, 'eclair-2', 0.4], [5.25, 'bouclier-impact', 0.7], [5.9, 'eclair-3', 0.4], [5.95, 'bouclier-impact', 0.6], [8.7, 'releve', 0.8]]
    .map(function (s) { return setTimeout(function () { try { jouer(s[1], {gain: s[2]}); } catch (x) {} }, s[0] * 1000); });
  oeil.fin = setTimeout(function () { if (!window.__garderCine) el.classList.remove('on'); }, D_CINE * 1000 + 300);   // (__garderCine : pour les photos d'essai)
}

/* ---------- la fin : sans un mot ---------- */
function mmss(s) { s = Math.round(s); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
function montrerFin() {
  finMontree = true;
  $('fin4').innerHTML = P3.ROLES.map(function (ro) { var R = Dessin.ROLES[ro]; return '<div><i style="background:' + R.c + '">' + R.ic + '</i>' + S.symboles[ro] + '</div>'; }).join('');
  $('stats').innerHTML = '<span>⏱</span><b>' + mmss(S.T) + '</b><span>💀</span><b>' + S.stats.morts + '</b><span>↺</span><b>' + S.stats.reprises + '</b>';
  $('fin').classList.add('on');
}
$('bRejouer').addEventListener('click', function () { $('fin').classList.remove('on'); enJeu = false; couperSons(0.5); if (ambiance) { ambiance.arreter(1); ambiance = null; } niveau('ambiance', BUS.ambiance ? BUS.ambiance.base : 0.3, 0.1); S = null; $('debut').classList.add('on'); });

/* ---------- la boucle : le temps suit l'horloge (les quatre tablettes restent calées), pas le nombre d'images ---------- */
var avant = performance.now(), ips = 60, nImg = 0, t0 = avant, MES = [], qualH = 0, qualMonte = -99, qualBloque = {};
function boucle(maintenant) {
  requestAnimationFrame(boucle);
  var rc = cv.getBoundingClientRect(); if (Math.abs(rc.width - W) > 1 || Math.abs(rc.height - H) > 1) taille();   // (7 déc.) le téléphone a tourné : on se recale
  nImg++; if (maintenant - t0 > 1000) { ips = Math.round(nImg * 1000 / (maintenant - t0)); nImg = 0; t0 = maintenant;
    // (v4) l'appareil n'arrive pas à suivre ? on dessine un peu moins fin (jamais pendant une pause ou un écran)
    if (S && enJeu && !pause && !document.hidden && S.etat === 'combat') {
      MES.push(ips); if (MES.length > 30) MES.shift();   // (v6) les 30 dernières secondes de combat : montrées dans le menu pause (pour savoir si ça suit)
      // (v7) pendant une grosse zone, on ne touche pas à la finesse de l'écran (c'est la vidéo qui pèse : elle a ses propres finesses) ;
      // et la finesse remonte quand ça va bien (avant : une fois baissée, elle ne remontait jamais → tout restait flou sur l'ordinateur)
      var zj = window.Monde && Monde.zoneJoue && Monde.zoneJoue();
      if (zj) { qualT = 0; qualH = 0; }
      else if (ips < 50 && QUAL > 0) { qualH = 0; if (++qualT >= 2) { if (S.reel - qualMonte < 20) qualBloque[QUAL] = true; QUAL--; qualT = 0; taille(); } }
      else { qualT = 0; if (ips >= 56 && QUAL < 2 && !qualBloque[QUAL + 1]) { if (++qualH >= 6) { QUAL++; qualH = 0; qualMonte = S.reel; taille(); } } else qualH = 0; } } }
  if (S && enJeu && !fige && !(pause && S.seul)) {
    var cible = horloge.reel0 + (maintenant - horloge.zero) / 1000, n = 0;
    while (S.reel < cible - 1e-6 && n++ < 600) {
      var dt = Math.min(0.05, cible - S.reel), kb = entreeClavier(), e = kb || {mx: joy.mx, my: joy.my};
      if (window.__pilote) e = window.__pilote(S, dt) || e;   // pour les essais : un robot peut tenir la manette
      P3.pas(S, dt, pause ? null : e);
    }
    if (S.etat === 'film' && oeil.partie !== S.partie + '|' + S.finC1) { oeil.partie = S.partie + '|' + S.finC1; cineOdette(); }   // (R, 8 déc. 22 h 35) l'œil qui se ferme, le noir, la cinématique d'Odette
    // (R, 22 h 35 : « à la fin de la cinématique, il y a de nouveau un Go. Et là, on lance le combat contre Raban ») — le bouton jaune GO (tous
    // ensemble, au « 3, 2, 1… GO ! » du Pisteur) ; le deuxième combat commence sur « Méfiez-vous du corbeau… » (majSons)
    // (R, 9 déc. 1 h 08 : « il faut aussi l'écran avec Attends tes amis ») — le même écran que l'enquête 10 entre ses phases
    if (S.etat === 'go' && !$('jaune').classList.contains('on')) montrerJaune('GO !', false, function () { P3.demarrerC2(S); caler(); }, true);
    if (S.etat === 'fini' && !finMontree) { var ev = P3.dernier(S, 'victoire', 99); if (!ev || S.reel - ev.t > 2.2) montrerFin(); }   // (v4) d'abord, il tombe
  }
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  if (S && enJeu) majSons(S);
  if (S && enJeu) Dessin.tout(ctx, S, vue, W, H, joy, dctx); else { ctx.clearRect(0, 0, W, H); Monde.rendre(null, Math.min(0.05, (maintenant - (window.__dernierMenu || maintenant)) / 1000) || 1 / 60); window.__dernierMenu = maintenant; }
  majInterface();
}
document.addEventListener('visibilitychange', function () { if (document.hidden && S && S.seul && enJeu && !pause && !finMontree) basculerPause(); });
taille();
if (window.Monde) Monde.demarrer(reglages.role);
requestAnimationFrame(boucle);

window.__p3 = {get S() { return S; }, set fige(v) { fige = v; }, P3: P3, geste: geste, vue: vue, dctx: dctx, demarrer: demarrer, reglages: reglages,
  get ips() { return ips; }, get qualite() { return QUAL; }, VERSION: VERSION, toucherAmi: function (ro) { toucherAmi(ro, cadres[ro]); }, caler: caler,
  jaune: function () { $('bJaune').dispatchEvent(new PointerEvent('pointerdown')); },
  etape: function (dt) { P3.pas(S, dt, {mx: 0, my: 0}); ctx.setTransform(DPR, 0, 0, DPR, 0, 0); Dessin.tout(ctx, S, vue, W, H, joy, dctx); }};   // pour les essais : avancer image par image
})();
