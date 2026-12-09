// ===== LE DÉCOR (version 16 — Romain, 5 déc. : « il faut mettre le temple ») : le temple de Romain (son image Higgsfield, celle du
// combat du Barde, combat-barde/images/temple.jpg : la salle large 3822 × 2150 dont le milieu est l'image debout 2160 × 3840).
// L'image remplit la hauteur de l'écran ; son milieu est au milieu de l'écran. La LOGIQUE du jeu ne change pas : c'est le combat
// (pieges-src.html, sy() et prof()) qui pose ses profondeurs sur le parvis peint. Les golems sortent de portails rouges, au fond du parvis.
// Même interface que l'ancien décor (modeles/decor.js) : construire, F (fond, portes, y0, bord), lumieres, porte ; en plus : portail, pret.
const Decor = (() => {
  const { TAU, toile, lueur, poser, rad } = Ou;
  const IW = 2160, IH = 3840, VH = 264;                 // l'image debout : sa taille, l'horizon des dalles
  const LW = 3822, LH = 2150, LX = 1306, LL = 1210;     // la salle large : l'image debout y est recollée à LX, largeur LL
  // le cadrage : on voit l'image debout à partir de sa ligne T0 (la porte blanche en haut) : le parvis prend plus de place à l'écran
  const T0 = 1000;
  let F = null, img = null, imgOk = false, BASE = 'images/', attente = [];
  // les lumières du temple (dans l'image debout) : la porte blanche, les braseros, les cristaux
  const SOURCES = [
    { u: 1075, v: 1120, r: 150, rgb: '255,236,190', a: 0.5 },
    { u: 838, v: 1830, r: 60, rgb: '255,170,70', a: 0.8 }, { u: 1312, v: 1830, r: 60, rgb: '255,170,70', a: 0.8 },
    { u: 575, v: 1850, r: 70, rgb: '190,120,255', a: 0.7 }, { u: 1560, v: 1850, r: 70, rgb: '190,120,255', a: 0.7 },
    { u: 285, v: 1720, r: 90, rgb: '90,200,255', a: 0.6 }, { u: 1960, v: 1960, r: 50, rgb: '90,255,220', a: 0.5 },
  ];
  // d'une ligne / colonne de l'image debout au dessin (unités du jeu)
  const kk = () => F.H / (IH - T0);
  const ligne = v => F ? (v - T0) * kk() : v;
  const colonne = u => F ? F.W / 2 + (u - IW / 2) * kk() : u;
  const versLigne = y => F ? y / kk() + T0 : y;
  // la taille de ce qui est posé à la ligne v (1 : à la ligne vRef)
  const ech = (v, vRef) => Math.max(0.2, (v - VH) / (vRef - VH));

  function construire(L, W, H, K) {
    if (F && F.fond) F.fond.width = F.fond.height = 0;
    const c = toile(W * K, H * K);
    F = { fond: c, L, W, H, K, y0: L.placeY0, portes: [{ x: W / 2 - 70 }, { x: W / 2 + 70 }], bord: () => 0 };
    F.sources = SOURCES.map(q => ({ x: colonne(q.u), y: ligne(q.v), r: q.r * H / (IH - T0), rgb: q.rgb, a: q.a }));
    peindre();
    if (!img) { img = new Image(); img.onload = () => { imgOk = true; peindre(); attente.forEach(f => f()); }; img.src = BASE + 'temple.jpg'; }
    return F;
  }
  function peindre() {
    if (!F) return;
    const g = F.fond.getContext('2d'), { W, H, K } = F;
    g.setTransform(K, 0, 0, K, 0, 0); g.fillStyle = '#0b0818'; g.fillRect(0, 0, W, H);
    if (!imgOk) return;
    const sw = kk() * IH / LH, cx = (LX + LL / 2) * sw;   // (un pixel de la salle large = IH / LH pixels de l'image debout)
    g.imageSmoothingQuality = 'high';
    g.drawImage(img, W / 2 - cx, -T0 * kk(), LW * sw, LH * sw);
  }
  // le combat redemande le fond quand l'image arrive
  function pret(f) { if (imgOk) f(); else attente.push(f); }

  // ---------- les lumières calmes du temple ----------
  function lumieres(g, now, pul, niv, mega, q) {
    if (!F) return;
    const a = 0.3 + niv * 0.06 + pul * (0.12 + niv * 0.04) + mega * 0.3;
    for (let i = 0; i < F.sources.length; i++) {
      const s = F.sources[i], f = 0.85 + 0.15 * Math.sin(now * (1.3 + i * 0.37) + i);
      poser(g, lueur(48, s.rgb, 1, 0.5, 1), s.x, s.y, s.r / 48 * (f + pul * 0.15 + mega * 0.3), Math.min(1, a * s.a * f));
    }
  }
  // ---------- un portail d'énergie rouge, debout sur le parvis (repris du combat du Barde) ----------
  // (X, Y) : son pied ; ouv : 0 fermé … 1 grand ouvert ; k : sa taille
  function portail(g, X, Y, ouv, k, now) {
    const hp = 150 * k, rx = hp * 0.3, ry = hp * 0.5, cy = Y - ry * 0.96;
    g.strokeStyle = `rgba(255,70,40,${0.16 + 0.5 * Math.min(1, ouv * 3)})`; g.lineWidth = 1.2;
    g.beginPath(); g.ellipse(X, Y, rx * 1.25, rx * 0.36, 0, 0, TAU); g.stroke();
    if (ouv <= 0.01) return;
    const o = Math.min(1, ouv), w = rx * (0.15 + 0.85 * o);
    poser(g, lueur(50, '255,60,30', 0.32, 0.3, 1), X, Y, rx * 2.2 / 50, 0.8 * o);
    poser(g, lueur(50, '255,50,20', 1.4, 0.2, 1), X, cy, ry * 1.5 / 70, 0.55 * o);
    g.save(); g.translate(X, cy); g.scale(1, ry / w);
    g.fillStyle = rad(g, 0, 0, 0, w, ['rgba(20,0,2,.95)', 'rgba(60,4,6,.95)', 'rgba(150,18,10,.92)', 'rgba(255,90,40,.95)', 'rgba(255,60,30,0)']);
    g.beginPath(); g.arc(0, 0, w, 0, TAU); g.fill();
    g.lineWidth = 1.4 / (ry / w); g.lineCap = 'round';
    for (let i = 0; i < 4; i++) { const a0 = now * (2.2 + i * 0.5) * (i % 2 ? -1 : 1) + i * 1.6, r = w * (0.35 + i * 0.15); g.strokeStyle = `rgba(255,${120 + i * 30},${60 + i * 20},${0.55 * o})`; g.beginPath(); g.arc(0, 0, r, a0, a0 + 1.9); g.stroke(); }
    g.strokeStyle = `rgba(255,170,90,${0.9 * o})`; g.lineWidth = 2 / (ry / w); g.beginPath(); g.arc(0, 0, w * 0.97, 0, TAU); g.stroke();
    g.restore(); g.lineCap = 'butt';
    for (let i = 0; i < 6; i++) { const a = now * 2.6 + i * TAU / 6; poser(g, lueur(6, '255,200,120', 1, 1, 1), X + Math.cos(a) * w * 1.05, cy + Math.sin(a) * ry * 1.02, 0.8 * k, 0.8 * o); }
  }
  function porte() {}   // (l'ancien décor ouvrait ses portes de bronze : ici, c'est le combat qui dessine les portails)
  // (9 décembre) pour un écran plus large que le jeu : où poser la salle large derrière lui, en points de la page, pour qu'elle continue
  // exactement le dessin du jeu (left, top : le coin du jeu sur la page ; s : points de la page par unité du jeu)
  function fondPage(left, top, s) {
    if (!F) return null;
    const sw = kk() * IH / LH, cx = (LX + LL / 2) * sw;
    return { url: BASE + 'temple.jpg', x: left + (F.W / 2 - cx) * s, y: top - T0 * kk() * s, w: LW * sw * s, h: LH * sw * s };
  }
  return { construire, lumieres, porte, portail, pret, ligne, colonne, versLigne, ech, VH, IH, fondPage, get F() { return F; }, set BASE(b) { BASE = b; } };
})();
