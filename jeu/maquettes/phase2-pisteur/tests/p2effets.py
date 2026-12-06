import time, sys, json
from playwright.sync_api import sync_playwright
port = sys.argv[1]; dos = sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}); err = []
    pg.on('pageerror', lambda e: err.append('ERR ' + str(e)))
    pg.on('console', lambda m: err.append('LOG ' + m.text) if m.type == 'error' else None)
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.3)
    pg.evaluate('window.__p2seek=true; __pt.figer(true); __pt.invincible(true)')
    E = lambda s: pg.evaluate('__pt.ev(%s)' % json.dumps(s))
    def jouer(sec, garder=None):
        for k in range(int(sec * 6)):
            pg.evaluate('__pt.pas(10)')
            if garder: E(garder)
        pg.evaluate('window.V3TICK()')
    def photo(n): pg.evaluate('window.V3TICK()'); time.sleep(0.6); pg.evaluate('window.V3TICK()'); pg.screenshot(path='%s/%s.png' % (dos, n))
    jouer(4)   # (une escouade entre)
    pos = "P.x=TP.ax+5.5;P.y=9.5;P.ombre=false;"
    E(pos + "PH2.vagueT=2.7;"); jouer(1.2, pos); photo('1-preavis-abris')
    print('golems', E("G.filter(g=>vivant(g)).map(g=>[g.type,+g.x.toFixed(1),+g.y.toFixed(1),g.abri?[+g.abri.x.toFixed(1),+g.abri.y.toFixed(1)]:null])"))
    jouer(1.6, pos); photo('2-feu-jaillit')
    jouer(1.2, pos); photo('3-nappe')
    jouer(1.2, pos); photo('4-nappe-pleine')
    print('golems', E("G.filter(g=>vivant(g)).map(g=>[g.type,g.hp,abrite(g.x,g.y),g.feuPris||0])"), 'P', E("[P.hp,PH2.vg&&PH2.vg.pris]"))
    jouer(2.2, pos); photo('5-feu-s-eteint')
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];file=[];PH2.escT=999;PH2.vagueT=999;PH2.tT=0;PH2.sym=null;")
    E("P.x=TP.ax+6;P.y=14;"); jouer(0.5, "P.x=TP.ax+6;P.y=14;"); E("p2Crier();"); jouer(0.4, "P.x=TP.ax+6;P.y=14;"); photo('6-code-crie'); print('feu?', pg.evaluate("[document.getElementById('p2feu').className, !!PH2.vg, PH2.avert, PH2.vagueT]"))
    jouer(1.5, "P.x=TP.ax+6;P.y=14;"); photo('7-console-guide')
    E("P.x=TP.ax+14;P.y=12;"); jouer(1.0, "P.x=TP.ax+14;P.y=12;"); photo('8-console-hors-ecran')
    E("__pt.suivant();__pt.suivant();"); jouer(1)
    E("for(const g of G){g.etat='mort';g.t=9;}G=[];file=[];PH2.escT=999;PH2.danseT=0.01;P.x=TP.ax-2;P.y=15;")
    jouer(0.9, "P.x=TP.ax-2;P.y=15;"); photo('9-danse-alerte')
    jouer(0.6, "P.x=TP.ax-2;P.y=15;"); photo('10-danse-eclat')
    E("P.x=TP.ax-8;P.y=8;"); jouer(0.5, "P.x=TP.ax-8;P.y=8;"); photo('11-braseros')
    print('erreurs', err[:8]); b.close()
