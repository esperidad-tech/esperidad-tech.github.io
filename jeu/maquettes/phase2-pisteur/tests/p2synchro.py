# Les deux phases 2 reliées (8 décembre) : la page du Pisteur et celle de ceux de devant, lancées ensemble, en temps vrai.
# On note, sur l'horloge du navigateur, quand ceux de devant lancent leur vague et quand le feu part dans le temple du Pisteur :
# l'écart doit être celui de la partition (le feu part 1,03 s après le cri de la vague), à l'écart des deux départs près.
# python3 tests/p2synchro.py [port du Pisteur] [port de ceux de devant]
import time, sys, json
from playwright.sync_api import sync_playwright
pP = sys.argv[1] if len(sys.argv) > 1 else '8780'; pD = sys.argv[2] if len(sys.argv) > 2 else '8781'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    A = b.new_page(viewport={'width': 480, 'height': 222}); B = b.new_page(viewport={'width': 422, 'height': 195}); err = []
    for pg in (A, B): pg.on('pageerror', lambda e: err.append(str(e)[:200]))
    A.goto('http://localhost:%s/index.html' % pP); B.goto('http://localhost:%s/index.html' % pD); B.evaluate("choisir('barde')")
    for i in range(400):
        okA = A.evaluate("!!window.V3PRET && !document.getElementById('btnGo').disabled")
        okB = B.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())')
        if okA and okB: break
        time.sleep(0.5)
    A.evaluate("localStorage.setItem('p2pisteur_aquatre','1')"); B.evaluate("localStorage.setItem('brumeval_p2_aquatre','1')")
    # « 3, 2, 1… GO ! » : les deux boutons ; puis les deux pages avancent du même temps, pas à pas (un navigateur sans carte graphique fait 3 images
    # par seconde : en temps vrai, le jeu de ceux de devant y traîne ; sur un vrai appareil, il suit l'horloge)
    A.evaluate("document.getElementById('btnGo').click()"); A.evaluate("__pt.figer(true);__pt.invincible(true);PH2.hor=0;")
    B.evaluate("window.__pilote = true; window.__aQuatre = true; document.querySelector('#bCombat').click(); __essai.h.protege = 9999; __essai.P2.hor = 0")
    part = A.evaluate("PARTITION.partition(1)"); partB = B.evaluate("PARTITION.partition(1)")
    print('même partition sur les deux pages :', part == partB, part['vagues'][:2], part['symboles'], part['pisteur'])
    vuA = []; nA = 0
    for k in range(int((part['vagues'][1]['feu'] + 2) / 0.25)):
        A.evaluate("__pt.pas(15, 1/60)"); B.evaluate("__essai.avancer(0.25)")
        a = A.evaluate("(()=>{const W=__p2.PH2.vg;return W?[W.n,+(__p2.PH2.hor-W.t).toFixed(2)]:null})()")
        if a and a[0] != nA: nA = a[0]; vuA.append(a[1])
    vuB = [j['hor'] for j in B.evaluate("__essai.P2.journal") if j['quoi'] == 'attaque' and j['q'] == 'vague']
    print('le feu part dans le temple à', vuA, '; ceux de devant crient la vague à', vuB)
    ok = len(vuA) >= 2 and len(vuB) >= 2
    for k in range(2 if ok else 0):
        e = vuA[k] - vuB[k]; attendu = part['vagues'][k]['feu'] - part['vagues'][k]['vague']
        print('vague %d : le feu part dans le temple %.2f s après le cri de la vague (partition : %.2f s)' % (k + 1, e, attendu)); ok = ok and abs(e - attendu) < 0.35
    s1 = A.evaluate("__p2.p2Attendu()"); s2 = B.evaluate("(()=>{const S=__essai.PART.partition(1).symboles;return[S.barde,S.sage,S.alchimiste]})()")
    print('la console du Pisteur attend', s1, '; ceux de devant ont', s2); ok = ok and s1 == s2
    print('pages :', err[:4]); print('BON' if ok else 'RATÉ'); b.close()
