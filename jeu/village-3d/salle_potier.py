"""Céleste, la potière. Tête en l'air, de la terre jusqu'aux coudes, elle casse une pièce sur trois en rêvassant… et ne jette jamais un éclat.
Sa passion : la mosaïque. Tout ce qui se casse finit collé quelque part : le comptoir, la table, le mur, le sol, et une tortue géante sur laquelle on s'assoit."""
from vie import *
import objets3 as O3, rustique as RU
def vive(f):
    """les éclats de la mosaïque gardent leurs couleurs : c'est la seule maison où il y en a autant"""
    def g(I, *a, **k):
        with RU.vif(I): return f(I, *a, **k)
    g.__name__ = f.__name__; return g
ARGILE, TURQ, COBALT, SAFRAN, CORAIL, NACRE, MOUSSE, TERRE_ = '#b5694a', '#4fa3a0', '#345f96', '#dba03c', '#d0644e', '#efe6d6', '#6a8f56', '#7a4632'
ARC = ('#8a4a34', '#a5603f', '#b5744a', '#c08d52', '#b59a62', '#cdb98e', '#dccfb2', '#8f8a5c', '#66704a', '#5a6a66', '#6b4a38', '#4a3a30')      # les vernis d'un village : la terre, le miel, le vert de cuivre, le brun, le lait de chaux
@vive
def mosaique(I, l, h, f, pas=.055, y=0, joint='#cfc4b2', ep=.012, bord=True):
    """un panneau d'éclats de poterie, vu de -y : chaque éclat a sa forme, sa teinte, son épaisseur ; f(u, v) donne la couleur, u et v de -1 à 1"""
    I.bloc((0, y-.004, 0), (l, .016, h), EN, .004, ton=nu(I, joint)); nx, nz = max(2, int(l/pas)), max(2, int(h/pas)); P_ = {}
    for i in range(nx+1):
        for j in range(nz+1): b_ = i in (0, nx) or j in (0, nz); P_[i, j] = (-l/2+l*i/nx+(0 if b_ else u(I, pas*.24)), -h/2+h*j/nz+(0 if b_ else u(I, pas*.24)))
    for i in range(nx):
        for j in range(nz):
            q = [P_[i, j], P_[i+1, j], P_[i+1, j+1], P_[i, j+1]]; cx, cz = sum(p[0] for p in q)/4, sum(p[1] for p in q)/4; c = f(2*cx/l, 2*cz/h)
            if c is None: continue
            T_ = [q] if I.r.random() < .72 else [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if I.r.random() < .5 else [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]
            for t in T_: gx, gz = sum(p[0] for p in t)/len(t), sum(p[1] for p in t)/len(t); e = y-ep-I.r.uniform(0, .005); n = len(t); d = [(gx+(p[0]-gx)*.86, gz+(p[1]-gz)*.86) for p in t]; b2 = [(gx+(p[0]-gx)*.93, gz+(p[1]-gz)*.93) for p in t]; I.ajoute([(p[0], e, p[1]) for p in d]+[(p[0], y-.008, p[1]) for p in b2], [list(range(n))]+[[k, k+n, (k+1) % n+n, (k+1) % n] for k in range(n)], EM, nu(I, c, .88, 1.12))
def soleil_f(x, z, a=1.0):
    r, t = math.hypot(x*a, z), math.atan2(z, x*a)
    if r < .34: return SAFRAN if r > .1 or z < 0 else '#e8c65a'
    if r < .4: return CORAIL
    if r < .4+.38*abs(math.cos(t*6)): return ('#e8c65a', SAFRAN)[int(t*6/math.pi+20) % 2]
    return (COBALT, '#4a78ad', TURQ)[int((r*5+math.sin(t*3)*.6)) % 3]
def poisson_f(x, z, a=1.0):
    X_ = x*a
    if ((X_+.15)/.62)**2+(z/.4)**2 < 1: return NACRE if math.hypot(X_+.5, z-.1) < .07 else (CORAIL, SAFRAN, '#e8c65a')[int((X_*7+abs(z)*4)+20) % 3]
    if X_ > .4 and abs(z) < (X_-.36)*1.05 and X_ < .85: return CORAIL
    return (TURQ, '#6fbcb8', COBALT, NACRE)[int((z*4+math.sin(X_*5)*.8)+20) % 4]
def vague_f(x, z, a=1.0): k = z*3+math.sin(x*a*5)*.7; return (COBALT, TURQ, NACRE, '#6fbcb8')[int(k+20) % 4]
def poterie(I, k=0, c=TURQ, s=1.0, cru=False):
    """une pièce tournée : douze profils, une bande, un décor de doigt"""
    c = {COBALT:'#5f7078', TURQ:'#7d8a76', SAFRAN:'#b0894e', CORAIL:'#a5603f'}.get(c, c)          # un vernis de village, pas une peinture
    P_ = [[(.05, 0), (.075, .05), (.085, .1), (.05, .17), (.035, .2), (.05, .22)], [(.045, 0), (.07, .02), (.095, .07), (.1, .09)], [(.04, 0), (.06, .06), (.06, .15), (.03, .2), (.022, .26), (.03, .27)], [(.055, 0), (.06, .02), (.055, .12), (.06, .14)], [(.035, 0), (.085, .09), (.09, .13), (.06, .19), (.065, .205)], [(.06, 0), (.03, .015), (.02, .05), (.05, .08), (.06, .13)], [(.07, 0), (.1, .06), (.1, .12), (.075, .16), (.08, .175)], [(.04, 0), (.09, .06), (.05, .12), (.085, .18), (.045, .23), (.055, .245)]][k % 8]; g = nu(I, ARGILE if not cru else '#c9b8a6', .94, 1.06); e = nu(I, c, .92, 1.08); r1, z1 = P_[-1]; z0 = P_[1][1]
    if cru: I.tour([(r*s, z*s) for r, z in P_]+[(r1*s*.88, z1*s), (r1*s*.7, z1*s*.6), (.002, z1*s*.55)], 20, MA, ton=g); return
    I.tour([(r*s, z*s) for r, z in P_[:2]], 20, MA, ton=g); I.tour([(P_[1][0]*s, z0*s)]+[(r*s*1.012, z*s) for r, z in P_[1:]]+[(r1*s*.86, z1*s), (r1*s*.7, z1*s*.6), (.002, z1*s*.55)], 20, EM, ton=e); r2, z2 = P_[len(P_)//2]
    if k % 3 == 0: [I.boule((math.cos(a)*r2*s*1.02, math.sin(a)*r2*s*1.02, z2*s), .007*s, EM, 1, ton=C[NACRE]) for a in [i/10*tau for i in range(10)]]
    if k % 8 in (0, 4, 6): I.tube([(r1*s*.95, 0, z1*s*.95), (r1*s+.05*s, 0, z1*s*.9), (r2*s*1.05+.03*s, 0, z2*s), (r2*s*1.0, 0, z2*s*.85)], .009*s, EM, e, 7, 3)
def mur_arc_en_ciel(I, l=2.6, h=2.35, p=.32, nz=6):
    """le mur de pots, rangé de la terre la plus rouge à la plus noire : c'est la seule chose rangée de la maison"""
    c = TERRE_; I.bloc((0, -.012, h/2), (l, .022, h), B, .004, ton=C['#3a4a4f']); [I.bloc((s*l/2, -p/2, h/2), (.05, p, h), B, .012, ton=nu(I, c)) for s in (-1, 0, 1)]; hz = (h-.2)/nz
    for j in range(nz+1): I.bloc((0, -p/2, .1+hz*j), (l+.02, p, .032), B, .009, ton=nu(I, c, 1.05, 1.25))
    I.bloc((0, -p/2-.02, h+.0), (l+.12, p+.1, .08), B, .02, ton=nu(I, c))
    for j in range(nz):
        n = 13; q = (0, 3, 1, 4, 5, 2)[j]
        for i in range(n):
            x = -l/2+.12+(l-.24)*i/(n-1)
            if abs(x) < .07: x += .05*(1 if x >= 0 else -1)
            pose(I, poterie, x, -p*.52, .118+hz*j, q, ARC[min(11, int(i*12/n))], min(1.0, (hz-.05)/.27)*(1.0 if q not in (1, 3) else 1.15), rz=u(I, .5)); pose(I, poterie, x, -p*.52, .118+hz*j+.1*min(1.0, (hz-.05)/.27), q, ARC[min(11, int(i*12/n))], min(1.0, (hz-.05)/.27)*1.1) if q == 1 and hz > .3 else None
def comptoir_mosaique(I, l=2.6, p=.62, h=.98):
    I.bloc((0, 0, h/2-.02), (l, p-.03, h-.06), EN, .02, ton=nu(I, NACRE)); I.bloc((0, 0, h-.03), (l+.08, p+.08, .06), B, .02, ton=nu(I, TERRE_)); I.bloc((0, 0, .05), (l+.01, p, .1), B, .012, ton=nu(I, TERRE_)); a = l/(h-.2)
    with I.dans(T((0, -p/2+.012, h/2+.02))): mosaique(I, l-.03, h-.18, lambda x, z: vague_f(x, z, a) if abs(z) > .74 else soleil_f(x*3 % 2-1 if False else ((x+1)*1.5 % 1)*2-1, z, a/3), .052)
    for s in (-1, 1):
        with I.dans(T((s*(l/2-.012), 0, h/2+.02)) @ R(s*math.pi/2, 4, 'Z')): mosaique(I, p-.05, h-.18, vague_f, .06)
@vive
def tortue(I, k=1.0):
    """LA TORTUE : un banc rond, sa carapace d'éclats, la tête qui sourit"""
    n, m = 26, 9; g = lambda a, b: (math.cos(a*tau)*.52*k*math.cos(b*math.pi/2)**.8, math.sin(a*tau)*.62*k*math.cos(b*math.pi/2)**.8, (.12+.32*math.sin(b*math.pi/2))*k); I.nappe(g, 40, 10, EN, nu(I, '#cfc4b2'), True)
    for j in range(m):
        q = max(6, int(n*math.cos((j+.5)/m*math.pi/2)**.8))
        for i in range(q):
            a0, a1, b0, b1 = (i+.07+.5*(j % 2))/q, (i+.93+.5*(j % 2))/q, (j+.08)/m, (j+.92)/m; P_ = [Vector(g(a, b))*1.012+Vector((0, 0, .006)) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; I.ajoute([tuple(p) for p in P_], [[0, 1, 2, 3]], EM, nu(I, (MOUSSE, TURQ, '#8fae58', SAFRAN, MOUSSE, CORAIL)[(j+(i % 3 == 0)*2) % 6], .85, 1.12))
    c = nu(I, '#a86a4a'); I.boule((0, -.74*k, .24*k), (.13*k, .15*k, .12*k), EM, 3, ton=c); I.tube([(0, -.5*k, .17*k), (0, -.66*k, .22*k)], .085*k, EM, c, 12); [I.boule((s*.065*k, -.84*k, .28*k), .026*k, EM, 2, ton=C[NACRE]) or I.boule((s*.068*k, -.862*k, .282*k), .013*k, EM, 1, ton=C['noir']) or I.boule((s*.4*k, y*k, .07*k), (.14*k, .15*k, .075*k), EM, 2, ton=c) for s in (-1, 1) for y in (-.42, .42)]; I.tube([(-.05*k, -.875*k, .205*k), (0, -.89*k, .19*k), (.05*k, -.875*k, .205*k)], .006*k, MA, C['sombre'], 5, 2); I.tube([(0, .6*k, .12*k), (0, .74*k, .08*k)], [.05*k, .012*k], EM, c, 9)
def tour_potier(I):
    """le tour à pied : la grande roue du bas, le plateau, le vase qui monte, l'eau, la barbotine partout"""
    [I.poutre((sx*.42, sy*.3, 0), (sx*.4, sy*.28, .82), .07, .07, B, .016, ton=nu(I, 'chene')) for sx in (-1, 1) for sy in (-1, 1)]; [I.poutre((-.42, sy*.29, z), (.42, sy*.29, z), .055, .05, B, .012, ton=nu(I, 'chene')) for sy in (-1, 1) for z in (.3, .76)]; I.tour([(.36, .1), (.38, .115), (.38, .165), (.36, .18), (.003, .18)], 28, B, ton=nu(I, 'miel')); I.rond((0, 0, .05), (0, 0, .84), .024, .024, 10, ME, ton=nu(I, 'fer')); I.tour([(.19, .84), (.2, .85), (.2, .87), (.003, .872)], 26, B, ton=nu(I, 'clair')); I.bloc((.33, 0, .8), (.2, .62, .035), B, .01, ton=nu(I, 'chene')); I.bloc((0, .62, .48), (.5, .2, .05), B, .02, ton=nu(I, 'chene')); [I.poutre((s*.22, .62, 0), (s*.2, .62, .46), .05, .05, B, .012, ton=nu(I, 'chene')) for s in (-1, 1)]
    I.tour([(.07, .872), (.1, .9), (.12, .98), (.09, 1.07), (.055, 1.12), (.062, 1.15), (.05, 1.15), (.04, 1.1), (.003, 1.06)], 24, LI, ton=nu(I, '#a9684a')); pose(I, O.bol, .34, -.18, .82, .08, .06, 'creme', None, '#b08468'); pose(I, O.bobine if False else lambda I: I.boule((0, 0, .02), (.04, .05, .025), OS, 2, .1, ton=nu(I, 'jaune')), .33, .1, .82); [I.boule((u(I, .4), u(I, .35), .003), (I.r.uniform(.02, .06), I.r.uniform(.02, .05), .003), MA, 1, .2, ton=nu(I, '#b5795a')) for _ in range(16)]
def sechoir_pots(I, l=1.4, h=1.95, p=.5, n=5):
    """le séchoir : les pièces crues, grises et roses, qui attendent le feu"""
    [I.poutre((sx*l/2, sy*(p/2-.03)-p/2, 0), (sx*l/2, sy*(p/2-.03)-p/2, h), .055, .05, B, .012, ton=nu(I, 'clair')) for sx in (-1, 1) for sy in (-1, 1)]
    for j in range(n): z = .22+(h-.3)*j/n; [I.bloc((0, -p*(.18+.32*q), z), (l-.03, p*.28, .025), B, .007, ton=nu(I, 'clair')) for q in range(3)]; k = (4, 1, 6, 3, 0)[j % 5]; m = int(l/.23); [pose(I, poterie, -l/2+.14+(l-.28)*i/(m-1), -p*(.32+.36*q), z+.014, k, ARGILE, (h-.3)/n/.3*.95 if k != 1 else 1.1, True) for i in range(m) for q in (0, 1)]
def bacs_email(I, n=4): [I.tour([(.12, .001), (.14, .02), (.135, .24), (.145, .25), (.125, .25), (.12, .2), (.003, .2)], 18, MA, ((i-(n-1)/2)*.32, u(I, .03), 0), ton=nu(I, ARGILE)) or I.tour([(.119, .205), (.003, .207)], 18, LI, ((i-(n-1)/2)*.32, 0, 0), ton=C[(TURQ, SAFRAN, COBALT, CORAIL)[i % 4]]) or I.tube([((i-(n-1)/2)*.32+.05, 0, .1), ((i-(n-1)/2)*.32+.12, .02, .42)], .01, B, nu(I, 'miel'), 6) for i in range(n)]
@vive
def caisse_eclats(I, c=TURQ, l=.44, p=.34, h=.24):
    """une caisse d'éclats triés par couleur"""
    I.bloc((0, 0, h/2), (l, p, h), B, .014, ton=nu(I, 'clair')); I.bloc((0, 0, h-.02), (l-.05, p-.05, .03), MA, .004, ton=nu(I, c, .6, .7))
    for _ in range(34): x, y, a = u(I, l*.42), u(I, p*.4), I.r.uniform(0, tau); z = h+I.r.uniform(-.005, .035); r = I.r.uniform(.02, .045); I.ajoute([(x+math.cos(a+q)*r, y+math.sin(a+q)*r, z+u(I, .014)) for q in (0, 1.8, 3.9)], [[0, 1, 2], [2, 1, 0]], EM, nu(I, c, .85, 1.15))
def motte(I): I.bloc((0, 0, .16), (.42, .34, .3), MA, .07, (0, 0, .1), ton=nu(I, ARGILE)); I.bloc((.05, .02, .36), (.26, .24, .16), MA, .05, (0, 0, .5), ton=nu(I, ARGILE)); I.tube([(-.24, -.1, .33), (.0, 0, .315), (.24, .12, .33)], .003, ME, nu(I, 'fer'), 4); I.nappe(lambda a, b: (-.22+a*.3, (b-.5)*.38, .32+.03*math.sin(a*5)-.18*max(0, .3-a)), 10, 8, TI, nu(I, '#c9bda8'))
@vive
def medaillon(I, r=.95):
    """le médaillon du sol : une spirale de mille éclats"""
    I.rond((0, 0, .001), (0, 0, .007), r*1.03, r*1.03, 40, EN, ton=nu(I, '#cfc4b2')); n = int(r/.07)
    for j in range(n):
        q = max(1, int(tau*(j+.5))); 
        for i in range(q): a0, a1 = (i+.08)/q*tau+j, (i+.92)/q*tau+j; r0, r1 = (j+.07)/n*r, (j+.93)/n*r; t = int(((a0/tau)*3+j*.35)) % 6; I.ajoute([(math.cos(a)*q_, math.sin(a)*q_, .0105) for a, q_ in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))], [[0, 1, 2, 3]], EM, nu(I, (COBALT, TURQ, NACRE, SAFRAN, CORAIL, TURQ)[t], .88, 1.1))
@vive
def table_mosaique(I, r=.55, h=.74):
    I.tour([(.2, 0), (.22, .04), (.09, .12), (.07, h*.6), (.16, h-.06)], 18, B, ton=nu(I, TERRE_)); I.tour([(r*.97, h-.05), (r, h-.03), (r*.99, h-.004), (.003, h-.003)], 34, B, ton=nu(I, TERRE_))
    with I.dans(T((0, 0, h-.012))): medaillon(I, r*.93)
def motte_p(I): I.boule((0, 0, .07), (.11, .1, .075), MA, 2, .12, ton=nu(I, ARGILE)); I.bloc((0, 0, .008), (.3, .24, .016), B, .005, ton=nu(I, '#8f6d49'))
def salle(b, I):
    A, = pieces_de(b, I, 'potier'); S = Vie(I, b, A); r = I.r; X, Y, H = S.X, S.Y, S.H; A.zones = [rect(-2.15, -.65, -Y, -Y+1.3)]; A.cibles = [(-1.4, -Y+.8), (.9, -2.3), (-1.5, -.45), (.4, .4), (-1.0, 2.0), (1.9, .8)]
    coque(S, ('tomettes', '#8f7262', .16), TERRE_, '#5fa09c', {'v':'#d3967a', 'g':'#5fa09c', 'd':'#44709a', 'a':'#5fa09c'}, '#8a4a38', .8, '#5a3c2c', '#b08a62', (-1.6, 1.4), .95, 2, .18, solives=('#6a4a36', '#6a4a36', TURQ, '#6a4a36', CORAIL, '#6a4a36', '#6a4a36', SAFRAN))
    frises(S, 'avgd', .8, suite((D.rond(0, 0, .03, NACRE, 6), D.losange(.06, .06, SAFRAN), D.rond(0, 0, .03, TURQ, 6), D.losange(.06, .06, NACRE)), .1)); frises(S, 'avgd', .4, suite((D.spirale(.09, NACRE, 1.8, .016), D.tr(D.spirale(.09, SAFRAN, 1.8, .016), 0, 0, math.pi)), .27)); frises(S, 'avgd', 2.5, suite((D.vase(.2, NACRE, COBALT), D.tr(D.spirale(.06, CORAIL, 1.6, .014), 0, .09), D.vase(.17, SAFRAN, TERRE_), D.tr(D.spirale(.06, NACRE, 1.6, .014), 0, .09)), .34))
    # LA BOUTIQUE : le comptoir de mosaïque, l'arc-en-ciel de pots derrière, la tortue, les étals
    CX, CY = -1.85, -1.35; S.sol(comptoir_mosaique, CX, CY, 0, 2.75, .7, 1.0, 2.65, nom='comptoir'); hc = .962; S.sol(mur_arc_en_ciel, -2.05, .2, 0, 2.7, .36, 2.45, 2.62, dy=-.17, nom='arc en ciel'); S(dos, -2.05, .21, .003, 180, 2.55, 2.2, '#7a4632', ('bols', 'cruches', 'gres'), 6); S.occ += [('g', -1.75, -.95, 0, 1), ('g', -.2, .25, 0, 2.5)]
    for f, x, y, a, *k in ((poterie, -1.05, 0, 0, 4, COBALT, 1.5), (poterie, -.78, .1, 0, 7, CORAIL, 1.2), (O.balance, -.2, .02, 0, .44, .42, None) if False else (motte_p, -.25, 0, 0), (poterie, .35, -.02, 40, 6, TURQ, 1.25), (poterie, .62, .08, 0, 3, SAFRAN, 1.1), (poterie, .72, -.12, 0, 3, SAFRAN, 1.1), (poterie, .85, .06, 0, 3, SAFRAN, 1.1), (O.bougie, 1.1, 0, 0, .12, .02)): S(f, CX+x, CY+y, hc, a, *k)
    S.sol(tortue, 1.32, -1.12, -40, 1.25, 1.7, .5, .95, nom='tortue'); S.contre('a', 1.4, gradins_pots, 1.9, .66, 1.0, 1.85); S.contre('d', -2.05, gradins_pots, 1.5, .66, 1.0, 1.45, 3); S(medaillon, -1.4, -2.55 if False else -2.5, .003, 0, .62)
    # L'ATELIER : le tour, le séchoir, les bacs d'émail, la terre ; la mosaïque du soleil et celle du poisson
    S.sol(tour_potier, .55, 1.45, 15, 1.0, 1.35, 1.2, nom='tour', dy=.12); S.contre('d', .1, sechoir_pots, 1.5, .56, 2.05, 1.45, 2.0, .5); S.contre('d', 1.55, bacs_email, 1.4, .36, .45, centre=True) if False else S.sol(bacs_email, 1.75, 2.55, 12, 1.4, .36, .3, nom='bacs d email'); S.contre('d', 1.35, motte, .55, .5, .5, centre=True); S.contre('d', 2.0, motte, .55, .5, .5, centre=True) if False else None
    for t, f, l, hh, z in ((1.33, soleil_f, 1.25, 1.25, 1.55), (-1.33, poisson_f, 1.25, 1.0, 1.6)): S.acc('v', t, z, lambda I, f=f, l=l, hh=hh: (mosaique(I, l, hh, lambda x, q: f(x, q, l/hh), .046), [I.poutre((sx*(l/2+.02), -.012, -hh/2-.03), (sx*(l/2+.02), -.012, hh/2+.03), .05, .035, B, .01, ton=nu(I, TERRE_)) for sx in (-1, 1)], [I.poutre((-l/2-.03, -.012, sz*(hh/2+.02)), (l/2+.03, -.012, sz*(hh/2+.02)), .05, .035, B, .01, ton=nu(I, TERRE_)) for sz in (-1, 1)]), l+.14, hh/2+.08, hh/2+.08)
    S.contre('v', 1.33, lambda I: [pose(I, caisse_eclats, -.72+.48*i, 0, 0, c) for i, c in enumerate((TURQ, SAFRAN, CORAIL, COBALT))], 1.95, .4, .32, centre=True, n='caisses d eclats'); S.contre('v', -2.85, lit_u, 1.35, 2.05, 1.2, 1.25, 1.95, (TURQ, NACRE, CORAIL), centre=True, n='lit'); S.contre('v', -1.75, commode_u, .5, .42, .62, .46, .58, .38); S(O.lampe, -1.75, Y-.25, .605, 0)
    S.sol(table_mosaique, -1.05, 2.0 if False else 1.35, 0, 1.15, 1.15, .78, nom='table de mosaique'); [S(f, -1.05+x, 1.35+y, .748, a, *k) for f, x, y, a, *k in ((poterie, .1, .15, 0, 0, NACRE, 1.0), (O.chope, -.2, -.15, 60, 'creme', 'embleu', .036, .07), (O.pain, .15, -.2, 20), (caisse_eclats, -.18, .2, 10, CORAIL, .2, .16, .07))]; S.sol(O.chaise_u, -1.85, 1.25, 90 if False else -90, .46, .46, .95, nom='chaise'); S.contre('g', 1.0, evier_u, 1.0, .58, .95, .95, .54, .84)
    menage_u(S, 'd', 3.3); S.rideaux((NACRE, COBALT)); PT = [(poterie, .12, k, ARC[(k*5) % 12], .9) for k in range(8)]+[(D.pinceaux, .08, 7), (O.pot_plante, .13, .07, .1, 'terre', 'feuille', 'rouge_'), (caisse_eclats, .2, SAFRAN, .3, .22, .1), (D.pigment, .09, 'embleu', .06)]
    S.bords(('gres', 'bols', 'cruches', 'vides', 'boites'), PT, ('etagere', 'etagere', 'armoire'), ('table', 'coffre', 'banc', 'commode'), motif=D.spirale(.16, NACRE, 2, .02), cols=(TURQ, CORAIL, NACRE)); S.comble(('gres', 'bols', 'cruches', 'boites'), [(plat_mosaique, .46, .22, .22, (1.55, 1.85, 2.0), k) for k in range(7)], 28)
    S.milieu([(jarre, .55, .55, .8), (jarre, .5, .5, .75, COBALT, .85), (O.tonneau, .5, .5, .7, .22, .6, 'gris'), (O.tabouret_u, .36, .36, .48), (caisse_eclats, .48, .38, .31, MOUSSE)], .5); S.coins([(O.panier, .42, .42, .3, .18, .22, True, 'racine'), (jarre, .5, .5, .8, SAFRAN, .8), (O.seau, .34, .34, .3, .13, .24, True)])
    with I.obj('carillon'): [carillon(I, x, y, H-.29, k) for k, (x, y) in enumerate(((.6, -2.9), (-2.8, -2.3), (2.4, -.9)))]
    S.pend([(O.bouquet_pendu, .4, 'lavande', .34), (panier_pendu, .5, .14, .12), (panier_pendu, .5, .12, .1, 'racine')], 9); S(tapis_u, 1.9, .4 if False else -.35, .004, 90, .8, 1.2, (COBALT, NACRE, SAFRAN, CORAIL))
    for x, y, e in ((-2.7, -.65, 24), (-.9, -.55, 22), (1.4, -2.3, 26), (.6, 1.3, 28), (-2.0, 1.9, 22)): S.lampe(x, y, H-.29, e, .32, .1, c=W_)
    S.monte(1.3, Y-.9, 2.3, 9, W_); S.monte(-1.3, Y-.9, 2.3, 9, W_); S.monte(-1.4, -2.7, 2.2, 9, W_); S.jour(7); S.fini(); return [(p, e*.75, c) for p, e, c in S.lum], [A]
def jarre(I, c=TURQ, k=1.0): I.tour([(.13*k, .001), (.2*k, .2*k), (.24*k, .42*k), (.18*k, .62*k), (.12*k, .68*k), (.14*k, .74*k), (.115*k, .74*k), (.1*k, .66*k), (.003, .6*k)], 24, EM, ton=nu(I, c), irr=.02); I.tour([(.131*k, .0), (.17*k, .1*k), (.172*k, .13*k)], 24, MA, ton=nu(I, ARGILE)); [I.tube([(s*.16*k, 0, .62*k), (s*.23*k, 0, .58*k), (s*.235*k, 0, .48*k)], .018*k, EM, nu(I, c), 7, 2) for s in (-1, 1)]; [I.tube([(math.cos(a)*.243*k, math.sin(a)*.243*k, (.42+.03*math.sin(a*6))*k) for a in [i/40*tau for i in range(40)]], .008*k, EM, C[NACRE], 5, 0, True)]
@vive
def plat_mosaique(I, k=0, r=.19):
    """un plat cassé, recollé en mosaïque : un trophée"""
    with I.dans(T((0, -.02, 0)) @ R(math.pi/2, 4, 'X')): I.tour([(r*.6, 0), (r, .025), (r*1.02, .032), (r*.9, .028), (.003, .012)], 26, EM, ton=nu(I, ARC[(k*5+1) % 12])); n = 5; [I.ajoute([(math.cos(a)*q_, math.sin(a)*q_, .032+.002*j-(.016 if j < 3 else .008)+.012) for a, q_ in ((a0, r0), (a1, r0), (a1, r1), (a0, r1))], [[0, 1, 2, 3]], EM, nu(I, (ARC[(k*5+j*3) % 12], NACRE)[(i+j) % 2], .9, 1.1)) for j in range(n) for i in range(max(3, 4*(j+1))) for a0, a1, r0, r1 in (((i+.1)/max(3, 4*(j+1))*tau, (i+.9)/max(3, 4*(j+1))*tau, (j+.08)/n*r*.86, (j+.92)/n*r*.86),)]
def carillon(I, x, y, z, k=0):
    """un carillon d'éclats, qui tinte quand on ouvre la porte"""
    I.tube([(x, y, z), (x, y, z-.12)], .004, TI, C['lin_'], 4); I.tube([(x+math.cos(a)*.12, y+math.sin(a)*.12, z-.14) for a in [i/14*tau for i in range(14)]], .009, B, nu(I, 'miel'), 6, 0, True); [I.tube([(x, y, z-.05), (x+math.cos(a)*.12, y+math.sin(a)*.12, z-.14)], .003, TI, C['lin_'], 3) for a in (0, 2.1, 4.2)]
    for i in range(8): a = i/8*tau; px, py = x+math.cos(a)*.12, y+math.sin(a)*.12; L = .16+.07*((i*3+k) % 4); I.tube([(px, py, z-.14), (px, py, z-.14-L)], .0015, TI, C['lin_'], 3); [I.ajoute([(px+math.cos(q+j)*.028, py+math.sin(q+j)*.012, z-.14-L*t+math.sin(q+j)*.03) for q in (0, 1.6, 3.0, 4.6)], [[0, 1, 2, 3], [3, 2, 1, 0]], EM, nu(I, ARC[(i*5+j*2+k) % 12])) for j, t in enumerate((.5, 1.0))]
def gradins_pots(I, l=1.8, kk=0, h=.96, p=.6, n=3):
    """l'étal : trois marches couvertes, bols, cruches, vases"""
    hz = [h*.4+(h*.6)*j/(n-1) for j in range(n)]; pz = p/n
    for j in range(n): y = -p+pz*(j+.5); I.bloc((0, y, hz[j]/2), (l, pz-.004, hz[j]), B, .012, ton=nu(I, (TERRE_, '#8a5540', TERRE_)[j])); m = int((l-.1)/(.21, .2, .24)[j]); [pose(I, poterie, -l/2+.12+(l-.24)*i/(m-1), y, hz[j]+.001, ((1, 3), (5, 0), (7, 2, 4))[j][(i+kk) % (2 if j < 2 else 3)], ARC[(i*2+j*4+kk) % 12], (.95, .95, 1.1)[j], rz=u(I, 1)) for i in range(m)]
    for j in range(n):
        with I.dans(T((0, -p+pz*j-.001, hz[j]-.09 if j else hz[0]/2))): mosaique(I, l-.04, .13 if j else hz[0]-.06, lambda x, z, j=j: ((TURQ, NACRE), (SAFRAN, CORAIL), (COBALT, NACRE))[j][int((x*9+(z > 0)*1)+40) % 2], .055)
