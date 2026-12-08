# La phase 3 seule : un film qui ne répond pas la première fois (comme un téléphone qui coince) → relu au bout de 15 s, la page finit prête.
import subprocess, time, os
from playwright.sync_api import sync_playwright
site = '/home/claude/esperidad-tech.github.io/jeu/maquettes/phase3-raban/jeu/site'
srv = subprocess.Popen(['python3', '-m', 'http.server', '8795', '-d', site], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402})
        err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        vus = {'n': 0}
        def bloquer(route):
            vus['n'] += 1
            if vus['n'] == 1: return   # (jamais de réponse)
            route.continue_()
        pg.route('**/corbeau-statue.mp4', bloquer)
        t0 = time.time(); pg.goto('http://localhost:8795/index.html')
        pg.evaluate("() => { const r = window.__p3.reglages; r.role = 'pisteur'; Monde.changerRole('pisteur'); }")
        der = None
        while time.time() - t0 < 120:
            d = pg.evaluate("() => [Math.round(Monde.progres() * 100), JSON.stringify(Monde.chargement())]")
            if d != der: print(round(time.time() - t0, 1), d[0], d[1][:220]); der = d
            if d[0] >= 100: break
            time.sleep(1)
        print('demandes du film bloqué :', vus['n'], '; erreurs :', err[:3])
        b.close()
finally: srv.terminate()
