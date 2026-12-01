# essai_zones.py : les zones peintes par Romain (PSD) — une carte des cases touchées par chaque coup, et une photo de chaque coup avec le héros
import time, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(200):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones)'): break
        time.sleep(0.5)
    time.sleep(1)
    pg.evaluate('window.__pilote = true; __essai.avancer(0.3)')
    for cote, pts in (('gauche', [(4, 9, True), (7.5, 12, True), (11.5, 12, False), (16, 9, False)]), ('droite', [(16, 9, True), (14.5, 6, True), (11, 9, False), (5, 9, False), (13.2, 14, False)])):
        for (x, y, attendu) in pts:
            pg.evaluate("__essai.h.x = %f; __essai.h.y = %f; __essai.vague.touche = 0; __essai.avancer(0.05); __essai.coupDePoing('%s')" % (x, y, cote))
            touche = False
            for k in range(60):
                pg.evaluate('__essai.avancer(0.1)')
                if pg.evaluate('__essai.vague.touche > 0 || __essai.h.proj != null'): touche = True
                if k == 24 and attendu and (x, y) in ((4, 9), (16, 9)): time.sleep(0.4); pg.screenshot(path='/tmp/s2/coup-%s.png' % cote)
                if pg.evaluate('__essai.CP.t < 0') and k > 5: break
            print(cote, (x, y), 'touché' if touche else 'rien', 'OK' if touche == attendu else '*** PAS COMME ATTENDU ***')
            pg.evaluate('__essai.h.proj = null; __essai.avancer(1.5)')
    print('erreurs', err[:5]); b.close()
