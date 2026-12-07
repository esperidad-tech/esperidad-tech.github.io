# (v9) Le cristal dans WebKit (le moteur de Safari / de l'iPhone), iPhone 16 Pro couché : aucune erreur, des photos. python3 tests/webkit_cristal.py [prisonnier|autre]
import sys, subprocess, time, json, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qui = sys.argv[1] if len(sys.argv) > 1 else 'prisonnier'
srv = subprocess.Popen(['python3', '-m', 'http.server', '8795', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.webkit.launch()
        ctx = b.new_context(viewport={'width': 874, 'height': 402}, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto("http://localhost:8795/index.html"); pg.wait_for_timeout(3000)
        info = pg.evaluate("() => { const c = P3.suite(7).cristaux[0]; return {p: c.prisonnier, roles: P3.ROLES}; }")
        role = info['p'] if qui == 'prisonnier' else [r for r in info['roles'] if r != info['p']][0]
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.debut = 2; r.mode = 'seul'; r.role = '{role}'; Monde.changerRole('{role}'); }}")
        pg.tap(f'#roles button[data-r="{role}"]'); pg.tap('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000)
        pg.evaluate("() => { window.__N = Date.now; Date.now = () => 6; }"); pg.tap('#bGo')
        pg.wait_for_function('window.Monde && Monde.pret.tout && window.__p3.S', timeout=240000); pg.evaluate("() => { Date.now = window.__N; }")
        c = pg.evaluate("() => { const S = window.__p3.S, c = S.su.cristaux[0]; P3.allerC2(S, c.t0 - 1); S.attente = 0; window.__p3.caler(); return {t0: c.t0, p: c.piques[0], casse: c.casse}; }")
        for nom, t in [('dedans', c['t0'] + 3), ('annonce', c['p']['tA'] + 2.5), ('frappe', c['p']['tI'] + 0.2)]:
            pg.wait_for_function(f'window.__p3.S.T >= {t}', timeout=120000, polling=50)
            pg.screenshot(path=f'/tmp/wk-cristal-{qui}-{nom}.png'); print(nom, pg.evaluate("() => { const S = window.__p3.S; return [+S.T.toFixed(1), S.h.prison, S.h.pv, window.__p3.ips]; }"))
        if qui == 'prisonnier':   # mode seul : toucher le quart qui s'allume le crie aux robots
            pg.wait_for_function(f"window.__p3.S.T >= {c['p']['tA'] + 0.3}", timeout=60000)
        err = [m for m in msgs if 'ERREUR' in m]
        print('erreurs :', len(err)); print('\n'.join(err[:10]))
        b.close()
finally:
    srv.terminate()
