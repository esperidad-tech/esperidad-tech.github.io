# essai_roches.py : la pluie de rochers (7 déc. ; Romain, 15 h 29 : « je veux vraiment qu'il fasse écrouler le plafond et qu'il y en ait plein
# partout, que ça soit difficile à éviter […] on se prend 60 d'un coup […] une animation où on tombe au sol »). Photos dans captures/roches-7dec/,
# et ce qui arrive au héros qui ne bouge pas (sa vie, sonné ou non, l'état des rochers).
import time, sys, os
os.makedirs('captures/roches-7dec', exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.on('response', lambda r: err.append('%d %s' % (r.status, r.url.split('/')[-1])) if r.status >= 400 else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup&&window.__essai.ROC.tex)'): break
        time.sleep(0.5)
    time.sleep(2); E('window.__pilote = true; __essai.avancer(0.3); __essai.h.x = 10.6; __essai.h.y = 11; __essai.h.vie = 100')
    E('__essai.lancerCristaux()'); print('rochers :', E('__essai.ROC.liste.length'), flush=True)
    t = 0; vu = []
    for cible in [1.3, 2.5, 3.1, 3.25, 3.5, 4.0, 4.6, 5.6, 6.6]:
        while t < cible - 1e-6: E('__essai.avancer(1/30)'); t += 1 / 30
        time.sleep(0.4); pg.screenshot(path='captures/roches-7dec/roches-%.1f.jpg' % cible)
        s = E("({ vie: Math.round(__essai.h.vie), et: +(__essai.h.etourdi || 0).toFixed(2), etats: __essai.ROC.liste.reduce((a, R) => (a[R.etat] = (a[R.etat] || 0) + 1, a), {}) })"); print(cible, s, flush=True)
    print('erreurs', err[:6]); b.close()
