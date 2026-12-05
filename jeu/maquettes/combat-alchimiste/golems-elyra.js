// ===== LES GOLEMS D'ELYRA, PEINTS PAR LE JEU (version 16 — Romain, 5 déc. : « refaire à peu près la même chose avec les bonnes
// tailles et les bons golems » ; la perspective du temple ; les images validées le 4 déc. et les quatre boss du 5 déc. servent de modèles) =====
// Les bâtisseurs d'Elyra : une pierre pâle, rosée, taillée à facettes ; du bronze doré à rivets ; des articulations en boules de bronze ;
// le corbeau noir peint sur une épaulière ; un cœur de cristal rouge ; des yeux rouges (Grosbec a fait passer leur lueur du doré au rouge).
// Chaque golem est peint de trois quarts, tourné vers la droite (le jeu le retourne pour la gauche), un peu vu d'en haut comme le parvis
// du temple. Les pieds sont en (0, 0). L'unité : la hauteur d'un héros = 100 (TAILLES, décidées par Romain le 5 déc. à 13 h 09 ;
// les quatre boss « aussi grands que le colosse », 5 déc. à 15 h 17).
const Elyra = (() => {
  const { TAU, alea, lin, rad, poly, trait, ell, mel } = Ou;
  const TRAIT = '#2e1d19';
  const PI = ['#fbf1ec', '#d9bdb6', '#7c5d57'], PIF = ['#e4cfc9', '#b3938c', '#5a403b'];     // la pierre (devant / au fond)
  const OR = ['#ffe6a0', '#d29a46', '#6b3c12'], ORF = ['#e8c47e', '#a9732f', '#4a2a0c'];    // le bronze doré
  const ACB = ['#8aa6cc', '#34496e', '#0e1730'], ACF = ['#6b85aa', '#27385a', '#0a1124'];   // l'acier bleu nuit (le cuirassé)
  const SUIE = ['#6d6a68', '#36312e', '#121010'];
  const GLA = ['#f2fcff', '#a5d6f0', '#3f7fa8'], GLAF = ['#d7eef9', '#86bcdb', '#2f6588'];   // la glace (le Frileux)
  const BOIS = ['#b9824c', '#7a4a24', '#33190a'], CUIR = ['#a06a42', '#6a4024', '#2a160a'], CUIVRE = ['#f6b488', '#b5653c', '#4a2414'];
  const ROUGE = ['#e0463a', '#9c1f1a', '#3e0808'];

  // ---------- la peinture ----------
  // une forme de pierre (ou de métal) : son dégradé (la lumière d'en haut à gauche), quelques facettes, son trait
  function forme(x, pts, pal = PI, seed = 1, fac = 4, lw = 1.5) {
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const p of pts) { x0 = Math.min(x0, p[0]); y0 = Math.min(y0, p[1]); x1 = Math.max(x1, p[0]); y1 = Math.max(y1, p[1]); }
    poly(x, pts); x.fillStyle = lin(x, x0, y0, x0 * 0.35 + x1 * 0.65, y1, pal); x.fill();
    if (fac) { x.save(); poly(x, pts); x.clip(); const r = alea(seed);
      for (let i = 0; i < fac; i++) { const cx = mel(x0, x1, r()), cy = mel(y0, y1, r()), w = (x1 - x0) * (0.25 + r() * 0.3), h = (y1 - y0) * (0.25 + r() * 0.3);
        poly(x, [[cx - w / 2, cy - h * 0.1], [cx + w * 0.1, cy - h / 2], [cx + w / 2, cy + h * 0.2], [cx - w * 0.1, cy + h / 2]]); x.fillStyle = r() < 0.55 ? 'rgba(255,255,255,.13)' : 'rgba(60,20,15,.13)'; x.fill();
        x.strokeStyle = 'rgba(70,35,30,.22)'; x.lineWidth = 0.8; x.stroke(); }
      x.fillStyle = 'rgba(40,10,10,.16)'; x.fillRect(x0, y1 - (y1 - y0) * 0.28, x1 - x0, (y1 - y0) * 0.3);   // le dessous, dans l'ombre
      x.restore(); }
    poly(x, pts); x.strokeStyle = TRAIT; x.lineWidth = lw; x.lineJoin = 'round'; x.stroke();
  }
  // une plaque de bronze doré : son liseré clair et ses rivets
  function plaque(x, pts, pal = OR, riv = [], lw = 1.5) {
    forme(x, pts, pal, 0, 0, lw);
    x.strokeStyle = 'rgba(255,244,200,.7)'; x.lineWidth = 1; trait(x, [pts[0], pts[1]]); x.stroke();
    for (const r of riv) { ell(x, r[0], r[1], 1.8, 1.8, '#4a2a0c'); ell(x, r[0] - 0.4, r[1] - 0.4, 1.1, 1.1, '#ffe9b0'); }
  }
  // une articulation : une boule de bronze
  function boule(x, cx, cy, r, pal = OR) {
    ell(x, cx, cy, r + 1, r + 1, TRAIT); x.beginPath(); x.arc(cx, cy, r, 0, TAU); x.fillStyle = rad(x, cx - r * 0.35, cy - r * 0.4, r * 0.1, r * 1.2, [pal[0], pal[1], pal[2]]); x.fill();
  }
  // un bracelet de bronze en travers d'un membre (de a vers b, à la fraction u)
  function bague(x, ax, ay, bx, by, u, w, ep = 4, pal = OR) {
    const cx = mel(ax, bx, u), cy = mel(ay, by, u), an = Math.atan2(by - ay, bx - ax), c = Math.cos(an), s = Math.sin(an), nx = -s * w, ny = c * w, tx = c * ep / 2, ty = s * ep / 2;
    plaque(x, [[cx + nx - tx, cy + ny - ty], [cx - nx - tx, cy - ny - ty], [cx - nx + tx, cy - ny + ty], [cx + nx + tx, cy + ny + ty]], pal, [], 1.1);
  }
  // un membre de pierre : large en a, plus fin en b
  function membre(x, ax, ay, bx, by, wa, wb, pal = PI) {
    const an = Math.atan2(by - ay, bx - ax), nx = -Math.sin(an), ny = Math.cos(an);
    forme(x, [[ax + nx * wa, ay + ny * wa], [mel(ax, bx, 0.5) + nx * (wa + wb) * 0.56, mel(ay, by, 0.5) + ny * (wa + wb) * 0.56], [bx + nx * wb, by + ny * wb], [bx - nx * wb, by - ny * wb], [mel(ax, bx, 0.5) - nx * (wa + wb) * 0.52, mel(ay, by, 0.5) - ny * (wa + wb) * 0.52], [ax - nx * wa, ay - ny * wa]], pal, (ax * 7 + by * 3) | 0, 2, 1.4);
  }
  const coude = (ax, ay, bx, by, L1, L2, sens) => {
    const dx = bx - ax, dy = by - ay, d = Math.min(L1 + L2 - 0.5, Math.max(3, Math.hypot(dx, dy)));
    const a = Math.atan2(dy, dx), b = Math.acos(Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))));
    return [ax + Math.cos(a - sens * b) * L1, ay + Math.sin(a - sens * b) * L1];
  };
  // trois griffes dorées, à plat devant le pied
  function griffes(x, fx, fy, t, dir = 1, pal = OR) {
    for (const u of [-1, 0, 1]) { const bx = fx + dir * (3 + u * 0.5) * t + u * 4 * t, by = fy - 1.5 * t + Math.abs(u) * 0.6 * t;
      poly(x, [[bx - 2.4 * t, by - 2.2 * t], [bx + dir * 5.6 * t, by + 1.2 * t], [bx + 2.2 * t, by + 0.3 * t]]); x.fillStyle = lin(x, bx, by - 2 * t, bx, by + t, [pal[0], pal[1]]); x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 1; x.stroke(); }
  }
  // une patte : la hanche, le pied, sa longueur, le genou vers « sens », sa grosseur ; pal : la pierre (fond ou devant)
  function patte(x, hx, hy, fx, fy, L, sens, t, pal = PI, palO = OR) {
    const ay = fy - 6 * t, g = coude(hx, hy, fx, ay, L * 0.52, L * 0.54, sens);
    membre(x, hx, hy, g[0], g[1], 6.5 * t, 5 * t, pal);
    membre(x, g[0], g[1], fx, ay, 5 * t, 4 * t, pal); bague(x, g[0], g[1], fx, ay, 0.62, 5 * t, 4 * t, palO);
    forme(x, [[fx - 6.5 * t, ay - 1.5 * t], [fx + 6.5 * t, ay - 1.5 * t], [fx + 8 * t, fy - t], [fx - 7 * t, fy - t]], pal, 3, 1, 1.2);
    griffes(x, fx, fy, t, sens >= 0 ? 1 : 1, palO);
    boule(x, g[0], g[1], 4.6 * t, palO); boule(x, hx, hy, 5 * t, palO);
  }
  // un bras : l'épaule, la main, longueur, coude vers « sens » ; au bout : un poing de pierre (r), ou rien
  function bras(x, sx, sy, mx, my, L, sens, t, pal = PI, palO = OR, poingR = 0) {
    const c = coude(sx, sy, mx, my, L * 0.52, L * 0.52, sens);
    membre(x, sx, sy, c[0], c[1], 5.6 * t, 4.4 * t, pal); membre(x, c[0], c[1], mx, my, 4.6 * t, 3.8 * t, pal);
    bague(x, c[0], c[1], mx, my, 0.7, 4.6 * t, 3.5 * t, palO); boule(x, c[0], c[1], 4 * t, palO);
    if (poingR) poing(x, mx, my, poingR, pal, palO);
    return c;
  }
  function poing(x, cx, cy, r, pal = PI, palO = OR) {
    forme(x, [[cx - r, cy - r * 0.8], [cx + r * 0.7, cy - r], [cx + r, cy + r * 0.2], [cx + r * 0.6, cy + r], [cx - r * 0.7, cy + r * 0.9], [cx - r * 1.05, cy + r * 0.1]], pal, 9, 2, 1.3);
    x.strokeStyle = 'rgba(70,35,30,.5)'; x.lineWidth = 0.9; for (const u of [-0.3, 0.15, 0.55]) { trait(x, [[cx + r * u, cy - r * 0.9], [cx + r * u - r * 0.1, cy + r * 0.2]]); x.stroke(); }
  }
  // le cœur de cristal rouge, qui brille
  function gemme(x, cx, cy, w, h = w * 1.3, fort = 1) {
    x.save(); x.shadowColor = '#ff1a10'; x.shadowBlur = 10 * fort;
    poly(x, [[cx - w, cy - h * 0.45], [cx - w * 0.45, cy - h * 0.6], [cx, cy - h * 0.35], [cx + w * 0.45, cy - h * 0.6], [cx + w, cy - h * 0.45], [cx + w * 0.7, cy + h * 0.1], [cx, cy + h * 0.5], [cx - w * 0.7, cy + h * 0.1]]);
    x.fillStyle = rad(x, cx - w * 0.2, cy - h * 0.2, 0, w * 1.4, fort > 0.4 ? ['#ffd2c4', '#ff3b2a', '#a50d0d', '#4a0303'] : ['#c78a86', '#8c3030', '#4a1414', '#220606']); x.fill(); x.shadowBlur = 0;
    x.strokeStyle = '#5a2a0e'; x.lineWidth = 1.6; x.stroke(); x.strokeStyle = 'rgba(255,230,200,.6)'; x.lineWidth = 0.8; trait(x, [[cx - w * 0.5, cy - h * 0.25], [cx, cy + h * 0.25]]); x.stroke();
    x.restore();
  }
  // le corbeau noir peint sur une épaulière (s : sa taille, d : regard à droite 1 / à gauche -1)
  function corbeau(x, cx, cy, s, d = 1) {
    x.save(); x.translate(cx, cy); x.scale(d * s / 10, s / 10); x.fillStyle = '#16100e';
    poly(x, [[6, -3], [9, -2.5], [6.5, -1.4], [4.5, 0], [6, 3], [2, 1.6], [-1, 4.5], [-2.5, 1.5], [-8, 3.2], [-4, -0.5], [-9, -4], [-2, -2.5], [1.5, -4.5], [4, -4]]); x.fill();
    x.restore();
  }
  // un œil rouge qui luit
  function oeil(x, cx, cy, r, fort = 1) {
    x.save(); x.shadowColor = '#ff2010'; x.shadowBlur = 6 * fort; poly(x, [[cx - r * 1.3, cy - r * 0.3], [cx + r * 1.2, cy - r * 0.6], [cx + r * 1.1, cy + r * 0.4], [cx - r * 1.1, cy + r * 0.5]]); x.fillStyle = '#1a0606'; x.fill();
    ell(x, cx, cy, r * 0.95, r * 0.5, fort > 0.4 ? '#ff3a20' : '#7a3030', -0.15); x.shadowBlur = 0; ell(x, cx + r * 0.2, cy - r * 0.1, r * 0.3, r * 0.18, '#ffe0b0'); x.restore();
  }
  // le fourneau : le feu derrière une grille de bronze
  function fourneau(x, cx, cy, w, h, fort = 1, bleu = false) {
    x.save(); x.shadowColor = bleu ? '#3aa8ff' : '#ff3000'; x.shadowBlur = 14 * fort;
    poly(x, [[cx - w, cy - h], [cx + w, cy - h], [cx + w * 0.85, cy + h], [cx - w * 0.85, cy + h]]);
    x.fillStyle = bleu ? rad(x, cx, cy + h * 0.5, 0, w * 1.3, ['#e8fbff', '#58b6ff', '#123a66', '#050d1a']) : rad(x, cx, cy + h * 0.3, 0, w * 1.4, ['#fff6c8', '#ffb03a', '#e8380c', '#5a0a02']); x.fill(); x.shadowBlur = 0;
    x.strokeStyle = '#3b2108'; x.lineWidth = 2.2; for (let i = 1; i < 4; i++) { const u = -1 + i / 2; trait(x, [[cx + u * w, cy - h], [cx + u * w * 0.85, cy + h]]); x.stroke(); }
    trait(x, [[cx - w, cy], [cx + w, cy]]); x.stroke(); x.restore();
    plaque(x, [[cx - w - 4, cy - h - 5], [cx + w + 4, cy - h - 5], [cx + w + 3, cy - h], [cx - w - 3, cy - h]], OR, [[cx - w + 1, cy - h - 2.5], [cx + w - 1, cy - h - 2.5]], 1.1);
  }
  // la fumée rouge (les cheminées du colosse)
  function fumee(x, cx, cy, n, s = 1) { x.save(); for (let i = 0; i < n; i++) { x.shadowColor = '#ff2010'; x.shadowBlur = 8; ell(x, cx + Math.sin(i * 1.9) * 5 * s - i * 2 * s, cy - i * 9 * s, (6 + i * 2.2) * s, (4.5 + i * 1.4) * s, `rgba(${200 - i * 20},${40 + i * 8},${30 + i * 6},${0.75 - i * 0.12})`); } x.restore(); }
  // le paratonnerre de cuivre : « l'électricité passe par ici » (la règle de ce combat : ce qui en porte un, on l'électrocute)
  function tige(x, bx, by, h, tordue = false) {
    const tx = bx + (tordue ? h * 0.45 : 0), ty = by - h * (tordue ? 0.7 : 1), mx = bx + (tordue ? -h * 0.1 : 0), my = by - h * 0.55;
    x.lineCap = 'round'; x.lineJoin = 'round'; x.strokeStyle = TRAIT; x.lineWidth = 5; trait(x, [[bx, by], [mx, my], [tx, ty]]); x.stroke();
    x.strokeStyle = tordue ? SUIE[0] : CUIVRE[0]; x.lineWidth = 2.8; x.stroke(); x.lineCap = 'butt';
    for (let i = 0; i < 3; i++) { x.strokeStyle = TRAIT; x.lineWidth = 3; x.beginPath(); x.ellipse(bx, by - 3 - i * 4, 5.5 - i * 0.8, 2, 0, 0, TAU); x.stroke(); x.strokeStyle = tordue ? SUIE[0] : CUIVRE[0]; x.lineWidth = 1.5; x.stroke(); }
    ell(x, tx, ty, 4.6, 4.6, TRAIT); ell(x, tx, ty, 3.4, 3.4, tordue ? SUIE[1] : CUIVRE[0]); if (!tordue) ell(x, tx - 1, ty - 1, 1.3, 1.3, '#fff6ea');
  }
  // LE PAS (comme au Barde). k : 0 le pied tape, 2 debout, 3 l'autre se lève, 4 il est en l'air
  function allure(o, H) {
    const k = o.etat === 'marche' ? (o.k || 0) : 2, a = o.pied ? 1 : 0, lev = [0, 0];
    if (k === 3) lev[1 - a] = H * 0.5; if (k === 4) lev[1 - a] = H;
    return { lev, ecr: k === 0 ? 3 : k === 4 ? -1.5 : 0, bal: k >= 3 ? (a ? 2.5 : -2.5) : 0 };
  }

  // ================= les golems =================
  // r : sa place sur le sol (la logique du jeu) ; haut : sa hauteur (héros = 100) ; boite : [largeur, hauteur, pied x, pied y]
  const TAILLES = { rapide: 1.05, berserker: 1.35, bouclier: 1.5, souffleur: 1.6, porteur: 1.6, lourd: 2, cracheur: 2.68, chevalier: 2.7, colosse: 3.2, glouton: 3.2, frileux: 3.2, singe: 3.2, sauteur: 3.2 };
  const NOMS = { rapide: 'le rôdeur', berserker: 'le bélier', bouclier: 'le porte-dalle', souffleur: 'le souffleur', porteur: 'le porte-pieux', lourd: 'le faucheur', cracheur: 'le mortier', chevalier: 'le cuirassé', colosse: 'le Colosse d’acier', glouton: 'le Glouton', frileux: 'le Frileux', singe: 'le Singe', sauteur: 'le Sauteur' };
  // la hauteur « dessinée » de chaque peintre (ses unités) : le jeu met à l'échelle pour TAILLES
  const DESSIN = { rapide: 100, berserker: 120, bouclier: 150, souffleur: 150, porteur: 150, lourd: 190, cracheur: 200, chevalier: 190, colosse: 240, glouton: 210, frileux: 230, singe: 200, sauteur: 220 };
  const BOITE = { rapide: [230, 140, 105, 125], berserker: [240, 160, 115, 145], bouclier: [200, 190, 95, 175], souffleur: [220, 190, 100, 175], porteur: [200, 200, 95, 180],
    lourd: [280, 250, 140, 225], cracheur: [300, 250, 130, 225], chevalier: [240, 250, 115, 225], colosse: [320, 300, 160, 275], glouton: [320, 270, 150, 245], frileux: [270, 280, 130, 255], singe: [330, 250, 165, 228], sauteur: [260, 300, 130, 270] };

  // un quadrupède (le rôdeur, le bélier) : quatre pattes, deux au fond. ar/av : x des hanches ; hy : hauteur des hanches ; L
  function quatrePattes(x, o, ar, av, hy, L, t, ecart) {
    const al = allure(o, 10), m = o.etat === 'marche', k = m ? (o.k || 0) : 2, a = o.pied ? 1 : 0;
    const lv = i => (k >= 3 && ((i + a) % 2 === 1)) ? (k === 3 ? 5 : 9) : 0;   // les pattes en diagonale se lèvent ensemble
    const P = [[ar, 0], [av, 1], [ar, 2], [av, 3]].map(([hx, i]) => ({ hx, fond: i < 2, lev: lv(i) }));
    return {
      fond: () => P.filter(p => p.fond).forEach(p => patte(x, p.hx + ecart * 0.5, -hy - ecart * 0.45 + al.ecr, p.hx + ecart * 0.6 + (p.hx > 0 ? 4 : -2), -ecart * 0.5 - p.lev, L, p.hx > 0 ? -1 : 1, t * 0.9, PIF, ORF)),
      devant: () => P.filter(p => !p.fond).forEach(p => patte(x, p.hx, -hy + al.ecr, p.hx + (p.hx > 0 ? 6 : -4), -p.lev, L, p.hx > 0 ? -1 : 1, t)),
      ecr: al.ecr,
    };
  }

  const PEINTRES = {
    // --- le rôdeur : un loup de pierre et de bronze, qui chasse en meute. Rapide, fragile. Il mord.
    rapide(x, o) {
      const arme = o.etat === 'arme', frappe = o.etat === 'frappe', Q = quatrePattes(x, o, -38, 34, 48, 50, 0.95, 12), e = Q.ecr;
      // la queue : des segments et des boules, une pointe
      const qx = [[-52, -66], [-68, -80], [-78, -96], [-72, -110]]; let px = -44, py = -60;
      for (const [qx2, qy2] of qx) { membre(x, px, py + e, qx2, qy2 + e, 3.6, 3, PI); boule(x, qx2, qy2 + e, 3.2); px = qx2; py = qy2; }
      poly(x, [[px - 3, py + e], [px + 10, py - 14 + e], [px + 3, py + 2 + e]]); x.fillStyle = lin(x, px, py - 14, px, py, OR); x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 1.1; x.stroke();
      Q.fond();
      // le corps : le dos voûté, les côtes de pierre
      forme(x, [[-50, -62 + e], [-30, -76 + e], [10, -80 + e], [40, -74 + e], [52, -58 + e], [40, -40 + e], [8, -36 + e], [-30, -40 + e], [-52, -48 + e]], PI, 4, 6);
      plaque(x, [[-34, -78 + e], [-6, -86 + e], [16, -84 + e], [22, -70 + e], [-2, -64 + e], [-30, -66 + e]], OR, [[-26, -74 + e], [8, -78 + e]]);   // la selle de bronze
      plaque(x, [[4, -88 + e], [36, -84 + e], [46, -66 + e], [30, -56 + e], [10, -62 + e]], OR, [[12, -80 + e], [36, -74 + e]]);                 // l'épaulière
      forme(x, [[9, -84 + e], [33, -81 + e], [41, -67 + e], [29, -60 + e], [13, -65 + e]], PI, 7, 2, 1.1); corbeau(x, 25, -72 + e, 12);
      gemme(x, 42, -48 + e, 8);
      Q.devant();
      // la tête : un museau de loup, des mâchoires de bronze
      const hx = 62, hy = -66 + e + (arme ? -4 : 0) + (frappe ? 6 : 0), ouv = arme ? 9 : frappe ? 2 : 4;
      forme(x, [[hx - 16, hy - 12], [hx + 2, hy - 20], [hx + 12, hy - 10], [hx + 34, hy - 2], [hx + 36, hy + 4], [hx + 8, hy + 6], [hx - 12, hy + 8]], PI, 11, 3);
      plaque(x, [[hx - 4, hy - 22], [hx + 8, hy - 30], [hx + 10, hy - 12]], OR);                                                                  // l'oreille de bronze
      x.fillStyle = '#3a0808'; poly(x, [[hx + 8, hy + 5], [hx + 36, hy + 4], [hx + 30, hy + 5 + ouv], [hx + 6, hy + 6 + ouv]]); x.fill();
      for (let i = 0; i < 5; i++) { const dx = hx + 12 + i * 5; poly(x, [[dx, hy + 5], [dx + 3.6, hy + 5], [dx + 1.8, hy + 9]]); x.fillStyle = '#f4ecd8'; x.fill(); }
      forme(x, [[hx + 6, hy + 6 + ouv], [hx + 32, hy + 5 + ouv], [hx + 26, hy + 12 + ouv], [hx + 4, hy + 13 + ouv]], PI, 12, 1, 1.2);            // la mâchoire du bas
      plaque(x, [[hx - 10, hy - 4], [hx + 14, hy - 12], [hx + 16, hy - 6], [hx - 8, hy + 2]], OR, [[hx + 2, hy - 5]], 1.1);
      oeil(x, hx + 14, hy - 8, 3.3);
    },
    // --- le bélier : une bête de pierre, des cornes en spirale, un nez de bronze. Il fonce tête baissée.
    berserker(x, o) {
      const arme = o.etat === 'arme' || o.etat === 'charge', Q = quatrePattes(x, o, -44, 38, 52, 52, 1.2, 14), e = Q.ecr, baisse = arme ? 10 : 0;
      let px = -54, py = -78; for (const [a, b] of [[-70, -88], [-80, -100]]) { membre(x, px, py + e, a, b + e, 3.6, 3, PI); boule(x, a, b + e, 3.2); px = a; py = b; }
      poly(x, [[px - 3, py + e], [px + 11, py - 13 + e], [px + 3, py + 2 + e]]); x.fillStyle = lin(x, px, py - 14, px, py, OR); x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 1.1; x.stroke();
      Q.fond();
      forme(x, [[-58, -70 + e], [-40, -96 + e], [0, -104 + e], [36, -98 + e], [56, -78 + e], [50, -50 + e], [12, -40 + e], [-34, -42 + e], [-60, -52 + e]], PI, 14, 7);
      plaque(x, [[-44, -94 + e], [-8, -108 + e], [26, -104 + e], [34, -86 + e], [0, -80 + e], [-38, -82 + e]], OR, [[-30, -90 + e], [0, -96 + e], [22, -94 + e]]);
      forme(x, [[-36, -92 + e], [-6, -103 + e], [22, -100 + e], [28, -88 + e], [0, -84 + e], [-32, -86 + e]], PI, 15, 2, 1.1); corbeau(x, -4, -93 + e, 13);
      plaque(x, [[-20, -60 + e], [-4, -66 + e], [6, -52 + e], [-10, -46 + e]], OR, [[-8, -58 + e]]);                                                // le losange de flanc
      gemme(x, 46, -64 + e, 9);
      Q.devant();
      const hx = 66, hy = -70 + e + baisse;
      forme(x, [[hx - 18, hy - 16], [hx + 6, hy - 22], [hx + 24, hy - 8], [hx + 30, hy + 10], [hx + 14, hy + 18], [hx - 10, hy + 10]], PI, 16, 3);
      plaque(x, [[hx + 14, hy - 4], [hx + 32, hy + 4], [hx + 34, hy + 14], [hx + 18, hy + 18]], OR, [[hx + 26, hy + 8]]);                          // le nez de bronze
      oeil(x, hx + 8, hy - 8, 3.4);
      for (const [cx, cy, R, f] of [[hx - 6, hy - 12, 16, ORF], [hx - 2, hy - 8, 19, OR]]) {                                                       // les deux cornes en spirale
        x.lineCap = 'round'; for (let i = 0; i < 26; i++) { const a = -1.2 + i * 0.22, r = R * (1 - i * 0.026), a2 = a + 0.24, r2 = R * (1 - (i + 1) * 0.026);
          x.strokeStyle = TRAIT; x.lineWidth = 9 - i * 0.24; trait(x, [[cx + Math.cos(a) * r, cy + Math.sin(a) * r * 0.9], [cx + Math.cos(a2) * r2, cy + Math.sin(a2) * r2 * 0.9]]); x.stroke();
          x.strokeStyle = i % 3 ? f[0] : f[1]; x.lineWidth = 6.6 - i * 0.18; x.stroke(); } x.lineCap = 'butt'; }
    },
    // --- le porte-dalle : un mur qui marche. Une grande dalle de pierre cerclée de bronze, gravée de la cité d'or ; derrière, un golem trapu.
    bouclier(x, o) {
      const al = allure(o, 10), sans = o.sansBouclier, e = al.ecr;
      for (const [c, f] of [[-1, 1], [1, 0]]) { const lv = al.lev[f]; patte(x, c * 20 + 4 + al.bal, -40 + e, c * 22 + 6, -lv, 40, -1, 1.3, f ? PIF : PI, f ? ORF : OR); }
      forme(x, [[-40, -80 + e], [-20, -120 + e], [26, -122 + e], [46, -84 + e], [38, -40 + e], [-34, -40 + e]], PIF, 21, 4);                      // le corps (derrière la dalle)
      forme(x, [[-14, -150 + e], [16, -152 + e], [24, -124 + e], [-18, -122 + e]], PI, 22, 2);                                                       // la tête
      plaque(x, [[-24, -142 + e], [-6, -160 + e], [22, -162 + e], [34, -140 + e], [28, -136 + e], [18, -152 + e], [-4, -150 + e], [-16, -136 + e]], OR, [[6, -156 + e]]);
      oeil(x, -2, -136 + e, 3); oeil(x, 14, -137 + e, 3);
      for (const c of [-1, 1]) forme(x, [[c * 42 - 12, -128 + e], [c * 42 + 12, -128 + e], [c * 46 + 12, -100 + e], [c * 42 - 10, -96 + e]], c < 0 ? PIF : PI, 23 + c, 3); // les épaules
      corbeau(x, -42, -114 + e, 11, -1);
      if (sans) { gemme(x, 4, -78 + e, 10); for (const c of [-1, 1]) bras(x, c * 40, -110 + e, c * 40 + 8, -60 + e, 46, c, 1.2, PI, OR, 9); return; }
      // la dalle : un cadre de bronze, la pierre, la cité gravée d'or
      const D = [[-54, -118 + e], [52, -124 + e], [58, -24 + e], [-48, -18 + e]];
      plaque(x, D, OR, [[-48, -112 + e], [46, -118 + e], [52, -30 + e], [-42, -24 + e], [0, -121 + e], [4, -21 + e]], 2);
      const I = [[-44, -108 + e], [43, -113 + e], [48, -33 + e], [-39, -28 + e]]; forme(x, I, PI, 24, 5, 1.4);
      x.save(); poly(x, I); x.clip(); x.strokeStyle = '#c2862e'; x.lineWidth = 1.6; x.lineJoin = 'round';
      trait(x, [[-38, -40 + e], [-30, -40 + e], [-30, -56 + e], [-22, -56 + e], [-22, -46 + e], [-12, -46 + e], [-12, -66 + e], [-6, -76 + e], [0, -94 + e], [6, -76 + e], [12, -66 + e], [12, -50 + e], [22, -50 + e], [22, -62 + e], [30, -62 + e], [30, -44 + e], [44, -44 + e]]); x.stroke();
      for (let i = 0; i < 9; i++) { const a = Math.PI + 0.25 + i * 0.33; trait(x, [[0 + Math.cos(a) * 26, -82 + e + Math.sin(a) * 22], [0 + Math.cos(a) * 34, -82 + e + Math.sin(a) * 30]]); x.stroke(); }
      x.restore();
      for (const c of [-1, 1]) poing(x, c * 52 + 3, -74 + e, 8.5, c < 0 ? PIF : PI);                                                               // les mains qui tiennent la dalle
      plaque(x, [[-6, -14 + e], [6, -14 + e], [10, -4 + e], [0, 2 + e], [-10, -4 + e]], OR);                                                       // le losange du bas
    },
    // --- le faucheur : un soldat de pierre au casque à crête rouge ; une grande faux de cuivre. Ici : « le gros ».
    lourd(x, o) {
      const al = allure(o, 14), e = al.ecr, arme = o.etat === 'arme', frappe = o.etat === 'frappe';
      for (const [c, f] of [[1, 1], [-1, 0]]) patte(x, c * 19 + al.bal, -86 + e, c * 24 + 4, -al.lev[f], 84, 1, 1.5, f ? PIF : PI, f ? ORF : OR);
      // la faux (derrière ou devant selon le geste)
      const faux = () => { const a = arme ? -2.3 : frappe ? 0.5 : -1.2, mx = 44, my = -128 + e, L = 120, ex = mx + Math.cos(a) * L * 0.55, ey = my + Math.sin(a) * L * 0.55, bx = mx - Math.cos(a) * L * 0.45, by = my - Math.sin(a) * L * 0.45;
        x.lineCap = 'round'; x.strokeStyle = TRAIT; x.lineWidth = 7; trait(x, [[bx, by], [ex, ey]]); x.stroke(); x.strokeStyle = '#8a3020'; x.lineWidth = 4.4; x.stroke(); x.lineCap = 'butt';
        for (const u of [0.15, 0.5, 0.85]) bague(x, bx, by, ex, ey, u, 3.6, 4);
        poly(x, [[bx, by], [bx - Math.cos(a) * 14 - 3, by - Math.sin(a) * 14 + 3], [bx + 3, by + 3]]); x.fillStyle = OR[1]; x.fill(); x.stroke();
        const lame = [], ca = Math.cos(a), sa = Math.sin(a), loc = (u, v) => [ex + ca * u - sa * v, ey + sa * u + ca * v];   // u le long du manche, v de côté
        for (let i = 0; i <= 14; i++) { const t = i / 14, an = Math.PI * 0.05 + t * Math.PI * 0.72; lame.push(loc(-8 - Math.sin(an) * 46 + 46 * Math.sin(Math.PI * 0.05), Math.cos(Math.PI * 0.05) * 0 + (1 - Math.cos(an)) * 0 + t * 74)); }
        for (let i = 14; i >= 0; i--) { const t = i / 14; lame.push(loc(-8 - Math.sin(Math.PI * 0.05 + t * Math.PI * 0.72) * 34 + 46 * Math.sin(Math.PI * 0.05) + 6 * (1 - t), t * 70)); }
        forme(x, lame, ['#f2a86a', '#b8602e', '#4a1e0a'], 31, 0, 1.6); x.strokeStyle = 'rgba(255,230,190,.7)'; x.lineWidth = 1; trait(x, lame.slice(0, 15)); x.stroke(); };
      if (!frappe) faux();
      bras(x, -26, -150 + e, -34, -104 + e, 50, 1, 1.35, PIF, ORF, 8);
      // le pagne rouge et or
      forme(x, [[-20, -96 + e], [24, -96 + e], [20, -52 + e], [8, -48 + e], [4, -70 + e], [-6, -70 + e], [-10, -48 + e], [-22, -52 + e]], ROUGE, 32, 0, 1.3);
      plaque(x, [[-4, -92 + e], [10, -92 + e], [12, -54 + e], [2, -50 + e], [-6, -54 + e]], OR, [[3, -86 + e]]);
      forme(x, [[-24, -170 + e], [2, -180 + e], [28, -170 + e], [30, -120 + e], [22, -98 + e], [-20, -98 + e], [-28, -120 + e]], PI, 33, 6);        // le torse
      plaque(x, [[-26, -102 + e], [26, -102 + e], [24, -94 + e], [-24, -94 + e]], OR, [[-16, -98 + e], [0, -98 + e], [16, -98 + e]]);              // la ceinture
      gemme(x, 4, -142 + e, 9);
      plaque(x, [[-40, -176 + e], [-14, -180 + e], [-8, -150 + e], [-24, -138 + e], [-42, -150 + e]], ORF, [[-30, -168 + e]]);                    // l'épaulière du fond
      // la tête : un casque à crête rouge
      const hx = 4, hy = -198 + e;
      forme(x, [[hx - 12, hy - 10], [hx + 10, hy - 14], [hx + 16, hy + 8], [hx + 6, hy + 20], [hx - 10, hy + 18], [hx - 14, hy + 4]], PI, 34, 3);
      plaque(x, [[hx - 14, hy - 8], [hx + 2, hy - 20], [hx + 18, hy - 8], [hx + 16, hy + 2], [hx + 6, hy - 4], [hx - 10, hy + 2]], OR, [[hx + 2, hy - 12]]);
      for (let i = 0; i < 9; i++) { const a = -2.6 + i * 0.2; x.strokeStyle = TRAIT; x.lineWidth = 5; trait(x, [[hx + 2, hy - 16], [hx + 2 + Math.cos(a) * 24, hy - 16 + Math.sin(a) * 18]]); x.stroke(); x.strokeStyle = i % 2 ? '#d8392c' : '#a3201a'; x.lineWidth = 3.4; x.stroke(); }
      x.fillStyle = '#140606'; x.fillRect(hx - 2, hy, 14, 4); oeil(x, hx + 4, hy + 2, 2.6); oeil(x, hx + 12, hy + 2, 2.4);
      plaque(x, [[4, -180 + e], [34, -176 + e], [42, -150 + e], [26, -136 + e], [8, -146 + e]], OR, [[20, -168 + e], [32, -156 + e]]);            // l'épaulière de devant, au corbeau
      corbeau(x, 22, -160 + e, 13);
      const mp = arme ? [36, -196 + e] : frappe ? [70, -112 + e] : [44, -128 + e];
      bras(x, 26, -156 + e, mp[0], mp[1], 56, -1, 1.4, PI, OR, 8.5);
      if (frappe) faux();
    },
    // --- le mortier : une tortue de pierre à quatre pattes, une catapulte de bronze sur le dos, une boule de lave. Il tire de loin.
    cracheur(x, o) {
      const al = allure(o, 8), e = al.ecr, arme = o.etat === 'arme', frappe = o.etat === 'frappe';
      for (const [hx, f] of [[-48, 1], [44, 1]]) patte(x, hx + 14, -50 + e, hx + 22, -8 - al.lev[f] * 0.5, 40, hx > 0 ? -1 : 1, 1.4, PIF, ORF);
      // la catapulte : deux montants, l'axe, le bras, la cuillère
      const pv = [6, -108 + e], ang = arme ? 2.5 : frappe ? -1.2 : 1.9, L = 110, cx = pv[0] + Math.cos(Math.PI - ang) * L * 0.75, cy = pv[1] - Math.sin(Math.PI - ang) * L * 0.75 * -1;
      const bx = pv[0] - Math.cos(ang) * L, by = pv[1] - Math.sin(ang) * L;
      for (const c of [-1, 1]) forme(x, [[pv[0] - 26 + c * 4, -70 + e], [pv[0] - 3 + c * 4, pv[1] - 8], [pv[0] + 3 + c * 4, pv[1] - 8], [pv[0] + 26 + c * 4, -70 + e]], c < 0 ? ORF : OR, 0, 0, 1.4);
      x.lineCap = 'round'; x.strokeStyle = TRAIT; x.lineWidth = 9; trait(x, [[pv[0] + Math.cos(ang) * 30, pv[1] + Math.sin(ang) * 30], [bx, by]]); x.stroke(); x.strokeStyle = BOIS[1]; x.lineWidth = 6; x.stroke(); x.lineCap = 'butt';
      bague(x, pv[0], pv[1], bx, by, 0.35, 5, 4); bague(x, pv[0], pv[1], bx, by, 0.7, 5, 4);
      boule(x, pv[0], pv[1], 7);
      ell(x, bx, by + 6, 15, 7, TRAIT); ell(x, bx, by + 5, 13, 6, OR[1]);
      if (!frappe) { x.save(); x.shadowColor = '#ff3000'; x.shadowBlur = 16; x.beginPath(); x.arc(bx, by - 6, 13, 0, TAU); x.fillStyle = rad(x, bx - 3, by - 9, 1, 14, ['#ffe08a', '#ff6a1c', '#b8200a', '#4a0802']); x.fill(); x.restore();
        x.strokeStyle = 'rgba(40,0,0,.7)'; x.lineWidth = 1.4; trait(x, [[bx - 8, by - 10], [bx - 1, by - 4], [bx + 6, by - 12]]); x.stroke(); }
      // la carapace
      forme(x, [[-74, -46 + e], [-60, -84 + e], [-20, -102 + e], [30, -100 + e], [66, -78 + e], [76, -46 + e], [50, -30 + e], [-50, -30 + e]], PI, 41, 8);
      plaque(x, [[-66, -50 + e], [66, -52 + e], [70, -40 + e], [-70, -38 + e]], OR, [[-50, -44 + e], [-20, -45 + e], [10, -45 + e], [40, -46 + e]]);
      for (const [cx2, cy2, d] of [[-36, -72, -1], [30, -74, 1]]) { plaque(x, [[cx2 - 22, cy2 - 18 + e], [cx2 + 22, cy2 - 18 + e], [cx2 + 24, cy2 + 14 + e], [cx2 - 24, cy2 + 14 + e]], OR, [[cx2 - 18, cy2 - 14 + e], [cx2 + 18, cy2 - 14 + e]]); forme(x, [[cx2 - 18, cy2 - 14 + e], [cx2 + 18, cy2 - 14 + e], [cx2 + 20, cy2 + 10 + e], [cx2 - 20, cy2 + 10 + e]], PI, 42 + d, 2, 1.1); corbeau(x, cx2, cy2 - 2 + e, 14, d); }
      for (const [hx, f] of [[-48, 0], [44, 0]]) patte(x, hx, -40 + e, hx + (hx > 0 ? 8 : -4), -al.lev[f], 38, hx > 0 ? -1 : 1, 1.6);
      // la tête, basse, devant
      const tx = 74, ty = -48 + e;
      forme(x, [[tx - 18, ty - 18], [tx + 10, ty - 22], [tx + 26, ty - 6], [tx + 22, ty + 12], [tx - 6, ty + 14], [tx - 20, ty + 2]], PI, 43, 3);
      plaque(x, [[tx - 12, ty - 20], [tx + 12, ty - 24], [tx + 16, ty - 14], [tx - 8, ty - 10]], OR, [[tx + 2, ty - 18]]);
      oeil(x, tx + 4, ty - 4, 3); oeil(x, tx + 16, ty - 3, 2.8); gemme(x, tx + 4, ty + 22, 7);
    },
    // --- le cuirassé : tout en acier bleu nuit et or, voûté, des griffes ; un paratonnerre de cuivre sur la tête : on l'électrocute.
    chevalier(x, o) {
      const al = allure(o, 12), e = al.ecr, g = o.grille, A = g ? SUIE : ACB, AF = g ? SUIE : ACF, arme = o.etat === 'arme', frappe = o.etat === 'frappe';
      for (const [c, f] of [[1, 1], [-1, 0]]) patte(x, c * 22 + al.bal, -74 + e, c * 28 + 6, -al.lev[f], 72, 1, 1.75, f ? AF : A, f ? ORF : OR);
      bras(x, -36, -136 + e, -44, -66 + e, 76, 1, 1.6, AF, ORF);
      griffes(x, -44, -56 + e, 1.6, -1);
      // la carapace : des plaques qui se chevauchent
      const P = [[-40, -150 + e], [-10, -172 + e], [30, -170 + e], [52, -140 + e], [50, -92 + e], [30, -70 + e], [-30, -70 + e], [-48, -100 + e]];
      forme(x, P, A, 51, 0, 1.8);
      for (let i = 0; i < 4; i++) { const y = -158 + i * 22 + e; x.strokeStyle = OR[1]; x.lineWidth = 2.4; x.beginPath(); x.moveTo(-44 + i * 2, y + 8); x.quadraticCurveTo(6, y - 6, 50 - i * 2, y + 6); x.stroke(); x.strokeStyle = TRAIT; x.lineWidth = 0.8; x.stroke(); }
      for (let i = 0; i < 6; i++) ell(x, -30 + i * 14, -146 + (i % 2) * 22 + e, 1.6, 1.6, OR[0]);
      x.save(); x.globalAlpha = 0.5; x.fillStyle = '#ffffff'; poly(x, [[-26, -160 + e], [-8, -168 + e], [-14, -150 + e]]); x.fill(); x.restore();
      gemme(x, 10, -112 + e, 11, 14, g ? 0.2 : 1);
      plaque(x, [[14, -176 + e], [48, -170 + e], [60, -136 + e], [40, -122 + e], [18, -136 + e]], g ? SUIE : OR, [[28, -166 + e], [48, -150 + e]]);
      forme(x, [[20, -170 + e], [44, -166 + e], [53, -139 + e], [39, -128 + e], [23, -139 + e]], A, 52, 0, 1.1); if (!g) corbeau(x, 36, -150 + e, 14, 1);
      // la tête enfoncée dans les épaules, une visière, les yeux rouges
      const hx = 12, hy = -172 + e;
      forme(x, [[hx - 18, hy - 4], [hx - 4, hy - 22], [hx + 18, hy - 22], [hx + 28, hy - 2], [hx + 18, hy + 12], [hx - 12, hy + 12]], A, 53, 0, 1.6);
      plaque(x, [[hx - 10, hy - 18], [hx + 2, hy - 28], [hx + 22, hy - 24], [hx + 18, hy - 16]], g ? SUIE : OR, [[hx + 8, hy - 22]]);
      x.fillStyle = '#080404'; poly(x, [[hx - 6, hy - 6], [hx + 24, hy - 8], [hx + 22, hy + 2], [hx - 4, hy + 2]]); x.fill();
      if (!g) { oeil(x, hx + 4, hy - 3, 3); oeil(x, hx + 16, hy - 4, 3); }
      tige(x, hx + 6, hy - 26, 26, g);
      if (g) fumee(x, hx + 6, hy - 44, 4, 0.8);
      const mp = arme ? [52, -190 + e] : frappe ? [74, -60 + e] : [56, -66 + e];
      bras(x, 42, -138 + e, mp[0], mp[1], 80, -1, 1.7, A, g ? SUIE : OR);
      griffes(x, mp[0], mp[1] + 8, 1.7, 1);
    },
    // --- le souffleur : un soufflet de forge de cuir sur le dos, un pavillon de bronze devant. Il aspire, puis il souffle.
    souffleur(x, o) {
      const al = allure(o, 10), e = al.ecr, gon = o.gonfle || 0;
      for (const [c, f] of [[1, 1], [-1, 0]]) patte(x, c * 15 + al.bal, -62 + e, c * 18 + 3, -al.lev[f], 60, 1, 1.3, f ? PIF : PI, f ? ORF : OR);
      // le soufflet, dans le dos
      const sx = -34, sy = -100 + e, sw = 20 + gon * 10;
      forme(x, [[sx - 8, sy - 30], [sx + 16, sy - 34], [sx + 16, sy + 30], [sx - 8, sy + 26]], BOIS, 61, 0, 1.4);
      x.beginPath(); x.moveTo(sx + 16, sy - 32); x.quadraticCurveTo(sx - sw - 10, sy, sx + 16, sy + 30); x.closePath(); x.fillStyle = lin(x, sx - sw, sy, sx + 16, sy, CUIR); x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 1.4; x.stroke();
      x.strokeStyle = 'rgba(30,15,5,.6)'; x.lineWidth = 1; for (const u of [0.3, 0.6]) { x.beginPath(); x.moveTo(sx + 16, sy - 32 + u * 10); x.quadraticCurveTo(sx - sw * (1 - u) - 4, sy, sx + 16, sy + 30 - u * 10); x.stroke(); }
      forme(x, [[-24, -134 + e], [20, -140 + e], [30, -96 + e], [20, -64 + e], [-20, -64 + e], [-30, -96 + e]], PI, 62, 5);
      bras(x, -20, -124 + e, -28, -80 + e, 46, 1, 1.15, PIF, ORF, 7);
      gemme(x, -2, -102 + e, 8);
      // le pavillon de bronze, devant la poitrine
      x.beginPath(); x.moveTo(4, -98 + e); x.lineTo(34, -104 + e - gon * 2); x.quadraticCurveTo(58, -122 + e, 56, -100 + e); x.quadraticCurveTo(58, -76 + e, 34, -90 + e); x.lineTo(4, -90 + e); x.closePath();
      x.fillStyle = lin(x, 4, -120 + e, 56, -80 + e, OR); x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 1.5; x.stroke(); ell(x, 55, -100 + e, 5, 15, '#2a1404'); ell(x, 55, -100 + e, 3, 12, '#6a3c14');
      const hx = 4, hy = -150 + e;
      forme(x, [[hx - 14, hy - 10], [hx + 10, hy - 16], [hx + 20, hy], [hx + 12, hy + 14], [hx - 12, hy + 12]], PI, 63, 2);
      plaque(x, [[hx - 14, hy - 10], [hx + 2, hy - 20], [hx + 18, hy - 12], [hx + 10, hy - 6]], OR, [[hx + 2, hy - 14]]);
      oeil(x, hx + 4, hy, 2.8); oeil(x, hx + 14, hy - 1, 2.6);
      plaque(x, [[6, -142 + e], [30, -138 + e], [36, -114 + e], [22, -106 + e], [8, -116 + e]], OR, [[18, -132 + e]]); corbeau(x, 21, -123 + e, 11);
      bras(x, 26, -120 + e, 44, -72 + e, 52, -1, 1.2, PI, OR, 7);
    },
    // --- le porte-pieux : une lampe de mineur au front, un maillet, une hotte de pieux de fer. Il plante des barricades.
    porteur(x, o) {
      const al = allure(o, 10), e = al.ecr, arme = o.etat === 'arme' || o.etat === 'plante';
      for (const [c, f] of [[1, 1], [-1, 0]]) patte(x, c * 15 + al.bal, -60 + e, c * 18 + 3, -al.lev[f], 58, 1, 1.3, f ? PIF : PI, f ? ORF : OR);
      // la hotte et ses pieux
      for (let i = 0; i < 5; i++) { const px = -46 + i * 6, py = -168 + e + (i % 2) * 6; x.strokeStyle = TRAIT; x.lineWidth = 5; trait(x, [[px, py], [px + 8, py + 70]]); x.stroke(); x.strokeStyle = '#7d8896'; x.lineWidth = 3; x.stroke();
        poly(x, [[px - 3, py + 2], [px, py - 8], [px + 3, py + 2]]); x.fillStyle = '#b9c3cf'; x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 1; x.stroke(); }
      forme(x, [[-52, -138 + e], [-16, -144 + e], [-10, -86 + e], [-46, -80 + e]], BOIS, 71, 0, 1.4);
      for (const u of [0.25, 0.75]) bague(x, -50, mel(-138, -80, u) + e, -12, mel(-144, -86, u) + e, 0.5, 4, 40);
      forme(x, [[-24, -132 + e], [18, -138 + e], [28, -96 + e], [20, -62 + e], [-20, -62 + e], [-28, -96 + e]], PI, 72, 5);
      gemme(x, 0, -100 + e, 8);
      const hx = 4, hy = -148 + e;
      forme(x, [[hx - 14, hy - 10], [hx + 10, hy - 16], [hx + 20, hy], [hx + 12, hy + 14], [hx - 12, hy + 12]], PI, 73, 2);
      plaque(x, [[hx - 14, hy - 8], [hx + 4, hy - 18], [hx + 20, hy - 8], [hx + 18, hy - 2], [hx - 12, hy - 2]], OR, []);
      x.save(); x.shadowColor = '#ffd060'; x.shadowBlur = 14; ell(x, hx + 18, hy - 8, 5, 5, '#fff3b0'); x.restore(); ell(x, hx + 18, hy - 8, 6, 6, null); x.strokeStyle = TRAIT; x.lineWidth = 1.4; x.stroke();
      x.save(); x.globalAlpha = 0.18; poly(x, [[hx + 20, hy - 12], [hx + 70, hy - 26], [hx + 74, hy + 10], [hx + 20, hy - 4]]); x.fillStyle = '#ffe9a0'; x.fill(); x.restore();
      oeil(x, hx + 4, hy + 2, 2.8); oeil(x, hx + 14, hy + 1, 2.6);
      plaque(x, [[6, -140 + e], [30, -136 + e], [36, -112 + e], [22, -104 + e], [8, -114 + e]], OR, [[18, -130 + e]]); corbeau(x, 21, -121 + e, 11);
      // le maillet
      const mp = arme ? [30, -170 + e] : [44, -76 + e], ha = arme ? -1.9 : -0.5, tx = mp[0] + Math.cos(ha) * 46, ty = mp[1] + Math.sin(ha) * 46;
      x.lineCap = 'round'; x.strokeStyle = TRAIT; x.lineWidth = 6; trait(x, [[mp[0], mp[1]], [tx, ty]]); x.stroke(); x.strokeStyle = BOIS[1]; x.lineWidth = 3.6; x.stroke(); x.lineCap = 'butt';
      x.save(); x.translate(tx, ty); x.rotate(ha + Math.PI / 2); forme(x, [[-16, -9], [16, -9], [16, 9], [-16, 9]], PI, 74, 2); plaque(x, [[-17, -10], [-11, -10], [-11, 10], [-17, 10]], OR); plaque(x, [[11, -10], [17, -10], [17, 10], [11, 10]], OR); x.restore();
      bras(x, 24, -118 + e, mp[0], mp[1], 52, -1, 1.2, PI, OR, 7);
    },
    // --- le Colosse d'acier (le mini-boss) : le colosse sous une armure d'acier bleu nuit, deux paratonnerres de cuivre.
    //     Mouillé puis électrocuté, son armure tombe : dessous, le colosse de pierre, son fourneau, ses cheminées (o.denude).
    colosse(x, o) {
      const nu = o.denude, A = nu ? PI : ACB, AF = nu ? PIF : ACF, al = allure(o, 12), e = al.ecr, arme = o.etat === 'arme', frappe = o.etat === 'frappe';
      for (const [c, f] of [[1, 1], [-1, 0]]) patte(x, c * 36 + al.bal, -74 + e, c * 40 + 5, -al.lev[f], 70, 1, 2.5, f ? AF : A, f ? ORF : OR);
      bras(x, -66, -186 + e, -78, -88 + e, 104, 1, 2.6, AF, ORF, 20);
      if (nu) for (const c of [-1, 1]) { const cx = c * 24 - 6; forme(x, [[cx - 9, -240 + e], [cx + 9, -240 + e], [cx + 11, -198 + e], [cx - 11, -198 + e]], OR, 0, 0, 1.4); plaque(x, [[cx - 11, -244 + e], [cx + 11, -244 + e], [cx + 9, -236 + e], [cx - 9, -236 + e]], OR); fumee(x, cx, -252 + e, 5, 1.2); }
      // le torse massif
      const T = [[-70, -208 + e], [-34, -232 + e], [34, -232 + e], [72, -206 + e], [74, -130 + e], [50, -86 + e], [-48, -86 + e], [-72, -130 + e]];
      forme(x, T, A, 81, nu ? 8 : 0, 2);
      if (nu) { x.save(); x.shadowColor = '#ff2010'; x.shadowBlur = 5; x.strokeStyle = '#ff4a2a'; x.lineWidth = 1.4; for (const l of [[[-64, -150], [-52, -140], [-56, -122]], [[60, -170], [50, -160], [54, -140]], [[-30, -100], [-20, -110]]]) { trait(x, l.map(p => [p[0], p[1] + e])); x.stroke(); } x.restore(); }
      else { for (let i = 0; i < 4; i++) { const y = -214 + i * 30 + e; x.strokeStyle = OR[1]; x.lineWidth = 3; x.beginPath(); x.moveTo(-68, y + 10); x.quadraticCurveTo(0, y - 8, 70, y + 10); x.stroke(); x.strokeStyle = TRAIT; x.lineWidth = 0.9; x.stroke(); }
        x.save(); x.globalAlpha = 0.45; x.fillStyle = '#fff'; poly(x, [[-56, -206 + e], [-30, -224 + e], [-40, -196 + e]]); x.fill(); x.restore(); }
      fourneau(x, 2, -156 + e, 30, 32, nu ? 1.2 : 0.7);
      plaque(x, [[-74, -110 + e], [76, -110 + e], [70, -96 + e], [-70, -96 + e]], OR, [[-50, -103 + e], [-16, -103 + e], [18, -103 + e], [50, -103 + e]]);
      // la tête, petite, enfoncée, une couronne de pointes
      const hx = 4, hy = -238 + e;
      forme(x, [[hx - 22, hy - 4], [hx - 10, hy - 20], [hx + 14, hy - 20], [hx + 26, hy - 2], [hx + 16, hy + 12], [hx - 16, hy + 12]], A, 82, 2);
      for (let i = 0; i < 5; i++) { const px = hx - 16 + i * 8; poly(x, [[px - 4, hy - 16], [px, hy - 30 - (i % 2) * 6], [px + 4, hy - 16]]); x.fillStyle = lin(x, px, hy - 30, px, hy - 16, OR); x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 1; x.stroke(); }
      oeil(x, hx - 4, hy - 2, 3.6); oeil(x, hx + 12, hy - 3, 3.4);
      if (!nu) { tige(x, -50, -212 + e, 34, o.grille); tige(x, 56, -212 + e, 34, o.grille); }
      for (const [c, d] of [[-1, -1], [1, 1]]) { const sx = c * 66; plaque(x, [[sx - 30, -232 + e], [sx + 30, -232 + e], [sx + 34, -190 + e], [sx - 34, -186 + e]], c < 0 ? ORF : OR, [[sx - 22, -226 + e], [sx + 22, -226 + e]]);
        forme(x, [[sx - 24, -226 + e], [sx + 24, -226 + e], [sx + 27, -194 + e], [sx - 27, -191 + e]], c < 0 ? AF : A, 83 + c, nu ? 2 : 0, 1.2); corbeau(x, sx, -210 + e, 20, d); }
      const mp = arme ? [96, -270 + e] : frappe ? [104, -40 + e] : [90, -80 + e];
      bras(x, 66, -186 + e, mp[0], mp[1], 108, -1, 2.8, A, OR, 22);
    },
    // --- le Glouton : une marmite de pierre. Son fourneau est sa gueule (des dents de fer) ; une fourchette, un bavoir. Il veut un gâteau.
    glouton(x, o) {
      const al = allure(o, 8), e = al.ecr, bou = o.dort ? 0 : (o.bouche == null ? 0.6 : o.bouche), gon = o.gonfle || 0;
      for (const [c, f] of [[1, 1], [-1, 0]]) patte(x, c * 40 + al.bal, -50 + e, c * 44 + 5, -al.lev[f], 46, 1, 2.3, f ? PIF : PI, f ? ORF : OR);
      // la fourchette, tenue derrière
      x.lineCap = 'round'; x.strokeStyle = TRAIT; x.lineWidth = 7; trait(x, [[-84, -40 + e], [-84, -200 + e]]); x.stroke(); x.strokeStyle = '#8f949c'; x.lineWidth = 4.6; x.stroke(); x.lineCap = 'butt';
      forme(x, [[-100, -196 + e], [-68, -196 + e], [-72, -176 + e], [-96, -176 + e]], ['#c9ced6', '#7b818a', '#2a2e34'], 0, 0, 1.4);
      for (let i = 0; i < 4; i++) forme(x, [[-99 + i * 9, -238 + e], [-94 + i * 9, -238 + e], [-94 + i * 9, -196 + e], [-99 + i * 9, -196 + e]], ['#d7dbe2', '#868c95', '#2a2e34'], 0, 0, 1.1);
      bras(x, -66, -154 + e, -84, -112 + e, 52, 1, 2.1, PIF, ORF, 0); poing(x, -84, -112 + e, 15, PIF);
      // le ventre-marmite
      const R = 78 + gon * 10, cy = -122 + e;
      x.beginPath(); x.ellipse(0, cy, R, R * 0.86, 0, 0, TAU); x.fillStyle = rad(x, -R * 0.35, cy - R * 0.4, R * 0.1, R * 1.2, PI); x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 2; x.stroke();
      x.save(); x.beginPath(); x.ellipse(0, cy, R, R * 0.86, 0, 0, TAU); x.clip(); const r = alea(91);
      for (let i = 0; i < 14; i++) { const px = (r() * 2 - 1) * R, py = cy + (r() * 2 - 1) * R * 0.8; poly(x, [[px - 14, py], [px, py - 10], [px + 14, py + 2], [px, py + 11]]); x.strokeStyle = 'rgba(70,35,30,.28)'; x.lineWidth = 1; x.stroke(); }
      x.fillStyle = 'rgba(40,10,10,.16)'; x.fillRect(-R, cy + R * 0.4, R * 2, R); x.restore();
      for (const dy of [-0.3, 0.5]) plaque(x, [[-R * 0.96, cy + R * dy - 4], [R * 0.96, cy + R * dy - 4], [R * 0.94, cy + R * dy + 5], [-R * 0.94, cy + R * dy + 5]], OR, [[-R * 0.6, cy + R * dy], [0, cy + R * dy + 0.5], [R * 0.6, cy + R * dy]], 1.4);
      // la gueule-fourneau
      const gw = 40, gh = 8 + bou * 24, gy = cy + 18;
      plaque(x, [[-gw - 8, gy - gh - 8], [gw + 8, gy - gh - 8], [gw + 10, gy + gh + 8], [-gw - 10, gy + gh + 8]], OR, [[-gw - 2, gy - gh - 4], [gw + 2, gy - gh - 4], [-gw - 2, gy + gh + 4], [gw + 2, gy + gh + 4]], 1.6);
      x.save(); x.shadowColor = '#ff3000'; x.shadowBlur = o.dort ? 4 : 16; ell(x, 0, gy, gw, gh, null); x.fillStyle = rad(x, 0, gy + gh * 0.3, 1, gw * 1.2, o.dort ? ['#c25020', '#5a1206', '#1a0402'] : ['#fff1b0', '#ff9a2a', '#d0280a', '#3a0602']); x.fill(); x.restore();
      for (let i = 0; i < 8; i++) { const dx = -gw + 6 + i * (gw * 2 - 12) / 7, yy = gy - Math.sqrt(Math.max(0, 1 - (dx / gw) ** 2)) * gh; poly(x, [[dx - 4, yy - 1], [dx + 4, yy - 1], [dx, yy + 7 + bou * 3]]); x.fillStyle = '#c8ccd2'; x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 0.9; x.stroke();
        const y2 = gy + Math.sqrt(Math.max(0, 1 - (dx / gw) ** 2)) * gh; poly(x, [[dx - 4, y2 + 1], [dx + 4, y2 + 1], [dx, y2 - 7 - bou * 3]]); x.fillStyle = '#c8ccd2'; x.fill(); x.stroke(); }
      // le bavoir de bronze, au-dessus de la gueule
      plaque(x, [[-34, cy - R * 0.72], [34, cy - R * 0.72], [24, cy - 22], [0, cy - 12], [-24, cy - 22]], OR, [[-26, cy - R * 0.68], [26, cy - R * 0.68]], 1.5);
      x.strokeStyle = '#7a4a14'; x.lineWidth = 1.2; x.beginPath(); x.ellipse(0, cy - R * 0.5, 9, 6, 0, 0, TAU); x.stroke();
      gemme(x, 46, cy - R * 0.44, 10, 13, o.dort ? 0.3 : 1);
      // la tête, avec son couvercle
      const hx = 4, hy = cy - R * 0.88 - 22;
      forme(x, [[hx - 28, hy + 18], [hx - 26, hy - 8], [hx + 26, hy - 10], [hx + 30, hy + 16], [hx + 10, hy + 26], [hx - 14, hy + 26]], PI, 92, 3);
      ell(x, hx, hy - 12, 34, 8, TRAIT); ell(x, hx, hy - 13, 32, 6.5, OR[1]); ell(x, hx - 4, hy - 15, 22, 3, OR[0]); boule(x, hx, hy - 22, 5);
      if (o.dort) { x.strokeStyle = '#2a0606'; x.lineWidth = 2; for (const ex of [hx - 10, hx + 12]) { x.beginPath(); x.arc(ex, hy + 6, 5, 0.2, Math.PI - 0.2); x.stroke(); } }
      else { oeil(x, hx - 10, hy + 6, 4); oeil(x, hx + 12, hy + 5, 4); x.strokeStyle = '#3a1a14'; x.lineWidth = 2.4; trait(x, [[hx - 18, hy - 2], [hx - 2, hy + 2]]); x.stroke(); trait(x, [[hx + 4, hy + 1], [hx + 20, hy - 3]]); x.stroke(); }
      for (const [c, d] of [[-1, -1], [1, 1]]) { const sx = c * 64; plaque(x, [[sx - 24, -206 + e - gon * 6], [sx + 24, -206 + e - gon * 6], [sx + 28, -170 + e], [sx - 28, -168 + e]], c < 0 ? ORF : OR, [[sx - 16, -200 + e]]);
        forme(x, [[sx - 19, -201 + e - gon * 6], [sx + 19, -201 + e - gon * 6], [sx + 22, -174 + e], [sx - 22, -172 + e]], c < 0 ? PIF : PI, 93 + c, 2, 1.2); corbeau(x, sx, -188 + e, 16, d); }
      bras(x, 66, -160 + e, 88, -100 + e, 64, -1, 2.2, PI, OR, 16);
    },
    // --- le Frileux : grand, maigre, tout en glace ; il se serre dans ses bras, son fourneau est éteint (une petite flamme bleue).
    //     chaud (0 à 1) : la glace fond, le feu revient, la pierre rosit, il ouvre les bras.
    frileux(x, o) {
      const c = o.chaud || 0, al = allure(o, 12), e = al.ecr;
      const melp = (a, b) => a.map((v, i) => { const A = parseInt(v.slice(1), 16), B = parseInt(b[i].slice(1), 16); const m = s => Math.round(mel((A >> s) & 255, (B >> s) & 255, c)); return '#' + ((1 << 24) + (m(16) << 16) + (m(8) << 8) + m(0)).toString(16).slice(1); });
      const G = melp(GLA, PI), GF = melp(GLAF, PIF);
      for (const [cc, f] of [[1, 1], [-1, 0]]) patte(x, cc * 20 + al.bal, -96 + e, cc * 24 + 4, -al.lev[f], 94, 1, 1.7, f ? GF : G, f ? ORF : OR);
      const ouvert = c > 0.5;
      if (ouvert) bras(x, -36, -196 + e, -96, -230 + e, 96, 1, 1.6, GF, ORF, 12);
      forme(x, [[-38, -206 + e], [-4, -222 + e], [36, -208 + e], [40, -150 + e], [26, -104 + e], [-24, -104 + e], [-38, -150 + e]], G, 101, 5);
      fourneau(x, 2, -168 + e, 18, 18, c > 0.3 ? c : 0.6, c <= 0.3);
      gemme(x, 2, -122 + e, 9, 12, 0.25 + c * 0.75);
      if (c > 0.2) { x.save(); x.shadowColor = '#ff4010'; x.shadowBlur = 5; x.strokeStyle = `rgba(255,90,40,${c})`; x.lineWidth = 1.3; for (const l of [[[-30, -190], [-20, -176], [-26, -160]], [[30, -180], [20, -168]], [[-20, -120], [-10, -130]]]) { trait(x, l.map(p => [p[0], p[1] + e])); x.stroke(); } x.restore(); }
      // la tête : longue, triste
      const hx = 6, hy = -238 + e;
      forme(x, [[hx - 14, hy - 14], [hx + 10, hy - 20], [hx + 20, hy - 2], [hx + 14, hy + 20], [hx - 8, hy + 24], [hx - 16, hy + 6]], G, 102, 3);
      oeil(x, hx - 2, hy, 3); oeil(x, hx + 12, hy - 1, 2.8);
      x.strokeStyle = '#2a1a1a'; x.lineWidth = 1.6; x.beginPath(); if (ouvert) x.arc(hx + 4, hy + 8, 6, 0.3, Math.PI - 0.3); else x.arc(hx + 4, hy + 16, 6, Math.PI + 0.4, -0.4); x.stroke();
      for (const [cc, d] of [[-1, -1], [1, 1]]) { const sx = cc * 44; plaque(x, [[sx - 22, -224 + e], [sx + 22, -224 + e], [sx + 26, -190 + e], [sx - 26, -188 + e]], cc < 0 ? ORF : OR, [[sx - 14, -218 + e], [sx + 14, -218 + e]]);
        forme(x, [[sx - 17, -219 + e], [sx + 17, -219 + e], [sx + 20, -194 + e], [sx - 20, -192 + e]], cc < 0 ? GF : G, 103 + cc, 2, 1.2); corbeau(x, sx, -206 + e, 15, d); }
      if (ouvert) bras(x, 44, -196 + e, 108, -232 + e, 100, -1, 1.7, G, OR, 13);
      else { bras(x, 42, -196 + e, -22, -170 + e, 100, -1, 1.7, G, OR, 12); bras(x, -40, -196 + e, 30, -150 + e, 100, 1, 1.6, G, OR, 12); }
      // la glace : des glaçons (ou des gouttes quand il chauffe), du givre
      const gl = [[-40, -188], [-28, -104], [-6, -104], [16, -104], [40, -188], [-60, -192], [62, -190], [14, -218], [-10, -216]];
      for (const [gx, gy] of gl) { const L = (1 - c) * 16 + 3; if (c < 0.8) { poly(x, [[gx - 3, gy + e], [gx + 3, gy + e], [gx, gy + L + e]]); x.fillStyle = `rgba(230,248,255,${0.9 - c})`; x.fill(); x.strokeStyle = `rgba(60,120,160,${0.8 - c})`; x.lineWidth = 0.9; x.stroke(); }
        if (c > 0.3) ell(x, gx, gy + L + 6 + e, 1.8, 2.8, `rgba(160,220,255,${c * 0.8})`); }
      if (c > 0.3) for (let i = 0; i < 3; i++) ell(x, -10 + i * 14, -250 + e - i * 6, 8 + i * 2, 5, `rgba(255,255,255,${0.25 * c})`);
    },
    // --- le Singe : un petit torse, deux bras immenses à griffes, un museau de bronze, des boulons pour oreilles, une queue en chaîne.
    singe(x, o) {
      const al = allure(o, 8), e = al.ecr, bal = o.balance || 0;
      // la queue en chaîne
      let px = -40, py = -100 + e; for (let i = 0; i < 9; i++) { const a = -2.2 + i * 0.26, nx = px - 10 + Math.cos(a) * 4, ny = py - 9 + Math.sin(a) * 2; x.strokeStyle = TRAIT; x.lineWidth = 2.6; x.beginPath(); x.ellipse((px + nx) / 2, (py + ny) / 2, 6, 3.2, Math.atan2(ny - py, nx - px), 0, TAU); x.stroke(); x.strokeStyle = OR[1]; x.lineWidth = 1.6; x.stroke(); px = nx; py = ny; }
      for (const [c, f] of [[1, 1], [-1, 0]]) patte(x, c * 24 + al.bal, -74 + e, c * 28 + 5, -al.lev[f], 66, 1, 1.7, f ? PIF : PI, f ? ORF : OR);
      bras(x, -50, -170 + e - bal * 40, -96, -6 + e - bal * 160, 170, 1, 2.6, PIF, ORF, 0); griffes(x, -96, e - bal * 160, 2.4, -1); poing(x, -96, -14 + e - bal * 160, 15, PIF);
      forme(x, [[-46, -178 + e], [0, -196 + e], [44, -178 + e], [44, -120 + e], [24, -82 + e], [-26, -82 + e], [-44, -120 + e]], PI, 111, 6);
      gemme(x, 2, -138 + e, 11);
      const hx = 22, hy = -200 + e;
      forme(x, [[hx - 26, hy - 6], [hx - 12, hy - 26], [hx + 14, hy - 26], [hx + 28, hy - 4], [hx + 26, hy + 16], [hx - 20, hy + 16]], PI, 112, 3);
      for (const c of [-1, 1]) { boule(x, hx + c * 26, hy - 2, 6, OR); ell(x, hx + c * 26, hy - 2, 2.4, 2.4, '#3a2208'); }
      plaque(x, [[hx - 4, hy], [hx + 20, hy - 2], [hx + 26, hy + 14], [hx + 6, hy + 20], [hx - 6, hy + 12]], OR, [[hx + 10, hy + 10]]);
      x.fillStyle = '#1a0a04'; ell(x, hx + 12, hy + 4, 2, 1.4, '#1a0a04'); ell(x, hx + 20, hy + 4, 2, 1.4, '#1a0a04');
      x.strokeStyle = '#3a1a14'; x.lineWidth = 3; trait(x, [[hx - 16, hy - 12], [hx + 18, hy - 14]]); x.stroke();
      oeil(x, hx - 6, hy - 6, 3.4); oeil(x, hx + 12, hy - 7, 3.2);
      for (const [c, d] of [[-1, -1], [1, 1]]) { const sx = c * 50; plaque(x, [[sx - 22, -196 + e], [sx + 22, -196 + e], [sx + 26, -160 + e], [sx - 26, -158 + e]], c < 0 ? ORF : OR, [[sx - 14, -190 + e]]);
        forme(x, [[sx - 17, -191 + e], [sx + 17, -191 + e], [sx + 20, -164 + e], [sx - 20, -162 + e]], c < 0 ? PIF : PI, 113 + c, 2, 1.2); corbeau(x, sx, -177 + e, 15, d); }
      bras(x, 52, -170 + e - bal * 40, 106, -6 + e - bal * 160, 172, -1, 2.7, PI, OR, 0); poing(x, 106, -14 + e - bal * 160, 16, PI); griffes(x, 106, e - bal * 160, 2.5, 1);
    },
    // --- le Sauteur : un corps rond de pierre sur deux gros ressorts d'acier, deux antennes à ressort. ressort : 1 écrasé, 0 détendu.
    sauteur(x, o) {
      const rs = o.ressort == null ? 0.4 : o.ressort, h = mel(118, 70, rs), e = 0;
      const spire = (bx, by, H, w, n, pal) => { for (let i = n; i >= 0; i--) { const y = by - H * i / n; x.strokeStyle = TRAIT; x.lineWidth = 6.4; x.beginPath(); x.ellipse(bx, y, w, w * 0.32, 0, Math.PI, TAU); x.stroke(); x.strokeStyle = pal[1]; x.lineWidth = 4.2; x.stroke(); }
        for (let i = n; i >= 0; i--) { const y = by - H * i / n; x.strokeStyle = TRAIT; x.lineWidth = 6.4; x.beginPath(); x.ellipse(bx, y, w, w * 0.32, 0, 0, Math.PI); x.stroke(); x.strokeStyle = pal[0]; x.lineWidth = 4.2; x.stroke(); x.strokeStyle = 'rgba(255,255,255,.7)'; x.lineWidth = 1; x.stroke(); } };
      const ACI = ['#e9eef4', '#9aa6b4', '#3a4450'];
      for (const [c, f] of [[1, 1], [-1, 0]]) { const fx = c * 34 + 6; forme(x, [[fx - 18, -12], [fx + 18, -12], [fx + 22, -2], [fx - 20, -2]], f ? ORF : OR, 0, 0, 1.3); griffes(x, fx + 8, 0, 1.8, 1, f ? ORF : OR); spire(fx, -12, h - 28, 17, 6, ACI); boule(x, fx, -h + 6, 9, f ? ORF : OR); }
      const cy = -h - 64;
      x.beginPath(); x.ellipse(4, cy, 74, 70, 0, 0, TAU); x.fillStyle = rad(x, -24, cy - 30, 6, 92, PI); x.fill(); x.strokeStyle = TRAIT; x.lineWidth = 2; x.stroke();
      x.save(); x.beginPath(); x.ellipse(4, cy, 74, 70, 0, 0, TAU); x.clip(); const r = alea(121);
      for (let i = 0; i < 12; i++) { const px = (r() * 2 - 1) * 70, py = cy + (r() * 2 - 1) * 64; poly(x, [[px - 14, py], [px, py - 10], [px + 14, py + 2], [px, py + 11]]); x.strokeStyle = 'rgba(70,35,30,.28)'; x.lineWidth = 1; x.stroke(); }
      x.fillStyle = 'rgba(40,10,10,.16)'; x.fillRect(-80, cy + 30, 170, 60); x.restore();
      plaque(x, [[-66, cy + 30], [72, cy + 30], [64, cy + 42], [-58, cy + 42]], OR, [[-40, cy + 36], [0, cy + 37], [40, cy + 36]], 1.4);
      gemme(x, 10, cy + 6, 13);
      // le visage et les antennes
      plaque(x, [[-34, cy - 54], [42, cy - 54], [40, cy - 44], [-32, cy - 44]], OR, [[-20, cy - 49], [26, cy - 49]], 1.3);
      oeil(x, -6, cy - 28, 4.4); oeil(x, 24, cy - 29, 4.2);
      x.strokeStyle = '#3a1a14'; x.lineWidth = 3; trait(x, [[-16, cy - 40], [2, cy - 34]]); x.stroke(); trait(x, [[16, cy - 35], [34, cy - 42]]); x.stroke();
      x.fillStyle = '#2a0606'; poly(x, [[-8, cy - 10], [28, cy - 12], [22, cy - 2], [-2, cy - 1]]); x.fill(); for (let i = 0; i < 5; i++) { const dx = -4 + i * 7; poly(x, [[dx, cy - 10], [dx + 4, cy - 10.5], [dx + 2, cy - 5]]); x.fillStyle = '#e8e2d4'; x.fill(); }
      for (const [ax, w] of [[-14, 1], [24, 1]]) { for (let i = 0; i < 7; i++) { const y = cy - 62 - i * 6; x.strokeStyle = '#3a4450'; x.lineWidth = 1.6; x.beginPath(); x.ellipse(ax + (i % 2 ? 2 : -2), y, 4, 1.6, 0, 0, TAU); x.stroke(); } boule(x, ax, cy - 110, 5.5); }
      for (const [c, d] of [[-1, -1], [1, 1]]) { const sx = c * 62 + 4; plaque(x, [[sx - 24, cy - 40], [sx + 24, cy - 40], [sx + 28, cy - 4], [sx - 28, cy - 2]], c < 0 ? ORF : OR, [[sx - 16, cy - 34]]);
        forme(x, [[sx - 19, cy - 35], [sx + 19, cy - 35], [sx + 22, cy - 8], [sx - 22, cy - 6]], c < 0 ? PIF : PI, 123 + c, 2, 1.2); corbeau(x, sx, cy - 21, 15, d); }
      for (const c of [-1, 1]) { bras(x, c * 74 + 4, cy - 10, c * 104 + 4, cy + 26, 52, -c, 1.4, PI, OR, 0); griffes(x, c * 104 + 4, cy + 34, 1.5, c); }
    },
  };

  // le peintre d'un golem, mis à la taille décidée (héros = 100), retourné vers la gauche si dir < 0
  function peindre(x, type, o = {}, dir = 1) {
    const k = TAILLES[type] * 100 / DESSIN[type];
    x.save(); x.scale(dir * k, k); PEINTRES[type](x, o); x.restore();
  }
  const haut = type => TAILLES[type] * 100;
  return { PEINTRES, TAILLES, NOMS, DESSIN, BOITE, peindre, haut };
})();
