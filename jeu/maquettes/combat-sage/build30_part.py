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
rep30("Mesures (version 29)", "Mesures (version 31)")
rep30("  if (R8.cuit > 0 || Golems.cuits !== QUAL.gc) { if (R8.cuit > 0) R8.cuit--; QUAL.gc = Golems.cuits; return; }", "  if (R8.cuit > 0) { R8.cuit--; return; }")
i = h.index("get cuits() { return [Golems.cuits"); j = h.index("\n", i)
h = h[:i] + "get cuits() { return [Films.prets(), GB.ok ? 1 : 0, Temple.pret ? 1 : 0]; }, get caches() { return [TEXTES.size, MOTS.size]; }, get vue() { return view(); }, get portails() { return PORTAILS; }, pk: pkDe, geste: (g, m) => { GB.g = { film: g, mir: m || 1, t0: R8.t }; }, get dpr() { return R8.dpr; } };" + h[j:]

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
h = h[:i] + "  <p>Maquette n° 31 : le combat du Sage dans le temple (la salle du Barde et de l’Alchimiste), avec les golems filmés et Grosbec filmé. Les règles sont celles de la version 29 ; les golems sortent de portails, au fond et sur les côtés.</p>" + h[j:]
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
{ const B = [$('bStart'), $('bStartPlein')], t0 = performance.now(), noms = B.map(b => b.textContent), pret = () => Temple.pret && GB.ok && Films.prets() >= 5;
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

# ---------- 10. les mots : le frondeur est devenu le mortier, le lancier le faucheur (les golems filmés) ----------
for a, b in [('frondeurs', 'mortiers'), ('frondeur', 'mortier'), ('Frondeur', 'Mortier'), ('lanciers', 'faucheurs'), ('lancier', 'faucheur')]:
    h = h.replace(a, b)

rep30("tous les golems sont projetés contre les murs ;", "tous les golems sont projetés jusqu’au bord du parvis ;")
# ---------- 11. on colle les règles, les sons, les mesures des planches (plus de modèles dessinés du combat du Barde) ----------
logic30 = '\n'.join(l for l in open(D + '/logic30.js', encoding='utf8').read().split('\n') if 'module.exports' not in l)
# Grosbec : celui que la conversation de l'Alchimiste a refait (sa version 18) : son attente (dans films-alchimiste.js) et une planche par geste
A = D + '/../combat-alchimiste'
fa = open(A + '/films-alchimiste.js', encoding='utf8').read()
attente = json.loads(fa[fa.index('{', fa.index('const GFILMS')):fa.rindex('}') + 1])['grosbec']
gestes = json.load(open(A + '/outils/films/grosbec/sortie/grosbec-gestes.json', encoding='utf8'))
GB_GESTES = ['appel', 'salve', 'colere', 'cri']      # ceux dont ce combat se sert
gestes['films'] = {n: gestes['films'][n] for n in GB_GESTES}
donnees = (open(D + '/v30/films-sage.js', encoding='utf8').read() + "\n// (Grosbec filmé : les mesures de ses planches — combat-alchimiste/films-alchimiste.js et outils/films/grosbec/sortie/grosbec-gestes.json)\n"
           + 'const GBDATA = ' + json.dumps({'attente': attente, 'gestes': gestes}, separators=(',', ':')) + ';\n')
page = h.replace('/*LOGIC*/', logic30 + '\n' + SON19 + '\n' + donnees)
for mot in ['Golems.', 'Gros.', 'Ou.', 'gbCuire', 'GB.im[', 'GB.im)', 'GB.kc && ', 'makeBgAncien', 'GBDATA.face', 'T30.SPR', 'T30.GV']:
    if mot in page and mot not in ('GB.kc && ',): print('  ATTENTION, il reste :', mot, page.count(mot))
os.makedirs(D + '/temple/images/golems', exist_ok=True)
open(D + '/temple/index.html', 'w', encoding='utf8').write(page)
# les images : le temple — l'image entière (tablette, ordinateur) et, pour un téléphone debout, le morceau qu'on y voit (le parvis et
# l'escalier), découpé ici dans l'image entière, à la même finesse (Temple.COUPE, v30/temple.js) ; Grosbec filmé
shutil.copyfile(D + '/../combat-barde/images/temple.jpg', D + '/temple/images/temple-grand.jpg')
from PIL import Image as _Im
_Im.open(D + '/../combat-barde/images/temple.jpg').convert('RGB').crop((1290, 520, 1290 + 1242, 520 + 1570)).save(D + '/temple/images/temple-parvis.jpg', quality=86, optimize=True, progressive=True)
assert 'COUPE = { x: 1290, y: 520, w: 1242, h: 1570 }' in T
if os.path.exists(D + '/temple/images/temple.jpg'): os.remove(D + '/temple/images/temple.jpg')                    # (l'image allégée de la version 30)
for n in [attente['img']] + ['gb-' + g + '.webp' for g in GB_GESTES]: shutil.copyfile(A + '/images/golems/' + n, D + '/temple/images/' + n)
if os.path.exists(D + '/temple/images/grosbec-face.webp'): os.remove(D + '/temple/images/grosbec-face.webp')     # (le Grosbec de la version 30)
print('version 31 (le temple) : temple/index.html', len(page) // 1024, 'Ko')
