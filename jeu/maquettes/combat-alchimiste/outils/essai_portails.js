// Essai : Grosbec au pied de l'escalier, un portail ouvert pour un rôdeur et pour le Colosse
const { chromium, devices } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp", T = { ".html": "text/html", ".jpg": "image/jpeg", ".webp": "image/webp" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); }).listen(8767);
(async () => { const b = await chromium.launch(), c = await b.newContext({ ...devices["iPhone 13"] }), p = await c.newPage(), errs = [];
  p.on("pageerror", e => errs.push(e.message)); await p.goto("http://localhost:8767/combat-alchimiste.html"); await p.waitForTimeout(3500); await p.click("#btn-go"); await p.waitForTimeout(800);
  await p.evaluate(() => { const S = window.__v4.etat(); S.E.length = 0; S.file.length = 0; S.dir.i = 99; S.dir.seuil = 9; S.palier = 9; S.bossFile.length = 0; });
  await p.evaluate(() => { const S = window.__v4.etat(); S.portesT = [0, 0, 0, 0]; });
  await p.evaluate(() => { window.__sortir = true; }); 
  const r = await p.evaluate(() => { const S = window.__v4.etat(), V = window.__v4; return typeof V.essai.lancerSalve; });
  await p.evaluate(() => { const S = window.__v4.etat(); S.portesH = [32, 0, 88, 0]; S.portesT = [1.3, 0, 1.3, 0]; S.pv = 10; });
  await p.waitForTimeout(250); await p.screenshot({ path: SORTIE + "/v16b-portails.png" });
  console.log("erreurs", JSON.stringify(errs)); await b.close(); srv.close(); })();
