/* (v16, R 8 déc. 12 h 40 : « que tout soit calibré et que ça soit exactement les mêmes ») — le choix du combat écrit d'avance.
   Toutes les tablettes jouent toujours la suite de P3.PARTIE_FIXE. Ce script en essaie beaucoup et garde une suite « au milieu » :
   1) bien mêlée sur les 5 premières minutes du deuxième combat (chacun crie autant ; les boules visent chacun à peu près autant ;
      les trois endroits sûrs reviennent à peu près autant) ;
   2) une durée au milieu des autres, avec un pilote « bon » et un pilote « moyen », toutes gagnées.
   node tests/calibrer.js [de=1] [a=1000] [jeux=8]                                                         */
var P3 = require('../src/regles.js');
var Pilote = require('../src/pilote.js');
var A = {}; process.argv.slice(2).forEach(function (a) { var k = a.split('='); A[k[0]] = k.length > 1 ? k[1] : true; });
var DE = +(A.de || 1), JUSQU = +(A.a || 1000), JEUX = +(A.jeux || 8), FEN = 300;
function ecartMax(o, cles) { var v = cles.map(function (k) { return o[k] || 0; }); return Math.max.apply(null, v) - Math.min.apply(null, v); }
function structure(n) {
  var su = P3.suite(n), cris = {}, boules = {}, lieux = {};
  su.infos.forEach(function (x) { if (x.tA < FEN) cris[x.donneur] = (cris[x.donneur] || 0) + 1; });
  su.megas.forEach(function (m) { if (m.tA < FEN) boules[m.cible] = (boules[m.cible] || 0) + 1; });
  su.zones.forEach(function (z) { if (z.tA < FEN) lieux[z.lieu] = (lieux[z.lieu] || 0) + 1; });
  return {cris: ecartMax(cris, P3.ROLES), boules: ecartMax(boules, P3.ROLES), lieux: ecartMax(lieux, [0, 1, 2]),
    nb: su.megas.filter(function (m) { return m.tA < FEN; }).length + '/' + su.zones.filter(function (z) { return z.tA < FEN; }).length};
}
function jouer(n, pil) {
  var T = [], gagnees = 0;
  for (var g = 0; g < JEUX; g++) {
    var S = P3.nouvelle({mode: 'seul', role: P3.ROLES[g % 4], debut: 2, robots: 0.9, partieEssai: n}, 1); S.attente = 0;
    var p = new Pilote(pil);
    while (S.T < 900 && S.reel < 2400 && S.etat === 'combat') {
      P3.pas(S, 0.05, p.manette(S));
      S.cris.forEach(function (c) { if (c.sym && S.T > c.t + 1 && P3.vivant(S)) P3.taper(S, c.de, c.sym); });
      if (!P3.vivant(S) && S.combat === 2) { if (S.coeurs > 0) { if (S.reel - S.mortReel > 1.5) P3.revivre(S); } else if (S.reel - S.mortReel > 2) { P3.recommencer(S); S.attente = 0; p = new Pilote(pil); } }
    }
    if (S.etat === 'fini') { gagnees++; T.push(S.reel); }
  }
  T.sort(function (a, b) { return a - b; });
  return {g: gagnees, med: T.length ? T[T.length >> 1] : 9999};
}
var BON = {reaction: 0.5, relais: 0.8, oubli: 0.03}, MOYEN = {reaction: 0.9, relais: 1.4, oubli: 0.12};
var cand = [];
for (var n = DE; n <= JUSQU; n++) { var s = structure(n); if (s.cris <= 1 && s.boules <= 1 && s.lieux <= 1) cand.push({n: n, s: s}); }
console.log(cand.length + ' suites bien mêlées sur ' + (JUSQU - DE + 1));
cand.forEach(function (c) { c.bon = jouer(c.n, BON); c.moyen = jouer(c.n, MOYEN); });
var ok = cand.filter(function (c) { return c.bon.g === JEUX && c.moyen.g === JEUX; });
function mediane(l) { var v = l.slice().sort(function (a, b) { return a - b; }); return v[v.length >> 1]; }
var mb = mediane(ok.map(function (c) { return c.bon.med; })), mm = mediane(ok.map(function (c) { return c.moyen.med; }));
ok.forEach(function (c) { c.dist = Math.abs(c.bon.med - mb) / mb + Math.abs(c.moyen.med - mm) / mm; });
ok.sort(function (a, b) { return a.dist - b.dist; });
console.log('toutes gagnées : ' + ok.length + ' ; durée au milieu : pilote bon ' + Math.round(mb) + ' s, moyen ' + Math.round(mm) + ' s');
ok.slice(0, 8).forEach(function (c) { console.log('  suite ' + c.n + ' : bon ' + Math.round(c.bon.med) + ' s, moyen ' + Math.round(c.moyen.med) + ' s ; boules/zones sur 5 min ' + c.s.nb + ' ; écart ' + c.dist.toFixed(3)); });
if (ok.length) console.log('→ à mettre dans PARTIE_FIXE : ' + ok[0].n);
