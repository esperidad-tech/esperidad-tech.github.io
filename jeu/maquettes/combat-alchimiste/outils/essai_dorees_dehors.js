// Essai de la VERSION 21 (Romain, 9 déc., 10 h 38 : « sur tablette, les 3 potions dorées, tu peux les mettre en dehors de l'écran ») :
// sur un écran plus large que le jeu, les fioles d'or sont posées sur l'étagère à gauche du jeu, sans le chevaucher ; sur un téléphone, dans le jeu.
// usage : NODE_PATH=$(npm root -g) node outils/essai_dorees_dehors.js <dossier de sortie>
const { chromium } = require("playwright"); const fs = require("fs"), path = require("path"), http = require("http");
const ICI = path.resolve(__dirname, ".."), SORTIE = process.argv[2] || "/tmp";
const T = { ".html": "text/html; charset=utf-8", ".jpg": "image/jpeg", ".webp": "image/webp", ".js": "text/javascript", ".png": "image/png" };
const srv = http.createServer((q, r) => { const f = path.join(ICI, decodeURIComponent(q.url.split("?")[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "text/plain" }); fs.createReadStream(f).pipe(r); }).listen(8781);
const CAS = [
  { nom: "iphone", w: 390, h: 664, m: true },
  { nom: "ipad-debout", w: 768, h: 1024, m: true },
  { nom: "ipad-couche", w: 1024, h: 768, m: true },
  { nom: "grande-tablette-debout", w: 1024, h: 1366, m: true },
  { nom: "ordinateur", w: 1440, h: 900, m: false },
  { nom: "android-tablette-debout", w: 800, h: 1280, m: true },
];
(async () => {
  const b = await chromium.launch(), res = [];
  for (const c of CAS) {
    const ctx = await b.newContext({ viewport: { width: c.w, height: c.h }, deviceScaleFactor: 1, isMobile: c.m, hasTouch: c.m });
    const p = await ctx.newPage(), errs = []; p.on("pageerror", e => errs.push(e.message.slice(0, 160)));
    await p.goto("http://localhost:8781/combat-alchimiste.html");
    await p.waitForFunction(() => { const b = document.getElementById("btn-go"); return b && !b.disabled; }, null, { timeout: 20000 });
    await p.evaluate(() => document.getElementById("btn-go").click());
    await p.waitForTimeout(2500);
    const m = await p.evaluate(() => { const R = e => { const q = e.getBoundingClientRect(); return { x0: Math.round(q.left), y0: Math.round(q.top), x1: Math.round(q.right), y1: Math.round(q.bottom) }; };
      const d = document.getElementById("dorees"), j = document.getElementById("jeu"), po = document.getElementById("potions");
      return { dor: R(d), jeu: R(j), pot: R(po), dehors: d.classList.contains("dehors"), rangee: d.classList.contains("rangee"), cache: d.hidden, parent: d.parentNode.tagName, large: document.body.classList.contains("large"), btn: [...d.querySelectorAll("button")].map(R) }; });
    // touche la fiole « soin » au doigt, là où elle est
    const s = m.btn[1]; await p.mouse.click((s.x0 + s.x1) / 2, (s.y0 + s.y1) / 2); await p.waitForTimeout(200);
    const soin = await p.evaluate(() => window.__v4.etat().invul > 0);
    const chev = !(m.dor.x1 <= m.jeu.x0 || m.dor.x0 >= m.jeu.x1), dansEcran = m.dor.x0 >= 0 && m.dor.y0 >= 0 && m.dor.x1 <= c.w && m.dor.y1 <= c.h;
    res.push(`${c.nom.padEnd(24)} ${c.w}x${c.h} jeu ${m.jeu.x0}→${m.jeu.x1} (${m.jeu.x1 - m.jeu.x0}) | fioles d'or ${m.dehors ? (m.rangee ? "DEHORS en rangée" : "DEHORS en colonne") : "dans le jeu"} ${m.dor.x0},${m.dor.y0}→${m.dor.x1},${m.dor.y1} ; posées à ${m.dor.y1} (potions ${m.pot.y1}) ; ${m.dehors ? (chev ? "CHEVAUCHE LE JEU !" : "hors du jeu") : ""} ${dansEcran ? "visibles" : "COUPÉES !"} ; soin au doigt ${soin ? "BON" : "RATÉ"} ${errs.length ? "ERREURS " + JSON.stringify(errs) : ""}`);
    await p.screenshot({ path: `${SORTIE}/${c.nom}.png` });
    await ctx.close();
  }
  console.log(res.join("\n")); await b.close(); srv.close();
})();
