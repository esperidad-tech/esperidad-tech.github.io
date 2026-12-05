# essai_reflet.py [port] [préfixe] : deux cristaux de près pendant la vague et le bris, image par image (photos /tmp/v6/reflet-<préfixe><n>.png)
# — pour voir le reflet du feu sur le cristal (Romain, 5 déc.) et qu'il n'y a aucun saut de teinte quand il casse. Le port 8767 sert l'ancienne version.
import sys, time, os, json
from playwright.sync_api import sync_playwright
port = sys.argv[1] if len(sys.argv) > 1 else '8766'; pre = sys.argv[2] if len(sys.argv) > 2 else ''
TIR = [[9.0, 8.4], [12.6, 8.8], [3.0, 5.0], [17.5, 5.0], [4.0, 15.0], [17.0, 15.0]]
T = [1.0, 2.2, 2.8, 3.4, 4.2, 5.2, 6.6, 7.7, 8.3, 8.62, 8.70, 8.78, 9.0, 9.7, 10.4]   # (secondes depuis le lancer de la vague)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:%s/index.html' % port); pg.evaluate("window.__zoom = 2.0; choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.pied)'): break
        time.sleep(0.5)
    time.sleep(1.5)
    pg.evaluate('window.__pilote = true; window.__tirage = %s; __essai.h.x = 9.1; __essai.h.y = 10.4; __essai.avancer(0.3); __essai.lancerCristaux()' % json.dumps(TIR))
    for k in range(30): pg.evaluate('for (let i = 0; i < 8; i++) __essai.avancer(1/30)'); time.sleep(0.1)   # (les cristaux tombent et se plantent : 8 s de jeu)
    print('plantés', flush=True); print('  ', pg.evaluate('JSON.stringify(__essai.cristaux().map(c => c.etat))'), 'peut vague', pg.evaluate('__essai.peutVague()'))
    P = pg.evaluate('[[9.0, 8.4, 0], [12.6, 8.8, 0], [9.0, 8.4, 3.4], [12.6, 8.8, 3.4]].map(q => __essai.ecran(q[0], q[1], q[2]))')
    x0 = min(q['x'] for q in P) - 55; x1 = max(q['x'] for q in P) + 55; y0 = min(q['y'] for q in P) - 8; y1 = max(q['y'] for q in P) + 30
    clip = {'x': max(0, x0), 'y': max(0, y0), 'width': min(844, x1) - max(0, x0), 'height': min(390, y1) - max(0, y0)}; print('cadre', {k: round(v) for k, v in clip.items()})
    pg.screenshot(path='/tmp/v6/reflet-%s00.png' % pre, clip=clip)
    pg.evaluate('__essai.lancerVague()'); t = 0.0
    for n, cible in enumerate(T):
        pas = round((cible - t) * 30)
        while pas > 0: n8 = min(8, pas); pg.evaluate('for (let i = 0; i < %d; i++) __essai.avancer(1/30)' % n8); pas -= n8; t += n8 / 30
        time.sleep(0.45); pg.screenshot(path='/tmp/v6/reflet-%s%02d.png' % (pre, n + 1), clip=clip)
        print('%2d  T %.2f  tw %s  %s' % (n + 1, t, pg.evaluate('__essai.vague.tw.toFixed(2)'), pg.evaluate('JSON.stringify(__essai.cristaux().slice(0, 2).map(c => c.etat))')), flush=True)
    print('erreurs', err[:5]); b.close()
