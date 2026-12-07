# essai_coup_fissures.py : les trois coups au sol — les fissures passent SOUS le héros, l'explosion PAR-DESSUS (7 déc., 22 h 25, Romain :
# « les fissures au sol, il faut que le personnage il marche dessus et qu'on le voit pas par-dessus le personnage. Par contre, les
# explosions, on peut les voir par-dessus le personnage »). Le héros debout sur les fissures ; photos de près : captures/coup-7dec/.
import time, os, sys
os.makedirs('captures/coup-7dec', exist_ok=True)
from playwright.sync_api import sync_playwright
from PIL import Image
D = 2
COUPS = {'centre': (10.3, 14.6), 'gauche': (5.6, 11.0), 'droite': (15.6, 10.6)}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=D); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.armure.coup&&window.__essai.CP.zones)'): break
        time.sleep(0.5)
    time.sleep(2); E('window.__pilote = true; __essai.avancer(0.3)')
    for cote in (sys.argv[1:] or COUPS):
        x, y = COUPS[cote]
        E(f"__essai.h.x = {x}; __essai.h.y = {y}; __essai.h.a = -Math.PI / 2; __essai.h.protege = 99; __essai.avancer(0.5); __essai.coupDePoing('{cote}')")
        pris = set(); t = 0
        while t < 7.5 and E('__essai.CP.t >= 0'):
            E('__essai.avancer(0.05)'); t += 0.05
            cx_, c = E('[__essai.coupDevant.material.uniforms.coupX.value, __essai.coupDevant.material.uniforms.coup.value]')
            nom = 'fissures' if cx_ < 0.01 and c > 0.9 and t > 2.6 else 'explosion' if cx_ > 0.99 and c > 0.9 and t > 4.2 else None
            if nom and nom not in pris:
                pris.add(nom); time.sleep(0.3); f = f'captures/coup-7dec/{cote}-{nom}.png'; pg.screenshot(path=f)
                e = E('__essai.ecran(__essai.h.x, __essai.h.y, 0)'); im = Image.open(f); cx, cy = e['x'] * D, e['y'] * D
                im.crop((int(cx - 200), int(cy - 250), int(cx + 200), int(cy + 60))).convert('RGB').save(f.replace('.png', '.jpg'), quality=88); os.remove(f)
                print(cote, nom, round(t, 2), flush=True)
        E('__essai.avancer(3)')
    print('erreurs', err[:6]); b.close()
