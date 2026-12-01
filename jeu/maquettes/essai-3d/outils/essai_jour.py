# essai_jour.py : la place de jour (sans personnage) dans la lumière du coup de poing — photos avant l'impact et juste après
import time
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
    pg.evaluate("window.__pilote = true; __essai.h.x = 6; __essai.h.y = 13; __essai.avancer(0.3); __essai.coupDePoing('droite')")
    for nom, d in (('avant', 1.9), ('impact', 0.35), ('apres', 0.3), ('apres2', 0.5)):
        pg.evaluate('__essai.avancer(%f)' % d); time.sleep(0.4); pg.screenshot(path='/tmp/jour2/coup-%s.png' % nom)
        print(nom, pg.evaluate('[__essai.CP.t.toFixed(2), __essai.fondU.jourA.value.toFixed(2), __essai.fondU.jourR.value.toFixed(0)]'))
    print(err[:5]); b.close()
