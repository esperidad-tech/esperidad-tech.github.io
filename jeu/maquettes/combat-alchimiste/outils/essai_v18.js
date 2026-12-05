// Essai de la version 18 : Grosbec (même taille en attente et pendant ses gestes ?) et le cuirassé en boule.
// usage : NODE_PATH=$(npm root -g) node outils/essai_v18.js <dossier de sortie>
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp";
const T = { ".html": "text/html; charset=utf-8", ".jpg": "image/jpeg", ".webp": "image/webp" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); }).listen(8774);
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 780 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true }), p = await c.newPage(), errs = [];
  p.on("pageerror", e => errs.push(e.message.slice(0, 200)));
  await p.goto("http://localhost:8774/combat-alchimiste.html");
  await p.waitForFunction(() => { const b = document.getElementById("btn-go"); return b && !b.disabled; }, null, { timeout: 30000 });
  console.log("outils d'essai :", await p.evaluate(() => Object.keys(window.__v4).join(" ")));
  await p.evaluate(() => document.getElementById("btn-go").click());
  // Grosbec : une image toutes les 0,35 s pendant 7 s (il appelle ses portails au début)
  for (let i = 0; i < 20; i++) { await p.waitForTimeout(350); await p.screenshot({ path: `${SORTIE}/gb-${String(i).padStart(2, "0")}.png`, clip: { x: 75, y: 0, width: 240, height: 290 } }); }
  // les cuirassés : quatre, dont deux mouillés
  await p.evaluate(() => { window.__c = [0, 1, 2, 3].map(i => window.__v4.boss("chevalier", 70 + i * 75, 150)); window.__c[1].mouille = 7; window.__c[2].mouille = 7; });
  await p.waitForTimeout(1500); await p.screenshot({ path: `${SORTIE}/boule-1.png` });
  const etat = await p.evaluate(() => window.__c.map(e => ({ boule: !!e.boule, y: Math.round(e.y), mouille: +e.mouille.toFixed(1), pv: Math.round(e.pv) })));
  await p.waitForTimeout(2500); await p.screenshot({ path: `${SORTIE}/boule-2.png` });
  const etat2 = await p.evaluate(() => window.__c.map(e => ({ boule: !!e.boule, y: Math.round(e.y), pv: Math.round(e.pv) })));
  console.log("cuirassés à 1,5 s", JSON.stringify(etat)); console.log("cuirassés à 4 s  ", JSON.stringify(etat2));
  console.log("erreurs", JSON.stringify(errs)); await b.close(); srv.close();
})();
