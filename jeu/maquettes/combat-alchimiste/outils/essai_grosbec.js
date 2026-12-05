// Essai : Grosbec filmé, chacun de ses gestes (photo pendant le geste)
const { chromium, devices } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp", T = { ".html": "text/html", ".jpg": "image/jpeg", ".webp": "image/webp" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); }).listen(8768);
(async () => { const b = await chromium.launch(), c = await b.newContext({ ...devices["iPhone 13"] }), p = await c.newPage(), errs = [];
  p.on("pageerror", e => errs.push(e.message)); await p.goto("http://localhost:8768/combat-alchimiste.html"); await p.waitForTimeout(4000); await p.click("#btn-go"); await p.waitForTimeout(1500);
  for (const g of ["envoi", "grande", "rage", "silence", "garde"]) {
    await p.evaluate(g => { const S = window.__v4.etat(); S.pv = 10; S.E.length = 0; Gros.jouer(g, S.temps, -1, 0.5); }, g);
    await p.waitForTimeout(800); await p.screenshot({ path: `${SORTIE}/gb-${g}.png`, clip: { x: 0, y: 0, width: 390, height: 420 } });
  }
  console.log("erreurs", JSON.stringify(errs)); await b.close(); srv.close(); })();
