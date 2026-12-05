# essai_sorts_cristaux.py : les dégâts des sorts (10 le rapide, 50 le gros : § 18.14) et les cristaux qui arrêtent les sorts (Romain, 5 déc., 16 h) —
# derrière un cristal, la note éclate dessus : l'armure ne perd rien, le réparateur caché n'est pas cassé ; en se décalant, ça passe.
import time, sys, os
from playwright.sync_api import sync_playwright
os.makedirs('/tmp/v6', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1); err = []; ok = True
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.REP.modele&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1); pg.evaluate('window.__pilote = true; window.__tirage = [[10.6,8],[4,6],[15.5,6],[6,11],[14,11],[17,13]]; __essai.h.x = 10.6; __essai.h.y = 14; __essai.avancer(0.3); __essai.lancerCristaux()')
    def va(d):
        for k in range(int(round(d * 6))): pg.evaluate('for (let i = 0; i < 5; i++) __essai.avancer(1/30)')
    for k in range(40):
        va(0.5)
        if pg.evaluate("__essai.cristaux().every(c => c.etat === 'plante')"): break
    vie = lambda: pg.evaluate('__essai.armure.vie'); arr = lambda: pg.evaluate('__essai.REP.arretes || 0')
    def sort(bouton, attente=5.0): pg.evaluate("document.getElementById('%s').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))" % bouton); va(attente)
    def dit(texte, bon):
        global ok; ok = ok and bon; print(('   OK  ' if bon else '   *** NON ***  ') + texte, flush=True)
    v0 = vie(); sort('bGlace', 2.2); pg.screenshot(path='/tmp/v6/sort-arrete.png'); va(2.5); dit('derrière le cristal, la note glacée : vie %.0f → %.0f, notes arrêtées %d' % (v0, vie(), arr()), vie() == v0 and arr() == 1)
    v0 = vie(); sort('bFeu', 6.0); dit('derrière le cristal, la note de feu : vie %.0f → %.0f, notes arrêtées %d' % (v0, vie(), arr()), vie() == v0 and arr() == 2)
    pg.evaluate('__essai.h.x = 12.6; __essai.avancer(0.1)')
    v0 = vie(); sort('bGlace', 5.0); dit('décalé, la note glacée : vie %.0f → %.0f (attendu − 10)' % (v0, vie()), abs(v0 - vie() - 10) < 0.01)
    v0 = vie(); sort('bFeu', 6.0); dit('décalé, la note de feu : vie %.0f → %.0f (attendu − 50)' % (v0, vie()), abs(v0 - vie() - 50) < 0.01)
    v0 = vie(); sort('bAcide', 5.0); dit('décalé, la note d\'acide : vie %.0f → %.0f (attendu − 10)' % (v0, vie()), abs(v0 - vie() - 10) < 0.01)
    # un réparateur caché derrière le cristal
    pg.evaluate('__essai.lancerReparateurs(1)')
    for k in range(80):
        va(0.5)
        if pg.evaluate("__essai.REP.actifs[0].etat === 'rayon'"): break
    r = pg.evaluate('(() => { const r = __essai.REP.actifs[0]; return [r.x, r.y]; })()'); hx = 10.6 + (10.6 - r[0]) * (6 / (8 - r[1])); pg.evaluate('__essai.h.x = %f; __essai.h.y = 14; __essai.avancer(0.1); __essai.REP.cible = __essai.REP.actifs[0]' % hx)
    a0 = arr(); sort('bGlace', 5.0); dit('réparateur en (%.1f, %.1f), héros en (%.1f, 14), le cristal entre les deux : il est %s, notes arrêtées + %d' % (r[0], r[1], hx, pg.evaluate('__essai.REP.actifs[0].etat'), arr() - a0), pg.evaluate("__essai.REP.actifs[0].etat === 'rayon'") and arr() - a0 == 1)
    pg.evaluate('__essai.h.x = %f; __essai.avancer(0.1); __essai.REP.cible = __essai.REP.actifs[0]' % r[0]); sort('bGlace', 5.0)
    dit('héros décalé en (%.1f, 14) : le réparateur est %s' % (r[0], pg.evaluate("__essai.REP.actifs.length ? __essai.REP.actifs[0].etat : 'cassé et parti'")), pg.evaluate("!__essai.REP.actifs.length || __essai.REP.actifs[0].etat === 'mort'"))
    print('tout bon' if ok and not err else '*** à revoir ***', '; erreurs', err[:4]); b.close()
