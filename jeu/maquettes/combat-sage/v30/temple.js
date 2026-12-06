// ===== VERSIONS 30 ET 31 (5-6 décembre) : LE COMBAT DU SAGE DANS LE TEMPLE =====
// Romain (5 déc., 23 h 33) : « refais le combat du sage avec, comme pour tous les autres, la même salle. Et que tu utilises les mêmes
// modèles que la discussion qui fait en ce moment le combat de l'alchimiste. Et il faut l'adapter au sage. »
// La salle : le temple de Romain (son image Higgsfield, celle du combat du Barde et de l'Alchimiste : la salle large 3822 × 2150, dont
// le milieu est l'image debout 2160 × 3840). Grosbec : le Grosbec filmé de l'Alchimiste, au pied de l'escalier. Les golems : les golems
// filmés du Barde (v30/planches.py). LA FAÇON DE JOUER NE CHANGE PAS : les règles restent celles d'une salle carrée de 900 × 900 ;
// seul le dessin (et le doigt) passe par ici. La salle du jeu est POSÉE SUR LE PARVIS : sa largeur va de gauche à droite, sa profondeur
// (le haut de la salle = le fond du parvis) est tassée comme le sont les dalles peintes (fy), et tout ce qui est debout (golems, héros)
// garde sa forme mais rapetisse au fond, comme la perspective de l'image le veut (pkDe : la distance à l'horizon des dalles).
// VERSION 31 (6 décembre, après le premier essai de Romain, 0 h 36 : « tout le haut, là, il sert à rien. Il n'y a pas beaucoup de place
// et je trouve que la perspective est trop prononcée, du coup c'est pas très pratique » ; « les golems sont trop petits ») : la salle
// du jeu prend maintenant presque tout l'écran. En haut, juste ce qu'il faut pour les jauges et Grosbec (devant l'escalier) ; on ne
// voit plus la porte ni le fronton. Le sol n'est plus tassé (sur un téléphone la salle est même plus haute que large : fy > 1), et ce
// qui est debout ne rapetisse presque plus au fond (PERS). Les golems sont bien plus grands (GOL).
const T30 = {
  IW: 2160, IH: 3840,                             // l'image debout
  LW: 3822, LH: 2150, LX: 1306, LL: 1210,         // la salle large : l'image debout y est recollée à LX, largeur LL
  VF: 2085, VN: 3625,                             // le parvis où l'on se bat : du pied de l'escalier au bord de devant (lignes de l'image debout)
  FYMAX: 1.25,                                    // sur un écran très haut : la salle au plus 1,25 fois plus haute que large
  PERS: 0.24,                                     // la perspective de ce qui est debout : 0,87 au fond, 1 au milieu, 1,11 devant (version 30 : 0,69 à 1,27)
  GOL: 1.75, OBJ: 1.3                             // les tailles : les golems, ce qu'on ramasse (1 = comme en version 29) ; les héros : HEROS.H
};
function view() {
  const cw = cv.width, ch = cv.height, dpr = R8.dpr || 1, cle = cw + 'x' + ch + 'x' + dpr;
  if (R8.vue && R8.vue.cle === cle) return R8.vue;
  const T = T30, W = cw / dpr, H = ch / dpr, borne = (v, a, b) => Math.max(a, Math.min(b, v));
  // écran couché (tablette, ordinateur) : la salle carrée au milieu, les jauges et le bouton Graver dans deux marges
  let haut = borne(H * 0.18, 76, 190), bas = 12, aH = H - haut - bas, aW = aH; const col = (W - aW) / 2 >= 165;
  if (!col) {   // écran debout (téléphone, tablette debout) : la salle sur toute la largeur ; en bas, une bande pour le bouton Graver et les runes dorées
    bas = borne(W * 0.17, 84, 130) + 26; haut = borne(H * 0.215, 150, 230); aW = W; aH = H - haut - bas;
    if (aH > aW * T.FYMAX) { haut += aH - aW * T.FYMAX; aH = aW * T.FYMAX; }      // (un écran très haut : ce qui reste va à l'escalier)
    else if (aH < aW * 0.8) aW = aH / 0.8;                                         // (un écran presque carré : la salle un peu moins large, au milieu)
  }
  const k = aW * dpr / G.W, fy = aH / aW, ox = (cw - aW * dpr) / 2, oy = haut * dpr;
  const zi = aH * dpr / (T.VN - T.VF), ligne0 = T.VF - oy / zi;                    // l'image : le parvis (VF → VN) sous la salle
  // Grosbec : debout devant l'escalier, juste au-dessus de la salle, aussi grand que la place du haut le permet
  const gbH = (col ? haut - 14 : Math.min(haut - 28, 196)) * dpr, gbY = oy - (col ? 8 : 16) * dpr;
  R8.col = col;
  return R8.vue = { cle, k, fy, ox, oy, zi, ligne0, cw, ch, col, basY: oy + aH * dpr, gbH, gbY,
    ligne: v => (v - ligne0) * zi, colonne: u => cw / 2 + (u - T.IW / 2) * zi };
}
// la taille de ce qui est debout à la profondeur y de la salle (1 à la profondeur des amis ; un peu plus petit au fond, un peu plus grand devant)
function pkDe(y) { return 1 + T30.PERS * (y - 478) / G.H; }
// à partir d'ici et jusqu'au prochain ctx.restore() : ce qu'on dessine autour de (x, y) garde sa forme (le sol peut être étiré ou tassé,
// pas lui) et prend la taille de sa profondeur, fois s. Les dessins d'avant (héros, flammes, étoiles) s'en servent sans rien changer.
function ancre(x, y, s = 1) { const p = pkDe(y) * s, V = R8.vue || view(); ctx.save(); ctx.translate(x, y); ctx.scale(p, p / V.fy); ctx.translate(-x, -y); return p; }
// écran debout : la bande du bas (les runes dorées à gauche, l'encre au milieu, le bouton Graver à droite), en points de l'écran
function bandeBas(cw, ch) {
  const V = view(), d = R8.dpr || 1, y0 = V.basY / d + 8, h = ch - y0, bw = Math.max(84, Math.min(130, cw * 0.17)), S = Math.min(h - 16, cw < 500 ? 38 : 48);
  const ix = 10 + 3 * S + 12 + 10, iw = cw - 20 - bw - ix;
  return { y0, h, S, dy: y0 + (h - S) / 2, ix, iw, iy: y0 + (h - 46) / 2 };
}
// d'un golem : de son milieu (là où on le touche) à ses pieds, dans les mesures de la salle (il est dessiné GOL fois plus grand, sur un sol étiré de fy)
function piedDe(type, y) { const V = R8.vue || view(); return GOLEM[type].H * 0.45 * T30.GOL * pkDe(y) / V.fy; }

// ----- le temple : l'image, peinte une fois dans le fond ; ses lumières qui respirent -----
const Temple = (() => {
  // deux images : la salle entière (tablette, ordinateur, téléphone couché) et, pour un téléphone debout, juste le morceau qu'on y
  // voit — le parvis et l'escalier, à la finesse de l'image entière (build30_part.py le découpe ; COUPE : sa place dans l'image entière)
  const COUPE = { x: 1290, y: 520, w: 1242, h: 1570 }, I = {};
  function image(nom) {
    let q = I[nom]; if (!q) { q = I[nom] = { img: new Image(), ok: false }; q.img.onload = () => { q.ok = true; if (bg && bg.getContext) bg.width = bg.height = 0; bg = null; }; q.img.src = 'images/' + nom + '.jpg?v=31'; }
    return q;
  }
  const pour = V => !V.col && V.cw / (R8.dpr || 1) < 620 ? 'temple-parvis' : 'temple-grand';
  let ok = false;
  // les lumières de l'image debout (u, v) : la porte blanche, les braseros de l'escalier, les cristaux ; les deux grandes lanternes
  // de la salle large (hors de l'image debout : u négatif ou plus grand que 2160)
  const SOURCES = [
        { u: 838, v: 1830, r: 120, s: 'glowFire', a: 0.45 }, { u: 1312, v: 1830, r: 120, s: 'glowFire', a: 0.45 },
    { u: 575, v: 1850, r: 150, s: 'glowPink', a: 0.40 }, { u: 1560, v: 1850, r: 150, s: 'glowPink', a: 0.40 },
    { u: 285, v: 1720, r: 180, s: 'glowCyan', a: 0.35 }, { u: 1960, v: 1960, r: 110, s: 'glowCyan', a: 0.30 },
    { u: -1080, v: 2420, r: 260, s: 'glowFire', a: 0.40 }, { u: 3020, v: 2420, r: 260, s: 'glowFire', a: 0.40 }
  ];
  function fond() {
    const V = view(), nom = pour(V), q = image(nom), c = mk(cv.width, cv.height), g = c.getContext('2d'), d = R8.dpr || 1; ok = q.ok;
    g.fillStyle = '#0b0818'; g.fillRect(0, 0, c.width, c.height);
    if (ok) {
      const sw = V.zi * T30.IH / T30.LH;                        // un point de la salle large, sur la toile
      g.imageSmoothingQuality = 'high';
      const X0 = V.colonne(T30.IW / 2) - (T30.LX + T30.LL / 2) * sw, Y0 = V.ligne(0);
      if (nom === 'temple-parvis') g.drawImage(q.img, X0 + COUPE.x * sw, Y0 + COUPE.y * sw, COUPE.w * sw, COUPE.h * sw); else g.drawImage(q.img, X0, Y0, T30.LW * sw, T30.LH * sw);
      // le parvis un peu plus sombre là où l'on se bat : les golems, les héros et la lumière des runes s'en détachent mieux
      const y0 = V.oy - 60 * d, gr = g.createLinearGradient(0, y0, 0, V.oy + 40 * d);
      gr.addColorStop(0, 'rgba(6,5,16,0)'); gr.addColorStop(1, 'rgba(6,5,16,.24)'); g.fillStyle = gr; g.fillRect(0, y0, c.width, c.height - y0);
    }
    if (!V.col) {   // écran debout : la bande du bas (le bouton Graver, les runes dorées), un socle de pierre sombre à liseré de bronze
      const y = V.basY + 8 * d, gs = g.createLinearGradient(0, y, 0, c.height);
      gs.addColorStop(0, '#1b2440'); gs.addColorStop(0.12, '#10162b'); gs.addColorStop(1, '#080c1a'); g.fillStyle = gs; g.fillRect(0, y, c.width, c.height - y);
      g.fillStyle = '#8a6a2e'; g.fillRect(0, y, c.width, 2 * d); g.fillStyle = 'rgba(244,210,124,.55)'; g.fillRect(0, y, c.width, Math.max(1, d * 0.75));
    }
    return c;
  }
  function lumieres(t) {
    const V = R8.vue; if (!V || !ok) return;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    for (let i = 0; i < SOURCES.length; i++) {
      const q = SOURCES[i], x = V.colonne(q.u), y = V.ligne(q.v), r = q.r * V.zi; if (x < -r || x > V.cw + r || y < -r || y > V.ch + r) continue;
      const f = 0.72 + 0.28 * Math.sin(t * (1.1 + i * 0.31) + i * 1.7);
      ctx.globalAlpha = q.a * f; ctx.drawImage(R8.spr[q.s], x - r, y - r, r * 2, r * 2);
    }
    ctx.restore();
  }
  return { fond, lumieres, get pret() { return image(pour(view())).ok; } };
})();
function makeBg() { return Temple.fond(); }
function lumieres(t) { Temple.lumieres(t); }

// ----- les portails d'énergie rouge : c'est par là que Grosbec fait entrer ses golems (comme chez le Barde et l'Alchimiste) -----
// dans la salle (unités du jeu) : deux au fond, deux devant Grosbec (à sa gauche et à sa droite), deux de chaque côté — les mêmes places que dans les règles (G.PORTAILS)
const PORTAILS = [
  { id: 'fg', x: G.PORTAILS.fond[0], y: 26 }, { id: 'fd', x: G.PORTAILS.fond[1], y: 26 }, { id: 'm1', x: G.PORTAILS.milieu[0], y: 26 }, { id: 'm2', x: G.PORTAILS.milieu[1], y: 26 },
  { id: 'g1', x: 4, y: G.PORTAILS.cote[0] }, { id: 'g2', x: 4, y: G.PORTAILS.cote[1] },
  { id: 'd1', x: G.W - 4, y: G.PORTAILS.cote[0] }, { id: 'd2', x: G.W - 4, y: G.PORTAILS.cote[1] }
].map(p => ({ ...p, ouv: 0, fin: -9, h: 60 }));
const PORTES_DE = [['fg', 'fd'], ['d1', 'd2'], ['m1', 'm2'], ['g1', 'g2']];     // les portails de chaque « côté » des règles (0 le fond, 1 la droite, 2 devant Grosbec, 3 la gauche)
function portailOuvrir(p, dur, h) { p.fin = Math.max(p.fin, R8.t + dur); if (h) p.h = p.ouv > 0.05 ? Math.max(p.h, h) : h; }
// le portail d'où sort ce golem (le plus proche de l'endroit où il apparaît) : il s'ouvre, à la taille de ce qui en sort
function portailPour(u) {
  let b = null, bd = 170; for (const p of PORTAILS) { const d = Math.hypot(u.x - p.x, u.y - p.y); if (d < bd) { bd = d; b = p; } }
  if (b) portailOuvrir(b, 1.1, GOLEM[u.type].H);
  return b ? b.id : null;
}
function portailsPas(dt) { for (const p of PORTAILS) { const but = R8.t < p.fin ? 1 : 0; p.ouv += (but - p.ouv) * Math.min(1, dt * (but ? 9 : 3.5)); if (!but && p.ouv < 0.02) { p.ouv = 0; p.h = 60; } } }
// un portail debout sur le parvis : (0, 0) son pied ; Hh sa hauteur ; ouv : 0 fermé … 1 grand ouvert (repris du combat du Barde)
function dessinerPortail(p, t) {
  if (p.ouv <= 0.01) return;
  const Hh = p.h * 1.3, o = Math.min(1, p.ouv), rx = Hh * 0.3, ry = Hh * 0.5, cy = -ry * 0.96, w = rx * (0.15 + 0.85 * o);
  ancre(p.x, p.y, T30.GOL); ctx.translate(p.x, p.y);
  ctx.strokeStyle = `rgba(255,70,40,${0.2 + 0.5 * o})`; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.ellipse(0, 0, rx * 1.25, rx * 0.36, 0, 0, TAU); ctx.stroke();
  ctx.globalAlpha = 0.85 * o; ctx.drawImage(R8.spr.glowRed, -rx * 2.4, -rx * 0.75, rx * 4.8, rx * 1.5);          // le rouge sur les dalles
  ctx.globalAlpha = 0.5 * o; ctx.drawImage(R8.spr.glowFire, -ry * 1.5, cy - ry * 1.5, ry * 3, ry * 3);          // le halo
  ctx.globalAlpha = 1;
  ctx.translate(0, cy); ctx.scale(1, ry / w);
  const gr = ctx.createRadialGradient(0, 0, 0, 0, 0, w); gr.addColorStop(0, 'rgba(20,0,2,.95)'); gr.addColorStop(0.45, 'rgba(60,4,6,.95)'); gr.addColorStop(0.78, 'rgba(150,18,10,.92)'); gr.addColorStop(0.94, 'rgba(255,90,40,.95)'); gr.addColorStop(1, 'rgba(255,60,30,0)');
  ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(0, 0, w, 0, TAU); ctx.fill();
  ctx.lineWidth = 1.8 * w / ry; ctx.lineCap = 'round';
  for (let i = 0; i < 4; i++) { const a0 = t * (2.2 + i * 0.5) * (i % 2 ? -1 : 1) + i * 1.6, r = w * (0.35 + i * 0.15); ctx.strokeStyle = `rgba(255,${120 + i * 30},${60 + i * 20},${0.55 * o})`; ctx.beginPath(); ctx.arc(0, 0, r, a0, a0 + 1.9); ctx.stroke(); }
  ctx.strokeStyle = `rgba(255,170,90,${0.9 * o})`; ctx.lineWidth = 2.6 * w / ry; ctx.beginPath(); ctx.arc(0, 0, w * 0.97, 0, TAU); ctx.stroke();
  ctx.lineCap = 'butt'; ctx.restore();
}

// ----- les golems de Grosbec : les golems FILMÉS (les mêmes que chez le Barde et l'Alchimiste), à la taille de ce combat -----
// f : sa planche (SFILMS, v30/planches.py) ; H : sa hauteur (les tailles de la version 16, un peu écartées : le rôdeur est le plus
// petit, le colosse le plus grand ; à l'écran, T30.GOL fois plus) ; cyc : le chemin parcouru pendant un tour de son film de marche ;
// lourd : son poids (la poussière, les secousses) ; bw, bh, lh, hw, hh : ses mesures (largeur, corps, pattes, tête), pour poser sur
// lui la boue, les lianes, le feu, les étoiles
const GOLEM = {
  cogneur: { f: 'cogneur', H: 74, pas: 27, cyc: 56, lourd: 0.5, bw: 40, bh: 32, lh: 26, hw: 18, hh: 16 },   // le faucheur
  coureur: { f: 'coureur', H: 46, pas: 34, cyc: 64, lourd: 0.2, bw: 34, bh: 20, lh: 14, hw: 20, hh: 12 },   // le rôdeur
  brute:   { f: 'brute',   H: 58, pas: 30, cyc: 52, lourd: 0.8, bw: 54, bh: 28, lh: 16, hw: 30, hh: 14 },   // le bélier
  costaud: { f: 'costaud', H: 96, pas: 38, cyc: 50, lourd: 1,   bw: 72, bh: 46, lh: 28, hw: 30, hh: 22 },   // le colosse
  lanceur: { f: 'lanceur', H: 70, pas: 25, cyc: 58, lourd: 0.4, bw: 50, bh: 26, lh: 18, hw: 22, hh: 26 },   // le mortier (le frondeur d'avant)
  dalle:   { f: 'dalle',   H: 68, pas: 26, cyc: 50, lourd: 0.7, bw: 48, bh: 30, lh: 20, hw: 22, hh: 18 },   // le porte-dalle (version 20, éteint)
  mortier: { f: 'lanceur', H: 90, pas: 22, cyc: 62, lourd: 0.8, bw: 62, bh: 34, lh: 22, hw: 28, hh: 34 },   // le gros mortier (version 20, éteint)
  bombe:   { f: 'coureur', H: 44, pas: 34, cyc: 64, lourd: 0.2, bw: 32, bh: 20, lh: 13, hw: 20, hh: 11 }    // le porteur de bombe (version 20, éteint)
};
for (const k in GOLEM) { const P = GOLEM[k]; P.F = Math.round(P.H * 0.45); }
const FOOT = (type, y = 478) => piedDe(type, y);   // de son milieu (là où on le touche) à ses pieds
// les planches des golems filmés (chargées dès l'écran d'explication ; le porte-dalle seulement s'il en vient un)
const Films = (() => {
  const P = {};
  function planche(nom) {
    const D = SFILMS[nom]; if (!D) return null;
    let p = P[nom]; if (!p) { p = P[nom] = { img: new Image(), ok: false }; p.img.onload = () => { p.ok = true; R8.cuit = 2; }; p.img.src = 'images/golems/' + D.img + '?v=31'; }
    return p.ok ? p.img : null;
  }
  // poser l'image n° i d'un film : (0, 0) = ses pieds ; H : sa hauteur ; mir : 1 tourné vers la gauche (comme l'image), -1 vers la droite
  function poser(nom, film, i, H, mir) {
    const D = SFILMS[nom], img = planche(nom); if (!img) return false;
    const L = D.films[film] || D.films.marche, r = L[Math.max(0, Math.min(L.length - 1, i))] || L[0]; if (!r) return false;
    const f = H / D.haut; ctx.save(); ctx.scale(mir * D.sens * f, f); ctx.drawImage(img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]); ctx.restore();
    return true;
  }
  const prets = () => Object.values(P).filter(p => p.ok).length;
  return { planche, poser, prets };
})();
for (const nom of ['cogneur', 'coureur', 'brute', 'costaud', 'lanceur']) Films.planche(nom);
// l'ombre d'un golem, et le rouge qu'il pose sur les dalles
function ombreSprite(sc) {
  const c = mk(96 * sc, 40 * sc), g = c.getContext('2d'); g.scale(sc, sc); g.translate(48, 20);
  g.scale(1, 0.4); let gr = g.createRadialGradient(0, 0, 2, 0, 0, 34); gr.addColorStop(0, 'rgba(0,0,0,.8)'); gr.addColorStop(0.5, 'rgba(0,0,0,.55)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(-48, -48, 96, 96);
  gr = g.createRadialGradient(0, 0, 2, 0, 0, 46); gr.addColorStop(0, 'rgba(255,60,20,.07)'); gr.addColorStop(1, 'rgba(255,60,20,0)'); g.fillStyle = gr; g.fillRect(-48, -48, 96, 96);
  return c;
}
// la cuirasse des golems de la fureur : une plaque de fer bleu à liseré d'or, rivetée sur la poitrine
function cuirasseSprite(sc) {
  const c = mk(28 * sc, 30 * sc), g = c.getContext('2d'); g.scale(sc, sc); g.translate(14, 3);
  g.beginPath(); g.moveTo(-11, 0); g.lineTo(11, 0); g.lineTo(11, 12); g.quadraticCurveTo(9, 21, 0, 25); g.quadraticCurveTo(-9, 21, -11, 12); g.closePath();
  const gr = g.createLinearGradient(-11, 0, 11, 24); gr.addColorStop(0, '#8fa0b8'); gr.addColorStop(0.5, '#4a586c'); gr.addColorStop(1, '#1d2430'); g.fillStyle = gr; g.fill();
  g.strokeStyle = '#f4d27c'; g.lineWidth = 1.6; g.stroke(); g.strokeStyle = '#05070a'; g.lineWidth = 0.7; g.stroke();
  g.fillStyle = '#fff3c4'; for (const [rx, ry] of [[-7, 4], [7, 4], [0, 19]]) { g.beginPath(); g.arc(rx, ry, 1.4, 0, TAU); g.fill(); }
  g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 1.2; g.beginPath(); g.moveTo(-7, 8); g.lineTo(-3, 16); g.stroke();
  return c;
}
// une braise du mortier : un éclat de roche noire, fendu de rouge (peint une fois)
function braiseSprite() {
  const c = mk(40, 40), g = c.getContext('2d'); g.translate(20, 20);
  g.fillStyle = '#1b1a22'; g.beginPath(); g.moveTo(0, -15); g.lineTo(11, -5); g.lineTo(8, 12); g.lineTo(-7, 14); g.lineTo(-12, -3); g.closePath(); g.fill();
  g.strokeStyle = '#ff7a3a'; g.lineWidth = 2.4; g.lineJoin = 'round'; g.beginPath(); g.moveTo(-6, -6); g.lineTo(0, 0); g.lineTo(6, -3); g.moveTo(0, 0); g.lineTo(-1, 9); g.stroke();
  g.strokeStyle = '#ffd98a'; g.lineWidth = 1; g.stroke();
  return c;
}
// quelle image de quel film : il marche (le film avance avec le chemin parcouru), il arme puis frappe (l'image du coup tombe pile au
// moment où les règles frappent), ou il attend debout
function golemImage(u, a, t, P) {
  const D = SFILMS[P.f], suf = u.type === 'dalle' && !u.dalle && D.films['marche-sans'] ? '-sans' : '', dazed = u.daze > 0;
  const dancing = u.dance > 0 && !dazed && !a.flying, moving = (a.spd > 6 && !dazed && !a.flying) || dancing;
  let film = 'marche' + suf, i = 0;
  if (moving) { const n = D.films[film].length, ph = dancing ? t * 1.6 + u.id : (a.cyc || 0); i = Math.floor((ph - Math.floor(ph)) * n); }
  else if (!dazed && !a.flying && a.age > 0.6) {
    const rate = G.TYPES[u.type].rate, fa = 'attaque' + suf, n = D.films[fa].length, c = D.coup[fa] ?? 4, depuis = rate - u.atk, arme = Math.min(0.5, rate * 0.42);
    if (u.atk < arme) { film = fa; i = Math.round((1 - u.atk / arme) * c); }
    else if (depuis < 0.42) { film = fa; i = Math.min(n - 1, c + 1 + Math.floor(depuis / 0.42 * (n - 1 - c))); }
  }
  return { film, i, dancing, dazed };
}
function drawGolem(u, a, t) {
  const P = GOLEM[u.type], F = piedDe(u.type, u.y), fl = u.flash > 0 ? Math.min(1, u.flash * 9) : 0;
  const { film, i, dancing, dazed } = golemImage(u, a, t, P), mir = a.mir || 1;
  // il sort de son portail : il grandit et s'allume, rouge sombre d'abord
  const born = Math.min(1, a.age / 0.5), gr = a.portail ? 0.4 + 0.6 * born * (2 - born) : 1;
  ancre(u.x, u.y + F, T30.GOL); ctx.translate(u.x, u.y + F);
  if (born < 1) ctx.globalAlpha = Math.min(1, 0.2 + born * 1.1);
  const ow = P.bw * 1.75 * gr; ctx.drawImage(R8.spr.ombre, -ow / 2, -ow * 0.2, ow, ow * 0.4);                 // son ombre sur les dalles
  if (gr < 1) ctx.scale(gr, gr);
  if (a.rot) { ctx.translate(0, -P.H / 2); ctx.rotate(a.rot); ctx.translate(0, P.H / 2); }        // projeté : il tourne en l'air
  if (dazed && !a.flying) ctx.rotate((u.id % 2 ? 0.2 : -0.2) + Math.sin(t * 7 + u.id) * 0.06);     // sonné : il penche
  if (dancing) { ctx.translate(0, -Math.abs(Math.sin(t * 9 + u.id)) * 7); ctx.rotate(Math.sin(t * 4.5 + u.id) * 0.3); }
  if (!Films.poser(P.f, film, i, P.H, mir)) { ctx.fillStyle = 'rgba(30,26,40,.8)'; ctx.beginPath(); ctx.ellipse(0, -P.H * 0.45, P.bw * 0.36, P.H * 0.45, 0, 0, TAU); ctx.fill(); }   // (sa planche n'est pas encore arrivée)
  else {
    if (fl) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = fl * born; Films.poser(P.f, film, i, P.H, mir); ctx.globalCompositeOperation = 'source-over'; }   // touché : il s'éclaire
    if (born < 1 && a.portail) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = (1 - born) * 0.9; ctx.drawImage(R8.spr.glowRed, -P.bw * 1.1, -P.H * 1.1, P.bw * 2.2, P.H * 1.3); ctx.globalCompositeOperation = 'source-over'; }
  }
  ctx.globalAlpha = born;
  if (u.type === 'bombe') { const by = -P.H * 0.92, br = 9 + Math.sin(t * 14 + u.id) * 1.2; ctx.fillStyle = '#15141c'; ctx.beginPath(); ctx.arc(0, by, br, 0, TAU); ctx.fill(); ctx.strokeStyle = '#c9a25a'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(3, by - br + 1); ctx.lineTo(7, by - br - 7); ctx.stroke(); ctx.fillStyle = Math.sin(t * 20 + u.id) > 0 ? '#ffd23f' : '#ff4d5e'; ctx.beginPath(); ctx.arc(7, by - br - 8, 3.2, 0, TAU); ctx.fill(); }
  if (u.type === 'mortier') { ctx.strokeStyle = '#ff4d5e'; ctx.lineWidth = 3; ctx.globalAlpha = (0.55 + 0.35 * Math.sin(t * 5 + u.id)) * born; ctx.beginPath(); ctx.ellipse(0, 0, P.bw * 0.62, P.bw * 0.24, 0, 0, TAU); ctx.stroke(); }
  if (u.aveugle > 0) { ctx.globalAlpha = born * (0.6 + 0.4 * Math.sin(t * 6 + u.id)); ctx.fillStyle = '#c9b8ff'; ctx.font = '800 20px Nunito, sans-serif'; ctx.textAlign = 'center'; ctx.fillText('?', Math.sin(t * 3 + u.id) * 6, -P.H * 1.02); ctx.globalAlpha = born; }
  if (u.iron) { ctx.globalAlpha = born; const cw = Math.max(15, P.bw * 0.42); ctx.drawImage(R8.spr.cuirasse, -cw / 2, -P.lh - P.bh * 0.82, cw, cw * 1.07); }
  ctx.restore();
  // ce qu'on lui a fait (boue, lianes, feu), ses étoiles quand il est sonné, sa vie : à sa taille aussi
  ancre(u.x, u.y + F, T30.GOL);
  golemStates(u, a, t, P, F);
  if (dazed && !a.flying) for (let j = 0; j < 3; j++) {
    const an = t * 5 + j * TAU / 3, sx = u.x + Math.cos(an) * P.hw * 0.7, sy = u.y + F - P.H - 4 + Math.sin(an) * 4;
    star(sx, sy, 4.5, '#ffd23f');
  }
  if (u.hp < u.max && u.max > 2) {
    const w2 = P.bw * 0.8, y2 = u.y + F + 6;
    ctx.fillStyle = 'rgba(11,16,32,.8)'; ctx.fillRect(u.x - w2 / 2, y2, w2, 4); ctx.fillStyle = '#ff6a7a'; ctx.fillRect(u.x - w2 / 2, y2, w2 * u.hp / u.max, 4);
  }
  ctx.restore();
}
// un golem détruit s'écroule : son film de mort, joué à sa place parmi les autres (du fond vers le devant), puis ses gravats s'effacent
function corpsAjouter(a) {
  const P = GOLEM[a.type], D = SFILMS[P.f]; if (!D || !(D.films.mort || D.films['mort-sans'])) return false;
  R8.corps.push({ type: a.type, x: a.x, y: a.y + piedDe(a.type, a.y), t0: R8.t, mir: a.mir || 1 }); if (R8.corps.length > 40) R8.corps.shift();
  return true;
}
function drawCorps(c, t) {
  const P = GOLEM[c.type], D = SFILMS[P.f], nom = D.films.mort ? 'mort' : 'mort-sans', n = D.films[nom].length, age = t - c.t0;
  const i = Math.min(n - 1, Math.floor(age / 0.5 * n)), a = age < 0.75 ? 1 : Math.max(0, 1 - (age - 0.75) / 0.6);
  ancre(c.x, c.y, T30.GOL); ctx.translate(c.x, c.y); ctx.globalAlpha = a; Films.poser(P.f, nom, i, P.H, c.mir); ctx.restore();
}

// ----- les trois héros EN VOLUME (version 32) -----
// Romain (6 déc., 9 h 30) : « tu peux refaire les 3 petits personnages avec les bons skins ». Ce sont les héros du jeu (le moteur des
// héros en volume, jeu/heros-vues), en tenue de combat, les mêmes que dans le combat du Barde et celui de l'Alchimiste. Leur dessin
// coûte cher : chaque image est dessinée une fois, HORS du jeu, par v32/heros.py, et rangée dans une planche (HFILMS, v32/heros-sage.js).
//   - le Sage (celui qu'on promène) : huit directions, sans image retournée ; en garde, en course, le bâton levé quand on grave ;
//   - le Barde et l'Alchimiste, de dos (ils regardent Grosbec) : le Barde bat la mesure et gratte son luth quand il tire sur Grosbec ;
//     l'Alchimiste lance sa fiole, et regarde autour de lui de temps en temps ; tous deux encaissent quand un golem les frappe.
const HEROS = { H: 116, noms: { S: 'sage', B: 'barde', A: 'alchimiste' }, etat: {} };     // H : leur hauteur dans la salle (des semelles au haut du crâne)
const Heros = (() => {
  const I = {};
  function planche(q) { let p = I[q]; if (!p) { p = I[q] = { img: new Image(), ok: false }; p.img.onload = () => { p.ok = true; }; p.img.src = 'images/heros/' + HFILMS[q].img + '?v=32'; } return p.ok ? p.img : null; }
  for (const q in HFILMS) planche(q);
  // poser l'image i d'un film, ses pieds en (0, 0) ; rend ses mesures (ou null tant que la planche n'est pas là)
  function poser(q, film, i) {
    const D = HFILMS[q], im = planche(q), L = D.films[film]; if (!im || !L) return null;
    const r = L[Math.max(0, Math.min(L.length - 1, i))], f = HEROS.H / D.haut; ctx.drawImage(im, r[0], r[1], r[2], r[3], r[4] * f, r[5] * f, r[2] * f, r[3] * f); return r;
  }
  return { poser, prets: () => Object.keys(HFILMS).filter(q => planche(q)).length, films: q => HFILMS[q].films };
})();
// d'un héros : de son milieu (là où les golems le frappent) à ses pieds, dans les mesures de la salle
function piedHeros(y) { const V = R8.vue || view(); return HEROS.H * 0.45 * pkDe(y) / V.fy; }
// à partir d'ici et jusqu'au prochain ctx.restore() : (0, 0) = ses pieds ; il garde sa forme et prend la taille de sa profondeur
function poserHeros(x, y) { const F = piedHeros(y); ancre(x, y + F); ctx.translate(x, y + F); }
// la direction du Sage (0 : face à nous, 90 : vers la droite, 180 : de dos…) : là où il va ; arrêté, là où son bâton vise
function sageCap(A, sg, dx, dy, d) {
  let vx = 0, vy = 0; if (d > 0.3) { vx = dx; vy = dy; } else if (!d && sg.aim) { vx = sg.aim[0]; vy = sg.aim[1]; }
  if (!vx && !vy) return;
  const cap = (Math.round(Math.atan2(vx, vy * view().fy) * 180 / Math.PI / 45) * 45 + 360) % 360;
  if (cap !== A.cap && (d > 0.3 || R8.t - (A.capT || -9) > 0.35)) { A.cap = cap; A.capT = R8.t; }      // (arrêté, il ne se retourne pas à chaque tir)
}
function drawHero(f, t) {
  const id = f.id, q = HEROS.noms[id], sage = id === 'S', H = HEROS.H, hit = f.flash > 0 ? Math.min(1, f.flash * 4) : 0;
  const E = HEROS.etat[id] || (HEROS.etat[id] = { flash: 0, coupT: -9, att: t + 5 + Math.random() * 6, attT: -9 });
  if ((f.flash || 0) > E.flash + 0.05) E.coupT = t; E.flash = f.flash || 0;       // il vient de prendre un coup
  if (hit) ctx.translate(Math.sin(t * 60) * 2 * hit, 0);
  if (sage && brush) { ctx.save(); ctx.scale(1.3, 1.3); runeCircle(0, 0, t); ctx.restore(); }      // le cercle de runes du Sage qui grave
  ctx.fillStyle = 'rgba(0,0,0,.42)'; ctx.beginPath(); ctx.ellipse(0, 1, H * 0.27, H * 0.095, 0, 0, TAU); ctx.fill();
  if (hit) { ctx.globalAlpha = hit * 0.55; ctx.drawImage(R8.spr.glowRed, -H * 0.55, -H * 1.02, H * 1.1, H * 1.1); ctx.globalAlpha = 1; }
  let film = 'attente', i = 0;
  if (sage) { const A = R8.sage, cap = A.cap === undefined ? 180 : A.cap; if (brush) film = 'l' + cap; else if (A.spd > 8) { film = 'c' + cap; i = Math.floor((A.pas || 0) * 8) % 8; } else film = 'g' + cap; }
  else {
    const T = R8.tir[id], L = Heros.films(q), vt = id === 'B' ? 16 : 20;
    if (t - E.coupT < L.coup.length / 14) { film = 'coup'; i = Math.floor((t - E.coupT) * 14); }
    else if (T && T.geste !== undefined && t - T.geste < L.tir.length / vt) { film = 'tir'; i = Math.floor((t - T.geste) * vt); }
    else if (id === 'B') i = Math.floor((s.t * 2.5 % 1) * 6);                       // il bat la mesure, au tempo de la musique (150 battements par minute)
    else { if (t > E.att) { E.attT = t; E.att = t + 9 + Math.random() * 8; } if (t - E.attT < L.scrute.length / 8) { film = 'scrute'; i = Math.floor((t - E.attT) * 8); } }
  }
  const r = Heros.poser(q, film, i);
  if (r && hit) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = hit * 0.5; Heros.poser(q, film, i); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
  if (r && sage && (r[6] || r[7])) {      // le cristal de son bâton luit (plus fort quand on grave)
    const e = H / HFILMS.sage.haut, g = brush ? 1 : 0, R = 15 + g * 10; ctx.globalAlpha = Math.min(1, 0.5 + Math.sin(t * 4) * 0.2 + g * 0.4); ctx.drawImage(R8.spr.glowCyan, r[6] * e - R, r[7] * e - R, R * 2, R * 2); ctx.globalAlpha = 1;
  }
  if (f.shield > 0 && !sage) {            // son bouclier de cristal
    ctx.beginPath(); for (let k = 0; k < 6; k++) { const an = k / 6 * TAU + Math.PI / 6; ctx.lineTo(Math.cos(an) * H * 0.4, -H * 0.52 + Math.sin(an) * H * 0.66); } ctx.closePath();
    ctx.fillStyle = 'rgba(160,235,255,.14)'; ctx.fill(); ctx.strokeStyle = `rgba(190,245,255,${0.6 + Math.sin(t * 3) * 0.2})`; ctx.lineWidth = 2.2; ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-H * 0.2, -H * 0.96); ctx.lineTo(-H * 0.29, -H * 0.72); ctx.stroke();
  }
}

// ----- Grosbec, au pied de l'escalier du temple : le Grosbec FILMÉ du combat de l'Alchimiste -----
// VERSION 31 : c'est le Grosbec REFAIT par la conversation de l'Alchimiste (sa version 18, 6 déc., 0 h 35). Romain, sur les deux combats :
// « dès qu'il fait un truc, il recule, et après il se retéléporte » — ses vidéos n'avaient pas le même cadrage. Maintenant chaque geste
// est calé sur son image de départ (combat-alchimiste/outils/films/grosbec/grosbec.py) : une planche par geste (images/gb-<geste>.webp),
// 270 points de haut, de vraies images sans fondu ; son attente est animée à partir de cette même image (images/a-grosbec.webp).
// Il est posé sur l'image, pas dans la salle du jeu : debout devant l'escalier, juste au-dessus de la salle (view() : gbY, gbH).
// GBDATA : { attente: sa planche d'attente et ses mesures, gestes: les mesures de chaque geste }.
const GB = { g: null, flash: 0, rage: 0, mots: null, fini: false, img: null, ok: false, gestes: {} };
const GB_DUR = { attente: 4.0, appel: 1.7, salve: 2.4, colere: 2.0, cri: 2.0, garde: 1.5, touche: 1.1 };
function gbCharger() { if (GB.img) return; GB.img = new Image(); GB.img.onload = () => { GB.ok = true; R8.cuit = 2; }; GB.img.src = 'images/' + GBDATA.attente.img + '?v=31'; }
// la planche d'un geste (chargée la première fois qu'on en a besoin, et d'avance pour ceux de ce combat) ; null tant qu'elle n'est pas là
function gbPlanche(nom) {
  if (!GBDATA.gestes.films[nom]) return null;
  let q = GB.gestes[nom]; if (!q) { q = GB.gestes[nom] = { img: new Image(), ok: false }; q.img.onload = () => { q.ok = true; R8.cuit = 2; }; q.img.src = 'images/gb-' + nom + '.webp?v=31'; }
  return q.ok ? q.img : null;
}
gbCharger(); for (const n of ['appel', 'salve', 'colere', 'cri']) gbPlanche(n);
function gbRegler() {}
function cuisson() { return false; }
// un geste : son film (appel : il tend le bras vers un portail ; mir : -1 pour l'autre bras)
function gbGeste(film, mir, t) { if (GB.g && (GB.g.film === 'colere' || GB.g.film === 'cri') && t - GB.g.t0 < 1.4) return; GB.g = { film, mir: mir || 1, t0: t }; }
// où le viser (sa poitrine, son casque), dans les mesures de la salle (les tirs des amis partent de la salle)
function gbPoint(n) { const V = R8.vue || view(); return { x: 450, y: (V.gbY - V.gbH * (n === 'tete' ? 0.86 : 0.56) - V.oy) / (V.k * V.fy) }; }
function drawGrosbec(t) {
  const V = R8.vue, X = V.cw / 2, Y = V.gbY, H = V.gbH;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  // son ombre sur les dalles
  ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.beginPath(); ctx.ellipse(X, Y + H * 0.012, H * 0.3, H * 0.055, 0, 0, TAU); ctx.fill();
  if (s.rage) { ctx.globalAlpha = 0.3 + 0.2 * Math.sin(t * 9); ctx.drawImage(R8.spr.glowRed, X - H * 0.7, Y - H * 1.1, H * 1.4, H * 1.3); ctx.globalAlpha = 1; }
  if (GB.ok) {
    const g = GB.g, Ge = GBDATA.gestes; let img = null, r = null, mir = 1, f = H / GBDATA.attente.haut;
    if (g) { const q = (t - g.t0) / GB_DUR[g.film]; if (q >= 1) GB.g = null; else if (q >= 0 && (img = gbPlanche(g.film))) { const L = Ge.films[g.film]; r = L[Math.min(L.length - 1, Math.floor(q * L.length))]; mir = g.mir; f = H / Ge.haut; } }
    ctx.translate(X, Y);
    if (r) { ctx.scale(mir * f, f); ctx.drawImage(img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]); }      // un geste : ses vraies images, l'une après l'autre
    else {   // il attend : il respire (un mouvement tout petit et lent : l'image suivante se fond par-dessus)
      const L = GBDATA.attente.films.attente, n = L.length, q = (t % GB_DUR.attente) / GB_DUR.attente * n, i0 = Math.floor(q) % n, fr = q - Math.floor(q), r1 = L[(i0 + 1) % n];
      r = L[i0]; img = GB.img; ctx.scale(f, f); ctx.drawImage(img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]);
      if (fr > 0.04) { ctx.globalAlpha = fr; ctx.drawImage(img, r1[0], r1[1], r1[2], r1[3], r1[4], r1[5], r1[2], r1[3]); ctx.globalAlpha = 1; }
    }
    if (GB.flash > 0) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, GB.flash * 8) * 0.5; ctx.drawImage(img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
  }
  ctx.restore();
}
// ce que Grosbec crie (au-dessus de son casque)
function drawGbMots(t, dpr) {
  if (!GB.mots) return; const u = t - GB.mots.t0; if (u > 1.6) { GB.mots = null; return; }
  const V = R8.vue, X = V.cw / 2, Y = Math.max(30 * dpr, V.gbY - V.gbH * (V.col ? 0.5 : 0.36) - u * 8 * dpr), px = Math.round((V.cw / dpr < 500 ? 19 : 26) * dpr);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = Math.min(1, (1.6 - u) * 3, u * 8);
  ctx.font = `900 ${px}px Nunito, sans-serif`; ctx.textAlign = 'center'; ctx.lineJoin = 'round'; ctx.lineWidth = Math.max(3, px * 0.22); ctx.strokeStyle = 'rgba(11,16,32,.9)';
  ctx.strokeText(GB.mots.txt, X, Y); ctx.fillStyle = '#ffd0d6'; ctx.fillText(GB.mots.txt, X, Y); ctx.restore();
}
// ce que Grosbec fait quand le combat change : il appelle ses golems à chaque grosse vague, il enrage, et à la fin il crie « ASSEZ ! »
const GBMOTS = ['Allez, allez !', 'Écrasez-les !', 'Allez ! Plus vite !', 'Attrapez-les !'];
function gbSuivre(t, dt) {
  if (R8.jeu !== s) { R8.jeu = s; GB.fini = false; GB.g = null; GB.rage = 0; GB.flash = 0; GB.mots = null; R8.tirs = []; R8.tir = {}; R8.anim.clear(); R8.corps = []; for (const p of PORTAILS) { p.ouv = 0; p.fin = -9; } }
  if (GB.flash > 0) GB.flash -= dt;
  GB.vagues = 0;
  if ((s.rage || 0) > GB.rage) { GB.rage = s.rage; GB.g = { film: 'colere', mir: 1, t0: t }; GB.mots = { t0: t, txt: s.rage === 1 ? 'ÉCRASEZ-LES !' : 'RRAAAH !' }; }
  if (s.over === 'win' && !GB.fini) { GB.fini = true; GB.g = { film: 'cri', mir: 1, t0: t }; GB.mots = { t0: t, txt: 'ASSEZ ! ÇA SUFFIT !' }; }
}
function gbFx(e, t) {
  if (e.k === 'gbcoup') { gbGeste('appel', s.sage.x < 450 ? -1 : 1, t); GB.mots = { t0: t, txt: e.coup === 'poing' ? 'PRENDS ÇA !' : e.coup === 'bande' ? 'HORS DE MA VUE !' : 'BRÛLE !' }; }
  if (e.k === 'side') {
    for (const id of PORTES_DE[e.side] || []) portailOuvrir(PORTAILS.find(p => p.id === id), 2.2);
    // une grosse vague : il tend le bras du côté du portail qui s'ouvre ; trois côtés ou plus à la fois : la grande salve, les deux bras
    GB.vagues = (GB.vagues || 0) + 1;
    if (GB.vagues >= 3) { if (!GB.g || GB.g.film !== 'salve') gbGeste('salve', 1, t); }
    else gbGeste('appel', e.side === 3 ? -1 : e.side === 1 ? 1 : Math.random() < 0.5 ? -1 : 1, t);
    if (!GB.mots || t - GB.mots.t0 > 1.5) GB.mots = { t0: t, txt: GBMOTS[Math.floor(Math.random() * GBMOTS.length)] };
  }
  if (e.k === 'free') { gbGeste('touche', 1, t); GB.flash = 0.25; const p = gbPoint('tete'); burst(p.x, p.y, 26, { k: 'spark', col: '#ffd23f', v0: 80, v1: 300, vz0: 40, vz1: 200, s0: 2, s1: 4.5, g: 300 }); }
}

