# Photos d'une grosse zone (annonce, éruption, frappe) et d'une méga attaque. python3 tests/zone.py [role]
import sys, subprocess, time, json, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
role = sys.argv[1] if len(sys.argv) > 1 else 'sage'
srv = subprocess.Popen(['python3', '-m', 'http.server', '8791', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1.5)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.on('response', lambda r: msgs.append('404 ' + r.url) if r.status == 404 else None)
        pg.goto('http://localhost:8791/index.html'); pg.wait_for_timeout(2000)
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.debut = 3; r.mode = 'seul'; r.role = '{role}'; r.eclairs2 = 0; r.debut = 3; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.click('#bGo')
        pg.wait_for_function('window.Monde && (Monde.pret.tout || Monde.pret.erreur)', timeout=240000)
        z = pg.evaluate("() => { const S = window.__p3.S; const z = S.su.zones.filter(q => q.tI > S.T + 7)[0]; const m = S.su.megas.filter(q => q.tI > S.T + 3 && (q.cible === S.moi))[0]; return {T: S.T, zone: z, mega: m}; }")
        print(json.dumps(z))
        tI = z['zone']['tI']; lieu = z['zone']['lieu']
        def attendre(T):
            while pg.evaluate('window.__p3.S.T') < T: pg.wait_for_timeout(60)
        def ici(nom):
            pg.screenshot(path=f'/tmp/z-{nom}.png'); print(nom, pg.evaluate('() => ({T: +window.__p3.S.T.toFixed(2), vis: Monde._.JAIL.filter(m => m.visible).length, vt: Monde._.VIDJ.map(v => +v.currentTime.toFixed(2)), pv: window.__p3.S.h.pv})'))
        pg.evaluate('() => { const S = window.__p3.S; S.h.mort = 0; S.h.pv = 100; }')
        attendre(tI - 3.2); ici('annonce')
        pg.evaluate(f"() => {{ const S = window.__p3.S, l = window.__p3.P3.REG.lieux[{lieu}]; S.h.x = l.x - 0.3; S.h.y = l.y + (l.r || 0.5) + 0.5; }}")
        attendre(tI - 0.6); ici('eruption')
        attendre(tI + 0.15); ici('frappe')
        attendre(tI + 1.0); ici('apres')
        if z['mega']:
            attendre(z['mega']['tI'] - 0.1); pg.evaluate('() => window.__p3.P3.bouclier(window.__p3.S)'); attendre(z['mega']['tI'] + 0.2); pg.screenshot(path='/tmp/z-mega.png'); print('mega')
        print('\n'.join(m for m in msgs if 'GL Driver' not in m)[-2000:])
        b.close()
finally:
    srv.terminate()
