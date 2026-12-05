# le moteur de Safari : les réparateurs se chargent, marchent, lancent le rayon, se cassent — aucune erreur
import time
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.webkit.launch(); pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.REP.modele)'): break
        time.sleep(0.5)
    pg.evaluate('window.__pilote = true; __essai.avancer(0.3); __essai.lancerReparateurs(2)')
    for k in range(40): pg.evaluate('for (let i = 0; i < 12; i++) __essai.avancer(1/30)')
    print('safari :', pg.evaluate("__essai.REP.actifs.map(r => r.etat).join(', ') + ' — vie ' + __essai.armure.vie.toFixed(0)"))
    pg.evaluate('__essai.casserReparateur(__essai.REP.actifs[0])')
    for k in range(10): pg.evaluate('for (let i = 0; i < 12; i++) __essai.avancer(1/30)')
    print('safari, après :', pg.evaluate("__essai.REP.actifs.map(r => r.etat).join(', ')"), '; erreurs', err[:4]); b.close()
