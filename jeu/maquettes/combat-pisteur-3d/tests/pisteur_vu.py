# pisteur_vu.py <port> <sortie.jpg> : le Pisteur de près — à découvert, dans l'ombre (sa silhouette violette), pendant une embuscade, pendant un coup de dague.
import time, sys, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
port, sortie = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1.5); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    X, Y = 19.0, 12.6
    pg.evaluate("window.__zoom=2; __essai.QUAL.depuis=-1e9; __pt.invincible(true); __pt.scene([%s,%s,0], [{t:'dalle',x:%s,y:%s,fa:3.14}])" % (X, Y, X - 3.0, Y))
    pg.evaluate("__pt.ev('for(const g of G){g.hp=g.max=900;g.dort=9;}')"); time.sleep(1.0)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    ims = []
    def avance(n):
        for _ in range(n): pg.evaluate('__pt.pas(2); window.__T += 1000/30; window.V3TICK();')
    def photo(nom):
        r = pg.evaluate("(()=>{const e=V3.ecran(JEU.P.x-JEU.DX, JEU.P.y, 0.9); return [e.x, e.y, JEU.P.etat];})()")
        clip = {'x': max(0, min(1280 - 400, r[0] - 200)), 'y': max(0, min(592 - 300, r[1] - 160)), 'width': 400, 'height': 300}
        im = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert('RGB'); ImageDraw.Draw(im).text((8, 6), nom + ' (' + r[2] + ')', fill='yellow'); ims.append(im)
    avance(10); photo('à découvert')
    pg.evaluate("__pt.ev('P.ombre=true;P.fondu=1;')"); avance(30); photo("dans l'ombre")
    pg.evaluate("__pt.ev('lancer(1)')"); avance(3); photo('embuscade 0,1 s'); avance(3); photo('embuscade 0,2 s'); avance(4); photo('embuscade 0,33 s')
    avance(30); pg.evaluate("__pt.ev('lancer(1)')"); avance(3); photo('dague 0,1 s'); avance(4); photo('dague 0,23 s'); avance(40); photo('après')
    w, h = ims[0].size; S = Image.new('RGB', (w * 4, h * 2)); [S.paste(im, ((i % 4) * w, (i // 4) * h)) for i, im in enumerate(ims)]
    S.save(sortie, quality=84); print('erreurs', err[:3]); b.close()
