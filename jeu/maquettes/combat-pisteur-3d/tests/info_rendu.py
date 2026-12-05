import time, sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5); pg.evaluate("__pt.invincible(true)")
    for nom, sc, vu in (('rien', "[]", 1), ('faucheur vu', "[{t:'faucheur',x:13,y:12.8,fa:0}]", 1), ('un rôdeur', "[{t:'chien',x:13,y:12.8,fa:0}]", 1), ('porte-dalle vu', "[{t:'dalle',x:13,y:12.8,fa:0}]", 1), ('porte-dalle PAS ENCORE VU (fantôme)', "[{t:'dalle',x:13,y:12.8,fa:0}]", 0), ('javelot vu', "[{t:'javelot',x:13,y:12.8,fa:0}]", 1), ('javelot pas encore vu', "[{t:'javelot',x:13,y:12.8,fa:0}]", 0)):
        pg.evaluate("__pt.figer(false); __pt.scene([17,12.5,0], %s)" % sc)
        if vu: pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;g.vuMaint=true;}')")
        time.sleep(2.5); pg.evaluate("__pt.figer(true)"); time.sleep(0.5)
        r = pg.evaluate("""()=>{const R=__essai.rendu; R.info.autoReset=true; const i=R.info; const g=JEU.G[0]; return {appels:i.render.calls, triangles:i.render.triangles, programmes:i.programs?i.programs.length:-1, textures:i.memory.textures, vu:g?[g.vuMaint,g.jamaisVu]:null};}""")
        print(nom, r)
    print('erreurs', err[:2]); b.close()
