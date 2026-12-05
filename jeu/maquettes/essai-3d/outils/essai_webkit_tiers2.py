# le moteur de Safari : le deuxième tiers (main glacée, contre, main brûlante, orbe) — aucune erreur ; et une photo
import time, os
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/t2', exist_ok=True)
with sync_playwright() as p:
    b = p.webkit.launch(); pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.peutMain())'): break
        time.sleep(0.5)
    print('safari : prêt après', i * 0.5, 's')
    va = lambda d: pg.evaluate('__essai.avancer(%f)' % d)
    pg.evaluate("window.__pilote = true; __essai.h.x = 10.6; __essai.h.y = 10; __essai.avancer(0.3); __essai.lancerMain('glace')"); va(4.0); time.sleep(0.5); pg.screenshot(path='/tmp/t2/safari-givre.png')
    print('safari, main glacée :', pg.evaluate("[__essai.ZN.etat, +__essai.ZN.r.toFixed(1), __essai.h.ral]"))
    pg.evaluate("__essai.lancer('feu')"); va(5.5); print('safari, après la note de feu :', pg.evaluate("[__essai.ZN.etat, __essai.ZN.contres, __essai.armure.vie]"))
    va(2.0); pg.evaluate("__essai.lancerMain('feu'); __essai.lancerOrbe('rouge')"); va(4.0); time.sleep(0.5); pg.screenshot(path='/tmp/t2/safari-pierre.png')
    print('safari, main brûlante et orbe :', pg.evaluate("[__essai.ZN.etat, Math.round(__essai.h.vie), __essai.OR.etat]")); va(6.5)
    print('safari, à la fin :', pg.evaluate("[__essai.ZN.etat, Math.round(__essai.h.vie), __essai.OR.etat, __essai.OR.explosees]"), '; erreurs', err[:5]); b.close()
