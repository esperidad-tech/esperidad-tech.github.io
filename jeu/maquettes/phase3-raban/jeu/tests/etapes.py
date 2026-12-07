# Photos image par image (le temps du jeu est figé et avancé à la main : la lenteur du navigateur d'essai ne compte plus).
# python3 tests/etapes.py [role] [largeur hauteur]   → /tmp/e-*.png : la grosse zone, la boule d'énergie (sur un ami, puis sur moi), à terre
import sys, subprocess, time, json, os
from playwright.sync_api import sync_playwright
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
role = sys.argv[1] if len(sys.argv) > 1 else 'sage'
L, Hh = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (874, 402)
srv = subprocess.Popen(['python3', '-m', 'http.server', '8792', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': L, 'height': Hh}, device_scale_factor=1)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.on('response', lambda r: msgs.append('404 ' + r.url) if r.status == 404 else None)
        pg.goto('http://localhost:8792/index.html'); pg.wait_for_timeout(1500)
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.mode = 'seul'; r.role = '{role}'; r.debut = 3; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.click('#bGo')
        pg.wait_for_function('window.__p3.S && window.__p3.S.etat === "combat" && window.__p3.S.combat === 2', timeout=60000)
        pg.evaluate('() => { window.__p3.fige = true; }')
        def aller(T):   # avancer jusqu'à T, 1/24 s à la fois, en dessinant chaque image (les animations suivent)
            pg.evaluate(f"""() => {{ const S = window.__p3.S, P3 = window.__p3.P3; let n = 0;
              while (S.T < {T} - 0.6 && n++ < 20000) {{ S.h.pv = Math.max(S.h.pv, 60); P3.pas(S, 1 / 24, {{mx: 0, my: 0}}); }}
              while (S.T < {T} - 1e-4 && n++ < 20000) {{ S.h.pv = Math.max(S.h.pv, 60); window.__p3.etape(Math.min(1 / 12, {T} - S.T)); }} }}""")
            pg.wait_for_timeout(300)
        def video(nom, t):
            r = pg.evaluate(f"() => new Promise(ok => {{ const v = Monde.VID.{nom}; v.playbackRate = 0.0625; v.currentTime = {t}; v.play().then(() => setTimeout(() => ok([v.currentTime, v.paused]), 100)).catch(e => ok('refus ' + e)); }})")
            print('  vidéo', nom, r)
            pg.evaluate('() => window.__p3.etape(0.001)')
        def photo(nom):
            pg.screenshot(path=f'/tmp/e-{nom}.png')
            print(nom, pg.evaluate("() => { const S = window.__p3.S; return {T: +S.T.toFixed(2), anim: Monde._.raban.nom, on: +Monde._.fondU.uVidOn.value.toFixed(2), pv: Math.round(S.h.pv), mort: +S.h.mort.toFixed(1), boule: Monde._.FX.boule.visible, dome: Monde._.FX.dome.visible, vid: [+Monde.VID.vagues.currentTime.toFixed(2), Monde.VID.vagues.paused, Monde.VID.vagues.ended], heros: Monde._.persos[S.moi].nom, hanches: +(Monde._.persos[S.moi].point('Hips').y).toFixed(2)}; }"))
        S0 = pg.evaluate("() => { const S = window.__p3.S; return {T: S.T, zones: S.su.zones.filter(z => z.tI > S.T + 7).slice(0, 2), megas: S.su.megas.filter(m => m.tI > S.T + 4).slice(0, 8)}; }")
        z = S0['zones'][0]; print('zone', z)
        pg.evaluate(f"() => {{ const S = window.__p3.S, l = window.__p3.P3.REG.lieux[{z['lieu']}]; S.h.x = l.x - 0.3; S.h.y = l.y + (l.r || 0.5) + 0.5; }}")
        PIC = 88 / 24
        for nom, d in [('z-prepare', -2.6), ('z-monte', -1.0), ('z-frappe', 0.0), ('z-apres', 1.0)]:
            aller(z['tI'] + d); video('vagues', PIC + d); photo(nom)
        megas = [m for m in S0['megas'] if m['tI'] > z['tI'] + 4 and m['tI'] < z['tI'] + 60]
        mA = next((m for m in megas if m['cible'] != role), None)
        if mA:
            print('mega ami', mA)
            for nom, d in [('m-forme', -1.8), ('m-prete', -0.35), ('m-file', -0.12), ('m-impact', 0.3), ('m-dome', 0.9)]:
                aller(mA['tI'] + d)
                if d > 0: video('dome', 0.15 + d)
                photo(nom)
        # à terre
        pg.evaluate("() => { const S = window.__p3.S; S.h.pv = 1; S.h.bouclierFin = -1; S.h.intouchable = 0; }")
        pg.evaluate("() => { const S = window.__p3.S; let n = 0; while (S.h.mort <= 0 && n++ < 2000) { S.h.pv = Math.min(S.h.pv, 1); window.__p3.etape(1 / 24); } }")
        for k in range(18): pg.evaluate('() => window.__p3.etape(1 / 12)')
        photo('mort')
        pg.evaluate('() => { const S = window.__p3.S; for (let k = 0; k < 24 * 5; k++) window.__p3.P3.pas(S, 1 / 24, {mx: 0, my: 0}); }'); [pg.evaluate('() => window.__p3.etape(1 / 12)') for k in range(6)]
        photo('mort2')
        print('\n'.join(m for m in msgs if 'GL Driver' not in m)[-1500:])
        b.close()
finally:
    srv.terminate()
