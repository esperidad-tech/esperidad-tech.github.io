# essai_danse_main.py : pendant la danse des anneaux, Grosbec garde sa main d'énergie levée, un sort dessus (7 déc., 22 h 15, Romain :
# « ce serait cool qu'il laisse sa main en l'air. Avec un sort dessus […] là, pendant la danse, il regarde le spectacle, il fait rien »).
# Mesure la hauteur de sa main droite pendant toute la danse, et prend des photos (captures/danse-7dec/).
import time, os
os.makedirs('captures/danse-7dec', exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
        time.sleep(0.5)
    time.sleep(2); E('window.__pilote = true; __essai.avancer(0.3)')
    E("__essai.demarrerCombat(2, true); __essai.P2.prochaine = 999; __essai.h.protege = 999; __essai.avancer(1); __essai.P2.tiers = 2; __essai.tiersSuivant(); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999; __essai.h.protege = 999")
    E('__essai.avancer(4)')
    main = "(() => { const o = __essai.armure.m.getObjectByName('RightHand'), t = __essai.armure.m.getObjectByName('Head'); const a = new __essai.THREE.Vector3(), c = new __essai.THREE.Vector3(); o.getWorldPosition(a); t.getWorldPosition(c); return [+(a.z - c.z).toFixed(2), __essai.ZN.geste >= 0, !!__essai.T3.danse, +(__essai.T3.niveau).toFixed(2)]; })()"
    print('avant la danse : main - tête (hauteur), geste, danse, niveau =', E(main))
    E('__essai.lancerDanse()'); t = 0
    photos = {0.6: 'leve', 2.0: 'annonce', 2.3: 'eclate', 10.0: 'milieu', 19.4: 'fin', 21.5: 'baissee'}
    while t < 22:
        E('__essai.avancer(0.1)'); t = round(t + 0.1, 1)
        if t in photos: time.sleep(0.3); pg.screenshot(path=f"captures/danse-7dec/danse-{t:04.1f}-{photos[t]}.jpg", type='jpeg', quality=85)
        if abs(t * 2 - round(t * 2)) < 1e-6: print(f'{t:5.1f} s', E(main), flush=True)
    print('erreurs', err[:6]); b.close()
