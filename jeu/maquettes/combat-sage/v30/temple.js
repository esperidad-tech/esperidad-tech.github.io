// ===== VERSION 30 (5-6 décembre) : LE COMBAT DU SAGE DANS LE TEMPLE =====
// Romain (5 déc., 23 h 33) : « refais le combat du sage avec, comme pour tous les autres, la même salle. Et que tu utilises les mêmes
// modèles que la discussion qui fait en ce moment le combat de l'alchimiste. Et il faut l'adapter au sage. »
// La salle : le temple de Romain (son image Higgsfield, celle du combat du Barde et de l'Alchimiste : la salle large 3822 × 2150, dont
// le milieu est l'image debout 2160 × 3840). Grosbec : le Grosbec filmé de l'Alchimiste, au pied de l'escalier. Les golems : les golems
// filmés du Barde (v30/planches.py). LA FAÇON DE JOUER NE CHANGE PAS : les règles restent celles d'une salle carrée de 900 × 900 ;
// seul le dessin (et le doigt) passe par ici. La salle du jeu est POSÉE SUR LE PARVIS : sa largeur va de gauche à droite, sa profondeur
// (le haut de la salle = le fond du parvis) est tassée comme le sont les dalles peintes (fy), et tout ce qui est debout (golems, héros)
// garde sa forme mais rapetisse au fond, comme la perspective de l'image le veut (pkDe : la distance à l'horizon des dalles).
const T30 = {
  IW: 2160, IH: 3840, VH: 264,                    // l'image debout ; l'horizon de ses dalles (mesuré par la conversation du Barde)
  LW: 3822, LH: 2150, LX: 1306, LL: 1210,         // la salle large : l'image debout y est recollée à LX, largeur LL
  VF: 2085, VN: 3625,                             // le parvis où l'on se bat : du fond (sous l'escalier) au bord de devant (lignes de l'image debout)
  GV: 1880, GH: 560,                              // Grosbec : la ligne où il pose les pieds (le pied de l'escalier, comme chez l'Alchimiste), sa hauteur
  SPR: 1.3                                        // la taille de ce qui est debout, à la profondeur des amis (1 = comme en version 29)
};
function view() {
  const cw = cv.width, ch = cv.height, cle = cw + 'x' + ch + 'x' + (R8.dpr || 1);
  if (R8.vue && R8.vue.cle === cle) return R8.vue;
  const T = T30, dpr = R8.dpr || 1, couche = cw > ch * 1.05;
  let zi, haut, k, fy, vf = T.VF; const vn = T.VN;
  if (!couche) {       // écran debout (téléphone, tablette debout) : l'image debout, calée en bas, la salle sur toute la largeur
    zi = Math.max(ch / T.IH, cw / T.IW); haut = T.IH - ch / zi;
    k = cw / G.W; fy = (vn - vf) * zi / (G.H * k);
    if (fy > 0.9) { fy = 0.9; vf = vn - fy * G.H * k / zi; }
    else if (fy < 0.66) { fy = 0.66; k = (vn - vf) * zi / (G.H * fy); }
  } else {             // écran couché (tablette, ordinateur) : la salle large ; le parvis au milieu, des marges de chaque côté
    const larg = T.LW * T.IH / T.LH, T0 = 880, B = 70;
    zi = ch / (T.IH - T0 - B); haut = T0;
    if (cw / zi > larg) { zi = cw / larg; haut = Math.max(0, Math.min(T0, T.IH - B - ch / zi)); }
    fy = 0.72; k = (vn - vf) * zi / (G.H * fy);
    if (k * G.W > cw) { k = cw / G.W; fy = (vn - vf) * zi / (G.H * k); }
  }
  const ox = (cw - G.W * k) / 2, oy = (vf - haut) * zi;
  R8.col = cw - G.W * k >= 330 * dpr;
  return R8.vue = { cle, k, fy, ox, oy, zi, haut, vf, vn, vMil: vf + 478 / G.H * (vn - vf), cw, ch, couche,
    ligne: v => (v - haut) * zi, colonne: u => cw / 2 + (u - T.IW / 2) * zi };
}
// la taille de ce qui est debout à la profondeur y de la salle (SPR à la profondeur des amis ; plus petit au fond, plus grand devant)
function pkDe(y) { const V = R8.vue || view(); return T30.SPR * Math.max(0.3, (V.vf + y / G.H * (V.vn - V.vf) - T30.VH) / (V.vMil - T30.VH)); }
// à partir d'ici et jusqu'au prochain ctx.restore() : ce qu'on dessine autour de (x, y) garde sa forme (le sol est tassé, pas lui) et
// prend la taille de sa profondeur. Les dessins d'avant (héros, flammes, étoiles) s'en servent sans rien changer à leurs mesures.
function ancre(x, y) { const p = pkDe(y), V = R8.vue; ctx.save(); ctx.translate(x, y); ctx.scale(p, p / V.fy); ctx.translate(-x, -y); return p; }

// ----- le temple : l'image, peinte une fois dans le fond ; ses lumières qui respirent -----
const Temple = (() => {
  let img = null, ok = false;
  // les lumières de l'image debout (u, v) : la porte blanche, les braseros de l'escalier, les cristaux ; les deux grandes lanternes
  // de la salle large (hors de l'image debout : u négatif ou plus grand que 2160)
  const SOURCES = [
    { u: 1075, v: 1150, r: 330, s: 'glowGold', a: 0.30 },
    { u: 838, v: 1830, r: 120, s: 'glowFire', a: 0.45 }, { u: 1312, v: 1830, r: 120, s: 'glowFire', a: 0.45 },
    { u: 575, v: 1850, r: 150, s: 'glowPink', a: 0.40 }, { u: 1560, v: 1850, r: 150, s: 'glowPink', a: 0.40 },
    { u: 285, v: 1720, r: 180, s: 'glowCyan', a: 0.35 }, { u: 1960, v: 1960, r: 110, s: 'glowCyan', a: 0.30 },
    { u: -1080, v: 2420, r: 260, s: 'glowFire', a: 0.40 }, { u: 3020, v: 2420, r: 260, s: 'glowFire', a: 0.40 }
  ];
  function charger() {
    if (img) return;
    const grand = Math.min(innerWidth, innerHeight) >= 600;     // tablette, ordinateur : l'image entière ; téléphone : l'image allégée
    img = new Image();
    img.onload = () => { ok = true; if (bg && bg.getContext) bg.width = bg.height = 0; bg = null; };
    img.onerror = () => { if (grand && !img.src.includes('temple.jpg')) img.src = 'images/temple.jpg'; };
    img.src = 'images/' + (grand ? 'temple-grand.jpg' : 'temple.jpg');
  }
  function fond() {
    charger();
    const V = view(), c = mk(cv.width, cv.height), g = c.getContext('2d');
    g.fillStyle = '#0b0818'; g.fillRect(0, 0, c.width, c.height);
    if (ok) {
      const sw = V.zi * T30.IH / T30.LH;                        // un point de la salle large, sur la toile
      g.imageSmoothingQuality = 'high';
      g.drawImage(img, V.colonne(T30.IW / 2) - (T30.LX + T30.LL / 2) * sw, V.ligne(0), T30.LW * sw, T30.LH * sw);
      // le parvis un peu plus sombre là où l'on se bat : les golems, les héros et la lumière des runes s'en détachent mieux
      const y0 = V.ligne(T30.VF - 260), y1 = V.ligne(T30.VF + 120), gr = g.createLinearGradient(0, y0, 0, y1);
      gr.addColorStop(0, 'rgba(6,5,16,0)'); gr.addColorStop(1, 'rgba(6,5,16,.26)'); g.fillStyle = gr; g.fillRect(0, y0, c.width, c.height - y0);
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
  return { fond, lumieres, get pret() { return ok; } };
})();
function makeBg() { return Temple.fond(); }
function lumieres(t) { Temple.lumieres(t); }

// ----- les portails d'énergie rouge : c'est par là que Grosbec fait entrer ses golems (comme chez le Barde et l'Alchimiste) -----
// dans la salle (unités du jeu) : deux au fond, un devant Grosbec, deux de chaque côté — les mêmes places que dans les règles (G.PORTAILS)
const PORTAILS = [
  { id: 'fg', x: G.PORTAILS.fond[0], y: 26 }, { id: 'fd', x: G.PORTAILS.fond[1], y: 26 }, { id: 'fm', x: G.PORTAILS.milieu, y: 26 },
  { id: 'g1', x: 4, y: G.PORTAILS.cote[0] }, { id: 'g2', x: 4, y: G.PORTAILS.cote[1] },
  { id: 'd1', x: G.W - 4, y: G.PORTAILS.cote[0] }, { id: 'd2', x: G.W - 4, y: G.PORTAILS.cote[1] }
].map(p => ({ ...p, ouv: 0, fin: -9, h: 60 }));
const PORTES_DE = [['fg', 'fd'], ['d1', 'd2'], ['fm'], ['g1', 'g2']];     // les portails de chaque « côté » des règles (0 le fond, 1 la droite, 2 devant Grosbec, 3 la gauche)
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
  const Hh = p.h * 1.45, o = Math.min(1, p.ouv), rx = Hh * 0.3, ry = Hh * 0.5, cy = -ry * 0.96, w = rx * (0.15 + 0.85 * o);
  ancre(p.x, p.y); ctx.translate(p.x, p.y);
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
// f : sa planche (SFILMS, v30/planches.py) ; H : sa hauteur à la profondeur des amis (les tailles de la version 16, un peu écartées :
// le rôdeur est le plus petit, le colosse le plus grand) ; cyc : le chemin parcouru pendant un tour de son film de marche ;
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
const FOOT = type => GOLEM[type].F;   // de son milieu (là où on le touche) à ses pieds
// les planches des golems filmés (chargées dès l'écran d'explication ; le porte-dalle seulement s'il en vient un)
const Films = (() => {
  const P = {};
  function planche(nom) {
    const D = SFILMS[nom]; if (!D) return null;
    let p = P[nom]; if (!p) { p = P[nom] = { img: new Image(), ok: false }; p.img.onload = () => { p.ok = true; R8.cuit = 2; }; p.img.src = 'images/golems/' + D.img + '?v=30'; }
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
  g.scale(1, 0.4); let gr = g.createRadialGradient(0, 0, 2, 0, 0, 34); gr.addColorStop(0, 'rgba(0,0,0,.74)'); gr.addColorStop(0.5, 'rgba(0,0,0,.5)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(-48, -48, 96, 96);
  gr = g.createRadialGradient(0, 0, 2, 0, 0, 46); gr.addColorStop(0, 'rgba(255,60,20,.22)'); gr.addColorStop(1, 'rgba(255,60,20,0)'); g.fillStyle = gr; g.fillRect(-48, -48, 96, 96);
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
  const P = GOLEM[u.type], F = P.F, fl = u.flash > 0 ? Math.min(1, u.flash * 9) : 0;
  const { film, i, dancing, dazed } = golemImage(u, a, t, P), mir = a.mir || 1;
  // il sort de son portail : il grandit et s'allume, rouge sombre d'abord
  const born = Math.min(1, a.age / 0.5), gr = a.portail ? 0.4 + 0.6 * born * (2 - born) : 1;
  ancre(u.x, u.y + F); ctx.translate(u.x, u.y + F);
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
  ancre(u.x, u.y + F);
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
  R8.corps.push({ type: a.type, x: a.x, y: a.y + P.F, t0: R8.t, mir: a.mir || 1 }); if (R8.corps.length > 40) R8.corps.shift();
  return true;
}
function drawCorps(c, t) {
  const P = GOLEM[c.type], D = SFILMS[P.f], nom = D.films.mort ? 'mort' : 'mort-sans', n = D.films[nom].length, age = t - c.t0;
  const i = Math.min(n - 1, Math.floor(age / 0.5 * n)), a = age < 0.75 ? 1 : Math.max(0, 1 - (age - 0.75) / 0.6);
  ancre(c.x, c.y); ctx.translate(c.x, c.y); ctx.globalAlpha = a; Films.poser(P.f, nom, i, P.H, c.mir); ctx.restore();
}

// ----- Grosbec, au pied de l'escalier du temple : le Grosbec FILMÉ du combat de l'Alchimiste (huit gestes Higgsfield) -----
// Il est posé sur l'image, pas dans la salle du jeu : ses pieds à la ligne T30.GV de l'image debout. GBDATA : les mesures de sa planche.
const GB = { g: null, flash: 0, rage: 0, mots: null, fini: false, img: null, ok: false };
const GB_DUR = { attente: 4.0, appel: 1.7, salve: 2.4, colere: 2.0, cri: 2.0, garde: 1.5, touche: 1.1 };
function gbCharger() { if (GB.img) return; GB.img = new Image(); GB.img.onload = () => { GB.ok = true; R8.cuit = 2; }; GB.img.src = 'images/grosbec-face.webp?v=30'; }
gbCharger();
function gbRegler() {}
function cuisson() { return false; }
// un geste : son film (appel : il tend le bras vers un portail ; mir : -1 pour l'autre bras)
function gbGeste(film, mir, t) { if (GB.g && (GB.g.film === 'colere' || GB.g.film === 'cri') && t - GB.g.t0 < 1.4) return; GB.g = { film, mir: mir || 1, t0: t }; }
// où le viser (sa poitrine, son casque), dans les mesures de la salle (les tirs des amis partent de la salle)
function gbPoint(n) { const V = R8.vue || view(), yP = (T30.GV - V.vf) / (V.vn - V.vf) * G.H, hL = T30.GH * V.zi / (V.k * V.fy); return { x: 450, y: yP - hL * (n === 'tete' ? 0.86 : 0.56) }; }
function drawGrosbec(t) {
  const V = R8.vue, X = V.colonne(T30.IW / 2), Y = V.ligne(T30.GV), H = T30.GH * V.zi;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  // son ombre sur les dalles, au pied des marches
  ctx.fillStyle = 'rgba(0,0,0,.42)'; ctx.beginPath(); ctx.ellipse(X, Y + H * 0.012, H * 0.3, H * 0.055, 0, 0, TAU); ctx.fill();
  if (s.rage) { ctx.globalAlpha = 0.3 + 0.2 * Math.sin(t * 9); ctx.drawImage(R8.spr.glowRed, X - H * 0.7, Y - H * 1.1, H * 1.4, H * 1.3); ctx.globalAlpha = 1; }
  if (GB.ok) {
    const D = GBDATA.face; let nom = 'attente', u = (t % GB_DUR.attente) / GB_DUR.attente, mir = 1; const g = GB.g;
    if (g) { const q = (t - g.t0) / GB_DUR[g.film]; if (q >= 1) GB.g = null; else if (q >= 0) { nom = g.film; u = q; mir = g.mir; } }
    const L = D.films[nom] || D.films.attente, n = L.length, q = u * n, i0 = Math.min(n - 1, Math.floor(q)), i1 = nom === 'attente' ? (i0 + 1) % n : Math.min(n - 1, i0 + 1), fr = q - Math.floor(q), f = H / D.haut;
    ctx.translate(X, Y); ctx.scale(mir * f, f);
    const r = L[i0], r1 = L[i1];
    if (r) ctx.drawImage(GB.img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]);
    if (r1 && r1 !== r && fr > 0.05) { ctx.globalAlpha = fr; ctx.drawImage(GB.img, r1[0], r1[1], r1[2], r1[3], r1[4], r1[5], r1[2], r1[3]); ctx.globalAlpha = 1; }   // (fondu entre deux images : il ne saccade pas)
    if (GB.flash > 0 && r) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, GB.flash * 8) * 0.5; ctx.drawImage(GB.img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; }
  }
  ctx.restore();
}
// ce que Grosbec crie (au-dessus de son casque)
function drawGbMots(t, dpr) {
  if (!GB.mots) return; const u = t - GB.mots.t0; if (u > 1.6) { GB.mots = null; return; }
  const V = R8.vue, X = V.colonne(T30.IW / 2), Y = Math.max(54 * dpr, V.ligne(T30.GV - T30.GH) - (8 + u * 8) * dpr), px = Math.round((V.cw / dpr < 500 ? 19 : 26) * dpr);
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

