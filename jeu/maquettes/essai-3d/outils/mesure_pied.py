import time, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(200):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.pied)'): break
        time.sleep(0.5)
    time.sleep(1)
    pg.evaluate('window.__pilote = true; window.__tirage = [[4,6],[9,4.5],[15.5,6],[6,11],[12.5,10],[17,13]]; __essai.h.x = 12.6; __essai.h.y = 11.4; __essai.avancer(0.3); __essai.lancerCristaux()')
    for k in range(12):
        pg.evaluate('__essai.avancer(0.5)')
        st = pg.evaluate('[__essai.vague.tc.toFixed(2), JSON.stringify(__essai.cristaux().map(c=>c.etat)), __essai.peutVague(), __essai.peutCoup()]')
        print(st)
        if st[2]: break
    pg.evaluate('__essai.lancerVague()')
    z = []
    for k in range(40):
        pg.evaluate('__essai.avancer(0.05)')
        z.append(pg.evaluate("(()=>{const m=__essai.armure.m, V=__essai.THREE.Vector3; const a=m.getObjectByName('LeftFoot').getWorldPosition(new V()), b=m.getObjectByName('RightFoot').getWorldPosition(new V()); return [+(a.z).toFixed(2), +(b.z).toFixed(2)]})()"))
    print('pieds (z gauche, droite) toutes les 0,05 s :', z)
    print(err[:5]); b.close()
