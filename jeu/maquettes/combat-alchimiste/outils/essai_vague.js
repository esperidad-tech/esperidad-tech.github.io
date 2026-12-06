// Essai de LA VAGUE SELON LA TAILLE (version 19) : un golem de chaque sorte sur une ligne, une vague (eau + eau), et de combien
// chacun a reculé. usage : NODE_PATH=$(npm root -g) node outils/essai_vague.js
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, "..");
const T = { ".html": "text/html; charset=utf-8", ".jpg": "image/jpeg", ".webp": "image/webp" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); }).listen(8777);
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 780 }, isMobile: true, hasTouch: true }), p = await c.newPage(), errs = [];
  p.on("pageerror", e => errs.push(e.message.slice(0, 200)));
  await p.goto("http://localhost:8777/combat-alchimiste.html");
  await p.waitForFunction(() => { const b = document.getElementById("btn-go"); return b && !b.disabled; }, null, { timeout: 30000 });
  await p.evaluate(() => document.getElementById("btn-go").click()); await p.waitForTimeout(2500);
  const TYPES = ["rapide", "berserker", "bouclier", "souffleur", "cracheur", "porteur", "lourd", "chevalier", "colosse", "glouton"];
  const res = {};
  for (let k = 0; k < TYPES.length; k += 2) {
    const lot = TYPES.slice(k, k + 2);
    const avant = await p.evaluate(lot => { const S = window.__v4.etat(), h = S.hero; S.E.forEach(e => { e.pv = 0; e.y = -500; });
      window.__t = lot.map((t, i) => { const e = window.__v4.sortir(t, h.x + (i ? 45 : -45), h.y - 150); e.T = Object.assign({}, e.T, { v: 0.01 }); e.cd = 99; return e; });
      return window.__t.map(e => Math.round(e.y)); }, lot);
    await p.waitForTimeout(400);
    await p.evaluate(() => { const h = window.__v4.etat().hero; window.__v4.ajouter("eau"); window.__v4.ajouter("eau"); window.__v4.lancer(h.x, h.y - 120); });
    await p.waitForTimeout(3200);
    const apres = await p.evaluate(() => window.__t.map(e => ({ y: Math.round(e.y), etat: e.etat, boule: !!e.boule })));
    lot.forEach((t, i) => { res[t] = `recule de ${avant[i] - apres[i].y} (${apres[i].boule ? "en boule" : apres[i].etat})`; });
  }
  for (const t of TYPES) console.log(t.padEnd(10), res[t]);
  console.log("erreurs", JSON.stringify(errs)); await b.close(); srv.close();
})();
