import time, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}); err = []
    pg.on('pageerror', lambda e: err.append('ERR ' + str(e))); pg.on('console', lambda m: err.append(m.text[:150]) if m.type == 'error' else None)
    pg.goto('http://localhost:8780/index.html')
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.mouse.click(400, 300); pg.click('#btnGo', force=True); time.sleep(4)
    E = lambda s: pg.evaluate('__pt.ev(%s)' % json.dumps(s))
    print('contexte', pg.evaluate("window.P2AC&&window.P2AC.state"), 'chargés', pg.evaluate("__p2.DEHORS.charges"), '/', pg.evaluate("__p2.DEHORS.total"))
    pg.evaluate('window.__p2seek=true; __pt.figer(true); __pt.invincible(true)')
    E("PH2.hor=PH2.part.vagues[0].cristaux-0.1;")
    for k in range(40): pg.evaluate('__pt.pas(10)')
    print('joués', pg.evaluate("__p2.DEHORS.JOUES.slice()"))
    print(err[:5]); b.close()
