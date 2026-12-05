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
    for k, pos in enumerate(["[10.2,17.6,0]", "[7.3,13.0,0]", "[21.0,18.6,0]", "[15,12,0]"]):
        pg.evaluate("__pt.figer(false); __pt.scene(%s, [])" % pos); time.sleep(3.5); pg.evaluate("__pt.figer(true)"); time.sleep(1.0)
        e = pg.evaluate('V3.ecran(JEU.P.x-JEU.DX, JEU.P.y, 0.6)')
        pg.screenshot(path='/tmp/perf/ombre_%d.png' % k, clip={'x': max(0, e['x'] - 150), 'y': max(0, e['y'] - 110), 'width': 300, 'height': 200})
        print(pos, pg.evaluate("__essai.salle.proj.map(P=>[+P.l.shadow.intensity.toFixed(2), P.O&&P.O.l?P.O.x:0])"), pg.evaluate("__essai.salle.recepteurs[0].visible"))
    print(err[:3]); b.close()
