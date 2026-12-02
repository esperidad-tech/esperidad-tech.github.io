# essai_armure2.py [zoom] : la nouvelle armure en pièces rigides dans le jeu, de près — attente, parole, coup de poing, cristaux, vague ;
# photos /tmp/v6/<mouvement>-<n>.png ; dit aussi les erreurs de la page
import sys, time, os
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/v6', exist_ok=True); zoom = sys.argv[1] if len(sys.argv) > 1 else '2.4'; quoi = sys.argv[2].split(',') if len(sys.argv) > 2 else ['attente', 'parle', 'coup', 'cristaux', 'vague']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=4); err = []
    if os.environ.get('ARMURE'): pg.route('**/armure.json', lambda r: r.fulfill(path=os.environ['ARMURE'], content_type='application/json'))
    pre = os.environ.get('PRE', '')
    pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("window.__zoom = %s; choisir('barde')" % zoom)
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret)'): print('prêt', i / 2); break
        time.sleep(0.5)
    else: print('PAS PRÊT', err); b.close(); sys.exit()
    time.sleep(1.0)
    print('armure', pg.evaluate('[!!__essai.armure.m, (__essai.armure.suiveurs || []).length, __essai.armure.capes ? __essai.armure.capes.length : 0, __essai.armure.pieds ? __essai.armure.pieds.map(p => p.sommets.length) : null, __essai.armure.lampes.length]'))
    pg.evaluate('window.__pilote = true; __essai.h.x = 10.6; __essai.h.y = -5.6; __essai.avancer(0.5)')
    def photos(nom, n, pas):
        for k in range(n):
            pg.evaluate('for (let i = 0; i < %d; i++) __essai.avancer(%f)' % (max(1, round(pas * 30)), 1 / 30)); time.sleep(0.3); pg.screenshot(path='/tmp/v6/%s%s-%d.png' % (pre, nom, k), clip={'x': 335, 'y': 12, 'width': 170, 'height': 170})
    if 'attente' in quoi: photos('attente', 4, 0.7)
    if 'parle' in quoi: pg.evaluate('__essai.parleGrosbec()'); photos('parle', 8, 1.3)
    if 'coup' in quoi: pg.evaluate('for (let i = 0; i < 60; i++) __essai.avancer(1/30)'); print('coup', pg.evaluate('__essai.coupDePoing()')); photos('coup', 8, 0.5)
    if 'cristaux' in quoi: pg.evaluate('for (let i = 0; i < 240; i++) __essai.avancer(1/30)'); print('cristaux', pg.evaluate('__essai.lancerCristaux()')); photos('cristaux', 7, 0.5)
    if 'vague' in quoi: pg.evaluate('for (let i = 0; i < 30; i++) __essai.avancer(1/30)'); print('vague', pg.evaluate('__essai.lancerVague()')); photos('vague', 7, 0.45)
    print('erreurs', err[:6]); b.close()
