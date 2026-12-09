# essai_vrais_sons.py [chrome|webkit] : les vrais sons (7 déc.) dans la vraie page — tous chargés et décodés, et chaque moment joue le bon.
# (7 déc. après-midi : un son peut avoir ses versions, nom2, nom3… que le jeu tire au hasard : on les compte toutes)
VRAIS_DE = "Object.entries(__essai.SONS.vrais).filter(([k]) => k === '%s' || /^%s[0-9]+$/.test(k)).reduce((a, [, v]) => a + v, 0)"
import time, sys
from playwright.sync_api import sync_playwright
moteur = sys.argv[1] if len(sys.argv) > 1 else 'chrome'; ok = True; err = []
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
ATTENDU = [('impact', "{q:'glace',sur:'armure'}", 'impactGlace'), ('impact', "{q:'feu',sur:'armure'}", 'impactFeu'), ('impact', "{q:'feu',sur:'bulle'}", 'impactBulle'),
  ('impact', "{q:'glace',sur:'cristal'}", 'impactCristal'), ('cristalChute', "{pan:0.3}", 'cristalChute'), ('cristalBrise', '{}', 'cristalBrise'), ('vague', '{}', 'vague'),
  ('crevasses', '{}', 'crevasses'), ('orbeMauvaise', '{}', 'orbeMauvaise'), ('main', "{q:'glace'}", 'mainGlace'), ('main', "{q:'feu'}", 'mainFeu'), ('eclate', "{q:'glace'}", 'eclateGlace'),
  ('coqueBat', '{u:0.5}', 'coqueBat'), ('coqueExplose', '{}', 'coqueExplose'), ('rayonCoupe', '{}', 'rayonCoupe'), ('soinArmure', '{}', 'soinArmure'), ('fin', '{}', 'fin')]
with sync_playwright() as p:
    b = p.webkit.launch() if moteur == 'webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    for q in ('barde', 'alchimiste', 'sage'):
        print('== ' + q, flush=True)
        pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.on('pageerror', lambda e: err.append(str(e)[:300]))
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('%s')" % q); E = pg.evaluate
        for i in range(300):
            if E('!!(window.__essai&&window.__essai.pret)'): break
            time.sleep(0.5)
        E('window.__pilote = true; __essai.sonInit()')
        for i in range(500):
            if E('__essai.SONS.aCharger > 0 && __essai.SONS.charges >= __essai.SONS.aCharger'): break
            time.sleep(0.5)
        n = E('[__essai.SONS.charges, __essai.SONS.aCharger]'); regle('les vrais sons (et les voix de Grosbec) sont tous chargés et décodés', n[0] == n[1] and n[0] >= 85, n)
        if q == 'barde':
            for nom, o, f in ATTENDU:
                avant = E(VRAIS_DE % (f, f)); E("__essai.son('%s', %s)" % (nom, o)); time.sleep(0.05); apres = E(VRAIS_DE % (f, f))
                regle('%s %s → le vrai son « %s »' % (nom, o, f), apres == avant + 1, [avant, apres])
            E("__essai.sonBoucle('rayon', {q:'rouge', d: 6, grace: 2})"); r = E("({ v: __essai.SONS.vrais.rayonBoucle || 0, b: !!__essai.SONS.boucles.rayon })"); E("__essai.sonArret('rayon')")
            regle('le laser : le vrai bourdon, en boucle, qui s\'arrête', r['v'] == 1 and r['b'] and not E('!!__essai.SONS.boucles.rayon'), r)
            v0 = E("__essai.SONS.vrais.bardePart || 0"); E("__essai.lancer('feu'); __essai.avancer(3.2)"); v1 = E("__essai.SONS.vrais.bardePart || 0")
            regle('le Barde : des accords pendant le lancement (fabriqués), et en partant un accord final avec son souffle', v1 == v0 + 1, [v0, v1])
        else:
            pre = 'alch' if q == 'alchimiste' else 'sage'
            E("__essai.h.x = 10.6; __essai.h.y = 12.5; __essai.avancer(0.5)")
            for s, d in (('glace', 1.6), ('feu', 3.1), ('soin', 2.1)):
                c = ({'glace': 'glaceCharge', 'feu': 'sageFeuCharge', 'soin': 'soinRuneCharge'} if q == 'sage' else {'glace': 'alchFioleGlace', 'feu': 'alchFioleFeu', 'soin': 'alchFioleSoin'})[s]   # (9 déc. : la rune de feu du Sage en morceaux, de vrais sons de banque — outils/banque_sons.py, essai_vol.py)
                a0 = E(VRAIS_DE % (c, c)); E("__essai.lancer('%s'); __essai.avancer(%f); __essai.avancer(3)" % (s, d)); a1 = E(VRAIS_DE % (c, c))
                regle('%s : son propre son pendant le lancement (%s)' % (s, c), a1 == a0 + 1, [a0, a1])
            imp = E("Object.keys(__essai.SONS.vrais).filter(k => /mpact|Allume|Lance|Verre/.test(k))")
            regle('ses sorts partent et touchent avec leurs vrais sons (' + ('fioles' if q == 'alchimiste' else 'runes') + ')', any(('Allume' in k or 'Lance' in k) for k in imp) and any(('mpact' in k or 'Verre' in k) for k in imp), imp)
        pg.close()
    print('aucune erreur dans la page' if not err else 'erreurs : ' + str(err[:4]))
    print('TOUT EST BON' if ok and not err else 'IL Y A DES RATÉS'); b.close()
