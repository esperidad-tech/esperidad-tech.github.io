import time, sys, json, os
from playwright.sync_api import sync_playwright
from PIL import Image
port = sys.argv[1]; os.makedirs('/tmp/rod/etats', exist_ok=True)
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
    pg.evaluate("window.__zoom=1.7; __pt.invincible(true); __pt.scene([%s,%s,0], [{t:'chien',x:%s,y:%s,fa:0,cdS:99,cdM:99,cd:99}])" % (X, Y, X - 3.2, Y + 0.3))
    time.sleep(4)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    e = pg.evaluate('V3.ecran(JEU.P.x-JEU.DX-2.6, JEU.P.y, 0.8)'); clip = {'x': e['x'] - 330, 'y': e['y'] - 200, 'width': 660, 'height': 300}
    def avance(n): 
        for _ in range(n): pg.evaluate('__pt.pas(2); window.__T += 1000/30; window.V3TICK();')
    k = 0
    def photo(nom):
        global k; pg.screenshot(path='/tmp/rod/etats/%02d-%s.png' % (k, nom), clip=clip); k += 1
    avance(4)
    # le petit bond
    pg.evaluate("__pt.ev('const g=G[0];g.etat=\"bondit\";g.t=0;g.sx=g.x;g.sy=g.y;g.ex=g.x+1.2;g.ey=g.y;')"); avance(3); photo('bond'); avance(3); photo('bond'); avance(8)
    # touché
    pg.evaluate("__pt.ev('const g=G[0];g.cd=99;g.flash=1;')"); avance(2); photo('coup'); avance(4); photo('coup'); avance(10)
    # plaquage raté : il s'étale
    pg.evaluate("__pt.ev('const g=G[0];g.etat=\"etale\";g.t=0;')")
    for n in (2, 3, 6, 9, 8): avance(n); photo('etale')
    avance(8)
    # il meurt
    pg.evaluate("__pt.ev('tuer(G[0],\"dague\")')")
    for n in (3, 6, 8, 10, 10): avance(n); photo('mort')
    print('erreurs', err[:3]); b.close()
fs = sorted(os.listdir('/tmp/rod/etats')); S = Image.new('RGB', (660 * 5, 300 * 3), (20, 22, 28))
for i, f in enumerate(fs[:15]): S.paste(Image.open('/tmp/rod/etats/' + f).convert('RGB'), ((i % 5) * 660, (i // 5) * 300))
S.resize((1980, 540)).save('/tmp/rod/etats.jpg', quality=82); print(fs)
