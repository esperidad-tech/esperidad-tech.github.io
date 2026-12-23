"""L'herboristerie d'Iris : des postes de travail, chacun son métier."""
from salles import *
import objets as O, objets2 as M2, deco as D
def claies(I, l=1.1, p=.5, h=1.9, n=6):
    """des plateaux d'osier où sèchent les fleurs"""
    c = I.r.choice(('miel', 'clair', 'gris')); [I.poutre((a*(l/2-.02), b_*(p/2-.02), .001), (a*(l/2-.02), b_*(p/2-.02), h), .045, .045, B, .01, ton=nu(I, c)) for a in (-1, 1) for b_ in (-1, 1)]
    for i in range(n):
        z = .16+i*(h-.24)/(n-1); [I.bloc((a*(l/2-.02), 0, z-.02), (.03, p-.05, .03), B, .008, ton=nu(I, c)) for a in (-1, 1)]; I.bloc((0, 0, z+.006), (l-.08, p-.03, .012), OS, .002, ton=nu(I, 'miel')); [I.bloc((0, b_*(p/2-.02), z+.022), (l-.08, .02, .045), B, .006, ton=nu(I, c)) for b_ in (-1, 1)]; q = ('lavande', 'souci', 'camo', 'rouge_', 'feuille', 'lavande', 'jaune')[(i+I.r.randint(0, 2)) % 7]
        for k in range(105):          # un vrai tas de fleurs sur chaque claie, qui déborde un peu
            x, y = u(I, l*.44), u(I, p*.42); hh = z+.018+.05*max(0, 1-(x/(l*.46))**2)*max(0, 1-(y/(p*.44))**2)*I.r.random()
            if q == 'feuille': O.feuille(I, (x, y, hh+.01), (u(I, 1), u(I, 1), .4), .08, .042, I.r.choice(('feuille', 'sauge')))
            elif q == 'lavande': I.tube([(x-.07, y, hh+.005), (x+.05, y+u(I, .03), hh+.012)], [.0025, .011], MA, nu(I, 'lavande', .7, 1.2), 6)
            else: O.fleur(I, (x, y, hh+.012), .036, q, 7, (u(I, .6), u(I, .6)-.3, 1))
        for k in range(int(l/.075)):        # et des brins couchés dont les têtes dépassent devant
            x = -l*.43+k*.075+u(I, .015); y = -p/2-.02; c_ = q if q != 'feuille' else 'sauge'; I.tube([(x, y+.22, z+.03), (x+u(I, .02), y+.05, z+.055), (x+u(I, .03), y-.045, z+.045)], .003, MA, nu(I, 'feuillef'), 4, 1); O.fleur(I, (x+u(I, .02), y-.055, z+.045), .032, c_, 7, (0, -1, .35)); [O.feuille(I, (x, y+.03, z+.05), (s, -.7, .2), .055, .024, 'sauge') for s in (-1, 1)]
        if i in (n-1, n//2): [pose(I, O.bouquet_pendu, x, -p/2+.05, z-.03, ('lavande', 'souci', 'sauge', 'thym', 'olivier', 'baies')[(j+i) % 6], .17) for j, x in enumerate([-l*.36+l*.72*j/4 for j in range(5)])] if (h-.24)/(n-1) > .2 else None
def hotte(I, l=1.9, p=1.05, z0=1.95, H=2.95):
    """la hotte au-dessus du fourneau : un manteau de bois et un plâtre qui monte au plafond"""
    I.bloc((0, -p/2, z0), (l, p, .16), B, .03, ton=nu(I, 'brun')); V = [(sx*a/2, y, z) for a, b_, z in ((l-.1, p-.05, z0+.06), (.95, .5, H)) for sx, y in ((-1, -b_), (1, -b_), (1, -.02), (-1, -.02))]; I.ajoute(V, [[i, (i+1) % 4, 4+(i+1) % 4, 4+i] for i in range(4)], EN, nu(I, 'platre', .9, 1)); [I.poutre((s*(l/2-.08), -.05, z0-.5), (s*(l/2-.08), -p*.7, z0-.08), .1, .1, B, .02, ton=nu(I, 'brun')) for s in (-1, 1)]
def tas_herbes(I, c='sauge', r=.16, n=60, fl=None):
    """des tiges fraîches en tas, toutes dans le même sens"""
    for i in range(n):
        x, y = u(I, r), u(I, r*.5); z = .006+.05*(1-abs(x)/r)*(1-abs(y)/(r*.5))*I.r.random(); a = u(I, .35); I.tube([(x-.09, y, z), (x+.06, y+.05*a, z+.01)], .002, MA, nu(I, 'feuillef'), 4); [O.feuille(I, (x-.05+.035*k, y+.02*a*k, z+.006), (.8, (-1)**k*.8, .25), .045, .018, c) for k in range(4)]; O.fleur(I, (x+.07, y+.05*a, z+.012), .018, fl, 6, (1, 0, .6)) if fl and i % 2 else None
def contremarches(I, xs, ty, cols):
    """peint le devant de chaque marche d'une couleur"""
    pris = set(); [pris.update(range(o[3], o[4])) for o in I.objs]
    for i, f in enumerate(I.f):
        if i in pris: continue
        q = [I.v[k] for k in f[0]]; dx = max(p.x for p in q)-min(p.x for p in q); dz = max(p.z for p in q)-min(p.z for p in q); y0, y1 = min(p.y for p in q), max(p.y for p in q)
        if dx < .06 and .1 < dz < .19 and y0 > ty-.52 and y1 < ty+.52 and y1-y0 > .8 and q[0].x > xs-.1: k = round((q[0].x-xs)/(3.65/16)); I.f[i] = (f[0], f[1], nu(I, cols[k % len(cols)]), *f[3:])
def salle(b, I):
    A, U = pieces_de(b, I, 'herboristerie'); S = Salle(I, b, A); r = I.r; w, d, H = S.w, S.d, S.H; X, Y = w/2, d/2; V = 'vertfonce'
    A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(1.05, 2.3, -Y, -Y+1.35), rect(-1.4, -.45, 2.9, Y)]; A.cibles = [(1.7, -Y+.9), (-1.1, 3.3), (-X+1.6, .1), (1.7, 1.9), (-.3, -.3), (-2.8, -.5)]
    with I.obj('#sol'): dalles(I, w, d, '#a08d76')
    murs(S, '#c9cfa4', 1, True, (), {'v':'#c2714f', 'g':'#ecd6a6'}, '#a8563c', .92); poteaux(S, [('a', -.22), ('v', -1.5), ('d', -.65)]); plafond(S, [(.45, -X, X), (-1.75, -X, X)], solives=('#8d9c6b', '#cf9f58', '#8d9c6b', '#9585b0', '#cf9f58', '#6f92a0', '#8d9c6b', '#b8674a', '#9585b0'), lambris='#d5dcc0')
    plinthes(S, 'vertfonce', .17)
    # ---- 0. LA DÉCO : elle fabrique des pigments, alors elle a tout peint
    pin = D.Pinceau(I); ps = D.Pinceau(I, ('#solives',)); esc = D.Pinceau(I, None)
    for nom in 'avgd': D.frise(S, pin, nom, .935, D.jardin, .5, .16); D.frise(S, pin, nom, .915, D.filet, 0, .035, 'camo', partout=True); D.frise(S, pin, nom, .865, D.filet, 0, .014, 'souci', partout=True); D.frise(S, pin, nom, .45, lambda I, L: sum((D.tr(D.fleur(.055, 'camo', 'souci', 6) if k % 2 else D.losange(.06, .14, 'souci'), (k+.5)*.26, 0) for k in range(int(L/.26))), []), partout=True); D.frise(S, pin, nom, H-.4, D.rinceau, .2, ('camo', 'souci', 'embleu') if nom == 'v' else ('rouge_', 'souci', 'lavande'), partout=True)
    D.peint(S, pin, 'v', -.86, 1.06, D.grand_bouquet(1.35, .95, ('creme', 'embleu'), ('camo', 'jaune', 'lavande', 'camo', 'souci'))); D.peint(S, pin, 'g', -.0+3.0, 1.1, D.soleil(.3)) if False else None
    for y in (.45, -1.75): D.poutre_peinte(S, ps, y, -X+.1, X-.1, H-.41, D.rinceau, .19, ('camo', 'rouge_', 'jaune'), 'sauge', pas=.42)
    # l'escalier : une plante peinte qui monte le long du limon, des contremarches de couleur
    xs = X-4.6; pr = 3.65/16; an = math.atan2(H-.1, 3.77); L_ = math.hypot(3.77, H-.1); esc(T((xs-.12, d/2-1.02-.035, -.02)) @ R(-an, 4, 'Y'), D.rinceau(I, L_, .19, ('camo', 'souci', 'lavande'), 'sauge', .4), portee=.09); contremarches(I, xs, d/2-.52, ('#c2714f', '#cf9f58', '#8d9c6b', '#6f92a0', '#9585b0', '#ecd6a6'))
    # ---- 1. LA BOUTIQUE : le comptoir, la balance, et un seul grand meuble à tiroirs avec ses pots de faïence
    gx, gl = 2.86, 2.42; S.sol(O.tiroirs, gx, 2.84, 0, gl, .44, 1.1, gl, 1.06, .42, 8, 4, 'rouge', 'laiton', (5, 2), dy=-.21, nom='grand meuble a tiroirs')
    with I.dans(T((gx, 2.84, 0))), I.obj('etiquettes'): [M2.lettre(I, -gl/2+.025+(i+.5)*(gl-.05)/8, -.438-(.17 if (i, j) == (5, 2) else 0), .045+(j+.5)*(.99/4)+.055, .1, .04) for i in range(8) for j in range(4)]
    with I.dans(T((gx, 2.84, 1.1))):
        with I.obj('vaisselier des pots'): niv, ca = O.rayonnage(I, gl-.06, 1.56, .27, (.02, .4, .78, 1.15), V, 'sombre', 2, True)
        rangs_ = ((M2.albarelle, .145, lambda k: (.064, .235)), (M2.albarelle, .125, lambda k: (.055, .2)), (M2.chevrette, .27, lambda k: (.075, .22)), (O.bocal, .165, lambda k: (.07, .205, *(('feuilles', 'sauge'), ('petales', 'souci'), ('grains', 'lavande'), ('baies', 'baie'), ('racines', 'racine'), ('petales', 'camo'))[k % 6], .9, .5)))
        for (z, hh), (f, pas, arg) in zip(niv, rangs_):
            k = 0
            for x0, x1 in ca:
                n = int((x1-x0)/pas)
                for i in range(n):
                    with I.dans(T((x0+(i+.5)*(x1-x0)/n, -.145, z)) @ R(u(I, .1), 4, 'Z')), I.obj(f.__name__): f(I, *arg(k))
                    k += 1; A.compte += 1
    h = .97; cx, cy = 2.05, .95; S.sol(O.comptoir, cx, cy, 0, 3.3, .78, 1, 3.2, .68, h, 'vert', 'chene', nom='comptoir')
    for f, x, y, a, *k in ((O.balance, 1.55, .08, 4, .54, .52), (O.boite_poids, 1.02, -.17, 14), (O.flacon, .78, .1, 0, .048, .24, 'bouteille'), (O.flacon, .9, .18, 0, .036, .16, 'ambre'), (O.cornet, 2.28, -.16, 12), (O.cuillere, 2.0, -.2, 60, .2, C['clair'], B, 1.4), (O.paquet, 2.32, .16, 8, .2, .14, .09), (O.bobine, 2.62, .05, 0), (O.paquet, 2.92, .14, -20, .16, .12, .11), (O.sachet, 3.22, .12, 0, .05, .12), (O.sachet, 3.32, .0, 0, .045, .11), (O.livre_ouvert, 2.92, -.16, -6, .36, .25, 'papier', O.lignes)): S(f, x, cy+y, h+.004, a, *k)
    S(O.pot, .62, cy-.12, h+.004, 0, .1, .28, 'gres', 'embleu', False); S(O.bouquet, .62, cy-.12, h+.26, 0, 'lavande', .36, 20, .15)
    with I.dans(T((3.4, cy-.36, h+.001))), I.obj('torchon'): O.torchon(I, .3, .5, .3, 'creme', 'lavande')
    with I.obj('ficelle'): O.corde(I, [(2.62, cy+.02, h+.006), (2.5, cy-.12, h+.006), (2.42, cy-.05, h+.006), (2.34, cy-.02, h+.006)], .0028)
    # sous le comptoir, côté Iris, et au pied devant : les sacs ouverts et leurs pelles
    for x, c in ((.62, 'lavande'), (1.05, 'souci'), (1.48, 'feuillef')): S.sol(sac, x, cy-.66, 0, .4, .4, .42, .19, .4, c, nom='sac')
    # ---- 2. LE MUR DES OUTILS et la table des onguents, à droite
    t2 = (X-.31, -.6, 90); ht = S.sol(O.table_u, *t2, 1.95, .56, .82, 1.9, .54, .84, nom='table des onguents')
    for f, y, a, *k in ((M2.marbre_onguent, -1.25, 90), (M2.pilulier, -.83, 85), (M2.bassine, -.38, 90, .15, 'souci'), (M2.moulin, .02, 90), (O.bougie, .27, 0, .13, .02)): S(f, X-.32, y, ht+.004, a, *k)
    for f, y, *k in ((O.panier, -1.2, .19, .2, False), (O.panier, -.25, .2, .17, False, 'racine'), ): S(f, X-.32, y, .24 if False else .003, 0, *k)
    for y, z, q in ((-1.28, 2.0, .2), (-.86, 1.98, .165), (-.52, 1.96, .13)): mural(S, 'd', y, z, M2.tamis, q, .08, True)
    mural(S, 'd', .05, 1.82, O.louches, 5, .6)
    for y, q in ((-1.3, .075), (-1.08, .06), (-.88, .05)): mural(S, 'd', y, 1.45, M2.entonnoir, q, 'cuivre' if q > .06 else 'laiton', True, y=-.075)
    console(S, 'd', -1.55, .5, 2.42, .3, 'clair'); etal(S, 'd', -1.5, .45, 2.42, [(M2.dame_jeanne, .1, .21, 'bouteille'), (O.pot, .09, .2, 'gres', 'embleu'), (M2.dame_jeanne, .1, .2, 'ambre'), (O.panier, .13, .13, False), (O.pot, .085, .19, 'embrun', None), (M2.matras, .06, .2, 'emvert')])
    # les réserves, derrière le comptoir : dames-jeannes au sol, sirops au-dessus
    for y, c, q in ((.98, 'bouteille', .185), (1.42, 'embrun', .2), (1.86, 'ambre', .19)): S.sol(M2.dame_jeanne, X-.26, y, 0, 2.15*q, 2.15*q, .5, q, .5, c, nom='dame-jeanne')
    console(S, 'd', .8, 2.35, 1.15, .3, 'chene'); etal(S, 'd', .85, 2.3, 1.15, [(M2.chevrette, .085, .25), (M2.chevrette, .08, .22), (O.flacon, .05, .28, 'bouteille'), (O.flacon, .045, .25, 'rouge_'), (O.flacon, .05, .27, 'ambre'), (M2.cornue, .075)]); console(S, 'd', .8, 2.35, 1.72, .28, 'chene'); etal(S, 'd', .85, 2.3, 1.72, [(M2.matras, .07, .26, 'souci'), (M2.matras, .06, .22, 'embleu'), (M2.matras, .075, .28, 'emvert'), (M2.sabliers,), (O.mortier, .08), (O.mortier, .06)])
    console(S, 'd', .8, 2.35, 2.35, .28, 'chene'); etal(S, 'd', .85, 2.3, 2.35, [(O.panier, .14, .14, False), (O.panier, .12, .16, False, 'racine'), (boite, .3, .2, .16, 'rouge'), (O.panier, .13, .13, False)])
    # ---- 3. LE COIN DE LA CUEILLETTE, près de la porte
    S.sol(O.cote, X-.36, -Y+.4, 215, .42, .42, .8, nom='hotte'); S.sol(O.banc_u, X-.27, -2.32, 90, 1.0, .34, .46, .95, .42, nom='banc'); S(O.sabots, X-.3, -2.15, .003, -70); S(M2.arrosoir, X-.28, -2.55, .45, 120); S(O.panier, X-.27, -2.1, .45, 30, .15, .12, True, 'miel')
    with I.dans(T((X-.27, -2.1, .53))), I.obj('fleurs'): [O.fleur(I, (math.cos(i*2.4)*.12*math.sqrt(i/30), math.sin(i*2.4)*.12*math.sqrt(i/30), .05*(1-i/30)), .026, ('souci', 'camo', 'lavande')[i % 3], 7, (u(I, .5), u(I, .5), 1)) for i in range(30)]
    with I.dans(mur_de(S, 'a')['M'] @ T((-.62, -.1, 2.12)) @ R(math.radians(80), 4, 'X') @ T((0, -.1, 0))), I.obj('chapeau de paille'): M2.chapeau_paille(I)
    console(S, 'a', 2.55, 3.95, 2.35, .28, 'miel'); etal(S, 'a', 2.6, 3.9, 2.35, [(D.bocal_vide, .06, .2), (D.bocal_vide, .055, .18, False, 'rouge_'), (D.bocal_vide, .062, .17, True), (D.bocal_vide, .05, .21), (D.bocal_vide, .06, .19, False, 'lavande'), (D.bocal_vide, .058, .16, True), (D.bocal_vide, .055, .2), (D.bocal_vide, .06, .18, False, 'souci')]); mural(S, 'a', .62, 1.5, M2.ardoise, .4, .56)
    # ---- 3 bis. LE POSTE DES COULEURS : elle broie ses pigments et teint la laine
    hk = S.sol(O.table_u, 2.95, -Y+.34, 0, 1.2, .58, .82, 1.15, .56, .82, nom='table des couleurs'); [S(D.pigment, 2.52+.17*(i % 4), -Y+.24+.19*(i//4), hk+.004, 0, c, .068) for i, c in enumerate(('rouge_', 'souci', 'jaune', 'emvert', 'embleu', 'lavande', 'brun', 'camo'))]
    S(D.pinceaux, 3.4, -Y+.2, hk+.004, 0); S(O.mortier, 3.3, -Y+.45, hk+.004, 0, .075); S.sol(D.caisse_bocaux, 3.1, -2.96, 0, .68, .42, .22, 5, 3, nom='bocaux vides'); mural(S, 'a', 2.98, 1.98, D.echeveaux, 1.15, 7)
    S.sol(D.lessive, 2.15+.62, -Y+.95, 0, .5, .5, .24, nom='baquet') if False else None; mural(S, 'd', -3.3, 1.75, D.mur_menage, .74); S.sol(D.balais, -X+.46, -Y+.46, 0, .4, .4, 1.5, .165, .34, nom='seau a balais')
    # ---- 4. LES SEMIS, à la fenêtre près de la porte
    hs = S.sol(O.table_u, -.62, -Y+.34, 0, 1.5, .6, .85, 1.45, .56, .86, nom='table des semis')
    for f, x, a, *k in ((M2.semis, -1.0, 2, .48, .3), (M2.semis, -.42, -3, .5, .28), (O.pot_plante, -.02, 0, .085, .13, 'terre', 'sauge')): S(f, x, -Y+.33, hs+.004, a, *k)
    for f, x, *k in ((M2.pots_empiles, -.75, 6, .075), (M2.pots_empiles, -.5, 5, .065)): S(f, x, -Y+.33, .003, 0, *k)
    console(S, 'a', -1.2, .02, 2.36, .26, 'clair'); etal(S, 'a', -1.15, -.03, 2.36, [(O.pot_plante, .08, .12, 'terre', 'feuille'), (M2.pots_empiles, 4, .065), (O.pot_plante, .07, .11, 'embrun', 'sauge', 'lavande'), (M2.arrosoir,), (O.pot_plante, .075, .11, 'terre', 'feuillef')])
    S.sol(O.tabouret_u, -.62, -Y+.95, 10, .36, .36, .5, .17, .48, nom='tabouret')
    # ---- 5. L'HERBIER : le bureau, les plantes séchées sous cadre
    hb = S.sol(O.table_u, -2.72, -Y+.36, 0, 1.4, .64, .78, 1.35, .6, .77, nom='bureau de l herbier')
    for f, x, y, a, *k in ((O.livre_ouvert, -2.75, .3, -3, .5, .34, 'papier', M2.herbier), (M2.presse_plantes, -3.2, .32, 8), (O.encrier, -2.38, .42, 0), (O.plume, -2.3, .3, 60), (O.bougie, -2.18, .45, 0, .12, .02), (O.lunettes, -2.42, .22, 20)): S(f, x, -Y+y, hb+.005, a, *k)
    S.sol(O.chaise_u, -2.7, -Y+.98, 180, .44, .46, .95, nom='chaise'); S(O.pile_livres, -3.1, -Y+.35, .003, 20, 4)
    for x, z, l, hh in ((-1.785, 1.95, .22, .34), (-1.785, 1.5, .2, .3), (-1.5, 1.74, .2, .32), (-1.5, 2.18, .19, .26), (-1.785, 2.32, .2, .22), (-1.5, 1.32, .19, .28)): mural(S, 'a', x, z, M2.cadre_plante, l, hh, rz=u(I, .03))
    console(S, 'a', -3.35, -2.15, 2.36, .24, 'chene'); I.r.random()
    with I.dans(mur_de(S, 'a')['M'] @ T((2.75, -.15, 2.364))), I.obj('livres'): O.rang_livres(I, 1.1, .3, .19)
    for y, z, l, hh in ((-3.62, 2.1, .3, .42), (-3.62, 1.58, .3, .4)): mural(S, 'g', y, z, M2.cadre_plante, l, hh, rz=u(I, .03))
    # ---- 6. LES HUILES AU SOLEIL devant la fenêtre de gauche, et la presse à vis dessous
    for z, L in ((1.12, 4), (1.62, 4)):
        console(S, 'g', -3.12, -2.14, z, .24, 'miel', 2); etal(S, 'g', -3.1, -2.16, z, [(M2.maceration, .085, .25+.03*(i % 2), ('rouge_', 'souci', 'jaune', 'ambre')[(i+int(z)) % 4], ('jaune', 'souci', 'camo', 'lavande')[i % 4]) for i in range(L)], y=-.15)
    S.sol(M2.presse, -X+.42, -2.02, 90, .95, .66, 1.6, 1.28, .78, dy=-.05, nom='presse a vis') if False else S.sol(M2.presse, -X+.36, -2.62, 90, .9, .68, 1.05, .98, .78, dy=-.06, nom='presse a vis')
    # ---- 7. LA DISTILLATION : le fourneau de briques, l'alambic, le serpentin dans son tonneau d'eau
    S.sol(M2.athanor, -X+.03, .22, 90, 1.75, 1.0, .9, dy=-.5, nom='fourneau'); S(hotte, -X+.03, .22, 0, 90, 1.95, 1.05, 1.98, H-.02, nom='#hotte'); S.lum += [((-X+1.35, .1, .5), 13, (1, .55, .22)), ((-X+.6, .22, 1.75), 9, (1, .66, .36))]
    S(M2.alambic_grand, -X+.52, -.22, .885, 0, .98); S(M2.bassine, -X+.5, .68, .885, 20, .2, 'lavande'); bx, by = -X+.46, -1.22; S.sol(M2.serpentin, bx, by, 90, .74, .74, .95, .35, .86, nom='serpentin')
    with I.obj('col de cygne'): z = .885+.72; I.tube([(-X+.52, -.36, z), (-X+.52, -.62, z+.06), (-X+.5, -.88, z-.12), (bx, by+.22, 1.02), (bx+.02, by+.16, .92)], [.065, .05, .038, .026, .022], ME, C['cuivre'], 14, 4)
    S.sol(O.tabouret_u, bx+.62, by, 0, .3, .3, .3, .14, .22, nom='tabouret bas'); S(M2.matras, bx+.6, by, .245, 0, .075, .26, 'emvert')
    console(S, 'g', 1.2, 2.05, 1.42, .28, 'sombre'); etal(S, 'g', 1.22, 2.03, 1.42, [(M2.cornue, .07, 'ambre'), (M2.matras, .07, .27, 'rouge_'), (M2.matras, .06, .22, 'emvert')]); S.sol(O.panier, -X+.34, 1.4, 0, .44, .44, .3, .2, .24, False, 'racine', nom='panier a bois')
    with I.dans(T((-X+.34, 1.4, .1))), I.obj('petit bois'): [I.poutre((u(I, .1), u(I, .1), 0), (u(I, .18), u(I, .18), I.r.uniform(.3, .42)), .028, .022, B, .005, ton=nu(I, 'miel')) for _ in range(12)]
    for x, q in ((1.35, 'olivier'), (1.62, 'lavande'), (1.9, 'thym')): mural(S, 'g', x, 2.3, O.bouquet_pendu, q, .4, y=-.14)
    # ---- 8. LE SÉCHOIR : les claies jusqu'au plafond, le cadre qui descend, la table où l'on effeuille
    S.sol(claies, -X+.33, 2.72, 90, 1.15, .54, 2.6, 1.13, .52, 2.62, 9, nom='claies'); S.sol(claies, -3.05, Y-.33, 0, 1.1, .54, 2.0, 1.08, .52, 1.95, 7, nom='claies'); S.sol(M2.echelle, -1.85, Y-.16, 0, .5, .3, 2.4, 2.5, nom='echelle')
    with I.dans(T((-2.3, 2.02, H-.62))), I.obj('sechoir pendu'): M2.herse_seche(I, 1.75, .95, 4); [I.tube([(sx*.3, sy*.05, .3), (sx*.3, sy*.05, .42)], .006, TI, C['lin_'], 6) for sx in (-1, 1) for sy in (-1, 1)]
    hf = S.sol(O.table_u, -2.25, 1.95, 0, 1.5, .8, .78, 1.45, .78, .78, nom='table a effeuiller')
    for x, y, a, c, f in ((-.42, .1, 10, 'sauge', None), (.05, -.12, -15, 'feuille', 'souci'), (.42, .14, 30, 'feuillef', 'lavande')):
        with I.dans(T((-2.25+x, 1.95+y, hf+.003)) @ R(math.radians(a), 4, 'Z')), I.obj('herbes fraiches'): tas_herbes(I, c, .16, 40, f)
    S(O.bol, -2.25+.55, 1.95-.2, hf+.004, 0, .085, .07, 'gres', 'embleu', 'souci'); S(O.bol, -2.25-.55, 1.95-.2, hf+.004, 0, .08, .06, 'emvert', None, 'sauge'); S.sol(O.tabouret_u, -2.5, 1.32, 0, .36, .36, .46, nom='tabouret'); S.sol(O.panier, -1.28, 2.1, 0, .46, .46, .3, .2, .26, True, 'miel', nom='panier')
    with I.dans(T((-1.28, 2.1, .2))), I.obj('herbes'): O.touffe(I, .18, .16, 36, 'feuille', .07, 'camo')
    # ---- 9. LA TABLE DE PRÉPARATION : hacher, couper, tamiser, piler
    t = (-1.75, -1.3, 3); h4 = S.sol(O.table_u, *t, 1.75, .88, .8, 1.7, .86, .8, nom='table de preparation')
    for f, x, y, a, *k in ((M2.hachoir, -.42, -.14, 6), (M2.coupe_racines, .12, .22, -5), (M2.tamis, .52, -.12, 0, .17, .08), (O.bol, .05, -.2, 0, .075, .06, 'emvert', None, 'sauge'), (O.bol, .24, -.26, 0, .065, .05, 'creme', 'embleu', 'racine'), (M2.moulin, -.6, .22, 15), (O.bougie, -.32, .28, 0, .11, .02), (O.sachet, .68, .26, 0, .05, .12)): v = R(math.radians(3), 4, 'Z') @ Vector((x, y, 0)); S(f, t[0]+v.x, t[1]+v.y, h4+.004, a, *k)
    S.sol(M2.grand_mortier, -.42, -1.42, 20, .66, .66, 1.0, .24, nom='grand mortier'); S.sol(O.tabouret_u, -1.9, -.58, 0, .36, .36, .46, nom='tabouret')
    with I.obj('perche du pilon'): I.tube([(-.42, -1.75, H-.42), (-.4, -1.55, H-.5), (-.36, -1.38, H-.62)], [.028, .022, .014], B, nu(I, 'miel'), 9, 3); I.tube([(-.36, -1.39, H-.62), (-.36, -1.4, 1.66)], .005, TI, C['lin_'], 6)
    # ---- ce qui pend : une seule perche au-dessus du comptoir, l'ail, les paniers, les lanternes
    with I.obj('perche'): I.tube([(.5, .1, H-.36), (2.1, .11, H-.385), (3.9, .1, H-.36)], .017, B, nu(I, 'miel'), 8, 3); [I.tube([(x, .1, H-.36), (x, .1, H-.26)], .004, TI, C['lin_'], 5) for x in (.7, 2.1, 3.7)]
    Q = ('lavande', 'souci', 'sauge', 'baies', 'thym', 'lavande', 'olivier')
    for i in range(12):
        x = .62+i*.285
        if abs(x-1.75) > .2: S(O.bouquet_pendu, x, .1, H-.4, r.uniform(0, 360), Q[(i*3) % 7], r.uniform(.34, .46))
    S(O.lanterne, 1.75, .1, H-.35, 0, .36, .11, .16); S.lum.append(((1.75, .1, H-.8), 30, (1, .72, .4)))
    for x, y in ((-1.5, -1.0), (-1.0, 2.0)): S(O.lanterne, x, y, H-.29, 0, .3, .09, .1); S.lum.append(((x, y, H-.66), 22, (1, .72, .4)))
    for x, y in ((-.95, .75), (-.7, .75), (-1.2, .75)): S(ail, x, y+.02, H-.28, 0, 9)
    for x, y, k in ((-2.9, -1.0, .2), (-2.45, -1.0, .16)): S(O.panier, x, y, H-.62, 40, k, .16, True); 
    
    S(D.tapis_rond, .95, -.75, .004, 0, .92, ('rouge_', 'camo', 'souci', 'sauge', 'camo', 'embleu')); S(D.tapis_tisse, 1.7, -2.75, .004, 0, .8, 1.35, 'fleurs', ('sauge', 'rouge_', 'creme', 'jaune')); S(D.tapis_tisse, -2.35, .35, .004, 8, .75, 1.3, 'losanges', ('rouge_', 'creme', 'embleu', 'souci'))
    pc = D.Pinceau(I, ('comptoir',)); [pc(T((.45+3.2*(i+.5)/5, cy-.4, .2)), D.grand_bouquet(.56, .4, ('creme', 'rouge_'), ('camo', 'souci', 'rouge_', 'jaune', 'lavande'), 'sauge'), .05, .16, fond='vertfonce') for i in range(5)]
    for x0, x1 in ((-X+.1, -1.4), (-1.4, 1.35), (1.35, X-.1)):
        with I.obj('guirlande'): D.guirlande(I, (max(x0, -X+.25), -2.0, H-.5), (min(x1, X-.25), -2.0, H-.5), .14)
    S(D.mobile, .75, -.75, H-.2, 30, .5); S(D.mobile, 2.75, -.9, H-.2, 80, .4)
    with I.obj('rosier de la rampe'): D.grimpante(I, [(xs+.02+pr*k*1.2, d/2-1.07, 1.04+.0+(H/16)*k*1.2) for k in range(5)], ('camo', 'rouge_'), 1.2, (0, -.8, .6)); D.grimpante(I, [(xs+.09*math.cos(k*1.4), d/2-1.02+.09*math.sin(k*1.4), .05+.12*k) for k in range(9)], ('camo', 'rouge_'), 1)
    S.lum.append(((.3, 2.0, 2.2), 14, (1, .78, .5))); S.lum.append(((2.4, 1.9, 2.2), 14, (1, .78, .5))); S.lum.append(((X-.9, -1.2, 2.2), 12, (1, .78, .5))); S.fini(); import chambre_iris; L2 = chambre_iris.chambre(U, b, I); return S.lum+[((x, y, z+U.z), e, c) for (x, y, z), e, c in L2], [A, U]
