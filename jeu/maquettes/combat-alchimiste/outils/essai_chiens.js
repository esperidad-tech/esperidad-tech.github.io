const { chromium, devices } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2], T = { ".html": "text/html; charset=utf-8", ".jpg": "image/jpeg", ".webp": "image/webp" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); }).listen(8770);
(async () => { const b = await chromium.launch(), c = await b.newContext({ ...devices["iPhone 13"] }), p = await c.newPage();
  await p.goto("http://localhost:8770/combat-alchimiste.html"); await p.waitForTimeout(1500); await p.click("#btn-go");
  for (let i = 0; i < 6; i++) { await p.waitForTimeout(1500); await p.screenshot({ path: SORTIE + "/chien" + i + ".png" }); }
  await b.close(); srv.close(); })();
