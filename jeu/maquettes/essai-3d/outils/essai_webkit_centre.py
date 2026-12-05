# essai_webkit_centre.py : le coup de poing du CENTRE dans le moteur de Safari (qui, ici, ne sait pas lire les vidéos) : aucune erreur,
# et l'image de secours (la place au plus fort de l'explosion, en fondu) à la place du film. Photos : /tmp/v6/webkit-centre-N.png
import time, os, sys
COTE = sys.argv[1] if len(sys.argv) > 1 else 'centre'
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/v6', exist_ok=True)
with sync_playwright() as p:
    b = p.webkit.launch()
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=2); err = []
    pg.on('pageerror', lambda e: err.append(str(e))); pg.on('console', lambda m: err.append(m.text[:200]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup)'): print('prêt', i/2); break
        time.sleep(0.5)
    else: print('pas prêt')
    pg.evaluate("window.__pilote = true; __essai.h.x = 10.4; __essai.h.y = 10.1; __essai.h.proj = null; __essai.vague.touche = 0; __essai.avancer(0.3); __essai.coupDePoing('%s')" % COTE)
    imp = pg.evaluate('1.82 / __essai.armure.coup.timeScale'); f = pg.evaluate('__essai.CP.Z.fissures'); t = 0.0; touche = False
    for n, vt in enumerate((1.0, 2.2, 2.62, 3.2, 4.4)):
        pas = round((vt + imp - f - t) * 20)
        for k in range(pas):
            pg.evaluate('__essai.avancer(0.05)'); t += 0.05
            if pg.evaluate('__essai.vague.touche > 0 || __essai.h.proj != null'): touche = True
        time.sleep(0.4); pg.screenshot(path='/tmp/v6/webkit-%s-%d.png' % (COTE, n)); print('film %.2f s : zone %s, vidéo prête : %s, coup en cours : %s' % (vt, pg.evaluate('__essai.CP.cote'), pg.evaluate('__essai.CP.Z.el.readyState'), pg.evaluate('__essai.CP.t >= 0')), flush=True)
    print('héros au centre touché :', touche); print('erreurs', err[:8]); b.close()
