# essai_partition.py : la partition commune des quatre phases 2 (8 décembre) — chez ceux de devant, les cristaux, la vague et la danse
# tombent à l'heure de la partition (src/partition.js), comptée depuis le GO ; le symbole et le code du Pisteur viennent d'elle ; à quatre,
# pas de faux Pisteur, le bouton « Code » est à côté du symbole. (La page du Pisteur a son essai : phase2-pisteur/tests/p2regles.py.)
import time, sys, json
from playwright.sync_api import sync_playwright
ok = True; err = []
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.on('pageerror', lambda e: err.append(str(e)[:300]))
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')")
    for i in range(300):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
        time.sleep(0.5)
    E = pg.evaluate
    E("window.__pilote = true; window.__aQuatre = true; __essai.avancer(0.2); document.querySelector('#bCombat').click(); __essai.h.protege = 9999; __essai.avancer(0.1)")
    part = E("__essai.PART.partition(1)")
    for k in range(int((part['vagues'][1]['vague'] + 2) * 2)): E("__essai.avancer(0.5)")
    J = [j for j in E("__essai.P2.journal") if j['quoi'] == 'attaque' and j['q'] in ('cristaux', 'vague')]
    print('      ', [(j['q'], j.get('hor')) for j in J])
    v = [j['hor'] for j in J if j['q'] == 'vague']; c = [j['hor'] for j in J if j['q'] == 'cristaux']
    regle('les deux premières vagues à l\'heure de la partition (à 0,3 s près)', len(v) >= 2 and all(abs(v[i] - part['vagues'][i]['vague']) < 0.3 for i in range(2)), [v, [w['vague'] for w in part['vagues'][:2]]])
    regle('leurs cristaux 5 s avant', len(c) >= 2 and all(abs(c[i] - part['vagues'][i]['cristaux']) < 0.3 for i in range(2)), c)
    E("__essai.armure.vie = 0; __essai.avancer(0.6)")
    e = E("({ sym: __essai.P2.symbole, attendu: __essai.PART.partition(1).symboles.barde, cri: __essai.P2.cri, code2: !document.getElementById('bCode2').hidden })")
    regle('à quatre : le symbole du Barde est celui de la partition ; pas de faux Pisteur ; le bouton « Code » à côté du symbole', e['sym'] == e['attendu'] and e['cri'] is None and e['code2'], e)
    E("__essai.avancer(16)"); regle('à quatre : toujours pas de faux Pisteur 16 s après', E("__essai.P2.cri") is None)
    E("document.getElementById('bCode2').click(); __essai.avancer(0.1)"); regle('la fenêtre du code s\'ouvre sans cri', E("__essai.P2.code.ouvert"))
    E("for (const s of __essai.PART.partition(1).pisteur) __essai.taperCode(s); __essai.avancer(0.2)")
    regle('le code du Pisteur (partition) : « Attends tes amis »', E("__essai.P2.phase") == 'amis', E("__essai.P2.phase"))
    E("document.getElementById('aGo').click(); __essai.avancer(0.1)"); regle('GO : l\'heure repart de zéro', E("__essai.P2.hor") < 0.2, E("__essai.P2.hor"))
    # le troisième tiers : la danse à l'heure de la partition
    E("__essai.P2.tiers = 2; __essai.tiersSuivant(); __essai.P2.go = performance.now(); __essai.P2.hor = 0; __essai.P2.prochaine = 999")
    E("__essai.P2.prochaine = 999")
    d0 = E("__essai.PART.partition(3).danses[0]")
    for k in range(int((d0 + 1) * 2)): E("__essai.P2.prochaine = 999; __essai.avancer(0.5)")
    D = [j for j in E("__essai.P2.journal") if j['quoi'] == 'danse']
    regle('troisième tiers : la danse à l\'heure de la partition', len(D) >= 1 and abs(D[0]['hor'] - d0) < 0.6, [D[:1], d0])
    print('erreurs :', err[:4]); print('tout bon' if ok else '*** à revoir ***'); b.close()
