# Photos d'écran de la phase 3 contre Raban (navigateur sans écran). python3 tests/voir.py [debut=1|2] [role] [secondes...]
import sys, subprocess, time, json, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
debut = int(sys.argv[1]) if len(sys.argv) > 1 else 2
role = sys.argv[2] if len(sys.argv) > 2 else 'barde'
temps = [float(x) for x in sys.argv[3:]] or [3, 12, 30]
srv = subprocess.Popen(['python3', '-m', 'http.server', '8790', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1.5)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto('http://localhost:8790/index.html'); pg.wait_for_timeout(2500)
        pg.screenshot(path='/tmp/p3-menu.png')
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.debut = {debut}; r.mode = 'seul'; r.role = '{role}'; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.click('#bGo')
        t0 = time.time()
        pg.wait_for_function('window.Monde && (Monde.pret.tout || Monde.pret.erreur)', timeout=240000)
        print('chargé en', round(time.time() - t0, 1), 's', pg.evaluate('Monde.pret.erreur || "ok"'))
        for t in temps:
            pg.evaluate(f"() => {{ const S = window.__p3.S; }}")
            while pg.evaluate('window.__p3.S ? window.__p3.S.reel : 0') < t: pg.wait_for_timeout(250)
            pg.screenshot(path=f'/tmp/p3-{int(t)}.png')
            print(t, json.dumps(pg.evaluate("() => { const S = window.__p3.S; return {etat: S.etat, combat: S.combat, T: +S.T.toFixed(1), pv: S.h.pv, ips: window.__p3.ips, x: +S.h.x.toFixed(1), y: +S.h.y.toFixed(1)}; }")))
        print('\n'.join(msgs[-25:]))
        b.close()
finally:
    srv.terminate()
