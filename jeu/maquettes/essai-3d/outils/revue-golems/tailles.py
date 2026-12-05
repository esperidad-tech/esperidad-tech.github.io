import time, sys, json
from playwright.sync_api import sync_playwright
port, sortie, liste = sys.argv[1], sys.argv[2], sys.argv[3]; zoom = sys.argv[4] if len(sys.argv) > 4 else '1'; px, py = (sys.argv[5], sys.argv[6]) if len(sys.argv) > 6 else ('17', '12.5')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1.5); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    pg.evaluate("window.__zoom=%s; __pt.invincible(true); __pt.scene([%s,%s,0], [])" % (zoom, px, py)); time.sleep(4)
    print(pg.evaluate("__statues(%s)" % liste)); time.sleep(6)
    pg.screenshot(path=sortie); print('erreurs', err[:3]); b.close()
