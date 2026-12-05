import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5); pg.evaluate("__pt.invincible(false); __pt.figer(true); window.__vib=[]; const v0=navigator.vibrate&&navigator.vibrate.bind(navigator); navigator.vibrate=(m)=>{window.__vib.push(m);return true;}")
    pg.evaluate("__pt.scene([17,12.5,0], [{t:'chien',x:15.9,y:12.5,fa:0,cdS:99,cdM:99}])")
    pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;}')")
    r = pg.evaluate("""()=>{const out=[];let hp=JEU.P.hp;for(let k=0;k<60*7;k++){__pt.pas(1);__pt.ev('for(const g of G){g.cdS=99;g.cdM=99;}');if(JEU.P.hp!==hp){out.push([+(k/60).toFixed(2),JEU.P.hp-hp]);hp=JEU.P.hp;}}return {pertes:out,vie:hp,vibrations:window.__vib};}""")
    print(r); print('erreurs', err[:2]); b.close()
