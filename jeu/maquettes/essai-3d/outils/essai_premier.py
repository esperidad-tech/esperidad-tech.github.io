# le bouton « Coup » : le premier coup d'une visite est celui du centre, les suivants au hasard entre les trois
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1); pg.evaluate('window.__pilote = true; __essai.h.x = 2; __essai.h.y = 17.5; __essai.avancer(0.3)'); vus = []
    for k in range(7):
        if k == 0: pg.click('#bCoup')
        else: pg.evaluate('__essai.coupDePoing()')
        vus.append(pg.evaluate('__essai.CP.cote'))
        for j in range(12): pg.evaluate('for (let i = 0; i < 6; i++) __essai.avancer(0.12)')
        assert pg.evaluate('__essai.CP.t < 0'), 'coup pas fini'
    print('coups :', vus, '; erreurs', err[:4]); b.close()
