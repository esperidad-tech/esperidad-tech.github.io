# essai_bris_sans_film.py : un cristal ne disparaît plus sans casser (Romain, 8 déc., 11 h 57 : « quand les cristaux sont censés se casser et
# tomber, il y en a certains qui disparaissent »). On fait comme une tablette dont le film de bris d'un groupe ne part pas (__filmMuet) :
# ses cristaux restent entiers et attendent (1,2 s), puis éclatent quand même (des morceaux, le bruit du verre) ; l'autre groupe casse avec son film.
# Puis la même chose quand ils cassent sans vague (briserCristaux). Photos : captures/bris-8dec/.
import time, os, sys
from playwright.sync_api import sync_playwright
os.makedirs('captures/bris-8dec', exist_ok=True)
ok = True
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.CP.zones&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    time.sleep(1); E('window.__pilote = true; window.__sansRochers = true; __essai.avancer(0.3)')
    for tour, (muet, quoi) in enumerate([([False, True], 'vague'), ([True, False], 'sans vague'), ([False, False], 'vague')]):
        E("window.__filmMuet = %s" % ('[' + ','.join('true' if m else 'false' for m in muet) + ']'))
        E("""() => { const e = __essai, h = e.h; h.x = 1; h.y = 19.5; h.protege = 999; e.lancerCristaux(); for (let i = 0; i < 600 && !e.peutVague(); i++) e.avancer(1 / 30); }""")
        E("__essai.lancerVague()" if quoi == 'vague' else "__essai.briserCristaux()")
        suite = []; photo = 0
        for i in range(420):
            r = E("""() => { const e = __essai, vg = e.vague; e.avancer(1 / 30);
              return { t: vg.t, casse: vg.casseT, att: (vg.attB || []).map(v => +v.toFixed(2)), sans: (vg.sansFilm || []).slice(), eclats: vg.statB || 0,
                c: vg.actifs.map(c => [c.grp, c.etat, +(c.tb || 0).toFixed(2), +c.mesh.material.uniforms.op.value.toFixed(2), c.mesh.material.uniforms.t.value.image && c.mesh.material.uniforms.t.value.image.tagName === 'VIDEO' ? 'film' : 'image']) }; }""")
            suite.append(r)
            if tour == 0 and any(c[0] == 1 and c[1] == 'brise' and c[3] < 1 for c in r['c']) and photo < 3 and i % 3 == 0: pg.screenshot(path='captures/bris-8dec/eclat-%d.jpg' % photo, type='jpeg', quality=80); photo += 1
            if not r['c'] and (r['t'] < 0 and (r['casse'] is None or r['casse'] < 0)): break
        g_muet = muet.index(True) if True in muet else None
        # 1. aucun cristal ne s'efface avant d'éclater : tant que son groupe n'a ni film ni éclat, il reste entier
        trou = [(i, c) for i, r in enumerate(suite) for c in r['c'] if c[1] == 'brise' and c[3] < 0.99 and c[4] != 'film' and not r['sans'][c[0]]]
        regle('tour %d (%s) : aucun cristal ne s\'efface sans casser' % (tour + 1, quoi), not trou, trou[:3])
        if g_muet is not None:
            att = max(r['att'][g_muet] for r in suite if r['att'])
            regle('  le groupe sans film attend 1,2 s, puis éclate (des morceaux)', abs(att - 1.2) < 0.06 and any(r['sans'][g_muet] for r in suite if r['sans']) and suite[-1]['eclats'] >= tour + 1 - (1 if tour >= 2 else 0), (att, suite[-1]['eclats']))
            autre = 1 - g_muet
            regle('  l\'autre groupe casse avec son film', any(c[0] == autre and c[1] == 'brise' and c[4] == 'film' for r in suite for c in r['c']))
        else:
            regle('  sans souci de film : pas d\'attente', all(max(r['att'] or [0]) == 0 for r in suite))
        regle('  à la fin : plus aucun cristal', not suite[-1]['c'], len(suite[-1]['c']))
        E("for (let i = 0; i < 6 * 30; i++) __essai.avancer(1 / 30)")
    regle('aucune erreur', not err, err[:4])
    b.close()
print('TOUT BON' if ok else 'PROBLÈME')
