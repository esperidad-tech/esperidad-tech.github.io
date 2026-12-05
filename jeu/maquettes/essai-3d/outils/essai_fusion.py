# essai_fusion.py : après une fusion avec l'autre conversation — la page se charge-t-elle avec le Barde (place de nuit) et avec le Pisteur (sa salle), sans erreur ?
import time, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    for qui in ('barde', 'pisteur'):
        pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
        pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:200]) if m.type == 'error' else None)
        pg.on('response', lambda r: err.append('%d %s' % (r.status, r.url.split('/')[-1])) if r.status >= 400 else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('%s')" % qui)
        for i in range(240):
            if pg.evaluate('!!(window.__essai&&window.__essai.pret)'): break
            time.sleep(0.5)
        time.sleep(1.5); pg.evaluate('window.__pilote = true; for (let i = 0; i < 20; i++) __essai.avancer(1/30)'); time.sleep(0.4)
        if qui == 'pisteur': pg.evaluate('__essai.frapper(); for (let i = 0; i < 20; i++) __essai.avancer(1/30); __essai.sauter && __essai.sauter(); for (let i = 0; i < 30; i++) __essai.avancer(1/30)')
        pg.screenshot(path='/tmp/v6/fusion-%s.png' % qui); print(qui, 'prêt' if pg.evaluate('!!__essai.pret') else 'PAS PRÊT', 'erreurs', err[:5]); pg.close()
    b.close()
