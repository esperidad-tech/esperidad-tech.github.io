// Essai de la version 16 (le temple, le rôdeur animé) : des photos sur téléphone et tablette, les erreurs de la page
const { chromium, devices } = require("playwright");
const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp";
const types = { ".html": "text/html", ".jpg": "image/jpeg", ".webp": "image/webp", ".js": "text/javascript" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); }).listen(8766);
(async () => {
  const b = await chromium.launch();
  for (const [nom, app] of [["tel", devices["iPhone 13"]], ["tab", { viewport: { width: 768, height: 1024 }, deviceScaleFactor: 1, hasTouch: true }]]) {
    const ctx = await b.newContext({ ...app }); const p = await ctx.newPage(); const errs = [];
    p.on("pageerror", e => errs.push(e.message)); p.on("console", m => { if (m.type() === "error") errs.push(m.text()); });
    await p.goto("http://localhost:8766/combat-alchimiste.html"); await p.waitForTimeout(3500);
    await p.click("#btn-go"); await p.waitForTimeout(1200);
    const garde = () => p.evaluate(() => { window.__v4.etat().pv = 10; });
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(500); await garde(); }
    await p.screenshot({ path: `${SORTIE}/v16-${nom}-a-salve.png` });
    await p.evaluate(() => { const V = window.__v4, S = V.etat(), D = S.hero.y; S.E.length = 0; S.file.length = 0; S.dir.i = 99; S.dir.seuil = 9; S.palier = 9; S.bossFile.length = 0;
      [["rapide", 60, 30], ["rapide", 300, 40], ["bouclier", 120, 90], ["lourd", 240, 110], ["chevalier", 70, 190], ["berserker", 290, 200], ["rapide", 150, 260], ["cracheur", 220, 280], ["rapide", 110, D - 70], ["rapide", 250, D - 60]].forEach(q => V.sortir(q[0], q[1], q[2])); });
    for (let i = 0; i < 3; i++) { await p.waitForTimeout(400); await garde(); }
    await p.screenshot({ path: `${SORTIE}/v16-${nom}-b-profondeur.png` });
    await p.evaluate(() => { const V = window.__v4, S = V.etat(); S.E.length = 0; [["glouton", 80, 120], ["frileux", 280, 140], ["colosse", 180, 60], ["rapide", 180, 300]].forEach(q => V.boss ? (q[0] === "colosse" ? V.sortir(q[0], q[1], q[2]) : V.boss(q[0], q[1], q[2])) : 0); S.E.forEach(e => e.etourdi = 30); });
    for (let i = 0; i < 3; i++) { await p.waitForTimeout(400); await garde(); }
    await p.screenshot({ path: `${SORTIE}/v16-${nom}-c-boss.png` });
    console.log(nom, "erreurs:", JSON.stringify(errs.slice(0, 5)));
    await ctx.close();
  }
  await b.close(); srv.close();
})();
