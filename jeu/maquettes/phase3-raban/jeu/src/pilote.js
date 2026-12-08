/* Un pilote automatique pour MON héros (les essais seulement : node tests/regles.js, et window.__pilote dans la page).
   Il « entend » les bulles des robots (S.cris) comme un joueur, relaie ce que montre son villageois un peu après,
   court à l'endroit sûr, lève le bouclier quand on le lui crie, se soigne quand il est bas.
   (v4) Il ne tape que quand il connaît la partie faible : quand il la voit bouger sur Grosbec (il la touche : ça la crie aux robots),
   ou quand un robot la lui crie ; dès qu'une attaque rebondit, il l'oublie ; au bout de 10 s sans rien savoir, il tente au hasard. */
(function (G) {
'use strict';
var P3 = G.P3;
function Pilote(o) {
  o = o || {};
  this.reaction = o.reaction || 0.6;      // le temps pour comprendre une bulle ou un cri
  this.relaisDelai = o.relais || 1.0;     // le temps pour voir la partie bouger, ou lire sa bulle, et toucher
  this.oubli = o.oubli || 0;              // la chance de rater une bulle
  this.sait = {}; this.but = null; this.r = Math.random; this.connue = false; this.rebonds = 0; this.depuis = 0;
}
Pilote.prototype.manette = function (S) {
  var h = S.h, P = P3, REG = P.REG, T = S.T, self = this;
  if (S.etat !== 'combat' || S.attente > 0 || !P.vivant(S)) return {mx: 0, my: 0};
  if (S.stats.rebonds > this.rebonds) { this.rebonds = S.stats.rebonds; this.connue = false; this.depuis = T; }   // ça a rebondi : la faiblesse a changé
  // (v4) la partie qui bouge sur MON Grosbec : je la touche (je vise, et je la crie)
  var pm = P.partMontree(S);
  if (pm && T >= pm.tA + this.relaisDelai && !this.sait['p' + pm.ref]) {
    this.sait['p' + pm.ref] = 1;
    if (this.r() >= this.oubli) { P.viser(S, pm.val); this.connue = true; }
  }
  // (v9) enfermé dans le cristal : il regarde où le corbeau va piquer et le « crie » (il touche le quart qui s'allume)
  if (P.enPrison(S)) {
    var pv = P.piqueVu(S.cristal, T);
    if (pv && T >= pv.tA + this.relaisDelai && !this.sait['k' + pv.id]) { this.sait['k' + pv.id] = 1; if (this.r() >= this.oubli) pv.quarts.forEach(function (q) { var c = Pilote.CENTRES[q]; P.crierCorbeau(S, c[0], c[1]); }); }
    return {mx: 0, my: 0};
  }
  // (v3) il ne voit qu'une bulle à la fois, comme le joueur
  var bu = S.bulle;
  if (bu && T >= bu.debut + (bu.type === 'ami' ? this.reaction : this.relaisDelai) && !this.sait[bu.cle]) {
    this.sait[bu.cle] = 1;
    if (this.r() >= this.oubli) {
      var x = bu.x;
      if (bu.type === 'ami' && x) {
        if (x.quoi === 'corbeau') {   // (v9) fuir le quart crié ; (v19) les dégâts baissent avec la distance : le coin le plus loin du ou des quarts criés
          var mx0 = 0, my0 = 0; x.val.forEach(function (q) { mx0 += Pilote.CENTRES[q][0] / x.val.length; my0 += Pilote.CENTRES[q][1] / x.val.length; });
          if (x.centre) { mx0 = 12; my0 = 8.5; }   // (v20) « loin du centre ! »
          var qq = [0, 1, 2, 3].filter(function (q) { return x.val.indexOf(q) < 0; }).sort(function (a, b) { return Math.hypot(Pilote.COINS[b][0] - mx0, Pilote.COINS[b][1] - my0) - Math.hypot(Pilote.COINS[a][0] - mx0, Pilote.COINS[a][1] - my0); })[0];
          if (qq === undefined) qq = 0;
          this.but = {x: Pilote.COINS[qq][0], y: Pilote.COINS[qq][1], fin: x.tFin + 0.2}; }
        else if (x.quoi === 'zone') this.but = {lieu: x.val, fin: T + 6};
        else if (x.quoi === 'mega') P.bouclier(S);
        else if (x.quoi === 'part') { P.viser(S, x.val); this.connue = true; }
      } else if (bu.type === 'villageois') {
        if (x.quoi === 'zone') { this.but = {lieu: x.val, fin: T + 6}; P.relayerZone(S); }
        else P.relayer(S, x.cible);
      }
    }
  }
  // courir à l'endroit sûr
  if (this.but && T < this.but.fin) {
    var l = this.but.lieu !== undefined ? {x: REG.lieux[this.but.lieu].x, y: REG.lieux[this.but.lieu].y + 0.8} : this.but, dx = l.x - h.x, dy = l.y - h.y, d = Math.hypot(dx, dy);
    if (d > 0.5) { if (d > 2.5 && h.sautT <= 0) P.sauter(S, dx / d, dy / d); return {mx: dx / d, my: dy / d}; }
  } else this.but = null;
  // se soigner, ou taper
  if (!h.lance) {
    if (h.pv <= 50) P.lancer(S, 'soin');
    else if (S.combat === 1) { if (h.pv > 75 && this.r() < 0.02) P.lancer(S, 'sort'); }
    else if (S.boss > 0 && S.cristal && T < S.cristal.casse) P.lancer(S, 'sort');   // (v9) pendant un cristal : tout coup sur le cristal compte
    else if (S.boss > 0) {
      if (!this.connue && T - this.depuis > 10) { P.viser(S, Math.floor(this.r() * 6)); this.connue = true; }   // il tente au hasard
      if (this.connue) P.lancer(S, 'sort');
    }
  }
  return {mx: 0, my: 0};
};
Pilote.CENTRES = [[8.8, 5.2], [17.5, 5.0], [15.0, 13.2], [10.4, 12.8]];
Pilote.COINS = [[6.6, 6.4], [20.4, 6.4], [19.2, 16.0], [8.2, 15.8]];   // (v23) le fond fermé, le potager ouvert   // (v19) un coin de chaque quart, le plus loin possible du milieu (là où on fuit le corbeau)   // (v9) le milieu de chaque quart, loin des bords (lanterne, statue, fontaine, arbre)
G.Pilote = Pilote;
if (typeof module !== 'undefined') module.exports = Pilote;
})(typeof window !== 'undefined' ? window : globalThis);
