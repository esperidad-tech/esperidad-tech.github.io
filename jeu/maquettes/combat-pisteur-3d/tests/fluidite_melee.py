import time, sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1); err = []; pg.on('pageerror', lambda e: err.append('PAGE ' + str(e))); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' and 'stylesheet' not in m.text and '404' not in m.text else None)
    pg.on('response', lambda r: print('404', r.url.split('/')[-1]) if r.status == 404 else None)
    pg.goto('http://localhost:8770/index.html')
    for i in range(300):
        if pg.evaluate("!!window.V3PRET && !!window.SOL3 && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(1.0); pg.evaluate("__pt.invincible(true); __essai.QUAL.depuis=-1e9; __essai.rendu.setPixelRatio(0.5)")
    prog0 = pg.evaluate("__essai.rendu.info.programs.length")
    pg.evaluate("__pt.scene([17,12.5,0], [{t:'dalle',x:13,y:12.8,fa:0},{t:'javelot',x:10,y:11,fa:0},{t:'chien',x:21,y:14,fa:3.1},{t:'mortier',x:11,y:6,fa:0},{t:'faucheur',x:22,y:11,fa:3.1},{t:'belier',x:9,y:14,fa:0},{t:'repare',x:23,y:9,fa:3},{t:'cuirasse',x:24,y:13,fa:3},{t:'colosse',x:14,y:5,fa:1.5}])")
    pg.evaluate("__pt.ev('for(const g of G){g.mode=\"chasse\";g.voit=true;g.rem=1;g.su={x:P.x,y:P.y};g.suT=tReel;g.reagit=0;g.jamaisVu=true;}')")
    vus = set(); maxtri = 0
    for k in range(40):
        time.sleep(1.0)
        r = pg.evaluate("""()=>{const E=__essai,i=E.rendu.info; return {prog:i.programs.length, tri:i.render.triangles, calls:i.render.calls, et:JEU.G.map(g=>g.type+':'+g.etat), javs:JEU.javs.length, obus:JEU.obus.length, dalles:JEU.OBS.filter(o=>o.plantee||o.k==='dalle').length, ips:E.ips};}""")
        vus |= set(r['et']); maxtri = max(maxtri, r['tri'])
        if k == 8: pg.evaluate("__pt.cmd && __pt.appui && 0"); pg.keyboard.press('o') if False else None
        if k in (5, 20): pg.evaluate("__pt.ev('alerte[0]=1;alerte[1]=1;')") if False else None
        if k % 8 == 0: print(k, r['prog'], r['tri'], r['calls'], 'javs', r['javs'], 'obus', r['obus'], 'dalles', r['dalles'], 'ips', r['ips'])
    print('programmes au départ', prog0, '→ à la fin', pg.evaluate("__essai.rendu.info.programs.length"), '; triangles max', maxtri)
    print('états vus', sorted(vus))
    seen = set()
    for e in err:
        if e[:160] not in seen: seen.add(e[:160]); print('ERR', e[:500])
    b.close()
