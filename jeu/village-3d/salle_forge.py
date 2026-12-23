"""La forge."""
from salles import *
import objets as O, objets2 as M2, deco as D
def foyer_forge(I, l=2.2, p=1.3, h=.84):
    """le foyer de briques et sa hotte de fer ; le dos en y = 0, on travaille du côté -y"""
    lb, hb = .24, .105; n = round(h/hb); hb = h/n; I.bloc((0, -p/2+.02, h/2), (l-.1, p-.1, h-.06), P, .004, ton=nu(I, 'brique', .3, .35)); ar = (.62, .5)        # la niche à charbon sous l'arc
    for k in range(n):
        z = (k+.5)*hb; x = -l/2-(lb/2 if k % 2 else 0)
        while x < l/2-.02:
            a, b_ = max(-l/2, x), min(l/2, x+lb); x += lb; cx = (a+b_)/2
            if b_-a > .04 and not (abs(cx-.25) < ar[0]/2 and z < .16+ar[1]*math.sqrt(max(0, 1-((cx-.25)/(ar[0]/2))**2))*.75): I.bloc((cx, -p+.05, z), (b_-a-.009, .1, hb-.009), P, .014, ton=nu(I, 'brique', .7, 1.15))
        for s_ in (-1, 1):
            y = -p-(lb/2 if k % 2 else 0)+.1
            while y < -.02: a, b_ = max(-p+.1, y), min(0, y+lb); y += lb; I.bloc((s_*(l/2-.05), (a+b_)/2, z), (.1, b_-a-.009, hb-.009), P, .014, ton=nu(I, 'brique', .7, 1.15)) if b_-a > .04 else None
    I.bloc((.25, -p+.13, .3), (ar[0], .06, .6), P, .002, ton=C['charbon']); [I.boule((.25+u(I, .24), -p+.1+u(I, .03), .05+u(I, .03)+.09*(i % 2)), .05, MA, 1, .3, ton=nu(I, 'charbon'), lisse=False) for i in range(16)]
    q = 5; [I.bloc((-l/2+(i+.5)*l/q, -p+.12, h+.05), (l/q-.012, .3, .115), P, .035, ton=nu(I, 'pierre', .7, .95)) for i in range(q)]; [I.bloc((s_*(l/2-.13), -p/2+.12, h+.045), (.3, p-.32, .11), P, .035, ton=nu(I, 'pierre', .7, .95)) for s_ in (-1, 1)]; I.bloc((0, -p/2+.1, h+.01), (l-.5, p-.4, .06), P, .004, ton=C['charbon'])
    for k in range(9):       # le mur du fond, en briques noircies
        for i in range(int(l/lb)+1): a, b_ = max(-l/2, -l/2+(i-.5*(k % 2))*lb), min(l/2, -l/2+(i+1-.5*(k % 2))*lb); I.bloc(((a+b_)/2, -.06, h+.1+(k+.5)*hb), (b_-a-.009, .12, hb-.009), P, .014, ton=nu(I, 'brique', .35, .75)) if b_-a > .04 else None
    with I.dans(T((-.25, -p/2+.12, h+.05))): O.braises(I, 1.1, .72, 120, .2); I.dans
    with I.dans(T((-.3, -p/2+.22, h+.16))): O.feu(I, .62, .5, 8)
    with I.dans(T((.72, -p/2+.05, h+.05))): [I.boule((u(I, .16), u(I, .3), .04+.05*(i % 3)), I.r.uniform(.035, .055), MA, 1, .3, ton=nu(I, 'charbon'), lisse=False) for i in range(34)]
    z0, z1 = 1.82, 3.05; L0, P0, L1, P1 = l*.96, p*.98, .74, .74; V = [(sx*a/2, y, z) for a, b_, z in ((L0, P0, z0-.16), (L0, P0, z0), (L1, P1, z1), (L1, P1, z1+.5)) for sx, y in ((-1, -b_), (1, -b_), (1, -.02), (-1, -.02))]; I.ajoute(V, [[4*j+i, 4*j+(i+1) % 4, 4*j+4+(i+1) % 4, 4*j+4+i] for j in range(3) for i in range(4)], ME, [nu(I, 'fer', .5, .62) for _ in range(12)])
    I.tube([(-L0/2, -.03, z0-.16), (-L0/2, -P0, z0-.16), (L0/2, -P0, z0-.16), (L0/2, -.03, z0-.16)], .028, ME, nu(I, 'fer', .6, .7), 8); [I.boule((x, -P0-.008, z0-.08), .018, ME, 1, ton=nu(I, 'fer')) for x in [(-L0/2+.1)+i*(L0-.2)/7 for i in range(8)]]
    for s_ in (-1, 1): I.poutre((s_*(L0/2-.06), -P0+.08, h+.1), (s_*(L0/2-.06), -P0+.08, z0-.15), .05, .05, ME, .01, ton=nu(I, 'fer', .7, .8))
def bac(I, l=1.1, p=.62, h=.6):
    """l'auge de bois cerclée de fer où l'on trempe le métal rouge"""
    for s_ in (-1, 1):
        for k in range(3): z0, z1 = k*h/3+.002, (k+1)*h/3; I.bloc((0, s_*(p/2-.03), (z0+z1)/2), (l, .055, z1-z0-.004), B, .014, ton=nu(I, 'chene')); I.bloc((s_*(l/2-.03), 0, (z0+z1)/2), (.055, p-.12, z1-z0-.004), B, .014, ton=nu(I, 'chene'))
    I.bloc((0, 0, h*.82), (l-.1, p-.1, .01), LI, .001, ton=(.03, .05, .06)); [I.bloc((x, s_*(p/2+.004), h/2), (.055, .012, h+.01), ME, .003, ton=nu(I, 'fer')) for x in (-l*.36, l*.36) for s_ in (-1, 1)]; [I.boule((x, -p/2-.012, z), .014, ME, 1, ton=nu(I, 'fer')) for x in (-l*.36, l*.36) for z in (h*.2, h*.5, h*.8)]
    [I.tube([(s_*(l/2+.0), -.12, h*.7), (s_*(l/2+.07), -.1, h*.74), (s_*(l/2+.07), .1, h*.74), (s_*(l/2+.0), .12, h*.7)], .013, ME, nu(I, 'fer'), 7, 2) for s_ in (-1, 1)]
def etabli(I, l=4.4, p=.62, h=.86):
    c = I.r.choice(('chene', 'miel', 'brun')); O.plateau(I, l, p, h, .09, c, 'rallonges', 3); n = max(2, round(l/1.5)); [(I.poutre((-l/2+.12+(l-.24)*i/n, y, .001), (-l/2+.12+(l-.24)*i/n, y, h-.09), .1, .1, B, .02, ton=nu(I, c))) for i in range(n+1) for y in (-p/2+.08, p/2-.08)]; O.planche(I, -l/2+.06, l/2-.06, -p/2+.06, p/2-.04, .24, .035, c, 3)
    for i in range(n): x = -l/2+.12+(l-.24)*(i+.5)/n; I.bloc((x, -p/2+.035, h-.2), ((l-.24)/n-.16, .035, .17), B, .012, ton=nu(I, c, .75, .95)) if i % 2 == 0 else None; I.tube([(x-.06, -p/2+.015, h-.19), (x, -p/2-.025, h-.2), (x+.06, -p/2+.015, h-.19)], .007, ME, nu(I, 'fer'), 6, 2) if i % 2 == 0 else None
def etau(I): I.bloc((0, 0, .05), (.12, .16, .1), ME, .016, ton=nu(I, 'fer')); [I.bloc((0, y, .15), (.18, .045, .12), ME, .012, ton=nu(I, 'fer')) for y in (-.05, .03)]; I.rond((0, -.24, .08), (0, .06, .08), .018, .018, 9, ME, ton=nu(I, 'fer', 1, 1.2)); I.rond((-.1, -.23, .08), (.1, -.23, .08), .009, .009, 7, ME, ton=nu(I, 'fer', 1, 1.2))
def poincons(I, l=.42, p=.15):
    I.bloc((0, 0, .045), (l, p, .09), B, .012, ton=nu(I, 'chene')); [I.tour([(.012*k, 0), (.012*k, .06*k), (.016*k, .062*k), (.015*k, .085*k)], 8, ME, (-l/2+.045+i*(l-.09)/9, y, .088), ton=nu(I, 'laiton' if (i+j) % 5 == 0 else 'fer')) for j, y in enumerate((-.035, .035)) for i in range(10) for k in [I.r.uniform(.8, 1.35)]]
def gants(I): [(I.boule((x, 0, .035), (.055, .1, .032), CU, 3, .1, ton=nu(I, 'cuir')), [I.tube([(x-.035+.023*k, .07, .035), (x-.04+.027*k, .15+.012*(k in (1, 2)), .024)], [.017, .012], CU, nu(I, 'cuir'), 8) for k in range(4)], I.tube([(x+q*.045, .0, .035), (x+q*.09, .055, .028)], [.018, .013], CU, nu(I, 'cuir'), 8), I.tour([(.052, 0), (.066, .11), (.058, .11)], 14, CU, (x, -.05, .036), ton=nu(I, 'cuirf'), anneau=True) if False else I.tube([(x, -.07, .04), (x, -.17, .05)], [.05, .068], CU, nu(I, 'cuirf'), 12)) for x, q in ((-.075, 1), (.085, -1))]
def cerceaux(I, n=4): [I.tube([(math.cos(i/26*tau)*(.17-.012*k), -.05-.022*k, -.17+math.sin(i/26*tau)*(.17-.012*k)) for i in range(26)], .009, ME, nu(I, 'fer'), 7, 0, True) for k in range(n)]; I.rond((0, 0, -.02), (0, -.16, .0), .011, .012, 8, B, ton=nu(I, 'clair'))
def roue(I, r_=.52):
    """une roue de charrette, contre le mur"""
    with I.dans(T((0, -.06, r_+.01)) @ R(math.pi/2, 4, 'X')), I.gauchi(.008):
        n = 30; P_ = lambda q: [(math.cos(i/n*tau)*q, math.sin(i/n*tau)*q, 0) for i in range(n)]; I.tube(P_(r_*.92), 1, B, nu(I, 'chene'), sect=[(-.04, -.035), (.04, -.035), (.04, .035), (-.04, .035)], ferme=True, plat=(0, 0, 1)); I.tube(P_(r_*.985), 1, ME, nu(I, 'fer'), sect=[(-.008, -.038), (.008, -.038), (.008, .038), (-.008, .038)], ferme=True, plat=(0, 0, 1)); I.rond((0, 0, -.08), (0, 0, .1), .085, .075, 14, B, ton=nu(I, 'brun')); I.rond((0, 0, .1), (0, 0, .115), .05, .05, 12, ME, ton=nu(I, 'fer'))
        for i in range(10): a = i/10*tau; I.rond((math.cos(a)*.07, math.sin(a)*.07, 0), (math.cos(a)*r_*.89, math.sin(a)*r_*.89, 0), .026, .02, 8, B, ton=nu(I, 'chene'))
def barres(I, n=16, l=.9, h=1.9):
    """le râtelier : les barres de fer, rangées par longueur"""
    [I.bloc((0, -.17, z), (l, .05, .07), B, .014, ton=nu(I, 'chene')) for z in (.55, 1.25)]; [I.bloc((s_*l/2, -.1, .7), (.06, .2, 1.4), B, .014, ton=nu(I, 'chene')) for s_ in (-1, 1)]; I.bloc((0, -.13, .04), (l, .26, .07), B, .016, ton=nu(I, 'chene'))
    for i in range(n): x = -l/2+.07+i*(l-.14)/(n-1); q = I.r.uniform(.008, .015); I.rond((x, -.12, .075), (x+u(I, .02), -.06, h*(.55+.45*i/n)), q, q, 6 if i % 3 else 4, ME, ton=nu(I, 'fer', .8, 1.2))
def meule(I):
    c = 'chene'; [I.poutre((x, y*1.25, .001), (x*.8, y, .72), .075, .075, B, .016, ton=nu(I, c)) for x in (-.42, .42) for y in (-.17, .17)]; [I.bloc((0, y, .7), (.95, .075, .085), B, .016, ton=nu(I, c)) for y in (-.17, .17)]; I.rond((0, -.055, .74), (0, .055, .74), .33, .33, 26, P, ton=nu(I, 'pierre', .85, .95)); I.rond((0, -.26, .74), (0, .3, .74), .02, .02, 9, ME, ton=nu(I, 'fer')); I.tube([(0, .3, .74), (.15, .31, .82), (.15, .42, .82)], .013, ME, nu(I, 'fer'), 8); I.rond((.15, .36, .82), (.15, .46, .82), .02, .022, 9, B, ton=nu(I, 'clair')); I.bloc((0, 0, .33), (.6, .22, .09), B, .016, ton=nu(I, c)); I.bloc((0, 0, .375), (.52, .15, .012), LI, .001, ton=(.05, .1, .1))
def faux(I):
    """les outils finis qui attendent leur paysan : une faux, deux faucilles, une bêche"""
    I.bloc((0, -.02, 0), (1.35, .035, .09), B, .012, ton=nu(I, 'chene')); [I.rond((x, -.03, -.01), (x, -.11, .02), .011, .013, 8, B, ton=nu(I, 'clair')) for x in (-.55, -.2, .1, .42)]
    I.tube([(-.62, -.08, .03), (-.3, -.09, .0), (.02, -.08, .06), (.3, -.08, .02)], .014, B, nu(I, 'miel'), 8, 3)
    for x, k in ((-.2, .9), (.1, .7)): I.tube([(x, -.09, -.02), (x, -.085, -.16)], .014, B, nu(I, 'rouge'), 8); I.tube([(x, -.085, -.16), (x+.02*k, -.085, -.24*k-.05), (x+.12*k, -.085, -.36*k-.03), (x+.24*k, -.085, -.3*k-.03), (x+.27*k, -.085, -.19*k-.03)], [.014, .016, .015, .01, .002], ME, nu(I, 'fer', 1.1, 1.4), 7, 3, plat=(0, -1, 0), sect=[(-1, -.2), (1, -.2), (1, .2), (-1, .2)])
    I.tube([(.42, -.085, .02), (.42, -.08, -.42)], .014, B, nu(I, 'clair'), 8); I.bloc((.42, -.075, -.55), (.17, .012, .24), ME, .004, haut=(1, 1), ton=nu(I, 'fer', 1, 1.2))
def tisonniers(I, n=5):
    """des crochets et des tisonniers pendus au bord de la hotte"""
    for i in range(n): x = (i-(n-1)/2)*.11; L = .5+.05*(i % 3); I.tube([(x, 0, .03), (x, -.02, .01), (x, -.01, -L)], .007, ME, nu(I, 'fer'), 7, 1); I.tube([(x+math.cos(a)*.017, -.012, -L*.02-.0+math.sin(a)*.017+.03) for a in [k/8*tau for k in range(8)]], .004, ME, nu(I, 'fer'), 5, 0, True); (I.tube([(x, -.01, -L), (x+.03, -.01, -L-.03), (x+.045, -.01, -L+.01)], .006, ME, nu(I, 'fer'), 6, 2) if i % 2 else I.bloc((x, -.012, -L-.03), (.05, .006, .08), ME, .002, ton=nu(I, 'fer')))
def salle(b, I):
    A, = pieces_de(b, I, 'forge'); S = Salle(I, b, A); r = I.r; w, d, H = S.w, S.d, S.H; X, Y = w/2, d/2
    A.b = [q for q in A.b if q[3] != 'atre']; A.zones = [rect(-1.9, 1.2, -Y, -Y+.9)]; A.cibles = [(-.6, -Y+.7), (1.75, .75), (-1.2, 1.9), (-3.0, -.6)]
    with I.obj('#sol'): dalles(I, w, d, '#8f8371', .62)
    murs(S, '#b9794f', 2, True, (), {'d':'#9a4d35', 'g':'#c2a184', 'v':'#a8a79a'}, '#6e3a2c', 1.0); poteaux(S, [('g', .1), ('d', -1.36)]); plinthes(S, '#8f8371', .24, 'pierre')
    # ---- LA DÉCO : la frise du forgeron, peinte à l'ocre et au noir de fumée ; au pignon, son chef-d'œuvre
    pin = D.Pinceau(I); fr = lambda I, L: sum((D.tr((D.fer_cheval(.085), D.flamme(.21), D.marteaux(.2), D.flamme(.21))[k % 4], (k+.5)*.33, 0 if k % 4 == 0 else -.1) for k in range(int(L/.33))), [])
    for nom in 'agd': D.frise(S, pin, nom, 2.9, fr, partout=True); D.frise(S, pin, nom, 2.74, D.filet, 0, .022, 'charbon', partout=True)
    for nom in 'avgd': D.frise(S, pin, nom, 1.0, D.filet, 0, .04, 'charbon', partout=True); D.frise(S, pin, nom, .94, D.filet, 0, .014, 'souci', partout=True); D.frise(S, pin, nom, .62, lambda I, L: sum((D.tr(D.losange(.12, .2, '#b8653f')+D.losange(.05, .09, 'charbon'), (k+.5)*.3, 0) for k in range(int(L/.3))), []), partout=True)
    S(D.arbre_de_fer, -X+.05, 0, H+.06, 90, 5.5, 2.75); S.lum.append(((-X+1.5, .3, H+.9), 26, (1, .72, .42)))
    # ---- le grand foyer, sa hotte, le soufflet derrière, l'auge devant
    S.sol(foyer_forge, X-.03, -.15, -90, 2.2, 1.3, 2, dy=-.65, nom='#foyer'); S.lum += [((X-1.4, .1, 1.5), 34, (1, .58, .25)), ((X-.75, .1, 1.6), 8, (1, .5, .18))]
    S(tisonniers, X-1.33, -.15, 1.68, -90, 6); S(O.tenaille, X-1.12, -.98, .955, 80, .6); S(O.tenaille, X-1.05, .72, .955, 100, .55); S.sol(M2.seau_pinces, X-1.5, 1.2, 0, .4, .4, .5, nom='seau aux pinces'); S.sol(M2.pelle_charbon, X-.4, -1.38, -90, .3, .2, 1.1, nom='pelle')
    with I.dans(T((X-.72, 1.62, 1.16)) @ R(math.pi/2, 4, 'Z')), I.obj('soufflet'): O.soufflet(I, 1.45, .98)
    with I.obj('chevalet du soufflet'):
        for y in (1.6, 2.85): [I.poutre((X-.72+q*.47, y, .001), (X-.72+q*.45, y, 2.05 if y > 2 else .82), .11, .11, B, .02, ton=nu(I, 'brun')) for q in (-1, 1)]; I.bloc((X-.72, y, .8), (1.05, .1, .1), B, .02, ton=nu(I, 'brun'))
        I.bloc((X-.72, 2.85, 2.05), (1.1, .13, .13), B, .02, ton=nu(I, 'brun')); I.tube([(X-.72, 2.9, 2.18), (X-.95, 1.8, 2.32), (X-1.4, .75, 2.26)], [.05, .042, .032], B, nu(I, 'clair'), 10, 3); I.tube([(X-.74, 2.8, 2.17), (X-.72, 2.85, 1.7)], .009, ME, nu(I, 'fer'), 6)
    A.bloque(rect(X-1.3, X, 1.2, 3.1), 0, 2, 'soufflet')
    with I.dans(T((X-.7, 2.1, 0))), I.obj('tas de charbon'): [I.boule((math.cos(i*2.4)*.42*math.sqrt(i/90), math.sin(i*2.4)*.42*math.sqrt(i/90), .3*(1-math.sqrt(i/90))+.04), r.uniform(.05, .085), MA, 1, .3, ton=nu(I, 'charbon'), lisse=False) for i in range(90)]
    S.sol(bac, X-.75, -2.2, 0, 1.15, .66, .62, nom='auge')
    # ---- l'enclume et le fer rouge : l'objet vedette
    ex, ey = 1.3, -.45; S.sol(O.billot, ex, ey, 0, .86, .86, .52, .43, .5, nom='billot'); S(O.enclume, ex, ey, .504, 18, .82)
    with I.dans(T((ex-.05, ey, .888)) @ R(math.radians(62), 4, 'Z')), I.obj('fer rouge'): O.fer(I, 1.35, (.95, .16, .012), FE, .016)
    with I.dans(T((ex-.34, ey-.21, .905)) @ R(math.radians(-58), 4, 'Z')), I.obj('tenaille'): O.tenaille(I, .62)
    S(O.marteau, ex-.2, ey-.29, .506, 70, .38, .07); S.lum.append(((ex, ey, 1.05), 3, (1, .3, .06)))
    with I.dans(T((ex, ey, .504))), I.obj('eclats'): [I.bloc((math.cos(q)*.36, math.sin(q)*.36, .006), (.022, .016, .012), ME, .001, (q, q, q), ton=nu(I, 'fer')) for q in [r.uniform(0, tau) for _ in range(12)]]
    [S(ferr, ex+.475*math.cos(q), ey+.475*math.sin(q), .47, math.degrees(q), .3, k) for ferr in (M2.ferrures,) for q, k in ((2.6, 'tranche'), (3.0, 'etampe'), (3.4, 'chasse'))]
    S.sol(M2.bloc_etampes, .15, .75, 12, .5, .44, .8, nom='tas-etampe'); S.sol(M2.cone, 2.38, -1.62, 0, .4, .4, 1.0, 1.05, nom='bigorne en cone')
    # ---- le mur du fond : l'établi d'un bout à l'autre, plein dessus, dessous et au-dessus
    ye = Y-.4; S.sol(etabli, -.6, ye+.02, 0, 5.0, .64, .86, 5.0, .6, .87, nom='etabli'); hb = .878
    dessus = [(O.enclume, .42), (poincons,), (M2.tonnelet, .085, .13, 'rivets'), (O.marteau, .3, .055), (poincons, .34, .13), (caissette, .32, .2, .11), (O.bol, .085, .055, 'embrun'), (gants,), (O.fer, 1.25), (O.lampe,), (O.livre_ouvert, .36, .25, 'parchemin', O.lignes), (O.chope,), (etau,)]
    for i, (f, *k) in enumerate(dessus): S(f, -2.85+i*.375, ye+(.09 if i % 2 else -.05), hb, r.uniform(-14, 14) if f not in (O.marteau, O.enclume) else 80, *k)
    for i, (f, *k) in enumerate(((O.fer, 1.1), (O.couteau,), (M2.rouleau_fil, .09), (M2.ferrures, .28, 'etampe') if False else (O.compas, .2), (O.fer, .95), (O.cuillere, .2))): S(f, -2.65+i*.76, ye-.17, hb, r.uniform(0, 180), *k)
    dessous = [(M2.lingots, 7), (M2.tonnelet, .14, .26, 'clous'), (M2.caisse_marechal,), (M2.tonnelet, .13, .24, 'anneaux'), (caissette, .42, .3, .2), (O.marmite, .13), (M2.rouleau_fil, .15), (M2.tonnelet, .14, .25, 'rivets'), (caissette, .38, .3, .17), (M2.lingots, 6), (O.seau, .13, .22, False), (O.panier, .15, .16, False, 'racine')]
    xs = [-2.8+i*4.4/(len(dessous)-1) for i in range(len(dessous))]
    for x, (f, *k) in zip(xs, dessous): S(f, x+(.08 if abs((x+3.1) % 1.55) < .14 else 0), ye+.02, .278, r.uniform(-8, 8), *k)
    S(O.fers_au_mur, 0, 0, -9, 0, 1) if False else None
    for x0 in (-1.5, 1.5):       # entre les fenêtres, deux panneaux d'outils sur fond de planches
        with I.obj('#panneau'): I.dans; [I.bloc((x0-.92+.23*(i+.5), Y-.036, 1.78), (.222, .02, 1.74), B, .006, ton=nu(I, 'chene', .62, .82)) for i in range(8)]
    yp = Y-.048
    for f, x, z, *k in ((O.marteaux_au_mur, -1.5, 2.55, (.8, .95, 1.1, 1.3, 1.5, 1.7)), (M2.rang_outils, -1.5, 2.02, 1.75), (O.pinces_au_mur, -1.85, 1.5, 7), (M2.rang_petits, -1.02, 1.55, .72, 9), (M2.rang_petits, -1.5, 1.08, 1.6, 17, .16), (O.pinces_au_mur, 1.85, 2.55, 7), (O.limes_au_mur, 1.05, 2.5, 8), (M2.outils_marechal, 1.5, 1.98, 1.65), (M2.rang_petits, 1.5, 1.5, 1.7, 19, .2), (O.fers_au_mur, 1.5, 1.16, 6, .95)): S(f, x, yp, z, 0, *k)
    tablette(S, 'v', -2.45, 2.4, 2.72, .28, ['ferraille', 'boites', 'vides', 'paniers', 'fers', 'boites', 'gres'], 'brun'); S.sol(M2.etau_a_pied, 1.55, Y-.93, 0, .3, .4, 1.0, 1.0, nom='etau a pied')
    # ---- le mur de gauche : les fers à cheval par tailles, l'établi du maréchal, puis les casiers et les barres
    with I.obj('#panneau'): [I.bloc((-X+.036, -2.6+.3*(i+.5), 2.12), (.02, .292, 1.36), B, .006, ton=nu(I, 'chene', .62, .82)) for i in range(8)]
    for z, k, n in ((2.66, 1.62, 7), (2.3, 1.42, 8), (1.98, 1.22, 9), (1.71, 1.05, 11)): S(O.fers_au_mur, -X+.048, -1.4, z, 90, n, k)
    S(M2.outils_marechal, -X+.03, -1.4, 1.34, 90, 1.9); S.sol(etabli, -X+.36, -1.4, 90, 2.35, .6, .86, 2.3, .56, .84, nom='etabli'); hl = .848
    for i, (f, *k) in enumerate(((M2.caisse_marechal,), (O.fer, 1.4), (poincons, .36, .13), (O.marteau, .3, .055), (O.bol, .085, .055, 'gres', 'embleu'), (O.lampe,))): S(f, -X+.36, -2.3+i*.37, hl, 90+r.uniform(-15, 15), *k)
    for i, (f, *k) in enumerate(((M2.tonnelet, .15, .28, 'clous'), (M2.tonnelet, .14, .26, 'rivets'), (caissette, .4, .3, .2), (O.panier, .17, .18, False, 'racine'), (M2.tonnelet, .15, .27, 'clous'))): S(f, -X+.36, -2.25+i*.44, .278, 90, *k)
    etageres(S, -X+.03, .95, 90, 1.3, 2.85, .4, (['ferraille', 'gres'], ['fers', 'ferraille'], ['ferraille', 'boites', 'fers'], ['vides', 'ferraille', 'gres'], ['paniers', 'boites']), None, 'chene', 'brun', 1); S.sol(barres, -X+.03, 2.15, 90, .95, .3, 1.9, dy=-.15, nom='barres'); S.sol(O.tonneau, -X+.36, 2.95, 0, .56, .56, .8, .27, .76, 'rouge', nom='tonneau')
    with I.dans(T((-X+.36, 2.95, .775))), I.obj('chaines'): [chaine_en_tas(I) for _ in (0,)]
    # ---- devant, de part et d'autre de la grande ouverture : les commandes finies
    S(O.tablier, 2.2, -Y+.03, 1.95, 180); S(M2.serrures, 3.32, -Y+.03, 1.7, 180, 1.15); S(cerceaux, 2.62, -Y+.03, 2.55, 180, 4) if False else None; tablette(S, 'a', 2.05, 4.05, 2.4, .28, ['vides', 'gres', 'boites', 'vides'], 'chene')
    S.sol(roue, -3.46, -Y+.04, 180, 1.06, .2, 1.1, dy=-.08, nom='roue'); S(roue, -3.55, -Y+.2, 0, 176, .44)
    for y, f, *k in ((-2.35, M2.serrures, 1.1), ): S(f, X-.03, y, 1.75, -90, *k)
    console(S, 'd', -3.3, -1.45, 2.4, .3, 'chene'); etal(S, 'd', -3.25, -1.5, 2.4, [(O.lanterne, .3, .09), (O.marmite, .11), (O.lanterne, .26, .08, 0, 'fer'), (boite, .3, .2, .18, 'chene'), (O.marmite, .13)])
    with I.dans(T((X-.12, -3.05, .0)) @ R(-math.pi/2, 4, 'Z') @ R(-.09, 4, 'X')), I.obj('grille'): M2.grille(I, .62, 1.25)
    S.sol(M2.girouette, -3.05, 1.72, 60, .5, .3, 1.1, 1.2, nom='girouette'); S.sol(meule, -2.55, 2.12, 0, 1.0, .6, 1.1, nom='meule') if False else S.sol(meule, -2.2, .95, 90, 1.0, .6, 1.1, nom='meule'); S.sol(O.seau, -2.2, 1.65, 0, .34, .34, .3, nom='seau')
    # ---- la table du maréchal, les clous, un fer froid, les gants jetés ; le poste du cloutier
    t = (-1.45, -.9, 8); ht = S.sol(O.table_u, *t, 1.5, .8, .8, 1.45, .78, .8, nom='table')
    for f, x, y, q, *k in ((O.bol, .15, .12, 0, .11, .06, 'embrun'), (O.fer, -.12, -.15, 20, 1.5), (O.fer, -.42, .1, 100, 1.4), (gants, .34, -.0, 150), (O.marteau, -.45, -.18, 95, .3, .055), (O.cruche, .55, .25, 0, .08, .2, 'emvert'), (O.bougie, -.12, .27, 0, .11, .02), (M2.rouleau_fil, .32, -.26, 0, .08)): v = R(math.radians(8), 4, 'Z') @ Vector((x, y, 0)); S(f, t[0]+v.x, t[1]+v.y, ht+.004, q, *k)
    v = R(math.radians(8), 4, 'Z') @ Vector((.15, .12, 0))
    with I.dans(T((t[0]+v.x, t[1]+v.y, ht+.05))), I.obj('clous'): [I.rond((u(I, .06), u(I, .06), 0), (u(I, .07), u(I, .07), .018), .0035, .0055, 6, ME, ton=nu(I, 'fer', 1, 1.3)) for _ in range(26)]
    S.sol(O.tabouret_u, -.75, -.2, 0, .36, .36, .46, nom='tabouret'); S.sol(M2.cloutiere, -.85, .95, 0, .42, .42, .75, nom='poste du cloutier'); S.sol(M2.trepied, .15, -1.75, 0, .5, .5, .6, nom='trepied du marechal') if False else None
    # ---- ce qui pend des poutres : chaînes, crochets, harnais, lanternes
    with I.obj('#poutre des lanternes'): O.poutre_tordue(I, (-X, -.1, H-.06), (X-1.35, -.1, H-.02), .2, .2, 'brun', .9); O.poutre_tordue(I, (-X, 1.9, H-.04), (X-1.5, 1.9, H-.02), .17, .17, 'brun', .9)
    for x, L in ((-.35, .75), (.62, .95), (-2.75, .8)): S(M2.chaine_pendue, x, -.1, H-.14, 40, L)
    for x in (-1.3, -1.05, .1, .4): S(cerceaux, x, 1.9, H-.2, 0, 2)
    for x, y in ((.2, -.1), (-1.75, -.1)): S(O.lanterne, x, y, H-.14, 0, .4, .12, .28); S.lum.append(((x, y, H-.68), 34, (1, .7, .38)))
    S(O.fers_au_mur, X-.03, 2.35, 2.58, -90, 5, 1.7); S(M2.rang_outils, X-.03, 2.3, 2.2, -90, 1.5) if False else S(faux, X-.03, 2.3, 2.28, -90); S(cerceaux, X-.03, 3.0, 1.75, -90, 3); console(S, 'd', 1.25, 3.2, 2.42, .24, 'brun') if False else None
    for f_, x, y, z, a, *k in ((M2.lingots, -1.78, -.92, .0, 98, 6), (M2.tonnelet, -1.2, -.86, .0, 0, .12, .2, 'rivets')): S(f_, x, y, .24, a, *k) if False else None
    # ---- les peaux de bête, le coin du ménage, les poutres peintes
    S(D.peau, -1.15, -2.3, .004, 78, 1.75, 1.15, '#efe2cc', 'creme', 'brun'); S(D.peau, .1, 1.72, .004, 96, 1.35, .85, '#6b4a34'); S(D.peau, -2.75, -1.35, .004, 10, 1.2, .72, '#cdbfa6', '#9a8a72')
    S.sol(D.balais, 2.86, -3.0, 0, .42, .42, 1.5, .18, .36, 6, nom='seau a balais'); mural(S, 'g', -3.0, 1.7, D.mur_menage, .62); S.sol(D.lessive, 3.5, -1.95, 0, .5, .5, .24, .23, .2, nom='baquet') if False else None
    pb = D.Pinceau(I, ('#poutre des lanternes',)); [D.poutre_peinte(S, pb, y, -X+.1, X-1.5, z, lambda I, L: sum((D.tr(D.losange(.17, .1, c)+D.losange(.07, .042, 'charbon'), (k+.5)*.21, 0) for k, c in enumerate([('souci', '#b8453a', 'creme')[q % 3] for q in range(int(L/.21))])), [])) for y, z in ((-.1, H-.04), (1.9, H-.03))]
    S.lum.append(((-.4, 2.4, 2.5), 16, (1, .72, .42))); S.fini(); return S.lum, [A]
def chaine_en_tas(I):
    for i in range(26): a = i*1.1; q = .06+.13*abs(math.sin(i*.7)); M = T((math.cos(a)*q, math.sin(a)*q, .012+.0022*i)) @ R(a, 4, 'Z') @ R((i % 2)*1.2, 4, 'Y'); I.tube([M @ Vector((math.cos(k/8*tau)*.02, math.sin(k/8*tau)*.034, 0)) for k in range(8)], .006, ME, nu(I, 'fer', .9, 1.2), 6, 0, True)
