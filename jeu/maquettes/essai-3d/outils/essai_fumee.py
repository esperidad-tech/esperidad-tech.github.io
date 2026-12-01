# essai_fumee.py : après la fusion — le Barde (cristaux, vague, coup) et le Pisteur se lancent sans erreur
import time, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    for qui in ('pisteur', 'barde'):
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1); err = []
        pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('%s')" % qui)
        for i in range(200):
            if pg.evaluate('!!(window.__essai&&window.__essai.pret)'): break
            time.sleep(0.5)
        time.sleep(2)
        pg.evaluate('window.__pilote = true; __essai.avancer(0.5)'); time.sleep(0.5); pg.screenshot(path='/tmp/s2/fumee-%s.png' % qui)
        if qui == 'barde':
            for i in range(60):
                if pg.evaluate('!!(__essai.vague.pret && __essai.armure.pied && __essai.CP.zones)'): break
                time.sleep(0.5)
            pg.evaluate("window.__tirage = [[4,6],[9,4.5],[15.5,6],[6,11],[12.5,10],[17,13]]; __essai.h.x = 12.4; __essai.h.y = 12.2; __essai.lancerCristaux(); __essai.avancer(5.0)")
            print('cristaux', pg.evaluate("[__essai.cristaux().map(c=>c.etat[0]).join(''), __essai.peutVague(), __essai.peutCoup()]"))
            pg.evaluate("__essai.lancerVague(); __essai.avancer(5.0)"); time.sleep(0.5); pg.screenshot(path='/tmp/s2/fumee-vague.png')
            print('vague', pg.evaluate("[__essai.vague.tw.toFixed(2), __essai.abrite(), __essai.vague.touche.toFixed(2)]"))
            pg.evaluate("__essai.avancer(7.2)"); print('fin', pg.evaluate("[__essai.cristaux().length, __essai.peutCoup(), __essai.peutCristaux()]"))
            pg.evaluate("__essai.h.x = 16; __essai.h.y = 9; __essai.coupDePoing('droite'); __essai.avancer(2.6)"); time.sleep(0.5); pg.screenshot(path='/tmp/s2/coup-droite.png')
            print('coup droit, héros dans sa zone rouge :', pg.evaluate("[__essai.CP.t.toFixed(2), __essai.h.proj != null || __essai.vague.touche > 0]"))
        print(qui, 'erreurs', err[:5]); pg.close()
    b.close()
