/* Les essais du moteur (v4), sans navigateur.
   node tests/regles.js verif            → les règles de la suite des coups et des gestes
   node tests/regles.js parties=6 [robots=0.9] [vie=normal] [eclairs2=10] [pilote=bon|moyen] [debut=2]
                                          → des parties entières en mode seul (mon héros joué par le pilote) */
var P3 = require('../src/regles.js');
var Pilote = require('../src/pilote.js');
var A = {}; process.argv.slice(2).forEach(function (a) { var k = a.split('='); A[k[0]] = k.length > 1 ? k[1] : true; });
var soucis = 0, n = 0;
function non(c, m) { n++; if (!c) { soucis++; if (soucis < 40) console.log('  ✗', m); } }

function verif() {
  [1, 47, 512, 999].forEach(function (partie) {
    var su = P3.suite(partie), su2 = JSON.parse(JSON.stringify(su));
    delete P3.__cache;
    // le hasard partagé : deux calculs, la même suite
    non(JSON.stringify(su2) === JSON.stringify(P3.suite(partie)), 'la même suite deux fois');
    // les infos : la méga attaque jamais chez celui qu'elle vise ; la partie et l'endroit sûr pour tous ; (v4) une seule info par faiblesse : la partie
    var parRef = {};
    su.infos.forEach(function (x) {
      if (x.quoi === 'mega') non(x.cible && x.donneur !== x.cible, 'une méga attaque annoncée chez celui qu\'elle vise ' + JSON.stringify(x));
      else non(x.cible === null, 'la partie et l\'endroit sûr sont pour tous');
      (parRef[x.ref] = parRef[x.ref] || {})[x.quoi] = (parRef[x.ref][x.quoi] || 0) + 1;
      non(x.tFin > x.tA, 'tFin > tA');
      non(x.quoi === 'part' || x.quoi === 'zone' || x.quoi === 'mega', 'plus d\'élément (v4)');
    });
    su.faibles.forEach(function (f) { var p = parRef[f.id]; non(p && p.part === 1 && Object.keys(p).length === 1, 'chaque faiblesse : une seule info, la partie'); });
    // chacun crie autant
    var c = P3.ROLES.map(function (r) { return su.cris[r]; });
    non(Math.max.apply(null, c) - Math.min.apply(null, c) <= 2, 'chacun crie autant ' + c);
    // sur les 6 premières minutes aussi, à peu près
    var c6 = {}; su.infos.forEach(function (x) { if (x.tA < 360) c6[x.donneur] = (c6[x.donneur] || 0) + 1; });
    var v6 = P3.ROLES.map(function (r) { return c6[r]; });
    non(Math.max.apply(null, v6) - Math.min.apply(null, v6) <= 2, 'équilibre sur 6 minutes ' + v6);
    // la faiblesse (la même pour tous) : 15 à 20 s une fois montée, 22 à 27 au début ; toujours une autre partie
    (function () {
      var l = su.faibles;
      for (var i = 1; i < l.length; i++) {
        var d = l[i].t - l[i - 1].t, T = l[i - 1].t;
        if (T < 5) non(d >= 21.9 && d <= 27.1, 'faiblesse au début ' + d);
        if (T >= 210 && T < 230 && !su.cristaux.some(function (c) { return T < c.fin && T + d > c.t0 - 6; })) non(d >= 17.8 && d <= 22.1, 'faiblesse vers 3 min 30 (v8 : 18 à 22 s) ' + d);   // (v9) sauf autour d'un cristal
        non(d >= 15 * 0.6 - 0.01, 'faiblesse jamais trop serrée ' + d);
        non(l[i].part !== l[i - 1].part, 'la faiblesse change vraiment');
        non(l[i].elem === undefined && l[i].h === undefined, 'une seule faiblesse pour toute l\'équipe, sans élément');
      }
    })();
    // (7 déc. 15 h 10) les gros sorts de Raban : un à la fois, chacun sa préparation, des éclairs entre ; rien avant 30 s, pas de boule avant 60 s
    non(su.zones[0].tA >= 30, 'pas de zone avant 30 s');
    non(su.megas[0].tP >= 60, 'pas de boule avant 60 s');
    var sorts = su.zones.map(function (z) { return {d: z.tA, f: z.tI + P3.PREPA.zone[1], z: z}; }).concat(su.megas.map(function (m) { return {d: m.tP, f: m.tI + P3.PREPA.mega[1], m: m}; })).sort(function (a, b) { return a.d - b.d; });
    for (var i = 1; i < sorts.length; i++) non(sorts[i].d >= sorts[i - 1].f + 2.4, 'deux gros sorts qui se chevauchent ' + sorts[i - 1].d + ' ' + sorts[i].d);
    su.zones.forEach(function (z) { non(Math.abs(z.tI - z.tA - P3.REG.zone.annonce) < 0.02, 'annonce de la zone'); });
    for (i = 2; i < su.megas.length; i++) non(!(su.megas[i].cible === su.megas[i - 1].cible && su.megas[i].cible === su.megas[i - 2].cible), '(v13) trois boules de suite sur le même');
    su.megas.forEach(function (m) { non(m.tI - m.tA < P3.REG.bouclier.dure - 0.1, 'le bouclier crié trop tôt : levé au cri, il ne tiendrait pas jusqu\'à l\'impact'); non(m.tI - m.tA > 4.5, 'le bouclier crié au moins 4,5 s avant (v7 : R veut 2 s de plus)'); non(Math.abs(m.tI - m.tP - P3.REG.mega.prepa) < 0.02, 'la boule se forme 5 s'); });
    var s10 = sorts.filter(function (q) { return q.d > 570 && q.d < 630; });
    non(s10.length >= 5, 'vers 10 minutes, au moins 5 gros sorts par minute (' + s10.length + ')');
  });
  // les gestes du héros
  function S0(o) { var S = P3.nouvelle(Object.assign({mode: 'quatre', role: 'sage', partieEssai: 47, debut: 2, eclairs2: 0}, o || {}), 1); S.attente = 0; return S; }
  var S = S0();
  non(!P3.lancer(S, 'feu'), 'plus de feu (v4)'); non(P3.lancer(S, 'sort'), 'on lance l\'attaque'); non(!P3.lancer(S, 'soin'), 'pas deux choses à la fois');
  P3.pas(S, 1, {mx: 1, my: 0}); non(!S.h.lance, 'bouger coupe le sort');
  S = S0(); P3.pas(S, 0.05, {mx: 1, my: 0}); non(!P3.lancer(S, 'sort'), 'on ne lance pas en courant');
  S = S0(); S.h.pv = 40; P3.lancer(S, 'soin'); for (var k = 0; k < 41; k++) P3.pas(S, 0.05, null); non(S.h.pv === 90, 'le soin rend 50 en 2 s (' + S.h.pv + ')');
  S = S0({eclairs2: 10}); S.h.pv = 40; P3.lancer(S, 'soin'); var avant = S.h.pv; for (k = 0; k < 41; k++) P3.pas(S, 0.05, null); non(!S.h.lance && S.h.pv > avant, 'les éclairs ne coupent pas le soin');
  // la partie faible fait mal ; ailleurs, ça rebondit et ça revient sur moi : 15 (le bouclier l'arrête)
  S = S0(); for (k = 0; k < 160; k++) P3.pas(S, 0.05, null);
  var f = S.faible; non(!!f, 'une faiblesse au bout de 8 s');
  P3.viser(S, f.part); P3.lancer(S, 'sort'); var b0 = S.boss; for (k = 0; k < 75; k++) P3.pas(S, 0.05, null);
  non(S.boss === b0 - 1 || S.faible !== f, 'l\'attaque sur la partie faible fait mal');
  non(S.h.pv === 100, 'et ne me coûte rien');
  S = S0(); for (k = 0; k < 160; k++) P3.pas(S, 0.05, null); f = S.faible;
  P3.viser(S, (f.part + 1) % 6); P3.lancer(S, 'sort'); b0 = S.boss; for (k = 0; k < 73; k++) P3.pas(S, 0.05, null);
  non(S.boss === b0 && S.stats.rebonds === 1, 'la mauvaise partie rebondit');
  non(S.h.pv === 100, 'le rebond n\'est pas encore revenu');
  for (k = 0; k < 14; k++) P3.pas(S, 0.05, null);
  non(S.h.pv === 85, 'le rebond revient sur moi : 15 (' + S.h.pv + ')');
  S = S0(); for (k = 0; k < 160; k++) P3.pas(S, 0.05, null); f = S.faible;
  P3.viser(S, (f.part + 2) % 6); P3.lancer(S, 'sort'); for (k = 0; k < 73; k++) P3.pas(S, 0.05, null); non(P3.bouclier(S), '(v20) le bouclier se lève quand on veut'); for (k = 0; k < 20; k++) P3.pas(S, 0.05, null);
  non(S.stats.rebonds === 1 && S.h.pv === 85, '(v20) le bouclier n\'arrête pas le rebond : seulement la boule');
  // une zone : à l'abri on vit, ailleurs on tombe, sous le bouclier on vit
  var z = P3.suite(47).zones[0];
  S = S0(); var L = P3.REG.lieux[z.lieu]; S.h.x = L.x; S.h.y = L.y + 1; while (S.T < z.tI + 0.1) P3.pas(S, 0.05, null); non(P3.vivant(S), 'à l\'abri, la zone ne fait rien');
  S = S0(); L = P3.REG.lieux[(z.lieu + 1) % 3]; S.h.x = L.x; S.h.y = L.y + 1; while (S.T < z.tI + 0.1) P3.pas(S, 0.05, null); non(!P3.vivant(S) && S.h.mort > 9, 'ailleurs, la zone tue d\'un coup');
  S = S0(); S.h.x = L.x; S.h.y = L.y + 1; while (S.T < z.tI - 1) P3.pas(S, 0.05, null); non(P3.bouclier(S), '(v20) le bouclier se lève (mais ne sert à rien contre une zone)'); while (S.T < z.tI + 0.1) P3.pas(S, 0.05, null); non(!P3.vivant(S), 'la zone tue (plus de joker)');
  // la mort dure 15 s (R, 7 déc.) ; on ne tape pas le code mort
  S = S0(); S.h.x = L.x; S.h.y = L.y + 1; while (S.T < z.tI + 0.1) P3.pas(S, 0.05, null);
  non(!P3.taper(S, 'barde', S.symboles.barde), 'on ne tape pas le code quand on est mort');
  // (v15, R) trois cœurs : on ne revient plus tout seul ; « Revivre » 1 s après la mort, là où on est ; plus de cœur : « Recommencer »
  non(S.coeurs === 2, '(v15) un cœur de moins à la mort (' + S.coeurs + ')');
  non(!P3.revivre(S), '(v15) pas de « Revivre » avant 1 s');
  for (k = 0; k < 600; k++) P3.pas(S, 0.05, null); non(!P3.vivant(S), '(v15) toujours à terre au bout de 30 s : on ne revient plus tout seul');
  var xM = S.h.x, yM = S.h.y, tM = S.T;
  non(P3.revivre(S) && P3.vivant(S) && S.h.pv === 100 && S.h.x === xM && S.h.y === yM && S.T === tM && S.h.intouchable > 0, '(v15) « Revivre » : là où on est, au moment présent, toute la vie, 3 s intouchable');
  for (k = 0; k < 2; k++) { if (k) P3.revivre(S); S.h.intouchable = 0; P3.mourir(S, 'essai'); for (var j2 = 0; j2 < 30; j2++) P3.pas(S, 0.05, null); }
  non(S.coeurs === 0 && !P3.vivant(S) && !P3.revivre(S), '(v15) trois morts : plus de cœur, plus de « Revivre » (' + S.coeurs + ')');
  S.boss = 3;
  non(P3.recommencer(S) && S.T === S.debutC2 && S.coeurs === 3 && S.boss === S.bossMax && P3.vivant(S) && S.attente > 0, '(v15) « Recommencer » : le combat depuis le début, Raban à pleine vie, trois cœurs');
  // une méga attaque sur moi : sans bouclier je tombe ; avec, non
  var m = P3.suite(47).megas.filter(function (x) { return x.cible === 'sage'; })[0];
  S = S0(); S.T = m.tA - 0.5; S.vus = {}; P3.pas(S, 0.01, null);
  S.h.x = P3.REG.lieux[0].x; S.h.y = P3.REG.lieux[0].y + 1;
  var zs = P3.suite(47).zones; // place-toi toujours à l'abri des zones pour ce test
  while (S.T < m.tI + 0.1) { zs.forEach(function (zz) { if (zz.tA <= S.T && S.T < zz.tI) { var l = P3.REG.lieux[zz.lieu]; S.h.x = l.x; S.h.y = l.y + 1; } }); P3.pas(S, 0.05, null); }
  non(!P3.vivant(S), 'la méga attaque sans bouclier tue');
  // (v20, R) le bouclier se lève quand on veut, puis recharge longtemps : levé trop tôt, il n'est plus là quand la boule arrive
  S = S0(); P3.allerC2(S, m.tA - 6); S.attente = 0; S.h.x = P3.REG.lieux[0].x; S.h.y = P3.REG.lieux[0].y + 1;
  non(P3.bouclier(S), '(v20) le bouclier se lève avant que la boule me vise');
  while (S.T < m.tA + 0.3) P3.pas(S, 0.05, null);
  non(!P3.bouclier(S) && S.h.bouclierPret > m.tI, '(v20) levé trop tôt : il recharge encore quand on crie « bouclier ! » (' + P3.rechargeBouclier(S) + ' s)');
  while (S.T < m.tI + 0.1) { zs.forEach(function (zz) { if (zz.tA <= S.T && S.T < zz.tI) { var l = P3.REG.lieux[zz.lieu]; S.h.x = l.x; S.h.y = l.y + 1; } }); P3.pas(S, 0.05, null); }
  non(!P3.vivant(S), '(v20) levé au mauvais moment : la boule tue');
  // (v20) chaque héros sa recharge : un peu moins que le plus court écart entre deux boules qui le visent (entre 20 et 60 s)
  [47, 743, 9].forEach(function (pn) { var su4 = P3.suite(pn), R4 = su4.rechargesBouclier; P3.ROLES.forEach(function (ro) {
    var t = su4.megas.filter(function (x) { return x.cible === ro && x.tI < P3.REG.bouclier.fenetre; }).map(function (x) { return x.tI; });
    var e = Infinity; for (var i = 1; i < t.length; i++) e = Math.min(e, t[i] - t[i - 1]);
    non(R4[ro] >= 20 && R4[ro] <= 60 && (e === Infinity || R4[ro] <= Math.max(20, e - 5.5)), '(v20) la recharge de ' + ro + ' (' + R4[ro] + ' s, écart ' + e + ')'); }); });
  S = S0(); P3.allerC2(S, m.tP + 0.1); S.h.x = P3.REG.lieux[0].x; S.h.y = P3.REG.lieux[0].y + 1;
  non(P3.bouclier(S), 'le bouclier se lève quand la boule me vise');
  while (S.T < m.tI + 0.1) { zs.forEach(function (zz) { if (zz.tA <= S.T && S.T < zz.tI) { var l = P3.REG.lieux[zz.lieu]; S.h.x = l.x; S.h.y = l.y + 1; } }); P3.pas(S, 0.05, null); }
  non(P3.vivant(S), 'le bouclier sauve de la boule');
  // (v13, R) jamais trois fois de suite au même endroit : zones, boules, piqués
  for (var pt = 1; pt <= 40; pt++) { var su3 = P3.suite(pt);
    for (var i3 = 2; i3 < su3.zones.length; i3++) non(!(su3.zones[i3].lieu === su3.zones[i3 - 1].lieu && su3.zones[i3].lieu === su3.zones[i3 - 2].lieu), 'trois zones de suite au même endroit (partie ' + pt + ')');
    for (i3 = 2; i3 < su3.megas.length; i3++) non(!(su3.megas[i3].cible === su3.megas[i3 - 1].cible && su3.megas[i3].cible === su3.megas[i3 - 2].cible), 'trois boules de suite sur le même (partie ' + pt + ')');
    var pq = []; su3.cristaux.forEach(function (c) { c.piques.forEach(function (p) { pq.push(p.quarts); }); });
    for (i3 = 2; i3 < pq.length; i3++) pq[i3].forEach(function (q) { non(!(pq[i3 - 1].indexOf(q) >= 0 && pq[i3 - 2].indexOf(q) >= 0), 'trois piqués de suite sur le même quart (partie ' + pt + ')'); });
  }
  // « On reprend » : le dernier point de reprise, la vie de Grosbec gardée
  S = S0(); S.T = 45; S.boss = 7; S.h.mort = 5; P3.reprendre(S); non(S.T === 30 && S.boss === 7 && P3.vivant(S) && S.h.pv === 100, 'On reprend : 30 s, Grosbec gardé, vivant');   // (v21 : à 60 s, le premier cristal)   // (v9 : 90 s tombe dans le premier cristal)
  non(P3.pointDeReprise(29.9) === 0 && P3.pointDeReprise(30) === 30, 'les points de reprise');
  // le code : le mien se met tout seul ; trois à taper ; un faux ne passe pas
  S = S0(); S.boss = 0;
  non(!P3.taper(S, 'barde', '❌'), 'un faux symbole'); ['barde', 'pisteur'].forEach(function (r) { P3.taper(S, r, S.symboles[r]); });
  non(!P3.victoire(S), 'pas encore'); P3.taper(S, 'alchimiste', S.symboles.alchimiste); non(P3.victoire(S) && S.etat === 'fini', 'la victoire');
  S = S0(); ['barde', 'pisteur', 'alchimiste'].forEach(function (r) { P3.taper(S, r, S.symboles[r]); }); non(S.etat === 'combat', 'les trois tapés, mon boss vivant : pas encore');
  S.boss = 1; S.faible = {id: -1, part: S.cible}; S.tirs.push({quoi: 'sort', part: S.cible, x: S.h.x, y: S.h.y, t: P3.REG.sort.vol - 0.01}); P3.pas(S, 0.05, null); non(S.etat === 'fini', 'mon boss tombe après les trois symboles : la victoire tout de suite');
  // le premier combat : une minute, le tambour, tout le monde tombe, le film, le bouton jaune
  S = P3.nouvelle({mode: 'quatre', role: 'pisteur', partieEssai: 3, debut: 1}, 1);
  non(!P3.bouclier(S), 'pas de bouclier au premier combat');
  for (k = 0; k < 2000 && S.etat === 'combat'; k++) P3.pas(S, 0.05, null);
  non(S.etat === 'film' && S.T >= 70 && S.T < 72, 'le film arrive après 70 s (' + S.T + ')');
  for (k = 0; k < 200; k++) P3.pas(S, 0.05, null); non(S.etat === 'go' && P3.demarrerC2(S) && S.combat === 2, 'le bouton jaune lance le deuxième combat');
  // (v4) la partie faible : sur une seule tablette, jamais dans une bulle ; en mode seul, la toucher la crie aux robots
  var vuPart = 0, bullePart = 0;
  [5, 6, 8].forEach(function (g) {
    var S3 = P3.nouvelle({mode: 'seul', role: P3.ROLES[g % 4], debut: 2, robots: 1, partieEssai: g || 1}, g); S3.attente = 0;
    while (S3.T < 300) {   // (v20) les cristaux prennent la moitié du combat
      P3.pas(S3, 0.05, null); if (P3.peutRevivre(S3)) { S3.coeurs = 3; P3.revivre(S3); } var pm = P3.partMontree(S3);   // (v15) il « revit » (sinon, immobile, il reste à terre)
      if (S3.bulle && S3.bulle.type === 'villageois' && S3.bulle.x.quoi === 'part') bullePart++;
      if (pm && !S3.relais[pm.ref + 'part'] && P3.vivant(S3)) {
        vuPart++;
        var ami = Object.keys(S3.amis)[0], avant = S3.amis[ami].sait[pm.ref + 'part'];
        P3.viser(S3, (pm.val + 1) % 6); non(!S3.relais[pm.ref + 'part'], 'toucher une autre partie ne crie rien');
        P3.viser(S3, pm.val); non(S3.relais[pm.ref + 'part'] && S3.amis[ami].sait[pm.ref + 'part'] !== undefined && avant === undefined && S3.cible === pm.val, 'toucher la partie qui bouge : je vise et je la crie à tous les robots');
      }
    }
  });
  non(vuPart >= 3 && bullePart === 0, 'la partie faible se montre sur Grosbec, jamais dans une bulle (' + vuPart + ' fois)');
  // mode seul : la méga attaque pour un robot, relayée en touchant son portrait (seulement celle que montre la bulle)
  S = P3.nouvelle({mode: 'seul', role: 'barde', debut: 3, robots: 1, partieEssai: 9}, 9); S.attente = 0;
  while (S.T < 600 && !(S.bulle && S.bulle.type === 'villageois' && S.bulle.x.cible)) { P3.pas(S, 0.05, null); if (P3.peutRevivre(S)) { S.coeurs = 3; P3.revivre(S); } }   // (v18) immobile, il tombe : il « revit »
  var bu = S.bulle, autre = P3.ROLES.filter(function (r) { return r !== 'barde' && r !== (bu && bu.x.cible); })[0];
  non(!!bu && !P3.relayer(S, autre), 'on ne relaie pas à quelqu\'un d\'autre que celui de la bulle');
  non(!!bu && P3.aRelayer(S, bu.x.cible) && P3.relayer(S, bu.x.cible) && !P3.aRelayer(S, bu.x.cible), 'je relaie l\'info de la bulle à son ami');
  // (v3) une seule bulle à la fois : l'endroit sûr passe avant tout et ne reste jamais après la frappe
  [3, 7, 11].forEach(function (g) {
    var S2 = P3.nouvelle({mode: 'seul', role: P3.ROLES[g % 4], debut: 3, robots: 1, partieEssai: g || 1}, g); S2.attente = 0;
    var p2 = new Pilote({}), apres = 0, zonesVues = {}, retard = [], T0 = S2.T;   // (la partie commence en route : une zone déjà annoncée compte depuis le départ)
    while (S2.T < 420) {
      P3.pas(S2, 0.05, p2.manette(S2));
      var b2 = S2.bulle;
      if (!P3.vivant(S2)) P3.suite(S2.partie).zones.forEach(function (z) { if (z.tA <= S2.T && S2.T < z.tI) zonesVues[z.id] = 1; });   // mort pendant l'annonce : pas compté
      if (b2 && b2.x && b2.x.quoi === 'zone') { if (S2.T >= b2.x.tFin) apres++; if (!zonesVues[b2.x.ref]) { zonesVues[b2.x.ref] = 1; retard.push(S2.T - Math.max(b2.x.tA, T0)); } }
      // une zone que mon villageois montre est à l'écran (sauf si je suis mort)
      var zv = P3.mesInfos(S2).filter(function (x) { return x.quoi === 'zone' && S2.T > x.tA + 0.06 && !S2.relais[x.ref + 'zone']; })[0];
      if (zv && P3.vivant(S2)) non(b2 && b2.x && b2.x.ref === zv.ref, 'mon villageois montre l\'endroit sûr : il prend la bulle tout de suite');
    }
    non(apres === 0, 'l\'endroit sûr ne reste jamais après la frappe (' + apres + ')');
    var m = retard.length ? Math.max.apply(null, retard) : 0;
    non(m < 2.2, 'l\'endroit sûr arrive à l\'écran moins de 2,2 s après l\'annonce (le plus long : ' + m.toFixed(2) + ' s)');
  });
  // (v9) LE CRISTAL : quatre fois, chacun une fois ; rien d'autre pendant ; le corbeau ; le prisonnier ; les coups sur le cristal
  [1, 47, 512, 999].forEach(function (partie) {
    var su = P3.suite(partie), K = P3.REG.cristal, cr = su.cristaux;
    non(cr.length === 4, 'quatre cristaux');
    non(cr.map(function (c) { return c.prisonnier; }).sort().join() === P3.ROLES.slice().sort().join(), 'chaque héros enfermé une fois');
    var dans = function (a, b) { return cr.some(function (c) { return b > c.t0 && a < c.fin; }); };
    non(!su.zones.some(function (z) { return dans(z.tA, z.tI + 1.2); }), 'pas de grosse zone pendant un cristal');
    non(!su.megas.some(function (m) { return dans(m.tP, m.tI + 0.8); }), 'pas de boule pendant un cristal');
    non(!su.faibles.some(function (f) { return dans(f.t, f.t + 0.01); }), 'pas de nouvelle faiblesse pendant un cristal');
    cr.forEach(function (c, i) {
      non(Math.abs(c.casse - c.t0 - K.prise - K.tenu) < 0.02, 'le cristal tient ' + K.tenu + ' s');
      non(c.piques.length === K.piques, 'quatre piqués');
      non(c.piques.filter(function (p) { return p.quarts.length === 2; }).length === K.doubles[i], 'les dédoublements : ' + K.doubles[i]);
      c.piques.forEach(function (p) { non(p.tA >= c.tenu && p.tI <= c.casse - 1, 'les piqués pendant que le cristal tient'); non(Math.abs(p.tI - p.tA - K.annonce) < 0.02, '4 s pour crier et courir');
        non(p.quarts.length === 1 || p.quarts[0] !== p.quarts[1], 'deux quarts différents'); });
      for (var j = 1; j < c.piques.length; j++) non(c.piques[j].tA >= c.piques[j - 1].tI + 0.25, 'un piqué à la fois');   // (v20, R : le rond suivant tout de suite, 0,3 s après la frappe)
      if (i) non(c.t0 > cr[i - 1].fin + 15, 'du temps entre deux cristaux');   // (v18, R : un cristal toutes les 1 min 15 ; il dure ~47 s : 18 s au moins entre deux)
    });
    non(!P3.fenetreCristal(su, P3.pointDeReprise(cr[1].t0 + 10, su), 1, 0), 'la reprise ne tombe jamais au milieu d\'un cristal');
  });
  non(P3.quartDe(8, 5) === 0 && P3.quartDe(16, 5) === 1 && P3.quartDe(16, 13) === 2 && P3.quartDe(9, 13) === 3, 'les quatre quarts');
  non(P3.dansPique(14.4, 5.7, [0]) && !P3.dansPique(14.6, 5.7, [0]) && P3.dansPique(6, 1.3, [0]) && P3.dansPique(12, 10.2, [0]) && !P3.dansPique(17, 14, [0]), 'le rond de la lanterne : tout le quart, et il déborde');
  (function () {   // (v12) chaque rond couvre tout le sol de son quart
    var trou = 0; for (var x = 5; x < 22; x += 0.25) for (var y = 1; y < 17; y += 0.25) { if (!P3.dansSol || !P3.dansSol(x, y)) continue; if (!P3.dansRond(x, y, P3.quartDe(x, y))) trou++; }
    non(trou === 0, 'les ronds couvrent tout leur quart (' + trou + ' trous)');
  })();
  (function () {
    var su = P3.suite(47), c = su.cristaux[0], p = c.piques[0], q = p.quarts[0];
    var moi = P3.ROLES.filter(function (r) { return r !== c.prisonnier; })[0];
    var C = Pilote.CENTRES;
    // le prisonnier : enfermé au centre, rien ne le touche, il ne peut rien faire ; libre quand le cristal éclate
    function vers(S, T) { P3.allerC2(S, Math.min(T, c.t0 - 0.2)); S.attente = 0; while (S.T < T) P3.pas(S, 0.05, null); return S; }
    var S = vers(S0({role: c.prisonnier, eclairs2: 10}), c.t0 - 1);
    while (S.T < c.t0 + 2) P3.pas(S, 0.05, {mx: 1, my: 0});
    non(S.h.prison && S.h.x === K0().centre.x && S.h.y === K0().centre.y, 'le prisonnier est au centre, dans le cristal');
    non(!P3.lancer(S, 'sort') && !P3.sauter(S, 1, 0) && !P3.bouclier(S), 'enfermé : ni sort, ni saut, ni bouclier');
    while (S.T < p.tI + 0.1) P3.pas(S, 0.05, null); non(S.h.pv === 100, 'le corbeau ne touche pas le prisonnier');
    while (S.T < c.casse + 0.1) P3.pas(S, 0.05, null); non(!S.h.prison && P3.vivant(S) && Math.abs(S.h.y - K0().sortie.y) < 0.6, 'le cristal éclate : il est libre');
    // les autres : selon la distance (v19) ; pas d'éclairs pendant le cristal
    S = vers(S0({role: moi, eclairs2: 10}), c.t0 - 0.2);
    var ailleurs = [0, 1, 2, 3].filter(function (x) { return p.quarts.indexOf(x) < 0; })[0];
    S.h.x = C[ailleurs][0]; S.h.y = C[ailleurs][1]; var pv0 = S.h.pv;
    while (S.T < p.tA) P3.pas(S, 0.05, null); non(S.h.pv === pv0, 'pas d\'éclairs pendant le cristal (' + pv0 + ' → ' + S.h.pv + ')');
    S.h.x = p.x; S.h.y = p.y; while (S.T < p.tI + 0.1) P3.pas(S, 0.05, null);
    non(!P3.vivant(S) && S.h.pv === 0, '(v19, R) sous le corbeau : 100, on tombe (' + S.h.pv + ')');
    // (v19, R) plus on s'éloigne de là où il se pose, moins ça fait mal : 100, 75, 50, 25, rien
    // (v23) les paliers de REG (4 / 7 / 9 / 11 m) ; l'endroit le plus sûr (plusSur) ; à mi-chemin du rond de 50 : 50
    var PL = P3.REG.cristal.paliers, mil = function (i) { return i ? (PL[i - 1][0] + PL[i][0]) / 2 : PL[0][0] / 2; };
    non(P3.degatsCorbeau(p.x + mil(0), p.y, p) === 100 && P3.degatsCorbeau(p.x + mil(1), p.y, p) === 75 && P3.degatsCorbeau(p.x, p.y + mil(2), p) === 50 && P3.degatsCorbeau(p.x - mil(3), p.y, p) === 25 && P3.degatsCorbeau(p.x + PL[3][0] + 1, p.y, p) === 0, '(v23) les paliers : 100, 75, 50, 25, 0');
    var sur = P3.plusSur(p), dSur = P3.degatsCorbeau(sur[0], sur[1], p), mi = null;
    for (var gx = 3; gx < 23 && !mi; gx += 0.25) for (var gy = 4; gy < 18; gy += 0.25) { var dd = Math.hypot(gx - p.x, gy - p.y); if (P3.dansSol(gx, gy) && dd > mil(2) - 0.4 && dd < mil(2) + 0.4) { mi = [gx, gy]; break; } }
    S = vers(S0({role: moi, eclairs2: 0}), p.tA - 0.1); S.h.x = sur[0]; S.h.y = sur[1];
    while (S.T < p.tI + 0.1) P3.pas(S, 0.05, null); non(S.h.pv === 100 - dSur && dSur <= 25, '(v23) à l\'endroit le plus sûr : ' + dSur + ' (' + S.h.pv + ')');
    S = vers(S0({role: moi, eclairs2: 0}), p.tA - 0.1); S.h.x = mi[0]; S.h.y = mi[1];
    while (S.T < p.tI + 0.1) P3.pas(S, 0.05, null); non(S.h.pv === 50 && P3.vivant(S), '(v23) dans le rond de 50 : 50 (' + S.h.pv + ')');
    S = vers(S0({role: moi, eclairs2: 0}), p.tA - 0.1); S.h.x = p.x; S.h.y = p.y;
    while (S.T < p.tI - 1) P3.pas(S, 0.05, null); non(P3.bouclier(S), '(v20) le bouclier se lève (mais ne sert à rien contre le corbeau)'); while (S.T < p.tI + 0.1) P3.pas(S, 0.05, null); non(!P3.vivant(S), '(v13, R) le corbeau tue d\'un coup : le bouclier ne sert que contre la boule');
    // un sort qui touche le cristal compte, quelle que soit la partie visée
    S = vers(S0({role: moi, eclairs2: 0}), c.tenu + 0.2); S.h.x = C[ailleurs][0]; S.h.y = C[ailleurs][1];
    var b0 = S.boss; P3.viser(S, 0); non(P3.lancer(S, 'sort'), 'on tire sur le cristal'); for (var k = 0; k < 75; k++) P3.pas(S, 0.05, null);
    non(S.boss === b0 - 1 && S.stats.rebonds === 0, 'un sort sur le cristal = un coup juste sur Raban');
    // mode seul : enfermé, je crie en touchant le quart qui s'allume
    var S4 = P3.nouvelle({mode: 'seul', role: c.prisonnier, debut: 2, robots: 1, partieEssai: 47}, 47); vers(S4, p.tA + 0.2);
    non(!P3.crierCorbeau(S4, C[ailleurs][0], C[ailleurs][1]) && P3.crierCorbeau(S4, C[q][0], C[q][1]), 'mode seul : toucher le bon quart le crie aux robots');
  })();
  // (v9) des parties entières : le cristal ne bloque rien (les quatre passent, les parties se gagnent)
  // (v16, R 8 déc. 12 h 40) toujours le même combat : quel que soit le héros, le mode ou l'heure, la même suite et les mêmes symboles
  (function () {
    var a = P3.nouvelle({mode: 'quatre', role: 'barde', debut: 2}, 7), b = P3.nouvelle({mode: 'quatre', role: 'pisteur', debut: 2, partie: 47}, 999),
        c = P3.nouvelle({mode: 'seul', role: 'sage', debut: 1}, 12345);
    non(a.partie === P3.PARTIE_FIXE && b.partie === P3.PARTIE_FIXE && c.partie === P3.PARTIE_FIXE, '(v16) toujours la suite fixe');
    non(JSON.stringify(a.su) === JSON.stringify(b.su) && JSON.stringify(a.su) === JSON.stringify(c.su), '(v16) la même suite partout');
    non(JSON.stringify(a.symboles) === JSON.stringify(c.symboles), '(v16) les mêmes symboles partout');
    // « Recommencer » rejoue exactement le même combat, jusqu'au hasard local (la main des éclairs, les robots)
    var d = P3.nouvelle({mode: 'seul', role: 'alchimiste', debut: 2}, 1); d.attente = 0;
    var x = [d.rnd(), d.rnd(), d.rnd()];
    for (var i = 0; i < 400; i++) P3.pas(d, 0.05, {});
    P3.recommencer(d); var y = [d.rnd(), d.rnd(), d.rnd()];
    var e = P3.nouvelle({mode: 'seul', role: 'alchimiste', debut: 2}, 2); var z = [e.rnd(), e.rnd(), e.rnd()];
    non(JSON.stringify(x) === JSON.stringify(y) && JSON.stringify(x) === JSON.stringify(z), '(v16) « Recommencer » et une nouvelle partie : le même hasard local');
  })();
  console.log(n + ' vérifications, ' + soucis + ' souci(s)');
}
function K0() { return P3.REG.cristal; }

function parties() {
  var N = +(A.parties || 6), res = [];
  var pil = {bon: {reaction: 0.5, relais: 0.8, oubli: 0.03}, moyen: {reaction: 0.9, relais: 1.4, oubli: 0.12}}[A.pilote || 'bon'];
  for (var g = 0; g < N; g++) {
    var S = P3.nouvelle({mode: 'seul', role: P3.ROLES[g % 4], debut: +(A.debut || 2), robots: +(A.robots || 0.9), vie: A.vie || 'normal', eclairs2: +(A.eclairs2 || 10), recharge: +(A.recharge || 10), partieEssai: A.varie ? 100 + g : 0}, 100 + g);   // (v16) le combat fixe ; varie=1 : 40 combats différents comme avant
    S.attente = 0;
    var p = new Pilote(pil), tue = 0, tousMorts = 0;
    while (S.T < 900 && S.reel < 2400 && S.etat === 'combat') {   // (v15) S.reel : « Recommencer » remet S.T au début
      var e = p.manette(S); P3.pas(S, 0.05, e);
      // les symboles : le pilote tape ceux qu'on lui crie
      S.cris.forEach(function (c) { if (c.sym && S.T > c.t + 1 && P3.vivant(S)) P3.taper(S, c.de, c.sym); });
      var morts = (P3.vivant(S) ? 0 : 1) + Object.keys(S.amis).filter(function (r) { return S.amis[r].mort > 0; }).length;
      // (v15) le pilote touche « Revivre » au bout d'une seconde et demie ; plus de cœur : « Recommencer » (en mode seul, les robots repartent avec lui)
      if (!P3.vivant(S) && S.combat === 2) { if (S.coeurs > 0) { if (S.reel - S.mortReel > 1.5) P3.revivre(S); } else if (S.reel - S.mortReel > 2) { tousMorts++; P3.recommencer(S); S.attente = 0; p = new Pilote(pil); } }
    }
    var bosses = Object.keys(S.amis).map(function (r) { return S.amis[r].boss; });
    res.push({fini: S.etat === 'fini', T: S.T, st: S.stats, bosses: bosses, tousMorts: tousMorts});
  }
  res.forEach(function (r, i) {
    var s = r.st;
    console.log('partie ' + (i + 1) + ' : ' + (r.fini ? 'gagnée en ' + Math.round(r.T) + ' s' : 'pas finie (' + Math.round(r.T) + ' s)') + ' ; mon symbole à ' + (s.symboleT ? Math.round(s.symboleT) : '—') +
      ' s ; morts ' + s.morts + ' (zones ' + s.zonesRatees + '/' + s.zones + ', méga ' + s.megasRatees + '/' + s.megas + ') ; attaques ' + s.justes + ' justes / ' + s.rebonds + ' rebonds (' + (s.retours || 0) + ' revenus) ; soins ' + s.soins + ' ; recommencé ' + r.tousMorts + ' ; robots ' + r.bosses.join(','));
  });
  var gg = res.filter(function (r) { return r.fini; });
  console.log('gagnées ' + gg.length + ' sur ' + N + (gg.length ? ', en moyenne ' + Math.round(gg.reduce(function (a, r) { return a + r.T; }, 0) / gg.length) + ' s' : ''));
}
if (A.verif) { verif(); process.exitCode = soucis ? 1 : 0; } else parties();
