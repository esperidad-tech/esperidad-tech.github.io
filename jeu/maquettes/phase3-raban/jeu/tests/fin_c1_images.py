# (8 déc.) La fin du premier combat, image par image (le temps du jeu est figé et avancé à la main) :
# la puissance, la tempête, projetés au sol, puis le film (l'œil qui se ferme, le noir, on rouvre les yeux, la rune d'Odette).
# python3 tests/fin_c1_images.py [role]   → /tmp/g-*.png et /tmp/g-planche.png
import sys, subprocess, time, os
from playwright.sync_api import sync_playwright
from PIL import Image
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
role = sys.argv[1] if len(sys.argv) > 1 else 'pisteur'
srv = subprocess.Popen(['python3', '-m', 'http.server', '8794', '-d', os.path.join(ici, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
noms = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 874, 'height': 402}, device_scale_factor=1)
        msgs = []; pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text)); pg.on('pageerror', lambda e: msgs.append('ERREUR: ' + str(e)))
        pg.goto('http://localhost:8794/index.html'); pg.wait_for_timeout(1500)
        pg.evaluate(f"() => {{ const r = window.__p3.reglages; r.mode = 'seul'; r.role = '{role}'; r.debut = 1; Monde.changerRole('{role}'); }}")
        pg.click(f'#roles button[data-r="{role}"]'); pg.click('#modes button[data-m="seul"]'); pg.wait_for_function('!document.getElementById("bGo").disabled', timeout=240000); pg.click('#bGo')
        pg.wait_for_function('window.__p3.S && window.__p3.S.etat === "combat" && window.__p3.S.combat === 1', timeout=60000)
        pg.wait_for_timeout(2500); pg.evaluate('() => { window.__p3.fige = true; }')
        def photo(nom):
            pg.wait_for_timeout(200); pg.screenshot(path=f'/tmp/g-{nom}.png'); noms.append(nom)
            print(nom, pg.evaluate("() => { const S = window.__p3.S, M = Monde._; return {etat: S.etat, T: +S.T.toFixed(2), at: +(S.attente || 0).toFixed(2), pv: Math.round(S.h.pv), anim: M.raban && M.raban.nom, hero: M.heros && M.heros.nom}; }"))
        def aller(T):
            pg.evaluate(f"""() => {{ const X = window.__p3, S = X.S; let n = 0;
              while (S.etat === 'combat' && S.T < {T} - 0.5 && n++ < 40000) {{ if (S.T < 30) {{ S.h.pv = Math.max(S.h.pv, 60); S.h.mort = 0; }} X.P3.pas(S, 1 / 24, {{mx: 0, my: 0}}); }}
              while (S.etat === 'combat' && S.T < {T} - 1e-4 && n++ < 40000) {{ X.etape(Math.min(1 / 24, {T} - S.T)); }} }}""")
        for nom, T in [('1-avant', 29.5), ('2-puissance', 31.2), ('3-charge', 32.6), ('4-tempete', 33.4), ('5-tempete', 34.6), ('6-projete', 35.5), ('7-sol', 36.4)]:
            aller(T); photo(nom)
        # jusqu'au film
        pg.evaluate("() => { const X = window.__p3, S = X.S; let n = 0; while (S.etat !== 'film' && n++ < 2000) X.etape(1 / 24); }")
        pg.evaluate('() => { window.__p3.caler(); window.__p3.fige = false; }'); pg.wait_for_timeout(120); pg.evaluate('() => { window.__p3.fige = true; }')
        for nom, t in [('8-ferme', 0.5), ('9-ferme', 1.0), ('a-noir', 1.8), ('b-rouvre', 2.85), ('c-cligne', 3.3), ('d-ouvert', 4.0), ('e-rune', 4.8), ('f-rune', 6.5), ('g-rune', 8.2)]:
            pg.evaluate(f"""() => {{ const X = window.__p3, S = X.S; S.attente = 9 - {t}; X.etape(0.001);
              document.getElementById('oeil').classList.add('on');   // (le navigateur d'essai est lent : le minuteur de 9 s l'aurait déjà ôté)
              document.getAnimations().forEach(a => {{ const n = a.animationName || ''; if (n.indexOf('oeil') === 0) {{ a.pause(); a.currentTime = n === 'oeilTourne' ? {t} * 1000 : {t} * 1000; }} }}); }}""")
            photo(nom)
        print('\n'.join(m for m in msgs if 'GL Driver' not in m and '404' not in m)[-2500:])
        b.close()
finally:
    srv.terminate()
ims = [Image.open(f'/tmp/g-{n}.png') for n in noms]; W, H = ims[0].size; c = 2; r = (len(ims) + 1) // 2
out = Image.new('RGB', (W * c, H * r))
for i, im in enumerate(ims): out.paste(im, ((i % c) * W, (i // c) * H))
out.resize((W, H * r // 2)).save('/tmp/g-planche.png')
