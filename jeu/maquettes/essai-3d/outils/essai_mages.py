# essai_mages.py : le Sage et l'Alchimiste dans l'essai (6 déc. ; Romain, 18 h 36 : « fais-moi aussi les 2 autres personnages »), dans la vraie page.
import time, sys
from playwright.sync_api import sync_playwright
ok = True; err = []
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg0 = b.new_page(viewport={'width': 844, 'height': 390}); pg0.goto('http://localhost:8766/index.html')
    regle('le premier écran propose quatre héros, dont le Sage et l\'Alchimiste (boutons jaunes)', pg0.evaluate("[...document.querySelectorAll('#choix .jaune')].map(b => b.dataset.q).join(',')") == 'barde,pisteur,sage,alchimiste'); pg0.close()
    for q, mots in (('sage', ('Run_03', 'Charged_Spell_Cast')), ('alchimiste', ('Lean_Forward_Sprint', 'Crouch_Charge_and_Throw'))):
        print('== ' + q, flush=True)
        pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
        pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('%s')" % q); E = pg.evaluate
        for i in range(300):
            if E('!!(window.__essai&&window.__essai.pret&&window.__essai.pretAChaud())'): break
            time.sleep(0.5)
        E("window.__pilote = true; __essai.h.x = 10.6; __essai.h.y = 12.5; __essai.avancer(1)")
        e = E("({ os: !!__essai.OS().RightHand, luth: !!__essai.LUTH(), barde: document.body.classList.contains('barde'), sorts: getComputedStyle(document.querySelector('#bFeu')).display !== 'none' })")
        regle('son modèle est chargé (pas de luth) ; il a les boutons de sorts du Barde', e['os'] and not e['luth'] and e['barde'] and e['sorts'], e)
        P0 = E("__essai.rendu.info.programs.length"); v0 = E("__essai.armure.vie")
        E("__essai.lancer('glace'); __essai.avancer(0.8)"); w = E("__essai.h.mg && __essai.h.mg.w")
        E("__essai.avancer(0.8)"); t = E("__essai.tirs.map(s => s.q)"); E("__essai.avancer(3)"); v1 = E("__essai.armure.vie")
        regle('le sort de glace : son geste pendant la charge, le sort part de sa main et touche Grosbec (10 points)', w and w > 0.9 and t == ['glace'] and abs(v0 - v1 - 10) < 0.01, [w, t, v0, v1])
        E("__essai.lancer('feu'); __essai.avancer(3.1)"); t = E("__essai.tirs.map(s => s.q)"); E("__essai.avancer(3.5)"); v2 = E("__essai.armure.vie")
        regle('le sort de feu : 50 points', t == ['feu'] and abs(v1 - v2 - 50) < 0.01, [t, v1, v2])
        E("__essai.h.vie = 40; __essai.lancer('soin'); __essai.avancer(2.3)"); vh = E("__essai.h.vie")
        regle('le soin : il se soigne', vh > 40, vh)
        E("__essai.lancer('feu'); __essai.avancer(1); __essai.sauter(1, 0); __essai.avancer(0.6)"); c = E("({ sort: __essai.h.sort, mg: __essai.h.mg ? __essai.h.mg.coupe : null })")
        regle('un sort coupé par un saut : il ne part pas, le geste s\'efface', c['sort'] is None and c['mg'] in (True, None), c)
        E("__essai.avancer(2)"); P1 = E("__essai.rendu.info.programs.length")
        regle('aucun programme de dessin préparé pendant les sorts (pas d\'à-coup au premier sort)', P1 == P0, [P0, P1])
        n = E("Object.keys(__essai.OS()).length")
        pg.close()
    print('aucune erreur dans la page' if not err else 'erreurs : ' + str(err[:4]))
    print('TOUT EST BON' if ok and not err else 'IL Y A DES RATÉS'); b.close()
