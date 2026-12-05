import time, sys, json, math, os
from playwright.sync_api import sync_playwright
from PIL import Image
port, pref = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 90
os.makedirs(os.path.dirname(pref), exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    X, Y = 17.0, 12.5
    pg.evaluate("window.__zoom=1.7; __pt.invincible(true); __pt.scene([%s,%s,0], [{t:'chien',x:%s,y:%s,fa:0,cdS:99,cdM:99}])" % (X, Y, X - 6.5, Y + 0.3))
    pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;}')")
    time.sleep(5)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    e = pg.evaluate('V3.ecran(JEU.P.x-JEU.DX-2.6, JEU.P.y, 0.8)'); clip = {'x': e['x'] - 330, 'y': e['y'] - 200, 'width': 660, 'height': 300}
    for f in range(N):
        pg.evaluate('__pt.pas(2); window.__T += 1000/30; window.V3TICK();')
        pg.screenshot(path='%s%03d.png' % (pref, f), clip=clip)
        if f % 15 == 0: print(f, pg.evaluate("G.length?[G[0].etat,+G[0].x.toFixed(2),+G[0].y.toFixed(2)]:null" if False else "(()=>{const g=JEU.G[0];return g?[g.etat,+g.x.toFixed(2)]:null})()"))
    print('erreurs', err[:3]); b.close()
