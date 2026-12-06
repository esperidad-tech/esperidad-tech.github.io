# mort_vue.py <port> <sortie.jpg> <type> [type…] : la mort de chaque golem, image par image (une ligne par golem : juste avant, puis 0,1 s, 0,3 s, 0,6 s, 1 s, 1,6 s, 2,4 s, 3,4 s, 4,6 s après).
import time, sys, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
port, sortie, types = sys.argv[1], sys.argv[2], sys.argv[3:]
import os
MOMENTS = [0.1, 0.3, 0.6, 1.0, 1.6, 2.4, 3.4, 4.6]; ZOOM, W, H = [float(v) for v in os.environ.get('VUE', '1.5,330,260').split(',')]; W = int(W); H = int(H)   # (VUE=zoom,largeur,hauteur — le colosse : VUE=1,420,400)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    X, Y = 17.7, 6.6; lignes = []
    for typ in types:
        pg.evaluate("window.__zoom=%s; __essai.QUAL.depuis=-1e9; __pt.invincible(true); __pt.scene([%s,%s,0], [{t:'%s',x:%s,y:%s,fa:0}])" % (ZOOM, X, Y, typ, X - 3.2, Y - 0.6))
        pg.evaluate("__pt.ev('for(const g of G){g.dort=99;}')")
        for _ in range(20): pg.evaluate('__pt.pas(2); window.__T += 1000/30; window.V3TICK();')
        r = pg.evaluate("(()=>{const g=JEU.G[0]; const e=V3.ecran(g.x-JEU.DX, g.y, 0.8); return [e.x, e.y];})()")
        clip = {'x': max(0, min(1280 - W, r[0] - W / 2)), 'y': max(0, min(592 - H, r[1] - H * 0.7)), 'width': W, 'height': H}
        def photo(nom):
            im = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert('RGB'); ImageDraw.Draw(im).text((6, 4), nom, fill='yellow'); return im
        ims = [photo(typ + ' : avant')]; pg.evaluate("__pt.ev('tuer(G[0],\"dague\")')"); t = 0
        for m in MOMENTS:
            while t < m - 1e-6: pg.evaluate('__pt.pas(2); window.__T += 1000/30; window.V3TICK();'); t += 1 / 30
            ims.append(photo('%.1f s' % m))
        L = Image.new('RGB', (W * len(ims), H)); [L.paste(im, (i * W, 0)) for i, im in enumerate(ims)]; lignes.append(L)
        for _ in range(40): pg.evaluate('__pt.pas(2); window.__T += 1000/30; window.V3TICK();')
    S = Image.new('RGB', (lignes[0].width, H * len(lignes))); [S.paste(L, (0, i * H)) for i, L in enumerate(lignes)]
    S.save(sortie, quality=84); print('reste dans la scène :', pg.evaluate("__essai.rendu.info.memory.geometries"), 'formes ; erreurs', err[:3]); b.close()
