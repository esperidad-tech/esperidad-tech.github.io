// Essai des TROIS FIOLES D'OR (version 20) : 🌀 partout (le mélange suivant se répand dans toute la salle), 💖 soin (tous les cœurs,
// rien ne passe pendant 10 s), 💥 boum (tous les golems pulvérisés, même les boss ; Grosbec ne perd rien).
// usage : NODE_PATH=$(npm root -g) node outils/essai_dorees.js <dossier de sortie>
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp";
const T = { ".html": "text/html; charset=utf-8", ".jpg": "image/jpeg", ".webp": "image/webp" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); }).listen(8779);
const ok = (b, t) => console.log((b ? "  BON   " : "  FAUX  ") + t);
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 780 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }), p = await c.newPage(), errs = [];
  p.on("pageerror", e => errs.push(e.message.slice(0, 200)));
  await p.goto("http://localhost:8779/combat-alchimiste.html");
  await p.waitForFunction(() => { const b = document.getElementById("btn-go"); return b && !b.disabled; }, null, { timeout: 30000 });
  await p.evaluate(() => document.getElementById("btn-go").click()); await p.waitForTimeout(1500);
  ok(await p.evaluate(() => !document.getElementById("dorees").hidden && !document.getElementById("btn-mega")), "les trois fioles d'or sont là, le bouton MÉGA n'existe plus");
  const poser = () => p.evaluate(() => { const S = window.__v4.etat(); S.E.forEach(e => { e.pv = 0; e.pulverise = true; });
    window.__t = [["rapide", 60, 120], ["bouclier", 300, 140], ["lourd", 180, 230], ["cracheur", 90, 330], ["porteur", 280, 360], ["berserker", 200, 120]]
      .map(q => { const e = window.__v4.sortir(q[0], q[1], q[2]); e.T = Object.assign({}, e.T, { v: 0.01 }); e.cd = 99; return e; }); });

  // ---- 🌀 partout, avec du feu lancé dans un coin
  await poser(); await p.waitForTimeout(500);
  await p.tap("#dor-partout"); await p.waitForTimeout(200);
  ok(await p.evaluate(() => window.__v4.etat().partoutArme && document.getElementById("dor-partout").classList.contains("prete")), "partout : la fiole est prête (elle pulse)");
  const pv0 = await p.evaluate(() => window.__v4.etat().pv);
  await p.evaluate(() => { window.__v4.ajouter("feu"); window.__v4.lancer(70, 120); });
  await p.waitForTimeout(700); await p.screenshot({ path: SORTIE + "/dorees-partout-a.png" });
  await p.waitForTimeout(900); await p.screenshot({ path: SORTIE + "/dorees-partout-b.png" });
  const r1 = await p.evaluate(() => { const S = window.__v4.etat(); return { enFeu: window.__t.filter(e => S.E.indexOf(e) >= 0 && e.panique > 0).length, vivants: window.__t.filter(e => S.E.indexOf(e) >= 0).length,
    flaques: S.T.filter(t => t.partout).length, pv: S.pv, arme: S.partoutArme, gris: document.getElementById("dor-partout").disabled }; });
  ok(r1.enFeu >= r1.vivants - 1 && r1.vivants >= 4, `partout : le feu lancé dans un coin prend sur ${r1.enFeu} golems sur ${r1.vivants}`);
  ok(r1.flaques >= 20, `partout : ${r1.flaques} flaques de feu sur tout le parvis`);
  ok(r1.pv >= pv0 - 0.01, `partout : l'Alchimiste ne se brûle pas (${pv0} → ${r1.pv.toFixed(2)} cœurs)`);
  ok(!r1.arme && r1.gris, "partout : utilisée, la fiole devient grise");
  await p.waitForTimeout(6000);

  // ---- 🌀 la vague partout (essai à part : la fiole remise pour l'essai)
  await poser(); await p.waitForTimeout(400);
  const avantV = await p.evaluate(() => window.__t.map(e => Math.round(e.y)));
  await p.evaluate(() => { const S = window.__v4.etat(); S.dorees.partout = 1; document.getElementById("dor-partout").disabled = false; });
  await p.tap("#dor-partout"); await p.evaluate(() => { const h = window.__v4.etat().hero; window.__v4.ajouter("eau"); window.__v4.ajouter("eau"); window.__v4.lancer(h.x + 100, h.y - 60); });
  await p.waitForTimeout(800); await p.screenshot({ path: SORTIE + "/dorees-vague.png" });
  await p.waitForTimeout(2200);
  const apresV = await p.evaluate(() => window.__t.map(e => ({ y: Math.round(e.y), m: e.mouille > 0 })));
  ok(apresV.every(q => q.m), "la vague partout : tous les golems trempés, même ceux qui n'étaient pas devant");
  console.log("     reculs : " + avantV.map((y, i) => y - apresV[i].y).join(", "));

  // ---- 💖 soin
  await p.evaluate(() => { window.__v4.etat().pv = 3; });
  await p.tap("#dor-soin"); await p.waitForTimeout(200);
  const s1 = await p.evaluate(() => { const S = window.__v4.etat(); return { pv: S.pv, invul: S.invul }; });
  ok(s1.pv === 10 && s1.invul > 9, `soin : tous les cœurs (${s1.pv}) et le bouclier d'or (${s1.invul.toFixed(1)} s)`);
  await p.evaluate(() => { const S = window.__v4.etat(), h = S.hero; for (let i = 0; i < 4; i++) { const e = window.__v4.sortir("rapide", h.x - 20 + i * 14, h.y - 8); e.cd = 0; } });
  await p.waitForTimeout(2500); await p.screenshot({ path: SORTIE + "/dorees-soin.png" });
  const s2 = await p.evaluate(() => window.__v4.etat().pv);
  ok(s2 >= 9.99, `soin : quatre rôdeurs collés à lui pendant 2,5 s, il a toujours ${s2} cœurs`);
  ok(await p.evaluate(() => document.getElementById("dor-soin").disabled), "soin : utilisée, la fiole devient grise");

  // ---- 💥 boum (avec deux gros boss et le Colosse d'acier)
  await p.evaluate(() => { [["glouton", 90, 200], ["frileux", 270, 220], ["colosse", 180, 300], ["rapide", 60, 360], ["bouclier", 300, 380]].forEach(q => window.__v4.sortir(q[0], q[1], q[2])); });
  await p.waitForTimeout(600);
  const b0 = await p.evaluate(() => { const S = window.__v4.etat(); return { n: S.E.length, gros: S.B.pv }; });
  await p.tap("#dor-boum"); await p.waitForTimeout(250); await p.screenshot({ path: SORTIE + "/dorees-boum.png" });
  await p.waitForTimeout(1500);
  const b1 = await p.evaluate(() => { const S = window.__v4.etat(); return { n: S.E.filter(e => !e.app).length, gros: S.B.pv, gris: document.getElementById("dor-boum").disabled }; });
  ok(b0.n >= 5 && b1.n === 0, `boum : ${b0.n} golems (dont deux gros boss et le Colosse d'acier) → ${b1.n}`);
  ok(Math.abs(b1.gros - b0.gros) < 0.01, `boum : Grosbec ne perd rien (${b0.gros} → ${b1.gros})`);
  ok(b1.gris, "boum : utilisée, la fiole devient grise");
  await p.screenshot({ path: SORTIE + "/dorees-fin.png" });
  console.log("erreurs", JSON.stringify(errs)); await b.close(); srv.close();
})();
