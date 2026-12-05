import time, sys, json
from playwright.sync_api import sync_playwright
prefixe = sys.argv[1]
SC = {
 'centre': ("[17,12.5,0]", "[{t:'dalle',x:14.5,y:12.8,fa:0},{t:'javelot',x:13,y:10.5,fa:0},{t:'chien',x:19,y:14,fa:3.1},{t:'chien',x:15.5,y:14.6,fa:0},{t:'faucheur',x:19.5,y:11,fa:3.1}]"),
 'cristal': ("[9.2,15.2,0]", "[{t:'dalle',x:11.5,y:15.5,fa:3.1},{t:'chien',x:7.5,y:13.6,fa:1.5},{t:'chien',x:10.5,y:17.3,fa:3.1}]"),
 'torche': ("[24.5,19.2,0]", "[{t:'faucheur',x:22,y:18.6,fa:0},{t:'chien',x:26.5,y:18.5,fa:3.1}]"),
 'mur': ("[2.2,10.4,0]", "[{t:'chien',x:4.5,y:10.4,fa:3.1},{t:'dalle',x:3.5,y:7.6,fa:1.5}]"),
 'fond': ("[23,7.6,0]", "[{t:'javelot',x:20.5,y:7.2,fa:0},{t:'chien',x:25,y:9,fa:3.1},{t:'colosse',x:19,y:5,fa:0}]"),
}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click("#btnGo", force=True); time.sleep(0.5); pg.evaluate("__pt.invincible(true)"); pg.evaluate("__essai.QUAL.depuis=-1e9")
    for nom, (pos, sc) in SC.items():
        pg.evaluate("__pt.figer(false); __pt.scene(%s, %s)" % (pos, sc))
        pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;g.vuMaint=true;g.sonne=99;}')")
        time.sleep(4.0); pg.evaluate("__pt.figer(true)"); time.sleep(1.2)
        pg.screenshot(path='/tmp/perf/%s_%s.png' % (prefixe, nom))
        print(nom, pg.evaluate("[__essai.ips, __essai.QUAL.pr, __essai.rendu.info.render.calls, __essai.rendu.info.render.triangles]"))
    print(err[:3]); b.close()
