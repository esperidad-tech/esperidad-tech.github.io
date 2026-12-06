// VERSION 33 : vérifie les textes courts des cartes (v33/textes-courts.js) contre les règles (logic30.js). node v33/verifier-textes.js
const G = require('../logic30.js'), COURT = require('./textes-courts.js');
const MOTS = { un: 1, une: 1, deux: 2, deuxième: 2, trois: 3, troisième: 3, quatre: 4, cinq: 5, six: 6, sept: 7, huit: 8 };
// (chiffres d'un texte court qui ne sont pas écrits en chiffres ni en mots simples dans le texte long : vérifiés à la main)
const ADMIS = { 'grandv:1': ['1,5'], 'scribe:3': ['2'], 'collier:1': [], 'moisson:1': [], 'bouclier:1': [], 'bouclier:2': [], 'bouclier:3': [] };
const chiffres = t => (t.match(/\d+(?:,\d+)?/g) || []);
const longs = t => { const s = new Set(chiffres(t)); for (const m of t.toLowerCase().split(/[^a-zàâéèêîôûç]+/)) if (MOTS[m]) s.add(String(MOTS[m])); return s; };
let fautes = 0, n = 0, plusLong = 0, total = 0, totalLong = 0;
for (const [id, C] of Object.entries(G.CARDS)) {
  const niveaux = Math.min(3, C.max || 1), L = COURT[id];
  if (!L) { console.log('MANQUE', id); fautes++; continue; }
  if (id !== 'soin' && L.length !== niveaux) { console.log('NIVEAUX', id, L.length, 'au lieu de', niveaux); fautes++; }
  for (let l = 1; l <= L.length; l++) {
    const court = L[l - 1], long = C.txt(l), dans = longs(long), admis = ADMIS[id + ':' + l] || [];
    for (const c of chiffres(court)) if (!dans.has(c) && !admis.includes(c)) { console.log('CHIFFRE', id, l, c, '|', court, '|', long); fautes++; }
    n++; total += court.length; totalLong += long.length; plusLong = Math.max(plusLong, court.length);
  }
}
for (const id in COURT) if (!G.CARDS[id]) { console.log('EN TROP', id); fautes++; }
console.log(`${n} textes courts : ${Math.round(total / n)} lettres en moyenne (les longs : ${Math.round(totalLong / n)}), le plus long ${plusLong} ; ${fautes} faute(s)`);
process.exit(fautes ? 1 : 0);
