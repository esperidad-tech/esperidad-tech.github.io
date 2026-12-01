# essai_sorts2.py : les deux sorts séparés (cristaux, puis vague), image par image — photos dans /tmp/s2
import sys, time, os
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/s2', exist_ok=True)
zoom = sys.argv[1] if len(sys.argv) > 1 else '1.0'
tirage = '[[4,6],[9,4.5],[15.5,6],[6,11],[12.5,10],[17,13]]'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(200):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.pied)'): break
        time.sleep(0.5)
    time.sleep(1.5)
    pg.evaluate('window.__pilote = true; window.__tirage = %s; __essai.h.x = 12.4; __essai.h.y = 12.2; window.__zoom = %s; __essai.avancer(0.3); __essai.lancerCristaux()' % (tirage, zoom))
    def ph(nom, sec, att=0.3):
        pg.evaluate('__essai.avancer(%f)' % sec); time.sleep(att); pg.screenshot(path='/tmp/s2/%s.png' % nom)
        print(nom, pg.evaluate('[__essai.vague.tc.toFixed(2), __essai.vague.t.toFixed(2), __essai.vague.tw.toFixed(2), JSON.stringify(__essai.cristaux().map(c=>c.etat)), __essai.vague.touche.toFixed(2), __essai.abrite(), __essai.peutVague(), __essai.peutCoup()]'))
    ph('01-taches', 1.2)
    ph('02-taches2', 0.6)
    for k, d in enumerate([0.55, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05]): ph('03-chute%d' % k, d, 0.2)
    ph('04-impact', 0.2)
    ph('05-impact2', 0.35)
    ph('06-plantes', 2.2)
    pg.evaluate('__essai.lancerVague()')
    ph('07-pied', 0.6)
    ph('08-frappe', 0.2)
    ph('09-fournaise', 1.0, 0.5)
    ph('10-lueur', 1.2, 0.5)
    ph('11-front', 0.8, 0.5)
    ph('12-front2', 0.8, 0.5)
    ph('13-feu', 1.2, 0.5)
    ph('14-feu2', 2.0, 0.5)
    ph('15-eteint', 2.2, 0.5)
    ph('16-brise', 1.4, 0.4)
    ph('17-brise2', 1.0, 0.4)
    ph('18-fin-coup', 0.42, 0.4)
    print('erreurs', err[:6]); b.close()
