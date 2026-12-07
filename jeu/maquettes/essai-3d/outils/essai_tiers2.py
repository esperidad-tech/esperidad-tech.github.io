# essai_tiers2.py [regles|photos] : le deuxième tiers de la phase 2 (5 déc.) — la main glacée, la main brûlante, le contre, la vie du héros, les orbes.
#   regles : toutes les règles du § 18.14, jouées à pas fixes dans la vraie page ; dit OK ou NON pour chacune.
#   photos : les moments clés, en images (captures/tiers2/).
# (servir site/ : python3 serveur_csp.py ../site 8766)
import time, sys, os
from playwright.sync_api import sync_playwright
quoi = sys.argv[1] if len(sys.argv) > 1 else 'regles'; ok = True
def dit(texte, bon):
    global ok; ok = ok and bool(bon); print(('   OK  ' if bon else '   *** NON ***  ') + texte, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    def page(w=844, h=390, s=1):
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=s); err = []
        pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
        for i in range(240):
            if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.REP.modele&&window.__essai.armure.coup&&window.__essai.peutMain())'): break
            time.sleep(0.5)
        time.sleep(1); pg.evaluate('window.__pilote = true; __essai.h.x = 10.6; __essai.h.y = 9; __essai.avancer(0.3)'); return pg, err
    E = lambda pg, js: pg.evaluate(js)
    va = lambda pg, d: pg.evaluate('__essai.avancer(%f)' % d)
    def remise(pg, x=10.6, y=9):   # (tout fini, le héros remis en place, sa vie à 100 ; les orbes, qui restent depuis le 6 décembre, sont retirées)
        E(pg, '__essai.retirerOrbe()')
        for k in range(60):
            if E(pg, '!__essai.ZN.q && !__essai.OR.etat && __essai.tirs.length === 0 && __essai.ZN.geste < 0'): break
            va(pg, 0.5)
        E(pg, '__essai.h.vie = 100; __essai.h.terre = 0; __essai.h.protege = 0; __essai.OR.bonus = 0; __essai.armure.vie = 700; __essai.h.x = %f; __essai.h.y = %f; __essai.joy.mx = 0; __essai.joy.my = 0' % (x, y)); va(pg, 0.2)
    if quoi == 'regles':
        pg, err = page()
        # --- la main glacée, sans rien faire ---
        E(pg, "__essai.lancerMain('glace')"); va(pg, 0.5); dit('main glacée : il lève la main, pas encore de givre (%s)' % E(pg, '__essai.ZN.etat'), E(pg, "__essai.ZN.etat === 'leve'"))
        dit('pendant son geste, ni cristaux ni coup de poing ni autre main', E(pg, '!__essai.peutCristaux() && !__essai.peutCoup() && !__essai.peutMain()'))
        va(pg, 0.9); dit('la main en haut : le givre part des pieds du héros (centre %.1f ; %.1f, rayon %.1f)' % tuple(E(pg, '[__essai.ZN.x, __essai.ZN.y, __essai.ZN.r]')), E(pg, "__essai.ZN.etat === 'grandit' && Math.hypot(__essai.ZN.x - 10.6, __essai.ZN.y - 9) < 0.01 && __essai.dansZone(10.6, 9)"))
        t0 = E(pg, '__essai.ZN.t'); x0 = 10.6; E(pg, '__essai.joy.mx = 1; __essai.joy.my = 0'); va(pg, 1.0); x1 = E(pg, '__essai.h.x'); va(pg, 1.0); x2 = E(pg, '__essai.h.x'); E(pg, '__essai.joy.mx = 0')
        dit('dans le givre, il court à %.2f pas par seconde (4,0 × 0,4 = 1,6) ; pas de dégâts (vie %d)' % (x2 - x1, E(pg, '__essai.h.vie')), abs((x2 - x1) - 1.6) < 0.08 and E(pg, '__essai.h.vie') == 100)
        va(pg, 10 - E(pg, '__essai.ZN.t') - 0.2); r = E(pg, '[__essai.ZN.r, __essai.ZN.rmax, __essai.ZN.etat]')
        coins = E(pg, "[[-0.6,0.6],[21,0.6],[-0.6,19],[21,19],[10,10]].every(c => __essai.dansZone(c[0], c[1]))")
        dit('à 9,8 s, le givre couvre toute la place, coins compris (rayon %.1f sur %.1f)' % (r[0], r[1]), coins and r[2] == 'grandit')
        va(pg, 0.3); dit('à 10 s il éclate : 60 points (vie %d), plus de ralenti' % E(pg, '__essai.h.vie'), E(pg, "__essai.h.vie === 40 && __essai.ZN.etat === 'eclate' && __essai.h.ral === 1"))
        va(pg, 1.6); dit('puis la place redevient la nuit, et une autre main peut partir', E(pg, '!__essai.ZN.q && __essai.fondU.zp.value.x === 0')); remise(pg)
        E(pg, '__essai.joy.mx = 1'); va(pg, 0.8); a = E(pg, '__essai.h.x'); va(pg, 1.0); bb = E(pg, '__essai.h.x'); E(pg, '__essai.joy.mx = 0'); dit('hors du givre, il court de nouveau à %.2f pas par seconde' % (bb - a), abs(bb - a - 4.0) < 0.15); remise(pg)
        # --- le contre : la note de feu arrête la main glacée ; la note glacée ne l'arrête pas ---
        E(pg, "__essai.lancerMain('glace')"); va(pg, 1.5); E(pg, "__essai.lancer('glace')"); v0 = E(pg, '__essai.armure.vie')
        for k in range(200):
            va(pg, 0.05)
            if E(pg, '__essai.armure.vie') != v0: break
        dit('la note GLACÉE sur la main glacée : − %d à l\'armure, le givre continue (%s)' % (v0 - E(pg, '__essai.armure.vie'), E(pg, '__essai.ZN.etat')), v0 - E(pg, '__essai.armure.vie') == 10 and E(pg, "__essai.ZN.etat === 'grandit'"))
        E(pg, "__essai.lancer('feu')"); v0 = E(pg, '__essai.armure.vie')
        for k in range(200):
            va(pg, 0.05)
            if E(pg, '__essai.armure.vie') != v0: break
        dit('la note de FEU : − %d (ses dégâts normaux), « Contré ! », le givre fond (%s), plus de ralenti' % (v0 - E(pg, '__essai.armure.vie'), E(pg, '__essai.ZN.etat')), v0 - E(pg, '__essai.armure.vie') == 50 and E(pg, "__essai.ZN.etat === 'fond' && __essai.ZN.contres === 1 && __essai.h.ral === 1 && !__essai.dansZone(__essai.h.x, __essai.h.y)"))
        va(pg, 2.0); dit('la place est dégelée, le héros n\'a rien perdu (vie %d)' % E(pg, '__essai.h.vie'), E(pg, '!__essai.ZN.q && __essai.h.vie === 100')); remise(pg)
        # --- Grosbec encaisse : sa tête part en arrière puis revient ---
        tete = lambda: E(pg, "(() => { const o = __essai.armure.m.getObjectByName('Head'); o.updateWorldMatrix(true, false); const v = new __essai.THREE.Vector3().setFromMatrixPosition(o.matrixWorld); return [v.x, v.y, v.z]; })()")
        va(pg, 1.0); moy = [0, 0, 0]
        for k in range(20): va(pg, 0.05); q = tete(); moy = [moy[i] + q[i] / 20 for i in range(3)]
        E(pg, '__essai.chocArmure(1, 1)'); mx = 0; arr = 0
        for k in range(12): va(pg, 0.03); q = tete(); d = ((q[0] - moy[0]) ** 2 + (q[1] - moy[1]) ** 2 + (q[2] - moy[2]) ** 2) ** 0.5; mx = max(mx, d); arr = max(arr, q[1] - moy[1])
        va(pg, 1.6); q = tete(); fin = ((q[0] - moy[0]) ** 2 + (q[1] - moy[1]) ** 2 + (q[2] - moy[2]) ** 2) ** 0.5
        dit('un sort de feu le touche : sa tête part de %.0f cm (dont %.0f cm vers l\'arrière), puis revient à %.0f cm de sa place' % (mx * 100, arr * 100, fin * 100), mx > 0.12 and arr > 0.08 and fin < 0.1); remise(pg)
        # --- la main brûlante ---
        E(pg, "__essai.lancerMain('feu')"); va(pg, 1.4); v = []
        for k in range(5): va(pg, 1.0); v.append(E(pg, '__essai.h.vie'))
        dit('main brûlante, sans bouger : la vie descend de 5 par seconde (%s)' % ', '.join(str(round(x)) for x in v), v == [95, 90, 85, 80, 75])
        va(pg, 1.0); dit('à 6 s elle explose : 60 de plus (vie %d ; 90 perdus en tout en ne faisant rien)' % E(pg, '__essai.h.vie'), E(pg, "__essai.h.vie === 10 && __essai.ZN.etat === 'eclate'")); remise(pg)
        E(pg, "__essai.lancerMain('feu')"); va(pg, 1.3); E(pg, "__essai.lancer('glace')"); v0 = E(pg, '__essai.armure.vie')
        for k in range(200):
            va(pg, 0.05)
            if E(pg, '__essai.armure.vie') != v0: break
        dit('la note GLACÉE arrête la main brûlante : − %d à l\'armure, la pierre s\'éteint (%s), vie du héros %d' % (v0 - E(pg, '__essai.armure.vie'), E(pg, '__essai.ZN.etat'), E(pg, '__essai.h.vie')), v0 - E(pg, '__essai.armure.vie') == 10 and E(pg, "__essai.ZN.etat === 'fond'")); remise(pg)
        # --- la vie : le soin, la couleur de la barre, à terre ---
        E(pg, '__essai.blesser(30)'); va(pg, 0.1); c1 = E(pg, "document.getElementById('vieHeros').className + '|' + document.getElementById('vieHeros').textContent")
        E(pg, '__essai.blesser(10)'); va(pg, 0.1); c2 = E(pg, "document.getElementById('vieHeros').className + '|' + document.getElementById('vieHeros').textContent")
        dit('la barre : à 70 « %s », à 60 « %s » (orange de 61 à 70, rouge à 60 et moins)' % (c1, c2), c1 == 'orange|♥ 70' and c2 == 'rouge|♥ 60')
        E(pg, "__essai.lancer('soin')"); va(pg, 2.3); dit('le soin rend 50 points, sans dépasser 100 (vie %d)' % E(pg, '__essai.h.vie'), E(pg, '__essai.h.vie === 100'))
        E(pg, '__essai.blesser(60); __essai.avancer(0.1); __essai.blesser(60)'); va(pg, 0.2); dit('à zéro il tombe (vie %d) ; rien ne le tue d\'un coup : il a fallu deux fois 60' % E(pg, '__essai.h.vie'), E(pg, '__essai.h.vie === 0 && __essai.h.terre > 0'))
        va(pg, 3.0); E(pg, '__essai.blesser(60)'); dit('il se relève à 100, intouchable 4 s (un coup de 60 : vie %d)' % E(pg, '__essai.h.vie'), E(pg, '__essai.h.vie === 100')); remise(pg)
        # --- les orbes ---
        E(pg, 'window.__orbe = [9.0, 5.0]'); E(pg, "__essai.lancerOrbe('or')"); dit('une orbe est sortie ; une deuxième peut encore venir (deux au plus, depuis le 6 décembre)', E(pg, '__essai.OR.liste.length === 1 && __essai.peutOrbe()')); va(pg, 1.2)
        dit('elle tombe devant l\'armure (%.1f ; %.1f), ni au milieu ni au fond' % tuple(E(pg, '[__essai.OR.x, __essai.OR.y]')), E(pg, "__essai.OR.etat === 'sol'"))
        E(pg, '__essai.h.x = 9.0; __essai.h.y = 5.5'); va(pg, 0.2); dit('on marche dessus : on la porte (%s)' % E(pg, '__essai.OR.etat'), E(pg, "__essai.OR.etat === 'portee'"))
        E(pg, "__essai.lancer('glace')"); va(pg, 1.7); dit('en la portant, on lance un sort (note partie : %d)' % E(pg, '__essai.tirs.length'), E(pg, "__essai.tirs.length === 1 && __essai.OR.etat === 'portee'"))
        L = E(pg, '[__essai.RECEP.or.x, __essai.RECEP.or.y, __essai.RECEP.rouge.x, __essai.RECEP.rouge.y]'); E(pg, '__essai.h.x = %f; __essai.h.y = %f' % (L[0] + 1.2, L[1] - 0.8)); va(pg, 0.6)
        dit('orbe dorée à la lanterne dorée (à gauche) : sorts doublés (bonus %.1f s)' % E(pg, '__essai.OR.bonus'), E(pg, '__essai.OR.bons === 1 && __essai.OR.bonus > 14 && !__essai.OR.etat && __essai.h.vie === 100'))
        remise_x = L[0] + 3
        for k in range(40):
            if E(pg, '__essai.tirs.length === 0'): break
            va(pg, 0.3)
        E(pg, '__essai.h.x = 10.6; __essai.h.y = 9'); va(pg, 0.1); E(pg, "__essai.lancer('feu')"); v0 = E(pg, '__essai.armure.vie')
        for k in range(200):
            va(pg, 0.05)
            if E(pg, '__essai.armure.vie') != v0: break
        dit('pendant le bonus, la note de feu enlève %d (50 × 2)' % (v0 - E(pg, '__essai.armure.vie')), v0 - E(pg, '__essai.armure.vie') == 100)
        va(pg, 15); E(pg, "__essai.lancer('glace')"); v0 = E(pg, '__essai.armure.vie')
        for k in range(200):
            va(pg, 0.05)
            if E(pg, '__essai.armure.vie') != v0: break
        dit('15 s après, le bonus est fini : la note glacée enlève %d' % (v0 - E(pg, '__essai.armure.vie')), v0 - E(pg, '__essai.armure.vie') == 10); remise(pg)
        E(pg, "__essai.lancerOrbe('or')"); va(pg, 1.2); E(pg, '__essai.h.x = 9.0; __essai.h.y = 5.5'); va(pg, 0.2); E(pg, '__essai.h.x = %f; __essai.h.y = %f' % (L[2] - 1.2, L[3] - 0.8)); va(pg, 0.6)
        dit('orbe dorée à la lanterne ROUGE : elle explose, 20 points (vie %d), pas de bonus' % E(pg, '__essai.h.vie'), E(pg, '__essai.OR.mauvais === 1 && __essai.OR.bonus === 0 && __essai.h.vie === 80')); remise(pg)
        E(pg, "__essai.lancerOrbe('rouge')"); va(pg, 5.8); v1 = E(pg, '__essai.h.vie'); va(pg, 0.4); v2 = E(pg, '__essai.h.vie'); va(pg, 4.6); v3 = E(pg, '__essai.h.vie'); va(pg, 0.5); v4 = E(pg, '__essai.h.vie')
        dit('laissée au sol : elle reste (%s après 11 s) ; une impulsion 5 s après avoir touché le sol, puis toutes les 5 s : 20 points, même loin (à %.1f pas) (vie %d → %d → %d → %d)' % (E(pg, '__essai.OR.etat'), E(pg, 'Math.hypot(__essai.h.x - 9, __essai.h.y - 5)'), v1, v2, v3, v4), [v1, v2, v3, v4] == [100, 80, 80, 60] and E(pg, "__essai.OR.etat === 'sol' && __essai.OR.liste.length === 1")); remise(pg)
        E(pg, "__essai.lancerOrbe('rouge')"); va(pg, 1.2); E(pg, '__essai.h.x = 9.0; __essai.h.y = 5.5'); va(pg, 5.2)
        dit('portée : son horloge s\'arrête (6 décembre, 18 h 36), pas d\'impulsion en 5 s (vie %d), et on la porte toujours' % E(pg, '__essai.h.vie'), E(pg, "__essai.OR.etat === 'portee' && __essai.h.vie === 100")); remise(pg)
        # un cristal tombe sur l'orbe : elle est propulsée sur le côté, pas écrasée
        E(pg, 'window.__tirage = [[9.0,5.0],[4,9],[15.5,9],[6,13],[14,13],[17,15]]; window.__orbe = [9.0, 5.0]'); E(pg, "__essai.lancerOrbe('or')"); va(pg, 1.1); E(pg, '__essai.lancerCristaux()')
        for k in range(60):
            va(pg, 0.1)
            if E(pg, "__essai.cristaux().every(c => c.etat === 'plante' || c.etat === 'impact')") or not E(pg, '__essai.OR.etat'): break
        va(pg, 1.0); d = E(pg, '__essai.OR.etat ? Math.hypot(__essai.OR.x - 9, __essai.OR.y - 5) : -1')
        dit('un cristal tombe sur l\'orbe : elle n\'est pas écrasée, elle est propulsée à %.1f pas' % d, d > 2.4)
        # la vague ne détruit pas l'orbe ; la vague et le givre ensemble ; les ombres des cristaux sur le givre : voir les photos
        for k in range(60):
            if E(pg, '__essai.peutVague()'): break
            va(pg, 0.2)
        E(pg, '__essai.retirerOrbe()'); va(pg, 2)   # (on retire l'orbe du cristal ; on en remet une pendant la vague)
        E(pg, 'window.__orbe = [12.0, 6.0]; __essai.ORBE.pouls = 99; __essai.h.vie = 100; __essai.h.x = 10.6; __essai.h.y = 17.5'); E(pg, '__essai.lancerVague()'); va(pg, 0.5); E(pg, "__essai.lancerOrbe('rouge')"); va(pg, 6.0)
        dit('la vague passe sur l\'orbe : elle est toujours là (%s, sortie depuis %.1f s)' % tuple(E(pg, '[__essai.OR.etat, __essai.OR.t]')), E(pg, "__essai.OR.etat === 'sol'"))
        e = E(pg, '({ coup: __essai.vague.coup30, pris: __essai.vague.pris, terre: __essai.h.terre > 0, vie: __essai.h.vie })')
        dit('la vague prise de plein fouet (7 déc.) : 30 d\'un coup, puis %d en brûlant (90 au plus) : il est tombé (%s)' % (e['pris'], e), e['coup'] and e['pris'] >= 69.9 and e['pris'] <= 90.01)
        print('\ntout bon' if ok and not err else '\n*** à revoir ***', '; erreurs :', err[:4])
    else:   # photos : téléphone couché, trois fois plus fin ; des gros plans de Grosbec, du sol autour du héros, des lanternes
        from PIL import Image
        S = 3; pg, err = page(844, 390, S); C = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'captures', 'tiers2'); os.makedirs(C, exist_ok=True)
        def vue(pt=None, w=330, h=250):
            time.sleep(0.5); f = '/tmp/t2-photo.png'; pg.screenshot(path=f); im = Image.open(f).convert('RGB')
            if not pt: return im.resize((844, 390), Image.LANCZOS)
            a = E(pg, '__essai.versEcran(%s)' % pt); x = min(max(a['x'] * S, w), 844 * S - w); y = min(max(a['y'] * S, h), 390 * S - h); return im.crop((int(x - w), int(y - h), int(x + w), int(y + h)))
        def planche(nom, L, cols):
            w, h = L[0].size; out = Image.new('RGB', (w * cols, h * ((len(L) + cols - 1) // cols)))
            for i, im in enumerate(L): out.paste(im, ((i % cols) * w, (i // cols) * h))
            if out.width > 2000: out = out.resize((2000, int(out.height * 2000 / out.width)), Image.LANCZOS)
            out.save(os.path.join(C, nom), quality=86); print(nom, out.size, flush=True)
        GROS, HER = '10.62, -9.45, 4.0', '__essai.h.x, __essai.h.y, 0.8'
        for q, nom, T in (('glace', 'main-glacee', [0.6, 1.3, 2.4, 4.5, 8.5, 11.35]), ('feu', 'main-brulante', [0.6, 1.3, 2.2, 3.5, 5.5, 7.35])):
            remise(pg, 10.6, 10.5); E(pg, "__essai.lancerMain('%s')" % q); t = 0; G, Sol, Ens = [], [], []
            for m in T: va(pg, m - t); t = m; G.append(vue(GROS, 300, 240)); Sol.append(vue(HER, 420, 250)); Ens.append(vue())
            planche('grosbec-%s.jpg' % nom, G, 3); planche('sol-%s.jpg' % nom, Sol, 3); planche('ensemble-%s.jpg' % nom, Ens, 2); va(pg, 2.5)
        # le contre : la main glacée, puis la note de feu
        remise(pg, 10.6, 8); E(pg, "__essai.lancerMain('glace')"); va(pg, 1.6); E(pg, "__essai.lancer('feu')"); v0 = E(pg, '__essai.armure.vie')
        for k in range(300):
            va(pg, 1 / 30)
            if E(pg, '__essai.armure.vie') != v0: break
        G, Sol, t = [], [], 0
        for m in [0.03, 0.15, 0.35, 0.6, 0.9, 1.3]: va(pg, m - t); t = m; G.append(vue(GROS, 300, 240)); Sol.append(vue(HER, 420, 250))
        planche('contre-grosbec.jpg', G, 3); planche('contre-sol.jpg', Sol, 3); va(pg, 2)
        # un sort le touche, sans main levée
        for q in ('feu', 'glace'):
            remise(pg, 10.6, 5); E(pg, "__essai.lancer('%s')" % q); v0 = E(pg, '__essai.armure.vie')
            for k in range(300):
                va(pg, 1 / 30)
                if E(pg, '__essai.armure.vie') != v0: break
            G, t = [], 0
            for m in [0.03, 0.1, 0.2, 0.35, 0.55, 0.9]: va(pg, m - t); t = m; G.append(vue(GROS, 300, 240))
            planche('coup-recu-%s.jpg' % q, G, 3); va(pg, 1.5)
        # le givre avec les cristaux : leurs ombres se voient
        remise(pg, 10.6, 11); E(pg, "window.__tirage = [[9.0,7.0],[4,9],[15.5,9],[6,13],[14,13],[17,15]]; __essai.lancerMain('glace')"); va(pg, 4.4); E(pg, '__essai.lancerCristaux()'); va(pg, 1.9); a = vue(); va(pg, 2.6); planche('givre-et-cristaux.jpg', [a, vue()], 2)
        for k in range(80):
            if E(pg, '!__essai.ZN.q && __essai.peutVague()'): break
            va(pg, 0.3)
        E(pg, '__essai.h.vie = 100; __essai.h.x = 10.6; __essai.h.y = 17.5; __essai.lancerVague()'); va(pg, 14)
        # l'orbe : au sol (calme, instable), l'auréole ; portée ; la bonne lanterne
        remise(pg, 11.6, 7.2); E(pg, "window.__orbe = [9.4, 6.0]; __essai.lancerOrbe('rouge')"); L = []; va(pg, 1.6); L.append(vue('9.4, 6.0, 0.8')); va(pg, 6.4); L.append(vue('9.4, 6.0, 0.8')); va(pg, 2.12); L.append(vue('9.4, 6.0, 0.5'))
        remise(pg, 11.6, 7.2); E(pg, "__essai.lancerOrbe('or')"); va(pg, 1.3); E(pg, '__essai.h.x = 9.4; __essai.h.y = 6.4'); va(pg, 0.6); L.append(vue(HER))
        R = E(pg, '[__essai.RECEP.or.x, __essai.RECEP.or.y]'); E(pg, '__essai.h.x = %f; __essai.h.y = %f' % (R[0] + 1.3, R[1] - 0.9)); va(pg, 0.5); L.append(vue('%f, %f, 2.0' % (R[0], R[1]))); va(pg, 0.3); L.append(vue('%f, %f, 2.0' % (R[0], R[1])))
        planche('orbe.jpg', L, 3)
        remise(pg, 15.5, 14.6); E(pg, "__essai.lancerOrbe('rouge')"); va(pg, 1.6); E(pg, '__essai.h.x = 9.4; __essai.h.y = 6.4'); va(pg, 0.3); E(pg, '__essai.h.x = 15.5; __essai.h.y = 14.6'); va(pg, 1.0); a = vue('18.3, 16.07, 2.0')
        E(pg, '__essai.h.x = 16.9; __essai.h.y = 15.2'); va(pg, 0.55); b2 = vue('18.3, 16.07, 2.0'); va(pg, 1.2); planche('lanterne-rouge.jpg', [a, b2, vue(HER)], 3)
        print('erreurs :', err[:5])
    b.close()
