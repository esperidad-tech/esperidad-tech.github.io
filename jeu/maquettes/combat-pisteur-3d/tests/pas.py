# (9 déc., 12 h 57) Les bruits de pas du Pisteur, dans la vraie page (phase 1 : ce dossier ; phase 2 : phase2-pisteur).
#   python3 -m http.server 8795 -d site &      puis      python3 tests/pas.py 8795
# Il court (une flèche tenue, 7 s par côté) : ses pieds se posent (PAS_PISTEUR.poses monte), les quatre vrais pas sont chargés et joués ; il s'arrête :
# plus aucun pas ; aucune erreur dans la page.
import time, sys
from playwright.sync_api import sync_playwright
port = sys.argv[1]; bon = True
def verifier(ok, quoi):
    global bon; bon = bon and bool(ok); print(('  bon  ' if ok else '  FAUX ') + quoi, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1280, 'height': 592}, device_scale_factor=1); err = []; pg.on('pageerror', lambda e: err.append(str(e)[:300]))
    pg.goto('http://localhost:%s/index.html' % port)
    for i in range(400):
        if pg.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled"): break
        time.sleep(0.5)
    pg.click('#btnGo', force=True); time.sleep(1.5)
    pg.evaluate("__pt.invincible && __pt.invincible(true)")
    lire = lambda: pg.evaluate("() => { const L = window.__essai.loco; return {poses: PAS_PISTEUR.poses, joues: PAS_PISTEUR.joues, charges: PAS_PISTEUR.charges, allure: L.allure, v: +L.v.toFixed(2), tc: +L.tc.toFixed(2), x: +JEU.P.x.toFixed(2)}; }")
    a = lire(); print('  au départ', a)
    for touche in ('ArrowRight', 'ArrowDown', 'ArrowLeft', 'ArrowUp'):   # (un mur l'arrête vite : on essaie les quatre côtés, jusqu'à avoir assez de pas)
        pg.keyboard.down(touche); time.sleep(7); c = lire(); pg.keyboard.up(touche); print('  après 7 s de', touche, c); time.sleep(0.4)
        if c['poses'] - a['poses'] >= 4 and c['joues'] - a['joues'] >= 2: break
    verifier(c['poses'] - a['poses'] >= 2, 'il court : ses pieds se posent (%d)' % (c['poses'] - a['poses']))
    verifier(c['charges'] == 4, 'les quatre vrais pas sont chargés (%d)' % c['charges'])
    verifier(c['joues'] - a['joues'] >= 2, 'et joués (%d)' % (c['joues'] - a['joues']))
    time.sleep(2.5); d = lire(); time.sleep(2.5); e = lire(); print("  à l'arrêt", e)
    verifier(e['poses'] == d['poses'], "à l'arrêt : plus aucun pas")
    verifier(not err, 'aucune erreur dans la page' + (' : ' + ' | '.join(err)[:500] if err else ''))
    b.close()
print('TOUT EST BON' if bon else 'IL Y A UN PROBLÈME'); sys.exit(0 if bon else 1)
