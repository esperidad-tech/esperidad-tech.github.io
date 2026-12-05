// Essai de L'ÉCRAN QUI S'ADAPTE (5 déc. au soir) : le jeu dans plusieurs téléphones et tablettes, seul ou dans un cadre (comme dans
// l'appli Claude), y compris un cadre PLUS HAUT que l'écran (le bas coupé) : les fioles doivent toujours se voir.
// usage : NODE_PATH=$(npm root -g) node outils/essai_ecran.js <dossier de sortie> [golems à faire sortir, séparés par des virgules]
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp", GOLEMS = (process.argv[3] || "").split(",").filter(Boolean);
const T = { ".html": "text/html; charset=utf-8", ".jpg": "image/jpeg", ".webp": "image/webp", ".js": "text/javascript" };
const servir = port => http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split("?")[0]);
  if (u === "/hote.html") {   // la page qui porte le cadre : une barre de 48 points, puis le cadre (trop haut de « trop » points)
    const p = new URL(q.url, "http://x").searchParams, trop = +p.get("trop") || 0;
    r.writeHead(200, { "Content-Type": T[".html"] });
    return r.end(`<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1"><style>html,body{margin:0;height:100%;overflow:hidden;background:#333}
      header{height:48px;background:#fff}iframe{border:0;display:block;width:100%;height:calc(100vh - 48px + ${trop}px)}</style>
      <header></header><iframe src="http://127.0.0.1:8772/combat-alchimiste.html" allow="autoplay"></iframe>`);
  }
  const f = path.join(ICI, u); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r);
}).listen(port);
const CAS = [
  { nom: "iphone-seul", w: 390, h: 664, cadre: false },
  { nom: "iphone-cadre-coupe", w: 390, h: 664, cadre: true, trop: 110 },
  { nom: "android-petit-coupe", w: 360, h: 640, cadre: true, trop: 80 },
  { nom: "android-grand-cadre", w: 412, h: 800, cadre: true, trop: 0 },
  { nom: "tablette-seule", w: 768, h: 1024, cadre: false },
  { nom: "tablette-cadre-couchee", w: 1024, h: 700, cadre: true, trop: 60 },
];
(async () => {
  const s1 = servir(8771), s2 = servir(8772), b = await chromium.launch(), res = [];
  for (const c of CAS) {
    const ctx = await b.newContext({ viewport: { width: c.w, height: c.h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, screen: { width: c.w, height: c.h + 180 } });
    const p = await ctx.newPage(), errs = []; p.on("pageerror", e => errs.push(e.message.slice(0, 160)));
    await p.goto(c.cadre ? `http://localhost:8771/hote.html?trop=${c.trop || 0}` : "http://localhost:8771/combat-alchimiste.html");
    const fr = c.cadre ? p.frames().find(f => f.url().includes("8772")) : p.mainFrame();
    await fr.waitForFunction(() => { const b = document.getElementById("btn-go"); return b && !b.disabled; }, null, { timeout: 20000 });
    await fr.evaluate(() => document.getElementById("btn-go").click());
    await p.waitForTimeout(2500);
    if (GOLEMS.length) await fr.evaluate(g => { g.forEach((t, i) => window.__v4.boss(t, 50 + (i % 5) * 65, 90 + Math.floor(i / 5) * 95)); }, GOLEMS);
    await p.waitForTimeout(2500);
    // la mesure : où est le bas de l'étagère des fioles, dans la page du haut ?
    const m = await fr.evaluate(() => { const r = document.querySelector(".bande").getBoundingClientRect(), j = document.getElementById("jeu").getBoundingClientRect(); return { bas: Math.round(r.bottom), haut: Math.round(j.top), large: Math.round(j.width), hautJeu: Math.round(j.height), ih: innerHeight }; });
    const dy = c.cadre ? 48 : 0, vu = m.bas + dy <= c.h + 1;
    res.push(`${c.nom.padEnd(24)} écran ${c.w}x${c.h}  jeu ${m.large}x${m.hautJeu}  bas des fioles à ${m.bas + dy} / ${c.h} → ${vu ? "VISIBLES" : "COUPÉES !"}  ${errs.length ? "ERREURS " + JSON.stringify(errs) : ""}`);
    await p.screenshot({ path: `${SORTIE}/ecran-${c.nom}.png` });
    await ctx.close();
  }
  console.log(res.join("\n")); await b.close(); s1.close(); s2.close();
})();
