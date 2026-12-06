# tailles.py <port> <sortie.jpg> [zoom 1] : la photo des tailles — le Pisteur au milieu, les neuf golems du jeu autour de lui, immobiles, de face.
# (Ce sont les vrais golems du jeu, éclairés par les lampes de la salle ; le jeu est figé.)
import time, sys, json
from playwright.sync_api import sync_playwright
port, sortie = sys.argv[1], sys.argv[2]; zoom = sys.argv[3] if len(sys.argv) > 3 else '1.4'
X, Y = 17.7, 6.3   # (le grand sol libre du haut de la salle)
PLACES = [('mortier', -6.4, -1.8), ('cuirasse', -3.4, -1.8), ('colosse', 0.1, -1.8), ('faucheur', 3.8, -1.8), ('javelot', 6.3, -1.8),   # derrière : les grands
          ('repare', -4.9, 0), ('dalle', -2.1, 0), ('chien', 2.0, 0), ('belier', 5.0, 0)]                                                 # devant, à côté du Pisteur
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1.5); err = []; pg.on('pageerror', lambda e: err.append(str(e)))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(0.5)
    gol = [{'t': t, 'x': X + dx, 'y': Y + dy, 'fa': 1.5708} for t, dx, dy in PLACES]
    pg.evaluate("window.__zoom=%s; __essai.QUAL.depuis=-1e9; __pt.invincible(true); __pt.scene([%s,%s,0], %s)" % (zoom, X, Y, json.dumps(gol)))
    pg.evaluate("__pt.ev('for(const g of G){g.etat=\"normal\";g.t=0;g.fa=g.reg=g.regC=Math.PI/2;g.bouge=false;}')"); pg.evaluate('__pt.figer(true)'); time.sleep(0.3)
    pg.evaluate('(()=>{let T=performance.now();window.__T=T;performance.now=()=>window.__T;})()')
    for _ in range(45): pg.evaluate('window.__T += 1000/30; window.V3TICK();')
    print(pg.evaluate("JSON.stringify(JEU.G.map(g=>[g.type, g.etat, +g.x.toFixed(1), +g.y.toFixed(1)]))"))
    pg.screenshot(path=sortie); print('erreurs', err[:3]); b.close()
