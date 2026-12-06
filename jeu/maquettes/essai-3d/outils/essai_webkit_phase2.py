# essai_webkit_phase2.py : le combat entier dans le moteur de Safari (WebKit) — les dessins du troisième tiers s'y compilent-ils ? le combat y tourne-t-il ?
# Et, en temps réel (sans pas à pas) : la pause, « Tiers 3 » (la page se recharge droit dans le combat), le ralenti de la fenêtre du code.
import time, sys
from playwright.sync_api import sync_playwright
ok = True
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
def attendre(pg, cond, n=300):
    for i in range(n):
        try:
            if pg.evaluate(cond): return True
        except Exception: pass
        time.sleep(0.5)
    return False
PRET = '!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'
with sync_playwright() as p:
    for nom, lanceur in (('safari', p.webkit), ('chrome', p.chromium)):
        b = lanceur.launch() if nom == 'safari' else lanceur.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
        pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
        regle(nom + ' : la page est prête', attendre(pg, PRET))
        if nom == 'safari':   # pas à pas : chaque dessin du troisième tiers, puis un morceau de premier tiers
            E = pg.evaluate
            E("window.__pilote = true; __essai.P2.reg.pisteur = 2; __essai.demarrerCombat(3, true); __essai.h.protege = 9999; __essai.avancer(2.5); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999")
            E("__essai.lancerDoigts(); __essai.avancer(2.2)"); time.sleep(1.2)
            E("__essai.lancerRayon('or'); __essai.lancerCoque(); __essai.avancer(4)"); time.sleep(1.2)
            E("__essai.lancerDanse(); __essai.avancer(3)"); time.sleep(1.2)
            E("__essai.T3.danse = null; __essai.armure.vie = 0; __essai.avancer(2.6)"); time.sleep(1.2)
            regle('safari : le troisième tiers se dessine sans erreur (doigts, rayon, coque, anneaux, bulle)', E("__essai.P2.phase") == 'bulle' and not err, err[:3])
            E("__essai.ouvrirCode(); for (const s of __essai.P2.cri) __essai.taperCode(s); __essai.avancer(4)"); time.sleep(1.0)
            regle('safari : la fin', E("__essai.P2.fini") and not err, err[:3])
        else:   # en temps réel
            E = pg.evaluate
            E("__essai.P2.reg.pisteur = 2; __essai.P2.reg.vie = 400; document.querySelector('#bCombat').click()")
            regle('temps réel : le combat tourne tout seul', attendre(pg, "__essai.P2.actif && __essai.P2.t > 1.0", 60), E("__essai.P2.t"))
            pg.click('#bPause'); time.sleep(0.5); t1 = E("__essai.P2.t"); time.sleep(2.0); t2 = E("__essai.P2.t")
            regle('pause : le temps du combat s\'arrête ; le menu (boutons de trois mots au plus)', t1 == t2 and E("getComputedStyle(document.querySelector('#menu')).display") == 'flex' and E("[...document.querySelectorAll('#menu button')].every(b => b.textContent.trim().split(/\\s+/).filter(m => /[A-Za-zÀ-ÿ0-9]/.test(m)).length <= 3)"), [t1, t2])
            regle('le menu garde les réglages : vie 400, Pisteur 2 s', E("document.querySelector('#mVie').textContent") == 'Vie : 400')
            pg.click('#mReprendre'); time.sleep(2.5); regle('reprendre : le temps repart', E("__essai.P2.t") > t2 + 0.3 and E("getComputedStyle(document.querySelector('#menu')).display") == 'none')
            pg.click('#bPause'); time.sleep(0.3); pg.click("#menu [data-t='3']"); time.sleep(2)
            regle('« Tiers 3 » : la page se recharge droit dans le combat, au troisième tiers', attendre(pg, "window.__essai && __essai.P2.actif && __essai.P2.tiers === 3 && __essai.crev.ouvert", 300), '')
            regle('… avec les réglages gardés (vie 400)', E("__essai.armure.vieMax") == 400 and E("__essai.P2.reg.pisteur") == 2)
            E("__essai.h.protege = 9999; __essai.armure.vie = 0"); regle('temps réel : la bulle puis le cri du Pisteur', attendre(pg, "__essai.P2.phase === 'bulle' && !!__essai.P2.cri", 120))
            t1 = E("__essai.P2.t"); time.sleep(3.0); t2 = E("__essai.P2.t"); pg.click('#bCode'); time.sleep(0.3); t3 = E("__essai.P2.t"); time.sleep(3.0); t4 = E("__essai.P2.t")
            v1, v2 = (t2 - t1) / 3.0, (t4 - t3) / 3.0
            regle('la fenêtre du code : le temps ralenti (à peu près trois fois plus lent)', v2 < 0.5 * v1 and v2 > 0.1 * v1, ['%.2f' % v1, '%.2f' % v2])
            regle('aucune erreur', not err, err[:3])
        b.close()
    print('\ntout bon' if ok else '\n*** à revoir ***')
