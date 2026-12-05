import time, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    pg.evaluate("__pt.invincible(true); __pt.scene([17,12.5,0], [{t:'dalle',x:11.5,y:12.8,fa:0},{t:'javelot',x:10.5,y:13.6,fa:0},{t:'chien',x:22,y:13,fa:3.14},{t:'dalle',x:21.5,y:15.5,fa:3.14}])")
    pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;}')"); time.sleep(3)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()'); pg.evaluate('__pt.figer(true)')
    vus = set()
    for f in range(60):
        pg.evaluate('__pt.pas(10); window.__T += 1000/6; window.V3TICK();')
        for e in pg.evaluate("JEU.G.map(g=>g.type+':'+g.etat+(g.type==='dalle'?(g.aDalle?'':'(sans dalle)'):''))"): vus.add(e)
        if f == 40: pg.evaluate("__pt.ev('for(const g of G)if(g.type===\"dalle\"){planterDalle(g);break;}')")
    pg.screenshot(path='/tmp/gol/pd/melange.png'); print(sorted(vus)); print('erreurs', err[:3]); b.close()
