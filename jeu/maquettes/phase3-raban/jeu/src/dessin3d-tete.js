/* Phase 3 contre Raban (7 décembre) — ce qui se dessine PAR-DESSUS la 3D (monde.js) : les éclairs de Raban, l'attaque de chaque héros
   (la flèche de lumière du Pisteur, la fiole de l'Alchimiste, les ondes du Barde, la rune du Sage), la charge et le bouclier autour de mon héros,
   la partie de Raban qui bouge (sur la tablette qui doit la crier), le réticule, la bulle du villageois, le haut de l'écran, les étincelles.
   Repris du dessin de la version 4 (src/dessin.js de phase3-essai) ; la salle, les personnages et Raban sont maintenant en 3D. */
(function (G) {
'use strict';
var P3 = G.P3, REG = P3.REG, Eff = G.Eff, Monde = G.Monde;
var ROLES = {barde: {c: '#ff8fb3', ic: '🎻', rgb: '255,140,190'}, sage: {c: '#6cb6ff', ic: '📜', rgb: '120,190,255'}, alchimiste: {c: '#b48cff', ic: '⚗️', rgb: '190,140,255'}, pisteur: {c: '#5fcf86', ic: '🏹', rgb: '110,255,150'}};
// (C, 7 déc.) un villageois par tablette, toujours le même : Gaspard le boulanger, Mélusine la couturière, Tim, Odette
var VILLAGEOIS = {alchimiste: {ic: '🥖', c: '#e8c48a', nom: 'Gaspard'}, barde: {ic: '🧵', c: '#7fb08a', nom: 'Mélusine'}, pisteur: {ic: '🧢', c: '#9fb0c8', nom: 'Tim'}, sage: {ic: '👵', c: '#c7a6e8', nom: 'Odette'}};
var EMO = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
var K = 0.46, V = {T: 40, ox: 0, oy: 0, W: 800, H: 400};   // K : le sol vu en biais (pour le pouce : un geste vers le haut de l'écran = vers le fond de la salle)
var DESSUS = 5.6;
var TAU = Math.PI * 2;
var B = REG.grosbec;
function P(x, y, z) { var e = Monde.ecran(x, y, z || 0); return [e[0], e[1]]; }
function piedsHeros(S) { return Monde.persoPoint(S.moi, 'Spine02') || P(S.h.x, S.h.y, 1.0); }
function pointAmi(ro) { var a = SG.S.amis[ro]; return Monde.persoPoint(ro, 'Spine02') || P(a.x, a.y, 1.0); }
var SG = {S: null};
function ellSol(c, x, y, r, n) {   // un rond posé sur le sol, vu en perspective
  n = n || 40; c.beginPath();
  for (var i = 0; i <= n; i++) { var a = i / n * TAU, q = P(x + Math.cos(a) * r, y + Math.sin(a) * r, 0.02); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); }
  c.closePath();
}
