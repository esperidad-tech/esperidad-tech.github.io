# le cercle de cible : sous Grosbec au départ ; sur le réparateur touché ; revient sous Grosbec quand on touche Grosbec ou quand le réparateur est cassé
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.REP.modele)'): break
        time.sleep(0.5)
    time.sleep(1); pg.evaluate('window.__pilote = true; __essai.h.x = 10.5; __essai.h.y = 12; __essai.avancer(0.3); __essai.lancerReparateurs(1)')
    va = lambda n: pg.evaluate('for (let i = 0; i < %d; i++) __essai.avancer(1/30)' % n)
    for k in range(30):
        va(15)
        if pg.evaluate("__essai.REP.actifs[0].etat === 'rayon'"): break
    vis = lambda: pg.evaluate('[__essai.REP.cible ? "réparateur" : "Grosbec", __essai.REP.actifs[0] ? __essai.REP.actifs[0].cercle.visible : null]')
    time.sleep(0.4); pg.screenshot(path='/tmp/v6/cible-1.png'); print('au départ :', vis())
    e = pg.evaluate('(() => { const r = __essai.REP.actifs[0]; return __essai.versEcran(r.x, r.y, r.z + 0.9); })()'); pg.mouse.click(e['x'], e['y']); va(3)
    time.sleep(0.4); pg.screenshot(path='/tmp/v6/cible-2.png'); print('réparateur touché :', vis())
    e = pg.evaluate('__essai.versEcran(10.62, -9.45, 3.2)'); pg.mouse.click(e['x'], e['y']); va(3); print('Grosbec touché :', vis())
    e = pg.evaluate('(() => { const r = __essai.REP.actifs[0]; return __essai.versEcran(r.x, r.y, r.z + 0.9); })()'); pg.mouse.click(e['x'], e['y']); va(3)
    pg.evaluate('__essai.casserReparateur(__essai.REP.actifs[0])'); va(10); print('réparateur cassé :', pg.evaluate('__essai.REP.cible ? "réparateur" : "Grosbec"'))
    print('erreurs', err[:4]); b.close()
