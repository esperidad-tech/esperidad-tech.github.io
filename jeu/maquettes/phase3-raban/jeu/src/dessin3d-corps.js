
/* ---------- les éclairs de Raban : de sa main jusqu'au héros ---------- */
function eclairs(c, S) {
  c.save(); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round'; c.lineJoin = 'round';
  S.eclairs.forEach(function (e) {
    if (S.reel < e.t) return;
    var main = Monde.rabanMain(-1), cible;   // (R, 7 déc.) toujours de la main qu'il tend (son geste d'éclair)
    if (e.vers === 'moi') { if (!P3.vivant(S)) return; cible = piedsHeros(S); }
    else { var a = S.amis[e.vers]; if (!a || (S.seul && a.mort > 0)) return; cible = pointAmi(e.vers); }
    var u = (S.reel - e.t) / REG.eclair.montre, g = Math.floor(S.reel * 30) * 7 + e.t * 13, f = 1 - u;
    var pts = zigzag(c, main[0], main[1], cible[0], cible[1], 13, V.T * 1.1, g);
    c.strokeStyle = 'rgba(255,30,30,' + 0.28 * f + ')'; c.lineWidth = 16; c.stroke();
    c.strokeStyle = 'rgba(255,110,100,' + 0.6 * f + ')'; c.lineWidth = 5.5; c.stroke();
    c.strokeStyle = 'rgba(255,248,245,' + f + ')'; c.lineWidth = 2; c.stroke();
    [3, 7, 10].forEach(function (k2, ib) { var p0 = pts[k2]; if (!p0) return; var ang = Math.atan2(cible[1] - main[1], cible[0] - main[0]) + (ib % 2 ? 0.7 : -0.7), L2 = V.T * (0.8 + bruit(g + ib) * 0.8);
      zigzag(c, p0[0], p0[1], p0[0] + Math.cos(ang) * L2, p0[1] + Math.sin(ang) * L2, 5, V.T * 0.4, g + 50 + ib); c.strokeStyle = 'rgba(255,200,200,' + 0.6 * f + ')'; c.lineWidth = 1.2; c.stroke(); });
    Eff.halo(c, main[0], main[1], V.T * 0.9 * f, '255,200,170', f, 0.8);
    Eff.halo(c, cible[0], cible[1], V.T * 0.9 * f, '255,90,80', f, 0.6);
  });
  c.restore();
}


/* ==========================================================
   (v9, R 8 déc. 0 h 24) LE CRISTAL ET LE CORBEAU, par-dessus la 3D
   - le CORBEAU D'ÉNERGIE (R : « un corbeau qui pique, avec des grandes ailes… des effets magnifiques d'énergie… toujours rouge ») :
     peint une fois dans plusieurs poses d'ailes (toiles gardées), puis posé à chaque image : il tourne au-dessus de la salle (à peine
     visible chez les autres : « presque invisible »), pique sur son quart (on le voit tomber, trop tard pour fuir), remonte ; dédoublé,
     ils sont deux ;
   - chez le PRISONNIER : la vue à travers le cristal (R : « des multiples facettes… lisible avant tout, juste joli ») — des facettes sur
     les bords seulement, le milieu net ; des fissures qui avancent (l'horloge du cristal) ; puis tout vole en éclats ;
   - les éclats, la frappe, les coups sur le cristal.
   ========================================================== */
var POSES = {};
function spriteCorbeau(f, s) {   // f : les ailes (-1 rabattues vers la queue … 1 levées) ; s : leur ouverture (0,55 … 1)
  var cle = f.toFixed(2) + '|' + s.toFixed(2); if (POSES[cle]) return POSES[cle];
  var L = 640, Hh = 420, cv = toile(L, Hh), x = cv.getContext('2d'); x.translate(L / 2, Hh / 2 - 10);
  var tipY = -20 - 70 * f, aile = function (d) {   // d = -1 : l'aile gauche ; 1 : la droite
    var Wx = d * 118 * s, Wy = -52 - 34 * f, Tx = d * 255 * s, Ty = tipY;
    x.moveTo(d * 20, -32);
    x.bezierCurveTo(d * 60 * s, -70 - 10 * f, Wx - d * 20, Wy - 18, Wx, Wy);
    x.bezierCurveTo(Wx + d * 60 * s, Wy - 6, Tx - d * 30 * s, Ty - 16, Tx, Ty);
    for (var i = 0; i < 5; i++) {   // les cinq grandes plumes du bout de l'aile, comme des doigts
      var fx = Tx - d * i * 24 * s, fy = Ty + 6 + i * 13 + (f < 0 ? -i * 4 * f : 0), nx = fx - d * 12 * s, ny = fy - 2 + 16;
      if (i) x.lineTo(fx, fy);
      x.lineTo(fx - d * 6 * s, fy + 22); x.lineTo(nx, ny);
    }
    x.bezierCurveTo(d * 120 * s, 22 - 18 * f, d * 70 * s, 30 - 10 * f, d * 36, 24);
    x.lineTo(d * 20, 10);
  };
  var forme = function () {
    x.beginPath(); aile(-1); x.closePath(); x.moveTo(0, 0); aile(1); x.closePath();
    x.moveTo(26, 0); x.ellipse(0, 0, 26, 60, 0, 0, Math.PI * 2);   // le corps
    x.moveTo(22, -60); x.arc(0, -60, 22, 0, Math.PI * 2);         // la tête
    x.moveTo(-9, -76); x.lineTo(0, -112); x.lineTo(9, -76); x.closePath();   // le bec
    x.moveTo(-16, 48); x.lineTo(-44, 128); x.lineTo(-22, 120); x.lineTo(-12, 140); x.lineTo(0, 128); x.lineTo(12, 140); x.lineTo(22, 120); x.lineTo(44, 128); x.lineTo(16, 48); x.closePath();   // la queue en éventail
  };
  // 1. la lueur (floue, rouge profond) ; 2. le corps d'énergie (cœur clair, bords rouges) ; 3. les plumes et le liseré
  x.save(); x.filter = 'blur(14px)'; x.globalAlpha = 0.9; x.fillStyle = 'rgb(255,30,20)'; forme(); x.fill(); x.restore();
  var g = x.createRadialGradient(0, -20, 6, 0, -10, 260); g.addColorStop(0, 'rgba(255,235,220,1)'); g.addColorStop(0.18, 'rgba(255,120,90,0.95)'); g.addColorStop(0.5, 'rgba(255,40,30,0.85)'); g.addColorStop(1, 'rgba(150,0,10,0.75)');
  x.fillStyle = g; forme(); x.fill();
  x.strokeStyle = 'rgba(255,225,215,0.85)'; x.lineWidth = 2.2; forme(); x.stroke();
  x.strokeStyle = 'rgba(255,240,230,0.5)'; x.lineWidth = 1.4;
  [-1, 1].forEach(function (d) { for (var i = 0; i < 7; i++) { var k = i / 6; x.beginPath(); x.moveTo(d * (24 + 90 * k) * s, -40 - 20 * f * k); x.lineTo(d * (60 + 190 * k) * s, (-10 - 60 * f) * k + 30 - 10 * k); x.stroke(); } });
  x.fillStyle = '#fff'; x.beginPath(); x.arc(-7, -64, 3.2, 0, Math.PI * 2); x.arc(7, -64, 3.2, 0, Math.PI * 2); x.fill();   // les yeux, blancs
  POSES[cle] = cv; return cv;
}
function ciel(t, k) { var a = t * 0.9 + k * Math.PI; return [12 + Math.cos(a) * 3.4, 7.5 + Math.sin(a) * 1.5, 3.5 + 0.3 * Math.sin(t * 1.7 + k)]; }
function melange(a, b, q, arc) { return [a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q + (arc || 0) * Math.sin(q * Math.PI)]; }
// où est le corbeau (k = 0) et son double (k = 1) au temps T : [x, y, z] (en pas, z en mètres), et sa pose ; null : pas là
function corbeau(cr, T, k) {
  var u = T - cr.t0, R = [12, 8.0, 2.2], C = Monde.CENTRES_Q;
  if (u < 0.45 || T >= cr.fin - 0.4) return null;
  if (T >= cr.casse + 0.2) return k ? null : {p: melange(ciel(T, 0), R, lisse01((T - cr.casse - 0.2) / (cr.fin - 0.6 - cr.casse)), 0), pique: false};   // il redescend à sa place
  if (u < 1.6) return k ? null : {p: melange(R, ciel(T, 0), lisse01((u - 0.45) / 1.15), 1.2), pique: false};   // il sort de Raban et monte
  var pq = null; for (var i = 0; i < cr.piques.length; i++) if (cr.piques[i].tA <= T) pq = cr.piques[i];
  if (k === 1 && (!pq || pq.quarts.length < 2 || T >= pq.tI)) return null;
  if (pq && T >= pq.tI - 0.45 && T < pq.tI) {   // le piqué : il plonge sur le milieu de son quart
    var q = (T - (pq.tI - 0.45)) / 0.45, c = C[pq.quarts[k]]; return {p: melange(ciel(pq.tI - 0.45, k), [c[0], c[1], 0.3], q * q, 0), pique: true};
  }
  if (pq && T >= pq.tI && T < pq.tI + 1.0) {   // il a éclaté au sol ; il se reforme et remonte
    if (T < pq.tI + 0.15) return null; var c0 = C[pq.quarts[0]]; return {p: melange([c0[0], c0[1], 0.4], ciel(T, 0), lisse01((T - pq.tI - 0.15) / 0.85), 0.6), pique: false};
  }
  if (k === 1) return {p: melange(ciel(T, 0), ciel(T, 1), lisse01((T - pq.tA) / 0.7), 0.4), pique: false};   // il se dédouble
  return {p: ciel(T, 0), pique: false};
}
function lisse01(q) { q = cl(q, 0, 1); return q * q * (3 - 2 * q); }
var dernierCorbeau = {};
function corbeaux(c, S, crP) {
  var cr = S.combat === 2 ? P3.cristalA(S.su, S.T) : null; if (!cr) { dernierCorbeau = {}; return; }
  var prison = P3.enPrison(S), t = S.reel;
  for (var k = 0; k < 2; k++) {
    var o = corbeau(cr, S.T, k); if (!o) { delete dernierCorbeau[k]; continue; }
    var e = Monde.ecran(o.p[0], o.p[1], o.p[2]), a = Monde.ecran(o.p[0], o.p[1], 0), b = Monde.ecran(o.p[0], o.p[1], 1), ppm = Math.abs(a[1] - b[1]);
    var av = dernierCorbeau[k], ang = av ? Math.atan2(e[1] - av[1], e[0] - av[0]) : -Math.PI / 2;
    if (av && Math.hypot(e[0] - av[0], e[1] - av[1]) < 0.3) ang = av[2]; dernierCorbeau[k] = [e[0], e[1], ang];
    var envergure = (o.pique ? 6.2 : 4.4) * ppm, sp, al;
    if (o.pique) { sp = spriteCorbeau(-0.8, 0.62); al = 1; }
    else { var fl = Math.sin(t * 2.4 * Math.PI * 2 / 2.4 + k); sp = spriteCorbeau(Math.round(fl * 4) / 4, 1 - 0.1 * Math.abs(fl)); al = prison ? 0.95 : 0.4; }   // (R) chez les autres : à peine visible
    var sc = envergure / 510;
    c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = al; c.translate(e[0], e[1]); c.rotate(ang + Math.PI / 2);
    c.drawImage(sp, -sp.width / 2 * sc, -(sp.height / 2 - 10) * sc, sp.width * sc, sp.height * sc); c.restore();
    if (Math.random() < (o.pique ? 1 : 0.5)) Eff.ajouter({x: e[0] + (Math.random() - 0.5) * envergure * 0.5, y: e[1] + (Math.random() - 0.5) * envergure * 0.2, vx: (Math.random() - 0.5) * 30, vy: -10 - Math.random() * 30, max: 0.6, r: 2.5, rgb: Math.random() < 0.6 ? '255,50,30' : '255,170,140'});   // une traînée d'étincelles
  }
}
// la vue à travers le cristal (le prisonnier) : des facettes sur les bords, le milieu net ; les fissures avancent ; tout vole en éclats
var FACETTES = null, CADRE = new Image(); CADRE.src = 'cristal-cadre.png';   // (v11) le cadre de cristaux, peint (Higgsfield) directement sur fond transparent : détouré, opaque
function facettesDe(W, H) {
  if (FACETTES && FACETTES.W === W && FACETTES.H === H) return FACETTES;
  var r = Math.random, l = [], n = 26;   // des triangles plantés le long du bord, pointe vers le milieu
  for (var i = 0; i < n; i++) {
    var a = i / n * TAU + (r() - 0.5) * 0.12, b = (i + 1) / n * TAU + (r() - 0.5) * 0.12;
    var bord = function (an) { var cx = Math.cos(an), cy = Math.sin(an), k = Math.min(Math.abs((W / 2 + 4) / (cx || 1e-6)), Math.abs((H / 2 + 4) / (cy || 1e-6))); return [W / 2 + cx * k, H / 2 + cy * k]; };
    var m = (a + b) / 2, prof = 0.8 + r() * 0.1, pa = bord(a), pb = bord(b), pm = bord(m);   // (R : « lisible avant tout ») les facettes restent sur les bords
    var pt = [W / 2 + (pm[0] - W / 2) * prof, H / 2 + (pm[1] - H / 2) * prof];
    l.push({p: [pa, pb, pt], lum: r(), ph: r() * 6, dir: [Math.cos(m), Math.sin(m)]});
  }
  // les fissures : courtes, en zigzag, qui partent du bord et restent près du bord (jamais au milieu), avec une petite branche
  var fentes = [], u = Math.min(W, H);
  for (i = 0; i < 12; i++) { var an = r() * TAU, pts = [], cx0 = Math.cos(an), cy0 = Math.sin(an), k0 = Math.min(Math.abs((W / 2) / (cx0 || 1e-6)), Math.abs((H / 2) / (cy0 || 1e-6)));
    var x0 = W / 2 + cx0 * k0, y0 = H / 2 + cy0 * k0, dir = Math.atan2(H / 2 - y0, W / 2 - x0);
    for (var j = 0; j < 5; j++) { pts.push([x0, y0]); var tu = dir + (r() - 0.5) * 1.5; x0 += Math.cos(tu) * u * 0.035; y0 += Math.sin(tu) * u * 0.035; }
    var bi = 2, br = [pts[bi]], bx0 = pts[bi][0], by0 = pts[bi][1]; for (j = 0; j < 2; j++) { var tb = dir + (r() < 0.5 ? 1 : -1) * (0.8 + r() * 0.5); bx0 += Math.cos(tb) * u * 0.03; by0 += Math.sin(tb) * u * 0.03; br.push([bx0, by0]); }
    fentes.push({pts: pts, br: br, quand: i / 12 * 0.9 + r() * 0.06}); }
  FACETTES = {W: W, H: H, l: l, fentes: fentes}; return FACETTES;
}
function facettes(c, S, W, H) {
  var cr = S.combat === 2 ? P3.cristalA(S.su, S.T) : null; if (!cr || cr.prisonnier !== S.moi) return;
  var T = S.T, u = T - cr.t0, F = facettesDe(W, H), t = S.reel;
  var entre = lisse01((u - 0.4) / 0.8), sortie = T >= cr.casse ? (T - cr.casse) / 0.6 : 0; if (sortie >= 1 || entre <= 0) return;
  var fente = cl((T - cr.tenu) / (cr.casse - cr.tenu), 0, 1), pouls = fente > 0.82 ? Math.pow(Math.sin(t * (6 + 10 * (fente - 0.82) / 0.18)) * 0.5 + 0.5, 2) : 0;
  c.save();
  // (v11, R 8 déc. 9 h 08 : « à moitié transparent, c'est moche… juste des détourages ») plus de voile, plus de fissures dessinées : seulement
  // le cadre de cristaux détouré (opaque) ; c'est lui l'horloge : il se resserre doucement pendant les 25 s, tremble à la fin, puis s'envole
  if (CADRE.complete && CADRE.naturalWidth) {
    var tr = pouls > 0 ? 3 * pouls : 0, jx = tr * Math.sin(t * 47), jy = tr * Math.cos(t * 53);
    var ex = 1.16 - 0.16 * fente + 0.35 * sortie, ey = 1.12 - 0.12 * fente + 0.35 * sortie;   // (au début, un peu plus grand que l'écran ; à la fin, juste l'écran)
    c.globalAlpha = entre * (1 - sortie); c.drawImage(CADRE, W / 2 - W * ex / 2 + jx, H / 2 - H * ey / 2 + jy, W * ex, H * ey); c.globalAlpha = 1;
  }
  c.restore();
}

/* ---------- la vibration (R, 7 déc. 15 h 10) ---------- */
var tic = null;
function vibrer(ms) {
  try { if (navigator.vibrate && navigator.vibrate(ms)) return; } catch (e) {}
  try {   // l'iPhone ne connaît pas navigator.vibrate ; Safari 18 fait un petit « tic » quand une case à bascule change : un tic, ou une série pour une longue vibration
    if (!tic) { tic = document.createElement('label'); tic.style.cssText = 'position:fixed;left:-99px;top:0;opacity:0;pointer-events:none'; tic.innerHTML = '<input type="checkbox" switch>'; document.body.appendChild(tic); }
    var n = ms >= 300 ? Math.round(ms / 110) : 1;
    for (var i = 0; i < n; i++) setTimeout(function () { tic.click(); }, i * 110);
  } catch (e) {}
}

/* ---------- les attaques des héros ---------- */
function trajet(S, s, role, depart) {
  var arrivee = s.cristal || (SG.S && SG.S.cristal && SG.S.T < SG.S.cristal.casse) ? Monde.cristalEcran() : Monde.centrePartie(s.part), k, a, b, hautA;   // (v9) pendant un cristal, on tire sur le cristal
  if (s.retour) { a = arrivee; b = piedsHeros(S); k = cl(s.t / REG.sort.retour, 0, 1); hautA = V.T * 0.6; }
  else { a = depart || Monde.persoPoint(role, role === 'barde' || role === 'sage' ? 'RightHand' : 'RightHand') || P(s.x, s.y, 1.2); b = arrivee; k = cl(s.t / REG.sort.vol, 0, 1); hautA = role === 'pisteur' ? V.T * 0.3 : role === 'alchimiste' ? V.T * 1.6 : V.T * 0.8; }
  var kk = role === 'pisteur' && !s.retour ? 1 - Math.pow(1 - k, 1.6) : k;
  var x = a[0] + (b[0] - a[0]) * kk, y = a[1] + (b[1] - a[1]) * kk - Math.sin(kk * Math.PI) * hautA;
  var k2 = Math.min(1, kk + 0.03), x2 = a[0] + (b[0] - a[0]) * k2, y2 = a[1] + (b[1] - a[1]) * k2 - Math.sin(k2 * Math.PI) * hautA;
  return {x: x, y: y, ang: Math.atan2(y2 - y, x2 - x), k: k};
}
var departs = {};
function mesAttaques(c, S) {
  S.tirs.forEach(function (s) {
    if (!s.retour && !departs[s.id || (s.id = Math.random())]) departs[s.id] = Monde.persoPoint(S.moi, 'RightHand');
    attaque(c, S, S.moi, s, trajet(S, s, S.moi, s.retour ? null : departs[s.id]), !!s.retour);
  });
}
var vuAmi = {};
function attaquesAmis(c, S) {   // pour l'image seulement : elles tapent au hasard (même horloge que leurs gestes dans monde.js)
  if (S.etat !== 'combat' || S.attente > 0) return;
  var i = 0, crA = S.cristal && S.T < S.cristal.casse ? S.cristal : null;
  if (S.cristal && !crA) return;   // (v9) Raban revient : on attend
  ['pisteur', 'alchimiste', 'barde', 'sage'].forEach(function (ro) {
    if (ro === S.moi) return;
    var a = S.amis[ro], per = 3.6 + i * 0.55, ph = (S.reel + i * 1.3) % per, cyc = Math.floor((S.reel + i * 1.3) / per); i++;
    if (!a || (S.seul && a.mort > 0)) return;
    if (crA && (crA.prisonnier === ro || S.T < crA.tenu)) return;   // (v9) le prisonnier ne tire pas ; les autres attendent que le cristal soit pris
    if (S.combat === 2 && S.seul && a.boss <= 0) return;
    var part = Math.floor(bruit(cyc * 3 + i * 17) * 6), dep = Monde.persoPoint(ro, 'RightHand') || P(a.x, a.y, 1.2);
    if (ph < 0.5) attaque(c, S, ro, {t: ph, part: part, x: a.x, y: a.y}, trajet(S, {t: ph, part: part, cristal: !!crA}, ro, dep), false);
    else if (vuAmi[ro] !== cyc && ph < 0.7) { vuAmi[ro] = cyc; var q = crA ? Monde.cristalEcran() : Monde.centrePartie(part); Eff.gerbe(q[0], q[1], 7, {rgb: ROLES[ro].rgb, vit: 90, vie: 0.35, r: 2.4}); }
  });
}

/* ---------- autour de mon héros : son anneau, la charge, le bouclier ---------- */
function monHeros(c, S) {
  var h = S.h, R = ROLES[S.moi], T = V.T, r = REG.heros.r, t = S.reel;
  if (h.intouchable > 0 && Math.floor(t * 10) % 2) return;
  var tor = piedsHeros(S), cx = tor[0], cy = tor[1];
  c.save(); c.globalCompositeOperation = 'lighter'; c.strokeStyle = 'rgba(' + R.rgb + ',.55)'; c.lineWidth = 2; ellSol(c, h.x, h.y, r * 1.7); c.stroke(); c.restore();
  if (h.lance) {
    var q = h.lance.t / h.lance.dur, soin = h.lance.quoi === 'soin', rgb = soin ? '110,240,140' : R.rgb;
    c.save(); c.globalCompositeOperation = 'lighter';
    c.strokeStyle = 'rgba(' + rgb + ',' + (0.35 + 0.5 * q) + ')'; c.lineWidth = 2.5; c.setLineDash([T * 0.18, T * 0.1]); c.lineDashOffset = -t * T * (soin ? 0.6 : 1.2); ellSol(c, h.x, h.y, r * 2.6, 48); c.stroke(); c.setLineDash([]);
    c.lineWidth = 1.6; ellSol(c, h.x, h.y, r * 1.9, 48); c.globalAlpha = 0.5 + 0.5 * q; c.stroke(); c.globalAlpha = 1;
    for (var i = 0; i < 6; i++) { var an = i / 6 * TAU + t * (soin ? 1.5 : 2.6), a1 = P(h.x + Math.cos(an) * r * 1.9, h.y + Math.sin(an) * r * 1.9, 0.02), a2 = P(h.x + Math.cos(an) * r * 2.6, h.y + Math.sin(an) * r * 2.6, 0.02);
      c.beginPath(); c.moveTo(a1[0], a1[1]); c.lineTo(a2[0], a2[1]); c.stroke(); }
    var main = Monde.persoPoint(S.moi, 'RightHand') || tor;
    Eff.halo(c, main[0], main[1], T * (0.25 + 0.5 * q), rgb, 0.5 + 0.5 * q, 0.6);
    c.restore();
    if (Math.random() < 0.9) {
      if (soin) Eff.ajouter({x: cx + (Math.random() - 0.5) * T, y: cy + T * 0.5, vx: (Math.random() - 0.5) * 10, vy: -40 - Math.random() * 40, max: 0.7, r: 3, rgb: rgb, sorte: Math.random() < 0.3 ? 'n' : 'g', note: '✚'});
      else { var a2b = Math.random() * TAU, d = T * (0.9 + Math.random() * 0.5); Eff.ajouter({x: main[0] + Math.cos(a2b) * d, y: main[1] + Math.sin(a2b) * d * 0.7, vx: -Math.cos(a2b) * d / 0.3, vy: -Math.sin(a2b) * d * 0.7 / 0.3, frein: 1, max: 0.3, r: 2.4, rgb: rgb, sorte: 't'}); }
    }
    // le cercle qui se remplit, au-dessus de sa tête
    var tete = Monde.persoPoint(S.moi, 'Head') || [cx, cy - T]; var q2 = q, col = soin ? '#5fe07a' : R.c, rc = T * 0.32;
    c.strokeStyle = 'rgba(0,0,0,.5)'; c.lineWidth = 6; rond(c, tete[0], tete[1] - T * 0.75, rc); c.stroke();
    c.strokeStyle = col; c.lineWidth = 4; c.beginPath(); c.arc(tete[0], tete[1] - T * 0.75, rc, -Math.PI / 2, -Math.PI / 2 + q2 * TAU); c.stroke();
  }
  // (R, 7 déc. 15 h 10) le bouclier : le dôme de runes bleu, en 3D, posé sur le héros (bouclier3d.js)
  if (h.coupe > 0) { c.save(); c.globalCompositeOperation = 'lighter'; Eff.halo(c, cx, cy, T * 0.8, '255,40,40', h.coupe * 1.6, 0.5); c.restore(); }
}

/* ---------- Raban : la partie visée (le réticule) et la partie faible qui bouge (sur la tablette qui doit la crier) ---------- */
function viseur(c, S) {
  if (!(S.combat === 2 ? S.boss > 0 : true)) return;
  var q = Monde.centrePartie(S.cible), t = S.reel, r = V.T * 0.42;
  c.save(); c.translate(q[0], q[1]); c.rotate(t * 1.6); c.strokeStyle = 'rgba(255,255,255,.85)'; c.lineWidth = 2;
  for (var i = 0; i < 4; i++) { c.beginPath(); c.arc(0, 0, r, i * Math.PI / 2 + 0.25, i * Math.PI / 2 + Math.PI / 2 - 0.25); c.stroke(); }
  c.restore();
  c.fillStyle = 'rgba(255,255,255,.9)'; rond(c, q[0], q[1], 2.5); c.fill();
}
function partieQuiBouge(c, S) {
  // (R, 7 déc. 19 h 46 : « plus clair que juste un petit éclair… toute la jambe différente du corps… des petites lueurs dorées ») :
  // c'est maintenant Raban lui-même qui le montre, en 3D (raban-or.js : le membre entier devient doré, des paillettes dorées autour).
  // Ici, il ne reste rien à dessiner.
}

/* ---------- à terre : le compte à rebours (15 s), au-dessus du héros couché ; le combat continue autour ---------- */
function aTerre(c, S) {
  var h = S.h, reste = Math.max(0, h.mort), k = reste / REG.mort.attente, T = V.T;
  var p = Monde.persoPoint(S.moi, 'Spine02') || P(h.x, h.y, 0.3), r = Math.max(24, T * 0.75);
  var x = cl(p[0], r + 8, V.W - r - 8), y = Math.max(r + 34, p[1] - T * 1.2 - r);
  c.save();
  c.fillStyle = 'rgba(12,8,16,.74)'; rond(c, x, y, r); c.fill();
  c.strokeStyle = 'rgba(255,255,255,.16)'; c.lineWidth = 5; rond(c, x, y, r - 4); c.stroke();
  c.strokeStyle = '#ffd23a'; c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); c.arc(x, y, r - 4, -Math.PI / 2, -Math.PI / 2 + k * TAU); c.stroke();
  c.fillStyle = '#fff'; c.font = '900 ' + Math.round(r * 0.95) + 'px Nunito,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(Math.ceil(reste)), x, y + 1);
  c.restore();
}

/* ---------- la bulle (une seule à la fois) ---------- */
// (7 déc.) l'endroit sûr montré par le vrai objet de la salle (sa découpe dans la peinture), plus parlant qu'un dessin
var ICONES = {};
['lanterne', 'statue', 'fontaine'].forEach(function (n) { var im = new Image(); im.src = n + '.png'; ICONES[n] = im; });
function iconeLieu3(c, x, y, s, i) {
  var n = REG.lieux[i].n, im = ICONES[n];
  if (!im || !im.complete || !im.naturalWidth) { iconeLieu(c, x, y, s, i); return; }
  var k = Math.min(s * 1.25 / im.naturalWidth, s * 1.25 / im.naturalHeight), w = im.naturalWidth * k, h = im.naturalHeight * k;
  c.drawImage(im, x - w / 2, y - h / 2, w, h);
}
function iconeQuart(c, x, y, s, q) { if (q < 3) iconeLieu3(c, x, y, s, q); else emoji(c, '🌳', x, y, s * 0.95); }   // (v9) l'arbre n'a pas de découpe
function bulle(c, S, ctx) {
  var bu = S.bulle; ctx.boites = [];
  if (!bu) return;
  var t = S.reel, x = bu.x, pop = cl((S.T - bu.debut) / 0.16, 0, 1), sc = 0.6 + 0.4 * pop;
  var cx, cy, larg, hautB, s, pad, mega = !!(x && x.quoi === 'mega'), fs = 16;
  if (bu.type === 'villageois') {
    var tv = Monde.persoPoint('villageois', 'Head'); if (!tv) return;
    s = Math.max(30, V.T * 1.0); pad = 7;
    larg = x.quoi === 'zone' ? s * 1.3 + pad * 2 : s * 2 + pad * 3; hautB = s * 1.3 + pad * 2;
    cx = tv[0]; cy = tv[1] - V.T * 0.35;
  } else if (x && x.quoi === 'corbeau') {   // (v9) le robot enfermé crie le quart (l'objet de la salle : la lanterne, la statue, la fontaine, l'arbre)
    var tc = Monde.persoPoint(bu.de, 'Head') || Monde.cristalEcran(); s = Math.max(30, V.T * 1.0); pad = 7;
    larg = x.val.length * s * 1.3 + pad * 2; hautB = s * 1.3 + pad * 2; cx = tc[0]; cy = tc[1] - V.T * 0.9;
    if (x.centre) { fs = Math.max(15, Math.round(V.T * 0.46)); c.font = '900 ' + fs + 'px Nunito,' + EMO; larg = c.measureText('Loin du centre !').width + 26; hautB = fs + 18; }   // (v20, R) au centre : « loin du centre ! »
  } else {
    var tete = Monde.persoPoint(bu.de, 'Head') || pointAmi(bu.de), txt = texteCri(bu), big = !!bu.sym; fs = Math.max(15, Math.round(V.T * 0.46));
    c.font = '900 ' + (big ? fs * 1.8 : fs) + 'px Nunito,' + EMO;
    larg = c.measureText(txt).width + 22 + (x && x.quoi === 'part' ? fs * 1.9 : 0); hautB = (big ? fs * 1.8 : fs) + 16;
    cx = tete[0]; cy = tete[1] - V.T * 0.3;
  }
  var bx = cl(cx - larg / 2, 6, V.W - larg - 6), by = Math.max(6, cy - hautB - 10);
  (ctx.evite || []).forEach(function (o) {
    var px = cl(o.x, bx, bx + larg), py = cl(o.y, by, by + hautB);
    if (Math.hypot(px - o.x, py - o.y) >= o.r + 4) return;
    if (o.x < V.W / 2) bx = Math.max(bx, o.x + o.r + 6); else bx = Math.min(bx, o.x - o.r - 6 - larg);
  });
  c.save(); c.translate(cx, by + hautB); c.scale(sc, sc); c.translate(-cx, -(by + hautB));
  var corb = !!(x && x.quoi === 'corbeau'), fond2 = mega || corb ? 'rgba(70,10,14,.94)' : 'rgba(250,246,235,.97)';
  c.fillStyle = fond2; rr(c, bx, by, larg, hautB, 11); c.fill();
  c.strokeStyle = mega || corb ? 'rgba(255,70,60,' + (0.6 + 0.4 * Math.sin(t * 18)) + ')' : bu.type === 'ami' ? ROLES[bu.de].c : '#11141d'; c.lineWidth = mega || bu.type === 'ami' ? 3 : 2; c.stroke();
  var qx = cl(cx, bx + 12, bx + larg - 12);
  c.beginPath(); c.moveTo(qx - 7, by + hautB - 1); c.lineTo(cx, by + hautB + 9); c.lineTo(qx + 7, by + hautB - 1); c.fillStyle = fond2; c.fill();
  var my = by + hautB / 2;
  if (corb) {
    if (x.centre) { c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '900 ' + fs + 'px Nunito,' + EMO; c.fillText('Loin du centre !', bx + larg / 2, my + 1); }
    else x.val.forEach(function (q, i) { iconeQuart(c, bx + pad + s * 0.65 + i * s * 1.3, my, s, q); });
    var reste2 = cl((x.tFin - S.T) / (x.tFin - x.tA), 0, 1); c.fillStyle = '#ff5a4a'; c.fillRect(bx + 9, by + hautB - 4.5, (larg - 18) * reste2, 2.5);
  } else if (bu.type === 'villageois') {
    var x1 = bx + pad + (x.quoi === 'zone' ? s * 0.65 : s / 2), x2 = bx + pad * 2 + s * 1.5;
    if (x.quoi === 'zone') iconeLieu3(c, x1, my, s, x.val);
    else { teteRonde(c, x1, my, s * 0.9, x.cible); emoji(c, '🛡️', x2, my, s * 0.8); }
    var reste = cl((x.tFin - S.T) / (x.tFin - x.tA), 0, 1);
    c.fillStyle = mega ? '#ff5a4a' : 'rgba(0,0,0,.35)'; c.fillRect(bx + 9, by + hautB - 4.5, (larg - 18) * reste, 2.5);
    ctx.boites.push({x: bx, y: by, w: larg, h: hautB, info: x});
  } else {
    c.fillStyle = mega ? '#fff' : '#111'; c.textAlign = 'center'; c.textBaseline = 'middle';
    var tx = x && x.quoi === 'part' ? bx + (larg - fs * 1.9) / 2 : bx + larg / 2;
    c.fillText(texteCri(bu), tx, my + 1);
    if (x && x.quoi === 'part') miniGrosbec(c, bx + larg - fs * 1.05, my, fs * 1.45, x.val);
  }
  c.restore();
}

/* ---------- le film d'Odette : le village accourt (en 3D, monde.js) ; ici, la lumière de la pierre et les potions ---------- */
function film(c, S, W, H) {
  var u = cl(1 - S.attente / REG.film, 0, 1), T = V.T;
  c.fillStyle = 'rgba(0,0,10,' + (0.35 - 0.3 * u) + ')'; c.fillRect(0, 0, W, H);
  if (u > 0.45) {
    var o = Monde.persoPoint('heros-' + S.moi, 'Head'), k = cl((u - 0.45) / 0.15, 0, 1), p = piedsHeros(S);
    c.save(); c.globalCompositeOperation = 'lighter'; Eff.halo(c, p[0], p[1], T * (1.5 + 3 * k), '255,210,120', 0.55 * k, 0.4); c.restore();
  }
}

/* ---------- (v13, R 8 déc. 10 h 23 : afficher les dégâts) chaque coup reçu : « −60 » qui monte au-dessus de mon héros, et un flash rouge sur
   les bords de l'écran (plus fort si le coup est gros) ; le corbeau, en plus, fait vibrer longtemps. (Pas de tremblement d'écran : R, 7 déc.) ---------- */
var DEG = [], FLASH = {k: 0, t: -9};
function degats(c, S, W, H) {
  var t = S.reel, p = piedsHeros(S), T = V.T;
  if (FLASH.k > 0) {
    var a = FLASH.k * Math.max(0, 1 - (t - FLASH.t) / 0.75);
    if (a > 0.01) { var g = c.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.22, W / 2, H / 2, Math.max(W, H) * 0.7);
      g.addColorStop(0, 'rgba(255,0,0,0)'); g.addColorStop(0.55, 'rgba(225,8,8,' + (0.25 * a).toFixed(3) + ')'); g.addColorStop(1, 'rgba(225,8,8,' + (0.8 * a).toFixed(3) + ')'); c.fillStyle = g; c.fillRect(0, 0, W, H); }
    else FLASH.k = 0;
  }
  DEG = DEG.filter(function (d) { return t - d.t < 1.25 && t >= d.t - 0.01; });
  DEG.forEach(function (d, i) {
    var u = t - d.t, al = 1 - Math.max(0, (u - 0.8) / 0.45), pop = u < 0.12 ? 1.45 - 0.45 * u / 0.12 : 1, gros = d.n >= 40;
    var x = p[0] + (i % 2 ? 1 : -1) * T * 0.25 * (i > 0 ? 1 : 0), y = p[1] - T * 0.75 - u * Math.max(22, H * 0.05);
    var fs = Math.round(Math.max(gros ? 26 : 19, H * (gros ? 0.075 : 0.05)) * pop), txt = '−' + d.n;
    c.save(); c.globalAlpha = Math.max(0, al); c.font = '900 ' + fs + 'px system-ui, -apple-system, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.lineJoin = 'round'; c.lineWidth = Math.max(4, fs * 0.16); c.strokeStyle = 'rgba(35,0,0,.92)'; c.strokeText(txt, x, y);
    c.fillStyle = gros ? '#ff3b30' : '#ff8a7a'; c.fillText(txt, x, y); c.restore();
  });
}

/* ---------- les nouveautés de la partie : les étincelles qui vont avec ---------- */
function nouveautes(S) {
  var T = V.T;
  S.evts.forEach(function (e) {
    if (e._d) return; e._d = 1;
    var R = ROLES[S.moi], hp = piedsHeros(S);
    if (e.type === 'touche' && e.cristal) {   // (v9) un coup sur le cristal : des éclats roses, une petite onde
      var qc = Monde.cristalEcran();
      Eff.gerbe(qc[0], qc[1], 22, {rgb: R.rgb, vit: 260, vie: 0.45, r: 3, sorte: 't', blanc: 0.8});
      Eff.gerbe(qc[0], qc[1], 12, {rgb: '255,190,210', vit: 200, vie: 0.7, r: 4, sorte: 'e', g: 300});
      Eff.onde(qc[0], qc[1], T * 0.3, T * 1.6, 0.4, '255,200,215', 3);
    } else if (e.type === 'cristal') {   // (v10) l'enlèvement : la vidéo du cristal qui jaillit (monde.js) ; ici, la vibration seulement
      if (e.moi) vibrer(300);
    } else if (e.type === 'cristalCasse') {   // (v10) l'éclat : la vidéo (monde.js)
      if (e.moi) vibrer(120);
    } else if (e.type === 'corbeau') {   // (v10) la frappe : la vidéo du piqué sur le quart (monde.js) ; ici, la vibration ; (v13) touché : le « −60 » et le flash (événement « aie »), des éclats rouges sur moi
      if (e.touche) { vibrer(1000); Eff.gerbe(hp[0], hp[1], 34, {rgb: '255,50,40', vit: 300, vie: 0.6, r: 3.5, sorte: 't'}); Eff.onde(hp[0], hp[1], 4, T * 1.8, 0.45, '255,90,70', 4, K); } else vibrer(15);
    } else if (e.type === 'aie') {   // (v13) tout coup reçu : le chiffre et le flash rouge
      DEG.push({n: Math.round(e.n), t: S.reel}); FLASH.k = Math.min(1, 0.4 + e.n / 110); FLASH.t = S.reel;
    } else if (e.type === 'touche') {
      var q = Monde.centrePartie(e.part);
      Eff.gerbe(q[0], q[1], 26, {rgb: R.rgb, vit: 320, vie: 0.5, r: 3, sorte: 't', blanc: 0.8});
      Eff.gerbe(q[0], q[1], 14, {rgb: '255,90,60', vit: 220, vie: 0.8, r: 4, sorte: 'e', g: 300});
      Eff.gerbe(q[0], q[1], 10, {rgb: '255,230,200', vit: 120, vie: 0.5, r: 6});
      Eff.onde(q[0], q[1], T * 0.3, T * 1.9, 0.45, '255,240,220', 4); Eff.onde(q[0], q[1], T * 0.2, T * 1.2, 0.35, R.rgb, 3);
      Eff.secouer(7);
    } else if (e.type === 'rebond') {
      var q2 = Monde.centrePartie(e.part);
      Eff.hexa(q2[0], q2[1], T * 0.9, 0.45);
      Eff.gerbe(q2[0], q2[1], 12, {rgb: '255,214,110', vit: 200, vie: 0.4, r: 2.5, sorte: 't'});
    } else if (e.type === 'retour') {
      Eff.gerbe(hp[0], hp[1], 22, {rgb: '255,80,60', vit: 240, vie: 0.5, r: 3, sorte: 't'}); Eff.onde(hp[0], hp[1], 4, T * 1.4, 0.4, '255,120,90', 4, K); Eff.secouer(5);
    } else if (e.type === 'part') {
      var mn = Monde.persoPoint(S.moi, 'RightHand') || hp;
      Eff.gerbe(mn[0], mn[1], 12, {rgb: R.rgb, vit: 160, vie: 0.35, r: 2.5, sorte: 't'}); Eff.onde(mn[0], mn[1], 4, T * 0.9, 0.3, R.rgb, 3);
    } else if (e.type === 'zone') {
      // (R, 7 déc. 15 h 10) touché : une longue vibration (1 s) et l'écran qui tremble fort ; évité : une toute petite vibration
      // (R, 7 déc. 19 h 46 : « arrête de faire trembler l'écran quand ça explose, les gros sorts — sauf peut-être la boule ») : le téléphone vibre, l'écran ne tremble plus
      if (!e.ok) vibrer(1000); else vibrer(15);
      var l = REG.lieux[e.lieu];
      for (var i = 0; i < 70; i++) { var gx = 6 + Math.random() * 15, gy = 2 + Math.random() * 14; if (!P3.dansSol(gx, gy) || Math.hypot(gx - l.x, gy - l.y) < (l.sur || REG.surR)) continue;
        var gp = P(gx, gy, 0); Eff.ajouter({x: gp[0], y: gp[1], vx: (Math.random() - 0.5) * 40, vy: -120 - Math.random() * 160, g: 220, max: 0.9, r: 3, rgb: Math.random() < 0.5 ? '255,60,50' : '255,170,160'}); }
    } else if (e.type === 'mega' && (e.moi || e.vuIci)) {
      var moi = e.moi, cib = moi ? hp : pointAmi(e.cible);
      if (moi && e.ok) { Eff.gerbe(cib[0], cib[1] - T * 0.3, 40, {rgb: '160,235,255', vit: 300, vie: 0.6, r: 3, sorte: 't'}); }   // (le bouclier éclate en éclats bleus : bouclier3d.js)
      else Eff.gerbe(cib[0], cib[1], 40, {rgb: '255,60,40', vit: 340, vie: 0.7, r: 4, sorte: 't'});
      if (moi) { if (e.ok) { Eff.secouer(9); vibrer(15); } else { Eff.secouer(20); vibrer(1000); } } else Eff.secouer(5);
    } else if (e.type === 'saut') { var pd = P(S.h.x, S.h.y, 0); Eff.onde(pd[0], pd[1], 2, T * 0.9, 0.35, '200,200,220', 2, K); Eff.gerbe(pd[0], pd[1], 8, {rgb: '180,180,200', vit: 60, vie: 0.4, r: 4, sorte: 'f'}); }
    else if (e.type === 'soigne') { Eff.gerbe(hp[0], hp[1], 24, {rgb: '110,240,140', vit: 80, vie: 0.8, r: 3, monte: 80}); Eff.onde(hp[0], hp[1], 4, T * 1.3, 0.5, '110,240,140', 3, K); }
    else if (e.type === 'bouclier') Eff.onde(hp[0], hp[1], T * 0.3, T * 1.4, 0.4, '255,215,140', 4);
    else if (e.type === 'mort') { Eff.gerbe(hp[0], hp[1], 30, {rgb: '255,100,80', vit: 200, vie: 0.7, r: 3, sorte: 't'}); Eff.secouer(9); }
    else if (e.type === 'relais' && e.quart !== undefined) { var cr3 = Monde.quartEcran(e.quart); Eff.onde(cr3[0], cr3[1], T * 0.3, T * 3, 0.5, '255,214,90', 4, K); }   // (v9) mode seul : j'ai crié ce quart
    else if (e.type === 'relais') Eff.onde(hp[0], hp[1] - T * 0.4, T * 0.3, T * 2.2, 0.5, '255,214,90', 3);
    else if (e.type === 'symbole') { Eff.gerbe(V.W / 2, 60, 40, {rgb: '255,214,90', vit: 260, vie: 0.9, r: 3, sorte: 't'}); }
    else if (e.type === 'victoire') { var cc = Monde.centrePartie(1); Eff.gerbe(cc[0], cc[1], 120, {rgb: '255,220,160', vit: 420, vie: 1.4, r: 4, sorte: 't'}); Eff.onde(cc[0], cc[1], 10, V.W * 0.8, 1.4, '255,230,200', 8); Eff.secouer(16); }
    else if (e.type === 'tempete') vibrer(1600);
  });
  Monde.signaux().forEach(function (q) { if (q.q === 'poing') vibrer(20); });   // (R, 19 h 46 : plus de tremblement d'écran sur les grosses zones)
  S.eclairs.forEach(function (e) {
    if (e._d || e.t > S.reel) return; e._d = 1;
    var cible;
    if (e.vers === 'moi') { if (!P3.vivant(S)) return; cible = piedsHeros(S); } else { if (!S.amis[e.vers]) return; cible = pointAmi(e.vers); }
    Eff.gerbe(cible[0], cible[1], 10, {rgb: '255,220,220', vit: 180, vie: 0.3, r: 2, sorte: 't'});
  });
  // (R, 8 déc. 19 h 52) sa « réelle puissance » : l'énergie monte dans sa main tendue (des ondes de plus en plus grandes) ; puis la tempête
  // d'éclairs : l'écran rougit par vagues (pas de tremblement : R, 7 déc.), le téléphone vibre (événement 'tempete')
  if (S.combat === 1 && S.T >= REG.combat1.tenir && S.etat === 'combat') {
    var C1 = REG.combat1, uP = S.T - C1.tenir, pn = Monde.rabanMain(-1);
    if (uP < C1.puissance) { var ph = uP * 2.2; if (ph % 1 < 0.07) Eff.onde(pn[0], pn[1], 4, V.T * (2 + 2.5 * uP / C1.puissance), 0.5, '255,90,60', 4, K); }
    else if (uP < C1.puissance + C1.tempete && P3.vivant(S)) { var pt = (uP - C1.puissance) * 4; if (pt % 1 < 0.1) { FLASH.k = 0.9; FLASH.t = S.reel; } }
  }
}

/* ---------- tout ---------- */
var dernierReel = null, chargeTxt = 0;
function tout(c, S, vue, W, H, joy, ctx) {
  SG.S = S;
  var dt = dernierReel === null ? 0 : cl(S.reel - dernierReel, 0, 0.1); dernierReel = S.reel;
  var sec = Eff.decalage();
  c.clearRect(0, 0, W, H);
  Monde.rendre(S, Math.max(dt, 1 / 120), sec);
  V.W = W; V.H = H; V.T = Math.max(14, Monde.ppm(S.h.x, S.h.y) * 0.6);   // (7 déc.) les héros sont deux fois plus petits : tout ce qui les entoure aussi
  Eff.maj(dt);
  if (!Monde.pret.tout) {   // le chargement des modèles
    chargeTxt += dt; c.fillStyle = 'rgba(0,0,0,.45)'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#ffd23a'; c.font = '900 22px Nunito,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(Monde.pret.erreur ? '⚠ ' + Monde.pret.erreur : '⏳', W / 2, H / 2);
    return;
  }
  c.save(); c.translate(sec[0], sec[1]);
  if (S.etat === 'film' || S.etat === 'go') { film(c, S, W, H); Eff.dessiner(c); c.restore(); return; }
  ctx.boites = [];
  var mort = !P3.vivant(S);   // (R, 7 déc. 14 h 14) à terre : on continue de tout voir (les attaques de Raban, les robots), avec le compte à rebours
  nouveautes(S);
  var crT = S.combat === 2 ? P3.cristalA(S.su, S.T) : null, prison = P3.enPrison(S);
  if (!mort && !prison) { partieQuiBouge(c, S); if (!crT) viseur(c, S); monHeros(c, S); }
  eclairs(c, S);
  attaquesAmis(c, S);
  mesAttaques(c, S);
  Eff.dessiner(c);   // (v10) plus de corbeau dessiné (R) : le piqué est une vidéo (monde.js)
  if (!mort) bulle(c, S, ctx); else if (S.combat !== 2 && !S.vus.tempete) aTerre(c, S);   // (8 déc.) après la tempête d'éclairs, pas de compte à rebours : on ne se relève pas, c'est le film   // (v15) au deuxième combat : plus de compte à rebours, les trois cœurs (ecrans.js)
  // (v12) la vue à travers le cristal est dessinée en 3D (monde.js : passerCristal) ; facettes() ne sert plus
  degats(c, S, W, H);   // (v13) les dégâts reçus : le chiffre, le flash rouge
  haut(c, S, W, H);
  c.restore();
  if (joy && joy.id === null && !mort && !prison && joy.rx) {
    c.strokeStyle = 'rgba(255,255,255,.14)'; c.lineWidth = 2; rond(c, joy.rx, joy.ry, joy.R); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.1)'; rond(c, joy.rx, joy.ry, joy.R * 0.42); c.fill();
  }
  if (joy && joy.id !== null && !mort && !prison) {
    c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 3; rond(c, joy.bx, joy.by, joy.R); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.35)'; rond(c, joy.bx + joy.vx * joy.R, joy.by + joy.vy * joy.R, joy.R * 0.42); c.fill();
  }
  if (S.attente > 0 && S.etat === 'combat') { c.fillStyle = 'rgba(0,0,0,' + (0.35 * S.attente / REG.lancement) + ')'; c.fillRect(0, 0, W, H); }
}
function nouvellePartie() { vuAmi = {}; dernierReel = null; departs = {}; dernierCorbeau = {}; FACETTES = null; Eff.vider(); }
G.Dessin = {tout: tout, ROLES: ROLES, VILLAGEOIS: VILLAGEOIS, K: K, DESSUS: DESSUS, versSalle: function (sx, sy) { return Monde.versSol(sx, sy); },
  X: function () { return 0; }, Y: function () { return 0; }, partieSous: function (x, y) { return Monde.partieSous(x, y); },
  centrePartie: function (i) { return Monde.centrePartie(i); }, V: V, nouvellePartie: nouvellePartie};
})(typeof window !== 'undefined' ? window : globalThis);
