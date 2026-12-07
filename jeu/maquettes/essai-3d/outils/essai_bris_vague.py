# essai_bris_vague.py : les cristaux se brisent dès que la vague est passée (7 déc., 22 h 17, Romain : « dès que la vague de lave est passée,
# tu lances les cristaux qui se cassent »). Pour trois tirages de cristaux : l'heure où ils craquent et éclatent ; et un héros caché derrière
# chaque cristal, à l'endroit de son abri où le feu arrive le plus tard, ne doit prendre AUCUN dégât (l'abri ne tombe qu'après le feu).
import time, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1); E('window.__pilote = true; window.__sansRochers = true; __essai.avancer(0.3)')
    js = """(k) => {
      const e = __essai, h = e.h, vg = e.vague;
      for (let i = 0; i < 900 && !(vg.tc < 0 && vg.t < 0 && !vg.actifs.length); i++) e.avancer(1 / 30);
      h.x = 1; h.y = 19.5; e.lancerCristaux(); for (let i = 0; i < 600 && !e.peutVague(); i++) e.avancer(1 / 30);
      // le pire abri : le point d'un abri où le feu arrive le plus tard
      let pire = null; for (const c of vg.actifs) for (let y = c.y - 5.5; y <= c.y + 5.5; y += 0.3) for (let x = c.x - 5.5; x <= c.x + 5.5; x += 0.3) {
        if (e.formeAbri(c, x, y) >= -0.2 || x < 0.8 || x > 20.6 || y < 1 || y > 19.6) continue; const a = e.arriveFeu(x, y); if (a < 99 && (!pire || a > pire.a)) pire = { x, y, a }; }
      h.x = pire.x; h.y = pire.y; h.vie = 100; e.avancer(1 / 30);
      e.lancerVague(); let craque = null, eclate = null, mini = 100, abriPerdu = null;
      for (let i = 0; i < 400 && vg.t >= 0; i++) { e.avancer(1 / 30); const tw = vg.tw;
        if (craque === null && vg.actifs.some(c => c.etat === 'brise')) craque = +tw.toFixed(2);
        if (eclate === null && vg.actifs.some(c => c.etat === 'brise' && c.tb >= 40 / 24)) eclate = +tw.toFixed(2);
        if (abriPerdu === null && tw > 0 && !e.abriEn(h.x, h.y)) abriPerdu = +tw.toFixed(2);
        mini = Math.min(mini, h.vie); }
      return { briseT0: +vg.briseT0.toFixed(2), craque, eclate, abri: { x: +pire.x.toFixed(1), y: +pire.y.toFixed(1), feu: +pire.a.toFixed(2), finDuFeu: +(pire.a + 1).toFixed(2) }, abriPerdu, vieMin: Math.round(mini), avantFIN64: 'avant : craquent à 6,4 s' };
    }"""
    for k in range(3):
        print(k, json.dumps(E(js, k), ensure_ascii=False), flush=True); E('__essai.avancer(2)')
    print('erreurs', err[:6]); b.close()
