# essai_centre.py [photos|zone|tout] : la zone du CENTRE du coup de poing (Romain, 5 déc.) — photos image par image du coup (/tmp/v6/centre-NN.png),
# et la règle : dans la zone quand la colonne jaillit → touché ; ailleurs → rien.
import time, sys, os, json
from playwright.sync_api import sync_playwright
quoi = sys.argv[1] if len(sys.argv) > 1 else 'tout'; os.makedirs('/tmp/v6', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.on('response', lambda r: err.append('%d %s' % (r.status, r.url.split('/')[-1])) if r.status >= 400 else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1.5); print('zones', pg.evaluate('Object.keys(__essai.CP.zones)'))
    pg.evaluate('window.__pilote = true; __essai.avancer(0.3)')
    if quoi in ('photos', 'tout'):
        pg.evaluate("__essai.h.x = 3.2; __essai.h.y = 13.5; __essai.avancer(0.1); __essai.coupDePoing('centre')")
        Z = pg.evaluate('({ f: __essai.CP.Z.fissures, e: __essai.CP.Z.explosion, imp: 1.82 / __essai.armure.coup.timeScale })'); t = 0.0; n = 0
        vts = [-0.3, 0.1, 0.4, 0.8, 1.2, 1.5, 1.66, 1.75, 1.9, 2.0, 2.1, 2.2, 2.3, 2.45, 2.62, 2.8, 3.0, 3.2, 3.4, 3.6, 3.8, 3.95, 4.3]
        for vt in vts:
            cible = vt + (Z['imp'] - Z['f']); pas = round((cible - t) * 30)
            while pas > 0: k = min(6, pas); pg.evaluate('for (let i = 0; i < %d; i++) __essai.avancer(1/30)' % k); pas -= k; t += k / 30
            time.sleep(0.5); pg.screenshot(path='/tmp/v6/centre-%02d.png' % n); print('%2d  film %.2f s  (vidéo à %s)' % (n, vt, pg.evaluate('__essai.CP.Z.el.currentTime.toFixed(2)')), flush=True); n += 1
        pg.evaluate('for (let i = 0; i < 60; i++) __essai.avancer(1/30)')
    if quoi in ('zone', 'tout'):
        for (x, y) in [(10.4, 10.1), (10.6, 6.0), (8.2, 9.5), (12.6, 11.5), (10.5, 14.0), (3.5, 10.0), (17.5, 10.0), (6.0, 16.5), (15.0, 4.5), (10.5, 17.8)]:
            pg.evaluate("__essai.h.x = %f; __essai.h.y = %f; __essai.h.proj = null; __essai.vague.touche = 0; __essai.avancer(0.05); __essai.coupDePoing('centre')" % (x, y))
            dedans = pg.evaluate('__essai.dansZoneCoup(%f, %f)' % (x, y)); touche = False
            for k in range(70):
                pg.evaluate('__essai.avancer(0.1)')
                if pg.evaluate('__essai.vague.touche > 0 || __essai.h.proj != null'): touche = True
                if pg.evaluate('__essai.CP.t < 0') and k > 5: break
            print('centre', (x, y), 'dans la zone' if dedans else 'hors de la zone', '→', 'touché' if touche else 'rien', 'OK' if touche == dedans else '*** PAS COMME ATTENDU ***', flush=True)
            pg.evaluate('__essai.h.proj = null; __essai.avancer(1.5)')
    print('erreurs', err[:5]); b.close()
