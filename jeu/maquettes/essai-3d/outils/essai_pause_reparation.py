# essai_pause_reparation.py : la pause où Grosbec répare (Romain, 8 déc. matin, à la voix).
#   sous la bulle : plus aucune attaque ; sa vie remonte de 15 % en 1 min, « +5 » toutes les 2 s ; au bout d'1 min sans code : « Hop là ! »,
#   le combat reprend sur ce tiers (à 150), le même symbole ; le Pisteur crie, on tape le code en se battant ; « Attends tes amis » : rien ne
#   bouge, on ne prend plus de coups, jusqu'au bouton GO ; puis le tiers suivant ; aux tiers 2 et 3 : le code vite, GO, la fin.
import time, json, os
from playwright.sync_api import sync_playwright
os.makedirs('captures/pause-8dec', exist_ok=True)
ok = True
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
        time.sleep(0.5)
    E("window.__pilote = true; __essai.avancer(0.2); __essai.P2.reg.pisteur = 0; document.querySelector('#bCombat').click(); __essai.avancer(0.1)")
    E("for (let i = 0; i < 20 * 30; i++) { __essai.avancer(1 / 30); if (__essai.h.vie < 40) __essai.h.vie = 100; }")   # (20 s de combat)
    vu = lambda q: E("(() => { const e = document.querySelector('%s'); return !!e && getComputedStyle(e).display !== 'none'; })()" % q)
    # 1. il est battu : la bulle, plus d'attaque, il répare
    E("__essai.armure.vie = 0; __essai.avancer(1 / 30)")
    r = E("({ phase: __essai.P2.phase, symb: __essai.P2.symbole, n: __essai.P2.journal.length })"); regle('battu : la bulle', r['phase'] == 'bulle', r['phase'])
    symbole = r['symb']; n0 = r['n']; vies = []
    for k in range(59):
        E("for (let i = 0; i < 30; i++) { __essai.avancer(1 / 30); if (__essai.h.vie < 40) __essai.h.vie = 100; }")
        vies.append(E('Math.round(__essai.armure.vie)'))
        if k == 20: pg.screenshot(path='captures/pause-8dec/repare.jpg', type='jpeg', quality=82)
    j = E("__essai.P2.journal.slice(%d)" % n0)
    att = [e for e in j if e['quoi'] == 'attaque']
    regle('sous la bulle : aucune attaque en 59 s', not att, att[:3])
    regle('sa vie remonte de 5 toutes les 2 s', vies[1] == 5 and vies[3] == 10 and vies[19] == 50 and vies[57] == 145, [vies[i] for i in (1, 3, 19, 39, 57)])
    regle('la barre la montre (🛡 et le nombre)', E("document.querySelector('#vieArmure').lastElementChild.textContent").startswith('🛡'), E("document.querySelector('#vieArmure').lastElementChild.textContent"))
    regle('le symbole est là', vu('#symb'))
    # 2. une minute : il revient
    E("for (let i = 0; i < 2 * 30; i++) { __essai.avancer(1 / 30); if (__essai.h.vie < 40) __essai.h.vie = 100; }")
    r = E("({ phase: __essai.P2.phase, revient: __essai.P2.journal.filter(e => e.quoi === 'revient').map(e => [e.t, e.vie]), neuf: __essai.SONS.joues['voix-neuf'] || 0 })")
    regle('au bout d\'1 min : il revient, à 150, « Hop là ! »', r['phase'] == 'combat' and len(r['revient']) == 1 and r['revient'][0][1] == 150 and r['neuf'] == 1, r)
    E("for (let i = 0; i < 12 * 30; i++) { __essai.avancer(1 / 30); if (__essai.h.vie < 40) __essai.h.vie = 100; }")
    j = E("__essai.P2.journal.slice(%d)" % n0); regle('le combat a repris (des attaques)', sum(1 for e in j if e['quoi'] == 'attaque') >= 2, [e.get('q') for e in j if e['quoi'] == 'attaque'][:5])
    regle('le même symbole', E('__essai.P2.symbole') == symbole, symbole)
    # 3. le Pisteur crie pendant le combat : on tape le code en se battant
    E("__essai.pisteurCrie(); __essai.avancer(1 / 30)"); regle('le cri du Pisteur et le bouton Code, en plein combat', vu('#cri') and E('__essai.P2.phase') == 'combat')
    E("(() => { const e = __essai; e.h.terre = 0; e.ouvrirCode(); for (const s of e.P2.cri) e.taperCode(s); })()")
    regle('le code bon : « Attends tes amis »', E('__essai.P2.phase') == 'amis' and vu('#amis'), E('__essai.P2.phase'))
    pg.screenshot(path='captures/pause-8dec/amis.jpg', type='jpeg', quality=82)
    n1 = E('__essai.P2.journal.length'); E("for (let i = 0; i < 20 * 30; i++) __essai.avancer(1 / 30)")
    j = E("__essai.P2.journal.slice(%d)" % n1); regle('en attendant les amis : rien ne bouge (20 s)', E('__essai.P2.phase') == 'amis' and not [e for e in j if e['quoi'] == 'attaque'], [e['quoi'] for e in j][:4])
    regle('on ne prend plus de coups', E('__essai.blesser(30)') == 0)
    regle('le bouton GO est jaune', 'jaune' in E("document.querySelector('#aGo').className"))
    E("document.querySelector('#aGo').click()"); regle('GO : le tiers suivant part', E('__essai.P2.phase') == 'transfo' and not vu('#amis'), E('__essai.P2.phase'))
    for i in range(40):
        E("for (let i = 0; i < 30; i++) __essai.avancer(1 / 30)")
        if E('__essai.P2.tiers') == 2 and E('__essai.P2.phase') == 'combat': break
    regle('tiers 2, à 1 000 (rien en plus)', E('[__essai.P2.tiers, __essai.P2.phase, Math.round(__essai.armure.vie)]') == [2, 'combat', 1000], E('[__essai.P2.tiers, __essai.P2.phase, Math.round(__essai.armure.vie)]'))
    # 4. tiers 2 et 3 : le code vite
    for t in (2, 3):
        E("for (let i = 0; i < 6 * 30; i++) { __essai.avancer(1 / 30); if (__essai.h.vie < 40) __essai.h.vie = 100; }")
        E("__essai.armure.vie = 0; __essai.avancer(1 / 30); __essai.avancer(3); __essai.pisteurCrie(); __essai.h.terre = 0; __essai.ouvrirCode(); for (const s of __essai.P2.cri) __essai.taperCode(s);")
        regle('tiers %d : le code → les amis' % t, E('__essai.P2.phase') == 'amis', E('__essai.P2.phase'))
        E("__essai.partirGo()")
        for i in range(60):
            E("for (let i = 0; i < 30; i++) __essai.avancer(1 / 30)")
            if (t == 2 and E('__essai.P2.tiers') == 3 and E('__essai.P2.phase') == 'combat') or (t == 3 and E('__essai.P2.fini')): break
    regle('la fin : l\'armure détruite', E('__essai.P2.fini') and vu('#fin'))
    regle('aucune erreur', not err, err[:4])
    b.close()
print('TOUT BON' if ok else 'PROBLÈME')
