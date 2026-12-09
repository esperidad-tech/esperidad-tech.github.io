# (9 déc., 12 h 57) Les bruits de pas de la phase 3 : mon héros au niveau de la phase 2, les autres très bas.
# python3 tests/pas.py [role]   → pour chaque héros, les moments où ses pieds se posent (marche, course) ; puis, en vrai temps, mon héros
# court (touche « d ») : des pas « moi » ; à l'arrêt : plus aucun ; les amis qui bougent : des pas « autres », sept fois moins forts.
import sys, subprocess, time, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
role = sys.argv[1] if len(sys.argv) > 1 else 'sage'
srv = subprocess.Popen(['python3', '-m', 'http.server', '8794', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1); bon = True
def verifier(ok, quoi):
    global bon; bon = bon and ok; print(('  bon  ' if ok else '  FAUX ') + quoi)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto('http://localhost:8794/index.html'); pg.wait_for_timeout(1500)
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.mode = 'seul'; r.role = '{role}'; r.debut = 1; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.click('#bGo')
        pg.wait_for_function('window.__p3.S && window.__p3.S.etat === "combat" && window.__p3.S.combat === 1', timeout=60000)
        pg.wait_for_timeout(1500)
        poses = pg.evaluate("""() => { const M = Monde._, o = {}; for (const r in M.persos) o[r] = {marche: M.posesDe(M.persos[r], 'marche').map(x => +x.toFixed(2)), course: M.posesDe(M.persos[r], 'course').map(x => +x.toFixed(2)),
          dm: +M.persos[r].act.marche.getClip().duration.toFixed(2), dc: +M.persos[r].act.course.getClip().duration.toFixed(2)};
          for (const n in M.village) o['v-' + n] = {marche: M.posesDe(M.village[n], 'marche').length, course: M.posesDe(M.village[n], 'course').length}; return o; }""")
        for r, v in poses.items(): print(' ', r, v)
        verifier(all(len(v['course']) == 2 and len(v['marche']) >= 2 for r, v in poses.items() if not r.startswith('v-')), 'chaque héros : deux pieds posés par tour de course ; en marche, plusieurs (le film de marche dure 4,2 s)')
        lire = lambda: pg.evaluate("() => ({P: Object.assign({}, Monde._.PAS), J: window.__sons().pas, ac: window.__sons().ac, n: window.__sons().n, j: window.__sons().journal.filter(x => /pas-/.test(x[1])).length})")
        a = lire(); print('  avant', a)
        pg.keyboard.down('d'); pg.wait_for_timeout(5000); pg.keyboard.up('d'); pg.wait_for_timeout(600)
        c = lire(); print('  après 5 s de course', c)
        verifier(c['P']['moi'] - a['P']['moi'] >= 2, 'mon héros court : des pieds se posent (%d)' % (c['P']['moi'] - a['P']['moi']))
        verifier(c['ac'] != 'running' or c['J']['moi'] - a['J']['moi'] >= 2, 'et les pas sont joués (%d ; son %s)' % (c['J']['moi'] - a['J']['moi'], c['ac']))
        verifier(c['j'] == 0, 'les pas ne remplissent pas le journal des sons')
        pg.wait_for_timeout(2500); d = lire()
        verifier(d['P']['moi'] == c['P']['moi'], "à l'arrêt : plus aucun pas de mon héros")
        print('  les autres :', d['P']['autres'], 'pieds posés,', d['J']['autres'], 'joués')
        err = [m for m in msgs if 'ERREUR' in m or m.startswith('error') and '404' not in m and 'GL Driver' not in m]
        verifier(not err, 'aucune erreur dans la page' + (' : ' + ' | '.join(err)[:600] if err else ''))
        b.close()
finally:
    srv.terminate()
print('TOUT EST BON' if bon else 'IL Y A UN PROBLÈME'); sys.exit(0 if bon else 1)
