import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(200):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.pied)'): break
        time.sleep(0.5)
    time.sleep(1)
    pg.evaluate("window.__pilote = true; __essai.h.x = 12.4; __essai.h.y = 12.2; __essai.avancer(0.3); document.getElementById('bEnchaine').click()")
    avant = None
    for k in range(200):
        pg.evaluate('__essai.avancer(0.1)')
        st = pg.evaluate("[(__essai.vague.tc).toFixed(1), (__essai.vague.t).toFixed(1), __essai.cristaux().map(c=>c.etat[0]).join(''), __essai.CP.t.toFixed(2), ['bCristaux','bVague','bCoup','bEnchaine'].map(i=>document.getElementById(i).classList.contains('fait')?'-':'+').join('')]")
        s = str(st[2:])
        if s != avant: print(round((k+1)*0.1,1), st); avant = s
        if float(st[3]) > 1.0: break
    print('erreurs', err[:5]); b.close()
