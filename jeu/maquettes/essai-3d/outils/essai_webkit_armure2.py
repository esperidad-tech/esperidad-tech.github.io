# essai_webkit_armure2.py : la nouvelle armure sous le moteur de Safari — attente, parole, coup, cristaux, vague ; aucune erreur attendue
import time, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.webkit.launch(); pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=3); err = []
    pg.on('pageerror', lambda e: err.append('PAGE ' + str(e)[:300])); pg.on('console', lambda m: err.append(m.type + ' ' + m.text[:200]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(400); pg.evaluate("window.__zoom = 2.4"); pg.click('button[data-q="barde"]')
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret)'): print('prêt', i / 2); break
        time.sleep(0.5)
    else: print('PAS PRÊT', err); b.close(); sys.exit()
    pg.wait_for_timeout(1500); print('armure', pg.evaluate('[!!__essai.armure.m, __essai.armure.suiveurs.length, __essai.armure.capes.length]'))
    pg.evaluate('window.__pilote = true; __essai.h.x = 10.6; __essai.h.y = -5.6; __essai.avancer(0.5)')
    def pas(n): pg.evaluate('for (let i = 0; i < %d; i++) __essai.avancer(1/30)' % n); pg.wait_for_timeout(250)
    C = {'x': 335, 'y': 12, 'width': 170, 'height': 170}
    pas(30); pg.screenshot(path='/tmp/v6/wk-attente.png', clip=C)
    pg.evaluate('__essai.parleGrosbec()'); pas(110); pg.screenshot(path='/tmp/v6/wk-parle.png', clip=C); pas(300)
    pg.evaluate('__essai.coupDePoing()'); pas(45); pg.screenshot(path='/tmp/v6/wk-coup.png', clip=C); pas(200)
    pg.evaluate('__essai.lancerCristaux()'); pas(60); pg.screenshot(path='/tmp/v6/wk-cristaux.png', clip=C); pas(400)
    pg.evaluate('__essai.lancerVague()'); pas(25); pg.screenshot(path='/tmp/v6/wk-vague.png', clip=C)
    print('erreurs', err[:6]); b.close()
