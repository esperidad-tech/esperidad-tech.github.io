// ===== LE DÉCOR (version 10 — 5 décembre) : le temple de Romain (son image, Higgsfield, 28 nov.) =====
// Debout, l'image du temple remplit la hauteur de l'écran ; plus large (tablette couchée, ordinateur), la salle large continue sur
// les côtés (son milieu EST l'image debout : rien ne bouge quand on tourne l'écran). Grosbec est en haut des marches, devant la
// porte blanche ; les golems sortent de portails d'énergie rouge, sur le parvis.
// LA LOGIQUE DU JEU NE CHANGE PAS : ses positions (x, y) restent celles du jeu d'avant. Seul le DESSIN les pose sur le parvis
// peint : x reste x (la fuite des dalles de l'image est celle de l'ancienne place) ; y est ramené entre le pied des marches et le
// Barde ; la taille suit la perspective de l'image (proportionnelle à la distance à l'horizon).
const Decor = (() => {
  const { TAU, toile, lueur, poser, sprite, rad, mel } = Ou;
  const COUL = ['255,90,140', '90,210,255', '255,210,63', '170,125,255', '120,255,170', '255,150,60'];
  // l'image debout : 2160 × 3840 ; l'horizon des dalles (v = 264) ; le fond du parvis, au pied des marches, à côté des portails (v0)
  // Romain (5 déc., 13 h 24) : « ils arrivent à 2 centimètres du Barde… il faut qu'ils arrivent de plus loin, que ça soit plus
  // lisible » → les portails du fond au pied des marches (V0), et là où un golem s'arrête pour frapper (le contact du jeu : 74 unités
  // devant le Barde) posé à VC pixels de l'image AU-DESSUS des pieds du Barde (avant : à peine 200).
  // Puis (15 h 12) : « fais-les venir d'un petit peu plus loin… tu les affiches un petit peu plus petits… l'écran est submergé
  // d'ennemis » ; « les portails, tu les espaces un petit peu plus, comme ça les ennemis sont un peu plus écartés » → V0 au fond
  // du parvis (au bord des marches : 1975, avant 2040) ; vx : les écarts de côté du jeu élargis au dessin (× 1,6 près du milieu,
  // freinés près des bords de l'écran) ; TG : tous les golems 12 % plus petits (leurs tailles entre eux ne bougent pas).
  // Puis (16 h 18 – 16 h 22) : « les portails, fais-les démarrer de plus loin… bien collés le plus loin possible dans la zone de la
  // cour du bas… il faut que ça reste dans la salle, si c'est derrière c'est bizarre » ; « comme il y a une perspective, tu les fais
  // arriver plus petits et tu les fais grossir au fur et à mesure » → V0 = 1935 (les portails tout au fond de la cour, au pied des
  // marches et des murets) ; une vraie perspective (le sol fuit : loin, un pas fait peu de chemin à l'écran, près, beaucoup) ; la
  // taille un peu accentuée (EX) : petits au fond, ils grossissent en venant, la même taille qu'avant arrivés au Barde.
  const IW = 2160, IH = 3840, VH = 264, V0 = 1935, VC = 420, CONTACT = 74, TG = 0.88, EX = 0.6;
  // la salle large (3822 × 2150) : l'image debout y est recollée à x = 1306, largeur 1210, toute la hauteur
  const LW = 3822, LH = 2150, LX = 1306, LL = 1210;
  let F = null, img = null, imgOk = false, BASE = 'images/';
  // les lumières du temple (dans l'image debout) : les braseros, les cristaux, la porte blanche
  const SOURCES = [
    { u: 1075, v: 1120, r: 150, rgb: '255,236,190', a: 0.5 },   // la porte blanche
    { u: 838, v: 1830, r: 60, rgb: '255,170,70', a: 0.8 }, { u: 1312, v: 1830, r: 60, rgb: '255,170,70', a: 0.8 },   // les braseros
    { u: 575, v: 1850, r: 70, rgb: '190,120,255', a: 0.7 }, { u: 1560, v: 1850, r: 70, rgb: '190,120,255', a: 0.7 },  // cristaux violets
    { u: 285, v: 1720, r: 90, rgb: '90,200,255', a: 0.6 }, { u: 1960, v: 1960, r: 50, rgb: '90,255,220', a: 0.5 },     // cristaux bleus
  ];

  // CE QUI PASSE DEVANT GROSBEC (Romain, 5 déc., 17 h 25 : « il est censé être les pieds posés au sol et avoir les éléments de
  // décor par-dessus ses pieds ») : les deux poteaux à brasero en haut des marches, découpés dans l'image du temple (dans l'image
  // debout : u, v), repeints par-dessus lui.
  const DEVANT_GROS = [
    [[884, 1380], [895, 1400], [907, 1416], [902, 1430], [897, 1440], [902, 1450], [915, 1458], [918, 1475], [920, 1560], [858, 1560], [858, 1475], [862, 1458], [873, 1450], [872, 1440], [867, 1430], [862, 1416], [873, 1400]],
    [[1260, 1380], [1272, 1400], [1284, 1416], [1279, 1430], [1273, 1440], [1279, 1450], [1292, 1458], [1297, 1475], [1300, 1560], [1236, 1560], [1236, 1475], [1240, 1458], [1250, 1450], [1249, 1440], [1243, 1430], [1238, 1416], [1249, 1400]],
  ];
  function construire(L, W, H, K) {
    if (F && F.fond) F.fond.width = F.fond.height = 0;
    const c = toile(W * K, H * K), s = H / IH, vB = L.bardeY / s;
    F = { fond: c, L, W, H, K, s, vB, y0: L.placeY0, D: L.bardeY - L.placeY0, kx: 1.6, lx: Math.max(60, W / 2 - 50) };
    F.portes = [-1, 1].map(cote => ({ x: W / 2 + cote * 92, y: L.placeY0, w: 60, h: 120 }));
    F.chutes = [-1, 1].map(cote => ({ x: W / 2 + cote * 128, y: L.ruelleY, x0: W / 2 + cote * 128, y0: L.ruelleY, tOuv: -9, tAnn: -9 }));
    F.sources = SOURCES.map(q => ({ x: W / 2 + (q.u - IW / 2) * s, y: q.v * s, r: q.r * s, rgb: q.rgb, a: q.a }));
    F.cibles = [0, 1, 2, 3].map(() => ({ x: 0, y: 0, col: 0 }));
    // les pieds de Grosbec : sur le palier, devant la porte blanche. (Romain, 5 déc., 19 h 57 : « ses pieds, on a l'impression
    // qu'il touche pas le sol » → 1440 → 1468 : avant, ses semelles étaient sur le seuil de la porte, en pleine lumière ;
    // maintenant sur les dalles du palier, le bout des bottes derrière les poteaux ; et son ombre, `ombreGros`)
    F.grosY = Math.round(1468 * s);
    F.grosK = 832 * s / PANTINS.grosbec.haut;          // sa taille : 832 pixels de l'image du temple (820 au seuil, un peu plus près)
    peindre();
    if (!img) { img = new Image(); img.onload = () => { imgOk = true; peindre(); }; img.src = BASE + 'temple.jpg'; }
    return F;
  }
  function peindre() {
    if (!F) return;
    const g = F.fond.getContext('2d'), { W, H, K } = F;
    g.setTransform(K, 0, 0, K, 0, 0); g.fillStyle = '#0b0818'; g.fillRect(0, 0, W, H);
    if (!imgOk) return;
    const sw = H / LH, cx = (LX + LL / 2) * sw;        // le milieu de l'image debout, au milieu de l'écran
    g.imageSmoothingQuality = 'high';
    g.drawImage(img, W / 2 - cx, 0, LW * sw, H);
    // les poteaux devant Grosbec : une petite toile, l'image du temple découpée par leurs contours
    const s = F.s, pts = DEVANT_GROS.flat(), X = u => W / 2 + (u - IW / 2) * s;
    const x0 = Math.floor(X(Math.min(...pts.map(p => p[0]))) - 2), x1 = Math.ceil(X(Math.max(...pts.map(p => p[0]))) + 2);
    const y0 = Math.floor(Math.min(...pts.map(p => p[1])) * s - 2), y1 = Math.ceil(Math.max(...pts.map(p => p[1])) * s + 2);
    const d = toile((x1 - x0) * K, (y1 - y0) * K), dg = d.getContext('2d');
    dg.setTransform(K, 0, 0, K, -x0 * K, -y0 * K); dg.beginPath();
    for (const poly of DEVANT_GROS) poly.forEach(([u, v], i) => i ? dg.lineTo(X(u), v * s) : dg.moveTo(X(u), v * s));
    dg.clip(); dg.imageSmoothingQuality = 'high'; dg.drawImage(img, W / 2 - cx, 0, LW * sw, H);
    F.devant = { c: d, x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
  }
  function devantGros(g) { if (F && F.devant) g.drawImage(F.devant.c, F.devant.x, F.devant.y, F.devant.w, F.devant.h); }
  // SON OMBRE SUR LE PALIER (peinte avant lui) : la porte blanche est derrière lui, donc il cache sa lumière ; le sol poli sous ses
  // bottes et devant lui est sombre ; plus, sous chaque botte, une ombre de contact serrée (ce qui « pose » les pieds)
  function ombreGros(g) {
    if (!F) return;
    const s = F.s, x = F.W / 2, y = F.grosY;
    g.save();
    // l'ombre portée : une nappe qui part de ses pieds vers nous, jusqu'au haut des marches (ligne 1540 de l'image)
    const y1 = 1545 * s, gr = g.createLinearGradient(0, y - 6 * s, 0, y1);
    gr.addColorStop(0, 'rgba(6,4,12,0.62)'); gr.addColorStop(0.45, 'rgba(6,4,12,0.3)'); gr.addColorStop(1, 'rgba(6,4,12,0)');
    g.fillStyle = gr; g.beginPath();
    g.moveTo(x - 215 * s, y - 6 * s); g.lineTo(x + 215 * s, y - 6 * s); g.lineTo(x + 250 * s, y1); g.lineTo(x - 250 * s, y1); g.closePath(); g.fill();
    // le contact : sous chaque botte, une ombre ronde, serrée, presque noire au milieu
    for (const c of [-1, 1]) {
      const rx = 118 * s, ry = 20 * s;
      g.save(); g.translate(x + c * 150 * s, y - 2 * s); g.scale(1, ry / rx);
      const r = g.createRadialGradient(0, 0, 0, 0, 0, rx);
      r.addColorStop(0, 'rgba(0,0,0,0.75)'); r.addColorStop(0.6, 'rgba(0,0,0,0.45)'); r.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = r; g.fillRect(-rx, -rx, rx * 2, rx * 2); g.restore();
    }
    g.restore();
  }
  // ---------- de la logique du jeu au dessin ----------
  // de la profondeur du jeu à la ligne de l'image, en perspective : 1 / (v − horizon) suit la distance au sol, calée sur deux points
  // (le fond du jeu → V0, le contact → vB − VC)
  const vv = y => { if (!F) return y; const L = F.L, t = (y - L.placeY0) / (L.bardeY - CONTACT - L.placeY0), z0 = 1 / (V0 - VH), zc = 1 / (F.vB - VC - VH), z = z0 + (zc - z0) * t; return VH + 1 / Math.max(1e-5, z); };
  // le parvis : les écarts de côté du jeu × kx près du milieu, freinés vers les bords (jamais à moins de 50 points du bord)
  const vx = x => F ? F.W / 2 + F.lx * Math.tanh(F.kx * (x - F.W / 2) / F.lx) : x;
  const vy = y => F ? vv(y) * F.s : y;
  const ech = y => F ? Math.max(0.35, (vv(y) - VH) / (F.vB - VH)) : 1;          // la taille de ce qui est posé à cette profondeur
  const echV = Y => F ? Math.max(0.35, (Y / F.s - VH) / (F.vB - VH)) : 1;       // la même, pour un point déjà sur le dessin
  // la taille des golems (et de leurs portails) : la perspective, un peu accentuée (EX), × TG ; au contact, ech × TG
  const echC = () => (F.vB - VC - VH) / (F.vB - VH);
  const taille = y => { const e = ech(y); return F ? TG * e * Math.pow(e / echC(), EX) : TG; };
  const tailleV = Y => { const e = echV(Y); return F ? TG * e * Math.pow(e / echC(), EX) : TG; };
  const bord = () => 26;

  // ---------- les lumières calmes du temple ----------
  function lumieres(g, now, pul, niv, mega, q) {
    if (!F) return;
    const a = 0.35 + niv * 0.07 + pul * (0.15 + niv * 0.05) + mega * 0.3;
    for (let i = 0; i < F.sources.length; i++) {
      const s = F.sources[i], f = 0.85 + 0.15 * Math.sin(now * (1.3 + i * 0.37) + i);   // les braseros vacillent
      poser(g, lueur(48, s.rgb, 1, 0.5, 1), s.x, s.y, s.r / 48 * (f + pul * 0.15 + mega * 0.3), Math.min(1, a * s.a * f));
    }
    const L = F.L;
    poser(g, lueur(70, '255,214,120', 0.36, 0.3, 1), L.bardeX, L.bardeY + 4, 1 + pul * 0.12, 0.28 + pul * 0.3 + mega * 0.3);
    if (q >= 2) for (let i = 0; i < 9; i++) {                                // des poussières d'or qui montent devant la porte
      const u = (now * (0.05 + i * 0.006) + i * 0.37) % 1, x = F.W / 2 + Math.sin(i * 2.4 + now * 0.3) * (30 + u * 90), y = F.grosY + 60 - u * 200;
      poser(g, lueur(5, '255,240,210', 1, 1, 1), x, y, 0.8, Math.sin(u * Math.PI) * 0.6);
    }
  }
  // ---------- un portail d'énergie rouge, debout sur le parvis ----------
  // (X, Y) : son pied sur le dessin ; ouv : 0 fermé … 1 grand ouvert ; k : la taille (perspective)
  function portail(g, X, Y, ouv, k, now) {
    const hp = 150 * k, rx = hp * 0.3, ry = hp * 0.5, cy = Y - ry * 0.96;
    // fermé : un cercle de runes, à peine rouge, sur les dalles
    g.strokeStyle = `rgba(255,70,40,${0.16 + 0.5 * Math.min(1, ouv * 3)})`; g.lineWidth = 1.4;
    g.beginPath(); g.ellipse(X, Y, rx * 1.25, rx * 0.36, 0, 0, TAU); g.stroke();
    if (ouv <= 0.01) return;
    const o = Math.min(1, ouv), w = rx * (0.15 + 0.85 * o);
    poser(g, lueur(50, '255,60,30', 0.32, 0.3, 1), X, Y, rx * 2.2 / 50, 0.8 * o);                  // sa lueur sur les dalles
    poser(g, lueur(50, '255,50,20', 1.4, 0.2, 1), X, cy, ry * 1.5 / 70, 0.55 * o);                 // le halo autour
    g.save(); g.translate(X, cy); g.scale(1, ry / w);
    g.fillStyle = rad(g, 0, 0, 0, w, ['rgba(20,0,2,.95)', 'rgba(60,4,6,.95)', 'rgba(150,18,10,.92)', 'rgba(255,90,40,.95)', 'rgba(255,60,30,0)']);
    g.beginPath(); g.arc(0, 0, w, 0, TAU); g.fill();
    // l'énergie qui tourne dedans
    g.lineWidth = 1.6 / (ry / w); g.lineCap = 'round';
    for (let i = 0; i < 4; i++) {
      const a0 = now * (2.2 + i * 0.5) * (i % 2 ? -1 : 1) + i * 1.6, r = w * (0.35 + i * 0.15);
      g.strokeStyle = `rgba(255,${120 + i * 30},${60 + i * 20},${0.55 * o})`; g.beginPath(); g.arc(0, 0, r, a0, a0 + 1.9); g.stroke();
    }
    g.strokeStyle = `rgba(255,170,90,${0.9 * o})`; g.lineWidth = 2.2 / (ry / w); g.beginPath(); g.arc(0, 0, w * 0.97, 0, TAU); g.stroke();
    g.restore(); g.lineCap = 'butt';
    for (let i = 0; i < 6; i++) { const a = now * 2.6 + i * TAU / 6; poser(g, lueur(6, '255,200,120', 1, 1, 1), X + Math.cos(a) * w * 1.05, cy + Math.sin(a) * ry * 1.02, 0.9 * k, 0.8 * o); }
  }
  // les deux portails du fond (i : 0 à gauche, 1 à droite)
  function porte(g, i, ouv) {
    if (!F) return; const p = F.portes[i], y = p.y + 16;
    portail(g, vx(p.x), vy(y), ouv, taille(y), performance.now() / 1000);
  }
  // les deux portails de côté
  function portailCote(g, i, ouv) {
    if (!F) return; const c = F.chutes[i];
    portail(g, vx(c.x), vy(c.y), ouv, taille(c.y), performance.now() / 1000);
  }
  // là où un golem vient de sortir : un éclat rouge sur les dalles
  function cercle(g, x, y, f) { if (f > 0.01) poser(g, lueur(60, '255,120,60', 0.34, 0.5, 1), vx(x), vy(y), (1.4 - f * 0.6) * taille(y), f * 0.9); }

  // LES SPOTS DES REFRAINS : chaque spot pose une flaque de couleur sur les dalles (AVANT les personnages)…
  const flaques = {};
  const flaque = c => flaques[c] || (flaques[c] = sprite(190, 70, 95, 35, 1.2, x => { x.scale(1, 0.36); x.fillStyle = rad(x, 0, 0, 2, 92, [`rgba(${COUL[c]},.55)`, `rgba(${COUL[c]},.22)`, `rgba(${COUL[c]},0)`]); x.fillRect(-95, -95, 190, 190); }));
  function spots(g, now, pul, f, q, n) {
    if (f <= 0 || !F) return;
    const L = F.L, W = F.W, cx = W / 2, nb = q >= 2 ? 4 : 2;
    for (let i = 0; i < nb; i++) {
      const c = F.cibles[i];
      c.x = cx + Math.sin(now * (0.9 + i * 0.23) + i * 1.7) * W * 0.36; c.y = mel(L.placeY0 + 30, L.bardeY - 6, 0.5 + 0.5 * Math.sin(now * (0.7 + i * 0.17) + i * 2.3));
      c.col = (i + (n >> 1)) % 6;
      poser(g, flaque(c.col), vx(c.x), vy(c.y), ech(c.y) * (0.95 + pul * 0.2), 0.9 * f);
    }
  }
  // … et son faisceau, qui descend d'une lumière du temple (APRÈS les personnages)
  function faisceaux(g, f, q) {
    if (f <= 0 || !F) return;
    const nb = q >= 2 ? 4 : 2;
    for (let i = 0; i < nb; i++) {
      const c = F.cibles[i], s = F.sources[1 + (i * 2 + 1) % (F.sources.length - 1)], X = vx(c.x), Y = vy(c.y), w = 46 * ech(c.y);
      for (const [k, a] of [[1, 0.07], [0.5, 0.09]]) { g.fillStyle = `rgba(${COUL[c.col]},${a * f})`; g.beginPath(); g.moveTo(s.x - 2, s.y); g.lineTo(s.x + 2, s.y); g.lineTo(X + w * k, Y); g.lineTo(X - w * k, Y); g.closePath(); g.fill(); }
    }
  }
  // pour la page : où poser la salle large derrière le cadre (paysage) — sa hauteur, en points de la page = celle du dessin
  function fondPage(top, hauteur) {
    const sw = hauteur / LH, x = Math.round((LW / 2 - (LX + LL / 2)) * sw), y = Math.round(top);
    return { url: BASE + 'temple.jpg', taille: `auto ${Math.round(hauteur)}px`, pos: `calc(50% + ${x}px) ${y}px`, x, y };   // (x, y : pour la faire trembler avec le jeu)
  }
  return { construire, lumieres, porte, portailCote, portail, cercle, spots, faisceaux, ech, echV, taille, tailleV, vx, vy, TG, devantGros, ombreGros, COUL, bord, fondPage,
    set base(b) { BASE = b; }, get F() { return F; } };
})();
