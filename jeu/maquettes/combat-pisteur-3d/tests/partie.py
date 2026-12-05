import time, sys
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}); err = []; pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append('console ' + m.text) if m.type == 'error' else None)
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(1); pg.evaluate("__pt.invincible(true)")
    # la partie telle qu'elle démarre (vague 1), à pas fixes : 30 s de jeu, une photo toutes les 6 s ; le Pisteur marche vers la droite un moment
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)')
    ims = []; etats = set()
    for k in range(5):
        for f in range(36):
            pg.evaluate('__pt.pas(10); window.__T += 1000/6; window.V3TICK();')
            for e in pg.evaluate("JEU.G.map(g=>g.type+':'+g.etat)"): etats.add(e)
        pg.screenshot(path='/tmp/rod/partie%d.png' % k); ims.append(Image.open('/tmp/rod/partie%d.png' % k).convert('RGB').resize((640, 296)))
    S = Image.new('RGB', (640 * 3, 296 * 2)); [S.paste(im, ((i % 3) * 640, (i // 3) * 296)) for i, im in enumerate(ims)]; S.save('/tmp/rod/partie.jpg', quality=80)
    print('états vus', sorted(etats)); print('vague', pg.evaluate("__pt.etat()")); print('erreurs', err[:4]); b.close()
