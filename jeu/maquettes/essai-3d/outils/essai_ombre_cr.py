# essai_ombre_cr.py [port] [préfixe] : l'ombre qui annonce un cristal, à sa pleine taille, puis le cratère une fois le cristal au sol (Romain, 5 déc. :
# l'ombre doit dépasser légèrement le cratère). Photos /tmp/v6/<préfixe>-ombre.png et -cratere.png
import time, sys, os
from playwright.sync_api import sync_playwright
port = sys.argv[1] if len(sys.argv) > 1 else '8766'; pre = sys.argv[2] if len(sys.argv) > 2 else 'apres'; os.makedirs('/tmp/v6', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:%s/index.html' % port); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret)'): break
        time.sleep(0.5)
    time.sleep(1); pg.evaluate('window.__pilote = true; window.__tirage = [[4,6],[9,4.5],[15.5,6],[6,11],[12.5,10],[17,13]]; __essai.h.x = 10.4; __essai.h.y = 16.5; __essai.avancer(0.3); __essai.lancerCristaux()')
    # on avance par petits pas ; photo quand la première ombre est à sa pleine taille (juste avant qu'un cristal tombe), puis quand tous sont plantés
    fait = False
    for k in range(120):
        pg.evaluate('__essai.avancer(0.05)'); et = pg.evaluate('__essai.cristaux().map(c => c.etat)')
        if not fait and any(e == 'chute' for e in et): time.sleep(0.4); pg.screenshot(path='/tmp/v6/%s-ombre.png' % pre); fait = True; print('ombres', et, flush=True)
        if all(e == 'plante' for e in et): break
    time.sleep(0.5); pg.screenshot(path='/tmp/v6/%s-cratere.png' % pre); print('cratères', et, 'erreurs', err[:4]); b.close()
