# essai_reparateurs_reserve.py : la réserve de réparateurs (5 déc., après « des ralentissements quand les robots réparateurs arrivent »).
# Les robots sont fabriqués au chargement, cachés ; un robot cassé y retourne et ressert. On vérifie qu'un robot qui ressert fait
# exactement la même chose que la première fois (même chemin, même pose de chaque os au même instant), que rien ne reste affiché
# quand il est rangé, et que la carte graphique n'a plus rien à préparer quand ils arrivent.
import time, sys
from playwright.sync_api import sync_playwright
ok = True
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('  ok   ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=1); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(240):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.REP&&window.__essai.REP.modele&&window.__essai.armure.coup)'): break
        time.sleep(0.5)
    for i in range(160):
        if pg.evaluate('!!__essai.REP.chaud'): break
        time.sleep(0.5)
    regle('la préparation d\'avance se termine', pg.evaluate('!!__essai.REP.chaud'))
    pg.evaluate('window.__pilote = true; __essai.h.x = 10.5; __essai.h.y = 12; __essai.avancer(0.3)')
    cache = "(r) => ![r.gr, r.ombre, r.cercle, r.rayon, r.lueur, r.tache].some(o => o.visible)"
    e = pg.evaluate("(() => { const R = __essai.REP, c = %s; return { reserve: R.reserve.length, caches: R.reserve.every(c), actifs: R.actifs.length, prog: __essai.rendu.info.programs.length, tex: __essai.rendu.info.memory.textures }; })()" % cache)
    regle('au départ : quatre robots dans la réserve, tous cachés, aucun sur la place', e['reserve'] == 4 and e['caches'] and e['actifs'] == 0, e)
    prog0, tex0 = e['prog'], e['tex']
    # la signature d'un robot : où il est, et où sont ses os (dans le monde)
    sig = """(k) => { const E = __essai, r = E.REP.actifs[k], v = new E.THREE.Vector3(), out = [r.etat, +r.x.toFixed(4), +r.y.toFixed(4), +r.a.toFixed(4), +r.op.toFixed(3)];
      r.m.updateWorldMatrix(true, true); r.m.traverse(o => { if (o.isBone) { o.getWorldPosition(v); out.push(+v.x.toFixed(4), +v.y.toFixed(4), +v.z.toFixed(4)); } }); return out; }"""
    def vie(nom):
        # deux robots ; relevés au même instant de leur vie : en marche (3 s), au rayon (1 s après que tous y sont), cassés (1 s après)
        pg.evaluate('__essai.lancerReparateurs(2)'); S = {}
        e = pg.evaluate("(() => { const A = __essai.REP.actifs; __essai.avancer(1/30); const a = [A[0].gr.visible, A[1].gr.visible, A[1].ombre.visible]; __essai.avancer(1.0); return a.concat([A[1].gr.visible]); })()")
        regle(nom + ' : le premier se montre tout de suite, le deuxième 0,9 s après', e == [True, False, False, True], e)
        pg.evaluate('__essai.avancer(2.0)'); S['marche'] = [pg.evaluate(sig, 0), pg.evaluate(sig, 1)]
        n = pg.evaluate("(() => { let n = 0; while (n < 1500 && !__essai.REP.actifs.every(r => r.etat === 'rayon')) { __essai.avancer(1/30); n++; } __essai.avancer(1.0); return n; })()")
        S['pas'] = n; S['rayon'] = [pg.evaluate(sig, 0), pg.evaluate(sig, 1)]
        e = pg.evaluate("__essai.REP.actifs.map(r => [r.rayon.visible, r.lueur.visible, r.tache.visible, +r.rayon.material.opacity.toFixed(2) > 0, +r.lueur.material.opacity.toFixed(2) > 0])")
        regle(nom + ' : au rayon, le rayon, la lueur de la lanterne et la tache sur l\'armure se voient', all(all(x) for x in e), e)
        v0 = pg.evaluate('__essai.armure.vie'); pg.evaluate('__essai.avancer(2.0)'); v1 = pg.evaluate('__essai.armure.vie')
        regle(nom + ' : ils soignent 10 points par seconde à deux', abs((v1 - v0) / 2.0 - 10) < 0.2, round((v1 - v0) / 2.0, 2))
        pg.evaluate("__essai.REP.actifs.slice().forEach(r => __essai.casserReparateur(r)); __essai.avancer(1.0)"); S['mort'] = [pg.evaluate(sig, 0), pg.evaluate(sig, 1)]
        pg.evaluate('__essai.avancer(2.3)')
        e = pg.evaluate("(() => { const R = __essai.REP, c = %s; return { reserve: R.reserve.length, caches: R.reserve.every(c), actifs: R.actifs.length, etats: R.reserve.map(r => r.etat) }; })()" % cache)
        regle(nom + ' : cassés, ils retournent dans la réserve, cachés', e['reserve'] == 4 and e['caches'] and e['actifs'] == 0 and all(x is None for x in e['etats']), e)
        return S
    def ecart(a, b): return max(abs(x - y) for x, y in zip(a[1:], b[1:])) if a[0] == b[0] and len(a) == len(b) else 9e9
    A = vie('première fois'); B = vie('deuxième fois (les mêmes robots resservent)'); C = vie('troisième fois')
    for quand in ('marche', 'rayon', 'mort'):
        d = max(ecart(A[quand][k], X[quand][k]) for X in (B, C) for k in (0, 1))
        regle('un robot qui ressert est exactement comme la première fois — ' + quand, d < 2e-3, 'plus grand écart : %.5f' % d)
    regle('ils mettent le même temps pour arriver', A['pas'] == B['pas'] == C['pas'], [A['pas'], B['pas'], C['pas']])
    e = pg.evaluate('({ prog: __essai.rendu.info.programs.length, tex: __essai.rendu.info.memory.textures })')
    regle('après trois passages : pas un programme de dessin de plus', e['prog'] == prog0, '%d → %d' % (prog0, e['prog']))
    # plus de robots que la réserve : trois sur la place, un cassé remplacé tout de suite, encore un
    pg.evaluate("__essai.lancerReparateurs(2); __essai.lancerReparateurs(1); __essai.avancer(2.0); __essai.casserReparateur(__essai.REP.actifs[0]); __essai.avancer(0.2); __essai.lancerReparateurs(1); __essai.avancer(0.2)")
    e = pg.evaluate("({ actifs: __essai.REP.actifs.map(r => r.etat), reserve: __essai.REP.reserve.length })")
    regle('trois debout et un qui tombe : la réserve est vide', sorted(e['actifs']) == ['marche', 'marche', 'marche', 'mort'] and e['reserve'] == 0, e)
    pg.evaluate("__essai.casserReparateur(__essai.REP.actifs.find(r => r.etat !== 'mort')); __essai.avancer(0.2); __essai.lancerReparateurs(1); __essai.avancer(1.5)")
    e = pg.evaluate("({ actifs: __essai.REP.actifs.map(r => r.etat), reserve: __essai.REP.reserve.length, vus: __essai.REP.actifs.filter(r => r.etat !== 'mort').every(r => r.gr.visible && r.op > 0.9) })")
    regle('réserve vide : un cinquième robot est fabriqué sur le moment, et il marche', sorted(e['actifs']) == ['marche', 'marche', 'marche', 'mort', 'mort'] and e['vus'], e)
    regle('jamais plus de trois debout', pg.evaluate("(() => { __essai.lancerReparateurs(2); return __essai.REP.actifs.filter(r => r.etat !== 'mort').length; })()") == 3)
    pg.evaluate("__essai.REP.actifs.slice().forEach(r => __essai.casserReparateur(r)); __essai.avancer(3.4)")
    e = pg.evaluate("(() => { const R = __essai.REP, c = %s; return { reserve: R.reserve.length, caches: R.reserve.every(c), actifs: R.actifs.length }; })()" % cache)
    regle('à la fin : cinq robots rangés, cachés', e['reserve'] == 5 and e['caches'] and e['actifs'] == 0, e)
    print('\ntout bon' if ok and not err else '\n*** à revoir ***', '; erreurs :', err[:4]); b.close()
