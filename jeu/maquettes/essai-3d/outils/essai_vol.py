# essai_vol.py : la rune de feu du Sage en morceaux (9 déc.) — dans la vraie page, le jeu avancé pas à pas (1/60 s) :
#  - chaque moment joue SON morceau (la préparation, le départ, le vol, l'écrasement), une fois, et plus les anciens sons ;
#  - le son du vol dure exactement le trajet (« si le trajet est long, le son il est long. Si le trajet est court, le son il est court ») :
#    à CHAQUE pas, il y a autant de vols qui s'entendent que de runes en l'air ; il part au pas où la rune part, il est coupé au pas où elle
#    arrive ; de près, de la place, du fond : trois durées différentes ;
#  - arrêtée par un cristal ou par la bulle : coupé pareil, et le feu s'écrase quand même ;
#  - plus la rune s'éloigne du héros, plus son vol baisse (10 h 43 : « plus il s'éloigne, plus le son est baissé ») ;
#  - la glace du Sage n'a pas changé ; l'Alchimiste non plus.
# (Le navigateur d'essai dessine à 3 images par seconde : on ne compare pas des secondes d'horloge, on compte des pas de jeu. Le dessin est
#  débranché pendant l'essai, pour aller vite.)
# Servir site/ d'abord : python3 serveur_csp.py ../site 8766
import time, sys
from playwright.sync_api import sync_playwright
ok = True; err = []
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
NOMS = ['soinRuneCharge', 'soinRune', 'glaceCharge', 'glaceAllume', 'glaceVol', 'glaceImpact', 'soinCharge', 'soinEau', 'soin', 'sageSoin', 'alchSoin', 'alchFiole', 'alchFioleFeu', 'alchFioleGlace', 'alchFioleSoin', 'alchLance', 'alchVerre', 'alchChargeGlace', 'alchImpactGlace', 'sageFeuCharge', 'sageFeuAllume', 'sageFeuVol', 'sageFeuImpact', 'sageChargeFeu', 'sagePartFeu', 'impactFeu', 'impactBulle', 'impactCristal', 'alchChargeFeu', 'alchPart', 'partFeu', 'alchImpactFeu', 'sageChargeGlace', 'sagePartGlace', 'impactGlace']
# lance un sort et avance jusqu'à ce qu'il soit arrivé ; rend les sons joués, le pas du départ, le pas de l'arrivée, et le nombre de pas où « vols qui s'entendent ≠ runes en l'air »
SUIVRE = """([sort, noms]) => { const S = __essai.SONS, V = n => S.vrais[n] || 0, a = {}; for (const n of noms) a[n] = V(n);
  const fab0 = JSON.stringify(S.fabriques);
  const VV = () => V('sageFeuVol') + V('glaceVol'), v0 = VV(), f0 = S.joues.volFin || 0, t0 = __essai.tirs.length; let depart = -1, arrivee = -1, faux = 0;
  S.volBas = 1; __essai.lancer(sort);
  for (let k = 0; k < 900; k++) { __essai.avancer(1 / 60); const n = __essai.tirs.length - t0, vols = (VV() - v0) - ((S.joues.volFin || 0) - f0);
    if (%s && vols !== n) faux++;
    if (depart < 0 && n > 0) depart = k; if (depart >= 0 && n <= 0) { arrivee = k; break; } }
  for (let k = 0; k < 20; k++) __essai.avancer(1 / 60);
  const d = {}; for (const n of noms) if (V(n) !== a[n]) d[n] = V(n) - a[n];
  return { d, depart, arrivee, faux, pas: arrivee - depart, y: __essai.h.y, bas: S.volBas, fab: JSON.stringify(S.fabriques) !== fab0 ? JSON.stringify(S.fabriques) + ' (avant : ' + fab0 + ')' : '' }; }"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    for q in ('sage', 'alchimiste'):
        print('== ' + q, flush=True)
        pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.on('pageerror', lambda e: err.append(str(e)[:300]))
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('%s')" % q); E = pg.evaluate
        for i in range(300):
            if E('!!(window.__essai&&window.__essai.pret)'): break
            time.sleep(0.5)
        E('window.__pilote = true; __essai.sonInit()')
        for i in range(500):
            if E('__essai.SONS.aCharger > 0 && __essai.SONS.charges + __essai.SONS.rates >= __essai.SONS.aCharger'): break
            time.sleep(0.5)
        regle('tous les sons sont arrivés (aucun raté)', E('__essai.SONS.rates') == 0, E('[__essai.SONS.charges, __essai.SONS.rates, __essai.SONS.aCharger]'))
        E('__essai.rendu.render = function () {}')   # (le dessin débranché : seul le jeu avance)
        def suivre(sort, compte=True):   # (et, à chaque sort : AUCUN son fabriqué ne doit s'ajouter — le 9 déc. à 11 h, une ligne mal coupée laissait jouer l'ancienne petite mélodie du luth sous la vraie préparation ; Romain : « enlève-moi la petite musique »)
            r = pg.evaluate(SUIVRE % ('true' if compte else 'false'), [sort, NOMS]); regle('%s, %s : aucun son fabriqué' % (q, sort), r['fab'] == '', r['fab']); return r
        pas = []; bas = []
        for lieu, y in (('de près', 0.0), ('de la place', 6.0), ('du fond', 12.5)):
            E("__essai.h.x = 10.6; __essai.h.y = %f; __essai.avancer(0.2)" % y); time.sleep(0.25); r = suivre('feu'); pas.append(r['pas']); bas.append(r['bas'])
            if q == 'sage':
                regle('%s (y = %.1f) : la préparation, le départ, le vol et l\'écrasement, une fois chacun, et aucun ancien son' % (lieu, r['y']), r['d'] == {'sageFeuCharge': 1, 'sageFeuAllume': 1, 'sageFeuVol': 1, 'sageFeuImpact': 1}, r['d'])
                regle('%s : le vol s\'entend exactement tant que la rune est en l\'air (%d pas, soit %.2f s)' % (lieu, r['pas'], r['pas'] / 60), r['faux'] == 0 and r['pas'] > 3, 'pas où ça ne colle pas : %d' % r['faux'])
            else:
                regle('%s : la fiole de feu de l\'Alchimiste — la potion qui bouillonne, le lancer, le vol du feu coupé à l\'arrivée, le feu qui s\'écrase ; plus aucun ancien son' % lieu, r['d'] == {'alchFioleFeu': 1, 'alchLance': 1, 'sageFeuVol': 1, 'sageFeuImpact': 1} and r['faux'] == 0, [r['d'], r['faux']])
        if q == 'sage':
            regle('plus la rune s\'éloigne, plus son vol baisse (le niveau à l\'arrivée : de près, de la place, du fond)', bas[0] > bas[1] > bas[2] and 0.55 < bas[0] < 0.8 and bas[2] <= 0.25, ['%.2f' % x for x in bas])
            regle('trajet court → son court, trajet long → son long', pas[0] < pas[1] < pas[2] and pas[2] > 1.5 * pas[0], ['%.2f s' % (x / 60) for x in pas])
            time.sleep(0.25); r = suivre('glace')
            regle('la glace du Sage : la glace qui se forme, le craquement du départ, le vent du vol coupé à l\'arrivée, la glace qui éclate', r['d'] == {'glaceCharge': 1, 'glaceAllume': 1, 'glaceVol': 1, 'glaceImpact': 1} and r['faux'] == 0, [r['d'], r['faux']])
            time.sleep(0.25); E("__essai.h.vie = Math.max(1, __essai.h.vie - 30)"); r = suivre('soin', False)
            regle('le soin du Sage : un souffle d\'énergie qui monte, puis une vague douce — ni musique ni eau', r['d'].get('soinRuneCharge') == 1 and r['d'].get('soinRune') == 1 and not any(k in r['d'] for k in ('soin', 'sageSoin', 'soinEau')), r['d'])
            # sur la bulle, la coque, un cristal : c'est toujours le feu qui s'écrase (plus les anciens sons de bulle et de cristal)
            for sur in ('bulle', 'coque', 'cristal', 'armure'):
                time.sleep(0.2); a = E("(n => n.map(k => __essai.SONS.vrais[k] || 0))(['sageFeuImpact', 'impactBulle', 'impactCristal', 'impactFeu'])"); E("__essai.son('impact', { q: 'feu', sur: '%s' })" % sur)
                z = E("(n => n.map(k => __essai.SONS.vrais[k] || 0))(['sageFeuImpact', 'impactBulle', 'impactCristal', 'impactFeu'])")
                regle('la rune de feu sur « %s » : le feu qui s\'écrase, et lui seul' % sur, [z[i] - a[i] for i in range(4)] == [1, 0, 0, 0], [z[i] - a[i] for i in range(4)])
        if q == 'alchimiste':
            time.sleep(0.25); r = suivre('glace')
            regle('la fiole de glace de l\'Alchimiste : la potion, le lancer, le verre qui se brise ; pas de vol', r['d'] == {'alchFioleGlace': 1, 'alchLance': 1, 'alchVerre': 1}, r['d'])
            time.sleep(0.25); E("__essai.h.vie = Math.max(1, __essai.h.vie - 30)"); r = suivre('soin', False)
            regle('le soin de l\'Alchimiste : la potion, puis des bulles — plus de musique', r['d'].get('alchFioleSoin') == 1 and r['d'].get('soinEau') == 1 and not any(k in r['d'] for k in ('soin', 'alchSoin', 'alchFiole')), r['d'])
        if q == 'sage':   # (10 h 46) le sort en attente, comme dans World of Warcraft : un seul, le dernier touché ; il part quand l'autre est parti
            time.sleep(0.25); E("__essai.h.y = 6; __essai.avancer(0.3)")
            r = E("""(() => { const e = __essai, B = id => document.getElementById(id).classList.contains('suivant'), o = {};
              e.lancer('feu'); e.avancer(1); e.lancer('soin'); o.soinAttend = B('bSoin'); e.lancer('glace'); o.glaceRemplace = B('bGlace') && !B('bSoin'); o.encore = e.h.sort;
              e.avancer(2.1); o.apres = e.h.sort; o.plusMarque = !B('bGlace'); e.avancer(0.5); e.lancer('feu'); o.feuAttend = B('bFeu'); e.avancer(1.2); o.puis = e.h.sort; e.avancer(3.3); o.fin = e.h.sort || null; return o; })()""")
            regle('un sort touché pendant un autre attend (un seul : le dernier), puis part tout seul', r == {'soinAttend': True, 'glaceRemplace': True, 'encore': 'feu', 'apres': 'glace', 'plusMarque': True, 'feuAttend': True, 'puis': 'feu', 'fin': None}, r)
            a = E("__essai.SONS.vrais.icone || 0"); time.sleep(0.1); E("document.getElementById('bGlace').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true }))"); time.sleep(0.1)
            regle('toucher une icône : le petit tapotement', E("__essai.SONS.vrais.icone || 0") == a + 1, [a, E("__essai.SONS.vrais.icone || 0")])
        pg.close()
    print('aucune erreur dans la page' if not err else 'erreurs : ' + str(err[:4]))
    print('TOUT EST BON' if ok and not err else 'IL Y A DES RATÉS'); b.close()
