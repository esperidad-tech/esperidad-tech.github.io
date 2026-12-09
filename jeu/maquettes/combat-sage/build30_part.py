# Version 30 (5-6 décembre) : LE COMBAT DU SAGE DANS LE TEMPLE — une page À PART (temple/index.html + temple/images/), la version 29
# garde la sienne (combat-sage.html, la salle des jeux du site).
# Romain (5 déc., 23 h 33) : « refais le combat du sage avec, comme pour tous les autres, la même salle. Et que tu utilises les mêmes
# modèles que la discussion qui fait en ce moment le combat de l'alchimiste. Et il faut l'adapter au sage. »
# Lancé à la fin de construire.py (exec) : part de la page de la version 29 (`html`, avant qu'on y colle les règles) et y change
# seulement le dessin et le doigt : v30/temple.js (le temple, les portails, les golems filmés, Grosbec filmé) remplace la grande salle,
# les golems et le Grosbec dessinés du combat du Barde ; les règles : logic30.js (v30/regles.py : les golems sortent de portails).
import shutil, json
subprocess.run([sys.executable, D + '/v30/regles.py'], check=True)      # refait logic30.js à partir de logic28.js
subprocess.run([sys.executable, D + '/v30/planches.py'], check=True)    # refait les planches des golems (celles du Barde changent souvent)
h = html
def rep30(a, b, n=1):
    global h
    assert h.count(a) == n, (a[:90], h.count(a)); h = h.replace(a, b)
def entre30(a, b, neuf):
    global h
    assert h.count(a) == 1 and h.count(b) == 1, (a[:70], h.count(a), b[:70], h.count(b))
    i, j = h.index(a), h.index(b); assert i < j; h = h[:i] + neuf + h[j:]
T = open(D + '/v30/temple.js', encoding='utf8').read()
def morceau(a, b=None):       # un morceau de v30/temple.js, d'un repère au suivant
    i = T.index(a); j = T.index(b) if b else len(T); assert i < j; return T[i:j]

# ---------- 1. la vue : la salle du jeu posée sur le parvis du temple ----------
i = h.index('function view() {'); j = h.index('\n', i)
h = h[:i] + morceau('// ===== VERSIONS 30 ET 31', '// ----- le temple : l\'image') .rstrip('\n') + h[j:]
# ---------- 2. les golems filmés (à la place du bestiaire dessiné du combat du Barde) ----------
entre30("// ----- les golems de Grosbec : les mêmes que dans le combat du Barde, en plus petit -----",
        "// ce que les amis lui ont fait : boue aux pieds, lianes, feu, danse, demi-tour",
        "R8.corps = [];\n" + morceau('// ----- les portails d\'énergie rouge', '// ----- Grosbec, au pied de l\'escalier du temple'))
# ---------- 2 bis. VERSION 32 : les trois héros en volume (planches de v32/heros.py) à la place des petits dessins de la version 16 ----------
# (leur code — HEROS, Heros, drawHero… — est arrivé avec le morceau des golems, juste au-dessus : ici on enlève l'ancien dessin)
j = h.index("function runeCircle(x, y, t) {"); i = h.rindex("function drawHero(f, t) {", 0, j); assert "// cape, bottes, robe bleue" in h[i:j] and h.count("function drawHero(f, t) {") == 2; h = h[:i] + h[j:]
rep30("  A.spd = dt > 0 ? d / dt : 0; if (d > 0.3 && Math.abs(dx) > 0.1) A.face = dx > 0 ? 1 : -1; else if (!d && sg.aim) A.face = sg.aim[0] >= 0 ? 1 : -1;\n  A.phase += d / 14; A.x = sg.x; A.y = sg.y;",
      "  A.spd = dt > 0 ? d / dt : 0; sageCap(A, sg, dx, sg.y - A.y, d);\n  A.pas = (A.pas || 0) + d / 115; A.phase += d / 14; A.x = sg.x; A.y = sg.y;")
# les tirs des amis sur Grosbec : leur geste part avec le tir ; la note part du luth, la fiole de la main levée
rep30("T.next = t + (f.free ? 5.5 : 3.2) + Math.random() * 2.6; T.kick = t + 0.2;", "T.next = t + (f.free ? 5.5 : 3.2) + Math.random() * 2.6; T.kick = t + 0.2; T.geste = t;")
rep30("x0: f.x + (f.id === 'A' ? 20 : f.id === 'P' ? -14 : 0), y0: f.y - (f.id === 'A' ? 30 : 8),", "x0: f.x + (f.id === 'A' ? 16 : -16), y0: f.y - (f.id === 'A' ? 46 : 8) / view().fy,")

# ---------- 3. Grosbec filmé ----------
entre30("// ----- Grosbec dans son armure, en haut de la salle, devant la grande arche -----",
        "// ----- les amis attaquent Grosbec, de temps en temps",
        morceau('// ----- Grosbec, au pied de l\'escalier du temple'))
# ---------- 4. le temple (à la place de la grande salle peinte) ; ses lumières ----------
entre30("// ----- la grande salle de Grosbec, vue de haut (peinte une seule fois)", "function makeParchment() {",
        morceau('// ----- le temple : l\'image', 'function lumieres(t) { Temple.lumieres(t); }') + '\n')
entre30("// les lumières calmes de la salle, juste après le fond", "function hud(cw, ch) {", "function lumieres(t) { Temple.lumieres(t); }\n\n")

# ---------- 5. le grand dessin ----------
rep30("const { k, ox, oy } = view(), dpr = R8.dpr || (R8.dpr = cv.width / cv.getBoundingClientRect().width || 1), cw = cv.width / dpr, ch = cv.height / dpr; R8.kv = k;",
      "const dpr = R8.dpr || (R8.dpr = cv.width / cv.getBoundingClientRect().width || 1), V = view(), { k, ox, oy, fy } = V, cw = cv.width / dpr, ch = cv.height / dpr; R8.kv = k; portailsPas(gdt);")
# le sol est tassé (fy) : tout ce qui est à plat sur les dalles (cercles, flaques, traits) l'est avec lui
rep30("ctx.setTransform(k, 0, 0, k, ox + (Math.random() - .5) * sh * k, oy + (Math.random() - .5) * sh * k);",
      "ctx.setTransform(k, 0, 0, k * fy, ox + (Math.random() - .5) * sh * k, oy + (Math.random() - .5) * sh * k);")
# l'alerte de la grosse vague : plus de bord rouge (la salle n'a plus de murs) — ce sont les portails qui s'ouvrent, et Grosbec qui tend le bras
entre30("  // l'alerte de la grosse vague\n", "  // la colère de Grosbec : les bords de la salle rougissent et battent\n", "")
# la colère de Grosbec : tout l'écran rougit par les bords
i = h.index("  if (s.rage > 0) { const b = Math.min(1, 0.25 + s.rage * 0.12)"); j = h.index('\n', i)
h = h[:i] + "  if (s.rage > 0) { const b = Math.min(1, 0.25 + s.rage * 0.12) * (0.6 + 0.4 * Math.max(0, Math.sin(t * 4.5)) ** 4); if (!R8.spr.vig) { const c = mk(96, 96), g = c.getContext('2d'), gr = g.createRadialGradient(48, 48, 26, 48, 48, 68); gr.addColorStop(0, 'rgba(170,20,40,0)'); gr.addColorStop(1, 'rgba(170,20,40,.75)'); g.fillStyle = gr; g.fillRect(0, 0, 96, 96); R8.spr.vig = c; } ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = b * 0.7; ctx.drawImage(R8.spr.vig, 0, 0, cv.width, cv.height); ctx.restore(); }" + h[j:]
# les éclats d'encre et les pages : debout, à leur taille
rep30("  for (const p of s.shards) {\n    const b = Math.sin(p.t * 4) * 3,", "  for (const p of s.shards) {\n    ancre(p.x, p.y, T30.OBJ);\n    const b = Math.sin(p.t * 4) * 3,")
rep30("ctx.closePath(); ctx.fill();\n  }\n  for (const p of s.pages) drawGrimoirePage(p, t);", "ctx.closePath(); ctx.fill();\n    ctx.restore();\n  }\n  for (const p of s.pages) { ancre(p.x, p.y, T30.OBJ); drawGrimoirePage(p, t); ctx.restore(); }")
# tout le monde, du fond vers le devant : Grosbec (tout au fond), les portails, les héros debout, les golems, ceux qui s'écroulent
rep30("  items.push({ y: GB.y, d: () => drawGrosbec(t) });",
      "  items.push({ y: -1e9, d: () => drawGrosbec(t) });\n  for (const p of PORTAILS) if (p.ouv > 0.01) items.push({ y: p.y - 4, d: () => dessinerPortail(p, t) });\n  if (R8.corps.length) { R8.corps = R8.corps.filter(c => t - c.t0 < 1.35); for (const c of R8.corps) items.push({ y: c.y - 1, d: () => drawCorps(c, t) }); }")
rep30("  for (const f of s.friends) items.push({ y: f.y + 28, d: () => drawHero(f, t) });",
      "  for (const f of s.friends) items.push({ y: f.y + piedHeros(f.y), d: () => { poserHeros(f.x, f.y); drawHero(f, t); ctx.restore(); } });")
rep30("  items.push({ y: s.sage.y + 28, d: () => drawHero({ ...s.sage, id: 'S', flash: 0, free: false }, t) });",
      "  items.push({ y: s.sage.y + piedHeros(s.sage.y), d: () => { poserHeros(s.sage.x, s.sage.y); drawHero({ ...s.sage, id: 'S', flash: 0, free: false }, t); ctx.restore(); } });")
# les braises du mortier
rep30("  if (s.stones.length) { const sp = Golems.eclat(), w = sp.w * 0.62, h = sp.h * 0.62;", "  if (s.stones.length) { const sp = { c: R8.spr.braise || (R8.spr.braise = braiseSprite()) }, w = 22, h = 22;")
# les mots qui s'envolent : pas tassés
rep30("ctx.globalAlpha = Math.min(1, a * 2); ctx.drawImage(sp.c, x - w / 2, y - popSize * 0.35 - h / 2, w, h); }",
      "ctx.globalAlpha = Math.min(1, a * 2); ctx.drawImage(sp.c, x - w / 2, y - (popSize * 0.35 + h / 2) / fy, w, h / fy); }")
# ce que crie Grosbec
i = h.index("  if (GB.mots) { const u = t - GB.mots.t0; if (u > 1.5) GB.mots = null;"); j = h.index('\n', i)
h = h[:i] + "  drawGbMots(t, dpr);" + h[j:]
# le tracé du doigt : dans la salle tassée, là où est le doigt
rep30("    ctx.setTransform(k, 0, 0, k, ox, oy);\n    if (stroke && stroke.length > 1) {", "    ctx.setTransform(k, 0, 0, k * fy, ox, oy);\n    if (stroke && stroke.length > 1) {")
# les marges (tablette couchée) : le temple se voit au travers
rep30("g.addColorStop(0, '#0a0f1f'); g.addColorStop(0.5, '#151d38'); g.addColorStop(1, '#0a0f1f'); ctx.fillStyle = g; ctx.fillRect(x0, 0, x1 - x0, ch);",
      "g.addColorStop(0, 'rgba(8,11,24,.78)'); g.addColorStop(0.5, 'rgba(17,23,46,.66)'); g.addColorStop(1, 'rgba(8,11,24,.78)'); ctx.fillStyle = g; ctx.fillRect(x0, 0, x1 - x0, ch);")
# l'éclair de l'étoile d'or, la nuit de la lune d'or : sur tout l'écran (la salle n'est plus un carré fermé)
rep30("if (e.f === 'etoile') { ctx.fillStyle = `rgba(255,250,225,${0.75 * a * a})`; ctx.fillRect(-60, -60, 1020, 1020); }",
      "if (e.f === 'etoile') { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(255,250,225,${0.75 * a * a})`; ctx.fillRect(0, 0, cv.width, cv.height); ctx.restore(); }")
rep30("if (e.f === 'lune') { ctx.fillStyle = `rgba(16,18,60,${0.55 * Math.sin(Math.PI * p)})`; ctx.fillRect(-60, -60, 1020, 1020); }",
      "if (e.f === 'lune') { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(16,18,60,${0.55 * Math.sin(Math.PI * p)})`; ctx.fillRect(0, 0, cv.width, cv.height); ctx.restore(); }")

# ---------- 6. suivre les golems : le portail d'où ils sortent, leur film de marche, de quel côté ils regardent, leur chute ----------
rep30("if (!a) { const dehors = u.x < 0 || u.x > 900 || u.y > 900; a = {", "if (!a) { const dehors = false; a = { cyc: Math.random(), mir: u.x < 450 ? -1 : 1, portail: u.allyT === undefined && s.t > 0.05 ? portailPour(u) : null,")
rep30("    if (!a.flying && u.daze <= 0) a.phase += d / P.pas;", "    if (!a.flying && u.daze <= 0) { a.phase += d / P.pas; a.cyc += d / P.cyc; }\n    if (d > 0.05 && !a.flying && Math.abs(a.mx) > 0.3) a.mir = a.mx > 0 ? -1 : 1;   // la vue de face regarde un peu à gauche : en miroir quand il va vers la droite")
rep30("    if (a.dehors && !a.pose && a.age >= 0.45) { a.pose = true; dust(u.x, u.y + P.F, P.bw * 0.5); }   // il retombe de la galerie",
      "    if (a.portail && !a.pose && a.age >= 0.5) { a.pose = true; dust(u.x, u.y + P.F, P.bw * 0.4); }   // il est sorti du portail")
entre30("    burst(a.x, a.y + F, 7 + Math.round(P.bw / 8), { k: 'rock', col: '#373f47',", "    R8.anim.delete(id);",
        "    const film = corpsAjouter(a);   // son film : il s'écroule ; quelques éclats en plus (beaucoup, s'il n'a pas de film)\n"
        "    burst(a.x, a.y + F, film ? 3 : 7 + Math.round(P.bw / 8), { k: 'rock', col: '#373f47', s0: P.bw * 0.1, s1: P.bw * 0.2, z: F });\n"
        "    burst(a.x, a.y + F, 5, { k: 'shard', col: '#ff7a3a', s0: 3, s1: 5, z: F + 6, v0: 80, v1: 220 });\n"
        "    dust(a.x, a.y + F, P.bw * 0.6);\n")

# ---------- 7. les images préparées : plus rien à « cuire » (les planches sont chargées, puis recopiées) ----------
entre30("  // les golems et Grosbec sont cuits à la taille de l'écran (on ne les recuit que si elle change vraiment)\n", "}\n// ----- particules (cailloux, poussière, étincelles) -----", "")
rep30("${Golems.cuits} + ${Object.keys(GB.im).length} images", "${Films.prets()} planches${GB.ok ? ' + Grosbec' : ''}${Temple.pret ? ' + temple' : ''}")
rep30("Mesures (version 29)", "Mesures (version 34)")
rep30("  if (R8.cuit > 0 || Golems.cuits !== QUAL.gc) { if (R8.cuit > 0) R8.cuit--; QUAL.gc = Golems.cuits; return; }", "  if (R8.cuit > 0) { R8.cuit--; return; }")
i = h.index("get cuits() { return [Golems.cuits"); j = h.index("\n", i)
h = h[:i] + "get cuits() { return [Films.prets(), GB.ok ? 1 : 0, Temple.pret ? 1 : 0]; }, get caches() { return [TEXTES.size, MOTS.size]; }, get vue() { return view(); }, get portails() { return PORTAILS; }, get tirs() { return R8.tirs; }, pk: pkDe, geste: (g, m) => { GB.g = { film: g, mir: m || 1, t0: R8.t }; }, get dpr() { return R8.dpr; } };" + h[j:]

# ---------- 8. le doigt ----------
rep30("y: ((e.clientY - r.top) * d - v.oy) / v.k }; };", "y: ((e.clientY - r.top) * d - v.oy) / (v.k * v.fy) }; };")
# la rune est LUE telle que le doigt l'a tracée à l'écran (un cercle rond reste un cercle, un V de 90° reste à 90°), puis posée sur le
# sol tassé de la salle
rep30("  const rune = G.recognize(stroke); stroke = null; strokeLen = 0;",
      "  const fyR = view().fy, ecr = p => ({ x: p.x, y: p.y * fyR }), sol = p => ({ x: p.x, y: p.y / fyR });\n"
      "  let rune = G.recognize(stroke.map(ecr)); stroke = null; strokeLen = 0;\n"
      "  if (rune.kind) { rune = { ...rune }; for (const c of ['a', 'b', 'tip']) if (rune[c]) rune[c] = sol(rune[c]); for (const c of ['pts', 'poly']) if (rune[c]) rune[c] = rune[c].map(sol);\n"
      "    if (rune.x !== undefined) rune.y /= fyR; if (rune.dir) { const dx = rune.dir[0], dy = rune.dir[1] / fyR, dl = Math.hypot(dx, dy) || 1; rune.dir = [dx / dl, dy / dl]; } }")

# ---------- 9. la page : toujours tout l'écran, calée sur la partie qu'on voit vraiment (l'appli Claude cache le bas d'une page) ----------
# (pas de viewport-fit=cover : dans l'appli Claude sur iPhone, une telle page passerait sous la barre du haut)
rep30("<title>Le Sage contre Grosbec</title>", "<title>Le Sage contre Grosbec — dans le temple</title>")
rep30(".ov{position:fixed;inset:0;", ".ov{position:fixed;inset:0;top:var(--zt,0px);bottom:var(--zb,0px);")
rep30("max-height:94svh;overflow:auto}", "max-height:calc((100svh - var(--zt,0px) - var(--zb,0px)) * .94);overflow:auto}")
rep30("body.plein .stage{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;aspect-ratio:auto;border:0;border-radius:0;margin:0}",
      "body.plein .stage{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;aspect-ratio:auto;border:0;border-radius:0;margin:0;background:#0b0818}\nbody.plein{background:#0b0818}")
rep30('<button class="tool" id="bPlein"', '<button class="tool" id="bEcran" hidden aria-label="Remonter le bas du jeu" title="Le bas du jeu est caché ? Remonte-le">⇕</button><button class="tool" id="bPlein"')
rep30('<canvas id="cv" aria-label="La grande salle de Grosbec"></canvas>', '<canvas id="cv" aria-label="Le temple : le parvis où le Sage protège ses amis"></canvas>')
i = h.index('  <p>Maquette n° 29'); j = h.index('\n', i)
h = h[:i] + "  <p>Maquette n° 34 : le combat du Sage dans le temple (la salle du Barde et de l’Alchimiste), avec les golems filmés et Grosbec filmé. Les règles sont celles de la version 29 ; les golems sortent de portails, au fond et sur les côtés.</p>" + h[j:]
rep30("new ResizeObserver(resize).observe(stage);", """new ResizeObserver(resize).observe(stage);
// ----- LA PLACE DU JEU À L'ÉCRAN (repris du combat de l'Alchimiste, 5 déc. au soir : dans l'appli Claude, la page peut être plus haute
// que ce qu'on voit — son bas passe sous la barre de l'appli). 1. On mesure la partie de la page qu'on VOIT (un IntersectionObserver le
// dit, même depuis un cadre). 2. Le jeu et ses fenêtres se calent dedans. 3. Secours : le bouton ⇕ (dans un cadre seulement) remonte
// le bas du jeu de 40 points à chaque appui ; c'est retenu. -----
const ECRAN = { vis: null, bas: 0, cadre: false }, CLE_ECRAN = 'brumeval-sage-ecran';
try { ECRAN.cadre = window.self !== window.top; } catch (e) { ECRAN.cadre = true; }
try { ECRAN.bas = Math.max(0, Math.min(200, +localStorage.getItem(CLE_ECRAN) || 0)); } catch (e) {}
function zoneVue() {
  const de = document.documentElement, w = window.innerWidth || de.clientWidth || 360, vv = window.visualViewport; let h = window.innerHeight || de.clientHeight || 640;
  if (!ECRAN.cadre && vv && vv.height > 200) h = Math.min(h, vv.height);
  const z = { x0: 0, y0: 0, x1: w, y1: h, h }, v = ECRAN.vis; let coupe = false;
  if (v) { coupe = v.y1 < h - 3 || v.y0 > 3; z.x0 = Math.max(0, v.x0); z.y0 = Math.max(0, v.y0); z.x1 = Math.min(w, v.x1); z.y1 = Math.min(h, v.y1); }
  // (dernier recours, quand rien ne dit que la page est coupée : un cadre aussi haut que l'écran entier du téléphone ne peut pas être vu en entier)
  if (!coupe && ECRAN.cadre && window.screen && screen.height > 500 && screen.width < 700 && h > screen.height - 60) z.y1 = Math.min(z.y1, screen.height - 160);
  return z;
}
function placer() {
  const z = zoneVue(), bas = Math.max(0, z.h - z.y1) + ECRAN.bas, st = stage.style, de = document.documentElement.style;
  st.left = z.x0 + 'px'; st.top = z.y0 + 'px'; st.right = 'auto'; st.bottom = 'auto'; st.width = Math.max(200, z.x1 - z.x0) + 'px'; st.height = Math.max(260, z.y1 - z.y0 - ECRAN.bas) + 'px';
  de.setProperty('--zt', z.y0 + 'px'); de.setProperty('--zb', bas + 'px');
}
addEventListener('resize', placer); if (window.visualViewport) visualViewport.addEventListener('resize', placer);
if ('IntersectionObserver' in window) {   // la vigie : un rectangle invisible grand comme la page ; le navigateur dit quelle part on en voit
  const vigie = document.createElement('div'), seuils = []; let io = null;
  vigie.style.cssText = 'position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;visibility:hidden;z-index:-1'; document.body.appendChild(vigie);
  for (let i = 0; i <= 50; i++) seuils.push(i / 50);
  const vu = es => { const en = es[es.length - 1], q = en.intersectionRect; if (!en.isIntersecting || q.height < 240 || q.width < 200) return;
    const v = { x0: q.left, y0: q.top, x1: q.right, y1: q.bottom }, a = ECRAN.vis; if (a && Math.abs(a.x0 - v.x0) < 1.5 && Math.abs(a.y0 - v.y0) < 1.5 && Math.abs(a.x1 - v.x1) < 1.5 && Math.abs(a.y1 - v.y1) < 1.5) return; ECRAN.vis = v; placer(); };
  const regarder = () => { try { if (io) io.disconnect(); io = new IntersectionObserver(vu, { threshold: seuils }); io.observe(vigie); } catch (e) {} };
  regarder(); setInterval(regarder, 2000);
}
$('bEcran').hidden = !ECRAN.cadre;
$('bEcran').onclick = () => { ECRAN.bas = ECRAN.bas >= 200 ? 0 : ECRAN.bas + 40; try { localStorage.setItem(CLE_ECRAN, String(ECRAN.bas)); } catch (e) {} placer(); };
document.body.classList.add('plein'); placer();""")
# le plein écran : la page prend toujours toute la place ; le bouton ne demande plus que le vrai plein écran du navigateur
rep30("  document.body.classList.toggle('plein', on); closeAide(true);", "  document.body.classList.add('plein'); setPlein.api = on; closeAide(true);")
rep30("const onFs = () => { const now = isFs(); if (fsWas && !now && document.body.classList.contains('plein')) setPlein(false); fsWas = now; };", "const onFs = () => { const now = isFs(); if (fsWas && !now && setPlein.api) setPlein(false); fsWas = now; placer(); };")
rep30("$('bPlein').onclick = () => setPlein(!document.body.classList.contains('plein'));", "$('bPlein').onclick = () => setPlein(!setPlein.api);")
rep30("  if (document.body.classList.contains('plein')) pleinAPI();\n}", "  if (setPlein.api) pleinAPI();\n}")
rep30("$('bStart').onclick = () => { if (grandEcran()) { setPlein.sansAPI = true; setPlein(true); } start(); };", "$('bStart').onclick = () => start();")
# le bouton jaune attend les images (le temple, Grosbec, les golems) : pas de salle noire ni de golems fantômes au départ (comme chez l'Alchimiste)
rep30("$('bAgain').onclick = start;", """$('bAgain').onclick = start;
{ const B = [$('bStart'), $('bStartPlein')], t0 = performance.now(), noms = B.map(b => b.textContent), pret = () => Temple.pret && GB.ok && Films.prets() >= 5 && Heros.prets() >= 3;
  if (!pret()) { B.forEach(b => { b.disabled = true; b.textContent = 'Chargement…'; });
    const iv = setInterval(() => { if (pret() || performance.now() - t0 > 15000) { clearInterval(iv); B.forEach((b, i) => { b.disabled = false; if (b.textContent === 'Chargement…') b.textContent = noms[i]; }); } }, 150); } }""")
rep30("button.yellow{background:var(--yellow);border-color:var(--yellow);color:#111;font-weight:600}", "button.yellow{background:var(--yellow);border-color:var(--yellow);color:#111;font-weight:600}\nbutton.yellow:disabled{opacity:.6;cursor:default}")

# plus rien à lire avant de jouer (Romain, 25 nov., 22 h 42 : « enlever tous les tutos, tous les textes qui expliquent » ; pour le combat
# du Pisteur, 26 nov. : « juste un bouton Démarrer ») : l'écran de départ n'est plus qu'un bouton jaune sur le temple. L'aide-mémoire
# (le bouton 📜) reste pour qui veut la lire.
rep30('<button class="b yellow" id="bStart">Commencer</button>', '<button class="b yellow" id="bStart">Démarrer</button>')
rep30("button.yellow:disabled{opacity:.6;cursor:default}", """button.yellow:disabled{opacity:.6;cursor:default}
#ovStart{background:rgba(6,9,20,.5)}
#ovStart .card{background:none;border:0;justify-items:center;overflow:visible}
#ovStart .card>h2,#ovStart .card>p,#ovStart .steps,#ovStart .essai,#bStartPlein,#bHow{display:none!important}
#bStart{font-size:28px;min-height:68px;padding:10px 40px;border-radius:20px;border:4px solid #1a1404;box-shadow:0 6px 0 #8a6b00,0 12px 28px rgba(0,0,0,.55)}""")
# ---------- 9 bis. VERSION 31 : les jauges et les boutons autour de la salle (elle prend presque tout l'écran) ----------
# écran debout : en haut, le chronomètre à gauche et la protection à droite, Grosbec entre les deux ; sous le chronomètre, les pouvoirs ;
# en bas, une bande : les runes dorées, l'encre (à côté du bouton qui s'en sert), le bouton Graver.
rep30("const pw = R8.col ? cw - 16 : Math.min(200, cw * 0.4), fs = R8.col ? 14 : cw < 500 ? 13 : 15;",
      "const pw = R8.col ? cw - 16 : Math.min(200, (cw - view().gbH * 0.7 / R8.dpr - 24) / 2), fs = R8.col ? 14 : cw < 500 ? 13 : 15;")
rep30("  text(`${Math.floor(s.t / 60)}:${String(Math.floor(s.t % 60)).padStart(2, '0')}`, cw - 18, 8 + fs + 6, fs - 1, '#8f9bb8', 'right', 700);",
      "  if (pw >= 170) text(`${Math.floor(s.t / 60)}:${String(Math.floor(s.t % 60)).padStart(2, '0')}`, cw - 18, 8 + fs + 6, fs - 1, '#8f9bb8', 'right', 700);")
entre30("  const ink = s.ink;\n  const iy = R8.col ? 104 : 56;", "  let y = Math.max(96, (R8.hudBottom || 0) + 8,",
        """  const ink = s.ink, B = R8.col ? null : bandeBas(cw, ch), ix = B ? B.ix : 8, iy = B ? B.iy : 104, ipw = B ? B.iw : pw;
  panel(ix, iy, ipw, B ? 46 : 30);
  text('Encre', ix + 8, iy + (B ? 17 : 20), fs - 1, '#bfefff', 'left', 800);
  const x0 = B ? ix + 8 : 16 + (fs - 1) * 3.4, sy = iy + (B ? 24 : 8), iw = (B ? ipw - 13 : pw - (x0 - 8) - 10) / s.cfg.inkMax;
  for (let i = 0; i < s.cfg.inkMax; i++) {
    const f = Math.max(0, Math.min(1, ink - i));
    ctx.fillStyle = '#1d3347'; rr(x0 + i * iw, sy, iw - 3, 14, 2); ctx.fill();
    if (f > 0) { ctx.fillStyle = '#6fe3ff'; rr(x0 + i * iw, sy + 14 * (1 - f), iw - 3, 14 * f, 2); ctx.fill(); }
  }
""")
# les messages : en haut de la salle (Grosbec n'y est plus)
rep30("  let y = Math.max(96, (R8.hudBottom || 0) + 8, Math.round((view().oy + 142 * view().k) * cw / cv.width));",
      "  let y = Math.max((R8.hudBottom || 0) + 8, Math.round(view().oy / R8.dpr) + 8);")
rep30("  if (R8.col) { y = Math.max(96, Math.round((view().oy + 142 * view().k) / R8.dpr));", "  if (R8.col) { y = Math.round(view().oy / R8.dpr) + 10;")
# les pouvoirs : sous le chronomètre, sans passer devant Grosbec
rep30("y = R8.col ? 146 : 92, ids = Object.keys(s.up).filter(id => s.up[id] > 0);", "y = R8.col ? 146 : 56, ids = Object.keys(s.up).filter(id => s.up[id] > 0);")
rep30("const maxX = R8.col ? cw - 4 : cw < 700 ? cw * 0.6 : Math.max(cw * 0.35, 260);", "const maxX = R8.col ? cw - 4 : Math.max(150, cw / 2 - view().gbH * 0.36 / R8.dpr - 4);")
# les runes dorées : dans la bande du bas
rep30("{ const S = cw < 500 ? 32 : 38; drawDorees(10, ch - S - 12, S, 6); }", "{ const B = bandeBas(cw, ch); drawDorees(10, B.dy, B.S, 6); }")
# le bouton Graver dans la bande du bas ; les outils un peu plus petits sur un téléphone ; pas de bouton « plein écran » là où il ne peut rien
rep30("body.plein{background:#0b0818}", "body.plein{background:#0b0818}\nbody.plein:not(.col) .brush{right:10px;bottom:12px}\n@media (max-width:520px){body.plein:not(.col) .tools{gap:4px}body.plein:not(.col) .tool{width:40px;height:40px;font-size:19px}}")
rep30("$('bEcran').hidden = !ECRAN.cadre;", "$('bEcran').hidden = !ECRAN.cadre;\n{ const d = document.documentElement; if (!(d.requestFullscreen || d.webkitRequestFullscreen) || document.fullscreenEnabled === false || document.webkitFullscreenEnabled === false) $('bPlein').hidden = true; }")

# ---------- 9 ter. VERSION 32 : la fenêtre des trois cartes (une page du grimoire), refaite pour être lue d'un coup d'œil ----------
# Romain (6 déc., 9 h 30) : « quand on va chercher un parchemin et qu'il y a les 3 cartes qui s'affichent, si tu arrives à faire en sorte que
# ça soit plus simple, il y a aussi un bug avec les petites icônes images qui prennent trop de place et ça met le texte sur le côté. Donc fais
# en sorte que ça soit plus clair, plus lisible facilement. Peut-être avec des couleurs. »
# Le bug : sur un téléphone, la ligne « Avec … : tel build » tombait dans la colonne de l'image, qui devenait aussi large qu'elle ; le texte
# était écrasé à droite, les cartes devenaient très hautes et la troisième sortait de l'écran.
# Maintenant, chaque carte = un bandeau à la couleur de sa famille (l'image dans un rond, le nom en gros, le niveau en points), le texte en
# dessous sur toute la largeur (les chiffres en jaune), et la ligne du build dans une étiquette en bas. Les trois tiennent sur un téléphone.
entre30("function showChoice() {", "function pause(on) {", r"""function showChoice() {
  if (brush) setBrush(false);
  const box = $('cartes'); box.innerHTML = '';
  const teinte = (c, a) => `rgba(${parseInt(c.slice(1, 3), 16)},${parseInt(c.slice(3, 5), 16)},${parseInt(c.slice(5, 7), 16)},${a})`;
  const chiffres = x => x.replace(/([+−×]?\d+(?:[,.]\d+)?(?:\s(?:secondes?|dégâts?|fois|s)(?![a-zà-ÿ]))?)/g, '<b>$1</b>');     // les chiffres ressortent
  for (const id of s.choice.cards) {
    const C = G.CARDS[id], combo = C.fam === 'combo', l = id === 'soin' ? 0 : G.lv(s, id) + 1, f = FAM[C.fam], max = Math.min(3, C.max || 1);
    const b = document.createElement('button'); b.className = 'carte' + (combo ? ' combo' : ''); b.style.setProperty('--c', f[1]); b.style.setProperty('--cf', teinte(f[1], 0.17)); b.style.setProperty('--cb', teinte(f[1], 0.55));
    const niv = !l ? '' : `<span class="niv"><span class="pts">${combo ? '★'.repeat(l) + '<i>' + '★'.repeat(3 - l) + '</i>' : '●'.repeat(Math.min(l, max)) + '<i>' + '●'.repeat(Math.max(0, max - l)) + '</i>'}</span>${l === 1 ? '<small>nouveau</small>' : ''}</span>`;
    // VERSION 33 : le texte COURT de la carte (v33/textes-courts.js) ; la ligne du build, courte elle aussi (« + Trait large = Volcan », « Prépare : Volcan »)
    const T = COURT[id], txt = T ? T[Math.min(T.length, l || 1) - 1] : C.txt(l || 1), sansP = x => x.replace(/\s*\(.*\)$/, '');
    const h1 = combo ? '' : G.hint(s, id), m1 = /^Avec « (.+) » : (.+)$/.exec(h1), m2 = /^Prépare : (.+)$/.exec(h1), pour = m1 ? `+ ${m1[1]} = ${sansP(m1[2])}` : m2 ? `Prépare : ${sansP(m2[1])}` : h1;
    b.innerHTML = `<span class="tete"><span class="ic">${C.ic}</span><span class="noms"><span class="fam">${f[0]}</span><span class="nom">${sansP(C.nom)}</span></span>${niv}</span><span class="txt">${chiffres(txt)}</span>${pour ? `<span class="pour">🧩 ${pour}</span>` : ''}`;
    b.onclick = () => { SON.play(combo ? 'combo' : 'card'); G.choose(s, id); $('ovChoix').hidden = true; last = 0; if (document.activeElement) document.activeElement.blur(); };
    box.appendChild(b);
  }
  $('ovChoix').hidden = false; SON.play('choice');
}
""")
rep30("const FAM = { baton: ['Le bâton', '#6fe3ff'], rune: ['Les runes', '#ffd23f'], sort: ['Nouveau sort', '#c77dff'], cadeau: ['Cadeau', '#7ef0a0'], combo: ['Combo !', '#ffb000'] };",
      "const FAM = { baton: ['Bâton', '#6fe3ff'], rune: ['Rune', '#ffd23f'], sort: ['Sort', '#c77dff'], cadeau: ['Cadeau', '#7ef0a0'], combo: ['Build', '#ffb000'] };")
rep30("@media (max-width:620px){.cartes{grid-template-columns:1fr;gap:8px}.carte{grid-template-columns:auto 1fr;justify-items:start;text-align:left;padding:10px 12px;column-gap:12px}.carte .ic{grid-row:span 4;font-size:38px;align-self:center}.carte .nom{font-size:17px}.carte .txt{font-size:14px}}",
      """.choixcard{gap:10px;padding:16px}
.choixcard h2{font-size:clamp(21px,3.4vw,30px)}
.choixcard>p{font-size:14px;color:#aab6d6;margin-top:-6px}
.cartes{align-items:stretch}
.carte{display:flex;flex-direction:column;gap:8px;justify-items:stretch;text-align:left;padding:0 0 11px;overflow:hidden;background:#0e1630;border:2px solid var(--cb,#33406b)!important;border-left:6px solid var(--c,#33406b)!important;border-radius:16px}
.carte:active{transform:scale(.985)}
.carte .tete{display:flex;align-items:center;gap:10px;padding:9px 11px;background:var(--cf,#17203f)}
.carte .ic{flex:none;width:44px;height:44px;border-radius:50%;display:grid;place-items:center;font-size:25px;line-height:1;background:rgba(8,12,26,.55);border:2px solid var(--c,#fff)}
.carte .noms{flex:1;min-width:0;display:grid;gap:1px}
.carte .fam{font-size:11px;letter-spacing:.09em;color:var(--c,#fff)}
.carte .nom{font-size:18px;line-height:1.15;color:#fff}
.carte .niv{flex:none;display:grid;justify-items:end;gap:1px;background:none;padding:0;border-radius:0}
.carte .niv .pts{font-size:13px;letter-spacing:2px;color:var(--c,#fff);line-height:1}
.carte .niv .pts i{font-style:normal;opacity:.25}
.carte .niv small{font-size:11px;font-weight:800;color:#c9d3ee}
.carte .txt{padding:0 12px;font-size:15px;line-height:1.32;color:#dde5f8}
.carte .txt b{color:#ffe08a;font-weight:800;white-space:nowrap}
.carte .pour{display:block;margin:auto 10px 0;padding:5px 9px;border-radius:9px;background:rgba(255,176,0,.13);font-size:12.5px;line-height:1.25;color:#ffcf66;font-weight:700}
.carte.combo{background:linear-gradient(160deg,#3a2a08,#1a1430 70%)}
.carte.combo .niv .pts{font-size:15px;letter-spacing:1px}
@media (max-width:620px){.cartes{grid-template-columns:1fr;gap:8px}.choixcard{padding:13px 12px}.carte .txt{font-size:14.5px}}
@media (min-width:621px){.carte .tete{padding:11px 12px}.carte .nom{font-size:19px}.carte .txt{font-size:16px;padding:2px 14px 0}.carte .pour{margin:auto 12px 0;font-size:13px}}""")

rep30('<h2>Une page du grimoire !</h2><p>Choisis un pouvoir. Le combat attend.</p><div class="cartes" id="cartes"></div>', '<h2>Choisis un pouvoir</h2><div class="cartes" id="cartes"></div>')
rep30(".carte .txt{padding:0 12px;font-size:15px;line-height:1.32;color:#dde5f8}", ".carte .txt{padding:1px 12px 0;font-size:17px;line-height:1.25;font-weight:700;color:#eef2fc}")
rep30("@media (max-width:620px){.cartes{grid-template-columns:1fr;gap:8px}.choixcard{padding:13px 12px}.carte .txt{font-size:14.5px}}", "@media (max-width:620px){.cartes{grid-template-columns:1fr;gap:9px}.choixcard{padding:13px 12px}}")
rep30(".carte .txt{font-size:16px;padding:2px 14px 0}", ".carte .txt{font-size:17px;padding:3px 14px 0}")

# ---------- 10. les mots : le frondeur est devenu le mortier, le lancier le faucheur (les golems filmés) ----------
for a, b in [('frondeurs', 'mortiers'), ('frondeur', 'mortier'), ('Frondeur', 'Mortier'), ('lanciers', 'faucheurs'), ('lancier', 'faucheur')]:
    h = h.replace(a, b)

rep30("tous les golems sont projetés contre les murs ;", "tous les golems sont projetés jusqu’au bord du parvis ;")
# (les textes courts des cartes sont vérifiés contre les règles à chaque construction)
assert subprocess.run(['node', D + '/v33/verifier-textes.js'], capture_output=True, text=True).returncode == 0, 'textes courts des cartes : node v33/verifier-textes.js'

# ---------- 11. on colle les règles, les sons, les mesures des planches (plus de modèles dessinés du combat du Barde) ----------
logic30 = '\n'.join(l for l in open(D + '/logic30.js', encoding='utf8').read().split('\n') if 'module.exports' not in l)
# Grosbec : celui que la conversation de l'Alchimiste a refait (sa version 18) : son attente (dans films-alchimiste.js) et une planche par geste
A = D + '/../combat-alchimiste'
fa = open(A + '/films-alchimiste.js', encoding='utf8').read()
attente = json.loads(fa[fa.index('{', fa.index('const GFILMS')):fa.rindex('}') + 1])['grosbec']
gestes = json.load(open(A + '/outils/films/grosbec/sortie/grosbec-gestes.json', encoding='utf8'))
GB_GESTES = ['appel', 'salve', 'colere', 'cri']      # ceux dont ce combat se sert
gestes['films'] = {n: gestes['films'][n] for n in GB_GESTES}
donnees = (open(D + '/v30/films-sage.js', encoding='utf8').read() + '\n' + open(D + '/v32/heros-sage.js', encoding='utf8').read() + '\n' + open(D + '/v33/textes-courts.js', encoding='utf8').read().replace("if (typeof module !== 'undefined') module.exports = COURT;\n", '') + "\n// (Grosbec filmé : les mesures de ses planches — combat-alchimiste/films-alchimiste.js et outils/films/grosbec/sortie/grosbec-gestes.json)\n"
           + 'const GBDATA = ' + json.dumps({'attente': attente, 'gestes': gestes}, separators=(',', ':')) + ';\n')
os.makedirs(D + '/temple/images/golems', exist_ok=True)
# les images : le temple — l'image entière (tablette, ordinateur) et, pour un téléphone debout, le morceau qu'on y voit (le parvis et
# l'escalier), découpé ici dans l'image entière, à la même finesse (Temple.COUPE, v30/temple.js) ; Grosbec filmé
shutil.copyfile(D + '/../combat-barde/images/temple.jpg', D + '/temple/images/temple-grand.jpg')
from PIL import Image as _Im
_Im.open(D + '/../combat-barde/images/temple.jpg').convert('RGB').crop((1290, 520, 1290 + 1242, 520 + 1570)).save(D + '/temple/images/temple-parvis.jpg', quality=86, optimize=True, progressive=True)
assert 'COUPE = { x: 1290, y: 520, w: 1242, h: 1570 }' in T
if os.path.exists(D + '/temple/images/temple.jpg'): os.remove(D + '/temple/images/temple.jpg')                    # (l'image allégée de la version 30)
for n in [attente['img']] + ['gb-' + g + '.webp' for g in GB_GESTES]: shutil.copyfile(A + '/images/golems/' + n, D + '/temple/images/' + n)
if os.path.exists(D + '/temple/images/grosbec-face.webp'): os.remove(D + '/temple/images/grosbec-face.webp')     # (le Grosbec de la version 30)

# VERSION 35 (9 décembre) — Romain, 9 h 09, sur l'ordinateur : « Le sage […] il a un mode tablette, mais l'écran, il est tout petit au
# milieu, quoi. Moi, j'aimerais bien que tu mettes un écran plus grand et que tu fasses peut-être un mur invisible, pourquoi pas. Et puis
# qu'il y ait un menu pause, ce serait cool. »
# 1. Écran couché : plus de deux grands panneaux bleu nuit encadrés d'or de chaque côté (ils faisaient du jeu une petite fenêtre au
#    milieu) : le temple se voit d'un bord à l'autre, comme chez le Barde et l'Alchimiste ; seule une ombre légère, côté bord de l'écran,
#    garde les jauges et les pouvoirs lisibles. La salle du jeu ne change pas : ses bords sont le « mur invisible » (le Sage s'y arrête).
rep30("""    const habille = (x0, x1) => { const g = ctx.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, 'rgba(8,11,24,.78)'); g.addColorStop(0.5, 'rgba(17,23,46,.66)'); g.addColorStop(1, 'rgba(8,11,24,.78)'); ctx.fillStyle = g; ctx.fillRect(x0, 0, x1 - x0, ch);
      ctx.strokeStyle = '#8a6a2e'; ctx.lineWidth = 2; ctx.strokeRect(x0 + 5, 5, x1 - x0 - 10, ch - 10); ctx.strokeStyle = 'rgba(201,162,90,.35)'; ctx.lineWidth = 1; ctx.strokeRect(x0 + 10, 10, x1 - x0 - 20, ch - 20);
      ctx.fillStyle = 'rgba(201,162,90,.55)'; for (let yy = ch * 0.5; yy < ch - 190; yy += 70) { const xx = (x0 + x1) / 2; ctx.beginPath(); ctx.moveTo(xx, yy - 8); ctx.lineTo(xx + 6, yy); ctx.lineTo(xx, yy + 8); ctx.lineTo(xx - 6, yy); ctx.fill(); } };
    habille(0, M - 1); habille(cw - M + 1, cw);""",
"""    // (version 35) une ombre légère du bord de l'écran vers la salle : le temple se voit à travers (x0 : le bord de l'écran)
    const habille = (x0, x1) => { const g = ctx.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, 'rgba(6,8,20,.62)'); g.addColorStop(0.6, 'rgba(6,8,20,.42)'); g.addColorStop(1, 'rgba(6,8,20,0)'); ctx.fillStyle = g; ctx.fillRect(Math.min(x0, x1), 0, Math.abs(x1 - x0), ch); };
    habille(0, M - 1); habille(cw, cw - M + 1);""")
# 2. Un bouton ⏸ avec les autres, en haut à droite (avant : « Pause » n'était que dans l'aide-mémoire, caché en plein écran) ; Échap aussi.
#    L'écran de pause existait déjà (« Pause », Reprendre). La rangée des boutons reste centrée dans sa marge, quel que soit leur nombre.
rep30('<div class="tools"><button class="tool" id="bSon"', '<div class="tools"><button class="tool" id="bPause2" aria-label="Pause" title="Pause (Échap)">⏸</button><button class="tool" id="bSon"')
rep30("body.plein.col .tools{right:calc((var(--col) - 144px) / 2);top:16px}", "body.plein.col .tools{right:calc(var(--col) / 2);transform:translateX(50%);top:16px}")
rep30("<h2>Pause</h2><p>Grosbec attend, lui aussi.</p>", "<h2>Pause</h2><p>Grosbec attend aussi.</p>")   # (trois mots : pas besoin de 🔊)
rep30("$('bPause').onclick = () => pause(true);", """$('bPause').onclick = () => pause(true);
$('bPause2').onclick = () => { if (!$('ovStart').hidden || !$('ovChoix').hidden) return; pause(true); };   // (version 35)
addEventListener('keydown', e => {   // (version 35) Échap : la pause, et la reprise
  if (e.key !== 'Escape' || !s || s.over || !$('ovChoix').hidden || !$('ovStart').hidden) return;
  e.preventDefault(); if (paused) pause(false); else if (!brush) pause(true);
});""")

# VERSION 34 bis (8 décembre) : L'ADRESSE DE CHAQUE IMAGE PORTE SON EMPREINTE. Une image qui change (les planches de Grosbec et des golems
# sont recopiées d'autres dossiers à chaque construction) change d'adresse : l'appareil ne peut pas garder l'ancienne.
import hashlib
EMPREINTES = {}
for dossier, _, noms in os.walk(D + '/temple/images'):
    for nom in sorted(noms):
        chemin = os.path.join(dossier, nom); EMPREINTES[os.path.relpath(chemin, D + '/temple').replace(os.sep, '/')] = hashlib.sha256(open(chemin, 'rb').read()).hexdigest()
donnees = "// les empreintes des images (fabriqué par build30_part.py) : adr() les met au bout de chaque adresse\nconst EMPREINTES = " + json.dumps({k: v[:10] for k, v in sorted(EMPREINTES.items())}, separators=(',', ':')) + ";\nconst adr = chemin => chemin + '?e=' + (EMPREINTES[chemin] || '0');\n" + donnees
page = h.replace('/*LOGIC*/', logic30 + '\n' + SON19 + '\n' + donnees)
for mot in ['Golems.', 'Gros.', 'Ou.', 'gbCuire', 'GB.im[', 'GB.im)', 'GB.kc && ', 'makeBgAncien', 'GBDATA.face', 'T30.SPR', 'T30.GV', 'T30.HER', 'A.face', 'R8.spr.dos[']:
    if mot in page and mot not in ('GB.kc && ',): print('  ATTENTION, il reste :', mot, page.count(mot))
open(D + '/temple/index.html', 'w', encoding='utf8').write(page)
# ⚠️ CE QU'IL FAUT REMETTRE EN LIGNE : tout fichier dont l'empreinte n'est pas celle de la dernière mise en ligne (v30/en-ligne.json,
# à tenir à jour après chaque mise en ligne : python3 v30/note-en-ligne.py). Le 8 décembre, la version 34 est partie avec la page seule
# alors que les planches de Grosbec avaient changé chez l'Alchimiste : Grosbec « buggé » chez Romain.
EMPREINTES['index.html'] = hashlib.sha256(page.encode('utf8')).hexdigest()
json.dump(EMPREINTES, open(D + '/temple/empreintes.json', 'w'), indent=0, sort_keys=True)
try: en_ligne = json.load(open(D + '/v30/en-ligne.json'))
except Exception: en_ligne = {}
a_publier = sorted(k for k, v in EMPREINTES.items() if en_ligne.get(k) != v); en_trop = sorted(k for k in en_ligne if k not in EMPREINTES)
print('  ⚠️ À METTRE EN LIGNE (%d fichier(s) changé(s) depuis la dernière mise en ligne) : %s' % (len(a_publier), ', '.join(a_publier)) if a_publier else '  (rien à mettre en ligne : tout est comme la dernière mise en ligne)')
if en_trop: print('  ⚠️ À ENLEVER de l’artefact :', ', '.join(en_trop))
print('version 35 (le temple) : temple/index.html', len(page) // 1024, 'Ko')
