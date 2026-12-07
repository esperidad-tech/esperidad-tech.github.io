# La page dans WebKit (le moteur de Safari / de l'iPhone), en iPhone 16 Pro couché. python3 tests/webkit.py [debut] [role] [portrait]
import sys, subprocess, time, json, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
debut = int(sys.argv[1]) if len(sys.argv) > 1 else 2
role = sys.argv[2] if len(sys.argv) > 2 else 'barde'
vp = {'width': 402, 'height': 874} if len(sys.argv) > 3 else {'width': 874, 'height': 402}
srv = subprocess.Popen(['python3', '-m', 'http.server', '8794', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.webkit.launch()
        ctx = b.new_context(viewport=vp, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto("http://localhost:8794/index.html"); pg.wait_for_timeout(4000); print("progrès menu", pg.evaluate("Monde.progres()"), pg.evaluate("JSON.stringify(Monde.pret)"))
        pg.screenshot(path='/tmp/wk-menu.png')
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.debut = {debut}; r.mode = 'seul'; r.role = '{role}'; Monde.changerRole('{role}'); }}")
        pg.tap(f'#roles button[data-r="{role}"]'); pg.tap('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.tap('#bGo')
        pg.wait_for_function('window.Monde && (Monde.pret.tout || Monde.pret.erreur)', timeout=240000)
        pg.wait_for_timeout(5000); pg.screenshot(path='/tmp/wk-jeu.png')
        print(json.dumps(pg.evaluate("() => ({pret: Monde.pret, W: innerWidth, H: innerHeight, dpr: devicePixelRatio, c3: [document.getElementById('c3').width, document.getElementById('c3').height], gl: (() => { const g = Monde._.R.getContext(); return [g.drawingBufferWidth, g.drawingBufferHeight, g.getParameter(g.MAX_TEXTURE_SIZE)]; })(), PL: Monde.PL()})")))
        print('\n'.join(msgs[-20:]))
        b.close()
finally:
    srv.terminate()
