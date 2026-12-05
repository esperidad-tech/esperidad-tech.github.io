import sys, json, subprocess, time, os
from playwright.sync_api import sync_playwright
ici = '/home/claude/src/brumeval/jeu/maquettes/essai-3d/outils/revue-golems'
liste = json.loads(sys.argv[1]); sortie = sys.argv[2]; cols = int(sys.argv[3]); T = int(sys.argv[4]); az = sys.argv[5] if len(sys.argv) > 5 else '0.6'
for l in liste:
    dst = os.path.join(ici, '_p_' + os.path.basename(l['url']))
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(l['url']): subprocess.run(['cp', l['url'], dst])
    l['url'] = '_p_' + os.path.basename(l['url'])
srv = subprocess.Popen(['python3', '-m', 'http.server', '8772'], cwd=ici, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        rows = (len(liste) + cols - 1) // cols; pg = b.new_page(viewport={'width': cols * T, 'height': rows * T}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto('http://localhost:8772/planche.html'); pg.wait_for_function('window.pret', timeout=30000)
        pg.evaluate('planche(%s, %d, %d, %s)' % (json.dumps(liste), cols, T, az)); pg.screenshot(path=sortie); print('ok', err[:2]); b.close()
finally: srv.terminate()
