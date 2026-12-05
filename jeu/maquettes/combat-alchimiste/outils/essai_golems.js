// Essai : tous les golems animés, côte à côte dans la salle, puis leurs états à eux (le Glouton qui dort, le Frileux brûlant…).
// usage : NODE_PATH=$(npm root -g) node outils/essai_golems.js <dossier de sortie>
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp";
const T = { ".html": "text/html; charset=utf-8", ".jpg": "image/jpeg", ".webp": "image/webp" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); }).listen(8773);
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 430, height: 900 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true }), p = await c.newPage(), errs = [];
  p.on("pageerror", e => errs.push(e.message.slice(0, 200)));
  await p.goto("http://localhost:8773/combat-alchimiste.html");
  await p.waitForFunction(() => { const b = document.getElementById("btn-go"); return b && !b.disabled; }, null, { timeout: 30000 });
  await p.evaluate(() => document.getElementById("btn-go").click()); await p.waitForTimeout(3500);
  const poser = async (liste, etat) => p.evaluate(([liste, etat]) => {
    window.__essai = liste.map((t, i) => { const e = window.__v4.boss(t, 45 + (i % 4) * 90, 80 + Math.floor(i / 4) * 105); e.T = Object.assign({}, e.T, { v: etat ? 0.01 : e.T.v }); e.cd = 99; return e; });
    if (etat) window.__essai.forEach(e => {
      if (e.t === "glouton") { if (etat === 1) e.dort = 30; else e.mangeT = 30; }
      if (e.t === "frileux") { e.chaleur = etat === 1 ? 100 : 50; e.brulant = etat === 1 ? 30 : 0; }
      if (e.t === "porteur") e.porte = 0;
      if (e.t === "colosse") e.denude = 30;
      if (e.t === "chevalier") e.grille = 30;
      if (e.t === "bouclier") e.shield = false;
    });
  }, [liste, etat]);
  const TOUS = ["rapide", "bouclier", "lourd", "cracheur", "berserker", "souffleur", "chevalier", "porteur", "colosse", "glouton", "frileux", "singe", "sauteur"];
  await poser(TOUS, 0); await p.waitForTimeout(900); await p.screenshot({ path: SORTIE + "/golems-1.png" });
  await p.waitForTimeout(700); await p.screenshot({ path: SORTIE + "/golems-2.png" });
  await p.evaluate(() => { window.__essai.forEach(e => { e.pv = -1; e.y = 9999; }); });
  await p.reload(); await p.waitForFunction(() => { const b = document.getElementById("btn-go"); return b && !b.disabled; }, null, { timeout: 30000 });
  await p.evaluate(() => document.getElementById("btn-go").click()); await p.waitForTimeout(3000);
  await poser(["glouton", "frileux", "porteur", "colosse", "chevalier", "bouclier", "sauteur", "singe"], 1); await p.waitForTimeout(1200); await p.screenshot({ path: SORTIE + "/golems-3.png" });
  console.log("erreurs", JSON.stringify(errs)); await b.close(); srv.close();
})();
