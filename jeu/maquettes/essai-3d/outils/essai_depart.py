# essai_depart.py : l'écran de départ du combat (Romain, 8 déc., 14 h 58 : « il faut s'assurer que le début il marche bien […] que tout se
# charge bien avant de commencer »). En temps réel, comme sur la tablette (pas en pilotage) :
#   1. « Combat » : l'écran « Chargement… » et sa barre ; pas de GO tant que tout n'est pas là ; on note ce qui arrive et quand ;
#   2. « Prêt ! », le bouton GO jaune ; GO : le combat part, la musique et « Approchez… » (sa voix du début) ;
#   3. une page neuve (« Rejouer », « Tiers 2 ») : l'écran de départ, et plus le combat tout seul ; GO : le tiers 2.
import time, json, os
from playwright.sync_api import sync_playwright
os.makedirs('captures/depart-8dec', exist_ok=True)
ok = True
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); err = []
    pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    E = pg.evaluate
    vu = lambda q: E("(() => { const e = document.querySelector('%s'); return !!e && getComputedStyle(e).display !== 'none'; })()" % q)
    pg.goto('http://localhost:8766/index.html'); t0 = time.time(); pg.evaluate("choisir('barde')")
    for i in range(400):
        if E("!!(window.__essai && document.querySelector('#bCombat') && getComputedStyle(document.querySelector('#bCombat')).display !== 'none' && window.__essai.pret)"): break
        time.sleep(0.25)
    print('      page prête (bouton Combat) après %.1f s ; sons chargés : %s' % (time.time() - t0, E("[__essai.SONS.charges, __essai.SONS.aCharger]")), flush=True)
    pg.click('#bCombat'); t1 = time.time()
    regle('Combat : l\'écran « Chargement… »', vu('#depart') and E("document.querySelector('#dTitre').textContent") == 'Chargement…' and not vu('#dGo') and not E('__essai.P2.actif'))
    pg.screenshot(path='captures/depart-8dec/chargement.jpg', type='jpeg', quality=80)
    pg.click('#dLire') ; time.sleep(0.2)
    suivi = []
    for i in range(240):
        r = E("({ part: __essai.DEP.part, pret: __essai.DEP.pret, manque: __essai.DEP.manque, complet: __essai.DEP.complet })")
        suivi.append((round(time.time() - t1, 1), r['part'], r['manque']))
        if r['pret']: break
        time.sleep(0.25)
    print('      la barre :', [s[1] for s in suivi[::max(1, len(suivi) // 10)]], ' ; prêt après %.1f s ; ce qui manquait au début : %s' % (time.time() - t1, suivi[0][2]), flush=True)
    regle('tout est chargé avant le GO (films, sons, armure, dessins)', r['pret'] and r['complet'], r['manque'])
    regle('« Prêt ! » et le bouton GO jaune', E("document.querySelector('#dTitre').textContent") == 'Prêt !' and vu('#dGo') and 'jaune' in E("document.querySelector('#dGo').className"))
    pg.screenshot(path='captures/depart-8dec/pret.jpg', type='jpeg', quality=80)
    films = E("__essai.DEP && [document.querySelectorAll('video').length]")
    pg.click('#dGo'); time.sleep(0.6)
    r = E("({ actif: __essai.P2.actif, phase: __essai.P2.phase, tiers: __essai.P2.tiers, dit: __essai.SONS.dit, combat: __essai.SONS.joues.combat || 0, appr: __essai.SONS.joues['voix-approchez'] || 0, ac: __essai.SONS.eveille })")
    regle('GO : le combat part', r['actif'] and r['phase'] == 'combat' and r['tiers'] == 1 and not vu('#depart'), r)
    regle('sa musique et sa voix du début (« Approchez… ») sont jouées pour de vrai', r['combat'] >= 1 and r['appr'] >= 1 and (r['dit'] or '').startswith('voix-approchez'), r)
    time.sleep(3); pg.screenshot(path='captures/depart-8dec/combat.jpg', type='jpeg', quality=80)
    # 3. une page neuve, droit au tiers 2 (comme le menu « Tiers 2 » ou « Rejouer »)
    E("window.name = JSON.stringify({ brumeval: { tiers: 2, vie: 1000, pisteur: 15, qui: 'barde' } }); location.reload()")
    time.sleep(2); t2 = time.time()
    for i in range(400):
        if E("!!(window.__essai && window.__essai.DEP && window.__essai.DEP.ouvert)"): break
        time.sleep(0.25)
    regle('page neuve : l\'écran de départ, pas le combat tout seul', E('__essai.DEP.ouvert') and not E('__essai.P2.actif') and vu('#depart'))
    for i in range(240):
        if E('__essai.DEP.pret'): break
        time.sleep(0.25)
    print('      page neuve : prêt après %.1f s' % (time.time() - t2), flush=True)
    pg.click('#dGo'); time.sleep(0.5)
    regle('GO : le tiers 2', E('[__essai.P2.actif, __essai.P2.tiers]') == [True, 2], E('[__essai.P2.actif, __essai.P2.tiers]'))
    regle('aucune erreur', not [e for e in err if 'speechSynthesis' not in e], err[:4])
    b.close()
print('TOUT BON' if ok else 'PROBLÈME')
