# (v9) Photos d'écran du cristal (navigateur sans écran) : l'enlèvement, ce que voit le prisonnier (le quart qui s'allume, les facettes),
# le piqué du corbeau, la frappe, le cristal qui éclate, Raban qui revient.
#   python3 tests/cristal.py [prisonnier|autre] [numéro du cristal 0..3] [dossier des photos]
import sys, subprocess, time, json, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
qui = sys.argv[1] if len(sys.argv) > 1 else 'prisonnier'
n = int(sys.argv[2]) if len(sys.argv) > 2 else 0
sortie = sys.argv[3] if len(sys.argv) > 3 else '/tmp/p3-cristal'
os.makedirs(sortie, exist_ok=True)
srv = subprocess.Popen(['python3', '-m', 'http.server', '8791', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1.5)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto('http://localhost:8791/index.html'); pg.wait_for_timeout(1500)
        # le héros : le prisonnier de ce cristal, ou un autre (partie en mode seul : graine fixée)
        info = pg.evaluate(f"() => {{ const su = P3.suite(7); const c = su.cristaux[{n}]; return {{p: c.prisonnier, roles: P3.ROLES}}; }}")
        role = info['p'] if qui == 'prisonnier' else [r for r in info['roles'] if r != info['p']][0]
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.debut = 2; r.mode = 'seul'; r.role = '{role}'; r.eclairs2 = 0; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]')
        pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000)
        pg.evaluate("() => { window.__N = Date.now; Date.now = () => 6; }")   # (la graine du mode seul vient de Date.now : on la fixe → partie 7)
        pg.click('#bGo')
        pg.wait_for_function('window.Monde && Monde.pret.tout && window.__p3.S', timeout=240000)
        pg.evaluate("() => { Date.now = window.__N; }")
        c = pg.evaluate(f"() => {{ const S = window.__p3.S; const c = S.su.cristaux[{n}]; P3.allerC2(S, c.t0 - 2.5); S.attente = 0; window.__p3.caler(); return {{partie: S.partie, moi: S.moi, t0: c.t0, tenu: c.tenu, casse: c.casse, fin: c.fin, piques: c.piques, prisonnier: c.prisonnier}}; }}")
        print('partie', c['partie'], 'moi', c['moi'], 'prisonnier', c['prisonnier'])
        p0 = c['piques'][0]; pd = [q for q in c['piques'] if len(q['quarts']) > 1]
        moments = [('1-enlevement', c['t0'] + 1.0), ('2-tenu', c['tenu'] + 0.8), ('2b-ferme', c['t0'] + 5.0), ('3-annonce', p0['tA'] + 2.5), ('4-pique', p0['tI'] - 0.15), ('5-frappe', p0['tI'] + 0.25)]
        if pd: moments += [('6-double-annonce', pd[0]['tA'] + 2.0), ('7-double-frappe', pd[0]['tI'] + 0.2)]
        moments += [('8-fissures', c['casse'] - 2.5), ('9-eclats', c['casse'] + 0.2), ('10-retour', c['fin'] - 0.5), ('11-apres', c['fin'] + 1.5)]
        pg.evaluate("() => { window.__p3.fige = true; }")   # (on avance le temps à la main : chaque photo au bon moment)
        for nom, t in moments:
            pg.evaluate(f"() => {{ const S = window.__p3.S; while (S.T < {t}) {{ P3.pas(S, 0.05, null); }} for (let i = 0; i < 4; i++) window.__p3.etape(0.004); }}")
            pg.wait_for_timeout(120)
            pg.screenshot(path=f'{sortie}/{qui}-{nom}.png')
            print(nom, json.dumps(pg.evaluate("() => { const S = window.__p3.S; return {T: +S.T.toFixed(2), pv: S.h.pv, prison: S.h.prison, x: +S.h.x.toFixed(1), y: +S.h.y.toFixed(1), boss: S.boss, ips: window.__p3.ips, raban: Monde.presenceRaban()}; }")))
        print('\n'.join([m for m in msgs if 'ERREUR' in m or 'error' in m][-15:]))
        b.close()
finally:
    srv.terminate()
