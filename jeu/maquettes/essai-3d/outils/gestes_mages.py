# gestes_mages.py [sage|alchimiste] : pour chaque geste de sort du Sage et de l'Alchimiste (glace, feu, soin), le moment où la main lâche le sort
# (la main la plus rapide au plus vite ; pour boire, la main la plus près de la tête) — ce sont les nombres de GESTES_MAGE dans src/main.js.
import time, sys, json, math
from playwright.sync_api import sync_playwright
qui = sys.argv[1:] or ['sage', 'alchimiste']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    for q in qui:
        pg = b.new_page(viewport={'width': 640, 'height': 320}); err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('%s')" % q)
        for i in range(200):
            if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.OS().RightHand)'): break
            time.sleep(0.5)
        pg.evaluate('window.__pilote = true')
        for n in ('glace', 'feu', 'soin'):
            pts = pg.evaluate("""(n => { const E = __essai, d = E.poser(n, 0).duree, R = []; for (let k = 0; k / 30 <= d + 1e-6; k++) { E.poser(n, k / 30); R.push([k / 30, E.osM(['RightHand', 'LeftHand', 'Head', 'Hips'])]); } return R; })('%s')""" % n)
            d = pts[-1][0]; vit = []
            for i in range(1, len(pts)):
                t, a = pts[i]; _, b0 = pts[i - 1]
                v = max(math.dist(a['RightHand'], b0['RightHand']), math.dist(a['LeftHand'], b0['LeftHand'])) * 30
                pres = min(math.dist(a['RightHand'], a['Head']), math.dist(a['LeftHand'], a['Head']))
                avant = max(a['RightHand'][2], a['LeftHand'][2]) - a['Hips'][2]
                vit.append((t, v, pres, avant))
            tv = max(vit, key=lambda r: r[1]); tp = min(vit, key=lambda r: r[2]); ta = max(vit, key=lambda r: r[3])
            print('%-10s %-5s durée %.2f s ; main la plus en avant à %.2f s (%.2f)' % (q, n, d, ta[0], ta[3]), flush=True)
            print('%-10s %-5s durée %.2f s ; main la plus rapide à %.2f s (%.1f /s) ; main la plus près de la tête à %.2f s (%.2f)' % (q, n, d, tv[0], tv[1], tp[0], tp[2]), flush=True)
        if err: print('erreurs', err[:3])
        pg.close()
    b.close()
