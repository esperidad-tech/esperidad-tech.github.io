/* ======================= LES SONS DU COMBAT CONTRE L'ARMURE (phase 2) =======================
   Romain, 6 décembre, 14 h 06, après avoir joué : « Au niveau des sons, là, il y a aucun son nulle part. » ; go à 16 h 14 : « tu peux commencer
   aussi le chantier des sons ».
   Tout est fabriqué par le moteur de l'Atelier des sons du jeu (jeu/donjon/essai/sons/moteur.js : window.Moteur), sans aucun fichier, comme les
   sons du combat du Pisteur (combat-pisteur/src/son.js). Ce qu'il a demandé pour ce combat-là (26 novembre) vaut ici aussi : « pas des gros
   sons », « pas trop aigus », « un petit peu de résonance, on est dans une grande pièce », « pas des bruits en permanence ».
   - son(nom, o)        : joue un son (o : ce qui le précise — le sort, sur quoi il tape…) ;
   - sonBoucle(nom, o)  : un son qui dure tant qu'on ne l'arrête pas (le laser d'une lanterne) ; sonArret(nom) l'éteint ;
   - sonInit()          : au premier toucher (les navigateurs interdisent tout son avant) ; sonRegler(vrai ou faux) : le bouton « Son » du menu.
   LES VRAIS SONS (Romain, 7 décembre, 11 h 02 : « c'est pas des sons assez réalistes […] des petits sons un peu ridicules […] je veux des sons
   un peu épiques […] des sons pour tout […] Le son, c'est très très important ») : 64 sons faits sur Higgsfield (Mirelo, d'après une phrase
   chacun : origine/sons-higgsfield/textes-des-sons.json), préparés par outils/preparer_sons.py (site/sons/) et chargés après le premier
   toucher. Chaque moment du combat joue le sien (VRAIS) ; tant qu'ils ne sont pas arrivés, ou s'il en manque un, le son fabriqué d'avant.
   Restent fabriqués : les touches du code, le signal du Pisteur, et le luth du Barde, refait en ACCORDS (Romain : « il faut que ce soit
   plus des accords, pas juste des notes […] quand on sent que le sort est prêt à partir, un accord final »).
   SONS.joues compte chaque son demandé, même quand rien ne sort (pas de son, pas de haut-parleur) : les essais vérifient par là que chaque
   moment du combat appelle bien son son. */
import '../../../donjon/essai/sons/moteur.js';

export const SONS = { actif: true, pret: false, joues: {}, dernier: null, volume: 0.75, boucles: {}, vrais: {}, enleves: {}, fabriques: {}, charges: 0, rates: 0, aCharger: 0, nappes: {}, voix: null };
try { if (localStorage.getItem('brumeval-essai3d-son') === 'non') SONS.actif = false; } catch (_) {}
let AC = null, A = null, charge = null; const DERNIER = {};
const N = m => 440 * Math.pow(2, (m - 69) / 12), al = (a, b) => a + Math.random() * (b - a);

/* LE DÉPART (7 déc., Romain : « J'ai remarqué qu'au début, il y avait une petite saute […] des ralentissements, je pense que c'est à cause du
   son ») : avant, tout se faisait au premier toucher — le moteur, ses deux réverbérations, les 24 cordes du luth calculées d'un coup, puis les
   64 sons décodés en pleine partie. Maintenant sonPrepare() fait tout pendant le chargement de la page (le navigateur laisse fabriquer un
   moteur de son muet avant le premier toucher) : les cordes une par une entre deux images, les sons un par un ; le premier toucher ne fait
   plus que le réveiller (sonInit). La grande grotte (4,5 s de réverbération), qui ne servait pas ici, n'est plus fabriquée. */
const CORDES = [38, 45, 46, 48, 50, 52, 53, 55, 57, 58, 60, 62, 64, 65, 67, 69, 70, 72, 74, 76, 77, 79, 81, 84];
const PINCE = { t60: 1.4, eclat: 0.4, pos: 0.16 };   // (7 déc. : moins brillant — eclat 0,55 avant ; Romain : « les notes elles sont très prononcées […] un peu moins clair »)
export function sonPrepare() {
  if (AC || !window.Moteur) return;
  try { AC = new (window.AudioContext || window.webkitAudioContext)(); A = window.Moteur(AC, { volume: SONS.actif ? SONS.volume : 0, sansGrotte: true }); SONS.pret = true; }
  catch (_) { AC = null; A = null; return; }
  let i = 0; const corde = () => { if (i >= CORDES.length) return; try { A.pince(N(CORDES[i]), PINCE); } catch (_) {} i++; setTimeout(corde, 30); }; setTimeout(corde, 200);
  chargerVrais();
}
export function sonInit() {
  if (!AC) sonPrepare(); if (!AC) return;
  if (AC.state === 'suspended') { try { AC.resume(); } catch (_) {} }
  SONS.eveille = true; ambiance();
}
export function sonRegler(actif) {
  SONS.actif = !!actif; try { localStorage.setItem('brumeval-essai3d-son', actif ? 'oui' : 'non'); } catch (_) {}
  if (A) A.volume.gain.setTargetAtTime(SONS.actif ? SONS.volume : 0, AC.currentTime, 0.05);
  if (SONS.actif) ambiance();
}
/* une « prise » par son fabriqué (le luth, les sons d'avant) : un peu de la résonance de la place (o.rev), à gauche ou à droite (o.pan) */
function prise(t, o, dure) {
  const P = A.prise(t, 1), d = A.bus(P, Object.assign({ rev: 0.22, hp: 70 }, o || {})); A.plusTard(t - AC.currentTime + (dure || 2) + 3, () => { try { P.lacher(); } catch (_) {} }); d.P = P; return d;
}
const luth = (t, m, g, d, o) => A.joue(t, A.pince(N(m), PINCE), Object.assign({ g, lp: 2200 }, o || {}), d);
const br = (t, o, d) => A.bruit(t, o, d), tn = (t, o, d) => A.ton(t, o, d);
const metal = (t, f, dur, g, d, idx) => A.cloche(t, f, { d: dur, rapport: 2.76, indice: idx == null ? 1.5 : idx, g }, d);
const cloche = (t, f, dur, g, d) => A.cloche(t, f, { d: dur, rapport: 3.5, indice: 1.1, g }, d);
const coup = (t, f, dur, g, d, o) => A.choc(t, Object.assign({ f: f * 1.7, f2: f * 0.75, d: dur, g: g * 0.8, corps: 2.0, corpsF: 480, blp: 1300 }, o || {}), d);

/* ---------- les vrais sons ----------
   (7 déc., 13 h 56 : refaits plus longs, avec une fin qui s'éteint — outils/preparer_sons.py ; la liste, leurs durées et le moment où les
   montées sont au plus fort : sons/sons.json) */
const ECH = {}; let INFOS = {};
/* leurs forces, les unes par rapport aux autres (ils arrivent tous à la même force : ce que fait Grosbec est le plus fort, les petits gestes les plus doux) */
const FORCE = { tic: 0.35, saut: 0.4, atterrir: 0.45, orbePrise: 0.6, touche: 0.5, reparateur: 0.9, reparateurRayon: 0.5, reparateurCasse: 0.5,   /* (9 déc., midi : le drain des lanternes et le petit bruit d'insecte à leur mort, discrets) */ soinArmure: 0.3, repare: 0.275,   /* (Romain, 10 h 13 : « mets 2 ou 3 sons différents » : quand il répare sous la bulle, trois sons tirés au hasard — clé, soudure, petit marteau ; à la même force réduite) */   /* (8 déc., 10 h 13, Romain : « le son de réparation, baisse-le de 50 % » : 0,55 → 0,275) */ coqueBat: 0.85, mainGlace: 0.8, mainFeu: 0.8,
  rayonCoupe: 0.7, blesse: 0.75, soin: 0.7, alchPart: 0.75, partGlace: 0.75, sagePartGlace: 0.8, impactGlace: 0.8, alchImpactGlace: 0.85, impactCristal: 0.8, impactBulle: 1.0,
  bardePart: 0.35, cristalChute: 1.0, cristalCraque: 0.7, cristalSiffle: 0.55, chuteSiffle: 0.45, rocheImpact: 0.85, cristauxAppel: 0.5, coupAnnonce: 0.55,   /* (9 déc., midi : la charge électrique des cristaux et celle du gant, « discret ») */ coupImpact: 0.9, coupFissures: 0.95, coupBoum: 1.0,   /* (9 déc. : les vrais sons du coup de poing ; avant 1,05 / 1,0 / 1,2) */
  pasRobot: 1.25,   /* (9 déc., midi : le coup de pied de la vague, « plus impressionnant ») */ vagueAnnonce: 0.6, vague: 1.1, servo: 0.55, crevasses: 1.15, fin: 1.15, coqueExplose: 1.1, tiers2: 1.05, tiers3: 1.1, combat: 0.9, musique: 0.45, musique2: 0.45,   /* (9 déc., 12 h 13 – 12 h 37 : les deux musiques de la danse) */ coqueMonte: 0.6,
  feuBoucle: 1.0, givreBoucle: 0.55, pierreBoucle: 0.45, ambiance: 0.35, armureRonron: 0.4, rayonBoucle: 1.0,
  glaceCharge: 0.4, glaceAllume: 0.5, glaceVol: 0.36, glaceImpact: 0.6, soinRuneCharge: 0.34, soinRune: 0.4, soinEau: 0.45,   /* (11 h 10 : « baisse un peu le son de soin » ; avant 0,4 / 0,6) */ alchFiole: 0.4, alchFioleFeu: 0.4, alchFioleGlace: 0.4, alchFioleSoin: 0.4, alchLance: 0.5, alchVerre: 0.6,
  /* (9 déc., midi, conversation « Sons et animations du jeu » : la suite des sons de banque — portail et pattes des réparateurs, bris des cristaux, mains,
     sweep du gant, orbe, pas du héros « légers et discrets ») */
  repPortail: 0.5, repPas: 0.1, cristalBrise: 0.8, mainGlace: 0.55, mainFeu: 0.55, eclateGlace: 0.9, eclateFeu: 0.85, coupSweep: 0.5, orbePose: 0.4, orbeBonne: 0.6, pas: 0.22,
  icone: 0.3, sageFeuCharge: 0.45, sageFeuAllume: 0.62, sageFeuVol: 0.42, sageFeuImpact: 0.8 };   // (9 déc., la rune de feu en morceaux : le vol sous le départ, l'écrasement le plus fort ; 10 h 43, Romain, après l'avoir jouée : « ce serait cool que tu baisses un peu le son. Je le trouve un peu trop fort […] l'impact, tu baisses aussi un petit peu » : tout baissé d'un quart environ — avant : 0,6 / 0,85 / 0,55 / 1,1)
const forceDe = nom => FORCE[nom] ?? FORCE[nom.replace(/[0-9]+$/, '')] ?? (nom.startsWith('voix-') ? 1.0 : 1);
async function chargerVrais() {
  if (SONS.aCharger || !AC) return; SONS.aCharger = -1;
  try { INFOS = await (await fetch('sons/sons.json')).json(); } catch (_) { INFOS = {}; }
  const noms = Object.keys(INFOS).filter(n => !INFOS[n].enleve); SONS.aCharger = noms.length;   // (les sons enlevés : enleve, ci-dessous)
  /* (8 déc., 14 h 58, Romain : « à chaque fois que je lance le combat, ça marche pas bien […] même la voix de Grosbec, normalement elle est
     censée commencer par une voix spéciale de début de combat ») Les sons se chargeaient un par un, dans l'ordre de la liste : sa voix du
     début (« voix-approchez », tout au bout) arrivait bien après le début du combat. Maintenant : le fond de la place, puis la musique et la
     voix du début de combat, puis le reste ; huit à la fois ; un son qui ne vient pas compte quand même (SONS.rates), pour que l'écran de
     départ ne l'attende pas pour toujours. */
  const rang = n => n === 'ambiance' || n === 'armureRonron' ? 0 : n === 'combat' || n.startsWith('voix-approchez') ? 1 : 2;
  noms.sort((a, b) => rang(a) - rang(b));
  let i = 0;
  const ouvrier = async () => {
    while (i < noms.length) { const n = noms[i++];
      try { const r = await fetch('sons/' + n + (INFOS[n].boucle ? '.wav' : '.mp3')); if (!r.ok) throw new Error(r.status); const b = await r.arrayBuffer(); ECH[n] = await new Promise((ok, non) => { const p = AC.decodeAudioData(b, ok, non); if (p && p.then) p.then(ok, non); }); SONS.charges++;
        if (n === 'ambiance' || n === 'armureRonron') ambiance(); } catch (_) { SONS.rates++; } }
  };
  await Promise.all(Array.from({ length: 8 }, ouvrier));   // (huit à la fois)
}
export const sonsPrets = () => SONS.aCharger > 0 && SONS.charges + SONS.rates >= SONS.aCharger;
/* Les sons se branchent sur quelques bus faits une fois pour toutes (à gauche, au milieu, à droite ; un peu ou beaucoup de la résonance de la
   place) : un son ne coûte plus que deux petits branchements (avant : sept, et une minuterie pour les débrancher). */
function bus(pan, rev) {
  const p = Math.round(clamp(pan || 0, -1, 1) * 4) / 4, gros = (rev ?? 0.14) > 0.2, k = p + (gros ? 'g' : 'p'), B = A.__bus || (A.__bus = {});
  if (!B[k]) { const P = A.prise(AC.currentTime, 1); B[k] = A.bus(P, { rev: gros ? 0.3 : 0.14, hp: 60, pan: p }); }
  return B[k];
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/* jouer un vrai son : à gauche ou à droite (o.pan), un rien plus aigu ou plus grave à chaque fois (o.varie) pour qu'un même son répété ne sonne
   pas comme une machine ; o.vit : plus vite (plus aigu) ou plus lent ; o.g : plus fort ; o.offset : en le prenant plus loin que son début.
   Rend une poignée : finirSon(poignée, quand, fondu) l'éteint en fondu — jamais net. */
/* LES SONS ENLEVÉS (7 déc., 23 h 08, Romain : « Tout ce qui est pourri, tout ce qui est marqué à refaire, tu refais pas, c'est moi qui vais
   refaire, mais par contre tu les enlèves. ») : ses 70 sons marqués « à refaire » dans la feuille des sons sont retirés (sons.json : enleve ;
   la liste : origine/sons-higgsfield/enleves.json). À leur place, le silence — pas les anciens sons fabriqués. Quand Romain aura refait un
   son, il suffit de le remettre (outils/preparer_sons.py, et l'ôter de enleves.json). */
const enleve = nom => !!(INFOS[nom] && INFOS[nom].enleve);
const SILENCE = t => ({ fini: true, v: 0, fin: t });
function vrai(t, nom, o) {
  if (enleve(nom)) { SONS.enleves[nom] = (SONS.enleves[nom] || 0) + 1; return SILENCE(t); }
  const b = ECH[nom]; if (!b) return null; o = o || {};
  const vit = (o.vit || 1) * (1 + (Math.random() - 0.5) * (o.varie ?? 0.04)), v = 1.6 * forceDe(nom) * (o.g ?? 1), off = Math.max(0, o.offset || 0);
  if (off >= b.duration - 0.05) return null;
  const g = AC.createGain(), s = AC.createBufferSource(); s.buffer = b; s.playbackRate.value = vit;
  g.gain.setValueAtTime(off > 0 ? 0 : v, t); if (off > 0) g.gain.linearRampToValueAtTime(v, t + 0.06);   // (pris au milieu : un petit fondu d'entrée)
  s.connect(g); g.connect(bus(o.pan, o.rev)); s.start(t, off); s.onended = () => { try { g.disconnect(); } catch (_) {} };
  SONS.vrais[nom] = (SONS.vrais[nom] || 0) + 1; return { s, g, v, fin: t + (b.duration - off) / vit };
}
function tenir(p, t) { if (p.cancelAndHoldAtTime) p.cancelAndHoldAtTime(t); else { p.cancelScheduledValues(t); p.setValueAtTime(p.value, t); } }
function finirSon(H, t, fondu) {
  if (!H || H.fini || !H.g) return; H.fini = true; fondu = Math.max(0.06, fondu ?? 0.4);
  try { tenir(H.g.gain, t); H.g.gain.linearRampToValueAtTime(0, t + fondu); H.s.stop(t + fondu + 0.05); } catch (_) {}
}
/* une montée (o.jusqua : dans combien de secondes est le moment) : elle part pour que son moment le plus fort tombe pile dessus — le poing qui
   touche le sol, le cristal qui tombe, l'explosion ; s'il reste moins de temps que sa montée, on la prend en route */
function aligne(t, nom, o) {
  const pic = (INFOS[nom] && INFOS[nom].pic) || 0, d = o.jusqua ?? pic, depart = t + d - pic;
  return depart >= t ? vrai(depart, nom, o) : vrai(t, nom, Object.assign({}, o, { offset: t - depart }));
}
const EN_COURS = {};
/* LES VARIANTES (Romain, 7 déc. : « les sons qui se brisent, ce sont tous les mêmes pour tous les cristaux […] il faut que les sons ils soient un
   petit peu différents » ; « les explosions, j'aimerais que ce ne soient pas toutes les mêmes ») : un son peut avoir des sœurs (nom2, nom3… ;
   les voix : voix-<nom>1, 2, 3) ; on en tire une au hasard, jamais deux fois de suite la même */
const DERNIERE = {};
function variante(nom) {
  const L = Object.keys(ECH).filter(k => k === nom || (k.startsWith(nom) && /^[0-9]+$/.test(k.slice(nom.length))));
  if (L.length < 2) return L[0] || nom; let k, n = 0; do { k = L[Math.floor(Math.random() * L.length)]; } while (k === DERNIERE[nom] && ++n < 8);
  DERNIERE[nom] = k; return k;
}   // (les sons qu'un autre doit pouvoir éteindre : les fissures, quand l'explosion part)
const qui = () => window.QUI === 'sage' || window.QUI === 'alchimiste' ? window.QUI : 'barde';

/* UN SORT EN MORCEAUX (9 déc., Romain : « tous les sons que tu me fabriques, ils correspondent pas. Par exemple, quand le sage il balance sa
   rune de feu, […] un petit bruit de feu et après un bruit de lancement de sort. […] en fonction du trajet, il faut couper le son. Si le
   trajet est long, le son il est long. Si le trajet est court, le son il est court. Il faut que ce soit un son qu'on puisse couper. Et
   ensuite, quand il s'écrase sur Grosbec ou sur n'importe quoi, il fait un son de feu qui s'écrase » ; go 10 h 02 : « fais un essai »).
   Avant : un son pendant qu'il prépare, UN son de durée fixe au départ, rien pendant le vol, un son à l'arrivée. Maintenant, pour les sorts
   de MORCEAUX : la préparation (charge), le départ (allume), LE VOL (vol : un souffle tenu, en boucle — sonVol le lance quand le sort part,
   sonVolFin le coupe à l'arrivée, en fondu très court : il dure exactement le trajet), l'écrasement (impact : le même feu sur l'armure, un
   cristal, la bulle, un réparateur). De vrais sons enregistrés, pris dans une banque (outils/banque_sons.py), plus rien de fabriqué.
   L'essai : la rune de feu du Sage seulement ; les autres sorts jouent comme avant. Tant que ses quatre sons ne sont pas tous arrivés : comme avant. */
/* (10 h 44, après avoir joué la rune de feu : « tu fais le soin et le sort de glace à peu près dans le même style. […] Il y a que pour le barde que
   je veux qu'il y ait des musiques, mais […] pour les deux autres, je veux pas qu'il y ait des musiques. Je veux que ça soit vraiment des sons. ») :
   le Sage et l'Alchimiste n'ont plus que de vrais sons — la glace (elle se forme, craque, file dans un souffle de vent, éclate), le soin (de
   l'eau qui coule, puis quelques bulles), les fioles de l'Alchimiste (la potion qui bouillonne, le lancer, le verre qui se brise ; sa fiole
   de feu : le feu de la rune). Un morceau peut manquer (pas de vol pour une fiole, pas de départ pour un soin). */
const MORCEAUX = {
  'sage:feu': { charge: 'sageFeuCharge', allume: 'sageFeuAllume', vol: 'sageFeuVol', impact: 'sageFeuImpact' },
  'sage:glace': { charge: 'glaceCharge', allume: 'glaceAllume', vol: 'glaceVol', impact: 'glaceImpact' },
  'sage:soin': { charge: 'soinRuneCharge', soin: 'soinRune' },   // (11 h 13 : « le sage, lui, il fait des runes. C'est plus un peu de la magie » : un souffle d'énergie, plus d'eau)
  'alchimiste:feu': { charge: 'alchFioleFeu', allume: 'alchLance', vol: 'sageFeuVol', volG: 0.6, impact: 'sageFeuImpact' },
  'alchimiste:glace': { charge: 'alchFioleGlace', allume: 'alchLance', impact: 'alchVerre' },
  'alchimiste:acide': { charge: 'alchFiole', allume: 'alchLance', impact: 'alchVerre' },
  'alchimiste:soin': { charge: 'alchFioleSoin', soin: 'soinEau' },   // (11 h 18 : « des sons un petit peu différents » : trois bouillonnements — feu, glace, soin)
};
const morceaux = q => { const M = MORCEAUX[qui() + ':' + q]; return M && ['charge', 'allume', 'vol', 'impact', 'soin'].every(k => !M[k] || ECH[M[k]]) ? M : null; };
export function sonVol(o) {   // (rend la poignée du vol : le jeu la garde avec le sort, et la rend à sonVolFin quand il arrive)
  SONS.joues.vol = (SONS.joues.vol || 0) + 1; const M = morceaux(o && o.q); if (!M || !M.vol || !A || !SONS.actif) return null;
  try { const b = ECH[M.vol], t = AC.currentTime + 0.012, H = vrai(t, M.vol, { offset: 0.05 + Math.random() * Math.max(0, b.duration - 0.4), varie: 0.06, rev: 0.2, g: M.volG || 1 }); if (!H || !H.s) return null;
    H.s.loop = true; H.debut = t; H.niveau = 1;   // (en boucle : il tient aussi longtemps que le trajet ; s'il n'arrivait jamais, il s'éteint tout seul au bout de 8 s)
    H.g.gain.setValueAtTime(H.v, t + 8); H.g.gain.linearRampToValueAtTime(0, t + 8.5); H.s.stop(t + 8.6); return H; } catch (_) { return null; }
}
/* (9 déc., 10 h 43, Romain, après avoir joué l'essai : « quand il y a le projectile qui part, ce serait cool que plus il s'éloigne, plus le
   son est baissé ») : le jeu donne à chaque image le niveau du vol, de 1 (dans la main du héros) vers 0 (très loin) ; le son le suit en
   douceur (un vingtième de seconde), sans à-coup. */
export function sonVolNiveau(H, n) {
  if (!H || H.fini || !AC) return; const t = AC.currentTime; n = clamp(n, 0, 1);
  if (t - H.debut > 7.5) { finirSon(H, t, 0.5); return; }   // (la sécurité des 8 s, refaite ici : régler le niveau efface celle qui était programmée)
  if (Math.abs(n - H.niveau) < 0.015) return; H.niveau = n; SONS.volBas = Math.min(SONS.volBas ?? 1, n);   // (pour les essais : le plus bas niveau entendu)
  try { tenir(H.g.gain, t); H.g.gain.setTargetAtTime(H.v * n, t, 0.05); } catch (_) {}
}
export function sonVolFin(H, fondu) {
  if (!H || H.fini || !AC) return; const t = AC.currentTime; SONS.joues.volFin = (SONS.joues.volFin || 0) + 1;
  (SONS.vols || (SONS.vols = [])).push(+(t - H.debut).toFixed(3)); if (SONS.vols.length > 40) SONS.vols.shift();   // (pour les essais : combien de temps chaque vol s'est entendu)
  finirSon(H, t, fondu ?? 0.09);
}

/* LES NAPPES (7 déc., Romain : « Et après, le bruit, il reste. Il reste, et le bruit, il s'éteint petit à petit » ; « tant que le sol est en
   train de geler, on fait le bruit […] du sol qui gèle. Et ça, c'est important de le garder jusqu'au bout. Et après, quand ça s'arrête, c'est
   toujours transition douce, même quand on l'interrompt ») : un son qui tourne en boucle tant que dure ce qu'il accompagne — la lave qui brûle,
   le sol qui gèle, la pierre brûlante, la place la nuit, l'armure qui ronronne. sonNappe(clé, son) le fait monter ; sonNappeNiveau(clé, n) le
   rend plus ou moins fort ; sonNappeFin(clé, fondu) l'éteint en fondu. */
const NAPPES = SONS.nappes;
export function sonNappe(cle, nom, o) {
  o = o || {}; SONS.joues['nappe:' + cle] = (SONS.joues['nappe:' + cle] || 0) + 1;
  if (NAPPES[cle] && NAPPES[cle].nom === nom && !NAPPES[cle].fini && !NAPPES[cle].muet) return;   // (déjà là : on la garde)
  sonNappeFin(cle, 0.4, true);
  if (!A || !SONS.actif || !ECH[nom]) { NAPPES[cle] = { muet: true, nom, niveau: o.niveau ?? 1 }; return; }
  const t = AC.currentTime + 0.012, b = ECH[nom], g = AC.createGain(), s = AC.createBufferSource(), v = 1.6 * forceDe(nom) * (o.g ?? 1), n = o.niveau ?? 1;
  s.buffer = b; s.loop = true; s.playbackRate.value = o.vit || 1;
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v * n, t + (o.montee ?? 0.6));
  s.connect(g); g.connect(bus(o.pan, o.rev)); s.start(t, o.depart !== undefined ? ((o.depart + 0.012) % b.duration + b.duration) % b.duration : Math.random() * b.duration * 0.9);   /* (o.depart : la musique de la danse part d'un endroit précis, pour tomber en rythme) */ s.onended = () => { try { g.disconnect(); } catch (_) {} };
  NAPPES[cle] = { s, g, v, nom, niveau: n }; SONS.vrais[nom] = (SONS.vrais[nom] || 0) + 1;
}
export function sonNappeNiveau(cle, n, tau) {
  const N = NAPPES[cle]; if (!N || N.fini || Math.abs(n - N.niveau) < 0.03) return; N.niveau = n; if (N.muet || !AC) return;
  try { const t = AC.currentTime; tenir(N.g.gain, t); N.g.gain.setTargetAtTime(N.v * n, t, tau || 0.25); } catch (_) {}
}
export function sonNappeFin(cle, fondu, sansCompter) {
  const N = NAPPES[cle]; if (!N) return; delete NAPPES[cle]; if (!sansCompter) SONS.joues['nappeFin:' + cle] = (SONS.joues['nappeFin:' + cle] || 0) + 1;
  if (!N.muet && AC) finirSon(N, AC.currentTime, fondu ?? 1);
}
/* le fond de la place, la nuit (Romain : « comme il n'y aura pas de musique, il faut vraiment que les sons soient très présents » — jamais le
   silence) : un peu de vent, des braseros au loin ; et l'armure qui ronronne, tout bas, tant qu'elle tient debout */
let armureTombee = false;
function ambiance() {   // (7 déc., 15 h 29, Romain : « j'ai l'impression que tu m'as mis un son sonore qui reste pendant tout le temps. Et ça, c'est chiant.
  // Je veux vraiment qu'il y ait un son pour chaque chose, mais pas de son d'ambiance. » — le fond de la place et le ronron de l'armure sont retirés)
}
export function sonArmureTombe(oui) { armureTombee = !!oui; if (oui) sonNappeFin('armure', 3); else ambiance(); }

/* LES CRIS DE GROSBEC (Romain, 7 déc. : « j'aimerais bien que Grosbec, il annonce un petit peu ses attaques […] des voix d'un vieillard en
   train de crier à travers une sorte de casque. Mais que ça soit harmonieux ») : une phrase par attaque (outils/voix_grosbec.py). Une seule à la
   fois : s'il parle encore, la nouvelle attaque passe sans phrase. */
let voixFin = 0, voixH = null, voixReaction = false, reactionFin = 0;
const ATTENTE = {};
/* (8 déc., 23 h 29, Romain : « relancer des onomatopées de Grosbec pour caler des endroits où il n'y a plus du tout de voix […] des rires,
   beaucoup de rires différents, des énervements, et tout un tas d'autres onomatopées ») : 47 cris sans paroles, en six familles — rire,
   rireFort, enerve, aie, effort, moque (outils/onomatopees.py). Une attaque dont toutes les phrases ont été retirées prend un cri à la place
   (SINON) ; deux attaques qui n'ont plus qu'une phrase la mélangent avec des cris (MELANGE), pour ne pas entendre toujours la même. */
const SINON = { genoux: 'effort' };
const MELANGE = { contre: ['contre', 'aie'], tapis: ['tapis', 'rireFort'] };
const aDesVoix = g => Object.keys(ECH).some(k => k.startsWith('voix-' + g) && /^[0-9]+$/.test(k.slice(5 + g.length)) && !enleve(k));
function groupeDe(nom) {
  if (MELANGE[nom]) { const L = MELANGE[nom].filter(aDesVoix); if (L.length) return L[Math.floor(Math.random() * L.length)]; }
  return aDesVoix(nom) ? nom : SINON[nom] && aDesVoix(SINON[nom]) ? SINON[nom] : nom;
}
function direVoix(t, g, reaction) {
  const k = variante('voix-' + g); if (!ECH[k] || enleve(k)) return false;
  const H = vrai(t, k, { rev: 0.3, varie: 0 }); if (!H || !H.g) return false;
  voixH = H; voixFin = H.fin; voixReaction = reaction; SONS.dit = k; SONS.dits = (SONS.dits || 0) + 1; return true;
}
/* une attaque qu'il annonce : elle passe avant tout ; s'il était en train de rire ou de grogner, le cri s'éteint vite (en fondu) pour la laisser
   passer ; s'il annonçait déjà autre chose, la nouvelle attaque passe sans phrase (comme avant) */
/* (8 déc., 0 h 38, Romain : « à la fin, Grosbec, il dit "je vous tiens" en boucle. Parce qu'il a qu'une seule réplique pour sa main […]
   T'es pas obligé de mettre des répliques à chaque fois qu'il fait l'attaque de sa main. Et après, tu peux mettre des onomatopées aussi ») :
   une attaque qui revient avant REPOS s (30 s s'il n'a plus qu'une phrase pour elle, 15 sinon) n'a pas de phrase : une fois sur deux, un cri
   qui va avec (CRI_DE), sinon rien. */
const CRI_DE = { geste: ['effort', 'rire'], gelez: ['effort', 'rire'], chaleur: ['effort', 'rire'], ciel: ['rire', 'effort'], brulez: ['rire', 'effort'],
  genoux: ['effort'], lanterne: ['effort', 'rire'], toucher: ['rire', 'moque'], dansez: ['rire'], bulle: ['enerve'], reparez: ['enerve'], contre: ['aie'], tapis: ['rireFort'] };
const DERNIERE_FOIS = {};
const phrasesDe = g => Object.keys(ECH).filter(k => k.startsWith('voix-' + g) && /^[0-9]+$/.test(k.slice(5 + g.length)) && !enleve(k)).length;
export function sonVoix(nom) {
  SONS.joues['voix-' + nom] = (SONS.joues['voix-' + nom] || 0) + 1; SONS.voix = nom;
  if (!A || !SONS.actif) return; const t = AC.currentTime + 0.02;
  if (t < voixFin - 0.3) { if (!voixReaction || !voixH) return; finirSon(voixH, AC.currentTime, 0.15); voixFin = 0; }
  let g = groupeDe(nom);
  const n = phrasesDe(nom), repos = n <= 1 ? 30 : 15, tot = t < (DERNIERE_FOIS[nom] ?? -1e9) + repos;
  if (tot && CRI_DE[nom] && !CRI_DE[nom].includes(g)) {   // (trop tôt pour une phrase : un cri, ou rien)
    SONS.joues['repos-' + nom] = (SONS.joues['repos-' + nom] || 0) + 1;
    if (Math.random() < 0.5) return;
    const L = CRI_DE[nom].filter(aDesVoix); if (!L.length) return; g = L[Math.floor(Math.random() * L.length)];
  }
  if (direVoix(voixReaction && voixFin === 0 ? t + 0.12 : t, g, false) && !(CRI_DE[nom] || []).includes(g)) DERNIERE_FOIS[nom] = t;   // (7 déc., 15 h 29 : « il faudrait pas que ça soit forcément toujours les mêmes dialogues » : trois répliques par attaque)
}
/* une réaction (il rit quand un héros prend un gros coup, grogne quand on lui casse quelque chose…) : jamais par-dessus une autre voix ; pas plus
   d'une toutes les 3 s ; chaque famille attend o.pause s (5 par défaut) avant de revenir ; o.chance : pas à chaque fois */
export function sonReaction(nom, o) {
  o = o || {}; SONS.joues['cri-' + nom] = (SONS.joues['cri-' + nom] || 0) + 1;
  if (!A || !SONS.actif) return false; const t = AC.currentTime + 0.02 + (o.apres || 0);
  if (o.chance !== undefined && Math.random() > o.chance) return false;
  if (o.fort) {   // (un grand moment — sa coque cassée, son réparateur détruit : la réaction passe, même juste après une autre ; jamais sur une attaque annoncée)
    if (t < voixFin - 0.3) { if (!voixReaction || !voixH) return false; finirSon(voixH, AC.currentTime, 0.12); }
  } else if (t < voixFin + 0.25 || t < reactionFin + 3 || t < (ATTENTE[nom] || 0)) return false;
  if (!direVoix(o.fort && t < voixFin ? t + 0.1 : t, nom, true)) return false;
  ATTENTE[nom] = t + (o.pause ?? 5); reactionFin = voixFin; SONS.cris = (SONS.cris || 0) + 1; return true;
}

/* LES ACCORDS DU BARDE : pendant le lancement, il gratte des accords (pas des notes seules), de plus en plus fort ; quand le sort part, un grand
   accord final (une basse, toutes les cordes, et une note claire qui sonne au-dessus). Glace : la mineur, clair ; feu : ré mineur → si bémol → do → la,
   grave et ample ; soin : do → fa → sol, doux. (7 déc., Romain : « pour le bard, […] un peu moins fort, […] un peu moins clair » : moins fort de
   40 %, plus sourds — coupés au-dessus de 1,6 kHz au lieu de 3 kHz —, cordes moins brillantes, la cloche du dessus deux fois plus douce.) */
const GRILLE = { glace: [[57, 64, 69, 72, 76], [52, 59, 64, 68, 71], [57, 64, 69, 72, 76]], feu: [[50, 57, 62, 65, 69], [46, 53, 58, 62, 65], [48, 55, 60, 64, 67], [45, 52, 57, 61, 64]],
  soin: [[48, 55, 60, 64, 67], [53, 60, 65, 69, 72], [55, 62, 67, 71, 74]] };
const FINAL = { glace: [45, 57, 64, 69, 72, 76, 81], feu: [38, 50, 57, 62, 65, 69, 74], soin: [48, 60, 64, 67, 72, 76, 79] };
function gratte(t, notes, g, d, vers) { notes.forEach((m, i) => luth(t + i * (vers ? 0.024 : 0.018), m, g * (i ? 1 : 1.15), d, { lp: 1600 })); }
const VRAIS = {
  charge(t, o) {
    const D = o.d || 1.5, h = qui();
    if (h === 'barde') { const L = GRILLE[o.q] || GRILLE.glace, d = prise(t, { rev: 0.3 }, D + 0.5), n = L.length; charge = { d, fin: t + D };
      for (let i = 0; i < n; i++) { const x = 0.02 + i * (D - 0.25) / n; gratte(t + x, L[i], 0.055 + 0.06 * (i / n), d, i % 2 === 0); if (D > 2.5) gratte(t + x + (D - 0.25) / n / 2, L[i], 0.036 + 0.036 * (i / n), d, false); }
      return true; }
    const M = morceaux(o.q), nom = M ? M.charge : h === 'sage' ? (o.q === 'feu' ? 'sageChargeFeu' : o.q === 'soin' ? 'sageSoin' : 'sageChargeGlace') : (o.q === 'feu' ? 'alchChargeFeu' : o.q === 'soin' ? 'alchSoin' : 'alchChargeGlace');   // (un sort en morceaux : sa préparation à lui)
    if (enleve(nom)) return !!vrai(t, nom); const b = ECH[nom]; if (!b) return false; const r = vrai(t, nom, { vit: M ? 1 : Math.min(1.15, Math.max(0.85, b.duration / (D + 0.6))), varie: 0 }); charge = r ? { H: r, fin: t + D } : null; return !!r;   // (un vrai son : à sa vraie vitesse — il est fondu quand le sort part)
  },
  coupe(t) {   // (le sort coupé : le Barde étouffe ses cordes ; les autres, un petit souffle de magie qui retombe — toujours en fondu)
    if (charge) { try { if (charge.H) finirSon(charge.H, t, 0.35); else { tenir(charge.d.gain, t); charge.d.gain.linearRampToValueAtTime(0, t + 0.3); } } catch (_) {} charge = null; }
    if (qui() === 'barde') { const d = prise(t, { g: 1.6, rev: 0.1 }, 0.4); luth(t, 52, 0.14, d, { lp: 800, d: 0.16 }); return true; } return !!vrai(t, 'contre', { g: 0.4, vit: 1.25 }); },
  part(t, o) {
    const h = qui(); if (charge && charge.H) finirSon(charge.H, t + 0.05, 0.4); charge = null;
    if (h === 'barde') { const d = prise(t, { rev: 0.5, g: 0.8 }, 2.5); gratte(t, FINAL[o.q] || FINAL.glace, 0.12, d, true); cloche(t + 0.05, N((FINAL[o.q] || FINAL.glace)[6]), 1.4, 0.015, d);   /* (9 déc., 2 h : « encore trop de sons aigus » : la cloche du dessus une octave plus bas — 880 Hz au lieu de 1 760 pour la glace) */ if (o.q !== 'soin') vrai(t, 'bardePart', { g: 0.8 }); return true; }
    if (o.q === 'soin') return true;   // (le soin : le son « soin », quand il soigne)
    const M = morceaux(o.q); if (M) return !!vrai(t, M.allume, { varie: 0.06 });   // (un sort en morceaux : le départ, court — le vol est lancé à part, par sonVol)
    if (h === 'sage') return !!vrai(t, o.q === 'feu' ? 'sagePartFeu' : 'sagePartGlace');
    vrai(t, 'alchPart'); if (o.q === 'feu') vrai(t + 0.02, 'partFeu', { g: 0.45 }); return true;
  },
  impact(t, o) {
    const M = morceaux(o.q); if (M) return !!vrai(t, M.impact, { varie: 0.08, rev: 0.3, g: o.sur === 'bulle' || o.sur === 'coque' ? 0.8 : 1 });   // (« quand il s'écrase sur Grosbec ou sur n'importe quoi, il fait un son de feu qui s'écrase » ; un peu moins fort sur la bulle, qui l'arrête)
    if (o.sur === 'bulle') return !!vrai(t, 'impactBulle'); if (o.sur === 'coque') return !!vrai(t, 'impactBulle', { vit: 0.8, g: 1.4 }); if (o.sur === 'cristal') return !!vrai(t, 'impactCristal');
    const alch = qui() === 'alchimiste'; return !!vrai(t, o.q === 'feu' ? (alch ? 'alchImpactFeu' : 'impactFeu') : (alch ? 'alchImpactGlace' : 'impactGlace'));
  },
  main(t, o) { vrai(t + 0.15, 'servo', { g: 0.8 }); return !!vrai(t, o.q === 'glace' ? 'mainGlace' : 'mainFeu', { rev: 0.25 }); },
  eclate(t, o) { return !!vrai(t, o.q === 'glace' ? 'eclateGlace' : 'eclateFeu', { rev: 0.3 }); },
  coqueBat(t, o) { const u = o.u || 0; return !!vrai(t, 'coqueBat', { vit: 1 + 0.3 * u, g: 0.6 + 0.7 * u, varie: 0 }); },
  cristalChute(t, o) { return !!vrai(t, variante('cristalChute'), { pan: o.pan || 0, varie: 0.1, rev: 0.25 }); },
  rocheImpact(t, o) { return !!vrai(t, variante('rocheImpact'), { pan: o.pan || 0, varie: 0.12, g: o.g ?? 1 }); },
  chuteSiffle(t, o) { return !!aligne(t, variante('chuteSiffle'), { jusqua: o.jusqua, pan: o.pan || 0, varie: 0.15, g: o.g ?? 1 }); },   // (« un whoosh léger avant qu'il tombe […] et juste après, paf »)
  soin(t) { const M = morceaux('soin'); return !!vrai(t, M && M.soin ? M.soin : 'soin', { varie: M ? 0.1 : 0.04 }); },   // (un héros est soigné : quelques bulles pour le Sage et l'Alchimiste ; le Barde garde sa musique)
  /* les montées : elles tombent pile sur leur moment (o.jusqua) */
  /* (Romain, 11 h 23 : « faut vraiment qu'on sente que le son, il monte dans son gant, il monte, et ensuite, tu fais un petit sweep et boum ») */
  coupAnnonce(t, o) { vrai(t, 'servo', { g: 0.9, pan: o.pan || 0 }); if (o.jusqua > 0.3) vrai(t + o.jusqua - 0.2, 'coupSweep', { pan: o.pan || 0 }); return !!aligne(t, 'coupAnnonce', { jusqua: o.jusqua, pan: o.pan || 0, varie: 0 }); },
  coupFissures(t, o) {   // (les fissures : elles craquent, puis ça MONTE jusqu'à l'explosion — plus fort, plus aigu, et un grondement qui enfle et s'éclaircit ;
    //  Mirelo ne fait pas toujours monter ce qu'on lui demande : la montée est faite ici, pour être sûre)
    finirSon(EN_COURS.fissures, t, 0.2); const D = Math.max(0.4, o.jusqua || 1.4), H = aligne(t, 'coupFissures', { jusqua: D, pan: o.pan || 0, rev: 0.25, varie: 0 });
    /* (9 déc., 10 h 48 : « des sortes de bruits de carillon affreux […] un bruit de craquement au sol parce qu'il y a les fêlures […] et après, un bruit d'explosion ») : de la vraie roche qui craque (banque), qui monte en force jusqu'à l'explosion ; plus de grondement fabriqué, ni de son qui monte en hauteur */
    if (H) { try { tenir(H.g.gain, t); H.g.gain.setValueAtTime(H.v * 0.7, t); H.g.gain.exponentialRampToValueAtTime(H.v * 1.1, t + D);   /* (11 h 09 : « les craquelures, elles sont importantes » : nettes dès le début) */ } catch (_) {} }
    EN_COURS.fissures = H; return !!H; },
  coupBoum(t, o) { finirSon(EN_COURS.fissures, t, 0.15); EN_COURS.fissures = null; return !!vrai(t, variante('coupBoum'), { pan: o.pan || 0, rev: 0.3, varie: 0.05 }); },
  anneaux(t, o) { return !!vrai(t, variante('anneaux'), { pan: o.pan || 0, rev: 0.3, varie: 0.08 }); },
  cristauxAppel(t, o) { vrai(t + 0.3, 'servo', { g: 0.8 }); return !!aligne(t, 'cristauxAppel', { jusqua: o.jusqua, rev: 0.3 }); },
  cristalSiffle(t, o) { return !!aligne(t, 'cristalSiffle', { jusqua: o.jusqua, pan: o.pan || 0, varie: 0.1 }); },
  doigts(t, o) {   // (l'énergie de sa main dans le sol : elle monte pendant l'annonce, jusqu'à l'éclat — la montée faite ici aussi)
    const D = Math.max(0.4, o.jusqua || 2), H = vrai(t, 'doigts', { varie: 0 });
    if (H) { try { tenir(H.g.gain, t); H.g.gain.setValueAtTime(H.v * 0.35, t); H.g.gain.exponentialRampToValueAtTime(H.v * 1.1, t + D); } catch (_) {} }
    EN_COURS.doigts = H; return !!H; },
  doigtsBoum(t, o) { finirSon(EN_COURS.doigts, t, 0.2); EN_COURS.doigts = null; return !!vrai(t, 'doigtsBoum', { rev: 0.3 }); },
  repare(t, o) { return !!vrai(t, variante('repare'), { pan: o.pan || 0, varie: 0.06 }); },
  /* (9 déc., midi) les pattes des réparateurs (six vrais petits bruits, tirés au hasard) et les pas du héros (quatre vrais pas) */
  repPas(t, o) { return !!vrai(t, variante('repPas'), { pan: o.pan || 0, varie: 0.2, g: o.g ?? 1 }); },
  pas(t, o) { return !!vrai(t, variante('pas'), { varie: 0.16, g: o.g ?? 1, rev: 0.1 }); },
  /* (9 déc., 10 h 46, Romain : « un petit bruit quand on appuie, un petit bruit vraiment léger, un peu ASMR, quand on appuie sur les icônes ») :
     un vrai petit tapotement sur du bois (banque : outils/banque_sons.py), très doux, jamais deux fois tout à fait le même */
  icone(t) { return !!vrai(t, 'icone', { varie: 0.14 }); },
  cristalCraque(t, o) { return !!vrai(t, variante('cristalCraque'), { pan: o.pan || 0, varie: 0.12, g: o.g ?? 1 }); },
  cristalBrise(t, o) { return !!vrai(t, variante('cristalBrise'), { pan: o.pan || 0, rev: 0.3, varie: 0.1, g: o.g ?? 1 }); },
};
for (const n of ['saut', 'atterrir', 'blesse', 'tic', 'soin', 'mort', 'releve', 'coupImpact', 'vagueAnnonce', 'vague', 'pasRobot', 'servo', 'reparateur', 'reparateurRayon',
  'reparateurCasse', 'repPortail', 'contre', 'orbe', 'orbePose', 'orbePrise', 'impulsion', 'orbeBonne', 'orbeMauvaise', 'bulle', 'tiers2', 'tiers3', 'crevasses', 'rayonCoupe',
  'soinArmure', 'coqueAnnonce', 'coque', 'coqueCasse', 'coqueExplose', 'danse', 'combat', 'fin', 'victoire'])
  if (!VRAIS[n]) VRAIS[n] = (t, o) => !!vrai(t, n, { pan: o.pan || 0, rev: ['vague', 'crevasses', 'fin', 'coqueExplose', 'coupImpact', 'tiers3', 'combat', 'victoire', 'pasRobot'].includes(n) ? 0.3 : 0.16 });

/* ---------- les sons fabriqués (ceux d'avant : ils servent tant que les vrais ne sont pas arrivés) ----------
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
  repare(t) { const d = prise(t, { g: 1.3, rev: 0.4 }, 0.9); cloche(t, 523, 0.5, 0.03, d); cloche(t + 0.07, 659, 0.5, 0.025, d); },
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
const ECART = { repPas: 0.04, pas: 0.12, repPortail: 0.2, icone: 0.04, cristalChute: 0.07, cristalSiffle: 0.05, chuteSiffle: 0.08,rocheImpact: 0.1, tic: 0.3, blesse: 0.12, impact: 0.05, touche: 0.03, soinArmure: 0.8, repare: 0.8, reparateur: 0.3, coqueBat: 0.12, atterrir: 0.1, anneaux: 0.3, servo: 0.6, cristalCraque: 0.1, cristalBrise: 0.1 };

export function son(nom, o) {
  SONS.joues[nom] = (SONS.joues[nom] || 0) + 1; SONS.dernier = nom;
  if (!A || !SONS.actif || !(TABLE[nom] || VRAIS[nom])) return;
  const t = AC.currentTime + 0.012; if (DERNIER[nom] !== undefined && t - DERNIER[nom] < (ECART[nom] || 0)) return; DERNIER[nom] = t;
  try { if (VRAIS[nom] && (nom === 'charge' && qui() === 'barde' || VRAIS[nom](t, o || {}))) { if (nom === 'charge' && qui() === 'barde') VRAIS.charge(t, o || {}); return; } } catch (_) {}
  try { if (TABLE[nom]) { TABLE[nom](t, o || {}); SONS.fabriques[nom] = (SONS.fabriques[nom] || 0) + 1; } } catch (_) {}   // (un son fabriqué, faute de vrai son)
}
/* le laser d'une lanterne : un bourdon doux qui dure (3 s de répit, tout bas ; puis plus fort, il bat : il soigne) ; sonArret l'éteint en fondu
   (7 déc. : en 0,6 s — avant, en un quart de seconde) */
export function sonBoucle(nom, o) {
  SONS.joues[nom] = (SONS.joues[nom] || 0) + 1; sonArret(nom, true);
  if (!A || !SONS.actif) { SONS.boucles[nom] = { muet: true }; return; }
  if (enleve('rayonBoucle')) { SONS.boucles[nom] = { muet: true }; SONS.enleves.rayonBoucle = (SONS.enleves.rayonBoucle || 0) + 1; return; }
  if (ECH.rayonBoucle) { try {   // (le vrai bourdon, en boucle : doux pendant le répit, puis fort quand il soigne ; un peu plus grave pour la lanterne rouge)
    const t = AC.currentTime + 0.012, D = (o && o.d) || 11, g1 = (o && o.grace) || 3, d = AC.createGain(), s = AC.createBufferSource();
    d.connect(bus(o && o.q === 'rouge' ? 0.5 : -0.5, 0.25));
    s.buffer = ECH.rayonBoucle; s.loop = true; s.playbackRate.value = o && o.q === 'rouge' ? 0.82 : 1; s.connect(d); s.start(t); s.stop(t + D + 1.2); s.onended = () => { try { d.disconnect(); } catch (_) {} };
    d.gain.setValueAtTime(0, t); d.gain.linearRampToValueAtTime(0.5, t + 0.4); d.gain.setValueAtTime(0.5, t + g1); d.gain.linearRampToValueAtTime(1.6, t + g1 + 0.4); d.gain.setValueAtTime(1.6, t + D - 0.2); d.gain.linearRampToValueAtTime(0, t + D + 1);
    SONS.boucles[nom] = { g: d, s, fin: t + D }; SONS.vrais.rayonBoucle = (SONS.vrais.rayonBoucle || 0) + 1; return;
  } catch (_) {} }
  try {
    const t = AC.currentTime + 0.012, D = (o && o.d) || 11, g1 = (o && o.grace) || 3, f = o && o.q === 'rouge' ? 147 : 196, d = prise(t, { rev: 0.35, pan: o && o.q === 'rouge' ? 0.45 : -0.45 }, D);
    tn(t, { f, env: [[0, 0], [0.3, 0.25], [g1, 0.3], [g1 + 0.3, 1], [D - 0.2, 1], [D, 0]], g: 0.1, trem: [5.5, 0.55] }, d);
    tn(t, { f: f * 2.005, env: [[0, 0], [0.3, 0.2], [g1, 0.25], [g1 + 0.3, 1], [D - 0.2, 1], [D, 0]], g: 0.045, trem: [5.5, 0.55] }, d);
    br(t, { coul: 'rose', bp: f * 4, bq: 6, env: [[0, 0], [g1, 0.2], [g1 + 0.3, 1], [D, 0]], g: 0.05 }, d);
    SONS.boucles[nom] = { g: d, fin: t + D };
  } catch (_) {}
}
export function sonArret(nom, sansCompter) {
  const B = SONS.boucles[nom]; if (!B) return; delete SONS.boucles[nom]; if (!sansCompter) SONS.joues[nom + 'Fin'] = (SONS.joues[nom + 'Fin'] || 0) + 1;
  if (B.g && AC) { try { const t = AC.currentTime; tenir(B.g.gain, t); B.g.gain.linearRampToValueAtTime(0, t + 0.6); if (B.s) B.s.stop(t + 0.7); } catch (_) {} }
}
/* pour les essais : fabriquer un son « hors ligne » (rien ne sort du haut-parleur) et mesurer sa force et sa durée — outils/essai_sons.py */
export async function sonMesure(nom, o, duree) {
  const C = window.OfflineAudioContext || window.webkitOfflineAudioContext; if (!C || !window.Moteur) return null;
  const sr = 32000, ctx = new C(1, Math.ceil(sr * (duree || 4)), sr), avA = A, avAC = AC, avCh = charge, avActif = SONS.actif, avF = EN_COURS.fissures;
  try { AC = ctx; A = window.Moteur(ctx, { horsLigne: true, volume: SONS.volume }); SONS.actif = true;
    if (nom === 'rayon') { sonBoucle('rayon', o); delete SONS.boucles.rayon; }
    else if (nom.startsWith('voix-')) vrai(0.012, nom, { rev: 0.3, varie: 0 });
    else if (nom.startsWith('vrai:')) vrai(0.012, nom.slice(5), { varie: 0 });
    else if (nom.startsWith('nappe:')) { const k = nom.slice(6); if (ECH[k]) { const H = vrai(0.012, k, {}); if (H) { H.s.loop = true; finirSon(H, (duree || 4) - 1.2, 1); } } }
    else if (!(VRAIS[nom] && (nom === 'charge' && qui() === 'barde' ? (VRAIS.charge(0.012, o || {}), true) : VRAIS[nom](0.012, o || {})))) TABLE[nom](0.012, o || {}); }   // (le vrai son quand il est chargé, comme dans le jeu)
  finally { AC = avAC; A = avA; charge = avCh; SONS.actif = avActif; EN_COURS.fissures = avF; }
  const buf = await ctx.startRendering(), d = buf.getChannelData(0); let pic = 0, s2 = 0, fin = 0;
  for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > pic) pic = a; s2 += a * a; if (a > 0.003) fin = i; }
  // (la fin : la force de ses 80 dernières millisecondes audibles, par rapport à son moment le plus fort — un son coupé net y est encore fort)
  let fen = Math.floor(0.08 * sr), m = 0; for (let i = 0; i + fen < d.length; i += fen) { let q = 0; for (let j = i; j < i + fen; j++) q += d[j] * d[j]; m = Math.max(m, q); }
  let q2 = 0; for (let j = Math.max(0, fin - fen); j < fin; j++) q2 += d[j] * d[j];
  return { pic: +pic.toFixed(3), rms: +Math.sqrt(s2 / d.length).toFixed(4), duree: +(fin / sr).toFixed(2), finDb: +(10 * Math.log10((q2 + 1e-12) / (m + 1e-12))).toFixed(1) };
}
export const NOMS_SONS = Object.keys(TABLE);
export const NOMS_VRAIS = () => Object.keys(INFOS);
