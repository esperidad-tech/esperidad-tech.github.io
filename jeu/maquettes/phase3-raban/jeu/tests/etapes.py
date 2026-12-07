# Photos image par image (le temps du jeu est figé et avancé à la main : la lenteur du navigateur d'essai ne compte plus).
# python3 tests/etapes.py [role] [largeur hauteur]   → /tmp/e-*.png : la grosse zone (préparation, poing, frappe, vague), la boule
# (formation, prête, lancée, impact sur un ami avec bouclier, impact sans bouclier), le bouclier levé, à terre.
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
        pg.goto('http://localhost:8792/index.html' + os.environ.get('Q', '')); pg.wait_for_timeout(1500)
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.mode = 'seul'; r.role = '{role}'; r.debut = 3; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.click('#bGo')
        pg.wait_for_function('window.__p3.S && window.__p3.S.etat === "combat" && window.__p3.S.combat === 2', timeout=60000)
        pg.evaluate('() => { window.__p3.fige = true; for (const v of [Monde.VID.boule, Monde.VID.explosion].concat(...Monde._.ZN.filter(Boolean).map(z => z.v))) { v.playbackRate = 0.0625; v.__fixe = true; } }')
        def aller(T, garder=None):   # avancer jusqu'à T ; les dernières 0,6 s image par image (les animations suivent)
            pg.evaluate(f"""() => {{ const S = window.__p3.S, P3 = window.__p3.P3; let n = 0; const g = () => {{ S.h.pv = Math.max(S.h.pv, 60); {garder or ''} }};
              while (S.T < {T} - 0.6 && n++ < 40000) {{ g(); P3.pas(S, 1 / 24, {{mx: 0, my: 0}}); }}
              while (S.T < {T} - 1e-4 && n++ < 40000) {{ g(); window.__p3.etape(Math.min(1 / 12, {T} - S.T)); }} }}""")
            pg.wait_for_timeout(250)
        def video(expr, t):   # la vidéo au bon instant (le navigateur d'essai est trop lent pour la laisser filer)
            r = pg.evaluate(f"() => new Promise(ok => {{ const v = {expr}; v.currentTime = {t}; v.play().then(() => {{ const fin = () => setTimeout(() => ok([+v.currentTime.toFixed(2), v.paused]), 80); if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(fin); else setTimeout(fin, 400); setTimeout(fin, 1500); }}).catch(e => ok('refus ' + e)); }})")
            pg.evaluate('() => window.__p3.etape(0.001)'); return r
        def photo(nom):
            pg.screenshot(path=f'/tmp/e-{nom}.png')
            print(nom, pg.evaluate("() => { const S = window.__p3.S, M = Monde._; return {T: +S.T.toFixed(2), anim: M.raban.nom, charge: +M.etat.charge.toFixed(2), vid: +M.fondU.uVidOn.value.toFixed(2), avec: M.etat.impactAvec, bouc: M.FX.bouc.visible, cible: (S.su.megas.find(m => Math.abs(m.tI - S.T) < 2) || {}).cible, bf: Object.fromEntries(Object.entries(S.amis).map(([k, a]) => [k, +a.bouclierFin.toFixed(1)])), sur: M.fondU.uSur.value.w, pv: Math.round(S.h.pv), mort: +S.h.mort.toFixed(1), boule: M.FX.boule.visible, explo: M.FX.explo.visible, zoom: +(M.CAM.base * innerHeight / M.CAM.Hw).toFixed(2)}; }"))
        S0 = pg.evaluate("() => { const S = window.__p3.S; return {T: S.T, zones: S.su.zones.filter(z => z.tA > S.T + 1).slice(0, 3), megas: S.su.megas.filter(m => m.tP > S.T + 1).slice(0, 6)}; }")
        z = S0['zones'][0]
        if os.environ.get('LIEU'):   # (v5) choisir la vidéo à photographier : LIEU=0 la lanterne, 1 la statue, 2 la fontaine
            z['lieu'] = int(os.environ['LIEU']); pg.evaluate(f"() => {{ const z = window.__p3.S.su.zones.find(z => z.id === {json.dumps(z['id'])}); z.lieu = {z['lieu']}; }}")
        FR = [3.95, 3.95, 3.75][z['lieu']]; ER = [2.17, 2.25, 2.04][z['lieu']]; print('zone', z)
        aller(z['tA'] - 0.2)
        pg.evaluate(f"() => {{ const S = window.__p3.S, l = window.__p3.P3.REG.lieux[{z['lieu']}]; S.h.x = l.x - 0.3; S.h.y = l.y + (l.r || 0.5) + 0.5; }}")
        for nom, d in [('z1-prepare', -5.0), ('z2-concentre', -2.6), ('z3-poing', ER - FR + 0.15), ('z3b-jaillit', ER - FR + 0.9), ('z4-frappe', 0.0), ('z5-vague', 1.2), ('z6-reflux', 2.6)]:
            aller(z['tI'] + d)
            if d >= -FR: print('  vidéo', video(f"Monde.VID.zone[{z['lieu']}]", FR + d))
            photo(nom)
        # la boule sur un ami, qui lève son bouclier
        mA = next((m for m in S0['megas'] if m['cible'] != role and m['tP'] > z['tI'] + 2), None)
        if mA:
            print('boule sur un ami (bouclier)', mA)
            ami = mA['cible']
            for nom, d in [('b1-filets', -4.0), ('b2-boule', -1.2), ('b3-file', -0.12), ('b4-impact', 0.3), ('b5-coule', 0.9), ('b5b-eclats', 1.4)]:
                aller(mA['tI'] + d, f"const a = S.amis['{ami}']; a.x = 13.6; a.y = 11.6; S.h.x = 11.2; S.h.y = 12.3; S.h.mort = 0; if (S.T > {mA['tI']} - 1.0) {{ a.bouclierFin = {mA['tI']} + 1.5; a.bouclierPret = 999; }}")
                pg.evaluate('() => Monde.VID.zone.forEach(v => v.pause())')
                if d < 0: print('  vidéo', video('Monde.VID.boule', min(4.95, d + 5)))
                else: print('  vidéo', video('Monde.VID.bouclier', d))
                photo(nom)
        mB = next((m for m in S0['megas'] if m['cible'] == role and m['tP'] > z['tI'] + 2), None) or next((m for m in S0['megas'] if mA and m['tP'] > mA['tI'] + 2), None)
        if mB:
            print('boule sans bouclier', mB)
            aller(mB['tI'] + 0.3, f"const a = S.amis['{mB['cible']}'] || S.h; a.x = 13.6; a.y = 11.6; if (a !== S.h) {{ S.h.x = 11.2; S.h.y = 12.3; }} S.h.mort = 0; if (S.T > {mB['tI']} - 1.0) {{ a.bouclierFin = -1; a.bouclierPret = 999; }}")
            pg.evaluate('() => Monde.VID.zone.forEach(v => v.pause())')
            print('  vidéo', video('Monde.VID.explosion', 0.3)); photo('b6-explosion')
        # le bouclier levé (le mien)
        pg.evaluate("() => { const S = window.__p3.S; S.h.bouclierPret = 0; window.__p3.P3.bouclier(S); for (let k = 0; k < 10; k++) window.__p3.etape(1 / 12); }")
        photo('bouclier')
        # à terre
        pg.evaluate("() => { const S = window.__p3.S; S.h.pv = 1; S.h.bouclierFin = -1; S.h.intouchable = 0; let n = 0; while (S.h.mort <= 0 && n++ < 3000) { S.h.pv = Math.min(S.h.pv, 1); window.__p3.P3.pas(S, 1 / 24, {mx: 0, my: 0}); } for (let k = 0; k < 18; k++) window.__p3.etape(1 / 12); }")
        photo('mort')
        print('\n'.join(m for m in msgs if 'GL Driver' not in m and '404' not in m)[-2500:])
        b.close()
finally:
    srv.terminate()
