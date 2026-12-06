# golem_vu.py <port> <type> <sortie.jpg> [distance 6] [images 16] [pas 6] [code à lancer au départ] : le golem suivi de près, image par image
# (pour ceux qui restent loin : javelot, mortier…). Le code de départ est lancé dans les règles du jeu (ex. "G[0].cdS=0").
# Pour un très grand (le colosse) : VUE=zoom,largeur,hauteur,part de la hauteur au-dessus de ses pieds — ex. VUE=1,560,480,0.8
import time, sys, json, os, io
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
port, typ, sortie = sys.argv[1], sys.argv[2], sys.argv[3]; dist = float(sys.argv[4]) if len(sys.argv) > 4 else 6; N = int(sys.argv[5]) if len(sys.argv) > 5 else 16; pas = int(sys.argv[6]) if len(sys.argv) > 6 else 6
code = sys.argv[7] if len(sys.argv) > 7 else ''; tuer = N - 3
ZOOM, LW, LH, ANC = [float(v) for v in os.environ.get('VUE', '1.5,440,300,0.567').split(',')]; LW = int(LW); LH = int(LH)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    X, Y = 19.0, 12.6
    pg.evaluate("window.__zoom=%s; __essai.QUAL.depuis=-1e9; __pt.invincible(true); __pt.scene([%s,%s,0], [{t:'%s',x:%s,y:%s,fa:0}])" % (ZOOM, X, Y, typ, X - dist, Y + 0.2))
    pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;}%s')" % code.replace("'", "\\'")); time.sleep(1.5)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    ims = []; vus = []
    for f in range(N):
        for _ in range(pas): pg.evaluate('__pt.pas(2); window.__T += 1000/30; window.V3TICK();')
        r = pg.evaluate("(()=>{const g=JEU.G[0]; if(!g) return null; const e=V3.ecran(g.x-JEU.DX, g.y, 1.0); return [g.etat, e.x, e.y];})()")
        et = r[0] if r else '-'; vus.append(et)
        if r: clip = {'x': max(0, min(1280 - LW, r[1] - LW / 2)), 'y': max(0, min(592 - LH, r[2] - LH * ANC)), 'width': LW, 'height': LH}
        im = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert('RGB'); ImageDraw.Draw(im).text((6, 4), '%s  %.1f s' % (et, (f + 1) * pas / 30), fill='yellow'); ims.append(im)
        if f == tuer: pg.evaluate("__pt.ev('if(G[0])tuer(G[0],\"dague\")')")
    cols = 4; rows = (len(ims) + cols - 1) // cols; S = Image.new('RGB', (LW * cols, LH * rows)); [S.paste(im, ((i % cols) * LW, (i // cols) * LH)) for i, im in enumerate(ims)]
    S.save(sortie, quality=82); print('états', vus); print('erreurs', err[:3]); b.close()
