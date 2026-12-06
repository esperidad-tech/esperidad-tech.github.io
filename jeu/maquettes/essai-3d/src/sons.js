/* ======================= LES SONS DU COMBAT CONTRE L'ARMURE (phase 2) =======================
   Romain, 6 décembre, 14 h 06, après avoir joué : « Au niveau des sons, là, il y a aucun son nulle part. » ; go à 16 h 14 : « tu peux commencer
   aussi le chantier des sons ».
   Tout est fabriqué par le moteur de l'Atelier des sons du jeu (jeu/donjon/essai/sons/moteur.js : window.Moteur), sans aucun fichier, comme les
   sons du combat du Pisteur (combat-pisteur/src/son.js). Ce qu'il a demandé pour ce combat-là (26 novembre) vaut ici aussi : « pas des gros
   sons », « pas trop aigus », « un petit peu de résonance, on est dans une grande pièce », « pas des bruits en permanence ».
   - son(nom, o)        : joue un son (o : ce qui le précise — le sort, sur quoi il tape…) ;
   - sonBoucle(nom, o)  : un son qui dure tant qu'on ne l'arrête pas (le laser d'une lanterne) ; sonArret(nom) l'éteint ;
   - sonInit()          : au premier toucher (les navigateurs interdisent tout son avant) ; sonRegler(vrai ou faux) : le bouton « Son » du menu.
   SONS.joues compte chaque son demandé, même quand rien ne sort (pas de son, pas de haut-parleur) : les essais vérifient par là que chaque
   moment du combat appelle bien son son. */
import '../../../donjon/essai/sons/moteur.js';

export const SONS = { actif: true, pret: false, joues: {}, dernier: null, volume: 0.75, boucles: {} };
try { if (localStorage.getItem('brumeval-essai3d-son') === 'non') SONS.actif = false; } catch (_) {}
let AC = null, A = null, charge = null; const DERNIER = {};
const N = m => 440 * Math.pow(2, (m - 69) / 12), al = (a, b) => a + Math.random() * (b - a);

export function sonInit() {
  if (AC) { if (AC.state === 'suspended') { try { AC.resume(); } catch (_) {} } return; }
  if (!window.Moteur) return;
  try {
    AC = new (window.AudioContext || window.webkitAudioContext)(); A = window.Moteur(AC, { volume: SONS.actif ? SONS.volume : 0 }); SONS.pret = true;
    // (les cordes du luth sont calculées une fois, ici, pas au milieu du combat)
    for (const m of [50, 53, 57, 58, 60, 62, 64, 65, 67, 69, 72, 74, 76, 79, 81, 84]) A.pince(N(m), { t60: 1.4, eclat: 0.55, pos: 0.16 });
  } catch (_) { AC = null; A = null; }
}
export function sonRegler(actif) {
  SONS.actif = !!actif; try { localStorage.setItem('brumeval-essai3d-son', actif ? 'oui' : 'non'); } catch (_) {}
  if (A) A.volume.gain.setTargetAtTime(SONS.actif ? SONS.volume : 0, AC.currentTime, 0.05);
}
/* une « prise » par son : un peu de la résonance de la place (o.rev), à gauche ou à droite (o.pan) ; elle se débranche toute seule */
function prise(t, o, dure) {
  const P = A.prise(t, 1), d = A.bus(P, Object.assign({ rev: 0.22, hp: 70 }, o || {})); A.plusTard(t - AC.currentTime + (dure || 2) + 3, () => { try { P.lacher(); } catch (_) {} }); d.P = P; return d;
}
const luth = (t, m, g, d, o) => A.joue(t, A.pince(N(m), { t60: 1.4, eclat: 0.55, pos: 0.16 }), Object.assign({ g, lp: 3600 }, o || {}), d);
const br = (t, o, d) => A.bruit(t, o, d), tn = (t, o, d) => A.ton(t, o, d);
const metal = (t, f, dur, g, d, idx) => A.cloche(t, f, { d: dur, rapport: 2.76, indice: idx == null ? 1.5 : idx, g }, d);
const cloche = (t, f, dur, g, d) => A.cloche(t, f, { d: dur, rapport: 3.5, indice: 1.1, g }, d);
const coup = (t, f, dur, g, d, o) => A.choc(t, Object.assign({ f: f * 1.7, f2: f * 0.75, d: dur, g: g * 0.8, corps: 2.0, corpsF: 480, blp: 1300 }, o || {}), d);

/* ---------- les sons ----------
   (leurs forces — le « g » de chaque prise — réglées sur la mesure de outils/essai_sons.py : ce que fait le joueur s'entend nettement,
   les gros coups de Grosbec restent les plus forts, rien ne sature) */
const GAMME = { glace: [69, 72, 76, 81, 84, 81, 76, 81, 84], feu: [50, 57, 62, 65, 69, 62, 65, 69, 74, 69, 74], soin: [60, 64, 67, 72, 67, 72, 76], acide: [58, 62, 65, 69] };
const TABLE = {
  /* --- le Barde --- */
  charge(t, o) {   // il gratte son luth pendant tout le lancement : des notes qui montent, de plus en plus fort ; coupé, elles s'arrêtent net
    const D = o.d || 1.5, L = GAMME[o.q] || GAMME.glace, pas = o.q === 'feu' ? 0.27 : 0.2, d = prise(t, { rev: 0.25 }, D); charge = { d, fin: t + D };
    for (let i = 0, x = 0.02; x < D - 0.1; i++, x += pas) luth(t + x, L[i % L.length], 0.1 + 0.16 * (x / D), d);
  },
  coupe(t) { if (charge) { try { charge.d.gain.setTargetAtTime(0, t, 0.02); } catch (_) {} charge = null; }
    const d = prise(t, { g: 3.2, rev: 0.1 }, 0.4); luth(t, 52, 0.22, d, { lp: 900, d: 0.16 }); br(t, { coul: 'rose', bp: 500, bq: 1.2, env: A.perc(0.003, 0.09), g: 0.12 }, d); },
  part(t, o) { charge = null; const d = prise(t, { rev: 0.3, g: o.q === 'feu' ? 1 : o.q === 'soin' ? 1.4 : 2.2 }, 1.2);
    if (o.q === 'feu') { for (const m of [50, 57, 62]) luth(t, m, 0.3, d); br(t, { coul: 'brun', lp: 500, lp2: 2200, lpt: 0.3, env: [[0, 0], [0.05, 1], [0.45, 0]], g: 0.3 }, d); tn(t, { f: 120, f2: 70, gl: 0.3, env: A.perc(0.01, 0.35), g: 0.16, lp: 600 }, d); }
    else if (o.q === 'soin') { [72, 76, 79].forEach((m, i) => luth(t + i * 0.07, m, 0.2, d)); cloche(t + 0.1, N(84), 0.9, 0.035, d); }
    else { luth(t, o.q === 'acide' ? 65 : 81, 0.28, d); cloche(t, N(o.q === 'acide' ? 77 : 88), 0.5, 0.035, d); br(t, { hp: 2600, env: A.perc(0.004, 0.16), g: 0.035 }, d); } },
  impact(t, o) { const d = prise(t, { rev: 0.35, g: o.sur === 'cristal' ? 3.5 : o.sur === 'bulle' ? 1.8 : o.sur === 'coque' ? 1.3 : o.q === 'feu' ? 1 : 2 }, 1.2);
    if (o.sur === 'bulle') { tn(t, { f: 150, f2: 118, gl: 0.3, env: A.perc(0.004, 0.45), g: 0.2 }, d); cloche(t, 330, 0.8, 0.05, d); }
    else if (o.sur === 'coque') { coup(t, 120, 0.14, 0.3, d); br(t, { bp: 1900, bq: 2, env: A.perc(0.002, 0.12), g: 0.14 }, d); metal(t, 520, 0.4, 0.05, d); }
    else if (o.sur === 'cristal') { metal(t, 980, 0.5, 0.06, d, 1.1); br(t, { hp: 2200, env: A.perc(0.002, 0.1), g: 0.05 }, d); }
    else if (o.q === 'feu') { coup(t, 95, 0.3, 0.55, d); br(t, { coul: 'rose', lp: 1700, env: [[0, 0], [0.01, 1], [0.4, 0]], g: 0.3, rugueux: 0.6 }, d); metal(t, 240, 0.9, 0.08, d); }
    else { metal(t, 640, 0.55, 0.1, d, 1.2); coup(t, 150, 0.09, 0.2, d); br(t, { hp: 2400, env: A.perc(0.002, 0.14), g: 0.05 }, d); } },
  saut(t) { const d = prise(t, { g: 7, rev: 0.1 }, 0.3); br(t, { coul: 'rose', bp: 600, bp2: 1500, bpt: 0.16, bq: 1.1, env: A.perc(0.02, 0.17), g: 0.09 }, d); },
  atterrir(t) { const d = prise(t, { g: 2, rev: 0.15 }, 0.3); coup(t, 85, 0.1, 0.16, d); },
  blesse(t) { const d = prise(t, { rev: 0.2 }, 0.5); coup(t, 110, 0.2, 0.42, d, { corpsF: 380 }); },
  tic(t) { const d = prise(t, { g: 7, rev: 0.1 }, 0.2); br(t, { bp: 2100, bq: 1.5, env: A.perc(0.003, 0.09), g: 0.06, rugueux: 0.7 }, d); },
  soin(t) { const d = prise(t, { g: 1.8, rev: 0.35 }, 1.4); [76, 79, 84].forEach((m, i) => luth(t + i * 0.09, m, 0.16, d)); cloche(t + 0.05, N(88), 1.1, 0.03, d); },
  mort(t) { const d = prise(t, { rev: 0.45 }, 2.4); [62, 58, 53, 50].forEach((m, i) => luth(t + i * 0.3, m, 0.26, d, { lp: 1900 })); },
  releve(t) { const d = prise(t, { rev: 0.35 }, 1.4); [57, 62, 69].forEach((m, i) => luth(t + i * 0.11, m, 0.22, d)); cloche(t + 0.25, N(81), 1, 0.03, d); },
  /* --- le premier tiers --- */
  coupAnnonce(t) { const d = prise(t, { rev: 0.3 }, 1.2); tn(t, { type: 'sawtooth', f: 62, f2: 96, gl: 0.9, env: [[0, 0], [0.12, 1], [0.8, 0.8], [1.0, 0]], g: 0.15, trem: [23, 0.85], lp: 430 }, d); },
  coupImpact(t) { const d = prise(t, { rev: 0.5 }, 1.6); coup(t, 62, 0.4, 0.75, d, { blp: 700 }); br(t, { coul: 'brun', lp: 320, env: [[0, 0], [0.02, 1], [1.0, 0]], g: 0.5, trem: [9, 0.4] }, d); br(t + 0.03, { coul: 'rose', bp: 1500, bq: 0.8, env: A.perc(0.005, 0.3), g: 0.12, rugueux: 0.8 }, d); },
  cristalChute(t, o) { const d = prise(t, { g: 1.5, rev: 0.4, pan: o.pan || 0 }, 1); coup(t, 105, 0.16, 0.34, d); metal(t, al(820, 1150), 0.7, 0.06, d, 1.2); br(t, { hp: 2000, env: A.perc(0.002, 0.13), g: 0.06 }, d); },
  cristalBrise(t) { const d = prise(t, { g: 2.4, rev: 0.4 }, 1); for (let i = 0; i < 5; i++) metal(t + i * 0.035, al(1100, 2100), 0.35, 0.035, d, 1.1); br(t, { hp: 2600, env: A.perc(0.002, 0.3), g: 0.09, rugueux: 0.8 }, d); },
  vagueAnnonce(t) { const d = prise(t, { rev: 0.4 }, 1); coup(t + 0.72, 70, 0.3, 0.6, d, { blp: 800 }); tn(t, { type: 'sawtooth', f: 55, f2: 80, gl: 0.7, env: [[0, 0], [0.2, 1], [0.7, 0]], g: 0.1, trem: [20, 0.8], lp: 380 }, d); },
  vague(t) { const d = prise(t, { rev: 0.45 }, 3.4); br(t, { coul: 'brun', lp: 260, filtres: [], env: [[0, 0], [0.5, 1], [2.2, 0.8], [3.3, 0]], g: 0.5 }, d); br(t, { coul: 'rose', bp: 700, bp2: 1700, bpt: 1.4, bq: 0.7, env: [[0, 0], [0.6, 1], [2.0, 0.7], [3.1, 0]], g: 0.18, rugueux: 0.9, rugVit: 5 }, d); },
  reparateur(t) { const d = prise(t, { g: 2.6, rev: 0.25 }, 0.6); tn(t, { type: 'triangle', f: 310, f2: 420, gl: 0.08, env: A.perc(0.01, 0.1), g: 0.07, lp: 1500 }, d); tn(t + 0.14, { type: 'triangle', f: 420, f2: 350, gl: 0.08, env: A.perc(0.01, 0.12), g: 0.07, lp: 1500 }, d); },
  reparateurRayon(t) { const d = prise(t, { g: 2.4, rev: 0.3 }, 0.9); tn(t, { f: 233, env: [[0, 0], [0.15, 1], [0.8, 0]], g: 0.06, trem: [9, 0.6] }, d); },
  reparateurCasse(t) { const d = prise(t, { rev: 0.35 }, 1); coup(t, 130, 0.14, 0.35, d); metal(t, 410, 0.7, 0.09, d, 2); br(t, { bp: 1300, bq: 1.2, env: A.perc(0.003, 0.2), g: 0.14, rugueux: 0.9 }, d); },
  /* --- le deuxième tiers --- */
  main(t, o) { const d = prise(t, { rev: 0.4, g: o.q === 'glace' ? 2.5 : 1 }, 1.6);
    if (o.q === 'glace') { [72, 76, 79].forEach((m, i) => cloche(t + i * 0.22, N(m + 12), 1.1, 0.03 + 0.012 * i, d)); br(t, { hp: 3000, env: [[0, 0], [0.9, 1], [1.3, 0]], g: 0.035 }, d); }
    else { br(t, { coul: 'brun', lp: 220, lp2: 1100, lpt: 1.1, env: [[0, 0], [1.0, 1], [1.35, 0]], g: 0.3, rugueux: 0.8, rugVit: 6 }, d); tn(t, { type: 'sawtooth', f: 70, f2: 130, gl: 1.1, env: [[0, 0], [1.0, 1], [1.3, 0]], g: 0.06, lp: 500, trem: [17, 0.7] }, d); } },
  contre(t) { const d = prise(t, { g: 2, rev: 0.35 }, 1); br(t, { hp: 2300, env: [[0, 0], [0.01, 1], [0.6, 0]], g: 0.1, rugueux: 0.7 }, d); cloche(t, N(79), 0.8, 0.05, d); },
  eclate(t, o) { const d = prise(t, { rev: 0.45 }, 1.4);
    if (o.q === 'glace') { for (let i = 0; i < 6; i++) metal(t + i * 0.03, al(1200, 2300), 0.4, 0.04, d, 1.1); br(t, { hp: 2800, env: A.perc(0.002, 0.4), g: 0.14 }, d); coup(t, 140, 0.15, 0.3, d); }
    else { coup(t, 70, 0.4, 0.6, d, { blp: 800 }); br(t, { coul: 'rose', lp: 1500, env: [[0, 0], [0.01, 1], [0.7, 0]], g: 0.3, rugueux: 0.8 }, d); } },
  orbe(t) { const d = prise(t, { g: 3, rev: 0.35 }, 1); tn(t, { f: 560, f2: 240, gl: 0.4, env: [[0, 0], [0.02, 1], [0.5, 0]], g: 0.1, vib: [11, 14] }, d); },
  orbePose(t) { const d = prise(t, { g: 1.3, rev: 0.3 }, 0.8); A.tambour(t, { f: 120, d: 0.3, g: 0.2 }, d); cloche(t, 520, 0.6, 0.035, d); },
  orbePrise(t) { const d = prise(t, { g: 2.6, rev: 0.3 }, 0.8); cloche(t, N(76), 0.5, 0.05, d); cloche(t + 0.07, N(83), 0.6, 0.05, d); },
  impulsion(t) { const d = prise(t, { rev: 0.5 }, 1.6); A.tambour(t, { f: 72, d: 0.7, g: 0.5 }, d); tn(t, { f: 190, f2: 85, gl: 0.5, env: A.perc(0.006, 0.6), g: 0.2 }, d); br(t, { coul: 'rose', lp: 900, lp2: 250, lpt: 0.5, env: A.perc(0.01, 0.7), g: 0.2 }, d); },
  orbeBonne(t) { const d = prise(t, { g: 1.6, rev: 0.45 }, 1.8); [69, 74, 78, 81, 86].forEach((m, i) => { luth(t + i * 0.07, m, 0.2, d); cloche(t + i * 0.07, N(m + 12), 0.9, 0.025, d); }); },
  orbeMauvaise(t) { const d = prise(t, { rev: 0.4 }, 1.2); coup(t, 85, 0.3, 0.5, d); br(t, { coul: 'rose', lp: 2000, env: A.perc(0.005, 0.45), g: 0.25, rugueux: 0.8 }, d); },
  /* --- la bulle, le code --- */
  bulle(t) { const d = prise(t, { rev: 0.5 }, 2.6); tn(t, { f: 98, f2: 196, gl: 0.8, env: [[0, 0], [0.7, 1], [1.6, 0]], g: 0.2 }, d); cloche(t + 0.6, 392, 2.2, 0.07, d); br(t, { coul: 'rose', bp: 500, bp2: 1100, bpt: 0.8, bq: 1.4, env: [[0, 0], [0.7, 1], [1.2, 0]], g: 0.1 }, d); },
  pisteur(t) { const d = prise(t, { g: 2.4, rev: 0.5, pan: 0.5 }, 1); tn(t, { f: 980, f2: 1320, gl: 0.14, env: [[0, 0], [0.03, 1], [0.16, 0.8], [0.2, 0]], g: 0.06, vib: [6, 8] }, d); tn(t + 0.24, { f: 1180, env: [[0, 0], [0.03, 1], [0.3, 0.8], [0.4, 0]], g: 0.06, vib: [6, 10], vibRetard: 0.1 }, d); },
  touche(t) { const d = prise(t, { g: 3.5, rev: 0.05 }, 0.2); tn(t, { type: 'triangle', f: 620, env: A.perc(0.003, 0.06), g: 0.07 }, d); },
  codeFaux(t) { const d = prise(t, { g: 1.3, rev: 0.2 }, 0.6); tn(t, { type: 'sawtooth', f: 104, env: [[0, 0], [0.01, 1], [0.3, 0.8], [0.36, 0]], g: 0.14, lp: 520, trem: [26, 0.8] }, d); },
  codeBon(t) { const d = prise(t, { rev: 0.5 }, 2.2); [60, 64, 67, 72].forEach((m, i) => cloche(t + i * 0.08, N(m + 12), 1.5, 0.045, d)); for (let i = 0; i < 6; i++) metal(t + 0.3 + i * 0.03, al(1300, 2200), 0.4, 0.03, d, 1.1); br(t + 0.3, { hp: 2800, env: A.perc(0.002, 0.45), g: 0.1 }, d); },
  /* --- Grosbec se transforme --- */
  tiers2(t) { const d = prise(t, { g: 1.5, rev: 0.45 }, 1.8); br(t, { coul: 'rose', bp: 950, bp2: 320, bpt: 0.6, bq: 1.6, env: [[0, 0], [0.03, 1], [0.7, 0]], g: 0.3, rugueux: 0.9, rugVit: 7 }, d); metal(t + 0.05, 185, 1.4, 0.16, d, 2.2); br(t + 0.3, { hp: 3600, env: [[0, 0], [0.1, 1], [1.1, 0]], g: 0.045 }, d); },
  tiers3(t) { const d = prise(t, { rev: 0.5 }, 2); coup(t, 80, 0.3, 0.6, d); metal(t, 150, 1.6, 0.16, d, 2.4); tn(t + 0.1, { type: 'sawtooth', f: 85, f2: 330, gl: 0.8, env: [[0, 0], [0.5, 1], [1.0, 0]], g: 0.13, lp: 1200, trem: [31, 0.7] }, d); },
  crevasses(t) { const d = prise(t, { rev: 0.5 }, 3.6); br(t, { coul: 'brun', lp: 190, env: [[0, 0], [0.4, 1], [2.4, 0.8], [3.4, 0]], g: 0.6, trem: [7, 0.5] }, d); for (let i = 0; i < 7; i++) coup(t + 0.3 + i * al(0.2, 0.36), al(70, 130), 0.2, al(0.2, 0.4), d); },
  /* --- le troisième tiers --- */
  doigts(t) { const d = prise(t, { g: 1.6, rev: 0.4 }, 2.2); tn(t, { type: 'sawtooth', f: 78, f2: 230, gl: 1.95, env: [[0, 0], [0.2, 0.5], [1.9, 1], [2.0, 0]], g: 0.1, lp: 900, trem: [19, 0.7] }, d); br(t, { coul: 'rose', bp: 450, bp2: 2300, bpt: 1.9, bq: 2, env: [[0, 0], [1.9, 1], [2.0, 0]], g: 0.07 }, d); },
  doigtsBoum(t) { const d = prise(t, { rev: 0.5 }, 1.4); coup(t, 90, 0.3, 0.6, d); br(t, { lp: 3200, env: A.perc(0.004, 0.5), g: 0.3, rugueux: 0.9, rugVit: 8 }, d); },
  rayonCoupe(t) { const d = prise(t, { g: 6, rev: 0.3 }, 0.6); br(t, { bp: 1500, bq: 1.5, env: A.perc(0.004, 0.25), g: 0.12, rugueux: 0.9 }, d); },
  soinArmure(t) { const d = prise(t, { g: 2.6, rev: 0.4 }, 0.9); cloche(t, 392, 0.7, 0.04, d); cloche(t + 0.08, 523, 0.7, 0.03, d); },
  coqueAnnonce(t) { const d = prise(t, { g: 2.4, rev: 0.4 }, 1.2); tn(t, { type: 'sawtooth', f: 55, f2: 82, gl: 0.7, env: [[0, 0], [0.2, 1], [0.75, 0]], g: 0.1, trem: [20, 0.8], lp: 380 }, d); },
  coque(t) { const d = prise(t, { rev: 0.5 }, 1.6); coup(t, 70, 0.3, 0.6, d, { blp: 800 }); tn(t, { f: 110, f2: 220, gl: 0.35, env: [[0, 0], [0.3, 1], [1.2, 0]], g: 0.16 }, d); metal(t + 0.1, 220, 1.4, 0.1, d); },
  coqueBat(t, o) { const u = o.u || 0, d = prise(t, { g: 1.6, rev: 0.3 }, 0.6); A.tambour(t, { f: 74 + 26 * u, d: 0.28, g: 0.14 + 0.3 * u }, d); },
  coqueCasse(t) { const d = prise(t, { rev: 0.45 }, 1.4); for (let i = 0; i < 7; i++) metal(t + i * 0.03, al(900, 2000), 0.5, 0.04, d, 1.2); br(t, { hp: 2400, env: A.perc(0.002, 0.5), g: 0.14 }, d); coup(t, 130, 0.15, 0.3, d); },
  coqueExplose(t) { const d = prise(t, { rev: 0.6 }, 2.6); coup(t, 55, 0.6, 0.9, d, { blp: 600 }); br(t, { coul: 'brun', lp: 400, env: [[0, 0], [0.02, 1], [1.8, 0]], g: 0.6 }, d); br(t, { lp: 4000, env: A.perc(0.004, 0.5), g: 0.3 }, d); },
  danse(t) { const d = prise(t, { rev: 0.5 }, 2); tn(t, { f: 65, f2: 130, gl: 1.2, env: [[0, 0], [1.0, 1], [1.6, 0]], g: 0.22 }, d); br(t, { coul: 'brun', lp: 300, env: [[0, 0], [1.0, 1], [1.6, 0]], g: 0.3, trem: [8, 0.5] }, d); },
  anneaux(t) { const d = prise(t, { rev: 0.5 }, 1.4); coup(t, 72, 0.35, 0.55, d, { blp: 700 }); br(t, { coul: 'rose', lp: 1700, env: [[0, 0], [0.01, 1], [0.6, 0]], g: 0.25, rugueux: 0.9, rugVit: 7 }, d); },
  /* --- le début, la fin --- */
  combat(t) { const d = prise(t, { rev: 0.4 }, 1.6); [50, 57, 62, 69].forEach((m, i) => luth(t + i * 0.09, m, 0.24, d)); },
  fin(t) { const d = prise(t, { rev: 0.6 }, 4); coup(t, 50, 0.7, 1, d, { blp: 600 }); br(t, { coul: 'brun', lp: 420, env: [[0, 0], [0.03, 1], [2.6, 0]], g: 0.7 }, d); br(t, { lp: 4200, env: A.perc(0.004, 0.7), g: 0.3 }, d); for (let i = 0; i < 12; i++) metal(t + 0.3 + i * al(0.08, 0.2), al(160, 900), al(0.5, 1.2), al(0.03, 0.08), d, 2); },
  victoire(t) { const d = prise(t, { rev: 0.5 }, 3); [[62, 0], [66, 0.16], [69, 0.32], [74, 0.48], [78, 0.72], [81, 0.72], [74, 0.72]].forEach(([m, x]) => luth(t + x, m, 0.28, d)); cloche(t + 0.72, N(86), 2, 0.04, d); }
};
/* le plus petit écart entre deux fois le même son (plusieurs cristaux, plusieurs coups le même instant : pas de brouillard de bruit) */
const ECART = { cristalChute: 0.07, tic: 0.3, blesse: 0.12, impact: 0.05, touche: 0.03, soinArmure: 0.8, reparateur: 0.3, coqueBat: 0.12, atterrir: 0.1, anneaux: 0.3 };

export function son(nom, o) {
  SONS.joues[nom] = (SONS.joues[nom] || 0) + 1; SONS.dernier = nom;
  if (!A || !SONS.actif || !TABLE[nom]) return;
  const t = AC.currentTime + 0.012; if (DERNIER[nom] !== undefined && t - DERNIER[nom] < (ECART[nom] || 0)) return; DERNIER[nom] = t;
  try { TABLE[nom](t, o || {}); } catch (_) {}
}
/* le laser d'une lanterne : un bourdon doux qui dure (3 s de répit, tout bas ; puis plus fort, il bat : il soigne) ; sonArret l'éteint en un quart de seconde */
export function sonBoucle(nom, o) {
  SONS.joues[nom] = (SONS.joues[nom] || 0) + 1; sonArret(nom, true);
  if (!A || !SONS.actif) { SONS.boucles[nom] = { muet: true }; return; }
  try {
    const t = AC.currentTime + 0.012, D = (o && o.d) || 11, g1 = (o && o.grace) || 3, f = o && o.q === 'rouge' ? 147 : 196, d = prise(t, { rev: 0.35, pan: o && o.q === 'rouge' ? 0.45 : -0.45 }, D);
    tn(t, { f, env: [[0, 0], [0.3, 0.25], [g1, 0.3], [g1 + 0.3, 1], [D - 0.2, 1], [D, 0]], g: 0.1, trem: [5.5, 0.55] }, d);
    tn(t, { f: f * 2.005, env: [[0, 0], [0.3, 0.2], [g1, 0.25], [g1 + 0.3, 1], [D - 0.2, 1], [D, 0]], g: 0.045, trem: [5.5, 0.55] }, d);
    br(t, { coul: 'rose', bp: f * 4, bq: 6, env: [[0, 0], [g1, 0.2], [g1 + 0.3, 1], [D, 0]], g: 0.05 }, d);
    SONS.boucles[nom] = { d, fin: t + D };
  } catch (_) {}
}
export function sonArret(nom, sansCompter) {
  const B = SONS.boucles[nom]; if (!B) return; delete SONS.boucles[nom]; if (!sansCompter) SONS.joues[nom + 'Fin'] = (SONS.joues[nom + 'Fin'] || 0) + 1;
  if (B.d && AC) { try { B.d.gain.setTargetAtTime(0, AC.currentTime, 0.06); } catch (_) {} }
}
/* pour les essais : fabriquer un son « hors ligne » (rien ne sort du haut-parleur) et mesurer sa force et sa durée — outils/essai_sons.py */
export async function sonMesure(nom, o, duree) {
  const C = window.OfflineAudioContext || window.webkitOfflineAudioContext; if (!C || !window.Moteur) return null;
  const sr = 32000, ctx = new C(1, Math.ceil(sr * (duree || 4)), sr), avA = A, avAC = AC, avCh = charge, avActif = SONS.actif;
  try { AC = ctx; A = window.Moteur(ctx, { horsLigne: true, volume: SONS.volume }); SONS.actif = true;
    if (nom === 'rayon') { sonBoucle('rayon', o); delete SONS.boucles.rayon; } else TABLE[nom](0.012, o || {}); }
  finally { AC = avAC; A = avA; charge = avCh; SONS.actif = avActif; }
  const buf = await ctx.startRendering(), d = buf.getChannelData(0); let pic = 0, s2 = 0, fin = 0;
  for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > pic) pic = a; s2 += a * a; if (a > 0.003) fin = i; }
  return { pic: +pic.toFixed(3), rms: +Math.sqrt(s2 / d.length).toFixed(4), duree: +(fin / sr).toFixed(2) };
}
export const NOMS_SONS = Object.keys(TABLE);
