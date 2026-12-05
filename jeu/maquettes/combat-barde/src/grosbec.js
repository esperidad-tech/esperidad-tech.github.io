// ===== GROSBEC EN 2D (version 10 — 5 décembre) : l'image A validée (Higgsfield), découpée : son corps sans bras (une 2ᵉ image
// Higgsfield, recalée au pixel), sa tête, ses deux épaulières-lanternes, ses bras (le haut, l'avant-bras et le poing). Il garde
// TOUS ses gestes d'avant (les mêmes images clés, la même mécanique) : on dit où poser la main, le coude se place tout seul.
// Romain (5 déc.) : « Grosbec en 2D, animé, très grand, qui fait bien peur », devant la porte blanche, en haut des marches.
const Gros = (() => {
  const { TAU, lueur, mel, doux } = Ou;
  const D0 = PANTINS.grosbec, P = D0.points, MO = D0.morceaux;
  const HAUT = D0.haut;                           // sa hauteur, en pixels de sa planche
  let K = 2, gk = 0.3, S = null, img = null, ok = false, BASE = 'images/';
  const REPOS = { cap: 0, tors: 0, tete: 0, penche: 0.04, roulis: 0, bas: 0, hoche: 0, cape: 0, pied: 0,
    gx: -76, gy: 26, gz: 6, go: 0, dx: 76, dy: 26, dz: 6, do_: 0,   // les mains (g : à gauche de l'écran), dans le repère du buste ; ouverte ou non
    lumG: 1, lumD: 1, lumC: 1, yeux: 1, orbe: 0 };
  const VIT = { cap: 9, tors: 11, tete: 13, penche: 13, roulis: 9, bas: 13, hoche: 12, cape: 5, pied: 22, gx: 17, gy: 17, gz: 17, dx: 17, dy: 17, dz: 17, go: 30, do_: 30, lumG: 16, lumD: 16, lumC: 16, yeux: 16, orbe: 16 };

  // ================= ses gestes =================
  // un geste = des images clés [quand (en secondes depuis son moment), ce qui change] ; entre deux, tout glisse
  function geste(cles, t) {
    if (t < cles[0][0] || t > cles[cles.length - 1][0]) return null;
    let i = 0; while (i < cles.length - 2 && t > cles[i + 1][0]) i++;
    const [t0, a] = cles[i], [t1, b] = cles[i + 1], u = doux((t - t0) / Math.max(0.001, t1 - t0)), o = {};
    for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) o[k] = mel(k in a ? a[k] : REPOS[k], k in b ? b[k] : REPOS[k], u);
    return o;
  }
  const main = (sd, x, y, z, o) => sd < 0 ? { gx: x, gy: y, gz: z, go: o } : { dx: x, dy: y, dz: z, do_: o };
  const G = {
    // il ENVOIE ses golems : il arme le bras loin derrière en se tournant, puis il le jette vers la place (la main vient vers nous)
    envoi(sd, P) { const lum = sd < 0 ? 'lumG' : 'lumD'; return [[-0.98 * P, {}],
      [-0.5 * P, { cap: 0.44 * sd, tors: 0.24 * sd, tete: -0.52 * sd, penche: -0.1, bas: 5, cape: -0.5, ...main(sd, sd * 108, -112, -22, 0), [lum]: 1.9, yeux: 1.5 }],
      [-0.14 * P, { cap: 0.52 * sd, tors: 0.3 * sd, tete: -0.6 * sd, penche: -0.15, bas: 9, cape: -0.7, ...main(sd, sd * 114, -124, -26, 0), [lum]: 2.3, yeux: 1.8 }],
      [-0.03, { cap: -0.36 * sd, tors: -0.3 * sd, tete: 0.16 * sd, penche: 0.36, bas: 13, cape: 1, ...main(sd, sd * 14, -28, 108, 1), [lum]: 2.4, yeux: 2.2 }],
      [0.32 * P, { cap: -0.3 * sd, tors: -0.2 * sd, tete: 0.1 * sd, penche: 0.26, bas: 9, cape: 0.6, ...main(sd, sd * 4, -6, 84, 1), yeux: 1.5 }],
      [0.98 * P, {}]]; },
    // la DÉCHARGE : la lumière des deux lanternes descend dans ses mains, il la ramène contre lui, puis il la pousse des deux paumes
    decharge(sd, P) { return [[-1.0 * P, {}],
      [-0.58 * P, { gx: -17, gy: -34, gz: 46, dx: 17, dy: -34, dz: 46, go: 1, do_: 1, bas: 11, penche: 0.16, lumG: 2.1, lumD: 2.1, lumC: 2, orbe: 0.55, cape: -0.3, hoche: 0.14 }],
      [-0.16 * P, { gx: -24, gy: -60, gz: 14, dx: 24, dy: -60, dz: 14, go: 1, do_: 1, bas: 6, penche: -0.14, lumG: 2.4, lumD: 2.4, lumC: 2.3, orbe: 1, yeux: 2, cape: -0.7, hoche: -0.12 }],
      [-0.03, { gx: -19, gy: -42, gz: 110, dx: 19, dy: -42, dz: 110, go: 1, do_: 1, bas: 13, penche: 0.38, cape: 1, yeux: 2.3, orbe: 0, lumC: 2 }],
      [0.36 * P, { gx: -24, gy: -28, gz: 86, dx: 24, dy: -28, dz: 86, go: 1, do_: 1, penche: 0.28, bas: 8, cape: 0.5 }],
      [1.0 * P, {}]]; },
    // sa décharge lui revient dans le casque : il part en arrière, les bras qui battent
    touche(sd) { return [[0, { penche: -0.36, tete: 0.62 * sd, hoche: -0.42, bas: 9, roulis: 0.12 * sd, gx: -108, gy: -62, gz: 4, dx: 108, dy: -70, dz: -4, go: 1, do_: 1, cape: -1, yeux: 2.6 }],
      [0.3, { penche: -0.22, tete: -0.3 * sd, roulis: -0.1 * sd, bas: 12, gx: -96, gy: -30, gz: 16, dx: 92, dy: -22, dz: 12, go: 1, do_: 1, yeux: 0.4 }], [0.75, { penche: 0.16, bas: 9, yeux: 0.5 }]]; },
    // « ASSEZ ! SILENCE ! » : les deux poings au ciel, puis il les abat et frappe du pied
    silence() { return [[0, {}], [0.2, { gx: -64, gy: -152, gz: 12, dx: 64, dy: -152, dz: 12, penche: -0.18, hoche: -0.34, bas: 4, yeux: 2.4, cape: -0.5, pied: 1, lumC: 2.2 }],
      [0.5, { gx: -70, gy: -158, gz: 6, dx: 70, dy: -158, dz: 6, penche: -0.22, hoche: -0.4, bas: 2, yeux: 2.6, pied: 1, lumC: 2.4 }],
      [0.64, { gx: -36, gy: 4, gz: 62, dx: 36, dy: 4, dz: 62, penche: 0.44, hoche: 0.2, bas: 19, yeux: 2.2, cape: 1, pied: 0 }],
      [1.3, { gx: -34, gy: 8, gz: 56, dx: 34, dy: 8, dz: 56, penche: 0.36, bas: 15, yeux: 1.8, cape: 0.3 }], [1.9, {}]]; },
    // un petit sursaut quand la fête lui tombe dessus
    sursaut(sd) { return [[0, { penche: -0.16, tete: 0.3 * sd, bas: 5, yeux: 2.4, roulis: 0.05 * sd }], [0.28, {}]]; },
  };
  const file = []; // les gestes en cours : { cles, t0 }
  function jouer(nom, t0, sd = 1, P = 0.5) { if (file.some(f => f.nom === nom && Math.abs(f.t0 - t0) < 0.06)) return; file.push({ nom, t0, cles: G[nom](sd, P) }); if (file.length > 6) file.shift(); }

  // E0 : { pul, P, mode ('combat', 'silence', 'relance', 'victoire'), oreilles, malTete, sonne, colere, fissures }
  function maj(now, E0, dt) {
    const C = { ...REPOS }, pul = E0.pul || 0;
    // sa vie au repos : il respire, il se balance, sa tête surveille la place
    C.cap = 0.09 * Math.sin(now * 0.47); C.tors = 0.05 * Math.sin(now * 0.71 + 1); C.tete = 0.4 * Math.sin(now * 0.31) + 0.1 * Math.sin(now * 0.87 + 2);
    C.bas = 1.5 + Math.sin(now * 1.5) * 1.2 + pul * 1.6; C.hoche = 0.03 + pul * 0.04; C.gz = 6 + Math.sin(now * 0.9) * 3; C.dz = 6 + Math.sin(now * 0.9 + 2) * 3;
    C.lumG = C.lumD = C.lumC = 1 + pul * 0.35; C.yeux = 1 + (E0.colere || 0) * 0.6;
    // IL BAT LA MESURE (Romain, 24 nov., 22 h 25) : la tête hoche, les genoux plient, les épaules balancent d'un côté puis de l'autre, un
    // pied se lève et retombe pile sur le temps. Au refrain, bien plus fort : il tourne la tête d'un côté à l'autre et pompe des poings.
    if (E0.mode === 'combat' && E0.phase != null) {
      const m = E0.mega || 0, cote = (E0.n || 0) % 2 ? 1 : -1, ph = E0.phase, leve = ph > 0.5 ? Math.sin((ph - 0.5) * 2 * Math.PI) : 0;
      C.hoche += pul * (0.1 + 0.12 * m); C.bas += pul * (3 + 5 * m); C.roulis += cote * (0.025 + 0.055 * m) * Math.cos(ph * Math.PI); C.pied = leve * (0.35 + 0.3 * m);
      if (m > 0.3) { C.tete = cote * 0.34 * m; C.gy -= pul * 20 * m; C.dy -= pul * 20 * m; C.go = 1; C.do_ = 1; C.penche += pul * 0.06 * m; }
      // AU DERNIER ACTE, IL DANSE À FOND, malgré lui (Romain, 23 h 23 : « une danse de techno […] et pareil pour le maire […] ils sont à
      // fond ») : la tête baissée qui part d'un côté puis de l'autre, un poing levé bien haut qui pompe à chaque temps (il change de bras
      // tous les quatre temps), l'autre poing qui cogne en bas, les genoux qui plient fort, les épaules qui roulent, la cape qui claque.
      if (E0.folie) {
        const haut = ((E0.n || 0) >> 2) % 2 ? 'd' : 'g', bas = haut === 'g' ? 'd' : 'g', sg = haut === 'g' ? -1 : 1;
        C.tete = cote * 0.62; C.hoche = 0.2 + pul * 0.24; C.penche = 0.13 + pul * 0.08; C.bas = 3 + pul * 11; C.roulis = cote * 0.1 * Math.cos(ph * Math.PI); C.tors = cote * 0.12; C.pied = leve * 0.75; C.cape = -0.8 * pul;
        C[haut + 'x'] = sg * 70; C[haut + 'y'] = -128 - pul * 34; C[haut + 'z'] = 10; C[bas + 'x'] = -sg * 62; C[bas + 'y'] = -34 - pul * 26; C[bas + 'z'] = 26; C.go = 1; C.do_ = 1; C.lumC = 1.6 + pul;
      }
    }
    if (E0.colere > 0.5) C.roulis += Math.sin(now * 31) * 0.008 * E0.colere;
    if (E0.mode === 'relance' && !E0.oreilles) Object.assign(C, { gx: 20, gy: -30, gz: 38, dx: -18, dy: -20, dz: 44, tete: 0.12 * Math.sin(now * 0.6), hoche: 0.12, pied: pul > 0.5 ? 0.25 : 0, penche: 0.0 }); // les bras croisés, il tape du pied
    if (E0.oreilles) Object.assign(C, { gx: -31, gy: -98, gz: 13, dx: 31, dy: -98, dz: 13, go: 0, do_: 0, penche: 0.15, bas: 6 + pul * 4, tete: 0.26 * Math.sin(now * 8.5), hoche: 0.16, roulis: 0.05 * Math.sin(now * 4.2), yeux: 0.7 }); // il se bouche les oreilles
    if (E0.malTete) Object.assign(C, { gx: -27, gy: -113, gz: 15, dx: 27, dy: -113, dz: 15, go: 1, do_: 1, penche: 0.12, bas: 11, tete: 0.22 * Math.sin(now * 1.1), roulis: 0.11 * Math.sin(now * 1.7), hoche: 0.2 + 0.08 * Math.sin(now * 2.3), yeux: 0.45 + 0.2 * Math.sin(now * 5), lumG: 0.5, lumD: 0.5, lumC: 0.5, cap: 0.1 * Math.sin(now * 0.8) }); // il se tient la tête
    else if (E0.sonne) Object.assign(C, { penche: 0.17, bas: 9, tete: 0.34 * Math.sin(now * 3), roulis: 0.07 * Math.sin(now * 2.2), gx: -78, gy: 34, gz: 12, dx: 78, dy: 34, dz: 12, yeux: 0.4 + 0.2 * Math.sin(now * 9), lumG: 0.6, lumD: 0.6, lumC: 0.6, hoche: 0.22 });
    for (let i = file.length - 1; i >= 0; i--) { const f = file[i], o = geste(f.cles, now - f.t0); if (o) Object.assign(C, o); else if (now - f.t0 > f.cles[f.cles.length - 1][0]) file.splice(i, 1); }
    if (!S) S = { ...C };
    for (const k in REPOS) S[k] += (C[k] - S[k]) * (1 - Math.exp(-VIT[k] * Math.min(0.1, dt)));
  }


  // EN 2D, il ENVOIE ses golems en tendant le bras vers le portail qui s'ouvre (Romain, 5 déc. : « il tend la main du côté du
  // portail ») : il lève le poing bien haut sur le côté, puis il jette le bras tendu vers le portail, et le garde tendu un instant.
  G.envoi = (sd, P) => { const lum = sd < 0 ? 'lumG' : 'lumD'; return [[-0.98 * P, {}],
    [-0.5 * P, { cap: 0.18 * sd, tete: 0.35 * sd, bas: 4, penche: -0.08, ...main(sd, sd * 118, -150, 0, 0), [lum]: 1.9, yeux: 1.5 }],
    [-0.14 * P, { cap: 0.22 * sd, tete: 0.42 * sd, bas: 6, penche: -0.12, ...main(sd, sd * 126, -166, 0, 0), [lum]: 2.3, yeux: 1.8 }],
    [-0.03, { cap: -0.12 * sd, tete: 0.55 * sd, penche: 0.18, bas: 11, ...main(sd, sd * 160, -36, 24, 1), [lum]: 2.4, yeux: 2.2 }],
    [0.4 * P, { cap: -0.08 * sd, tete: 0.45 * sd, penche: 0.12, bas: 8, ...main(sd, sd * 152, -30, 16, 1), yeux: 1.6 }],
    [0.98 * P, {}]]; };

  // ================= son dessin =================
  const mul = (A, B) => [A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1], A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3], A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5]];
  const app = (M, x, y) => [M[0] * x + M[2] * y + M[4], M[1] * x + M[3] * y + M[5]];
  const tour = (a, px, py, k = 1, dx = 0, dy = 0) => { const c = Math.cos(a) * k, s = Math.sin(a) * k; return [c, s, -s, c, px + dx - c * px + s * py, py + dy - s * px - c * py]; };
  // ses mains : les positions d'avant (dans le repère de son buste, en unités d'avant) → sa planche. Calé pour que ses mains au
  // repos tombent pile où l'image les a.
  const KS = 2.2, OS = { g: [-55, -58], d: [55, -58] }, EP = { g: P.epauleG, d: P.epauleD }, CO = { g: P.coudeG, d: P.coudeD }, MA = { g: P.mainG, d: P.mainD };
  const L1 = { g: Math.hypot(CO.g[0] - EP.g[0], CO.g[1] - EP.g[1]), d: Math.hypot(CO.d[0] - EP.d[0], CO.d[1] - EP.d[1]) };
  const L2 = { g: Math.hypot(MA.g[0] - CO.g[0], MA.g[1] - CO.g[1]), d: Math.hypot(MA.d[0] - CO.d[0], MA.d[1] - CO.d[1]) };
  const DEC = {}; for (const m of ['g', 'd']) DEC[m] = [MA[m][0] - (EP[m][0] + KS * (REPOS[m + 'x'] - OS[m][0])), MA[m][1] - (EP[m][1] + KS * (REPOS[m + 'y'] - OS[m][1]))];
  function bras(m, Sx, Sy, Sz) {
    const s = EP[m], c0 = CO[m], h0 = MA[m], l1 = L1[m], l2 = L2[m], sd = m === 'g' ? -1 : 1;
    const tx = s[0] + KS * (Sx - OS[m][0]) + DEC[m][0], ty = s[1] + KS * (Sy - OS[m][1]) + DEC[m][1] + (Sz - REPOS[m + 'z']) * 0.2 * KS;
    const dx = tx - s[0], dy = ty - s[1], d = Math.hypot(dx, dy) || 1;
    const dd = Math.max(Math.abs(l1 - l2) + 2, Math.min(l1 + l2 - 0.5, d));
    const base = Math.atan2(dy, dx), A = Math.acos(Math.max(-1, Math.min(1, (l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd))));
    const e1 = [s[0] + l1 * Math.cos(base + A), s[1] + l1 * Math.sin(base + A)], e2 = [s[0] + l1 * Math.cos(base - A), s[1] + l1 * Math.sin(base - A)];
    const e = (e1[0] - e2[0]) * sd > 0 ? e1 : e2;                       // le coude, vers l'extérieur
    const vx = tx - e[0], vy = ty - e[1], vn = Math.hypot(vx, vy) || 1, h = [e[0] + vx / vn * l2, e[1] + vy / vn * l2];
    const a1 = Math.atan2(e[1] - s[1], e[0] - s[0]) - Math.atan2(c0[1] - s[1], c0[0] - s[0]);
    const a2 = Math.atan2(h[1] - e[1], h[0] - e[0]) - Math.atan2(h0[1] - c0[1], h0[0] - c0[0]);
    const kz = 1 + Math.max(-40, Math.min(120, Sz - REPOS[m + 'z'])) * 0.0022;   // la main qui vient vers nous grossit un peu
    return { haut: tour(a1, s[0], s[1]), avant: tour(a2, c0[0], c0[1], kz, e[0] - c0[0], e[1] - c0[1]), main: h };
  }
  let cadre = null;   // ce qu'on dessine : la matrice de chaque morceau (repère de sa planche, ses pieds en 0, 0)
  function calculer() {
    if (!S) return;
    const sy = (1 - S.bas * 0.006) * (1 - Math.abs(S.penche) * 0.08), sx = 1 + S.penche * 0.03, sh = (S.cap + S.tors) * 0.18, r = S.roulis;
    const c = Math.cos(r), s = Math.sin(r);
    const B = mul([c, s, -s, c, 0, 0], mul([1, 0, -sh, 1, 0, 0], [sx, 0, 0, sy, 0, 0]));
    const bg = bras('g', S.gx, S.gy, S.gz), bd = bras('d', S.dx, S.dy, S.dz);
    const tete = tour(S.tete * 0.1 + S.roulis * 0.4, P.cou[0], P.cou[1], 1, S.tete * 16, S.hoche * 22);
    const M = { corps: B, tete: mul(B, tete), b_corps: B, b_hautG: mul(B, bg.haut), b_hautD: mul(B, bd.haut), b_avantG: mul(B, bg.avant), b_avantD: mul(B, bd.avant) };
    const pts = { mainG: app(B, ...bg.main), mainD: app(B, ...bd.main), tete: app(M.tete, ...P.tete), yeuxG: app(M.tete, ...P.yeuxG), yeuxD: app(M.tete, ...P.yeuxD),
      lanG: app(B, ...P.lanG), lanD: app(B, ...P.lanD), coeur: app(B, ...P.coeur) };
    S._pts = {}; for (const k in pts) S._pts[k] = [pts[k][0], pts[k][1], 1];
    cadre = M;
  }
  const ORDRE = Object.keys(MO).sort((a, b) => MO[a].z - MO[b].z);
  function dessiner(c, x, y) {
    if (!ok || !cadre) return;
    const R0 = [gk, 0, 0, gk, x, y];
    for (const nom of ORDRE) {
      const m = MO[nom], Mm = mul(R0, cadre[nom] || cadre.corps), r = m.r;
      c.save(); c.transform(Mm[0], Mm[1], Mm[2], Mm[3], Mm[4], Mm[5]); c.drawImage(img, r[0], r[1], r[2], r[3], m.o[0], m.o[1], r[2], r[3]); c.restore();
    }
    // ses lumières : les yeux (sa colère), les deux lanternes, le soleil de sa poitrine
    const q = S._pts, pt = n => [x + q[n][0] * gk, y + q[n][1] * gk], k = gk / 0.36;
    const yx = Math.min(2.6, S.yeux);
    for (const n of ['yeuxG', 'yeuxD']) { const [a, b] = pt(n); Ou.poser(c, lueur(16, '255,40,24', 1, 0.6, 1), a, b, k * (0.55 + yx * 0.3), Math.min(1, 0.35 + yx * 0.3)); }
    for (const [n, l] of [['lanG', S.lumG], ['lanD', S.lumD]]) { const [a, b] = pt(n); Ou.poser(c, lueur(40, '255,190,80', 1, 0.4, 1), a, b, k * (0.7 + l * 0.25), Math.min(1, 0.25 + l * 0.3)); }
    { const [a, b] = pt('coeur'); Ou.poser(c, lueur(40, '255,170,60', 1, 0.5, 1), a, b, k * (0.6 + S.lumC * 0.3), Math.min(1, 0.2 + S.lumC * 0.3)); }
  }

  // ================= pour le jeu =================
  function construire(K0, gk0) {
    K = K0; gk = gk0;
    if (!img) { img = new Image(); img.decoding = 'async'; img.onload = () => { ok = true; }; img.src = BASE + 'grosbec.webp'; }
  }
  let tMaj = 0;
  function rafraichir(now, E0) { const dt = Math.max(0, now - tMaj); tMaj = now; maj(now, E0, dt); calculer(); }
  function point(nom, x, y) { const q = S && S._pts && S._pts[nom]; return q ? { x: x + q[0] * gk, y: y + q[1] * gk, p: q[2] } : { x, y: y - HAUT * 0.75 * gk, p: 1 }; }
  function image() {}
  return { construire, rafraichir, dessiner, point, jouer, image, geste, G, REPOS, HAUT, get S() { return S; }, get orbe() { return S ? S.orbe : 0; }, get gk() { return gk; }, set base(b) { BASE = b; }, get pret() { return ok; } };
})();
