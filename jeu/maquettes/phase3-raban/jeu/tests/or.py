# (v6) la partie à viser, dorée : photos de Raban avec chaque partie (la tablette qui a l'info) — python3 tests/or.py → /tmp/or-*.png
import subprocess, time, os, json
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
srv = subprocess.Popen(['python3', '-m', 'http.server', '8796', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto('http://localhost:8796/index.html'); pg.wait_for_timeout(1500)
        role = 'sage'
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.mode = 'seul'; r.role = '{role}'; r.debut = 3; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.click('#bGo')
        pg.wait_for_function('window.__p3.S && window.__p3.S.etat === "combat" && window.__p3.S.combat === 2', timeout=60000)
        pg.evaluate('() => { window.__p3.fige = true; const S = window.__p3.S; S.h.pv = 100; S.h.mort = 0; }')
        for i, nom in [(4, 'jambeG'), (3, 'brasD'), (0, 'tete'), (1, 'torse'), (-1, 'rien')]:
            pg.evaluate(f"() => {{ window.P3.partMontree = () => ({i} >= 0 ? {{val: {i}}} : null); const S = window.__p3.S; for (let k = 0; k < 24; k++) {{ S.h.pv = 100; S.h.mort = 0; window.__p3.etape(1 / 24); }} }}")
            pg.wait_for_timeout(300); pg.screenshot(path=f'/tmp/or-{nom}.png')
        print('\n'.join(m for m in msgs if 'GL Driver' not in m and 'preconnect' not in m)[-3000:])
        b.close()
finally:
    srv.terminate()
