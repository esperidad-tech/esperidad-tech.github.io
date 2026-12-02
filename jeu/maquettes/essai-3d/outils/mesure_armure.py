# mesure_armure.py : le travail du processeur par image, au repos, processeur ralenti ×6 — médiane de 80 images, pour comparer deux armures
# (ARMURE=fichier pour en servir une autre ; SANS=capes pour couper le tissu ; SANS=pieds pour ne pas tenir les pieds)
import sys, time, os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1024, 'height': 768}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    if os.environ.get('ARMURE'): pg.route('**/armure.json', lambda r: r.fulfill(path=os.environ['ARMURE'], content_type='application/json'))
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(200):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret)'): break
        time.sleep(0.5)
    time.sleep(1.5)
    pg.evaluate('window.__pilote = true; __essai.h.x = 12.6; __essai.h.y = 11.4; __essai.avancer(0.3)')
    sans = os.environ.get('SANS', '')
    if 'capes' in sans: pg.evaluate('(__essai.armure.capes || []).forEach(c => c.mesh.visible = false); __essai.armure.capes = null')
    if 'pieds' in sans: pg.evaluate('__essai.armure.pieds = null')
    cdp = pg.context.new_cdp_session(pg)
    mes = """(() => { const E = __essai, r = E.rendu, gl = r.getContext(); const J = [], R = []; const n = 80;
      for (let k = 0; k < n; k++) { gl.finish(); const a = performance.now(); E.etape(1/60, 300 + k / 60); const b = performance.now(); r.render(E.scene, E.cam); const c = performance.now(); J.push(b - a); R.push(c - b); }
      const med = a => a.sort((x, y) => x - y)[a.length >> 1]; return [+med(J).toFixed(1), +med(R).toFixed(1), r.info.render.calls, r.info.render.triangles]; })()"""
    pg.evaluate(mes)
    for essai in range(3):
        cdp.send('Emulation.setCPUThrottlingRate', {'rate': 6}); j, r, appels, tri = pg.evaluate(mes); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
        print('repos ÷6 : jeu %5.1f ms + dessin %5.1f ms = %5.1f ms ; %d dessins, %d triangles' % (j, r, j + r, appels, tri))
    print(err); b.close()
