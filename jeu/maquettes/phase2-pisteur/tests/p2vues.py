import time, sys, json
from playwright.sync_api import sync_playwright
from PIL import Image
port = sys.argv[1]; dos = sys.argv[2]; W_, H_ = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1280, 592)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': W_, 'height': H_}); err = []
    pg.on('pageerror', lambda e: err.append('ERR ' + str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.3)
    pg.evaluate('__pt.figer(true); __pt.invincible(true)')
    E = lambda s: pg.evaluate('__pt.ev(%s)' % json.dumps(s))
    def jouer(sec, garder=None, img=True):
        for k in range(int(sec * 6)):
            pg.evaluate('__pt.pas(10)')
            if garder: E(garder)
        pg.evaluate('window.V3TICK()')
    def photo(n): pg.evaluate('window.V3TICK()'); pg.screenshot(path='%s/%s.png' % (dos, n))
    jouer(0.5); photo('1-depart')
    E("P.x=TP.gx+2.5;P.y=6.2;P.fa=-Math.PI/2;P.ombre=false;"); jouer(6, "P.x=TP.gx+2.5;P.y=6.2;"); photo('2-grosbec-aura')
    E("P.x=TP.cx;P.y=TP.cy;p2Crier();"); jouer(1, "P.x=TP.cx;P.y=TP.cy;"); E("p2Taper(PH2.sym[0])"); photo('3-console')
    E("p2Taper(PH2.sym[1]);p2Taper(PH2.sym[2]);for(const g of G){g.etat='mort';g.t=9;}G=[];file=[];")
    E("P.x=ARMD.x+0.6;P.y=ARMD.y+ARMD.r+0.8;P.fa=-Math.PI/2;"); jouer(1.2, "P.x=ARMD.x+0.6;P.y=ARMD.y+ARMD.r+0.8;P.fa=-2.0;")
    E("__pt.appui(1)"); jouer(0.3); E("__pt.appui(1)"); jouer(0.4); photo('4-frappe')
    E("ARMD.hp=10;__pt.appui(1)"); jouer(1.0); photo('5-code-du-pisteur')
    jouer(11); E("P.x=TP.ax+4;P.y=12.5;PH2.vagueT=2.7;"); jouer(1.5, "P.x=TP.ax+4;P.y=12.5;"); photo("6-cache-toi")
    jouer(2.5, "P.x=TP.ax+4;P.y=12.5;"); photo("7-vague")
    E("PH2.vg=null;PH2.orbeT=0.01;"); jouer(1.2); E("P.x=PH2.orbe?PH2.orbe.x+1.5:P.x;P.y=PH2.orbe?PH2.orbe.y+1.2:P.y;"); jouer(0.6); photo('8-orbe')
    E("if(PH2.orbe){P.x=PH2.orbe.x;P.y=PH2.orbe.y;}"); jouer(0.4); E("P.x=TP.lo[0]+3;P.y=TP.lo[1]-0.5;"); jouer(0.5, "P.x=TP.lo[0]+3;P.y=TP.lo[1]-0.5;"); photo('9-orbe-portee')
    E("__pt.suivant();PH2.danseT=0.01;P.x=TP.ax-2;P.y=11.5;"); jouer(3.5, "P.x=TP.ax-2;P.y=11.5;"); photo('10-anneaux')
    E("P.hp=1;"); pg.evaluate('__pt.invincible(false)'); E("blesserP(30,{nom:'t'})"); jouer(2); photo('11-a-terre')
    print('erreurs', err[:5]); b.close()
