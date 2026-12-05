import time, sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5); pg.evaluate("__pt.invincible(true); __essai.QUAL.depuis=-1e9")
    print('SOL3', pg.evaluate("Object.keys(SOL3).join(',')"))
    # (coordonnées du jeu : x de la salle + 2)
    pts = {'ancien tas (14.78, 6.41)': (14.78, 6.41), 'jardinière gauche (10.18, 19.38)': (10.18, 19.38), 'jardinière droite (25.14, 19.27)': (25.14, 19.27), 'autre tas, à gauche (7.25, 12.18)': (7.25, 12.18), 'caisse (12.3, 17.8)': (12.32, 17.85)}
    for n, (x, y) in pts.items():
        print(n, pg.evaluate("(a)=>{const r={}; for(const k in SOL3){ if(typeof SOL3[k]==='function' && SOL3[k].length<=3){ try{ r[k]=SOL3[k](a[0],a[1]); }catch(e){} } } return r;}", [x, y]))
    for k, (pos, sc) in enumerate([("[15.2,7.2,0]", "[{t:'chien',x:14.2,y:6.2,fa:0}]"), ("[10.2,19.3,0]", "[{t:'chien',x:11.2,y:19.3,fa:3.1},{t:'dalle',x:9.0,y:19.2,fa:0}]"), ("[25.2,19.2,0]", "[]")]):
        pg.evaluate("__pt.figer(false); __pt.scene(%s, %s)" % (pos, sc)); 
        pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;g.vuMaint=true;g.sonne=99;}')")
        time.sleep(3.5); pg.evaluate("__pt.figer(true)"); time.sleep(1.0)
        print(pos, pg.evaluate("[JEU.P.x, JEU.P.y].map(v=>+v.toFixed(2))"), pg.evaluate("JEU.G.map(g=>[g.type,+g.x.toFixed(2),+g.y.toFixed(2)])"))
        e = pg.evaluate('V3.ecran(JEU.P.x-JEU.DX, JEU.P.y, 0.6)')
        pg.screenshot(path='/tmp/perf/marche_%d.png' % k, clip={'x': max(0, e['x'] - 200), 'y': max(0, e['y'] - 130), 'width': 400, 'height': 240})
    print(err[:3]); b.close()
