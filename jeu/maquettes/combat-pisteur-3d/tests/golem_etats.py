# golem_etats.py <port> <type de golem> <sortie.jpg> : le golem dans la salle, image par image (il marche vers le Pisteur, charge, frappe…), puis sa mort
import time, sys, json, os
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
port, typ, sortie = sys.argv[1], sys.argv[2], sys.argv[3]; dist = float(sys.argv[4]) if len(sys.argv) > 4 else 5.5; N = int(sys.argv[5]) if len(sys.argv) > 5 else 16; pas = int(sys.argv[6]) if len(sys.argv) > 6 else 8
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    X, Y = 17.0, 12.5
    pg.evaluate("window.__zoom=1.5; __pt.invincible(true); __pt.scene([%s,%s,0], [{t:'%s',x:%s,y:%s,fa:0}])" % (X, Y, typ, X - dist, Y + 0.3))
    pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;}')"); time.sleep(4)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    e = pg.evaluate('V3.ecran(JEU.P.x-JEU.DX-2.2, JEU.P.y, 0.9)'); clip = {'x': e['x'] - 300, 'y': e['y'] - 190, 'width': 600, 'height': 300}
    ims = []; vus = []
    for f in range(N):
        for _ in range(pas): pg.evaluate('__pt.pas(2); window.__T += 1000/30; window.V3TICK();')
        et = pg.evaluate("(()=>{const g=JEU.G[0];return g?g.etat:'-'})()"); vus.append(et)
        im = Image.open(__import__('io').BytesIO(pg.screenshot(clip=clip))).convert('RGB'); ImageDraw.Draw(im).text((6, 4), '%s  %.1f s' % (et, (f + 1) * pas / 30), fill='yellow'); ims.append(im)
        if f == N - 3: pg.evaluate("__pt.ev('if(G[0])tuer(G[0],\"dague\")')")
    cols = 4; rows = (len(ims) + cols - 1) // cols; S = Image.new('RGB', (600 * cols, 300 * rows)); [S.paste(im, ((i % cols) * 600, (i // cols) * 300)) for i, im in enumerate(ims)]
    S.resize((1800, int(300 * rows * 0.75))).save(sortie, quality=82); print('états', vus); print('erreurs', err[:3]); b.close()
