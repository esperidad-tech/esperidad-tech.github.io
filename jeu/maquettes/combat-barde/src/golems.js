// ===== LES GOLEMS (version 10 — 5 décembre) : les images validées par Romain (4 déc., 16 h 19), découpées en morceaux comme des
// marionnettes de papier, puis animées en rythme. Chaque golem : une planche WebP (tous ses morceaux) + ses mesures (pantins-data.js,
// fabriqué par exporter.py). Un morceau tourne autour de son articulation ; un bras peut « suivre » un manche (vise).
// Romain (5 déc.) : « je veux qu'ils soient bien plus grands que le barde » → TAILLE, en hauteurs de Barde.
const Golems = (() => {
  const { TAU, toile, sprite, rad, ell } = Ou;
  const BARDE_H = 118;                                   // la hauteur du Barde dans le jeu (Barde.HAUT)
  // (en hauteurs de Barde, la boîte du golem découpé, des pieds au plus haut) Romain, 5 déc., 13 h 09, sur la maquette des tailles :
  // le rôdeur, le bélier et le porte-dalle sont bien ; le CORPS du mortier (sans sa catapulte) aussi grand que le porte-dalle ; le
  // cuirassé entre le faucheur et le colosse, un peu plus petit que le colosse ; le colosse un tout petit peu plus grand.
  // (5 déc., 17 h 25, sur les golems filmés de face : « le mortier… il est énorme » → 2,68 ramené à 2,1 : de face, il est très large)
  const TAILLE = { trotteur: 1.05, soldat: 2.0, bouclier: 1.5, lanceur: 2.1, fonceur: 1.35, danseur: 2.7, gros: 3.2 };
  const PANTIN = { trotteur: 'rodeur', soldat: 'faucheur', bouclier: 'porte-dalle', lanceur: 'mortier', fonceur: 'belier', danseur: 'cuirasse', gros: 'colosse' };
  // r : sa place sur le sol (la logique du jeu, inchangée) ; pv : ses vies ; haut : sa hauteur (unités du jeu, à la profondeur du Barde)
  // illu : sa hauteur dans les petites images d'explication
  const TYPES = {
    trotteur: { r: 15, pv: 1, email: '#e6dccf', nom: 'le rôdeur', illu: 64 },
    soldat:   { r: 17, pv: 2, email: '#e6dccf', nom: 'le faucheur', illu: 110 },
    bouclier: { r: 18, pv: 2, email: '#d9b36a', nom: 'le porte-dalle', illu: 92 },
    danseur:  { r: 14, pv: 2, email: '#3a4660', nom: 'le cuirassé', illu: 88 },   // (pv 1 → 2 : Romain, 5 déc., 19 h 58 : « donne-lui au moins 2 vies »)
    gros:     { r: 27, pv: 5, email: '#e8b0a8', nom: 'le colosse', illu: 140 },
    lanceur:  { r: 15, pv: 2, email: '#c98a5a', nom: 'le mortier', illu: 90 },
    fonceur:  { r: 18, pv: 3, email: '#e6dccf', nom: 'le bélier', illu: 80 },
  };
  for (const t in TYPES) TYPES[t].haut = TAILLE[t] * BARDE_H;

  // ---------- les définitions (une fois) ----------
  const DEF = {};
  function definir(nom, d) {
    const par = {}; for (const m of d.morceaux) par[m.nom] = m;
    let x0 = 1e9, x1 = -1e9, y0 = 1e9;
    for (const m of d.morceaux) { x0 = Math.min(x0, m.o[0]); x1 = Math.max(x1, m.o[0] + m.r[2]); y0 = Math.min(y0, m.o[1]); }
    DEF[nom] = { ...d, par, ordre: [...d.morceaux].sort((a, b) => a.z - b.z), boite: [x0, y0, x1 - x0, -y0] };
  }
  for (const nom in PANTINS.golems) definir(nom, PANTINS.golems[nom]);

  // ---------- les planches (chargées quand on en a besoin) ----------
  let BASE = 'images/';
  const planches = {};
  function planche(nom) {
    if (planches[nom]) return planches[nom];
    const p = planches[nom] = { img: new Image(), ok: false, err: false };
    p.img.decoding = 'async';
    p.img.onload = () => { p.ok = true; };
    p.img.onerror = () => { p.err = true; };
    p.img.src = BASE + 'golems/' + nom + '.webp';
    return p;
  }
  const pret = nom => planches[nom] && planches[nom].ok;

  // ---------- LES FILMS (5 déc., après-midi) : les golems repeints par Higgsfield vus un peu de dessus, comme le temple, puis
  // animés par des vidéos Higgsfield (marche sur place, attaque, mort) dont on a tiré les images. Romain : « que ça soit logique par
  // rapport à la perspective » ; « garder la définition des images peintes » ; « des transitions jolies, un effet un peu animé ».
  // Pour l'instant : le rôdeur. Les autres gardent leurs morceaux découpés en attendant.
  // Romain (5 déc., 15 h 12) : « il est jamais de profil… on est censé le voir uniquement de face » ; « un seul angle, ça devrait
  // suffire » ; « tu le mets en miroir, d'un côté gauche et d'un côté droit » → la vue de face seule (plus de trois-quarts), en
  // miroir pour ceux qui sortent à gauche du Barde (o.cote = 1) : tous marchent vers lui. ----------
  // Puis (16 h 20) : « tu fais le porte-dalle et le faucheur… la même technique… des vidéos avec la bonne perspective ; on va tester
  // avec ces trois-là » (pas les autres). Le porte-dalle a deux vues : avec sa dalle (face) et sans (sans : marche, attaque, mort).
  // Puis (16 h 46) : « tu peux continuer avec d'autres adversaires » → le colosse, le bélier, le mortier (le cuirassé : ses vidéos
  // n'ont pas pu partir, plus de crédits Higgsfield — il garde ses morceaux découpés en attendant).
  const FILM = { trotteur: 'rodeur', soldat: 'faucheur', bouclier: 'porte-dalle', gros: 'colosse', fonceur: 'belier', lanceur: 'mortier', danseur: 'cuirasse' };
  // la vue d'un golem filmé (le porte-dalle qui a lâché sa dalle : « sans ») ; celle de sa mort (la première qui a un film « mort »)
  const vueDe = (type, o) => type === 'bouclier' && o.sansBouclier && FD[FILM[type]].sans ? 'sans'
    : type === 'danseur' && o.etat === 'tourne' && FD[FILM[type]].boule ? 'boule' : 'face';   // (le cuirassé roulé en boule : une image qui tourne)
  // la demi-largeur du gros de son corps (en fraction de sa hauteur ; outils/films/poser.py) : la largeur de son ombre
  const pieds = (type, o) => { const nom = FILM[type], V = nom && FD[nom] && (FD[nom][vueDe(type, o || {})] || FD[nom].face); return (V && V.ombre) || 0.3; };
  // de quel côté regarde l'image de chaque golem filmé (1 : comme le rôdeur, tête vers la gauche) — Romain (16 h 46) : « les
  // porte-dalles… tu as inversé leur côté »
  const SENS = { 'porte-dalle': -1 };
  const vueMort = type => { const F = FD[FILM[type]]; for (const v in F) if (F[v].films.mort) return v; return 'face'; };
  const aMort = type => { const F = FD[FILM[type]]; for (const v in F) if (F[v].films.mort) return true; return false; };
  const FD = typeof FILMS === 'undefined' ? {} : FILMS;
  for (const nom in FD) for (const vue in FD[nom]) {          // sa boîte (pour le teinter) : tout ce que ses images couvrent
    const V = FD[nom][vue]; let x0 = 1e9, x1 = -1e9, y0 = 1e9;
    for (const f in V.films) for (const r of V.films[f]) if (r) { x0 = Math.min(x0, r[4]); x1 = Math.max(x1, r[4] + r[2]); y0 = Math.min(y0, r[5]); }
    V.boite = [x0, y0, x1 - x0, -y0];
  }
  const filmes = {};
  function planchesFilm(nom) {
    if (!FD[nom]) return null;
    if (!filmes[nom]) { filmes[nom] = {}; for (const vue in FD[nom]) { const im = new Image(); im.decoding = 'async'; const q = filmes[nom][vue] = { img: im, ok: false, err: false }; im.onload = () => { const pret = () => { q.ok = true; }; if (im.decode) im.decode().then(pret, pret); else pret(); }; im.onerror = () => { q.err = true; }; im.src = BASE + 'golems/' + nom + '-' + vue + '.webp?v=10'; } }   // (?v=10 : les planches filmées de face, allégées le 5 déc. au soir — pas une ancienne, gardée par le navigateur ; 6 déc. : décodée d'avance, pendant la relance, pour ne pas faire un à-coup à sa première apparition)
    return filmes[nom];
  }
  const filmPret = type => { const nom = FILM[type], f = nom && planchesFilm(nom); if (!f) return false; for (const v in f) if (!f[v].ok) return false; return true; };
  // quelle vue, quelle image : (o : comme pour les pantins, plus ta, P : le temps depuis qu'il arme, la durée d'un temps)
  function imageFilm(type, o, mort) {
    const nom = FILM[type], F = FD[nom], vue = mort != null ? vueMort(type) : vueDe(type, o), V = F[vue], mir = (o.cote > 0 ? -1 : 1) * (SENS[nom] || 1);   // (la vue de face a la tête vers la gauche : à gauche du Barde, on la retourne)
    const ch = (film, u) => { const L = V.films[film] || V.films.marche; let i = Math.max(0, Math.min(L.length - 1, Math.floor(u * L.length))); while (i > 0 && !L[i]) i--; return L[i] || L[0]; };
    let r, r2 = null, mix = 0;
    // la mort — Romain (5 déc., 16 h 18) : « que l'animation du chien qui s'écroule soit immédiate » ; « on voit que c'est coupé…
    // cache ce défaut ». Le film part de l'effondrement (films.py : de l'image 66 de la vidéo, une sur deux), joué vite (MORT_F
    // secondes), chaque image fondue dans la suivante : plus de saut. (Valable pour tous : « assez rapide, mais réaliste ».)
    if (vue === 'boule') return { img: filmes[nom][vue] ? filmes[nom][vue].img : null, r: V.films.boule[0], r2: null, mix: 0, V, mir, rot: o.t * 9 * mir };
    if (mort != null && !V.films.mort) r = ch('marche', 0);   // (pas encore de film de mort : il s'écrase, voir eclater)
    else if (mort != null) {
      const L = V.films.mort, n = L.length, p = Math.min(n - 1, Math.max(0, mort) / MORT_F * (n - 1)), i = Math.floor(p);
      r = L[i] || L[0]; r2 = L[Math.min(n - 1, i + 1)]; mix = p - i;
    }
    else {
      const A = V.films.attaque, c = (V.coup && V.coup.attaque) || Math.floor((A ? A.length : 1) * 0.45), n = A ? A.length : 1;
      if (A && o.tf < 0.6) r = A[Math.min(n - 1, Math.max(c - 2, 0) + Math.floor(o.tf / 0.6 * (n - Math.max(c - 2, 0))))];   // le coup, puis le retour
      else if (A && o.etat === 'arme') r = A[Math.min(c - 2, Math.floor(Math.min(1, (o.ta || 0) / (o.P || 0.5)) * Math.max(1, c - 2)))];   // il se ramasse
      else if (A && o.etat === 'gratte') r = A[Math.floor((0.5 - 0.5 * Math.cos(o.t * 5)) * Math.max(1, c - 2))];   // le bélier gratte le sol, tête basse
      else if (o.etat === 'charge') r = ch('marche', o.t * 2.6 % 1);   // il fonce : sa marche, très vite
      else if (o.fige) r = ch('marche', 0);
      else r = ch('marche', ((o.pied ? 1 : 0) + o.phi) / 2 % 1);   // un pas complet tous les deux temps
      r = r || ch('marche', 0);
    }
    return { img: filmes[nom][vue] ? filmes[nom][vue].img : null, r, r2, mix, V, mir };
  }
  function brutFilm(g, type, x, y, sc, o, mort) {
    const q = imageFilm(type, o, mort); if (!q.img || !q.r) return;
    const T = TYPES[type], f = T.haut * sc / q.V.haut * (o.grandit != null && o.grandit < 1 ? o.grandit : 1), r = q.r, a0 = g.globalAlpha;
    g.save(); g.translate(x, y); g.scale(q.mir * f, f);
    if (q.rot) { const cy = r[5] + r[3] / 2; g.translate(0, cy); g.rotate(q.rot); g.translate(0, -cy); }   // la boule roule sur place
    if (q.r2 && q.mix > 0.02 && q.r2 !== r) {   // fondu d'une image à l'autre (la mort)
      g.globalAlpha = a0 * Math.min(1, (1 - q.mix) * 1.3); g.drawImage(q.img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]);
      const s = q.r2; g.globalAlpha = a0 * Math.min(1, q.mix * 1.3); g.drawImage(q.img, s[0], s[1], s[2], s[3], s[4], s[5], s[2], s[3]);
    } else g.drawImage(q.img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]);
    if (o.eclair > 0) { g.globalCompositeOperation = 'lighter'; g.globalAlpha = a0 * o.eclair; g.drawImage(q.img, r[0], r[1], r[2], r[3], r[4], r[5], r[2], r[3]); }
    g.restore(); g.globalAlpha = a0;
  }
  const MORT_F = 0.85, MORT_T = 1.2;
  // la bouffée de poussière et les éclats de pierre d'un golem qui s'écroule (h : sa hauteur à l'écran)
  function poussiere(g, x, y, h, t, graine) {
    if (t > 0.95) return;
    let s = (graine * 9301 + 49297) % 233280; const rnd = () => (s = (s * 9301 + 49297) % 233280) / 233280;
    const u = t / 0.95, a = Math.sin(Math.min(1, u * 1.6) * Math.PI / 2) * (1 - u) * 0.75;
    for (let k = 0; k < 4; k++) {
      const dx = (k - 1.5) * h * 0.22 + (rnd() - 0.5) * h * 0.1, R = h * (0.16 + 0.34 * Math.sqrt(u)) * (0.8 + rnd() * 0.4);
      Ou.poser(g, Ou.lueur(48, '118,102,88', 0.6, 0, 1), x + dx * (0.6 + u), y - h * (0.08 + 0.1 * u), R / 48, a * (0.7 + rnd() * 0.3));
    }
    if (t > 0.6) return;
    g.fillStyle = '#6b5a4c';
    for (let k = 0; k < 9; k++) {
      const vx = (rnd() - 0.5) * 2.4 * h, vy = -(0.5 + rnd()) * 1.9 * h, w = h * (0.03 + rnd() * 0.035), tt = t;
      const px = x + vx * tt, py = y - h * 0.35 + vy * tt + 5.5 * h * tt * tt;
      if (py > y + 4) continue;
      g.save(); g.translate(px, py); g.rotate((rnd() - 0.5) * 14 * tt); g.globalAlpha = Math.min(1, (0.6 - t) / 0.2); g.fillRect(-w / 2, -w / 2, w, w * 0.8); g.restore();
    }
    g.globalAlpha = 1;
  }
  function prevoir(types) { for (const t of types) { if (FILM[t] && FD[FILM[t]]) planchesFilm(FILM[t]); else if (PANTIN[t]) planche(PANTIN[t]); if (t === 'bouclier' && !FILM[t] && DEF['porte-dalle-nu']) planche('porte-dalle-nu'); if (t === 'bouclier' && FILM[t]) planche('porte-dalle') /* sa dalle par terre */; } }

  // ---------- les matrices (comme celles de la toile : x' = a x + c y + e ; y' = b x + d y + f) ----------
  const mul = (A, B) => [A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1], A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3], A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5]];
  const app = (M, x, y) => [M[0] * x + M[2] * y + M[4], M[1] * x + M[3] * y + M[5]];
  const inv = M => { const d = M[0] * M[3] - M[1] * M[2]; return [M[3] / d, -M[1] / d, -M[2] / d, M[0] / d, (M[2] * M[5] - M[3] * M[4]) / d, (M[1] * M[4] - M[0] * M[5]) / d]; };
  // tourner de a (radians) autour de (px, py), agrandir de k, puis décaler de (dx, dy)
  const tour = (a, px, py, k = 1, dx = 0, dy = 0) => { const c = Math.cos(a) * k, s = Math.sin(a) * k; return [c, s, -s, c, px + dx - c * px + s * py, py + dy - s * px - c * py]; };
  // le corps entier, autour des pieds (0, 0) : décalé, penché (degrés), écrasé
  const C = (dx = 0, dy = 0, r = 0, sx = 1, sy = 1) => { const a = r * Math.PI / 180, c = Math.cos(a), s = Math.sin(a); return [c * sx, s * sx, -s * sy, c * sy, dx, dy]; };
  const DEG = Math.PI / 180;

  function matrices(def, pose) {
    const M = {}, par = def.par, A = pose.a || {}, Dd = pose.d || {}, Kk = pose.k || {};
    const T = nom => {
      if (M[nom]) return M[nom];
      const m = par[nom];
      if (!m.parent) return (M[nom] = pose.corps || [1, 0, 0, 1, 0, 0]);
      const P = T(m.parent), px = m.pivot[0], py = m.pivot[1], d = Dd[nom] || [0, 0];
      let a = (A[nom] || 0) * DEG, k = Kk[nom] || 1;
      if (m.vise) { // le bras qui tient le manche : il suit le point du manche où est sa main
        const bx = m.vise.bout[0], by = m.vise.bout[1], q = app(T(m.vise.cible), bx, by), t = app(inv(P), q[0], q[1]);
        a = Math.atan2(t[1] - py, t[0] - px) - Math.atan2(by - py, bx - px); k = Math.hypot(t[0] - px, t[1] - py) / Math.hypot(bx - px, by - py);
      }
      return (M[nom] = mul(P, tour(a, px, py, k, d[0], d[1])));
    };
    for (const m of def.morceaux) T(m.nom);
    return M;
  }
  // poser un pantin : (x, y) ses pieds sur la toile ; f : unités du jeu par pixel de planche ; miroir : -1 pour le retourner
  function poser(g, nom, pose, x, y, f, miroir) {
    const def = DEF[nom], p = planches[nom]; if (!def || !p || !p.ok) return false;
    const M = matrices(def, pose), R0 = [f * miroir, 0, 0, f, x, y];
    for (const m of def.ordre) {
      const Mm = mul(R0, M[m.nom]), r = m.r;
      g.save(); g.transform(Mm[0], Mm[1], Mm[2], Mm[3], Mm[4], Mm[5]);
      g.drawImage(p.img, r[0], r[1], r[2], r[3], m.o[0], m.o[1], r[2], r[3]);
      g.restore();
    }
    return true;
  }

  // ---------- les mouvements ----------
  const lisse = u => u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u);
  // le pas, en musique : tout le monde tape du même pied pile sur le temps ; la paire « pied » vient de taper, l'autre se lève
  // pendant le temps pour taper au suivant. [levée de la paire 0, levée de la paire 1]
  function levees(o) {
    if (o.etat !== 'marche' || o.fige) return [0, 0];
    const monte = lisse((o.phi - 0.25) / 0.62), tombe = Math.max(0, 1 - o.phi / 0.1);
    return o.pied ? [monte, tombe] : [tombe, monte];
  }
  const impact = o => o.etat === 'marche' && !o.fige ? Math.max(0, 1 - o.phi / 0.12) : 0;
  const cloche = u => Math.sin(Math.max(0, Math.min(1, u)) * Math.PI);
  const ANIM = {
    rodeur(o, h) {
      const [lA, lB] = levees(o), imp = impact(o), a = {}, w = o.t * 5 + o.id;
      a.avH = -10 * lA; a.avM = -35 * lA; a.avP = 20 * lA; a.fH1 = -6 * lA; a.fH2 = 18 * lA; a.fH3 = -25 * lA; a.fH4 = 12 * lA;
      a.fA1 = -25 * lB; a.fA2 = 15 * lB; a.arH = -6 * lB; a.arM = 18 * lB; a.arB = -25 * lB; a.arP = 12 * lB;
      if (!o.fige) { a.q1 = 8 * Math.sin(w); a.q2 = 10 * Math.sin(w - 0.7); a.q3 = 10 * Math.sin(w - 1.4); a.q4 = 8 * Math.sin(w - 2.1); }
      a.tete = 4 * imp - 3 * Math.max(lA, lB);
      let dx = 0, dy = -0.03 * h * Math.max(lA, lB) + 0.015 * h * imp, r = 0;
      if (o.etat === 'arme') { dy += 0.05 * h; r = 4; Object.assign(a, { tete: 10, avH: 12, avM: -18, fA1: -10, arH: 10, q1: -20, q2: -10 }); }
      if (o.etat === 'frappe') { const s = cloche(o.u); dx = 0.12 * h * s; r = 7 * s; Object.assign(a, { tete: 14 * s, avH: -30 * s, avM: -35 * s, fA1: -35 * s, fA2: 20 * s }); }
      return { a, corps: C(dx, dy, r) };
    },
    belier(o, h) {
      const [lA, lB] = levees(o), imp = impact(o), a = {};
      a.avEpaule = -6 * lA; a.avAvant = -22 * lA; a.avSabot = 25 * lA; a.fArr = 14 * lA;
      a.fAv = -18 * lB; a.fAvSabot = 20 * lB; a.arCuisse = -6 * lB; a.arJambe = 25 * lB; a.arSabot = -15 * lB;
      a.tete = 3 * imp;
      let dx = 0, dy = -0.02 * h * Math.max(lA, lB) + 0.012 * h * imp, r = 0;
      if (o.etat === 'gratte') { const k = Math.floor(o.t * 7) % 2; Object.assign(a, { tete: 9, avEpaule: 0, avAvant: k ? -28 : 12, avSabot: k ? 25 : -8, fAv: 0, fAvSabot: 0 }); r = 3; dy = 0.01 * h; }
      if (o.etat === 'charge') {
        const w = o.t * 14, g1 = Math.abs(Math.sin(w)), g2 = Math.abs(Math.cos(w));
        Object.assign(a, { tete: 14, avEpaule: -8 * g1, avAvant: -30 * g1, avSabot: 25 * g1, fArr: 18 * g1, fAv: -24 * g2, fAvSabot: 22 * g2, arJambe: 28 * g2, arSabot: -15 * g2 });
        r = 5; dy = -0.03 * h * Math.max(g1, g2);
      }
      if (o.etat === 'arme') { a.tete = -8; dy = 0.02 * h; r = -2; }
      if (o.etat === 'frappe') { const s = cloche(o.u); a.tete = 18 * s; dx = 0.08 * h * s; r = 4 * s; }
      return { a, corps: C(dx, dy, r) };
    },
    mortier(o, h) {
      const [lA, lB] = levees(o), imp = impact(o), a = {};
      a.gAv = 14 * lA; a.dArr = 10 * lA; a.dAv = 12 * lB;
      const d = { gAv: [0, -0.05 * h * lA], dArr: [0, -0.04 * h * lA], dAv: [0, -0.06 * h * lB] };
      a.bras = 2 * imp;
      let dy = -0.015 * h * Math.max(lA, lB) + 0.012 * h * imp, r = 0;
      if (o.etat === 'arme') { a.bras = 18 + 2 * Math.sin(o.t * 40); dy += 0.02 * h; }
      if (o.tf < 0.7) { const u = o.tf / 0.7; a.bras = u < 0.25 ? 18 - 73 * lisse(u / 0.25) : -55 + 55 * lisse((u - 0.25) / 0.75); r = -3 * cloche(u * 2); }
      return { a, d, corps: C(0, dy, r) };
    },
    faucheur(o, h) {
      const [lA, lB] = levees(o), imp = impact(o), a = {};
      a.gCuisse = 15 * lA; a.gJambe = -20 * lA; a.gPied = 5 * lA; a.dCuisse = -15 * lB; a.dJambe = 20 * lB; a.dPied = -5 * lB;
      a.faux = o.fige ? 0 : 3 * Math.sin(o.t * 1.3 + o.id) - 2 * imp;
      let dy = -0.02 * h * Math.max(lA, lB) + 0.01 * h * imp, r = 2 * (lA - lB);
      if (o.etat === 'arme') { a.faux = 18 + 1.5 * Math.sin(o.t * 40); r = -3; }
      if (o.tf < 0.5) { const u = o.tf / 0.5; a.faux = u < 0.3 ? 18 - 50 * lisse(u / 0.3) : -32 + 32 * lisse((u - 0.3) / 0.7); r = 4 * cloche(u); }
      return { a, corps: C(0, dy, r) };
    },
    'porte-dalle'(o, h) {
      const [lA, lB] = levees(o), imp = impact(o), a = { gJ: 8 * lA, dJ: -8 * lB };
      const d = { gJ: [0, -0.05 * h * lA], dJ: [0, -0.05 * h * lB] };
      let dy = -0.02 * h * Math.max(lA, lB) + 0.012 * h * imp, r = 2.5 * (lB - lA), s = 1;
      if (o.etat === 'arme') dy -= 0.04 * h;
      if (o.etat === 'frappe') { const c = cloche(o.u); dy += 0.03 * h * c; s = 1 + 0.06 * c; }
      return { a, d, corps: C(0, dy, r, s, s) };
    },
    'porte-dalle-nu'(o, h) { return ANIM_NU(o, h); },
    cuirasse(o, h) {
      const [lA, lB] = levees(o), imp = impact(o), a = {};
      a.cuG = 12 * lA; a.jG = -18 * lA; a.cuD = -12 * lB; a.jD = 18 * lB; a.bG = 8 * (lB - lA); a.bD = 8 * (lB - lA);
      let dy = -0.02 * h * Math.max(lA, lB) + 0.012 * h * imp, r = 3 * (lA - lB);
      if (o.etat === 'arme') { a.bG = 35; a.bD = -35; dy += 0.02 * h; }
      if (o.etat === 'frappe') { const c = cloche(o.u); a.bG = -15 * c; a.bD = 15 * c; dy += 0.02 * h * c; }
      return { a, corps: C(0, dy, r), boule: o.etat === 'tourne' };
    },
    colosse(o, h) {
      const [lA, lB] = levees(o), imp = impact(o), a = {};
      a.jG = 5 * lA; a.jD = -5 * lB; a.bG = -6 * lA + 4 * lB; a.bD = 6 * lB - 4 * lA;
      const d = { jG: [0, -0.04 * h * lA], jD: [0, -0.04 * h * lB], bG: [0, -0.02 * h * lA], bD: [0, -0.02 * h * lB] };
      let dy = -0.012 * h * Math.max(lA, lB) + 0.014 * h * imp, r = 1.5 * (lB - lA), sy = 1;
      if (o.etat === 'arme') { a.bG = 28 + Math.sin(o.t * 30); a.bD = -a.bG; dy -= 0.02 * h; }
      if (o.etat === 'frappe') { const c = cloche(o.u); a.bG = 28 - 36 * lisse(o.u * 2.5); a.bD = -a.bG; dy += 0.04 * h * c; sy = 1 - 0.04 * c; }
      return { a, d, corps: C(0, dy, r, 1, sy) };
    },
  };
  // le porte-dalle sans sa dalle (si son pantin existe) : il marche, les poings serrés
  function ANIM_NU(o, h) {
    const [lA, lB] = levees(o), imp = impact(o), a = {};
    const def = DEF['porte-dalle-nu'], noms = def ? def.morceaux.map(m => m.nom) : [];
    const d = {};
    if (noms.includes('gJ')) { a.gJ = 8 * lA; d.gJ = [0, -0.05 * h * lA]; }
    if (noms.includes('dJ')) { a.dJ = -8 * lB; d.dJ = [0, -0.05 * h * lB]; }
    if (noms.includes('bG')) a.bG = 6 * (lB - lA) + (o.etat === 'arme' ? 25 : 0);
    if (noms.includes('bD')) a.bD = 6 * (lB - lA) - (o.etat === 'arme' ? 25 : 0);
    const dy = -0.02 * h * Math.max(lA, lB) + 0.012 * h * imp;
    return { a, d, corps: C(0, dy, 2.5 * (lB - lA)) };
  }

  // ---------- le dessin ----------
  let hors = null, horsG = null;                      // une toile à part, pour teinter un golem (gelé, ou qui sort du portail)
  function normal(o) {
    return { etat: o.etat || 'marche', phi: o.phi == null ? 0.4 : o.phi, pied: o.pied ? 1 : 0, t: o.t || 0, id: o.id || 0, u: o.u || 0,
      tf: o.tf == null ? 9 : o.tf, fige: !!(o.gele || o.fige), k: o.k || 0 };
  }
  function choisir(type, o) {
    let nom = PANTIN[type];
    if (type === 'bouclier' && o.sansBouclier && DEF['porte-dalle-nu'] && pret('porte-dalle-nu')) nom = 'porte-dalle-nu';
    return nom;
  }
  function brut(g, type, nom, x, y, sc, o) {
    const T = TYPES[type], def = DEF[nom], f = T.haut * sc / def.haut, oo = normal(o);
    const miroir = def.sens && o.yaw && def.sens * o.yaw < 0 ? -1 : 1;
    const pose = ANIM[nom](oo, def.haut);
    if (pose.boule && def.boule) { boule(g, nom, def, x, y, f, miroir, oo); return; }
    if (o.grandit != null && o.grandit < 1) { const k = o.grandit; pose.corps = mul([k, 0, 0, k, 0, 0], pose.corps); }
    poser(g, nom, pose, x, y, f, miroir);
  }
  // le cuirassé roulé en boule : il tourne sur lui-même
  function boule(g, nom, def, x, y, f, miroir, o) {
    const p = planches[nom], r = def.boule.r; f *= 1.3; const R = r[3] / 2 * f;
    g.save(); g.translate(x, y - R * 0.98); g.scale(miroir, 0.97 + 0.03 * Math.sin(o.t * 30)); g.rotate((o.k * 0.5 + o.t * 3) * Math.PI);
    g.drawImage(p.img, r[0], r[1], r[2], r[3], -r[2] / 2 * f, -r[3] / 2 * f, r[2] * f, r[3] * f); g.restore();
  }
  // dessiner un golem : (x, y) ses pieds sur la toile ; sc sa taille (1 : à la profondeur du Barde)
  // o : { yaw, cote, etat, k, pied, phi, t, id, u, tf, sansBouclier, gele, teinte, alpha, grandit }
  function dessiner(g, type, x, y, sc, o, leve = 1) {
    const T = TYPES[type], top = y - T.haut * sc, film = FILM[type] && FD[FILM[type]] && filmPret(type);
    const nom = film ? null : choisir(type, o);
    if (!film) { if (FILM[type] && FD[FILM[type]]) return top; if (!DEF[nom] || !pret(nom)) { planche(nom); return top; } }
    const peindre = c => film ? brutFilm(c, type, x, y, sc, o) : brut(c, type, nom, x, y, sc, o);
    const teinte = o.gele ? 'rgba(150,225,255,.45)' : o.teinte, alpha = o.alpha == null ? 1 : o.alpha;
    if (!teinte) { if (alpha < 1) g.globalAlpha = alpha; peindre(g); if (alpha < 1) g.globalAlpha = 1; return top; }
    // teinté : on le peint à part, on le colore, puis on le pose
    const VF = film ? FD[FILM[type]][vueDe(type, o)] : null;
    const def = film ? { haut: VF.haut, boite: VF.boite } : DEF[nom], f = T.haut * sc / def.haut, b = def.boite, m = g.getTransform(), K = Math.max(0.5, Math.hypot(m.a, m.b));
    const marge = 0.25, hw = Math.max(-b[0], b[0] + b[2]) * (1 + marge) * f, bw = 2 * hw, bh = b[3] * (1 + 2 * marge) * f, bx = x - hw, by = y - b[3] * (1 + marge) * f;
    const cw = Math.ceil(bw * K), ch = Math.ceil(bh * K);
    if (!hors) { hors = toile(cw, ch); horsG = hors.getContext('2d'); }
    if (hors.width < cw || hors.height < ch) { hors.width = Math.max(hors.width, cw); hors.height = Math.max(hors.height, ch); }
    horsG.setTransform(1, 0, 0, 1, 0, 0); horsG.globalCompositeOperation = 'source-over'; horsG.clearRect(0, 0, cw + 2, ch + 2);
    horsG.setTransform(K, 0, 0, K, -bx * K, -by * K);
    peindre(horsG);
    horsG.setTransform(1, 0, 0, 1, 0, 0); horsG.globalCompositeOperation = 'source-atop'; horsG.fillStyle = teinte; horsG.fillRect(0, 0, cw, ch);
    horsG.globalCompositeOperation = 'source-over';
    if (alpha < 1) g.globalAlpha = alpha;
    g.drawImage(hors, 0, 0, cw, ch, bx, by, cw / K, ch / K);
    if (alpha < 1) g.globalAlpha = 1;
    return top;
  }
  // un golem qui vole en morceaux : t (secondes depuis sa mort), graine (pour que chaque mort soit différente)
  function eclater(g, type, x, y, sc, o, t, graine = 1) {
    if (FILM[type] && FD[FILM[type]]) {
      if (!filmPret(type) || t > MORT_T) return;
      // le coup qui l'achève : un éclair blanc (0,12 s) ; il s'écroule ; une bouffée de poussière et quelques éclats cachent le
      // passage du golem debout aux gravats ; les gravats s'effacent à la fin (MORT_T)
      if (!aMort(type)) {   // pas encore de film de mort : il s'affaisse et s'efface dans la poussière
        const u = Math.min(1, t / 0.45); g.save(); g.translate(x, y); g.scale(1, 1 - 0.75 * u * u); g.translate(-x, -y);
        g.globalAlpha = Math.max(0, 1 - t / 0.6); brutFilm(g, type, x, y, sc, { ...o, eclair: Math.max(0, 1 - t / 0.12) * 0.75 }, null); g.restore(); g.globalAlpha = 1;
        poussiere(g, x, y, TYPES[type].haut * sc, t, graine); return;
      }
      g.globalAlpha = Math.max(0, Math.min(1, (MORT_T - t) / 0.3));
      brutFilm(g, type, x, y, sc, { ...o, eclair: Math.max(0, 1 - t / 0.12) * 0.75 }, t); g.globalAlpha = 1;
      poussiere(g, x, y, TYPES[type].haut * sc, t, graine); return;
    }
    const T = TYPES[type], nom = choisir(type, o), def = DEF[nom], p = planches[nom];
    if (!def || !p || !p.ok || t > 1.1) return;
    const f = T.haut * sc / def.haut, oo = normal({ ...o, etat: 'marche', phi: 0.5 });
    const miroir = def.sens && o.yaw && def.sens * o.yaw < 0 ? -1 : 1;
    const M = matrices(def, ANIM[nom](oo, def.haut)), R0 = [f * miroir, 0, 0, f, x, y], Hh = T.haut * sc;
    let s = (graine * 9301 + 49297) % 233280; const rnd = () => (s = (s * 9301 + 49297) % 233280) / 233280;
    g.globalAlpha = Math.max(0, 1 - t / 1.1);
    for (const m of def.ordre) {
      const Mm = mul(R0, M[m.nom]), r = m.r, c = app(Mm, m.o[0] + r[2] / 2, m.o[1] + r[3] / 2);
      const vx = (rnd() - 0.5) * 2.2 * Hh, vy = -(0.4 + rnd() * 0.9) * 1.6 * Hh, vr = (rnd() - 0.5) * 12;
      const dx = vx * t, dy = vy * t + 4.2 * Hh * t * t, F = mul([1, 0, 0, 1, dx, dy], mul(tour(vr * t, c[0], c[1]), Mm));
      g.save(); g.transform(F[0], F[1], F[2], F[3], F[4], F[5]); g.drawImage(p.img, r[0], r[1], r[2], r[3], m.o[0], m.o[1], r[2], r[3]); g.restore();
    }
    g.globalAlpha = 1;
  }

  // la dalle lâchée par terre (une petite toile faite une fois, quand l'image du porte-dalle est là)
  function dalle() {
    if (dalle.s) return dalle.s;
    const nom = 'porte-dalle', def = DEF[nom], p = planches[nom];
    if (!def || !def.dalle || !p || !p.ok) return { c: toile(1, 1), w: 0, h: 0, ox: 0, oy: 0 };
    const r = def.dalle.r, w = TYPES.bouclier.haut * 0.78, h = w * r[3] / r[2];
    return (dalle.s = sprite(w + 10, h * 0.42 + 14, w / 2 + 5, h * 0.21 + 7, 2, x => {
      ell(x, 0, 3, w * 0.52, h * 0.2, 'rgba(0,0,0,.45)');
      x.save(); x.scale(1, 0.38); x.rotate(-0.04); x.drawImage(p.img, r[0], r[1], r[2], r[3], -w / 2, -h / 2 - 6, w, h); x.restore();
    }));
  }
  // la pierre de lave du mortier, en vol
  const eclat = () => eclat.s || (eclat.s = sprite(40, 40, 20, 20, 2, x => {
    x.fillStyle = rad(x, -3, -4, 1, 16, ['#fff2b0', '#ffb347', '#e0521a', '#7a1606', '#2a0603']);
    x.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU, rr = 12 + (i % 3) * 1.8; i ? x.lineTo(Math.cos(a) * rr, Math.sin(a) * rr) : x.moveTo(Math.cos(a) * rr, Math.sin(a) * rr); } x.closePath(); x.fill();
    x.strokeStyle = 'rgba(255,214,120,.9)'; x.lineWidth = 1.4; x.beginPath(); x.moveTo(-7, -2); x.lineTo(-1, 1); x.lineTo(5, -4); x.moveTo(-1, 1); x.lineTo(1, 8); x.stroke();
  }));

  return {
    TYPES, TAILLE, PANTIN, DEF, dessiner, eclater, prevoir, dalle, eclat, pieds,
    regler() {}, precuire() {}, image() { return null; },
    set base(b) { BASE = b; }, pret,
    get file() { let n = 0; for (const k in planches) if (!planches[k].ok && !planches[k].err) n++; for (const k in filmes) for (const v in filmes[k]) if (!filmes[k][v].ok && !filmes[k][v].err) n++; return n; },
    get cuits() { let n = 0; for (const k in planches) if (planches[k].ok) n++; return n; }, get cuites() { return Object.keys(planches).length; },
  };
})();
