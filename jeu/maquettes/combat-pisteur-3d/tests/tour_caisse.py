import time, sys, json
from playwright.sync_api import sync_playwright
PS = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [[12.0, 19.1], [13.0, 19.2], [11.9, 18.95], [10.8, 18.0], [12.2, 16.8], [13.9, 18.0], [11.35, 18.6]]
CH = [[10.8, 17.6], [12.2, 16.4], [14.1, 17.8], [16, 15], [12.6, 19.2]]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5); pg.evaluate("__pt.invincible(true); __pt.figer(true)")
    for P in PS:
        ok = pg.evaluate("SOL3.marche(%f-JEU.DX,%f)" % (P[0], P[1]))
        ligne = 'Pisteur en (%.2f, %.2f)%s :' % (P[0], P[1], '' if ok else ' [PAS une place du Pisteur]')
        for c in CH:
            if abs(c[0] - P[0]) + abs(c[1] - P[1]) < 1.2: continue
            pg.evaluate("__pt.scene([%f,%f,0], [{t:'chien',x:%f,y:%f,fa:0,cdS:99,cdM:99}])" % (P[0], P[1], c[0], c[1]))
            pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;}')")
            r = pg.evaluate("""()=>{let dmin=99,mordu=0,hp0=JEU.P.hp; for(let k=0;k<80;k++){__pt.pas(6); __pt.ev('for(const g of G){g.cdS=99;g.cdM=99;g.voit=true;g.rem=1;}'); const g=JEU.G[0]; if(!g)break; const d=Math.hypot(g.x-JEU.P.x,g.y-JEU.P.y); dmin=Math.min(dmin,d); if(g.etat==='base')mordu++; }
                const g=JEU.G[0]; return [+dmin.toFixed(2), mordu, g?+g.x.toFixed(2):0, g?+g.y.toFixed(2):0, g?g.etat:'?'];}""")
            ligne += '  chien parti de (%.1f,%.1f) → au plus près %.2f, %s, finit en (%.2f, %.2f)' % (c[0], c[1], r[0], 'MORD' if r[1] else 'ne mord PAS', r[2], r[3])
        print(ligne)
    print('erreurs', err[:3]); b.close()
