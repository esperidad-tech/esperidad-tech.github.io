# essai_reparateurs.py [photos|regles] : les réparateurs dans l'essai (Romain, 5 déc.) — ils sortent des escaliers des côtés, vont devant Grosbec,
# lèvent leur lanterne, le rayon soigne (5 points par seconde chacun) ; on en touche un, le sort part vers lui et le casse ; la vie cesse de monter.
import time, sys, os
from playwright.sync_api import sync_playwright
quoi = sys.argv[1] if len(sys.argv) > 1 else 'photos'; os.makedirs('/tmp/v6', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1 if quoi == 'regles' else 3 if quoi == 'pres' else 2); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.on('response', lambda r: err.append('%d %s' % (r.status, r.url.split('/')[-1])) if r.status >= 400 else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.REP.modele&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1); pg.evaluate('window.__pilote = true; __essai.h.x = 10.5; __essai.h.y = 12; __essai.avancer(0.3); __essai.lancerReparateurs(2)')
    etat = lambda: pg.evaluate("__essai.REP.actifs.map(r => r.etat + ' (' + r.x.toFixed(1) + ', ' + r.y.toFixed(1) + ')').join(' ; ') + ' — vie ' + __essai.armure.vie.toFixed(1)")
    t = 0.0; n = 0
    def va(jusqua):
        global t
        while t < jusqua - 1e-6: pg.evaluate('for (let i = 0; i < 5; i++) __essai.avancer(1/30)'); t += 5 / 30
    def photo(nom): time.sleep(0.4); pg.screenshot(path='/tmp/v6/rep-%s.png' % nom)
    for T, nom in ((1.2, '1-escalier'), (5.0, '2-place'), (10.0, '3-approche')):
        va(T); print('%5.1f s : %s' % (t, etat()), flush=True)
        if quoi == 'photos': photo(nom)
        if quoi == 'pres' and nom == '2-place':   # (de près : un réparateur en marche, quatre instants d'un tour)
            for k in range(4):
                pg.evaluate('for (let i = 0; i < 2; i++) __essai.avancer(1/30)'); time.sleep(0.4); e = pg.evaluate('(() => { const r = __essai.REP.actifs[0]; return __essai.versEcran(r.x, r.y, r.z + 1.1); })()')
                pg.screenshot(path='/tmp/v6/rep-pres-%d.png' % k, clip={'x': max(0, e['x'] - 70), 'y': max(0, e['y'] - 70), 'width': 140, 'height': 140})
    while t < 40 and not pg.evaluate("__essai.REP.actifs.every(r => r.etat === 'rayon')"): va(t + 0.5)
    v0 = pg.evaluate('__essai.armure.vie'); t0 = t; print('%5.1f s : tous au rayon — %s' % (t, etat()), flush=True); va(t + 3.0); v1 = pg.evaluate('__essai.armure.vie')
    print('   soin mesuré : %.1f points par seconde (attendu : 10 pour deux)' % ((v1 - v0) / (t - t0)), flush=True)
    if quoi == 'photos': photo('4-rayon')
    # on touche le premier : le cercle ; un sort de feu part vers lui et le casse
    e = pg.evaluate('(() => { const r = __essai.REP.actifs[0]; return __essai.versEcran(r.x, r.y, r.z + 0.9); })()'); pg.mouse.click(e['x'], e['y'])
    print('   touché à l\'écran en (%d, %d) → visé : %s' % (e['x'], e['y'], pg.evaluate('__essai.REP.cible === __essai.REP.actifs[0]')), flush=True)
    pg.evaluate("document.getElementById('bFeu').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))")
    for k in range(60):
        va(t + 0.17)
        if pg.evaluate("__essai.REP.actifs[0].etat === 'mort'"): break
    print('%5.1f s : %s' % (t, etat()), flush=True); va(t + 0.9)
    if quoi == 'photos': photo('5-casse')
    v2 = pg.evaluate('__essai.armure.vie'); t2 = t; va(t + 3.0); v3 = pg.evaluate('__essai.armure.vie'); print('   soin après : %.1f points par seconde (attendu : 5) ; il en reste %d' % ((v3 - v2) / (t - t2), pg.evaluate('__essai.REP.actifs.length')), flush=True)
    # un sort sans viser : il va sur l'armure et lui enlève de la vie
    v4 = pg.evaluate('__essai.armure.vie'); pg.evaluate("document.getElementById('bFeu').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))"); va(t + 4.0); v5 = pg.evaluate('__essai.armure.vie')
    print('   un sort sur l\'armure : vie %.1f → %.1f (− 12, + le soin de 4 s = + 20)' % (v4, v5)); print('erreurs', err[:5]); b.close()
