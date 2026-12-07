# essai_sons.py [tout|mesures|moments] : les sons du combat contre l'armure (6 décembre ; go de Romain à 16 h 14).
#   mesures : chaque son est fabriqué « hors ligne » dans la vraie page (rien ne sort du haut-parleur) ; on mesure sa force et sa durée :
#             aucun son muet, aucun qui sature, aucun qui traîne ;
#   moments : le combat joué pas à pas ; à chaque moment, le bon son est demandé (SONS.joues compte les demandes, même sans haut-parleur).
import time, sys, json
from playwright.sync_api import sync_playwright
quoi = sys.argv[1] if len(sys.argv) > 1 else 'tout'
ok = True; err = []
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    def page():
        pg = b.new_page(viewport={'width': 844, 'height': 390})
        pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
        for i in range(300):
            if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
            time.sleep(0.5)
        pg.evaluate('__essai.sonInit()')   # (7 déc. : les vrais sons, chargés après le premier toucher ; on les attend)
        for i in range(500):
            if pg.evaluate('__essai.SONS.aCharger > 0 && __essai.SONS.charges >= __essai.SONS.aCharger'): break
            time.sleep(0.5)
        return pg
    if quoi in ('tout', 'mesures'):
        print('== chaque son, fabriqué hors ligne et mesuré', flush=True)
        pg = page(); E = pg.evaluate
        noms = E("__essai.NOMS_SONS"); print('      %d sons' % len(noms), flush=True)
        VAR = {'charge': [{'q': 'glace', 'd': 1.5}, {'q': 'feu', 'd': 3}, {'q': 'soin', 'd': 2}], 'part': [{'q': 'glace'}, {'q': 'feu'}, {'q': 'soin'}],
               'impact': [{'q': 'glace', 'sur': 'armure'}, {'q': 'feu', 'sur': 'armure'}, {'sur': 'bulle'}, {'sur': 'coque'}, {'sur': 'cristal'}], 'main': [{'q': 'glace'}, {'q': 'feu'}],
               'eclate': [{'q': 'glace'}, {'q': 'feu'}], 'coqueBat': [{'u': 0}, {'u': 1}]}
        M = {}; faibles = []; forts = []; longs = []
        for n in noms + ['rayon']:
            for o in VAR.get(n, [{'q': 'or'}] if n == 'rayon' else [{}]):
                m = E("([n, o, d]) => __essai.sonMesure(n, o, d)", [n, o, 13 if n == 'rayon' else 5]); cle = n + (' ' + '/'.join(str(v) for v in o.values()) if o else ''); M[cle] = m
                if m is None or m['pic'] < 0.03: faibles.append((cle, m))
                elif m['pic'] > 0.985: forts.append((cle, m))
                if m and m['duree'] > (12.5 if n == 'rayon' else 7.5): longs.append((cle, m))
        for k in sorted(M, key=lambda k: -M[k]['pic']): print('      %-26s pic %.2f  moyenne %.3f  %.1f s' % (k, M[k]['pic'], M[k]['rms'], M[k]['duree']), flush=True)
        regle('aucun son muet (le plus faible doit se voir sur la mesure : pic au-dessus de 0,03)', not faibles, faibles)
        regle('aucun son ne sature (pic sous 0,985, avant même le limiteur du moteur)', not forts, forts)
        regle('aucun son ne traîne plus de 7,5 s (sauf le laser, qui dure tant qu\'il est là)', not longs, longs)
        # (7 déc., Romain : « les sons, ils se coupent de façon comme ça, d'un coup net […] Ça s'arrête jamais net. C'est toujours en fondu. »)
        vrais = [n for n in E("__essai.NOMS_VRAIS()") if not n.endswith('Boucle')]; nets = []; FD = {}
        for n in vrais:
            m = E("([n]) => __essai.sonMesure('vrai:' + n, {}, 8)", [n]); FD[n] = m
            if not m or m['pic'] < 0.02 or m['finDb'] > -18: nets.append((n, m and m['finDb']))
        print('      %d vrais sons et voix mesurés ; leur fin : de %.0f à %.0f dB sous leur moment le plus fort' % (len(vrais), min(FD[n]['finDb'] for n in FD if FD[n]), max(FD[n]['finDb'] for n in FD if FD[n])), flush=True)
        regle('chaque vrai son (et chaque voix) finit en s\'éteignant : ses 80 dernières ms au moins 18 dB sous son moment le plus fort', not nets, nets)
        for n in ('feuBoucle', 'givreBoucle', 'pierreBoucle'):
            m = E("([n]) => __essai.sonMesure('nappe:' + n, {}, 6)", [n]); regle('la nappe « %s » tourne, puis s\'éteint en fondu (fin à %s dB)' % (n, m and m['finDb']), m and m['pic'] > 0.03 and m['finDb'] < -18, m)
        pics = [M[k]['pic'] for k in M]; regle('les petits gestes restent plus doux que les coups de Grosbec (7 déc. : « des sons épiques »)', max(M[k]['rms'] for k in M if k.split(' ')[0] in ('saut', 'atterrir', 'tic', 'orbePrise')) < min(M[k]['rms'] for k in M if k.split(' ')[0] in ('coupImpact', 'vague', 'crevasses', 'fin')), '')
        pg.close()
    if quoi in ('tout', 'moments'):
        print('== à chaque moment du combat, son son', flush=True)
        pg = page(); E = pg.evaluate
        J = lambda: E("Object.assign({}, __essai.SONS.joues)")
        def depuis(a, b_): return {k: b_[k] - a.get(k, 0) for k in b_ if b_[k] - a.get(k, 0) > 0}
        E("window.__pilote = true; __essai.avancer(0.3)"); a = J()
        E("__essai.P2.reg.pisteur = 0; __essai.demarrerCombat(1, true); __essai.avancer(0.5); __essai.P2.prochaine = 999; __essai.h.x = 10.6; __essai.h.y = 9"); d = depuis(a, J())
        regle('le combat commence : quelques notes de luth', d.get('combat') == 1, d); a = J()
        E("__essai.lancer('glace'); __essai.avancer(0.5)"); d1 = depuis(a, J()); E("__essai.avancer(1.2)"); d2 = depuis(a, J()); E("__essai.avancer(2.5)"); d3 = depuis(a, J())
        regle('un sort : le luth pendant le lancement, la note qui part, puis son choc sur l\'armure', d1 == {'charge': 1} and d2.get('part') == 1 and d3.get('impact') == 1 and 'coupe' not in d3, [d1, d2, d3]); a = J()
        E("__essai.lancer('feu'); __essai.avancer(0.8); __essai.sauter(1, 0); __essai.avancer(1.2)"); d = depuis(a, J())
        regle('un sort coupé par un saut : la corde étouffée, le saut, la réception ; pas de note qui part', d.get('charge') == 1 and d.get('coupe') == 1 and d.get('saut') == 1 and d.get('atterrir') == 1 and 'part' not in d, d); a = J()
        E("__essai.avancer(2); __essai.lancer('soin'); __essai.avancer(2.3)"); d = depuis(a, J()); regle('le soin', d.get('charge') == 1 and d.get('soin') == 1, d); a = J()
        E("__essai.coupDePoing('centre'); __essai.h.protege = 99; __essai.avancer(4.5)"); d = depuis(a, J()); regle('le coup de poing : il crie, son gant crépite jusqu\'à l\'impact, les fissures montent, puis l\'explosion', d.get('voix-genoux') == 1 and d.get('coupAnnonce') == 1 and d.get('coupImpact') == 1 and d.get('coupFissures') == 1 and d.get('coupBoum') == 1, d); a = J()
        E("for (let k = 0; k < 40 && !__essai.peutCristaux(); k++) __essai.avancer(0.25); __essai.lancerCristaux(); __essai.avancer(5)"); d = depuis(a, J()); regle('les cristaux et les rochers : il crie, l\'appel monte, chaque cristal siffle puis tombe (six), les rochers s\'écrasent (7 déc., 15 h 29)', d.get('voix-ciel') == 1 and d.get('cristauxAppel') == 1 and d.get('chuteSiffle', 0) >= 6 and d.get('cristalChute') == 6 and d.get('rocheImpact', 0) >= 10, d); a = J()
        E("for (let k = 0; k < 40 && !__essai.peutVague(); k++) __essai.avancer(0.25); __essai.lancerVague(); __essai.avancer(7)"); d = depuis(a, J()); regle('la vague : il crie, il tape du pied, la lave jaillit, le feu reste', d.get('voix-brulez') == 1 and d.get('vagueAnnonce') == 1 and d.get('pasRobot') == 1 and d.get('vague') == 1 and d.get('nappe:feu') == 1 and 'nappeFin:feu' not in d, d); a = J()
        E("__essai.avancer(6)"); d = depuis(a, J()); regle('la vague, la fin : le feu s\'éteint en fondu, puis les cristaux craquent et se brisent', d.get('nappeFin:feu') == 1 and d.get('cristalCraque', 0) >= 1 and d.get('cristalBrise', 0) >= 1, d); a = J()
        E("window.__calme = (s) => { for (let k = 0; k < s / 0.25; k++) { __essai.P2.prochaine = 999; __essai.avancer(0.25); } }; __calme(4)")
        a = J()
        E("__essai.lancerReparateurs(1); for (let k = 0; k < 80 && !__essai.REP.actifs.some(r => r.etat === 'rayon'); k++) __calme(0.25); __calme(1.5); __essai.casserReparateur(__essai.REP.actifs[0]); __calme(4)"); d = depuis(a, J())
        regle('un réparateur : il arrive, son rayon, le « + » de Grosbec, il casse', d.get('reparateur') == 1 and d.get('reparateurRayon') == 1 and d.get('reparateurCasse') == 1, d); a = J()
        E("__essai.P2.prochaine = 999; __essai.h.protege = 0; __essai.blesser(30); __essai.avancer(0.2); __essai.blesser(300); __essai.avancer(11)"); d = depuis(a, J()); regle('touché, puis à terre, puis relevé', d.get('blesse') == 2 and d.get('mort') == 1 and d.get('releve') == 1, d); a = J()
        # la bulle, le code (7 déc. au soir : les cristaux se brisent maintenant dès que le feu ne brûle plus ; un réparateur du premier tiers peut
        # alors arriver pendant l'essai et soigner l'armure : on casse ceux qui sont là avant de vider l'armure)
        E("__essai.REP.actifs.filter(r => r.etat !== 'mort').forEach(r => __essai.casserReparateur(r)); __essai.avancer(1.5)"); a = J()
        E("__essai.h.protege = 99; __essai.armure.vie = 0; __essai.avancer(0.5); __essai.pisteurCrie(); __essai.ouvrirCode(); __essai.taperCode('🌙'); __essai.taperCode('🌙'); __essai.taperCode('⭐'); __essai.avancer(0.3)"); d = depuis(a, J())
        regle('la bulle, le sifflet du Pisteur, les touches du code, le code faux', d.get('bulle') == 1 and d.get('pisteur') == 1 and d.get('touche') == 3 and (d.get('codeFaux') == 1 or d.get('codeBon') == 1), d); a = J()
        E("__essai.lancer('glace'); __essai.avancer(3.6)"); d = depuis(a, J()); regle('un sort sur la bulle', d.get('impact') == 1, d); a = J()
        E("__essai.reussirCode(); __essai.avancer(4)"); d = depuis(a, J()); regle('le bon code, puis le ventre de Grosbec qui s\'ouvre', d.get('codeBon') == 1 and d.get('tiers2') == 1, d); a = J()
        # le deuxième tiers
        E("__essai.P2.prochaine = 999; window.__orbe = [8, 5]; __essai.h.x = 15; __essai.h.y = 14; __essai.lancerOrbe('or'); __essai.avancer(6.2)"); d = depuis(a, J()); regle('une orbe : elle sort, se pose, son impulsion', d.get('orbe') == 1 and d.get('orbePose') == 1 and d.get('impulsion') == 1 and d.get('blesse', 0) == 0, d); a = J()
        L = E("[__essai.RECEP.or.x, __essai.RECEP.or.y]"); E("__essai.h.x = 8; __essai.h.y = 5; __essai.avancer(0.3); __essai.h.x = %f; __essai.h.y = %f; __essai.avancer(0.6)" % (L[0] + 1.2, L[1] - 0.8)); d = depuis(a, J())
        regle('on la prend, on la rapporte : le carillon de la bonne lanterne', d.get('orbePrise') == 1 and d.get('orbeBonne') == 1, d); a = J()
        E("__essai.h.x = 10.6; __essai.h.y = 10; __essai.lancerMain('glace'); __essai.avancer(14)"); d = depuis(a, J()); regle('la main glacée : il crie, elle se lève, le sol gèle tant que ça dure, puis le givre éclate et le bruit s\'éteint en fondu', d.get('voix-gelez') == 1 and d.get('main') == 1 and d.get('nappe:zone') == 1 and d.get('eclate') == 1 and d.get('nappeFin:zone', 0) >= 1, d); a = J()
        # le troisième tiers
        E("for (let k = 0; k < 40 && __essai.ZN.q; k++) __essai.avancer(0.5); __essai.armure.vie = 0; __essai.avancer(0.5); __essai.pisteurCrie(); __essai.reussirCode(); for (let k = 0; k < 60 && __essai.P2.tiers < 3; k++) __essai.avancer(0.5); __essai.avancer(1); __essai.P2.prochaine = 999; __essai.T3.tR = __essai.T3.tC = __essai.T3.tD = 9999"); d = depuis(a, J())
        regle('vers le troisième tiers : les crevasses, le bras de Grosbec qui cède', E("__essai.P2.tiers") == 3 and d.get('crevasses') == 1 and d.get('tiers3') == 1, d); a = J()
        E("__essai.h.x = 10.6; __essai.h.y = 15; __essai.lancerDoigts(); __essai.avancer(3)"); d = depuis(a, J()); regle('la main au sol : l\'énergie qui monte, puis l\'éclat', d.get('doigts') == 1 and d.get('doigtsBoum') == 1, d); a = J()
        E("__essai.armure.vie = 500; __essai.h.x = 16; __essai.h.y = 14; __essai.lancerRayon('or'); __essai.avancer(5); __essai.h.x = 4.37; __essai.h.y = 8.5; __essai.avancer(1); __essai.h.x = 16; __essai.h.y = 14; __essai.avancer(7)"); d = depuis(a, J())
        regle('le laser : son bourdon tant qu\'il est là, le « + » de Grosbec chaque seconde, le grésillement quand on le coupe, et il se tait à la fin', d.get('rayon') == 1 and d.get('rayonFin') == 1 and d.get('soinArmure', 0) >= 4 and d.get('rayonCoupe') == 1 and E("!__essai.SONS.boucles.rayon"), d); a = J()
        E("__essai.h.vie = 100; __essai.h.x = 10.6; __essai.h.y = 15; __essai.lancerCoque(); __essai.avancer(11.2)"); d = depuis(a, J())
        regle('le bouclier : l\'annonce, il jaillit, son cœur qui bat de plus en plus vite (plus de dix battements), l\'explosion', d.get('coqueAnnonce') == 1 and d.get('coque') == 1 and d.get('coqueBat', 0) >= 10 and d.get('coqueExplose') == 1, d); a = J()
        E("__essai.avancer(3); __essai.h.vie = 100; __essai.h.terre = 0; __essai.lancerCoque(); __essai.avancer(1.5); __essai.blesserArmure(60); __essai.avancer(1)"); d = depuis(a, J()); regle('le bouclier cassé : il se brise', d.get('coqueCasse') == 1 and 'coqueExplose' not in d, d); a = J()
        E("__essai.h.x = 10.6; __essai.h.y = 6.2; __essai.lancerDanse(); __essai.avancer(5)"); d = depuis(a, J()); regle('la danse : le grondement du début, un coup à chaque explosion des anneaux', d.get('danse') == 1 and d.get('anneaux', 0) >= 2, d); a = J()
        E("__essai.T3.danse = null; __essai.armure.vie = 0; __essai.avancer(0.5); __essai.pisteurCrie(); __essai.reussirCode(); __essai.avancer(5)"); d = depuis(a, J())
        regle('la fin : l\'armure éclate, puis la fanfare du luth', E("__essai.P2.fini") and d.get('fin') == 1 and d.get('victoire') == 1, d)
        # le bouton « Son » du menu
        e = E("(() => { const b = document.querySelector('#mSon'), t0 = b.textContent; b.click(); const t1 = b.textContent, a1 = __essai.SONS.actif; b.click(); return [t0, t1, a1, __essai.SONS.actif, b.textContent]; })()")
        regle('le menu ⏸ : un bouton « Son : oui / non »', 'oui' in e[0] and 'non' in e[1] and e[2] is False and e[3] is True and 'oui' in e[4], e)
        pg.close()
    b.close()
print('ERREURS DE LA PAGE :' if err else 'aucune erreur dans la page', *err[:8], sep='\n   ')
print('TOUT EST BON' if ok and not err else 'IL Y A DES RATÉS')
