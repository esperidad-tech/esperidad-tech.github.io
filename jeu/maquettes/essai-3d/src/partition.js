/* ======================= LA PARTITION COMMUNE DES QUATRE PHASES 2 =======================
   Romain, 8 décembre, 9 h 55, à la voix : « il faut que la phase 2 du Pisteur soit reliée avec la phase 2 des autres ; il faut le même
   timer pour les flammes […] exactement le même timer » ; « dès qu'il a détruit Grosbec, tout s'arrête et tout le monde doit se
   resynchroniser : on attend que tout le monde ait tapé le code, et ils tapent sur le bouton GO en même temps » ; « je veux vraiment que
   les 4 phases 2 soient reliées ».
   Les tablettes ne se parlent pas (Bible, § 0). Elles partent ensemble — au bouton de départ, puis au GO de chaque tiers, sur le
   « 3, 2, 1… GO ! » du Pisteur — et chacune lit ici, à la même seconde, la même chose :
     - tiers 1 et 2 : quand Grosbec plante ses cristaux, puis lance sa vague de lave (chez ceux de devant), qui est aussi la nappe de feu
       dans le temple (chez le Pisteur) ;
     - tiers 3 : quand il fait danser les anneaux (chez les quatre) ;
     - les codes : le symbole de chacun des trois de devant (le Pisteur les tape à sa console) et le code du Pisteur (eux le tapent).
   L'heure : les secondes vraies depuis le GO (pas le temps du jeu, qui ralentit quand on tape un code ou quand un coup fige l'image) ;
   une tablette mise en pause retrouve la même heure en repartant.
   (v2, R 8 déc. 12 h 36 → 12 h 40, Bible § 18.43 : « que ça soit toujours le même combat, avec les mêmes attaques qui s'enchaînent, avec
   un ordre défini » ; « le côté hasard, c'est calculé à l'avance » ; « go […] que tout soit calibré et que ça soit exactement les mêmes ») :
   plus de date du jour (deux tablettes autour de minuit n'avaient pas le même combat) : la partition est TOUJOURS celle de FIXE.
   Et toutes les attaques de ceux de devant sont écrites ici, à la seconde (avant : tirées au hasard toutes les 4 s sur chaque tablette) :
     - tiers 1 : le coup de poing (gauche, droite ou centre) et les réparateurs (un ou deux) ;
     - tiers 2 : la main glacée ou brûlante, et les orbes (dorée ou rouge) ;
     - tiers 3 : les doigts d'énergie (l'éventail un peu tourné), le rayon d'une lanterne (dorée ou rouge), la coque.
   Chaque attaque a sa graine (g) : où tombent les cristaux, les rochers, l'orbe… sont tirés de cette graine, donc les mêmes partout
   (sauf ce qui vise le héros lui-même). Une tablette qui ne peut pas lancer une attaque à son heure (à terre, sous la bulle, un sort
   pas fini) a R.rattrape secondes pour le faire, puis la laisse passer ; les autres ne changent pas.
   (C) = choix de Claude, à régler en jouant. Ce fichier sert aux deux pages : essai-3d (ceux de devant) et phase2-pisteur (le Pisteur). */
(function () {
  const SYMS = ['🌙', '⭐', '☀️', '🔑', '🍄', '🐟', '🌳', '🔔', '🎩', '❤️', '🔥', '🐱'];
  const R = {
    premiers: 8,                    // (C) les premiers cristaux d'un tiers : 8 s après le GO (le tiers commence vers 2 s : la transformation)
    vague: 5,                       // (C) la vague, 5 s après ses cristaux (le temps qu'ils tombent et se plantent)
    ecart: [16, 24],                // (C) du cri d'une vague aux cristaux suivants : une vague toutes les 21 à 29 s (chez ceux de devant, à peu près comme quand
                                    //     elle était tirée au hasard), avec la place pour une à trois autres attaques entre deux
    depart: 0.78 + 0.25,            // le feu quitte le palier 1,03 s après le cri de la vague (essai-3d : PIED.frappe + 0,25 — à garder égal)
    danse: { premiere: 44, tous: 80, dure: 20 },   // (C) 3e tiers : la première vers 40 s de combat, puis 60 s après la fin de la précédente
    retard: 2.5,                    // (C) un rendez-vous manqué de plus de 2,5 s (la tablette était en pause, à terre…) : on le laisse passer
    duree: 1200,                    // 20 min de partition par tiers
    // (v2) les attaques écrites d'avance (les mêmes règles que l'ancien tirage de essai-3d/src/main.js, faites une fois pour toutes)
    rythme: 4,                      // (R) une attaque toutes les 4 s
    rattrape: 3,                    // (C) une attaque pas lancée à son heure peut partir jusqu'à 3 s après (un sort pas tout à fait fini) ; sinon elle passe
    occupe: { coup: 6, main: { glace: 14, feu: 10 } },   // (C) le temps que dure un coup de poing, une main (sa zone) : l'attaque suivante de la même sorte attend
    apresVague: 6.7,                // la vague dure 6,4 s ; la suite arrive juste après (R : « il faut enchaîner »)
    brise: 9.4,                     // les cristaux finissent de se briser 9,4 s après la vague : pas de coup de poing avant
    rep: { premier: 12, ecart: 25, seul: 2 / 3 },   // (R, C) les réparateurs : la première fois après 12 s, puis 25 s au moins entre deux ; un seul robot deux fois sur trois
    orbe: { ecart: 10 },            // (C) 10 s au moins entre deux orbes
    t3: { rayon: [13, 13, 17], coque: [17, 15, 20], danse: 20 }   // (R, C) le rayon : à 13 s, puis toutes les 13 à 17 s ; la coque : à 17 s, puis toutes les 15 à 20 s ; rien pendant les 20 s d'une danse
  };
  const FIXE = 1;   // (v2, R) toujours cette partition-là (choisie par outils/calibrer_partition.js : voir son en-tête)
  const jour = d => { d = d || new Date(); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); };
  function alea(n) { let a = n >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const memo = {};
  function partition(tiers, j) {
    j = j || (typeof window !== 'undefined' && window.__jourPartition) || FIXE; const cle = j + ':' + tiers; if (memo[cle]) return memo[cle];   // (v2 : plus de date du jour)
    const r = alea(j * 7 + tiers * 1013 + 17), vagues = [], danses = [];
    if (tiers === 1 || tiers === 2) { let c = R.premiers; while (c < R.duree) { const v = c + R.vague; vagues.push({ cristaux: +c.toFixed(2), vague: +v.toFixed(2), feu: +(v + R.depart).toFixed(2) }); c = v + R.ecart[0] + r() * (R.ecart[1] - R.ecart[0]); } }
    if (tiers === 3) for (let d = R.danse.premiere; d < R.duree; d += R.danse.tous) danses.push(d);
    const s = alea(j * 31 + tiers * 977 + 5), pris = [];
    const tire = () => { let x; do { x = SYMS[Math.floor(s() * SYMS.length)]; } while (pris.includes(x)); pris.push(x); return x; };
    const symboles = { barde: tire(), sage: tire(), alchimiste: tire() };
    let pisteur; do { pisteur = [0, 0, 0].map(() => SYMS[Math.floor(s() * SYMS.length)]); } while (pisteur[0] === pisteur[1] && pisteur[1] === pisteur[2]);
    return (memo[cle] = { tiers, jour: j, vagues, danses, symboles, pisteur, attaques: attaquesDe(tiers, j, vagues, danses) });
  }
  /* (v2) toutes les attaques de ceux de devant, à la seconde depuis le GO : [{ t, q, p, g }] (q : coup, reparateurs, main, orbe, doigts,
     rayon, coque ; p : ce qu'il faut savoir pour la lancer ; g : sa graine). Les mêmes règles que l'ancien tirage : jamais trois fois de
     suite la même ; rien de 5 s avant les cristaux jusqu'à la fin de la vague ; pas de coup de poing tant que les cristaux ne sont pas brisés. */
  function attaquesDe(tiers, j, vagues, danses) {
    const r = alea(j * 53 + tiers * 911 + 29), L = [], der = [], cotes = [], O = R.occupe;
    const pas3 = (l, x) => !(l.length >= 2 && l[l.length - 1] === x && l[l.length - 2] === x);
    const pousser = (t, q, p) => { L.push({ t: +t.toFixed(2), q, p: p || {}, g: (j * 7919 + tiers * 104729 + L.length * 15485863) >>> 0 }); der.push(q); if (der.length > 4) der.shift(); };
    if (tiers === 1 || tiers === 2) {
      let t = 2, tRep = R.rep.premier - R.rep.ecart, tOrbe = -99, finMain = -1, finCoup = -1, iv = 0;
      while (t < R.duree) {
        while (iv < vagues.length && t >= vagues[iv].vague + R.apresVague) iv++;
        const w = vagues[iv];
        if (w && t >= w.cristaux - 5) { t = w.vague + R.apresVague; continue; }   // (la place est gardée pour les cristaux et la vague)
        const brise = iv > 0 && t < vagues[iv - 1].vague + R.brise;
        const C = [];
        if (tiers === 1) {
          if (!brise && t >= finCoup && pas3(der, 'coup')) C.push(['coup', 3]);
          if (t - tRep >= R.rep.ecart && pas3(der, 'reparateurs')) C.push(['reparateurs', 2]);
        } else {
          if (t >= finMain && pas3(der, 'main')) C.push(['main', 3]);
          if (t - tOrbe >= R.orbe.ecart && pas3(der, 'orbe')) C.push(['orbe', 2]);
        }
        if (!C.length) { t += 0.25; continue; }
        let x = r() * C.reduce((s, e) => s + e[1], 0), q = C[C.length - 1][0]; for (const e of C) { x -= e[1]; if (x <= 0) { q = e[0]; break; } }
        if (q === 'coup') { const Z = ['gauche', 'centre', 'droite']; let c = Z[Math.floor(r() * 3)]; if (!pas3(cotes, c)) { const a = Z.filter(z => z !== c); c = a[Math.floor(r() * a.length)]; }
          cotes.push(c); if (cotes.length > 4) cotes.shift(); pousser(t, q, { cote: c }); finCoup = t + O.coup; }
        else if (q === 'reparateurs') { pousser(t, q, { n: r() < R.rep.seul ? 1 : 2 }); tRep = t; }
        else if (q === 'main') { const prec = [...L].reverse().find(a => a.q === 'main'); let m = r() < 0.5 ? 'glace' : 'feu'; if (prec && prec.p.m === m && r() < 0.6) m = m === 'glace' ? 'feu' : 'glace';
          pousser(t, q, { m }); finMain = t + O.main[m]; }
        else { pousser(t, q, { q: r() < 0.5 ? 'or' : 'rouge' }); tOrbe = t; }
        t += R.rythme;
      }
    } else if (tiers === 3) {
      const D = R.t3, dansLaDanse = t => danses.some(d => t >= d - 0.5 && t < d + D.danse + 3.5);   // (la danse finit un peu après ses 20 s : 3,5 s de marge)
      // (comme les anciennes horloges : celles du rayon et de la coque s'arrêtent pendant la danse et repartent après, là où elles en étaient ;
      //  avant, tout ce qui tombait dans la danse était repoussé à sa fin, et deux rayons pouvaient tomber à la même seconde)
      const reel = v => { let t = v; for (const d of danses) { if (t >= d - 0.5) t += D.danse + 4; else break; } return t; };
      const ev = [];
      for (let v = D.rayon[0]; reel(v) < R.duree; v += D.rayon[1] + r() * (D.rayon[2] - D.rayon[1])) ev.push([+reel(v).toFixed(2), 'rayon', { q: r() < 0.5 ? 'or' : 'rouge' }]);
      for (let v = D.coque[0]; reel(v) < R.duree; v += D.coque[1] + r() * (D.coque[2] - D.coque[1])) ev.push([+reel(v).toFixed(2), 'coque', {}]);
      for (let t = 2; t < R.duree; t += R.rythme) if (!dansLaDanse(t)) ev.push([t, 'doigts', { tourne: +((r() - 0.5) * 0.52).toFixed(3) }]);
      ev.sort((a, b) => a[0] - b[0]).forEach(e => pousser(e[0], e[1], e[2]));
    }
    return L;
  }
  /* le prochain rendez-vous d'une liste (t : l'heure depuis le GO) : celui qui tombe maintenant, ou rien ; les rendez-vous ratés de plus de R.retard sont passés */
  function echu(liste, cle, t, deja) {
    for (let i = deja; i < liste.length; i++) { const h = cle ? liste[i][cle] : liste[i]; if (t < h) return { i, pret: false }; if (t - h <= R.retard) return { i, pret: true, retard: t - h }; deja = i + 1; }
    return { i: liste.length, pret: false };
  }
  const P = { R, SYMS, jour, partition, echu, alea, FIXE, version: 2 };
  if (typeof window !== 'undefined') window.PARTITION = P;
  if (typeof module !== 'undefined') module.exports = P;   // (v2 : pour les essais dans node)
})();
