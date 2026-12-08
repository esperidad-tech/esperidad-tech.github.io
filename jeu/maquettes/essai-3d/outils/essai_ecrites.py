# essai_ecrites.py [dossier du site] : la phase 2 toujours la même (8 décembre, 13 h ; Bible § 18.43 ; partition.js v2).
# Chez ceux de devant, chaque attaque écrite dans la partition part à son heure (à moins de PART.R.rattrape près), dans chaque tiers ;
# rien n'est plus tiré au hasard ; deux parties de suite donnent exactement les mêmes attaques, aux mêmes heures, avec les mêmes détails.
# Le héros est hors d'atteinte (h.protege), le combat suit le jeu (window.__pilote : l'heure commune avance avec __essai.avancer).
# Comme un joueur, il s'occupe des orbes et des réparateurs (toutes les 8 s, il les ôte) : sinon ils s'entassent (deux orbes au plus,
# réparateurs : REP.MAX) et les suivants passent, comme dans le jeu quand on les laisse.
# Usage : python3 outils/essai_ecrites.py [site] [tiers, ex. 23]
# Le serveur est dans ce script (pas besoin d'en lancer un) ; le navigateur est le Chromium de Playwright, sans réglage particulier.
import functools, http.server, json, os, sys, threading, time
from playwright.sync_api import sync_playwright

SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SITE)
class Silencieux(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
H = functools.partial(Silencieux, directory=SITE)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/index.html' % srv.server_address[1]

ok = True
def regle(nom, vrai, detail=''):
    global ok
    ok = ok and bool(vrai); print(('   OK  ' if vrai else '  ***  ') + nom + (' — ' + str(detail) if detail != '' else ''), flush=True)

def partie(b, tiers, duree):
    """Un tiers joué duree secondes ; rend (les attaques lancées, la partition du tiers, les erreurs)."""
    err = []
    pg = b.new_page(viewport={'width': 844, 'height': 390})
    pg.on('pageerror', lambda e: err.append(str(e)[:300]))
    pg.goto(URL); pg.evaluate("choisir('barde')")
    for i in range(400):
        if pg.evaluate('!!(window.__essai&&window.__essai.pret&&window.__essai.vague.pret&&window.__essai.armure.coup&&window.__essai.CP.zones&&window.__essai.pretAChaud())'): break
        time.sleep(0.5)
    E = pg.evaluate
    E("window.__pilote = true; __essai.avancer(0.2)")
    if tiers == 1: E("document.querySelector('#bCombat').click(); __essai.avancer(0.1)")
    else: E("window.__intent = { tiers: %d, vie: 100000 }; __essai.avancer(0.1)" % tiers)
    E("__essai.h.protege = 9999; __essai.armure.vie = __essai.armure.vieMax = 100000")   # (pas de bulle : on regarde seulement les attaques)
    n = int(duree / 0.5)
    for k in range(n):
        E("__essai.h.protege = 9999; __essai.avancer(0.5)")
        if k % 16 == 15: E("for (const o of __essai.OR.liste.slice()) __essai.oterOrbe(o); for (const r of __essai.REP.actifs) __essai.casserReparateur(r)")
    J = E("__essai.P2.journal")
    part = E("__essai.PART.partition(%d)" % tiers)
    etat = E("({ tiers: __essai.P2.tiers, hor: __essai.P2.hor })")
    pg.close()
    return J, part, etat, err

with sync_playwright() as p:
    b = p.chromium.launch()
    QUELS = [int(c) for c in sys.argv[2]] if len(sys.argv) > 2 else [1, 2, 3]
    for tiers, duree in ((1, 75), (2, 75), (3, 75)):
        if tiers not in QUELS: continue
        print('== tiers %d (%d s)' % (tiers, duree), flush=True)
        t0 = time.time()
        J, part, etat, err = partie(b, tiers, duree)
        regle('le tiers %d est bien joué' % tiers, etat['tiers'] == tiers, etat)
        lancees = [j for j in J if j['quoi'] == 'attaque' and 'ecrite' in j]
        passees = [j for j in J if j['quoi'] == 'passee']
        attendues = [a for a in part['attaques'] if a['t'] < duree - 4]
        print('      %d attaques écrites avant %d s ; lancées %d ; passées %d (%.0f s de calcul)' % (len(attendues), duree - 4, len(lancees), len(passees), time.time() - t0), flush=True)
        print('      ', ' '.join('%s@%s(+%s)' % (j['q'], j['hor'], j['retard']) for j in lancees[:14]), flush=True)
        if passees: print('       passées :', ' '.join('%s#%s' % (j['q'], j['ecrite']) for j in passees), flush=True)
        regle('chaque attaque écrite part (ou passe) à son heure, à moins de %s s' % 3, all(0 <= j['retard'] <= 3.01 for j in lancees), max([j['retard'] for j in lancees] or [0]))
        regle('elles partent presque toutes (au plus une sur dix passe)', len(lancees) >= 0.9 * len(attendues) and len(lancees) + len(passees) >= len(attendues), (len(lancees), len(passees), len(attendues)))
        regle('dans l\'ordre de la partition, avec ses détails', all(part['attaques'][j['ecrite']]['q'] == j['q'] for j in lancees))
        # (le rayon et la coque se notent aussi eux-mêmes ; la danse, les cristaux et la vague viennent de la partition, comme avant)
        hasard = [j for j in J if j['quoi'] == 'attaque' and 'ecrite' not in j and j['q'] not in ('cristaux', 'vague', 'danse', 'rayon', 'coque')]
        regle('plus rien n\'est tiré au hasard (pas d\'attaque hors de la partition)', not hasard, [j['q'] for j in hasard][:6])
        for q in ('rayon', 'coque'):
            n1 = len([j for j in J if j['quoi'] == 'attaque' and j['q'] == q and 'ecrite' not in j]); n2 = len([j for j in lancees if j['q'] == q])
            regle('autant de %s que la partition en a lancé' % q, n1 == n2, (n1, n2))
        regle('aucune erreur dans la page', not err, err[:3])
        if tiers == 1:
            J2, part2, etat2, err2 = partie(b, tiers, duree)
            l2 = [(j['q'], j['ecrite']) for j in J2 if j['quoi'] == 'attaque' and 'ecrite' in j]
            regle('une deuxième partie : exactement les mêmes attaques, dans le même ordre', l2 == [(j['q'], j['ecrite']) for j in lancees], (len(l2), len(lancees)))
            c1 = [j['hor'] for j in J if j['quoi'] == 'attaque' and j['q'] == 'cristaux']; c2 = [j['hor'] for j in J2 if j['quoi'] == 'attaque' and j['q'] == 'cristaux']
            regle('… et les cristaux aux mêmes heures', len(c1) >= 2 and all(abs(a - b) < 0.6 for a, b in zip(c1, c2)), (c1, c2))
    b.close()
srv.shutdown()
print('TOUT EST BON' if ok else 'IL Y A DES SOUCIS', flush=True)
sys.exit(0 if ok else 1)
