import time, sys, os
from playwright.sync_api import sync_playwright
port, pref = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]); os.makedirs(os.path.dirname(pref), exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    pg.evaluate("window.__zoom=1.6; __pt.invincible(true); __pt.scene([15.6,19.4,0], [])"); time.sleep(4)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    e = pg.evaluate('V3.ecran(JEU.P.x-JEU.DX, JEU.P.y+1.2, 0.8)'); clip = {'x': max(0, e['x'] - 330), 'y': max(0, min(592 - 300, e['y'] - 150)), 'width': 660, 'height': 300}
    for f in range(N):
        pg.evaluate('__pt.pas(4); window.__T += 1000/15; window.V3TICK();'); pg.screenshot(path='%s%03d.png' % (pref, f), clip=clip)
    print('erreurs', err[:3]); b.close()
