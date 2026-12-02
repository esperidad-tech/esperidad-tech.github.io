# essai_tissu.py : les deux bandes de tissu restent-elles calmes ? (déplacement du bout d'une image à l'autre, longueur tenue, rien sous le palier)
import sys, time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret)'): break
        time.sleep(0.5)
    time.sleep(1)
    pg.evaluate('window.__pilote = true; __essai.h.x = 10.6; __essai.h.y = -5.6; __essai.avancer(0.5)')
    mes = """(([n, dt]) => { const A = __essai.armure, C = A.capes; let dmax = 0, lmin = 9, lmax = 0, zmin = 9, nan = 0; const der = C.map(c => c.p[c.N - 1].clone());
      for (let k = 0; k < n; k++) { __essai.avancer(dt); C.forEach((c, i) => { const t = c.p[c.N - 1]; dmax = Math.max(dmax, t.distanceTo(der[i]) / dt); der[i].copy(t);
        let l = 0; for (let j = 1; j < c.N; j++) l += c.p[j].distanceTo(c.p[j - 1]); lmin = Math.min(lmin, l); lmax = Math.max(lmax, l); for (const q of c.p) { zmin = Math.min(zmin, q.z); if (!(q.x === q.x)) nan++; } }); }
      return { vitesseMaxDuBout: +dmax.toFixed(2), longueur: [+lmin.toFixed(2), +lmax.toFixed(2)], voulue: +(C[0].L * (C[0].N - 1)).toFixed(2), zMin: +zmin.toFixed(2), nan }; })"""
    print('attente, 1/60 s  ', pg.evaluate(mes, [240, 1 / 60]))
    print('attente, 1/20 s  ', pg.evaluate(mes, [100, 1 / 20]))
    pg.evaluate('__essai.coupDePoing()'); print('coup de poing    ', pg.evaluate(mes, [150, 1 / 30]))
    print('retour à l\'attente', pg.evaluate(mes, [150, 1 / 30]))
    pg.evaluate('__essai.parleGrosbec()'); print('parole           ', pg.evaluate(mes, [330, 1 / 30]))
    print('palier z', pg.evaluate('__essai.armure.pieds[0].cible.z'), 'erreurs', err[:3]); b.close()
