# Version 30 [Romain, 5 déc., 23 h 33 : « refais le combat du sage avec, comme pour tous les autres, la même salle […] les mêmes modèles
# que la discussion qui fait en ce moment le combat de l'alchimiste. Et il faut l'adapter au sage. »]
# Fabrique logic30.js à partir de logic28.js. LA FAÇON DE JOUER NE CHANGE PAS (runes, pages, builds, 10 minutes). Une seule règle bouge,
# à cause des nouveaux modèles : les golems filmés n'existent que DE FACE (ils marchent vers nous). Ils ne peuvent donc plus arriver par
# le bas de l'écran (ils marcheraient à reculons). Dans le temple, ils sortent de PORTAILS :
#   - côté 0 (« le fond ») : deux portails au fond du parvis, à gauche et à droite de Grosbec (les deux portes de bronze d'avant) ;
#   - côté 2 (avant : « le bas ») : au fond, devant Grosbec — depuis la version 31, DEUX portails, à sa gauche et à sa droite (un seul,
#     au milieu, le cachait : il est maintenant plus petit, juste au-dessus de la salle) ;
#   - côtés 1 et 3 (la droite, la gauche) : deux portails de chaque côté, un vers le fond, un vers nous (avant : tout le long du bord).
# Le nombre de golems, leurs vies, les vagues, les pages : rien d'autre ne change.
import os
ici = os.path.dirname(os.path.abspath(__file__)); base = os.path.dirname(ici)
s = open(os.path.join(base, 'logic28.js'), encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)

rep("// Le Sage contre Grosbec — maquette 19 :", "// Le Sage contre Grosbec — maquettes 30 à 34 (le temple : les golems sortent de portails, au fond et sur les côtés ; plus par le bas ; version 34 : le V n'est plus pris pour un triangle) ; avant, maquette 19 :")
# les portails
rep("""  function spawn(s, type, side, twin) {
    const T = TYPES[type], sd = side ?? Math.floor(rng(s) * 4), p = twin ?? rng(s) * 820 + 40, m = -30;
    const xy = [[porte(p), 30], [W - m, p], [p, H - m], [m, p]][sd], hp = T.hp + bonusHp(s, type);""",
"""  // version 30 (le temple) : les portails. fond : les deux du fond (x) ; milieu : les deux de devant Grosbec, à sa gauche et à sa droite (x) ; cote : les deux de chaque
  // côté (y) ; large : jusqu'où un golem sort à côté du milieu de son portail
  const PORTAILS = { fond: [150, 750], milieu: [315, 585], cote: [230, 640], large: 70, y: 30 };
  const coteY = p => { const i = p < 450 ? 0 : 1, v = Math.max(0, Math.min(1, (p - (i ? 450 : 40)) / 410)); return PORTAILS.cote[i] - PORTAILS.large + v * 2 * PORTAILS.large; };
  function spawn(s, type, side, twin) {
    const T = TYPES[type], sd = side ?? Math.floor(rng(s) * 4), p = twin ?? rng(s) * 820 + 40, m = -30;
    const xy = [[porte(p), PORTAILS.y], [W - m, coteY(p)], [PORTAILS.milieu[p < 450 ? 0 : 1] - 30 + (Math.max(0, Math.min(1, (p - 40) / 820)) * 2 % 1) * 60, PORTAILS.y], [m, coteY(p)]][sd], hp = T.hp + bonusHp(s, type);""")
rep("const NOMS = ['par le haut', 'par la droite', 'par le bas', 'par la gauche'];", "const NOMS = ['par le fond', 'par la droite', 'devant Grosbec', 'par la gauche'];")
rep("k === 4 ? `Grosses vagues de tous les côtés : ${n} golems chacune !`", "k === 4 ? `Tous les portails s’ouvrent : ${n} golems chacun !`")
rep("return { W, H, CFG, TYPES, GROS, SYMS, CODES, ORDER, POSTE, HEART, PORTES, CARDS,", "return { W, H, CFG, TYPES, GROS, SYMS, CODES, ORDER, POSTE, HEART, PORTES, PORTAILS, CARDS,")
# les mots : le frondeur est devenu le mortier (les golems filmés) ; le parvis du temple n'a pas de murs
s = s.replace('frondeurs', 'mortiers').replace('frondeur', 'mortier')
rep("say(s, 'Le triangle d’or ! Tous contre les murs !', 2.5);", "say(s, 'Le triangle d’or ! Tous au bord du parvis !', 2.5);")
# ---------- VERSION 34 (8 décembre) : LE V N'EST PLUS PRIS POUR UN TRIANGLE ----------
# Romain (8 déc., 17 h 26) : « À chaque fois que j'essaie de faire un V, il me dit que je fais un triangle. C'est un peu chiant. »
# La cause : un V étroit a ses deux bouts proches l'un de l'autre ; la lecture des formes dorées (version 28) le « refermait » d'un
# trait imaginaire entre ses deux bouts, et ça fait bien un triangle (ou une lune, si ses branches sont un peu courbes). Mesuré sur des V
# imités à la main : à 24° d'ouverture, 44 % lus « triangle » et 25 % « lune ou étoile » ; à 30°, 22 % ; encore 2 à 6 % entre 36° et 75°.
# Et comme le triangle d'or ne sert qu'une fois, tous les V suivants donnaient « Le triangle d'or : déjà utilisée ».
# Deux corrections :
#   1. LE V EST LU D'ABORD, À SA FORME (veDroit) : deux branches à peu près droites qui se rejoignent en une pointe, 95° au plus.
#      Du même coup, un petit V à la pointe arrondie n'est plus pris pour un mur.
#   2. UNE FORME DORÉE EST FERMÉE POUR DE BON : le doigt revient à son départ (l'écart d'un cinquième de la forme au plus) ; elle n'est pas
#      toute plate ; et un triangle a au moins DEUX coins tracés par le doigt (un V n'en a qu'un : sa pointe).
rep("""  function recognize(pts) {
    if (pts.length < 3) return { kind: null };""",
"""  // version 34 : le V lu à sa forme — deux branches à peu près droites (l'écart à la ligne droite : 13 % de la branche au plus) qui se
  // rejoignent en une pointe, ouvertes de vMax degrés au plus. null si ce n'en est pas un (la suite de recognize décide).
  function veDroit(pts, a0, b0, chord, len) {
    const n = pts.length, colles = chord < 0.12 * len, dist = (p, q) => Math.hypot(p.x - q.x, p.y - q.y); let k0 = -1, best = -1;
    // la pointe : le point le plus loin de la ligne début-fin (du début, si les deux bouts se touchent presque)
    for (let k = 1; k < n - 1; k++) { const p = pts[k], d = colles ? dist(p, a0) : Math.abs((p.x - a0.x) * (b0.y - a0.y) - (p.y - a0.y) * (b0.x - a0.x)) / chord; if (d > best) { best = d; k0 = k; } }
    if (k0 < 1) return null; const tip = pts[k0];
    // le bout de chaque branche : son point le plus loin de la pointe (un petit crochet du doigt, au départ ou en levant, ne compte pas)
    let ka = 0, kb = n - 1; for (let k = 0; k <= k0; k++) if (dist(pts[k], tip) > dist(pts[ka], tip)) ka = k; for (let k = k0; k < n; k++) if (dist(pts[k], tip) > dist(pts[kb], tip)) kb = k;
    const a = pts[ka], b = pts[kb], l1 = dist(a, tip), l2 = dist(b, tip); if (l1 < 50 || l2 < 50) return null;
    let c1 = 0, c2 = 0; for (let k = 1; k <= ka; k++) c1 += dist(pts[k], pts[k - 1]); for (let k = kb + 1; k < n; k++) c2 += dist(pts[k], pts[k - 1]);
    if (c1 > Math.max(14, 0.25 * l1) || c2 > Math.max(14, 0.25 * l2)) return null;            // (ce n'est pas un crochet : le tracé continue, c'est une autre forme)
    const droite = (i, j, p0, p1, l) => { for (let k = i; k <= j; k++) { const p = pts[k]; if (Math.abs((p.x - p0.x) * (p1.y - p0.y) - (p.y - p0.y) * (p1.x - p0.x)) / l > Math.max(6, 0.13 * l)) return false; } return true; };
    if (!droite(ka, k0, a, tip, l1) || !droite(k0, kb, tip, b, l2)) return null;
    const u1 = { x: a.x - tip.x, y: a.y - tip.y }, u2 = { x: b.x - tip.x, y: b.y - tip.y };
    const ang = Math.acos(Math.max(-1, Math.min(1, (u1.x * u2.x + u1.y * u2.y) / (l1 * l2)))) * 180 / Math.PI; if (ang > CFG.vMax) return null;
    const dx = (a.x + b.x) / 2 - tip.x, dy = (a.y + b.y) / 2 - tip.y, dl = Math.hypot(dx, dy) || 1;
    return { kind: 'poussee', tip, a, b, dir: [dx / dl, dy / dl] };
  }
  function recognize(pts) {
    if (pts.length < 3) return { kind: null };""")
rep("""    if (chord / len > 0.93 || (chord / len > 0.86 && sag / (chord || 1) < 0.12)) return { kind: 'trait', a, b };
    const r = resample(pts, 12);""",
"""    if (chord / len > 0.93 || (chord / len > 0.86 && sag / (chord || 1) < 0.12)) return { kind: 'trait', a, b };
    { const v = veDroit(pts, a, b, chord, len); if (v) return v; }      // version 34 : le V d'abord (avant les formes dorées)
    const r = resample(pts, 12);""")
# les formes dorées : fermées pour de bon
rep("""    const boucle = pts.slice(bi, bj + 1), ferme = [...boucle, boucle[0]], L = pathLen(ferme); if (L < 150) return null;""",
"""    const boucle = pts.slice(bi, bj + 1), ferme = [...boucle, boucle[0]], L = pathLen(ferme); if (L < 150) return null;
    // version 34 : le doigt est-il revenu à son départ ? (l'écart entre le début et la fin : un cinquième de la forme au plus)
    { let X0 = 1e9, Y0 = 1e9, X1 = -1e9, Y1 = -1e9; for (const p of pts) { X0 = Math.min(X0, p.x); Y0 = Math.min(Y0, p.y); X1 = Math.max(X1, p.x); Y1 = Math.max(Y1, p.y); } if (bd > 0.2 * Math.hypot(X1 - X0, Y1 - Y0)) return null; }""")
rep("""    const secs = coins(1.83), forts = coins(1.4);""",
"""    const secs = coins(1.83), forts = coins(1.4);
    // version 34 : les coins vraiment tracés par le doigt (pas ceux du raccord entre la fin et le début du tracé)
    const J0 = boucle[0], J1 = boucle[boucle.length - 1], raccord = p => Math.hypot(p.x - J0.x, p.y - J0.y) < loin || Math.hypot(p.x - J1.x, p.y - J1.y) < loin;
    let traces = 0; { const o = []; for (let i = 0; i < m; i++) { if (Math.abs(tours[i]) < 1.4 || raccord(V[i])) continue; if (!o.some(j => Math.hypot(V[j].x - V[i].x, V[j].y - V[i].y) < loin)) { o.push(i); traces++; } } }""")
rep("""    const plein = AH > 0 ? A / AH : 1;
    if ((secs >= 4 && secs <= 6) || (forts >= 4 && forts <= 7 && plein < 0.75)) return 'etoile';
    if (forts === 3 && secs >= 2 && plein > 0.85) return 'triangle';""",
"""    const plein = AH > 0 ? A / AH : 1;
    if (AH < 0.12 * taille * taille) return null;      // version 34 : une forme toute plate (un V très fermé, un aller-retour) n'est pas une forme dorée
    if ((secs >= 4 && secs <= 6) || (forts >= 4 && forts <= 7 && plein < 0.75)) return 'etoile';
    if (forts === 3 && secs >= 2 && plein > 0.85 && traces >= 2) return 'triangle';""")
open(os.path.join(base, 'logic30.js'), 'w', encoding='utf8').write(s)
print('logic30.js écrit :', len(s), 'caractères')
