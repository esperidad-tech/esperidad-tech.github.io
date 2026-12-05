# essai_centre_reel.py : le coup de poing du CENTRE en temps réel (la vidéo joue vraiment, comme sur un appareil) — elle part, elle avance,
# elle se termine, le jeu reprend ; puis un coup à gauche et un à droite, pour voir que rien n'a bougé là. Photos : /tmp/v6/reel-<cote>-N.png
import time, sys, os
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/v6', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.on('response', lambda r: err.append('%d %s' % (r.status, r.url.split('/')[-1])) if r.status >= 400 else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(2)
    for cote in ('centre', 'gauche', 'droite'):
        pg.evaluate("__essai.h.x = 3.2; __essai.h.y = 17.5; __essai.coupDePoing('%s')" % cote); t0 = time.time(); vu = []; n = 0; photo = [3.0, 4.6, 5.6]
        while time.time() - t0 < 60:
            s = pg.evaluate('({ t: __essai.CP.t, v: __essai.CP.Z.el.currentTime, p: __essai.CP.Z.el.paused, fin: __essai.CP.Z.el.ended, cote: __essai.CP.cote, rs: __essai.CP.Z.el.readyState })'); vu.append((time.time() - t0, s))
            if n < 3 and s['v'] > [0.9, 1.9, 2.7][n]: pg.screenshot(path='/tmp/v6/reel-%s-%d.png' % (cote, n)); n += 1
            if s['t'] < 0 and time.time() - t0 > 2: break
            time.sleep(0.08)
        parti = next((a for a, s in vu if s['v'] > 0.03), None); vmax = max(s['v'] for a, s in vu); fini = vu[-1][1]['t'] < 0
        print('%-7s (zone jouée : %s) : vidéo partie à %.2f s, allée jusqu\'à %.2f s, coup fini : %s (au bout de %.1f s), photos : %d' % (cote, vu[-1][1]['cote'], parti or -1, vmax, 'oui' if fini else '*** NON ***', vu[-1][0], n), flush=True)
        time.sleep(1.5)
    print('erreurs', err[:5]); b.close()
