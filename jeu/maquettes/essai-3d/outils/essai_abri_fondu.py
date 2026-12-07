# essai_abri_fondu.py : l'abri derrière chaque cristal s'efface en fondu quand le cristal casse (8 déc., 0 h 38, Romain : « les zones de
# sûreté derrière les cristaux […] disparaissent d'un coup et c'est moche. Fais-les disparaître en fondu ») ; photos pendant le fondu.
import time, json, os
from playwright.sync_api import sync_playwright
os.makedirs('captures/abri-8dec', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1); E('window.__pilote = true; window.__sansRochers = true; __essai.avancer(0.3)')
    E("""() => { const e = __essai, h = e.h, vg = e.vague; h.x = 1; h.y = 19.5; h.protege = 999; e.lancerCristaux(); for (let i = 0; i < 600 && !e.peutVague(); i++) e.avancer(1 / 30); e.lancerVague(); }""")
    suite = []; photo = 0
    for i in range(240):
        r = E("""() => { const e = __essai, vg = e.vague; e.avancer(1 / 30); const w = e.fondMat.uniforms.cri.value.map(v => +v.w.toFixed(2));
          return { tw: +vg.tw.toFixed(2), w, brise: vg.actifs.filter(c => c.etat === 'brise').length, t: vg.t }; }""")
        suite.append(r)
        if r['brise'] and photo < 4 and i % 6 == 0: pg.screenshot(path='captures/abri-8dec/fondu-%d.jpg' % photo, type='jpeg', quality=80); photo += 1
        if r['t'] < 0: break
    # pour chaque abri : combien d'images entre « plein » et « éteint », et les valeurs vues entre les deux
    ok = True
    for k in range(6):
        vals = [s['w'][k] for s in suite]
        if max(vals) < 1: continue
        i1 = max(i for i, v in enumerate(vals) if v >= 1); i0 = next((i for i in range(i1, len(vals)) if vals[i] == 0), None)
        mid = sorted(set(v for v in vals[i1:i0] if 0 < v < 1)) if i0 else []
        print('abri', k, ': plein jusqu\'à', suite[i1]['tw'], 's, éteint à', suite[i0]['tw'] if i0 else '—', 's ; entre les deux :', len(mid), 'valeurs', mid[:3], '…', mid[-3:])
        ok = ok and i0 is not None and len(mid) >= 10
    print('FONDU OK' if ok else 'PROBLÈME', '— erreurs', err[:4]); b.close()
