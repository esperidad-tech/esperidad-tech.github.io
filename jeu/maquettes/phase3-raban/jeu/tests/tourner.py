# L'iPhone qu'on tourne : la page ouverte debout, la partie lancée, puis couchée (WebKit). Et une taille fausse exprès : elle doit se recaler.
import subprocess, time, json, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
srv = subprocess.Popen(['python3', '-m', 'http.server', '8795', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.webkit.launch(); ctx = b.new_context(viewport={'width': 402, 'height': 874}, device_scale_factor=3, is_mobile=True, has_touch=True); pg = ctx.new_page()
        msgs = []; pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto('http://localhost:8795/index.html'); pg.wait_for_timeout(3000)
        pg.set_viewport_size({'width': 874, 'height': 402}); pg.wait_for_timeout(800)
        pg.evaluate("() => { const r = window.__p3.reglages; r.debut = 2; r.mode = 'seul'; r.role = 'sage'; Monde.changerRole('sage'); }")
        pg.tap('#roles button[data-r="sage"]'); pg.tap('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.tap('#bGo')
        pg.wait_for_function('Monde.pret.tout', timeout=240000); pg.wait_for_timeout(3000)
        pg.evaluate("() => Monde.placer(402, 874, 1)")   # comme si l'iPhone avait donné l'ancienne taille
        pg.wait_for_timeout(1500); pg.screenshot(path='/tmp/wk-tourne.png')
        print(json.dumps(pg.evaluate("() => ({c3: [document.getElementById('c3').width, document.getElementById('c3').height], PL: Monde.PL(), W: innerWidth})")), msgs)
        b.close()
finally:
    srv.terminate()
