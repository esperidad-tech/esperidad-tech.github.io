# essai_voix_cris.py : les cris de Grosbec (8 déc., 23 h 29, Romain : « relancer des onomatopées de gros bec pour caler des endroits où il n'y
# a plus du tout de voix […] des rires, beaucoup de rires différents, des énervements, et tout un tas d'autres onomatopées »).
#   1. les 47 cris sont chargés ;  2. l'attaque dont les phrases sont retirées (le coup de poing) prend un grognement ;
#   3. une réaction ne passe jamais sur une voix ; une attaque annoncée coupe une réaction ; 4. « contre » et « au tapis » se mélangent aux cris ;
#   5. dans un vrai combat, les réactions sont appelées aux bons moments, sans erreur.
import time
from playwright.sync_api import sync_playwright
ok = True; err = []
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 844, 'height': 390}); pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.on('console', lambda m: err.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto('http://localhost:8766/index.html'); pg.evaluate("choisir('barde')"); E = pg.evaluate
    for i in range(300):
        if E('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
        time.sleep(0.5)
    E('window.__pilote = true; __essai.sonInit()')
    for i in range(500):
        if E('__essai.SONS.aCharger > 0 && __essai.SONS.charges >= __essai.SONS.aCharger'): break
        time.sleep(0.5)
    c = E('[__essai.SONS.charges, __essai.SONS.aCharger]'); regle('tous les sons chargés', c[0] == c[1] and c[0] > 150, c)
    fin = lambda: time.sleep(4.2)
    E("__essai.sonVoix('genoux')"); d = E('__essai.SONS.dit'); regle('le coup de poing (phrases retirées) : un grognement à la place', d.startswith('voix-effort'), d)
    r = E("__essai.sonReaction('rire')"); regle('pendant qu\'il parle, une réaction ne passe pas', r is False)
    fin(); r = E("__essai.sonReaction('rire')"); d = E('__essai.SONS.dit'); regle('après, il rit', r is True and d.startswith('voix-rire') and not d.startswith('voix-rireFort'), d)
    time.sleep(0.3); E("__essai.sonVoix('ciel')"); d = E('__essai.SONS.dit'); regle('une attaque annoncée coupe le rire (fondu) et passe', d == 'voix-ciel1', d)
    fin(); r = E("__essai.sonReaction('aie')"); r2 = E("__essai.sonReaction('enerve')"); regle('deux réactions de suite : la deuxième attend', r is True and r2 is False, (r, r2))
    r3 = E("__essai.sonReaction('enerve', { fort: true })"); d = E('__essai.SONS.dit'); regle('un grand moment (fort) passe quand même', r3 is True and d.startswith('voix-enerve'), d)
    # (8 déc., 0 h 38 : « je vous tiens » en boucle) : une attaque qui revient trop tôt n'a pas de phrase — un cri qui va avec, ou rien
    def dit(g):
        fin(); avant = E('__essai.SONS.dits || 0'); E("__essai.sonVoix('%s')" % g); return E('__essai.SONS.dit') if E('__essai.SONS.dits || 0') > avant else None
    G = [dit('geste') for k in range(7)]
    print('      sa main, 7 fois de suite (toutes les 4 s) :', G, flush=True)
    regle('« Je vous tiens ! » une seule fois en 30 s', G.count('voix-geste3') == 1, G.count('voix-geste3'))
    regle('les autres fois : un cri (effort, rire) ou rien', all(d is None or d.rstrip('0123456789') in ('voix-effort', 'voix-rire') for d in G if d != 'voix-geste3') and G.count(None) >= 1, G)
    C = [dit('contre') for k in range(5)]
    regle('« contre » : une phrase au plus, et des « aïe »', C.count('voix-contre1') <= 1 and any(d and d.startswith('voix-aie') for d in C), C)
    T = [dit('tapis') for k in range(5)]
    regle('« au tapis » se mélange aux grands rires', all(d is None or d.rstrip('0123456789') in ('voix-tapis', 'voix-rireFort') for d in T) and any(d and d.startswith('voix-rireFort') for d in T), T)
    # un vrai combat : le héros se fait taper, les sorts partent, les orbes tombent
    E("__essai.avancer(0.2); __essai.P2.reg.pisteur = 3; document.querySelector('#bCombat').click(); __essai.avancer(0.1)")
    for k in range(240):
        E("__essai.avancer(0.5); if (__essai.h.vie < 40) __essai.h.vie = 100")
    j = E("Object.fromEntries(Object.entries(__essai.SONS.joues).filter(([k]) => k.startsWith('cri-') || k.startsWith('voix-')))")
    print('      appels pendant 120 s de combat :', j, flush=True)
    regle('dans le combat, il rit quand le héros prend un gros coup', j.get('cri-rire', 0) > 0, j.get('cri-rire', 0))
    regle('il grogne en lançant ses orbes', j.get('cri-effort', 0) > 0 or j.get('voix-genoux', 0) > 0, (j.get('cri-effort', 0), j.get('voix-genoux', 0)))
    regle('aucune erreur', not err, err[:4])
    b.close()
print('TOUT BON' if ok else 'PROBLÈME')
