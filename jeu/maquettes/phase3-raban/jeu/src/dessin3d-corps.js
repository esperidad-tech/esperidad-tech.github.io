
/* ---------- les éclairs de Raban : de sa main jusqu'au héros ---------- */
function eclairs(c, S) {
  c.save(); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round'; c.lineJoin = 'round';
  S.eclairs.forEach(function (e) {
    if (S.reel < e.t) return;
    var main = Monde.rabanMain(e.main), cible;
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

/* ---------- les attaques des héros ---------- */
function trajet(S, s, role, depart) {
  var arrivee = Monde.centrePartie(s.part), k, a, b, hautA;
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
  var i = 0;
  ['pisteur', 'alchimiste', 'barde', 'sage'].forEach(function (ro) {
    if (ro === S.moi) return;
    var a = S.amis[ro], per = 3.6 + i * 0.55, ph = (S.reel + i * 1.3) % per, cyc = Math.floor((S.reel + i * 1.3) / per); i++;
    if (!a || (S.seul && a.mort > 0)) return;
    if (S.combat === 2 && S.seul && a.boss <= 0) return;
    var part = Math.floor(bruit(cyc * 3 + i * 17) * 6), dep = Monde.persoPoint(ro, 'RightHand') || P(a.x, a.y, 1.2);
    if (ph < 0.5) attaque(c, S, ro, {t: ph, part: part, x: a.x, y: a.y}, trajet(S, {t: ph, part: part}, ro, dep), false);
    else if (vuAmi[ro] !== cyc && ph < 0.7) { vuAmi[ro] = cyc; var q = Monde.centrePartie(part); Eff.gerbe(q[0], q[1], 7, {rgb: ROLES[ro].rgb, vit: 90, vie: 0.35, r: 2.4}); }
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
  if (h.bouclierFin > S.T) {   // la pierre de protection : une bulle d'hexagones qui tourne
    var bq = (h.bouclierFin - S.T) / REG.bouclier.dure, Rb = T * 1.0;
    c.save(); c.globalCompositeOperation = 'lighter';
    c.fillStyle = 'rgba(255,200,90,' + (0.12 + 0.07 * Math.sin(t * 9)) + ')'; c.beginPath(); c.ellipse(cx, cy, Rb, Rb * 1.15, 0, 0, TAU); c.fill();
    c.save(); c.beginPath(); c.ellipse(cx, cy, Rb, Rb * 1.15, 0, 0, TAU); c.clip(); c.translate(cx, cy); c.rotate(t * 0.6); c.globalAlpha = 0.45 + 0.4 * bq; var sb = spriteBouclier(); c.drawImage(sb, -Rb * 1.25, -Rb * 1.25, Rb * 2.5, Rb * 2.5); c.restore();
    c.strokeStyle = 'rgba(255,225,150,' + (0.6 + 0.4 * bq) + ')'; c.lineWidth = 3; c.beginPath(); c.ellipse(cx, cy, Rb, Rb * 1.15, 0, 0, TAU); c.stroke();
    Eff.halo(c, cx, cy, Rb * 1.6, '255,210,120', 0.35, 0.2);
    c.restore();
  }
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
  var p = P3.partMontree(S); if (p === null || p === undefined || p < 0) return;
  var q = Monde.centrePartie(p), t = S.reel, T = V.T;
  c.save(); c.globalCompositeOperation = 'lighter';
  var pul = 0.6 + 0.4 * Math.sin(t * 14);
  Eff.halo(c, q[0], q[1], T * (0.7 + 0.25 * pul), '255,235,170', 0.9 * pul, 0.5);
  Eff.halo(c, q[0], q[1], T * 0.35, '255,255,255', 0.9, 0.8);
  for (var i = 0; i < 5; i++) {   // des fêlures de lumière
    var a = i / 5 * TAU + bruit(Math.floor(t * 8) + i) * 1.2, L = T * (0.3 + 0.35 * bruit(i * 7 + Math.floor(t * 6)));
    zigzag(c, q[0], q[1], q[0] + Math.cos(a) * L, q[1] + Math.sin(a) * L, 4, T * 0.12, Math.floor(t * 10) + i * 13);
    c.strokeStyle = 'rgba(255,240,200,' + (0.5 + 0.5 * pul) + ')'; c.lineWidth = 2; c.stroke();
  }
  c.restore();
  if (Math.random() < 0.6) Eff.ajouter({x: q[0], y: q[1], vx: (Math.random() - 0.5) * 160, vy: -60 - Math.random() * 120, g: 260, max: 0.5, r: 2.2, rgb: '255,220,150', sorte: 't'});
}

/* ---------- la méga attaque : le rayon (chez le visé, et chez celui qui a prévenu) et l'éclat filmé ---------- */
var impacts = [];
function megaRayons(c, S) {
  if (S.combat !== 2 || S.etat !== 'combat') return;
  S.su.megas.forEach(function (mg) {
    var d = S.T - mg.tI; if (d < -0.5 || d > 0.6) return;
    var moi = mg.cible === S.moi, vu = moi || (mg.donneur === S.moi && P3.vivant(S)); if (!vu) return;
    var cible = moi ? piedsHeros(S) : pointAmi(mg.cible), main = Monde.rabanMain(1), f = d < 0 ? (d + 0.5) / 0.5 : 1 - d / 0.6;
    c.save(); c.globalCompositeOperation = 'lighter'; c.lineCap = 'round';
    [[V.T * 0.9, 'rgba(255,30,30,' + 0.3 * f + ')'], [V.T * 0.4, 'rgba(255,90,70,' + 0.7 * f + ')'], [V.T * 0.12, 'rgba(255,245,235,' + f + ')']].forEach(function (L) {
      c.strokeStyle = L[1]; c.lineWidth = L[0] * (d < 0 ? 0.35 : 1); c.beginPath(); c.moveTo(main[0], main[1]); c.lineTo(cible[0], cible[1]); c.stroke(); });
    c.restore();
  });
}
function dessinerImpacts(c, S) {
  var v = Monde.VID.impact;
  impacts = impacts.filter(function (im) {
    var age = S.reel - im.t; if (age > 3.6) return false;
    if (v.readyState >= 2) {
      var tz = 0.9 + age; if (Math.abs(v.currentTime - tz) > 0.25) { try { v.currentTime = tz; } catch (e) {} }
      if (v.paused) v.play().catch(function () {});
      var q = im.ou(), L = V.T * 5.5;
      c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = Math.min(1, 3.6 - age); c.drawImage(v, q[0] - L / 2, q[1] - L * 0.62, L, L); c.restore();
    }
    return true;
  });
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
  var fond2 = mega ? 'rgba(70,10,14,.94)' : 'rgba(250,246,235,.97)';
  c.fillStyle = fond2; rr(c, bx, by, larg, hautB, 11); c.fill();
  c.strokeStyle = mega ? 'rgba(255,70,60,' + (0.6 + 0.4 * Math.sin(t * 18)) + ')' : bu.type === 'ami' ? ROLES[bu.de].c : '#11141d'; c.lineWidth = mega || bu.type === 'ami' ? 3 : 2; c.stroke();
  var qx = cl(cx, bx + 12, bx + larg - 12);
  c.beginPath(); c.moveTo(qx - 7, by + hautB - 1); c.lineTo(cx, by + hautB + 9); c.lineTo(qx + 7, by + hautB - 1); c.fillStyle = fond2; c.fill();
  var my = by + hautB / 2;
  if (bu.type === 'villageois') {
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

/* ---------- les nouveautés de la partie : les étincelles qui vont avec ---------- */
function nouveautes(S) {
  var T = V.T;
  S.evts.forEach(function (e) {
    if (e._d) return; e._d = 1;
    var R = ROLES[S.moi], hp = piedsHeros(S);
    if (e.type === 'touche') {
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
      Eff.secouer(14); var bq = P(B.x, B.y, 0); Eff.onde(bq[0], bq[1], T, T * 14, 0.8, '255,120,80', 6, K);
      var l = REG.lieux[e.lieu];
      for (var i = 0; i < 90; i++) { var gx = 6 + Math.random() * 15, gy = 2 + Math.random() * 14; if (!P3.dansSol(gx, gy) || Math.hypot(gx - l.x, gy - l.y) < (l.sur || REG.surR)) continue;
        var gp = P(gx, gy, 0); Eff.ajouter({x: gp[0], y: gp[1], vx: (Math.random() - 0.5) * 40, vy: -120 - Math.random() * 160, g: 220, max: 0.9, r: 3, rgb: Math.random() < 0.5 ? '255,120,60' : '255,220,150'}); }
      var lp = P(l.x, l.y, 0); Eff.gerbe(lp[0], lp[1], 20, {rgb: '255,220,120', vit: 90, vie: 0.8, r: 3, monte: 60});
    } else if (e.type === 'mega' && (e.moi || e.vuIci)) {
      var moi = e.moi, cib = moi ? hp : pointAmi(e.cible);
      if (moi && e.ok) { Eff.gerbe(cib[0], cib[1] - T * 0.3, 40, {rgb: '255,215,140', vit: 300, vie: 0.6, r: 3, sorte: 't'}); Eff.onde(cib[0], cib[1] - T * 0.3, T * 0.5, T * 2.2, 0.5, '255,220,150', 5); }
      else { Eff.gerbe(cib[0], cib[1], 50, {rgb: '255,60,40', vit: 340, vie: 0.7, r: 4, sorte: 't'}); Eff.onde(cib[0], cib[1], 4, T * 2.6, 0.6, '255,80,60', 6, K); }
      impacts.push({t: S.reel, ou: moi ? function () { return piedsHeros(S); } : function () { return pointAmi(e.cible); }});
      Eff.secouer(e.moi ? 11 : 5);
    } else if (e.type === 'saut') { var pd = P(S.h.x, S.h.y, 0); Eff.onde(pd[0], pd[1], 2, T * 0.9, 0.35, '200,200,220', 2, K); Eff.gerbe(pd[0], pd[1], 8, {rgb: '180,180,200', vit: 60, vie: 0.4, r: 4, sorte: 'f'}); }
    else if (e.type === 'soigne') { Eff.gerbe(hp[0], hp[1], 24, {rgb: '110,240,140', vit: 80, vie: 0.8, r: 3, monte: 80}); Eff.onde(hp[0], hp[1], 4, T * 1.3, 0.5, '110,240,140', 3, K); }
    else if (e.type === 'bouclier') Eff.onde(hp[0], hp[1], T * 0.3, T * 1.4, 0.4, '255,215,140', 4);
    else if (e.type === 'mort') { Eff.gerbe(hp[0], hp[1], 30, {rgb: '255,100,80', vit: 200, vie: 0.7, r: 3, sorte: 't'}); Eff.secouer(9); }
    else if (e.type === 'relais') Eff.onde(hp[0], hp[1] - T * 0.4, T * 0.3, T * 2.2, 0.5, '255,214,90', 3);
    else if (e.type === 'symbole') { Eff.gerbe(V.W / 2, 60, 40, {rgb: '255,214,90', vit: 260, vie: 0.9, r: 3, sorte: 't'}); }
    else if (e.type === 'victoire') { var cc = Monde.centrePartie(1); Eff.gerbe(cc[0], cc[1], 120, {rgb: '255,220,160', vit: 420, vie: 1.4, r: 4, sorte: 't'}); Eff.onde(cc[0], cc[1], 10, V.W * 0.8, 1.4, '255,230,200', 8); Eff.secouer(16); }
    else if (e.type === 'tambour') Eff.secouer(8);
  });
  S.eclairs.forEach(function (e) {
    if (e._d || e.t > S.reel) return; e._d = 1;
    var cible;
    if (e.vers === 'moi') { if (!P3.vivant(S)) return; cible = piedsHeros(S); } else { if (!S.amis[e.vers]) return; cible = pointAmi(e.vers); }
    Eff.gerbe(cible[0], cible[1], 10, {rgb: '255,220,220', vit: 180, vie: 0.3, r: 2, sorte: 't'});
  });
  if (S.combat === 1 && S.T >= REG.combat1.tenir && S.etat === 'combat') { var ph = (S.T - REG.combat1.tenir) * 3.2; if (ph % 1 < 0.08) { Eff.secouer(6); var pn = Monde.rabanMain(Math.floor(ph) % 2 ? 1 : -1); Eff.onde(pn[0], pn[1], 4, V.T * 3, 0.4, '255,90,60', 4, K); } }
}

/* ---------- tout ---------- */
var dernierReel = null, chargeTxt = 0;
function tout(c, S, vue, W, H, joy, ctx) {
  SG.S = S;
  var dt = dernierReel === null ? 0 : cl(S.reel - dernierReel, 0, 0.1); dernierReel = S.reel;
  var sec = Eff.decalage();
  c.clearRect(0, 0, W, H);
  Monde.rendre(S, Math.max(dt, 1 / 120), sec);
  V.W = W; V.H = H; V.T = Math.max(22, Monde.ppm(S.h.x, S.h.y));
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
  var mort = !P3.vivant(S);
  if (!mort) {
    nouveautes(S);
    partieQuiBouge(c, S);
    viseur(c, S);
    monHeros(c, S);
    eclairs(c, S);
    megaRayons(c, S);
    attaquesAmis(c, S);
    mesAttaques(c, S);
    dessinerImpacts(c, S);
    Eff.dessiner(c);
    bulle(c, S, ctx);
    haut(c, S, W, H);
  } else nouveautes(S);
  c.restore();
  if (joy && joy.id === null && !mort && joy.rx) {
    c.strokeStyle = 'rgba(255,255,255,.14)'; c.lineWidth = 2; rond(c, joy.rx, joy.ry, joy.R); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.1)'; rond(c, joy.rx, joy.ry, joy.R * 0.42); c.fill();
  }
  if (joy && joy.id !== null && !mort) {
    c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 3; rond(c, joy.bx, joy.by, joy.R); c.stroke();
    c.fillStyle = 'rgba(255,255,255,.35)'; rond(c, joy.bx + joy.vx * joy.R, joy.by + joy.vy * joy.R, joy.R * 0.42); c.fill();
  }
  if (S.attente > 0 && S.etat === 'combat') { c.fillStyle = 'rgba(0,0,0,' + (0.35 * S.attente / REG.lancement) + ')'; c.fillRect(0, 0, W, H); }
}
function nouvellePartie() { vuAmi = {}; dernierReel = null; departs = {}; impacts = []; Eff.vider(); }
G.Dessin = {tout: tout, ROLES: ROLES, VILLAGEOIS: VILLAGEOIS, K: K, DESSUS: DESSUS, versSalle: function (sx, sy) { return Monde.versSol(sx, sy); },
  X: function () { return 0; }, Y: function () { return 0; }, partieSous: function (x, y) { return Monde.partieSous(x, y); },
  centrePartie: function (i) { return Monde.centrePartie(i); }, V: V, nouvellePartie: nouvellePartie};
})(typeof window !== 'undefined' ? window : globalThis);
