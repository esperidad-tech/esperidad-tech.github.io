# essai_fx_heros.py : le saut et le soin de chaque héros (7 déc., 22 h 20, Romain : « les notes, ça soit que pour le barde, et pour les
# autres, tu fais une autre animation. Quand on saute et quand on fait des soins »). Photos de près : captures/fx-heros-7dec/<héros>-<moment>.jpg
import time, os
os.makedirs('captures/fx-heros-7dec', exist_ok=True)
from playwright.sync_api import sync_playwright
from PIL import Image
D = 2
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    err = []
    for qui in ['sage', 'alchimiste', 'barde']:
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=D)
        pg.on('pageerror', lambda e, q=qui: err.append(q + ' ' + str(e)[:300])); pg.on('console', lambda m, q=qui: err.append(q + ' ' + m.text[:300]) if m.type == 'error' else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate(f"choisir('{qui}')"); E = pg.evaluate
        for i in range(300):
            if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup)'): break
            time.sleep(0.5)
        time.sleep(2); E('window.__pilote = true; __essai.avancer(0.3); __essai.h.x = 10.6; __essai.h.y = 14; __essai.h.vie = 40; __essai.avancer(0.5)')
        def photo(nom):
            time.sleep(0.35); f = f'captures/fx-heros-7dec/{qui}-{nom}.png'; pg.screenshot(path=f)
            e = E('__essai.ecran(__essai.h.x, __essai.h.y, 0)'); im = Image.open(f); cx, cy = e['x'] * D, e['y'] * D
            im.crop((int(cx - 220), int(cy - 300), int(cx + 220), int(cy + 60))).convert('RGB').save(f.replace('.png', '.jpg'), quality=88); os.remove(f)
        # le soin : on lance, la charge, puis l'effet
        E("__essai.lancer('soin')")
        for k in range(int(3.0 / 0.05)):
            E('__essai.avancer(0.05)')
            if E('!__essai.h.sort'): break
        E('__essai.avancer(0.35)'); photo('soin-1'); E('__essai.avancer(0.45)'); photo('soin-2')
        E('__essai.avancer(2)')
        # le saut : jusqu'à l'atterrissage
        E('__essai.sauter(1, 0)')
        for k in range(60):
            E('__essai.avancer(0.03)')
            if E('!__essai.h.saut'): break
        E('__essai.avancer(0.12)'); photo('saut-1'); E('__essai.avancer(0.15)'); photo('saut-2')
        pg.close()
    print('erreurs', err[:8]); b.close()
