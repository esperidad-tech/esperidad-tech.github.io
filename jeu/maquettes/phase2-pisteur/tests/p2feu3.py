import time, sys, json
from playwright.sync_api import sync_playwright
port = sys.argv[1]; dos = sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}); err = []
    pg.on('pageerror', lambda e: err.append('ERR ' + str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.3)
    pg.evaluate('window.__p2seek=true; __pt.figer(true); __pt.invincible(true)')
    E = lambda s: pg.evaluate('__pt.ev(%s)' % json.dumps(s))
    pos = "P.x=TP.ax+5.5;P.y=9.5;P.ombre=false;"
    def jouer(sec):
        for k in range(int(round(sec * 6))): pg.evaluate('__pt.pas(10)'); E(pos)
    def photo(n): pg.evaluate('window.V3TICK()'); time.sleep(0.7); pg.evaluate('window.V3TICK()'); pg.screenshot(path='%s/%s.png' % (dos, n))
    E(pos + "PH2.vagueT=0.01;"); jouer(0.5)
    for tw in [2.3, 3.5, 5.0, 6.8]:
        jouer(tw - 1.0 - E("PH2.vg?PH2.vg.t:0")); photo('tw%.1f' % tw)
    print(err[:4]); b.close()
