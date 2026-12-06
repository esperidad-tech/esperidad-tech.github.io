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
    pg.evaluate('__pt.figer(true); __pt.invincible(true)')
    E = lambda s: pg.evaluate('__pt.ev(%s)' % json.dumps(s))
    def jouer(sec, pos):
        for k in range(int(round(sec * 6))): pg.evaluate('__pt.pas(10)'); E(pos)
    def photo(n): pg.evaluate('window.V3TICK()'); time.sleep(0.5); pg.evaluate('window.V3TICK()'); pg.screenshot(path='%s/%s.png' % (dos, n))
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];file=[];PH2.escT=999;PH2.vagueT=999;")
    print('console', E("[TP.cx,TP.cy,TP.cr,TP.ax,TP.ay]"))
    pos = "P.x=8;P.y=12;"; E(pos); jouer(0.6, pos); E("p2Crier();"); jouer(0.3, pos); photo('c1-crie')
    jouer(1.5, pos); photo('c2-proche')
    pos = "P.x=TP.cx+0.3;P.y=TP.cy;"; E(pos); jouer(0.6, pos); photo('c3-dessus')
    print(err[:4]); b.close()
