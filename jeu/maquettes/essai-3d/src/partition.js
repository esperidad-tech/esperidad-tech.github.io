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
   Le hasard vient de la date du jour : le même pour les quatre tablettes, un autre demain (Bible, § 18.27 : « le même numéro d'essai
   donne le même hasard sur les quatre tablettes »).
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
    duree: 1200                     // 20 min de partition par tiers
  };
  const jour = d => { d = d || new Date(); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); };
  function alea(n) { let a = n >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const memo = {};
  function partition(tiers, j) {
    j = j || (typeof window !== 'undefined' && window.__jourPartition) || jour(); const cle = j + ':' + tiers; if (memo[cle]) return memo[cle];
    const r = alea(j * 7 + tiers * 1013 + 17), vagues = [], danses = [];
    if (tiers === 1 || tiers === 2) { let c = R.premiers; while (c < R.duree) { const v = c + R.vague; vagues.push({ cristaux: +c.toFixed(2), vague: +v.toFixed(2), feu: +(v + R.depart).toFixed(2) }); c = v + R.ecart[0] + r() * (R.ecart[1] - R.ecart[0]); } }
    if (tiers === 3) for (let d = R.danse.premiere; d < R.duree; d += R.danse.tous) danses.push(d);
    const s = alea(j * 31 + tiers * 977 + 5), pris = [];
    const tire = () => { let x; do { x = SYMS[Math.floor(s() * SYMS.length)]; } while (pris.includes(x)); pris.push(x); return x; };
    const symboles = { barde: tire(), sage: tire(), alchimiste: tire() };
    let pisteur; do { pisteur = [0, 0, 0].map(() => SYMS[Math.floor(s() * SYMS.length)]); } while (pisteur[0] === pisteur[1] && pisteur[1] === pisteur[2]);
    return (memo[cle] = { tiers, jour: j, vagues, danses, symboles, pisteur });
  }
  /* le prochain rendez-vous d'une liste (t : l'heure depuis le GO) : celui qui tombe maintenant, ou rien ; les rendez-vous ratés de plus de R.retard sont passés */
  function echu(liste, cle, t, deja) {
    for (let i = deja; i < liste.length; i++) { const h = cle ? liste[i][cle] : liste[i]; if (t < h) return { i, pret: false }; if (t - h <= R.retard) return { i, pret: true, retard: t - h }; deja = i + 1; }
    return { i: liste.length, pret: false };
  }
  const P = { R, SYMS, jour, partition, echu, version: 1 };
  if (typeof window !== 'undefined') window.PARTITION = P;
})();
