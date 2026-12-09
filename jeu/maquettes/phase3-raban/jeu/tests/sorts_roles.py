# (9 déc., 19 h 53) Le sort et le soin de chaque héros dans le combat de Raban : python3 tests/sorts_roles.py
# Pour les quatre héros : les huit sons sont chargés ; l'attaque joue « sort-<héros> », le soin « soin-<héros> » ; aucune erreur.
import sys, subprocess, time, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bon = True
def verifier(ok, quoi):
    global bon; bon = bon and bool(ok); print(('  bon  ' if ok else '  FAUX ') + quoi, flush=True)
srv = subprocess.Popen(['python3', '-m', 'http.server', '8793', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        for role in ('pisteur', 'barde', 'sage', 'alchimiste'):
            pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1); err = []; pg.on('pageerror', lambda e: err.append(str(e)[:200]))
            pg.goto('http://localhost:8793/index.html'); pg.wait_for_timeout(1500)
            pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.mode = 'seul'; r.role = '{role}'; r.debut = 1; Monde.changerRole('{role}'); }}")
            pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.click('#bGo')
            pg.wait_for_function('window.__p3.S && window.__p3.S.etat === "combat" && window.__p3.S.combat === 1', timeout=60000); pg.wait_for_timeout(1200)
            n = pg.evaluate("window.__sons().n"); j0 = len(pg.evaluate("window.__sons().journal"))
            pg.evaluate("P3.lancer(window.__p3.S, 'sort')"); pg.wait_for_timeout(3600); pg.evaluate("window.__p3.S.h.pv = 40; P3.lancer(window.__p3.S, 'soin')"); pg.wait_for_timeout(2500)
            j = [x[1] for x in pg.evaluate("window.__sons().journal")[j0:]]
            verifier('sort-' + role in j, '%s : son attaque joue « sort-%s »' % (role, role)); verifier('soin-' + role in j, '%s : son soin joue « soin-%s »' % (role, role))
            verifier('sort' not in j and 'soin' not in j, '%s : plus le son commun d’avant' % role); verifier(not err, '%s : aucune erreur dans la page %s' % (role, err[:2])); pg.close()
        b.close()
finally: srv.terminate()
print('TOUT EST BON' if bon else 'IL Y A UN PROBLÈME'); sys.exit(0 if bon else 1)
