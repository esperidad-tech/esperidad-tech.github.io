# essai_crevasses_menage.py : les crevasses du troisième tiers nettoient la place (7 déc., 23 h 08, Romain : « quand il y a les 2 fractures
# qui arrivent au 3e tiers, ça nettoie la salle de tous les cristaux, de tout ce qu'il y a sur la salle »).
# Cas 1 : cristaux plantés, tas de pierres, une orbe → on ouvre les crevasses → plus rien 4 s après. Cas 2 : les crevasses s'ouvrent pendant
# que les cristaux tombent → ils se brisent en touchant le sol. Photos : captures/crevasses-7dec/.
import time, os, json
os.makedirs('captures/crevasses-7dec', exist_ok=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    err = []
    etat = "(() => { const e = __essai; return { cristaux: e.vague.actifs.length, etats: e.vague.actifs.map(c => c.etat).join(','), rochers: e.ROC.liste.length, vieuxTas: e.ROC.vieux.length, orbes: e.OR.liste.length }; })()"
    for cas in (1, 2):
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1)
        pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
        for i in range(300):
            if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup&&window.__essai.ROC.tex)'): break
            time.sleep(0.5)
        time.sleep(1); E('window.__pilote = true; __essai.avancer(0.3); __essai.h.x = 3; __essai.h.y = 17.5; __essai.h.protege = 999')
        E('__essai.lancerCristaux()')
        if cas == 1:
            for k in range(25): E('__essai.avancer(0.3)')
            E("window.__orbe = [8, 6]; __essai.lancerOrbe && __essai.lancerOrbe('or')"); E('__essai.avancer(1.5)')
        else:
            E('__essai.avancer(0.4)')
        print(f'cas {cas}, avant :', json.dumps(E(etat)), flush=True); pg.screenshot(path=f'captures/crevasses-7dec/cas{cas}-avant.jpg', type='jpeg', quality=80)
        E('__essai.fissurer()')
        for k in range(6): E('__essai.avancer(0.25)')
        pg.screenshot(path=f'captures/crevasses-7dec/cas{cas}-pendant.jpg', type='jpeg', quality=80)
        for k in range(30): E('__essai.avancer(0.25)')
        print(f'cas {cas}, 9 s après :', json.dumps(E(etat)), flush=True); pg.screenshot(path=f'captures/crevasses-7dec/cas{cas}-apres.jpg', type='jpeg', quality=80)
        pg.close()
    print('erreurs', err[:6]); b.close()
