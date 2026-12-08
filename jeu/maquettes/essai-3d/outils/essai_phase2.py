# essai_phase2.py [tout|t1|t2|t3|photos] : la phase 2 en entier, les trois tiers enchaînés (6 décembre).
# Les règles de la Bible § 18.14, vérifiées dans la vraie page, le jeu avancé pas à pas :
#   t1 : le tirage du premier tiers, la bulle, le symbole, le faux Pisteur, le code, la mort ;
#   t2 : le tirage du deuxième tiers, le passage au troisième (les cristaux se brisent, les crevasses s'ouvrent) ;
#   t3 : les doigts d'énergie, le rayon d'une lanterne, la coque, la danse des anneaux, la fin.
#   photos : captures/phase2/*.jpg
import time, sys, os, json
from playwright.sync_api import sync_playwright
quoi = sys.argv[1] if len(sys.argv) > 1 else 'tout'
ok = True; err = []
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    def page(echelle=1):
        pg = b.new_page(viewport={'width': 844, 'height': 390}, device_scale_factor=echelle)
        pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
        for i in range(300):
            if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
            time.sleep(0.5)
        return pg
    vu = lambda pg, sel: pg.evaluate("getComputedStyle(document.querySelector('%s')).display !== 'none'" % sel)
    journal = lambda pg: pg.evaluate("__essai.P2.journal")

    if quoi in ('tout', 't1'):
        print('== premier tiers, la bulle, le code, la mort', flush=True)
        pg = page(); E = pg.evaluate
        regle('avant le combat : le bouton jaune « ▶ Combat », les boutons d\'essai', vu(pg, '#bCombat') and vu(pg, '#bCristaux') and not vu(pg, '#bPause') and E("getComputedStyle(document.querySelector('#bCombat')).backgroundColor") == 'rgb(255, 210, 58)')
        E("window.__pilote = true; __essai.avancer(0.2); __essai.P2.reg.pisteur = 3; document.querySelector('#bCombat').click(); __essai.avancer(0.1)")
        e = E("({ actif: __essai.P2.actif, tiers: __essai.P2.tiers, phase: __essai.P2.phase, vie: __essai.armure.vie, max: __essai.armure.vieMax, h: __essai.h.vie })")
        regle('le combat commence : premier tiers, l\'armure à 1 000, le héros à 100', e == {'actif': True, 'tiers': 1, 'phase': 'combat', 'vie': 1000, 'max': 1000, 'h': 100}, e)
        regle('pendant le combat : plus de boutons d\'essai, un bouton pause, les trois points des tiers', not vu(pg, '#bCristaux') and not vu(pg, '#bCoup') and not vu(pg, '#bCombat') and not vu(pg, '#bAcide') and vu(pg, '#bPause') and vu(pg, '#tiers') and vu(pg, '#bFeu'))
        # le tirage : 50 s de combat, le héros hors d'atteinte
        E("__essai.h.protege = 9999")
        t0 = time.time()
        for k in range(100): E("__essai.avancer(0.5)")
        J = [j for j in journal(pg) if j['quoi'] == 'attaque']; suite = [j['q'] for j in J]
        print('      tirage du premier tiers (50 s, %.0f s de calcul) :' % (time.time() - t0), ' '.join(suite), flush=True)
        regle('premier tiers : seulement cristaux, vague, coup de poing, réparateurs', set(suite) <= {'cristaux', 'vague', 'coup', 'reparateurs'} and len(suite) >= 6, len(suite))
        regle('jamais trois fois de suite la même attaque', not any(suite[i] == suite[i + 1] == suite[i + 2] for i in range(len(suite) - 2)))
        plante = False; bon = True
        for q in suite:
            if q == 'cristaux': bon = bon and not plante; plante = True
            elif q == 'vague': bon = bon and plante; plante = False
            elif q == 'coup': bon = bon and not plante
        regle('la vague seulement quand des cristaux sont plantés ; pas de coup de poing ni de nouveaux cristaux tant qu\'ils sont là', bon)
        ecarts = [round(J[i + 1]['t'] - J[i]['t'], 1) for i in range(len(J) - 1)]
        regle('jamais moins de 4 s entre deux attaques (sauf juste après une vague)', all(e >= 3.95 or suite[i] == 'vague' for i, e in enumerate(ecarts)), ecarts)
        regle('jamais plus de trois réparateurs debout', E("__essai.REP.actifs.filter(r => r.etat !== 'mort').length") <= 3)
        # la mort
        E("__essai.h.protege = 0; __essai.P2.prochaine = 999; for (const r of __essai.REP.actifs.slice()) __essai.casserReparateur(r)")
        v0 = E("__essai.armure.vie"); E("__essai.blesser(250); __essai.avancer(0.2)")
        e = E("({ terre: __essai.h.terre > 9, morts: __essai.P2.stats.morts, elig: __essai.p2Eligibles().map(x => x[0]) })")
        regle('à zéro : à terre pour 10 s ; pas de nouveau réparateur pendant ce temps', e['terre'] and e['morts'] == 1 and 'reparateurs' not in e['elig'], e)
        regle('à terre : le rond d\'attente', vu(pg, '#mort'))
        E("__essai.lancer('feu'); __essai.sauter(1, 0); __essai.avancer(1.0)")
        regle('à terre : ni sort, ni saut', E("!__essai.h.sort && !__essai.h.saut"))
        E("__essai.avancer(8.9)")
        e = E("({ terre: __essai.h.terre, vie: __essai.h.vie, prot: +__essai.h.protege.toFixed(1), x: +__essai.h.x.toFixed(1), y: +__essai.h.y.toFixed(1), libre: __essai.libre(__essai.h.x, __essai.h.y), arm: __essai.armure.vie })")
        regle('10 s après : relevé à 100, au milieu de la place, sur du sol libre, intouchable 4 s ; l\'armure a gardé sa vie', e['terre'] == 0 and e['vie'] == 100 and 3.5 < e['prot'] <= 4 and e['libre'] and abs(e['x'] - 10.6) < 3 and e['arm'] >= v0 - 0.01, e)
        E("__essai.blesser(60)"); a = E("__essai.h.vie"); E("__essai.avancer(4.2); __essai.blesser(60)"); c = E("__essai.h.vie")
        regle('intouchable 4 s, puis de nouveau vulnérable', a == 100 and c == 40, [a, c])
        # un gros coup coupe le sort ; un tic non
        E("__essai.h.vie = 100; __essai.lancer('feu'); __essai.avancer(1.0); __essai.blesser(5, 'tic')"); a = E("__essai.h.sort"); E("__essai.blesser(20)"); c = E("__essai.h.sort")
        regle('un dégât qui coule ne coupe pas le sort ; un gros coup le coupe', a == 'feu' and c is None, [a, c])
        # la bulle
        E("__essai.h.vie = 100; __essai.h.protege = 9999; __essai.armure.vie = 0; __essai.avancer(0.1)")
        e = E("({ phase: __essai.P2.phase, sym: __essai.P2.symbole, dans: __essai.SYMS.includes(__essai.P2.symbole), txt: document.querySelector('#symb span').textContent, barre: document.querySelector('#vieArmure b').textContent })")
        regle('à zéro : la bulle, et le symbole s\'affiche', e['phase'] == 'bulle' and e['dans'] and e['txt'] == e['sym'] and vu(pg, '#symb') and e['barre'].startswith('🛡'), e)
        # (8 déc. : sous la bulle, il ne fait plus d'attaque : il répare — essai_pause_reparation.py)
        n0 = E("__essai.P2.journal.length"); E("__essai.avancer(2.5)")
        regle('sous la bulle : plus aucune attaque ; il répare', not [j for j in E("__essai.P2.journal.slice(%d)" % n0) if j['quoi'] == 'attaque'] and E("__essai.armure.vie") == 5, E("__essai.armure.vie"))
        E("__essai.armure.vie = 0; __essai.P2.repareT = 0")
        E("__essai.blesserArmure(50)"); regle('sous la bulle : l\'armure ne perd plus rien', E("__essai.blesserArmure(50)") == 'bulle' and E("__essai.armure.vie") == 0)
        E("__essai.lancerReparateurs(1); __essai.avancer(0.3); const r = __essai.REP.actifs[__essai.REP.actifs.length - 1]; r.etat = 'leve'; r.t = 0.69; __essai.avancer(0.1)")
        regle('sous la bulle : un réparateur qui arrive ne donne plus rien (8 déc.)', E("__essai.P2.reserve") == 0, E("__essai.P2.reserve"))
        E("__essai.avancer(0.7)")
        e = E("({ cri: __essai.P2.cri, txt: document.querySelector('#cri span').textContent })")
        regle('le faux Pisteur crie son code (trois symboles) ; un bouton jaune « Code »', isinstance(e['cri'], list) and len(e['cri']) == 3 and vu(pg, '#cri') and not vu(pg, '#symb') and all(s in e['txt'] for s in e['cri']), e)
        pg.click('#bCode'); E("__essai.avancer(0.1)")
        regle('la fenêtre du code : douze symboles, trois cases ; le temps ralenti', vu(pg, '#code') and E("document.querySelectorAll('#code .touches button').length") == 12 and E("__essai.P2.code.ouvert && __essai.P2.code.ralenti > 0"))
        E("__essai.lancer('glace'); __essai.avancer(0.1)"); regle('devant la fenêtre : pas de sort', E("__essai.h.sort") is None)
        faux = E("__essai.SYMS.find(s => s !== __essai.P2.cri[0])")
        for s in [faux, faux, faux]: pg.click("#code .touches button:text-is('%s')" % s)
        E("__essai.avancer(0.1)")
        regle('un mauvais code : la fenêtre se ferme, la bulle reste', not vu(pg, '#code') and E("__essai.P2.phase") == 'bulle' and E("__essai.P2.stats.mauvais") == 1)
        pg.click('#bCode'); cri = E("__essai.P2.cri")
        for s in cri: pg.click("#code .touches button:text-is('%s')" % s)
        E("__essai.avancer(0.1)")
        regle('le bon code : « Attends tes amis », les réparateurs grillent', E("__essai.P2.phase") == 'amis' and vu(pg, '#amis') and not vu(pg, '#code') and E("__essai.REP.actifs.every(r => r.etat === 'mort')"))
        pg.click('#aGo'); E("__essai.avancer(0.1)"); regle('GO : la bulle tombe', E("__essai.P2.phase") == 'transfo' and not vu(pg, '#amis'))
        E("__essai.h.protege = 0; __essai.blesser(60)"); regle('entre deux tiers : rien ne touche le héros', E("__essai.h.vie") == 100)
        n = E("(() => { let n = 0; while (n < 900 && __essai.P2.phase === 'transfo') { __essai.avancer(1/30); n++; } return n; })()")
        e = E("({ tiers: __essai.P2.tiers, phase: __essai.P2.phase, vie: __essai.armure.vie, max: __essai.armure.vieMax, reserve: __essai.P2.reserve })")
        regle('le deuxième tiers commence : 1 000 points', e == {'tiers': 2, 'phase': 'combat', 'vie': 1000, 'max': 1000, 'reserve': 0}, [e, 'après %.1f s' % (n / 30)])
        pg.close()

    if quoi in ('tout', 't2'):
        print('== deuxième tiers, puis le passage au troisième', flush=True)
        pg = page(); E = pg.evaluate
        E("window.__pilote = true; __essai.P2.reg.pisteur = 2; __essai.demarrerCombat(2, true); __essai.h.protege = 9999; __essai.avancer(0.1)")
        t0 = time.time()
        for k in range(90): E("__essai.avancer(0.5)")
        J = [j for j in journal(pg) if j['quoi'] == 'attaque']; suite = [j['q'] for j in J]
        print('      tirage du deuxième tiers (45 s, %.0f s de calcul) :' % (time.time() - t0), ' '.join(suite), flush=True)
        regle('deuxième tiers : cristaux, vague, mains, orbes ; plus de coup de poing ni de réparateurs', set(suite) <= {'cristaux', 'vague', 'main', 'orbe'} and len(suite) >= 5 and ('main' in suite or 'orbe' in suite), len(suite))
        regle('jamais trois fois de suite la même attaque', not any(suite[i] == suite[i + 1] == suite[i + 2] for i in range(len(suite) - 2)))
        regle('la lanterne de droite est rouge', E("__essai.OR.voulu") == 1)
        # vers le troisième tiers : on attend d'avoir des cristaux plantés, puis la bulle et le code
        E("__essai.P2.prochaine = 999; window.__p2Force = null")
        n = E("(() => { let n = 0; while (n < 1500 && (__essai.vague.t >= 0 || __essai.ZN.q || __essai.vague.tc >= 0 || __essai.CP.t >= 0)) { __essai.avancer(1/30); n++; } return n; })()")
        if not E("__essai.cristaux().length"): E("__essai.lancerCristaux(); __essai.avancer(4.5)")
        regle('des cristaux sont plantés avant le passage', E("__essai.cristaux().length > 0 && __essai.cristaux().every(c => c.etat === 'plante')"), E("[__essai.cristaux().map(c => c.etat).join(' '), __essai.vague.t, __essai.vague.tc]"))
        E("__essai.armure.vie = 0; __essai.avancer(2.3); __essai.ouvrirCode(); for (const s of __essai.P2.cri) __essai.taperCode(s); __essai.avancer(0.1)")
        regle('le code du deuxième tiers', E("__essai.P2.phase") == 'amis'); E("__essai.partirGo()")
        n = E("(() => { let n = 0; while (n < 900 && __essai.P2.phase === 'transfo') { __essai.avancer(1/30); n++; } return n; })()")
        e = E("({ tiers: __essai.P2.tiers, phase: __essai.P2.phase, crev: __essai.crev.ouvert, cristaux: __essai.cristaux().length, vie: __essai.armure.vie, libre: __essai.libre(__essai.h.x, __essai.h.y) })")
        regle('le troisième tiers : les cristaux se sont brisés, les crevasses sont ouvertes, 1 000 points ; le héros n\'est pas dans une crevasse', e == {'tiers': 3, 'phase': 'combat', 'crev': True, 'cristaux': 0, 'vie': 1000, 'libre': True}, [e, 'après %.1f s' % (n / 30)])
        E("__essai.avancer(8)")
        regle('troisième tiers : rien que des doigts au tirage', [j['q'] for j in journal(pg) if j['quoi'] == 'attaque' and j['t'] > 0][-1] == 'doigts')
        regle('ni cristaux, ni vague, ni main, ni orbe au troisième tiers', E("__essai.p2Eligibles().length") == 0)
        pg.close()

    if quoi in ('tout', 't3'):
        print('== troisième tiers : les doigts, le rayon, la coque, la danse, la fin', flush=True)
        pg = page(); E = pg.evaluate
        E("window.__pilote = true; __essai.P2.reg.pisteur = 2; __essai.demarrerCombat(3, true); __essai.avancer(2.5); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999")
        R = E("__essai.P2R")
        # les doigts
        E("__essai.h.x = 10.6; __essai.h.y = 15; __essai.lancerDoigts()")
        a = E("__essai.T3.doigts.a"); ec = [round((a[i + 1] - a[i]) * 180 / 3.14159265, 1) for i in range(4)]
        regle('les doigts : cinq lignes, 30° entre deux, en éventail devant lui', len(a) == 5 and ec == [30, 30, 30, 30] and 0.2 < a[0] < 0.8, [round(x, 2) for x in a])
        import math
        sur = [10.62 + math.cos(a[2]) * 8, 0.25 + math.sin(a[2]) * 8]; entre = [10.62 + math.cos((a[1] + a[2]) / 2) * 9, 0.25 + math.sin((a[1] + a[2]) / 2) * 9]
        regle('sur une ligne / entre deux lignes', E("__essai.surDoigt(__essai.T3.doigts.a, %f, %f)" % tuple(sur)) and not E("__essai.surDoigt(__essai.T3.doigts.a, %f, %f)" % tuple(entre)))
        E("__essai.h.x = %f; __essai.h.y = %f; __essai.avancer(1.9)" % tuple(entre)); v1 = E("__essai.h.vie"); E("__essai.avancer(0.3)"); v2 = E("__essai.h.vie")
        regle('entre deux lignes : rien, même quand elles éclatent', v1 == 100 and v2 == 100 and E("__essai.T3.doigts.a[2]") == a[2], [v1, v2])
        E("__essai.avancer(1.0); __essai.lancerDoigts()"); a = E("__essai.T3.doigts.a"); sur = [10.62 + math.cos(a[1]) * 7, 0.25 + math.sin(a[1]) * 7]
        E("__essai.h.x = %f; __essai.h.y = %f; __essai.avancer(1.9)" % tuple(sur)); v1 = E("__essai.h.vie"); E("__essai.avancer(0.2)"); v2 = E("__essai.h.vie")
        regle('sur une ligne : rien pendant les 2 s où elle s\'allume, puis 60 points', v1 == 100 and v2 == 40, [v1, v2])
        E("__essai.avancer(3); __essai.h.vie = 100; __essai.h.x = 10.6; __essai.h.y = 15")
        # le rayon
        E("__essai.armure.vie = 500; __essai.lancerRayon('or'); __essai.avancer(2.9)"); v0 = E("__essai.armure.vie")
        E("__essai.avancer(0.3); __essai.avancer(1.0)"); v1 = E("__essai.armure.vie")
        regle('le rayon : 3 s sans soigner, puis Grosbec reprend de la vie (environ 5 par seconde au début ; 10 avant le 6 décembre, 14 h)', v0 == 500 and 4.5 < v1 - 500 < 8.5, [v0, round(v1, 1)])
        E("__essai.lancerDoigts()"); a = E("__essai.T3.doigts.a"); ec = [round((a[i + 1] - a[i]) * 180 / 3.14159265, 1) for i in range(4)]
        trace = E("(() => { const L = __essai.RECEP.or, out = []; for (let u = 0; u <= 1; u += 0.02) { const x = L.x + (10.62 - L.x) * u, y = L.y + (-9.45 - L.y) * u; if (y > 0.5) out.push(__essai.surDoigt(__essai.T3.doigts.a, x, y, 0.3)); } return out; })()")
        regle('avec un rayon : la main se resserre (22°), et aucun doigt sur le rayon', ec == [22, 22, 22, 22] and not any(trace), ec)
        E("__essai.T3.doigts = null; __essai.h.x = 2.6; __essai.h.y = 13.6; __essai.avancer(0.1)"); va = E("__essai.armure.vie"); E("__essai.lancer('glace'); __essai.avancer(2.05)")
        e = E("({ coupe: __essai.T3.rayon.coupe, arm: __essai.armure.vie, h: __essai.h.vie, tirs: __essai.tirs.length })")
        regle('on se met dedans : il est coupé, Grosbec ne reprend plus rien, on perd 15 points par seconde, et le sort part quand même', e['coupe'] and abs(e['arm'] - va) < 0.01 and e['h'] == 70 and e['tirs'] >= 1, e)
        E("__essai.h.x = 10.6; __essai.h.y = 15; __essai.avancer(0.2)"); regle('on en sort : il soigne de nouveau', E("__essai.T3.rayon.coupe") is False)
        E("__essai.avancer(5.5)"); e = E("({ r: !!__essai.T3.rayon, arm: __essai.armure.vie })")
        regle('le rayon dure 8 s (après ses 3 s de répit) ; laissé faire, il soigne de plus en plus', not e['r'] and e['arm'] - va > 60, [round(e['arm'] - 500, 1)])
        E("__essai.h.vie = 100; __essai.lancerRayon('rouge'); __essai.avancer(0.5); __essai.blesser(200); __essai.avancer(0.6)")
        regle('le héros mort : plus de rayon', E("!__essai.T3.rayon") and E("__essai.h.terre > 0"))
        E("__essai.T3.tR = 0; __essai.avancer(0.3)"); regle('pas de nouveau rayon tant qu\'il est à terre', E("!__essai.T3.rayon")); E("__essai.T3.tR = 9999; __essai.avancer(10.5); __essai.h.protege = 0")
        # la coque
        E("__essai.armure.vie = 500; __essai.lancerCoque(); __essai.avancer(0.8 + 0.5)"); r = [E("__essai.blesserArmure(10)") for k in range(4)]; e1 = E("({ arm: __essai.armure.vie, pv: __essai.T3.coque.pv })")
        r5 = E("__essai.blesserArmure(10)"); E("__essai.avancer(0.5)"); r6 = E("__essai.blesserArmure(10)")
        regle('la coque prend les coups à la place de Grosbec ; à 50 points elle casse, et il redevient vulnérable', r == ['coque'] * 4 and e1 == {'arm': 500, 'pv': 10} and r5 == 'coque' and r6 == 10 and E("__essai.armure.vie") == 490, [r, e1, r5, r6])
        E("__essai.h.vie = 100; __essai.lancerCoque(); __essai.avancer(0.8 + 9.9)"); v1 = E("__essai.h.vie"); E("__essai.avancer(0.3)"); v2 = E("__essai.h.vie")
        regle('pas cassée en 10 s : elle explose dans toute la place, 60 points', v1 == 100 and v2 == 40, [v1, v2])
        E("__essai.avancer(3); __essai.h.vie = 100")
        # la danse des anneaux
        E("__essai.lancerDoigts(); __essai.lancerDanse(); __essai.avancer(0.05)")
        regle('la danse arrive toute seule : plus de doigts', E("!__essai.T3.doigts"))
        D = R['danse']; T = D['dure'] / len(D['motif']); vies = []
        for k, sur_k in enumerate(D['motif']):
            y = -9.45 + D['r0'] + (sur_k + 0.5) * D['w']
            E("__essai.h.x = 10.62; __essai.h.y = %f; __essai.h.pousse = null" % min(y, 18.6)); E("__essai.avancer(%f)" % T); vies.append(E("__essai.h.vie"))
        E("__essai.avancer(0.3)")
        regle('dans l\'anneau sûr à chaque pas (il avance vers le fond puis revient) : aucun dégât pendant les 20 s', vies == [100] * 9 and E("!__essai.T3.danse"), vies)
        E("__essai.avancer(1); __essai.lancerDanse(); __essai.h.x = 10.62; __essai.h.y = 2.0"); vies = []
        for k in range(4): E("__essai.avancer(%f)" % T); vies.append(E("__essai.h.vie"))
        regle('sans bouger du premier anneau : rien au premier pas, puis 30 points par anneau raté', vies == [100, 70, 40, 10], vies)
        E("__essai.T3.danse = null; __essai.avancer(1); __essai.h.vie = 100")
        # sous la bulle du troisième tiers : ni rayon ni coque ; puis la fin
        E("__essai.lancerCoque(); __essai.lancerRayon('or'); __essai.avancer(0.2); __essai.armure.vie = 0; __essai.avancer(0.6); __essai.T3.tR = 0; __essai.T3.tC = 0; __essai.avancer(0.5)")
        regle('sous la bulle du troisième tiers : ni rayon ni coque', E("__essai.P2.phase") == 'bulle' and E("!__essai.T3.rayon && !__essai.T3.coque"))
        E("__essai.T3.tR = __essai.T3.tC = 9999; __essai.avancer(2); __essai.ouvrirCode(); for (const s of __essai.P2.cri) __essai.taperCode(s); __essai.avancer(0.1)")
        regle('le dernier code : « Attends tes amis » ; GO : l\'armure explose', E("__essai.P2.phase") == 'amis' and E("__essai.partirGo()") and E("__essai.P2.phase") == 'explose')
        E("__essai.avancer(3.6)")
        e = E("({ fini: __essai.P2.fini, armure: __essai.armure.m.visible, txt: document.querySelector('#finT').textContent })")
        regle('la fin : l\'armure est détruite, l\'écran de fin et son bouton jaune « ▶ Rejouer »', e['fini'] and not e['armure'] and vu(pg, '#fin') and '⏱' in e['txt'] and '☠' in e['txt'], e)
        pg.close()

    if quoi == 'photos':
        from PIL import Image
        sortie = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'captures', 'phase2'); os.makedirs(sortie, exist_ok=True)
        pg = page(2); E = pg.evaluate
        def photo(nom): time.sleep(1.4); pg.screenshot(path='/tmp/p2-%s.png' % nom); Image.open('/tmp/p2-%s.png' % nom).convert('RGB').save(os.path.join(sortie, nom + '.jpg'), quality=86); print('  photo', nom, flush=True)
        E("window.__pilote = true; __essai.avancer(0.3)"); photo('00-avant-le-combat')
        E("__essai.P2.reg.pisteur = 2; __essai.demarrerCombat(3, true); __essai.avancer(2.5); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999")
        E("__essai.h.x = 9.4; __essai.h.y = 9; __essai.lancerDoigts(); __essai.avancer(1.7)"); photo('t3-doigts')
        E("__essai.avancer(0.38)"); photo('t3-doigts-eclat')
        E("__essai.avancer(2); __essai.h.vie = 100; __essai.h.terre = 0; __essai.armure.vie = 600; __essai.lancerRayon('or'); __essai.avancer(4.2)"); photo('t3-rayon')
        E("__essai.h.x = 2.9; __essai.h.y = 12.6; __essai.avancer(0.9)"); photo('t3-rayon-coupe')
        E("__essai.h.x = 9.4; __essai.h.y = 9; __essai.avancer(7); __essai.h.vie = 100; __essai.lancerCoque(); __essai.avancer(0.8 + 5.5)"); photo('t3-coque')
        E("__essai.T3.coque.pv = 1; __essai.blesserArmure(10); __essai.avancer(3); __essai.h.x = 10.6; __essai.h.y = 6.2; __essai.lancerDanse(); __essai.avancer(2.22 + 1.1)"); photo('t3-danse')
        E("__essai.avancer(0.28)"); photo('t3-danse-eclat')
        E("__essai.T3.danse = null; __essai.avancer(1); __essai.h.vie = 100; __essai.blesser(200); __essai.avancer(4)"); photo('mort')
        E("__essai.avancer(6.5)"); photo('releve')
        E("__essai.armure.vie = 0; __essai.avancer(0.8)"); photo('bulle-symbole')
        E("__essai.avancer(2.0)"); photo('bulle-cri')
        E("__essai.ouvrirCode(); __essai.taperCode(__essai.P2.cri[0]); __essai.avancer(0.1)"); photo('code')
        E("__essai.taperCode(__essai.P2.cri[1]); __essai.taperCode(__essai.P2.cri[2]); __essai.avancer(0.3)"); photo('amis')
        E("__essai.partirGo(); __essai.avancer(1.0)"); photo('fin-explosion')
        E("__essai.avancer(3)"); photo('fin')
        pg.close()
    print('\ntout bon' if ok and not err else '\n*** à revoir ***', '; erreurs :', err[:5]); b.close()
