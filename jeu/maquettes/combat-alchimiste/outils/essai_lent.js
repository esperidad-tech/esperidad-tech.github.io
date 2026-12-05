// Essai : les images arrivent 8 s en retard (téléphone lent) — que voit-on pendant et après ?
const { chromium, devices } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp", T = { ".html": "text/html", ".jpg": "image/jpeg", ".webp": "image/webp" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  const go = () => { r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); };
  if (/\.(jpg|webp)$/.test(f)) setTimeout(go, 8000); else go(); }).listen(8769);
(async () => { const b = await chromium.launch(), c = await b.newContext({ ...devices["iPhone 13"] }), p = await c.newPage(), errs = [];
  p.on("pageerror", e => errs.push(e.stack)); p.on("console", m => m.type()==="error" && errs.push("console:"+m.text()+" "+JSON.stringify(m.location()))); await p.goto("http://localhost:8769/combat-alchimiste.html"); await p.waitForTimeout(1500); await p.click("#btn-go");
  await p.waitForTimeout(2000); await p.screenshot({ path: SORTIE + "/lent-a.png" });
  await p.waitForTimeout(9000); await p.screenshot({ path: SORTIE + "/lent-b.png" });
  console.log("erreurs", JSON.stringify(errs)); await b.close(); srv.close(); })();
