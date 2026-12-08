# (8 déc. 19 h 52 ; 22 h 35) La fin du premier combat, en vrai temps : on saute à 28 s, puis photos ; la cinématique d’Odette ; GO ; le deuxième combat.
# « Je vais vous montrer ma réelle puissance », la tempête d'éclairs, projetés au sol, l'œil qui se ferme, la rune d'Odette, le GO.
# python3 tests/fin_c1.py [role]   → /tmp/f-*.png et, à la fin, le journal des sons (les trois répliques, « Méfiez-vous du corbeau »).
import sys, subprocess, time, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
role = sys.argv[1] if len(sys.argv) > 1 else 'pisteur'
srv = subprocess.Popen(['python3', '-m', 'http.server', '8793', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto('http://localhost:8793/index.html'); pg.wait_for_timeout(1500)
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.mode = 'seul'; r.role = '{role}'; r.debut = 1; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.click('#bGo')
        pg.wait_for_function('window.__p3.S && window.__p3.S.etat === "combat" && window.__p3.S.combat === 1', timeout=60000)
        pg.wait_for_timeout(2500)
        pg.evaluate("""() => { const X = window.__p3, S = X.S; X.fige = true; let n = 0;
          while (S.T < 28 && n++ < 40000) { S.h.pv = Math.max(S.h.pv, 60); S.h.mort = 0; X.P3.pas(S, 1 / 24, {mx: 0, my: 0}); }
          X.caler(); X.fige = false; }""")
        t0 = time.time(); k = 0; vus = set()
        while time.time() - t0 < 40:
            info = pg.evaluate("() => { const S = window.__p3.S, M = Monde._; const o = document.getElementById('cineO'); return {etat: S.etat, combat: S.combat, T: +S.T.toFixed(1), at: +(S.attente || 0).toFixed(1), pv: Math.round(S.h.pv), mort: +S.h.mort.toFixed(1), anim: M.raban && M.raban.nom, charge: M.etat && +M.etat.charge.toFixed(2), oeil: !!(o && o.classList.contains('on')), jaune: document.getElementById('jaune').classList.contains('on')}; }")
            pg.screenshot(path=f'/tmp/f-{k:02d}.png'); print(f'{k:02d}', round(time.time() - t0, 1), info); k += 1
            if info['jaune'] and 'go' not in vus:   # (22 h 35 : de nouveau un GO après la cinématique)
                vus.add('go'); pg.evaluate('() => window.__p3.jaune()'); print('GO touché')
            if info['etat'] == 'combat' and info['combat'] == 2 and info['T'] > 3: break
            pg.wait_for_timeout(450)
        print(pg.evaluate("() => (window.__sons().journal || []).filter(j => /v-|explosion|zone-touche|bouclier|releve|eclair-[23]/.test(JSON.stringify(j))).slice(-20)"))
        print('\n'.join(m for m in msgs if 'GL Driver' not in m and '404' not in m)[-2500:])
        b.close()
finally:
    srv.terminate()
