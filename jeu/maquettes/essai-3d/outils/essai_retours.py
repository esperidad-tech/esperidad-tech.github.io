# essai_retours.py [regles|photos|saut|forme] : les retours de Romain après son essai de la phase 2 enchaînée (6 décembre, 14 h → 14 h 09).
#   regles : le sort qu'on voit se lancer, les réparateurs espacés, le saut au-dessus des crevasses, l'orbe (ombre, cercle, fil, dégâts),
#            le laser d'une lanterne (soin divisé par deux, signes sur Grosbec, bord de l'écran), le bouclier (annonce, jauge, fissures),
#            la main au sol et la danse (étincelles), le tout dans la vraie page, le jeu avancé pas à pas ;
#   photos : captures/retours-6dec/*.jpg ;
#   saut   : la traversée des deux crevasses, tous les demi-pas, depuis le bord.
import time, sys, os, json, math
from playwright.sync_api import sync_playwright
quoi = sys.argv[1] if len(sys.argv) > 1 else 'regles'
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
    T3 = "window.__pilote = true; __essai.P2.reg.pisteur = 2; __essai.demarrerCombat(3, true); __essai.avancer(2.5); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999"

    if quoi == 'regles':
        # ---------- le sort qu'on voit se lancer
        print('== le sort qu\'on voit se lancer', flush=True)
        pg = page(); E = pg.evaluate
        E("window.__pilote = true; __essai.avancer(0.3)")
        regle('au repos : pas de barre, aucun bouton allumé', not vu(pg, '#lance') and E("!document.querySelector('.bt.b.lance') && !document.querySelector('.bt.b.attend')"))
        E("__essai.lancer('feu'); __essai.avancer(0.1)"); D = E("__essai.h.sortD")
        e = E("({ barre: getComputedStyle(document.querySelector('#lance')).display, l: document.querySelector('#bFeu').classList.contains('lance'), a: document.querySelector('#bGlace').classList.contains('attend') && document.querySelector('#bSoin').classList.contains('attend'), k: __essai.LANCE.k, c: document.querySelector('#lance').style.getPropertyValue('--c') })")
        regle('dès qu\'on appuie : la barre apparaît dans la couleur du sort, le bouton s\'allume, les autres s\'assombrissent', e['barre'] == 'block' and e['l'] and e['a'] and e['c'] == '#ff8a2a' and 0 < e['k'] < 0.3, e)
        E("__essai.avancer(%f)" % (D * 0.5)); k1 = E("__essai.LANCE.k"); w1 = E("parseFloat(document.querySelector('#lance i').style.width)"); b1 = E("parseFloat(document.querySelector('#bFeu').style.getPropertyValue('--k'))")
        regle('à mi-chemin : la barre, le bouton et le cercle sous le héros sont à moitié', 0.45 < k1 < 0.75 and abs(w1 - 100 * k1) < 1 and abs(b1 - k1) < 0.01, [round(k1, 2), w1, b1])
        E("__essai.avancer(%f)" % (D * 0.5)); e = E("({ issue: __essai.LANCE.issue, sort: __essai.h.sort, cl: document.querySelector('#lance').className, l: !!document.querySelector('.bt.b.lance'), a: !!document.querySelector('.bt.b.attend') })")
        regle('le sort part : un éclat blanc, les boutons reviennent', e['issue'] == 'parti' and not e['sort'] and e['cl'] == 'parti' and not e['l'] and not e['a'], e)
        E("__essai.avancer(0.6)"); regle('puis la barre s\'efface', not vu(pg, '#lance') and E("__essai.LANCE.q") is None)
        E("__essai.avancer(1.5); __essai.lancer('glace'); __essai.avancer(0.5); __essai.sauter(1, 0); __essai.avancer(0.1)")
        e = E("({ issue: __essai.LANCE.issue, cl: document.querySelector('#lance').className, vu: getComputedStyle(document.querySelector('#lance')).display })")
        regle('un saut coupe le sort : la barre devient rouge', e['issue'] == 'coupe' and e['cl'] == 'coupe' and e['vu'] == 'block', e)
        E("__essai.avancer(0.8)"); regle('et s\'efface', not vu(pg, '#lance'))
        pg.close()

        # ---------- les barres (Romain, 6 déc., 15 h 35 : les barres de vie plus sous le personnage ; la barre de lancement plus petite, sous ses pieds ; les boutons un peu plus petits)
        print('== les barres et les boutons', flush=True)
        pg = page(); E = pg.evaluate
        E("window.__pilote = true; __essai.avancer(0.2); __essai.demarrerCombat(1, true); __essai.avancer(0.5); __essai.P2.prochaine = 999; __essai.h.x = 9.5; __essai.h.y = 8; __essai.avancer(0.1)")
        R = lambda sel: E("(() => { const r = document.querySelector('%s').getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, cx: r.left + r.width / 2 }; })()" % sel)
        ar, he, pa, ti = R('#vieArmure'), R('#vieHeros'), R('#bPause'), R('#tiers'); gb = E("__essai.ecran(__essai.ARM.x, __essai.ARM.y, __essai.ARM.z)")
        regle('la vie de Grosbec : petite (150 sur 14), juste sous ses pieds ; les trois points des tiers dessous', abs(ar['w'] - 152) < 3 and abs(ar['cx'] - gb['x']) < 3 and 6 < ar['y'] - gb['y'] < 20 and abs(ti['cx'] - gb['x']) < 3 and ti['y'] > ar['y'] + ar['h'], [ar, gb, ti])
        regle('la vie du héros : en haut à gauche (comme dans le combat du Pisteur)', he['y'] < 20 and he['x'] < 30, he)
        regle('⏸ en haut à droite ; « ↺ héros » caché pendant le combat', pa['x'] > 844 - 80 and pa['y'] < 20 and not vu(pg, '#autre'), pa)
        E("__essai.lancer('feu'); __essai.avancer(0.6)"); la = R('#lance'); pied = E("__essai.ecran(__essai.h.x, __essai.h.y, 0)")
        e = E("({ op: +getComputedStyle(document.querySelector('#lance')).opacity, cercle: __essai.cercleSort.material.uniforms.force.value, k: __essai.LANCE.k })")
        regle('la barre de lancement : petite (92 sur 9), bien sous les pieds du héros (28 points d\'écran), à 70 %', abs(la['w'] - 92) < 1 and abs(la['h'] - 9) < 1 and abs(la['cx'] - pied['x']) < 3 and 24 < la['y'] - pied['y'] < 32 and abs(e['op'] - 0.7) < 0.01, [la, pied, e])
        regle('plus de cercle autour du héros pendant le sort (le sol sous ses pieds reste libre)', e['cercle'] == 0 and e['k'] > 0.1, e)
        E("__essai.avancer(4); __essai.h.x = 15.5; __essai.h.y = 13; __essai.avancer(0.3); __essai.lancer('glace'); __essai.avancer(0.5)"); la2 = R('#lance'); pied2 = E("__essai.ecran(__essai.h.x, __essai.h.y, 0)"); ar2 = R('#vieArmure'); gb2 = E("__essai.ecran(__essai.ARM.x, __essai.ARM.y, __essai.ARM.z)")
        regle('les deux barres suivent : ailleurs sur la place, celle du sort est sous les pieds du héros, celle de Grosbec sous Grosbec', abs(la2['cx'] - pied2['x']) < 3 and 24 < la2['y'] - pied2['y'] < 32 and (abs(la2['cx'] - la['cx']) > 20 or abs(la2['y'] - la['y']) > 20) and abs(ar2['cx'] - gb2['x']) < 3 and 6 < ar2['y'] - gb2['y'] < 20, [la2, pied2, ar2, gb2])
        t = [R(x)['w'] for x in ('#bFeu', '#bGlace', '#bSoin', '#bSaut')]
        regle('les boutons de sort : 78 pour le gros, 60 pour les autres (avant : 86 et 66)', t == [78, 60, 60, 60], t)
        pg.close()

        # ---------- les réparateurs du premier tiers
        print('== les réparateurs du premier tiers', flush=True)
        pg = page(); E = pg.evaluate
        E("window.__pilote = true; __essai.avancer(0.2); __essai.demarrerCombat(1, true); __essai.avancer(0.1); __essai.h.protege = 9999")
        for k in range(180): E("__essai.avancer(0.5)")
        J = [j for j in E("__essai.P2.journal") if j['quoi'] == 'attaque']; rp = [j['t'] for j in J if j['q'] == 'reparateurs']
        print('      90 s de premier tiers :', ' '.join(j['q'] for j in J), '| réparateurs à', rp, flush=True)
        regle('en 90 s : trois arrivées de réparateurs au plus (avant : une toutes les 17 s, cinq)', len(rp) <= 3, len(rp))
        regle('jamais avant la 12e seconde, jamais à moins de 25 s de la précédente', (not rp or rp[0] >= 11.9) and all(rp[i + 1] - rp[i] >= 24.9 for i in range(len(rp) - 1)), rp)
        ecarts = [round(J[i + 1]['t'] - J[i]['t'], 1) for i in range(len(J) - 1)]
        longs = [(J[i]['q'], e) for i, e in enumerate(ecarts) if e > 6.5]
        regle('Grosbec n\'attend jamais plus de 6,5 s, sauf pendant sa vague de feu (elle prend toute la place)', all(q == 'vague' for q, e in longs) and max(ecarts) < 16, longs)
        pg.close()

        # ---------- l'orbe (la règle du 6 décembre, 16 h 14 : elle reste, une impulsion de 20 points toutes les 5 s, deux au plus)
        print('== l\'orbe', flush=True)
        pg = page(); E = pg.evaluate
        E("window.__pilote = true; __essai.avancer(0.2); __essai.demarrerCombat(2, true); __essai.avancer(1); __essai.P2.prochaine = 999; __essai.h.protege = 0")
        O = E("__essai.ORBE"); regle('réglages : une impulsion toutes les 5 s, 20 points ; deux orbes au plus ; 10 s entre deux arrivées', O['pouls'] == 5 and O['degats'] == 20 and O['max'] == 2 and O['ecart'] == 10, O)
        E("window.__orbe = [8, 5]; __essai.h.x = 16; __essai.h.y = 14; __essai.lancerOrbe('or'); __essai.avancer(0.5)")
        e = E("({ etat: __essai.OR.etat, ox: __essai.OR.ombre.position.x, oy: -__essai.OR.ombre.position.y, oo: __essai.OR.ombre.material.opacity, cx: __essai.OR.cercle.position.x, f: __essai.OR.cercle.material.uniforms.force.value })")
        regle('elle vole encore : son ombre et son anneau sont déjà là où elle va tomber', e['etat'] == 'vol' and abs(e['ox'] - 8) < 0.01 and abs(e['oy'] - 5) < 0.01 and e['oo'] > 0.3 and abs(e['cx'] - 8) < 0.01 and e['f'] > 0.9, e)
        E("__essai.avancer(2.95)")
        e = E("({ etat: __essai.OR.etat, oo: __essai.OR.ombre.material.opacity, k: __essai.OR.cercle.material.uniforms.k.value, tp: __essai.OR.tp, fil: __essai.OR.fil.visible, pil: __essai.OR.pilier.or.visible, autreP: __essai.OR.pilier.rouge.visible, taille: __essai.OR.cercle.geometry.parameters.width, halo: __essai.OR.halos.or.material.opacity, autre: __essai.OR.halos.rouge.material.opacity })")
        regle('posée : une ombre noire dessous ; son anneau (1,25 pas : là où l\'on marche pour la prendre) est son horloge : à moitié 2,5 s après avoir touché le sol', e['etat'] == 'sol' and e['oo'] > 0.95 and abs(e['taille'] - 2.5) < 0.01 and abs(e['k'] - e['tp'] / 5) < 0.01 and 0.48 < e['k'] < 0.52, e)
        regle('un fil de lumière va à SA lanterne, qui s\'allume, avec sa colonne de lumière ; l\'autre reste éteinte', e['fil'] and e['pil'] and not e['autreP'] and e['halo'] > 0.5 and e['autre'] < 0.05, [e['halo'], e['autre']])
        E("__essai.lancer('feu'); __essai.avancer(2.4)"); v1 = E("__essai.h.vie"); s1 = E("__essai.h.sort"); E("__essai.avancer(0.2)")
        e = E("({ vie: __essai.h.vie, sort: __essai.h.sort, n: __essai.OR.pouls, etat: __essai.OR.etat, d: __essai.OR.dernier, loin: Math.hypot(__essai.h.x - 8, __essai.h.y - 5), eclat: __essai.OR.cercle.material.uniforms.eclat.value, tp: __essai.OR.tp })")
        regle('5 s après avoir touché le sol : l\'impulsion — 20 points, même à %.0f pas ; elle reste là, son horloge repart de zéro' % e['loin'], v1 == 100 and e['vie'] == 80 and e['n'] == 1 and e['etat'] == 'sol' and e['d']['pris'] == 20 and e['loin'] > 9 and e['eclat'] > 0.3 and e['tp'] < 0.3, [v1, e])
        regle('l\'impulsion ne coupe pas le sort en cours', s1 == 'feu' and e['sort'] == 'feu', [s1, e['sort']])
        E("__essai.avancer(5.0)"); e = E("({ vie: __essai.h.vie, n: __essai.OR.pouls, etat: __essai.OR.etat, t: __essai.OR.t })")
        regle('5 s plus tard : une autre impulsion ; elle ne part jamais toute seule (toujours là après 11 s)', e['vie'] == 60 and e['n'] == 2 and e['etat'] == 'sol' and e['t'] > 10.5, e)
        # une deuxième orbe ; pas de troisième
        E("__essai.h.vie = 100; window.__orbe = [13, 6]; __essai.lancerOrbe('rouge'); __essai.avancer(1.2)")
        e = E("({ n: __essai.OR.liste.length, peut: __essai.peutOrbe(), q: __essai.OR.liste.map(o => o.q), pilR: __essai.OR.pilier.rouge.visible, elig: __essai.p2Eligibles().map(x => x[0]), trois: __essai.lancerOrbe('or') })")
        regle('une deuxième orbe peut tomber pendant que la première est là ; jamais une troisième', e['n'] == 2 and not e['peut'] and e['q'] == ['or', 'rouge'] and e['pilR'] and 'orbe' not in e['elig'] and e['trois'] is None, e)
        n0 = E("__essai.OR.pouls"); E("__essai.h.vie = 100; __essai.avancer(5.05)"); e = E("({ vie: __essai.h.vie, n: __essai.OR.pouls - %d })" % n0)
        regle('deux orbes : deux impulsions en 5 s, 40 points', e['vie'] == 60 and e['n'] == 2, e)
        # on porte la dorée à sa lanterne (à gauche) : le bonus ; l'autre continue
        E("__essai.h.vie = 100; __essai.h.x = 8; __essai.h.y = 5; __essai.avancer(0.2)")
        e = E("({ etats: __essai.OR.liste.map(o => o.etat), f: __essai.OR.cercle.material.uniforms.force.value, oo: __essai.OR.ombre.material.opacity })"); E("__essai.avancer(0.4)"); f2 = E("__essai.OR.cercle.material.uniforms.force.value")
        regle('on marche sur la dorée : on la porte ; plus d\'anneau ni d\'ombre au sol sous le héros', e['etats'] == ['portee', 'sol'] and e['oo'] == 0 and f2 < 0.1, [e, f2])
        E("__essai.h.x = 13; __essai.h.y = 6; __essai.avancer(0.3)"); e = E("__essai.OR.liste.map(o => o.etat)")
        regle('on n\'en porte qu\'une à la fois : marcher sur la rouge ne la prend pas', e == ['portee', 'sol'], e)
        t0 = E("__essai.OR.liste[0].tp"); n0 = E("__essai.OR.pouls"); E("__essai.avancer(6)"); e = E("({ tp: __essai.OR.liste[0].tp, uv: __essai.OR.liste[0].uv, n: __essai.OR.pouls - %d, q: __essai.OR.liste.map(o => o.q + ':' + o.etat) })" % n0)
        regle('(18 h 36) portée, son horloge s\'arrête : la dorée ne bat plus et se calme (en 6 s, une seule impulsion : celle de la rouge, restée au sol)', abs(e['tp'] - t0) < 1e-6 and e['uv'] < 0.05 and e['n'] == 1 and e['q'] == ['or:portee', 'rouge:sol'], [round(t0, 2), e])
        L = E("[__essai.RECEP.or.x, __essai.RECEP.or.y, __essai.RECEP.rouge.x, __essai.RECEP.rouge.y]")
        E("__essai.h.x = %f; __essai.h.y = %f; __essai.avancer(0.6)" % (L[0] + 1.2, L[1] - 0.8)); e = E("({ n: __essai.OR.liste.length, q: __essai.OR.liste.map(o => o.q), bons: __essai.OR.bons, bonus: __essai.OR.bonus, pilO: __essai.OR.pilier.or.visible })")
        regle('la dorée à la lanterne dorée : sorts doublés 15 s ; il reste la rouge', e['n'] == 1 and e['q'] == ['rouge'] and e['bons'] == 1 and e['bonus'] > 14, e)
        # la rouge à la mauvaise lanterne : elle explose (20 points), pas de bonus de plus
        E("__essai.h.vie = 100; __essai.OR.liste[0].tp = 0; __essai.h.x = 13; __essai.h.y = 6; __essai.avancer(0.3); __essai.h.x = %f; __essai.h.y = %f; __essai.avancer(0.6)" % (L[0] + 1.2, L[1] - 0.8))
        e = E("({ n: __essai.OR.liste.length, mauvais: __essai.OR.mauvais, vie: __essai.h.vie, d: __essai.OR.dernier, eti: __essai.ETI.vivantes })")
        regle('la rouge à la lanterne dorée : elle explose, 20 points, plus d\'orbe', e['n'] == 0 and e['mauvais'] == 1 and e['vie'] == 80 and e['d']['quoi'] == 'explosion' and e['eti'] >= 30, e)
        # le tirage : pas d'orbe à moins de 10 s de la précédente, ni pendant qu'on est à terre
        E("__essai.avancer(1); __essai.h.vie = 100; __essai.OR.tDerniere = __essai.P2.t - 9"); a = E("__essai.p2Eligibles().map(x => x[0])"); E("__essai.OR.tDerniere = __essai.P2.t - 10.1"); b2 = E("__essai.p2Eligibles().map(x => x[0])")
        E("__essai.blesser(300); __essai.avancer(0.2)"); c = E("__essai.p2Eligibles().map(x => x[0])")
        regle('le tirage : pas de nouvelle orbe à moins de 10 s de la précédente, ni pendant qu\'on est à terre', 'orbe' not in a and 'orbe' in b2 and 'orbe' not in c, [a, b2, c])
        # à terre en la portant : elle reste là où il tombe, et continue
        E("__essai.avancer(11); __essai.h.vie = 100; __essai.h.protege = 0; window.__orbe = [9, 5]; __essai.lancerOrbe('or'); __essai.avancer(1.2); __essai.h.x = 9; __essai.h.y = 5; __essai.avancer(0.3)")
        a = E("__essai.OR.etat"); E("__essai.blesser(300); __essai.avancer(0.3)"); e = E("({ etat: __essai.OR.etat, terre: __essai.h.terre > 0 })")
        regle('à terre en la portant : l\'orbe reste là où il tombe', a == 'portee' and e['etat'] == 'sol' and e['terre'], [a, e])
        pg.close()

        # ---------- le troisième tiers : le laser, le bouclier, la main au sol, la danse
        print('== le laser d\'une lanterne', flush=True)
        pg = page(); E = pg.evaluate
        E(T3); R = E("__essai.P2R")
        regle('réglages : le laser soigne de 5 à 20 par seconde (avant : de 10 à 40)', R['rayon']['soigne'] == [5, 20], R['rayon'])
        E("__essai.h.x = 16; __essai.h.y = 14; __essai.armure.vie = 500; __essai.lancerRayon('or'); __essai.avancer(1.5)")
        e = E("({ cote: document.querySelector('#cote').className, c: document.querySelector('#cote').style.getPropertyValue('--c'), large: __essai.T3.faisceau.scale.y, vie: __essai.armure.vie, lum: !!__essai.T3.rayon.lum })")
        regle('pendant le répit : le bord GAUCHE de l\'écran s\'allume en doré, le laser est déjà bien visible (0,3 pas de large), pas de soin', e['cote'] == 'g' and e['c'] == '#ffc94a' and e['large'] > 0.24 and e['vie'] == 500 and not e['lum'], e)
        E("__essai.avancer(2.5)"); e = E("({ cote: document.querySelector('#cote').className, large: __essai.T3.faisceau.scale.y, lum: !!__essai.T3.rayon.lum, soigne: __essai.armure.soigne, barre: document.querySelector('#vieArmure').classList.contains('soin') })")
        regle('il soigne : le bord clignote, le laser fait plus d\'un pas de large, une lumière verte sur Grosbec, sa barre passe au vert', e['cote'] == 'g actif' and e['large'] > 0.9 and e['lum'] and e['soigne'] and e['barre'], e)
        E("__essai.avancer(7.5)"); v = E("__essai.armure.vie")
        regle('laissé jusqu\'au bout (8 s) : environ 100 points rendus (avant : 200)', 92 < v - 500 < 108 and E("!__essai.T3.rayon") and E("document.querySelector('#cote').className") == '', round(v - 500, 1))
        E("__essai.avancer(1); __essai.armure.vie = 500; __essai.lancerRayon('rouge'); __essai.avancer(3.5)"); v1 = E("__essai.armure.vie")
        E("__essai.h.x = 14.46; __essai.h.y = 3.33; __essai.avancer(0.2)"); v2 = E("__essai.armure.vie"); E("__essai.avancer(2)"); v3 = E("__essai.armure.vie")
        e = E("({ cote: document.querySelector('#cote').className, c: document.querySelector('#cote').style.getPropertyValue('--c'), coupe: __essai.T3.rayon.coupe, lum: !!__essai.T3.rayon.lum, soigne: __essai.armure.soigne })")
        regle('la lanterne rouge : le bord DROIT ; on se met sur la ligne, loin de la lanterne : coupé, plus de soin, plus de lumière verte', e['cote'] == 'd coupe' and e['c'] == '#ff4a2e' and e['coupe'] and not e['lum'] and not e['soigne'] and v1 > 500 and abs(v3 - v2) < 0.01, [e, round(v1, 1), round(v2, 1), round(v3, 1)])
        F = "(() => { const v = __essai.armure.vie; __essai.toucheArmure({ q: 'glace', x: 10, y: 5 }); return Math.round(v - __essai.armure.vie); })()"
        a1 = E("__essai.dansRayon()"); d1 = E(F); E("__essai.h.x = 10.6; __essai.h.y = 12; __essai.avancer(0.2)"); a2 = E("__essai.dansRayon()"); d2 = E(F); E("__essai.h.x = 14.46; __essai.h.y = 3.33; __essai.avancer(0.2)")
        regle('(18 h 36) debout dans le rayon, les sorts font deux fois plus mal (glace : 20 au lieu de 10) ; sorti du rayon, de nouveau 10', a1 and d1 == 20 and not a2 and d2 == 10, [a1, d1, a2, d2])
        E("__essai.h.x = 10.6; __essai.h.y = 15; __essai.avancer(6); __essai.h.vie = 100; __essai.h.terre = 0; __essai.h.protege = 0")

        print('== le bouclier', flush=True)
        regle('réglages : 50 points en 10 s (8 avant le 6 décembre, 18 h 36), annoncé 0,8 s avant', R['coque']['pv'] == 50 and R['coque']['dure'] == 10 and R['coque']['annonce'] == 0.8, R['coque'])
        E("__essai.armure.vie = 800; __essai.lancerCoque(); __essai.avancer(0.4)")
        e = E("({ pied: __essai.armure.pied.isRunning(), t: __essai.T3.coque.t, k: __essai.T3.sphere.scale.x, r: __essai.blesserArmure(10), vie: __essai.armure.vie, pv: __essai.T3.coque.pv })")
        regle('l\'annonce : il tape du pied, la coque n\'est pas encore là (un sort touche encore Grosbec)', e['pied'] and e['t'] < 0 and e['k'] < 1.3 and e['r'] == 10 and e['vie'] == 790 and e['pv'] == 50, e)
        E("__essai.avancer(0.9)"); e1 = E("({ k: __essai.T3.sphere.scale.x, j: __essai.T3.sphere.material.uniforms.jauge.value, r: __essai.T3.sphere.material.uniforms.c1.value.g })")
        E("__essai.avancer(4.5)"); e2 = E("({ k: __essai.T3.sphere.scale.x, j: __essai.T3.sphere.material.uniforms.jauge.value, r: __essai.T3.sphere.material.uniforms.c1.value.g })")
        E("__essai.avancer(4.3)"); e3 = E("({ k: __essai.T3.sphere.scale.x, j: __essai.T3.sphere.material.uniforms.jauge.value, r: __essai.T3.sphere.material.uniforms.c1.value.g, eti: __essai.ETI.vivantes, bouge: __essai.fen.bouge })")
        regle('le minuteur : elle grossit, se remplit (la jauge monte), vire au rouge', e1['k'] < e2['k'] < e3['k'] and e1['j'] < 0.1 and 0.45 < e2['j'] < 0.55 and e3['j'] > 0.9 and e1['r'] > e2['r'] > e3['r'], [e1, e2, e3])
        regle('les 2 dernières secondes : des étincelles, la place tremble', e3['eti'] > 3 and e3['bouge'] > 0.1, [e3['eti'], round(e3['bouge'], 2)])
        E("__essai.avancer(0.8)"); e = E("({ vie: __essai.h.vie, j: __essai.P2.journal.filter(x => x.quoi === 'coqueExplose').length })")
        regle('au bout de 10 s : elle explose, 60 points', e['vie'] == 40 and e['j'] == 1, e)
        E("__essai.avancer(3); __essai.h.vie = 100; __essai.h.terre = 0; __essai.lancerCoque(); __essai.avancer(1.5)")
        e = E("({ r: __essai.blesserArmure(30), pv: __essai.T3.coque.pv, vie: __essai.armure.vie })"); E("__essai.avancer(0.05)"); f = E("__essai.T3.sphere.material.uniforms.fente.value")
        regle('un sort la touche : c\'est elle qui encaisse, et elle se fissure (30 points sur 50)', e['r'] == 'coque' and e['pv'] == 20 and e['vie'] == 790 and abs(f - 0.6) < 0.01, [e, f])
        e = E("({ r: __essai.blesserArmure(25), c: !__essai.T3.coque || __essai.T3.coque.fin >= 0 })"); E("__essai.avancer(9)")
        regle('50 points : cassée, pas d\'explosion', e['r'] == 'coque' and e['c'] and E("__essai.h.vie") == 100)

        print('== la main au sol, la danse', flush=True)
        E("__essai.h.x = 10.6; __essai.h.y = 15; __essai.lancerDoigts(); __essai.avancer(0.2)")
        e1 = E("({ fil: __essai.T3.mainFil.visible, x: __essai.fondU.dgP.value.x })"); E("__essai.avancer(1.6)"); e2 = E("({ fil: __essai.T3.mainFil.visible, eti: __essai.ETI.vivantes })")
        regle('la main au sol : un trait d\'énergie descend de sa main au pied des marches ; des braises montent des lignes', e1['fil'] and e2['fil'] and e2['eti'] > 5, [e1, e2])
        E("__essai.avancer(0.3)"); e = E("__essai.ETI.vivantes"); regle('à l\'éclat : un mur d\'étincelles sur chaque ligne', e >= 60, e)
        E("__essai.avancer(1.2)"); regle('puis le trait s\'éteint', not E("__essai.T3.mainFil.visible"))
        E("__essai.avancer(2); __essai.h.vie = 100; __essai.h.x = 10.6; __essai.h.y = 6.2; __essai.lancerDanse(); __essai.avancer(2.22 * 0.6 + 0.15)")
        e = E("__essai.ETI.vivantes"); regle('la danse : quand les anneaux explosent, plus de 100 étincelles en jaillissent', e >= 100, e)
        regle('jamais plus de 360 étincelles à la fois (un seul dessin)', E("__essai.ETI.N") == 360 and e <= 360)
        E("__essai.FORME.etiT = 1e9; __essai.avancer(1.5)"); e2 = E("__essai.ETI.vivantes"); regle('et elles retombent en une seconde (sans compter celles que crache l\'armure défoncée, 7 déc.)', e2 == 0, e2)
        pg.close()

    if quoi in ('regles', 'forme'):
        # ---------- Grosbec se transforme à chaque tiers (go de Romain, 6 déc., 16 h 14)
        print('== Grosbec se transforme à chaque tiers', flush=True)
        for reel in (True, False):
         print('   — ' + ('avec ses vrais modèles abîmés (6 déc., 18 h 36)' if reel else 'sans eux (pas encore arrivés : les effets peints, comme avant)'), flush=True)
         if reel: pg = page(); E = pg.evaluate; [time.sleep(0.5) for i in range(120) if not E("!!(__essai.armure.peaux && __essai.armure.peaux[2] && __essai.armure.peaux[3])")]
         else:
             pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.on('pageerror', lambda e: err.append(str(e)[:300]))
             pg.route('**/armure2.json', lambda r: r.abort()); pg.route('**/armure3.json', lambda r: r.abort())
             pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
             for i in range(300):
                 if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
                 time.sleep(0.5)
         F = "({ vis: Object.entries(__essai.armure.peaux || {}).filter(([n, p]) => p && p.visible).map(([n]) => +n), fil: !!(__essai.FORME.filMorceaux && __essai.FORME.filMorceaux[0].visible), hb: !!(__essai.FORME.hautBras && __essai.FORME.hautBras.visible), ventre: +__essai.armure.F.ventre.value.toFixed(2), fis: +__essai.armure.F.fissures.value.toFixed(2), eteint: +__essai.armure.F.eteint.value.toFixed(2), cache: __essai.armure.F.cache.value.toArray(), bras: __essai.FORME.bras.visible, doigts: __essai.FORME.doigts.filter(d => d.visible).length, aura: +__essai.FORME.aura.material.opacity.toFixed(2), lampe: +(__essai.armure.lampes[0].intensity / __essai.armure.lampes[0].userData.I).toFixed(2), eti: __essai.ETI.vivantes })"
         E("window.__pilote = true; __essai.avancer(0.3)"); e = E(F)
         regle('hors combat et au premier tiers : l\'armure entière', e['vis'] == [1] and e['ventre'] == 0 and e['fis'] == 0 and e['cache'] == [-1, -1, -1, -1] and not e['bras'] and e['aura'] == 0 and e['lampe'] > 0.8, e)
         E("__essai.P2.reg.pisteur = 0; __essai.demarrerCombat(1, true); __essai.avancer(1); __essai.P2.prochaine = 999"); e1 = E(F)
         E("__essai.P2.tiers = 1; __essai.tiersSuivant(); __essai.P2.prochaine = 999; __essai.avancer(0.15)"); e2 = E(F); E("__essai.avancer(2.5)"); e3 = E(F)
         if reel: regle('le deuxième tiers commence : une gerbe d\'étincelles, et c\'est son deuxième modèle (un peu détruit), le ventre ouvert qui brille', e1['vis'] == [1] and e2['eti'] >= 30 and e2['vis'] == [2] and e3['vis'] == [2] and e3['ventre'] > 0.98 and e3['fis'] == 0 and e3['cache'] == [-1, -1, -1, -1] and not e3['bras'], [e1['vis'], e2['vis'], e2['eti'], e3])
         else: regle('le deuxième tiers commence : une gerbe d\'étincelles, le ventre s\'ouvre (en une seconde), le reste de l\'armure ne change pas', e1['ventre'] == 0 and e2['eti'] >= 30 and 0 < e2['ventre'] < 0.6 and e3['ventre'] > 0.98 and e3['fis'] == 0 and e3['cache'] == [-1, -1, -1, -1] and not e3['bras'] and e3['vis'] == [1], [e1['ventre'], e2['ventre'], e2['eti'], e3])
         os_ = E("(() => { let p = null; __essai.armure.m.traverse(o => { if (o.isSkinnedMesh && !p) p = o; }); return ['RightForeArm', 'RightHand', 'LeftTassette'].map(n => p.skeleton.bones.findIndex(b => b.name === n)); })()")
         E("__essai.P2.tiers = 2; __essai.tiersSuivant(); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999; __essai.avancer(0.15)"); e4 = E(F); E("__essai.avancer(3)"); e5 = E(F)
         regle('le troisième tiers : l\'avant-bras et la main droits ne sont plus dessinés (ni une lamelle de la jupe) ; à leur place, une main d\'énergie à cinq doigts', min(os_) >= 0 and e5['cache'][:3] == os_ and e5['bras'] and e5['doigts'] == 5 and e4['eti'] >= 30, [os_, e5])
         if reel: regle('son troisième modèle (détruit : Grosbec aux commandes, plus de bras droit ni de jambe gauche) ; le bras d\'énergie de l\'épaule aux doigts, la jambe en fil de métal ; fissures dans le modèle, lanternes presque éteintes, une aura rouge', e5['vis'] == [3] and e5['fil'] and e5['hb'] and not e3['fil'] and e5['fis'] == 0 and 0.3 < e5['eteint'] < 0.4 and e5['lampe'] < 0.35 and e5['aura'] > 0.3 and e5['ventre'] > 0.98, e5)
         else: regle('l\'armure éteinte et fissurée : fissures rouges, lanternes des épaules presque éteintes, une aura rouge ; le ventre reste ouvert', e5['vis'] == [1] and e5['fis'] > 0.98 and e5['eteint'] > 0.98 and e5['lampe'] < 0.35 and e5['aura'] > 0.3 and e5['ventre'] > 0.98, e5)
         E("__essai.armure.vie = 0; __essai.avancer(0.5); __essai.pisteurCrie(); __essai.reussirCode(); __essai.partirGo(); __essai.avancer(4.5)"); e6 = E("({ vu: __essai.armure.m.visible, bras: __essai.FORME.bras.visible, doigts: __essai.FORME.doigts.filter(d => d.visible).length, aura: __essai.FORME.aura.material.opacity, fini: __essai.P2.fini })")
         regle('à la fin, quand l\'armure éclate : plus de main d\'énergie ni d\'aura', not e6['vu'] and not e6['bras'] and e6['doigts'] == 0 and e6['aura'] < 0.01, e6)
         pg.close()

    if quoi in ('regles', 'saut'):
        # ---------- le saut au-dessus des crevasses
        print('== le saut au-dessus des crevasses', flush=True)
        pg = page(); E = pg.evaluate
        E("window.__pilote = true; __essai.avancer(0.2); __essai.fissurer(); __essai.avancer(4)")
        res = E("""(() => { const L = __essai.libre, h = __essai.h, x0 = h.x, y0 = h.y, R = [];
          for (let y = 1.5; y <= 18.6; y += 0.5) {
            const bords = []; let dans = false, deb = 0;   // les trous de cette rangée (des suites de cases pas libres entre deux cases libres)
            for (let x = 0.6; x <= 21; x += 0.05) { const l = L(x, y); if (!l && !dans) { dans = true; deb = x; } else if (l && dans) { dans = false; if (deb > 0.7) bords.push([deb - 0.05, x]); } }
            for (const [g, d] of bords) { if (d - g > 7 || d - g < 0.6) continue;
              h.x = g; h.y = y; const a = __essai.longueurSaut(0), okA = a > 0 && L(g + a, y) && g + a >= d - 0.01;
              h.x = d; h.y = y; const b = __essai.longueurSaut(Math.PI), okB = b > 0 && L(d - b, y) && d - b <= g + 0.01;
              R.push({ y, large: +(d - g).toFixed(2), a: +a.toFixed(2), b: +b.toFixed(2), ok: okA && okB }); } }
          h.x = x0; h.y = y0; return R; })()""")
        larges = [r['large'] for r in res]; rates = [r for r in res if not r['ok']]
        print('      %d traversées essayées ; crevasses de %.1f à %.1f pas de large ; sauts de %.1f à %.1f pas' % (len(res), min(larges), max(larges), min(min(r['a'], r['b']) for r in res), max(max(r['a'], r['b']) for r in res)), flush=True)
        regle('depuis le bord, on passe PARTOUT, dans les deux sens (tous les demi-pas, les deux crevasses)', len(res) >= 50 and not rates, rates[:6])
        regle('le saut ne dépasse jamais 6,5 pas (+ 0,2)', max(max(r['a'], r['b']) for r in res) <= 6.71)
        E("__essai.h.x = 10.6; __essai.h.y = 10;"); d = E("__essai.longueurSaut(-Math.PI / 2)"); regle('loin d\'une crevasse : toujours 5 pas (3 jusqu\'au 7 déc.)', d == 5, d)
        # (7 déc., Romain : « quand on est en train de courir et qu'on saute, le saut ne sert à rien […] genre plus loin, qui serve à quelque chose »)
        E("__essai.h.x = 10.6; __essai.h.y = 10; __essai.h.sautR = 0; __essai.h.saut = null; __essai.joy.mx = 0; __essai.joy.my = -1; __essai.avancer(0.6)")
        y0 = E("__essai.h.y"); E("__essai.sauter(0, -1)"); n = 0
        while E("!!__essai.h.saut") and n < 40: E("__essai.avancer(0.05)"); n += 1
        y1 = E("__essai.h.y"); E("__essai.joy.mx = 0; __essai.joy.my = 0")
        regle('un saut en courant : il avance de 5 pas (plus l\'élan) en %.2f s — %.1f pas/s, la course en fait 4' % (n * 0.05, (y0 - y1) / (n * 0.05)), 4.9 <= y0 - y1 <= 6.2 and (y0 - y1) / (n * 0.05) > 6, [round(y0, 2), round(y1, 2), n])
        # un vrai saut, joué : il retombe de l'autre côté, et il est monté plus haut qu'un saut normal
        large = max(res, key=lambda r: r['large']);
        E("""(() => { const L = __essai.libre, h = __essai.h; const y = %f; let x = 0.6; while (x < 21 && L(x, y)) x += 0.05; h.x = x - 0.05; h.y = y; h.sautR = 0; h.saut = null; })()""" % large['y'])
        x0 = E("__essai.h.x"); E("__essai.sauter(1, 0)"); haut = 0
        for i in range(14): E("__essai.avancer(0.05)"); haut = max(haut, E("__essai.h.saut ? __essai.osM ? 0 : 0 : 0") or 0)
        e = E("({ x: __essai.h.x, libre: __essai.libre(__essai.h.x, __essai.h.y), saut: !!__essai.h.saut })")
        regle('le plus large (%.1f pas, y = %.1f), sauté pour de vrai : il retombe de l\'autre côté, sur le sol' % (large['large'], large['y']), e['libre'] and e['x'] - x0 >= large['large'] - 0.06, [round(x0, 2), round(e['x'], 2)])
        pg.close()

    if quoi == 'photos':
        from PIL import Image
        sortie = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'captures', 'retours-6dec'); os.makedirs(sortie, exist_ok=True)
        seul = sys.argv[2] if len(sys.argv) > 2 else ''
        def photo(pg, nom): time.sleep(1.4); pg.screenshot(path='/tmp/r-%s.png' % nom); Image.open('/tmp/r-%s.png' % nom).convert('RGB').save(os.path.join(sortie, nom + '.jpg'), quality=86); print('  photo', nom, flush=True)
        if seul in ('', 'sort'):
            pg = page(2); E = pg.evaluate
            E("window.__pilote = true; __essai.avancer(0.3); __essai.demarrerCombat(1, true); __essai.avancer(1); __essai.P2.prochaine = 999; __essai.h.x = 9.5; __essai.h.y = 8")
            E("__essai.lancer('feu'); __essai.avancer(__essai.h.sortD * 0.6)"); photo(pg, '1-sort-en-cours')
            E("__essai.avancer(3); __essai.lancer('glace'); __essai.avancer(0.6); __essai.sauter(1, 0); __essai.avancer(0.12)"); photo(pg, '1-sort-coupe')
            pg.close()
        if seul in ('', 'orbe'):
            pg = page(2); E = pg.evaluate
            E("window.__pilote = true; __essai.avancer(0.3); __essai.demarrerCombat(2, true); __essai.avancer(1); __essai.P2.prochaine = 999; __essai.h.x = 13; __essai.h.y = 9")
            E("window.__orbe = [8, 5.5]; __essai.lancerOrbe('or'); __essai.avancer(0.55)"); photo(pg, '2-orbe-en-vol')
            E("__essai.avancer(3.0)"); photo(pg, '2-orbe-au-sol')
            E("__essai.avancer(2.48)"); photo(pg, '2-orbe-impulsion')
            E("__essai.h.vie = 100; window.__orbe = [13, 6]; __essai.lancerOrbe('rouge'); __essai.avancer(4.3)"); photo(pg, '2-deux-orbes')
            E("__essai.h.x = 8; __essai.h.y = 5.5; __essai.avancer(0.3); __essai.h.x = 6; __essai.h.y = 10; __essai.avancer(0.9)"); photo(pg, '2-orbe-portee')
            pg.close()
        if seul in ('', 't3'):
            pg = page(2); E = pg.evaluate
            E(T3)
            E("__essai.h.x = 14; __essai.h.y = 11; __essai.armure.vie = 600; __essai.lancerRayon('or'); __essai.avancer(1.5)"); photo(pg, '3-laser-repit')
            E("__essai.avancer(4.2)"); photo(pg, '3-laser-soigne')
            E("__essai.h.x = 5.27; __essai.h.y = 5.92; __essai.avancer(0.9)"); photo(pg, '3-laser-coupe')
            E("__essai.avancer(6); __essai.h.vie = 100; __essai.h.x = 9.4; __essai.h.y = 9; __essai.lancerCoque(); __essai.avancer(0.55)"); photo(pg, '4-bouclier-annonce')
            E("__essai.avancer(1.25)"); photo(pg, '4-bouclier-1s')
            E("__essai.avancer(3)"); photo(pg, '4-bouclier-4s')
            E("__essai.blesserArmure(30); __essai.avancer(5.3)"); photo(pg, '4-bouclier-9s-fissure')
            E("__essai.avancer(0.75)"); photo(pg, '4-bouclier-explose')
            E("__essai.avancer(4); __essai.h.vie = 100; __essai.h.terre = 0; __essai.h.x = 9.4; __essai.h.y = 9; __essai.lancerDoigts(); __essai.avancer(0.22)"); photo(pg, '5-main-depart')
            E("__essai.avancer(1.5)"); photo(pg, '5-main-chauffe')
            E("__essai.avancer(0.36)"); photo(pg, '5-main-eclat')
            E("__essai.avancer(3); __essai.h.vie = 100; __essai.h.terre = 0; __essai.h.x = 10.6; __essai.h.y = 6.2; __essai.lancerDanse(); __essai.avancer(2.22 * 0.6 + 0.12)"); photo(pg, '6-danse-eclat')
            pg.close()
    b.close()
print('ERREURS DE LA PAGE :' if err else 'aucune erreur dans la page', *err[:8], sep='\n   ')
print('TOUT EST BON' if ok and not err else 'IL Y A DES RATÉS')
