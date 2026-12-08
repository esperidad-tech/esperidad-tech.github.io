# (v15) Photos d'écran des trois cœurs : la mort (le cœur qui fait « pop »), « Revivre », plus de cœur (« Recommencer »), « Attends tes amis ! »
#   python3 tests/coeurs.py [dossier des photos]
import sys, subprocess, time, json, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sortie = sys.argv[1] if len(sys.argv) > 1 else '/tmp/p3-coeurs'
os.makedirs(sortie, exist_ok=True)
srv = subprocess.Popen(['python3', '-m', 'http.server', '8792', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1.5)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto('http://localhost:8792/index.html'); pg.wait_for_timeout(1500)
        pg.evaluate("() => { const r = window.__p3.reglages; r.debut = 2; r.mode = 'seul'; r.role = 'barde'; r.eclairs2 = 0; Monde.changerRole('barde'); }")
        pg.click('#roles button[data-r="barde"]'); pg.click('#modes button[data-m="seul"]')
        pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000)
        pg.click('#bGo')
        pg.wait_for_function('window.Monde && Monde.pret.tout && window.__p3.S', timeout=240000)
        pg.evaluate("() => { const S = window.__p3.S; P3.allerC2(S, 40); S.attente = 0; window.__p3.caler(); window.__p3.fige = true; }")
        def avance(d):
            pg.evaluate(f"() => {{ const S = window.__p3.S; const f = S.reel + {d}; while (S.reel < f) P3.pas(S, 0.02, null); window.__p3.etape(0.001); }}")
        def photo(nom, attente=150):
            pg.wait_for_timeout(attente); pg.screenshot(path=f'{sortie}/{nom}.png')
            print(nom, json.dumps(pg.evaluate("() => { const S = window.__p3.S; return {T: +S.T.toFixed(2), coeurs: S.coeurs, vivant: P3.vivant(S), revivre: document.getElementById('bRevivre').classList.contains('on'), recommencer: document.getElementById('bRecomMort').classList.contains('on'), coeursOn: document.getElementById('coeurs').classList.contains('on'), amis: document.getElementById('amis').classList.contains('on')}; }")))
        avance(0.5); photo('0-vivant')
        pg.evaluate("() => { const S = window.__p3.S; S.h.intouchable = 0; P3.mourir(S, 'zone'); }")
        avance(0.05); photo('1-mort', 60)
        avance(0.25); photo('2-pop', 250)
        avance(1.0); photo('3-revivre', 700)
        pg.click('#bRevivre'); avance(0.1); photo('4-revecu')
        for k in range(2):
            pg.evaluate("() => { const S = window.__p3.S; S.h.intouchable = 0; P3.mourir(S, 'zone'); }"); avance(1.3); pg.wait_for_timeout(900)
            if k == 0: photo('5-deux-morts', 50); pg.click('#bRevivre'); avance(0.1)
        photo('6-plus-de-coeur', 50)
        pg.click('#bRecomMort'); pg.wait_for_timeout(300); photo('7-attends-tes-amis', 50)
        pg.click('#aGo'); pg.wait_for_timeout(400)
        print('après GO', json.dumps(pg.evaluate("() => { const S = window.__p3.S; return {T: +S.T.toFixed(2), coeurs: S.coeurs, boss: S.boss, bossMax: S.bossMax, vivant: P3.vivant(S)}; }")))
        pg.wait_for_timeout(2500); photo('8-recommence', 50)
        print('\n'.join(m for m in msgs if 'ERREUR' in m or m.startswith('error'))[:2000])
        b.close()
finally:
    srv.terminate()
