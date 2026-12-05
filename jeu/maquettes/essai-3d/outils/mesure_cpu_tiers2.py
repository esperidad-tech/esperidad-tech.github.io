# mesure_cpu_tiers2.py : le travail du processeur pour une image pendant le deuxième tiers (comme mesure_cpu.py : calcul du jeu + préparation
# du dessin, processeur ralenti ×6 ; il faut rester sous 41,7 ms pour 24 images par seconde)
import sys, time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1024, 'height': 768}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(200):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.peutMain())'): break
        time.sleep(0.5)
    time.sleep(1.5)
    pg.evaluate('window.__pilote = true; __essai.h.x = 12.6; __essai.h.y = 11.4; __essai.avancer(0.3)')
    cdp = pg.context.new_cdp_session(pg)
    mes = """(() => { const E = __essai, r = E.rendu, gl = r.getContext(); let tj = 0, tr = 0; const n = 20;
      for (let k = 0; k < n; k++) { gl.finish(); const a = performance.now(); E.etape(1/60, 300 + k / 60); const b = performance.now(); r.render(E.scene, E.cam); const c = performance.now(); tj += b - a; tr += c - b; }
      return [+(tj / n).toFixed(1), +(tr / n).toFixed(1), r.info.render.calls, r.info.render.triangles]; })()"""
    for scene, prep in [('repos', ''), ('main levée', "__essai.lancerMain('glace'); __essai.avancer(1.0)"), ('givre', "__essai.avancer(3.0)"), ('givre + note', "__essai.lancer('feu'); __essai.avancer(3.4)"),
                        ('contré', "__essai.avancer(1.25)"), ('pierre + orbe', "__essai.avancer(2.5); __essai.lancerMain('feu'); __essai.lancerOrbe('or'); __essai.avancer(3.0)"),
                        ('pierre + cristaux', "window.__tirage = [[4,6],[9,4.5],[15.5,6],[6,11],[12.5,10],[17,13]]; __essai.lancerCristaux(); __essai.avancer(2.6)")]:
        if prep: pg.evaluate(prep)
        for rate in (1, 6):
            cdp.send('Emulation.setCPUThrottlingRate', {'rate': rate}); j, r, ap, tri = pg.evaluate(mes); cdp.send('Emulation.setCPUThrottlingRate', {'rate': 1})
            print('%-18s processeur ÷%d : calcul du jeu %5.1f ms + préparation du dessin %5.1f ms = %5.1f ms ; %d dessins, %d triangles' % (scene, rate, j, r, j + r, ap, tri))
    print(err); b.close()
