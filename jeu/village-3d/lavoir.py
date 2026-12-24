"""LE LAVOIR (Romain, 24 décembre, 17 h 03 : « un lavoir correct avec tout l'équipement », « assez élaboré, sympa, toujours avec des matériaux rustiques », sur un sol plat).
Une terrasse de pierre au bord de la rivière ; une galerie de charpente sur trois côtés, ouverte sur l'eau ; la source dans son mur, le petit bassin où l'on rince, le grand où l'on lave, le trop-plein qui retombe dans la rivière.
Repère : le milieu de la terrasse ; z = 0 = le dallage ; -y = la rivière ; +x = l'amont."""
import math
from mathutils import Vector, Matrix
import objets as O, objets2 as O2, objets3 as O3, objets4 as O4, facades as FA
from objets import nu, u, C, B, ME, TI, P, MA, mel
T = Matrix.Translation; R = Matrix.Rotation; tau = math.tau
LX, LY = 14.4, 7.0          # la terrasse
GP = ('#a89a82', '#b9ab92', '#948872', '#a08d72', '#beb29b', '#8d8373')
GB = (-4.7, 2.25, -2.35, .35); PB = (2.75, 4.7, -2.05, .15)          # le grand bassin, le petit (x0, x1, y0, y1)
def mur_sec(I, M, L, z0, z1, relief=.05, pal=GP, gros=1.0, haut=None, mousse=0):
    """un mur de pierres sèches dans n'importe quel repère (-y = vers celui qui regarde)"""
    r = I.r; o = r.uniform(0, 90)
    class S_:
        pass
    S_.r = r; S_.ajoute = staticmethod(lambda vs, fs, mt, tn, li: I.ajoute([M @ Vector(v) for v in vs], fs, mt, tn, li))
    for xa, xb, za, zb in FA.empiler(r, -L/2, L/2, z0, z1, .058*gros, lambda: (r.choice((3, 4, 5, 6, 7, 8)), r.choice((2, 3, 3, 4, 5))), lambda x, z: not haut or haut(x) > z):
        c = C[r.choice(pal)]; q = r.uniform(.78, 1.1)*(r.uniform(.55, .75) if r.random() < .14 else 1); c = tuple(min(1, v*q) for v in c); c = mel(c, '#5f6b3f', mousse*max(0, 1-(za-z0)/1.2)*r.random()) if mousse else c; FA.une_pierre(S_, xa, xb, za, zb, 0, c, relief*r.uniform(.6, 1.1), o, .02, .32, .003, dedans=FA.au_milieu(lambda x, z: not haut or haut(x) > z, xa, xb, za, zb, -L/2, L/2, z0, z1))
def dalles(I, trous, x0, x1, y0, y1, z=0):
    """de grandes dalles usées, jamais deux pareilles, serrées"""
    M = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, z), (0, 0, 0, 1)))          # le plan du mur couché : x -> x, « haut » -> y, relief -> z
    r = I.r; o = r.uniform(0, 90); libre = lambda x, y: all(not (a < x < b and c < y < d) for a, b, c, d in trous)
    class S_: pass
    S_.r = r; S_.ajoute = staticmethod(lambda vs, fs, mt, tn, li: I.ajoute([(v[0], v[2], z-v[1]) for v in vs], [f[::-1] for f in fs], mt, tn, li))
    for xa, xb, ya, yb in FA.empiler(r, x0, x1, y0, y1, .12, lambda: (r.choice((4, 5, 6, 7, 8)), r.choice((3, 4, 5, 6))), libre): c = C[r.choice(GP)]; q = r.uniform(.72, 1.02); FA.une_pierre(S_, xa, xb, ya, yb, .0, tuple(v*q for v in c), .022*r.uniform(.6, 1.2), o, .03, .16, .006)
def margelle(I, x0, x1, y0, y1, h, l=.34, pentes=''):
    """les grosses pierres du bord ; du côté où l'on lave, elles penchent vers l'eau, creusées par les genoux et les battoirs"""
    r = I.r
    for c, a, b, fixe in (('a', x0-l, x1+l, y0-l/2), ('v', x0-l, x1+l, y1+l/2), ('g', y0, y1, x0-l/2), ('d', y0, y1, x1+l/2)):
        t = a
        while t < b-.05:
            e = min(r.uniform(.62, 1.05), b-t); e = b-t if b-t-e < .35 else e; m = t+e/2; pen = c in pentes; k = l*(1.35 if pen else 1); rot = {'a':(-.2, 0, 0), 'v':(.2, 0, 0), 'g':(0, -.2, 0), 'd':(0, .2, 0)}[c] if pen else (u(I, .012), u(I, .012), 0)
            dim = (e-.012, k, .26) if c in 'av' else (k, e-.012, .26); pos = (m, fixe+(-.04 if c == 'a' else .04)*pen, h-.12) if c in 'av' else (fixe+(-.04 if c == 'g' else .04)*pen, m, h-.12); I.bloc(pos, dim, P, .055, rot, ton=nu(I, r.choice(GP), .85, 1.08)); t += e
def bassin(I, x0, x1, y0, y1, h, fond, eau, l=.34, pentes=''):
    mur = lambda M, L: mur_sec(I, M, L, -.02, h-.2, .035, GP, .8, mousse=.7)
    for (cx, cy, a, L) in (((x0+x1)/2, y0-l+.05, 0, x1-x0+2*l-.1), ((x0+x1)/2, y1+l-.05, 180, x1-x0+2*l-.1), (x0-l+.05, (y0+y1)/2, -90, y1-y0+2*l-.1), (x1+l-.05, (y0+y1)/2, 90, y1-y0+2*l-.1)): mur(T((cx, cy, 0)) @ R(math.radians(a), 4, 'Z'), L)
    sombre = tuple(v*.72 for v in C['#8d8a74'])
    for (a, b, w) in (((x0, y0), (x1, y0), (0, 1)), ((x1, y0), (x1, y1), (-1, 0)), ((x1, y1), (x0, y1), (0, -1)), ((x0, y1), (x0, y0), (1, 0))):          # les parois sous l'eau
        L = math.dist(a, b); n = max(2, round(L/.45)); [I.bloc(((a[0]+(b[0]-a[0])*(i+.5)/n)-w[0]*.09, (a[1]+(b[1]-a[1])*(i+.5)/n)-w[1]*.09, (fond+h-.2)/2+q*.0), ((L/n-.01) if w[0] == 0 else .2, (L/n-.01) if w[1] == 0 else .2, h-.2-fond), P, .04, (u(I, .015), u(I, .015), 0), ton=nu(I, '#8f8a72', .7, .95)) for i in range(n) for q in (0,)]
    for dx, dy, sx, sy in ((0, y0-.24-(y0+y1)/2, x1-x0+.6, .12), (0, y1+.24-(y0+y1)/2, x1-x0+.6, .12), (x0-.24-(x0+x1)/2, 0, .12, y1-y0+.6), (x1+.24-(x0+x1)/2, 0, .12, y1-y0+.6)): I.bloc(((x0+x1)/2+dx, (y0+y1)/2+dy, (fond+h-.35)/2), (sx, sy, h-.35-fond), P, .001, ton=nu(I, '#4f4a3c'))
    I.bloc(((x0+x1)/2, (y0+y1)/2, fond-.17), (x1-x0+.5, y1-y0+.5, .1), P, .001, ton=nu(I, '#4f4a3c'))
    nx, ny = max(2, round((x1-x0)/.55)), max(2, round((y1-y0)/.5)); [I.bloc((x0+(x1-x0)*(i+.5)/nx+u(I, .02), y0+(y1-y0)*(j+.5)/ny+u(I, .02), fond-.08+u(I, .012)), ((x1-x0)/nx-.01, (y1-y0)/ny-.01, .16), P, .04, (0, 0, u(I, .03)), ton=nu(I, ('#a59f84', '#8f9078', '#b3a98c')[(i*3+j*5) % 3], .7, 1.0)) for i in range(nx) for j in range(ny)]
    margelle(I, x0, x1, y0, y1, h, l, pentes); I.ajoute([(x0-.02, y0-.02, eau), (x1+.02, y0-.02, eau), (x1+.02, y1+.02, eau), (x0-.02, y1+.02, eau)], [[0, 1, 2, 3]], 'Eau claire', (1, 1, 1))
def poteau(I, x, y, h, c='#8c6a4e'):
    I.bloc((x, y, .16), (.5, .5, .36), P, .07, (0, 0, u(I, .06)), haut=(.82, .82), ton=nu(I, '#a89a82')); O.poutre_tordue(I, (x, y, .32), (x, y, h), .23, .23, c, .6)
def aile(I, G, M, L, l, h, rise, nx, x_libre=(), c='#8c6a4e', c2='#6a4a33'):
    """un morceau de galerie : L de long (x), l de large (y), deux pans"""
    with I.dans(M):
        X = [-L/2+.3+(L-.6)*i/(nx-1) for i in range(nx)]
        for x in X:
            for s in (-1, 1):
                if (round(x, 1), s) in x_libre: continue
                poteau(I, x, s*(l/2-.3), h, c)
                for q in (-1, 1):
                    if -L/2 < x+q < L/2: I.tube([(x, s*(l/2-.3), h-.95), (x+q*.22, s*(l/2-.3), h-.42), (x+q*.8, s*(l/2-.3), h-.1)], [.07, .075, .06], B, nu(I, c2), 7, 4)
            O.poutre_tordue(I, (x, -l/2+.02, h+.1), (x, l/2-.02, h+.1), .2, .24, c2, .6); O.poutre_tordue(I, (x, 0, h+.1), (x, 0, h+rise-.05), .15, .15, c, .5); [O.poutre_tordue(I, (x, s*(l/2+.1), h-.06), (x, 0, h+rise-.12), .12, .14, c, .4) for s in (-1, 1)]
        [O.poutre_tordue(I, (-L/2, s*(l/2-.3), h), (L/2, s*(l/2-.3), h), .22, .22, c2, .6) for s in (-1, 1)]; O.poutre_tordue(I, (-L/2-.2, 0, h+rise-.06), (L/2+.2, 0, h+rise-.06), .15, .16, c2, .3)
    G.append((M, L, l, h, rise))
def toits(I, G):
    """les tuiles, une par une, un peu de travers"""
    for M, L, l, h, rise in G:
        with I.dans(M):
            for s in (-1, 1):
                ey = l/2+.42; k = rise/(l/2); ez = h+.1-.42*k; S = math.hypot(ey, rise+.42*k); a = math.atan2(rise+.42*k, ey); x0, x1 = -L/2-.28, L/2+.28
                I.ajoute([(x, s*y, z+dz) for x in (x0, x1) for dz in (0, .05) for y, z in ((ey, ez), (0, h+rise+.1))], [[0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5], [0, 2, 3, 1], [4, 5, 7, 6]], B, nu(I, '#4f3a2a')); n = max(3, round(S/.3))
                for r_ in range(n):
                    x = x0+(I.r.uniform(-.1, .1) if r_ % 2 else -.12); t = (r_+.5)/n
                    while x < x1-.02:
                        w = I.r.uniform(.2, .32); a0, b0 = max(x, x0), min(x+w, x1); x += w
                        if b0-a0 < .07: continue
                        y, z = ey*(1-t), ez+(rise+.42*k)*t; I.bloc(((a0+b0)/2, s*(y+.0), z+.1), (b0-a0-.01, S/n*1.42, .035), P, .012, (s*(-a+.07), u(I, .02), u(I, .03)), ton=nu(I, I.r.choice(('#a5603f', '#b5704a', '#94523a', '#a0614a', '#8a4f3c', '#9c6a4c')), .72, 1.05))
            m = max(3, round(L/.42)); [I.bloc((-L/2-.2+(L+.4)*(i+.5)/m, 0, h+rise+.17), ((L+.4)/m+.03, .3, .09), P, .04, (0, u(I, .03), u(I, .03)), haut=(1, .5), ton=nu(I, '#94523a', .8, 1.05)) for i in range(m)]
def linge_plie(I, n=4, l=.42, p=.3): [I.bloc((u(I, .012), u(I, .012), .028+.052*i), (l*I.r.uniform(.9, 1), p*I.r.uniform(.9, 1), .05), TI, .02, (0, 0, u(I, .06)), ton=nu(I, ('#d6ccb4', '#c9bb9b', '#b9ab8e', '#d9d0bd', '#a8b4b0')[(i*2+1) % 5])) for i in range(n)]
def drap_sur(I, x0, x1, y, z, L=.7, c='#d6ccb4'):
    f = I.r.uniform(0, 6)
    for s in (-1, 1): I.nappe(lambda a, b: (x0+(x1-x0)*a, y+s*(.055+.03*math.sin(a*14+f)*b+.05*b), z+.03-L*(1 if s < 0 else .7)*b), 18, 9, TI, lambda a, b: nu(I, c, .94, 1.04))
    I.nappe(lambda a, b: (x0+(x1-x0)*a, y+.055*math.cos(math.pi*b), z+.03+.045*math.sin(math.pi*b)), 18, 5, TI, nu(I, c))
def tas_mouille(I, r=.26, c='#b9b3a2'):
    for i in range(7): a = i*2.4; q = r*.55*math.sqrt(i/7); I.boule((math.cos(a)*q, math.sin(a)*q, .07+.05*(i % 3)), (r*I.r.uniform(.4, .6), r*I.r.uniform(.32, .5), r*.3), TI, 2, .22, ton=nu(I, c, .85, 1.08))
def battoir(I): I.bloc((0, 0, .02), (.15, .24, .032), B, .012, ton=nu(I, '#8f6d49')); I.tube([(0, .11, .02), (0, .2, .022), (0, .33, .024)], [.02, .016, .019], B, nu(I, '#8f6d49'), 8, 1)
def agenouilloir(I, k=0):
    """la caisse de la laveuse, garnie de paille : on se met à genoux dedans"""
    c = ('#8a6a4c', '#7a5c42', '#94765a')[k % 3]; I.bloc((0, 0, .02), (.56, .5, .03), B, .008, ton=nu(I, c)); [I.bloc((s*.27, .02, .15), (.03, .48, .27), B, .01, ton=nu(I, c)) for s in (-1, 1)]; I.bloc((0, .25, .19), (.56, .03, .35), B, .01, ton=nu(I, c)); O3.paille_sol(I, .46, .4, 60, .045)
def brosse_l(I): I.bloc((0, 0, .03), (.15, .055, .025), B, .01, ton=nu(I, '#a07f55')); [I.tube([(-.06+.02*i, u(I, .015), .02), (-.06+.02*i, u(I, .02), .0)], .004, MA, nu(I, '#c9b98a'), 4) for i in range(7)]
def savons(I): [I.bloc((-.1+.11*i, u(I, .03), .025), (.085, .055, .045), 'Cire', .012, (0, 0, u(I, .3)), ton=nu(I, ('#cdbb8a', '#b5a878', '#d9cba5')[i])) for i in range(3)]
def planche_cotes(I, h=.62): I.bloc((0, 0, h/2), (.34, .035, h), B, .01, (-.22, 0, 0), ton=nu(I, '#94765a')); [I.rond((-.13, -.035-.22*(.12+.045*i-h/2), .12+.045*i), (.13, -.035-.22*(.12+.045*i-h/2), .12+.045*i), .012, .012, 7, B, ton=nu(I, '#a98a62')) for i in range(9)]
def cuvier(I, r=.55, h=.82):
    """la grande cuve de la lessive à la cendre, sur ses trois pieds, son drap et son trou d'écoulement"""
    for a in (.6, 2.7, 4.8): I.bloc((math.cos(a)*r*.7, math.sin(a)*r*.7, .16), (.2, .2, .34), P, .05, (0, 0, a), ton=nu(I, '#a08f78'))
    with I.dans(T((0, 0, .32))): O2.tonneau_ouvert(I, r, h, (.32, .3, .26), 'chene')
    I.nappe(lambda a, b: (math.cos(a*tau)*(r*1.02+.035*b+.015*math.sin(a*40)*b), math.sin(a*tau)*(r*1.02+.035*b+.015*math.sin(a*40)*b), .32+h+.015-.26*b*(1+.25*math.sin(a*9))), 60, 6, TI, nu(I, '#d3c8ac')); I.tube([(0, -r*.95, .42), (0, -r-.14, .4)], .03, B, nu(I, '#7a5c42'), 8)
def foyer(I):
    """le chaudron où l'on chauffe l'eau : des pierres noircies, la crémaillère sur trois perches ; feu éteint"""
    [I.bloc((math.cos(a)*.5, math.sin(a)*.5, .08), (.2, .27, .22), P, .05, (0, 0, a+u(I, .1)), ton=nu(I, '#6f675c', .7, 1.0)) for a in [i/10*tau for i in range(10)]]; I.tour([(.42, .02), (.2, .05), (.003, .06)], 14, MA, ton=nu(I, '#4a453f')); [O3.pose(I, O.buche, u(I, .2), u(I, .2), .06+.05*i, .55, .05, 'brun') if hasattr(O3, 'pose') else None for i in range(3)]
    [O.poutre_tordue(I, (math.cos(a)*.75, math.sin(a)*.75, 0), (math.cos(a)*.04, math.sin(a)*.04, 1.95), .06, .06, '#5d4430', .6, 6, False) for a in (.4, 2.5, 4.6)]; I.tube([(0, 0, 1.85), (0, 0, 1.0)], .01, ME, C['fer'], 6); I.tour([(.003, .3), (.2, .31), (.33, .42), (.36, .6), (.31, .76), (.33, .8), (.35, .8), (.33, .76), (.3, .6), (.003, .62)], 22, ME, ton=nu(I, '#3f3b37')); I.tube([(math.cos(a)*.33, 0, .78+math.sin(a)*.26) for a in [i/12*math.pi for i in range(13)]], .013, ME, C['fer'], 6)
def lavoir(F):
    r = F.r; H = 2.55; tr = [(GB[0]-.3, GB[1]+.3, GB[2]-.3, GB[3]+.3), (PB[0]-.3, PB[1]+.3, PB[2]-.3, PB[3]+.3)]; pose = lambda f, x, y, a=0, *q, z=0, **k: _p(F, f, x, y, z, a, *q, **k)
    # la terrasse et ses murs jusque dans la rivière
    F.bloc((0, -LY/2+.4, -1.75), (LX-.3, .6, 3.3), P, .02, ton=nu(F, '#6f675a')); F.bloc((0, 0, -.2), (LX-.5, .01, .01), P, .001)
    dalles(F, tr, -LX/2, LX/2, -LY/2, LY/2); F.ajoute([(x, y, -.05) for x, y in ((-LX/2+.05, -LY/2+.05), (LX/2-.05, -LY/2+.05), (LX/2-.05, LY/2-.05), (-LX/2+.05, LY/2-.05))]+[(x, y, -.05) for a, b, c, d in tr for x, y in ()], [[0, 1, 2, 3]], 'Terre battue', .7) if False else None
    for x0, x1, y0, y1 in ((-LX/2+.03, LX/2-.03, -LY/2+.03, tr[0][2]), (-LX/2+.03, LX/2-.03, tr[0][3], LY/2-.03), (-LX/2+.03, tr[0][0], tr[0][2], tr[0][3]), (tr[0][1], tr[1][0], tr[0][2], tr[0][3]), (tr[1][1], LX/2-.03, tr[0][2], tr[0][3]), (tr[1][0], tr[1][1], tr[0][2], tr[1][2]), (tr[1][0], tr[1][1], tr[1][3], tr[0][3])): F.bloc(((x0+x1)/2, (y0+y1)/2, -.09), (x1-x0, y1-y0, .12), P, .001, ton=nu(F, '#6a5d49'))          # la terre des joints
    with F.obj('#quai'):
        mur_sec(F, T((0, -LY/2, 0)), LX, -3.3, -.02, .06, GP, 1.25, mousse=.9)
        for s in (-1, 1): mur_sec(F, T((s*LX/2, 0, 0)) @ R(s*math.pi/2, 4, 'Z'), LY, -3.2, -.02, .06, GP, 1.25, mousse=.7)
        n = 17; [F.bloc((-LX/2+(i+.5)*LX/n, -LY/2+.12, .03), (LX/n-.012, .46, .2), P, .055, (0, 0, u(F, .02)), ton=nu(F, r.choice(GP), .82, 1.05)) for i in range(n)]
        mur_sec(F, T((0, LY/2, 0)) @ R(math.pi, 4, 'Z'), LX, -.7, -.02, .05, GP, 1.1)
    with F.obj('bassins'):
        bassin(F, *GB, .5, -.42, .36, .34, 'av'); bassin(F, *PB, .66, -.2, .55, .32)
        F.bloc((2.5, -.95, .5), (.62, .42, .2), P, .04, (0, -.12, 0), ton=nu(F, '#a89a82')); F.nappe(lambda a, b: (2.72-.52*a-.05*a*a, -.95+(b-.5)*.24, .575+.02*math.sin(b*9+a*5)-.22*a**2.2), 10, 6, 'Jet', (1, 1, 1))          # l'eau passe d'un bassin à l'autre
    # la source : un mur de pierre, deux goulots taillés, une petite niche fleurie
    with F.obj('source'), F.dans(T((5.62, -.95, 0)) @ R(-math.pi/2, 4, 'Z')):
        mur_sec(F, T((0, -.24, 0)), 2.5, 0, 1.95, .05, GP, 1.0, haut=lambda x: 1.32+.6*math.sqrt(max(0, 1-(x/1.3)**2)), mousse=.8); mur_sec(F, T((0, .24, 0)) @ R(math.pi, 4, 'Z'), 2.5, 0, 1.95, .05, GP, 1.0, haut=lambda x: 1.32+.6*math.sqrt(max(0, 1-(x/1.3)**2)))
        m = 11; [F.bloc((-1.25+2.5*(i+.5)/m, 0, .66+.33*math.sqrt(max(0, 1-((-1.25+2.5*(i+.5)/m)/1.3)**2))), (2.5/m, .46, 1.3+.62*math.sqrt(max(0, 1-((-1.25+2.5*(i+.5)/m)/1.3)**2))), P, .01, ton=nu(F, '#6f675a')) for i in range(m)]; [F.bloc((x, 0, 1.36+.6*math.sqrt(max(0, 1-(x/1.3)**2))), (.3, .62, .13), P, .04, (0, -math.atan2(-x*.42, math.sqrt(max(.05, 1.69-x*x))) if False else math.atan(x*.36/math.sqrt(max(.12, 1.69-x*x))), 0), ton=nu(F, '#b3a58c')) for x in [-1.18+.262*i for i in range(10)]]
        for x in (-.45, .45): F.bloc((x, -.34, .98), (.26, .34, .24), P, .05, ton=nu(F, '#a08f78')); F.tube([(x, -.3, 1.0), (x, -.62, .98), (x, -.72, .95)], [.05, .05, .055], B, nu(F, '#5d4a36'), 10, 2); F.nappe(lambda a, b, x=x: (x+math.cos(b*tau)*(.032+.01*a+.006*math.sin(b*12+a*6)), -.72-.16*a+math.sin(b*tau)*.03, .945-.42*a**1.6), 12, 10, 'Jet', (1, 1, 1))
        F.bloc((0, -.29, 1.5), (.36, .06, .04), P, .012, ton=nu(F, '#b3a58c')); [F.boule((-.1+.05*i, -.33, 1.55+.02*(i % 2)), .024, 'Mat', 1, ton=nu(F, ('#c98a4a', '#b5603f', '#d9c27a')[i % 3])) for i in range(5)]
        F.tube([(-.2, .5, .9), (-.25, 1.2, .95)], .1, B, nu(F, '#6a5038'), 10)          # le tronc creusé qui amène l'eau de la colline
    # la galerie : au nord, à l'est, à l'ouest
    G = []; aile(F, G, T((0, LY/2-1.42, 0)), LX-.2, 2.7, H, 1.25, 6, ()); aile(F, G, T((-LX/2+1.42, -1.72, 0)) @ R(math.pi/2, 4, 'Z'), 3.5, 2.6, H, 1.2, 2, ()); aile(F, G, T((LX/2-1.42, -1.72, 0)) @ R(math.pi/2, 4, 'Z'), 3.5, 2.6, H, 1.2, 2, ())
    with F.obj('#tuiles'): toits(F, G)
    # au fond, un mur bas et des étagères ; l'entrée est au milieu, vers le chemin
    with F.obj('#mur bas'):
        for s in (-1, 1): mur_sec(F, T((s*4.45, LY/2-.16, 0)) @ R(math.pi, 4, 'Z'), 5.0, 0, .92, .045, GP, 1.0, mousse=.5); mur_sec(F, T((s*4.45, LY/2-.5, 0)), 5.0, 0, .92, .045, GP, 1.0, mousse=.5); F.bloc((s*4.45, LY/2-.33, .45), (4.95, .3, .86), P, .01, ton=nu(F, '#6f675a')); [F.bloc((s*4.45-2.5+5.0*(i+.5)/7, LY/2-.33, .96), (5.0/7-.012, .46, .12), P, .04, (0, 0, u(F, .02)), ton=nu(F, r.choice(GP), .9, 1.08)) for i in range(7)]
    # ce qu'il faut pour laver
    for k, (x, y, a) in enumerate(((-3.9, 1.02, 180), (-2.3, 1.05, 184), (-.6, 1.0, 176), (1.1, 1.04, 181), (-3.1, -3.02, 2), (-1.2, -3.0, -3), (.7, -3.04, 4))):
        pose(agenouilloir, x, y, a, k); s = 1 if y > 0 else -1; pose(battoir, x+.42, y-s*.33, 30*k, z=.5+.0) if k % 2 else pose(savons, x+.4, y-s*.36, 10*k, z=.5); k % 3 == 0 and pose(tas_mouille, x-.35, y-s*.34, 0, .2, ('#b9b3a2', '#a9b4b0', '#c2b79c')[k % 3], z=.5); k % 3 == 1 and pose(brosse_l, x-.3, y-s*.38, 40, z=.51)
    pose(O.panier, -4.55, 1.55, 0, .26, .26); pose(O.panier, .25, 1.7, 0, .28, .28); pose(linge_plie, .25, 1.7, 20, 4, .34, .28, z=.16); pose(O.panier, -1.45, 1.75, 0, .22, .22); pose(tas_mouille, -1.45, 1.75, 0, .17, z=.14); pose(planche_cotes, -5.2, .6, 80); pose(planche_cotes, 1.9, 1.25, 170)
    pose(O4.baquet, -5.5, -.55, 0, .42, .36, True); pose(O4.baquet, -5.35, -1.6, 0, .33, .32, True); pose(O.seau, 2.2, 1.5); pose(O.seau, 5.2, .75); pose(O.seau, -.4, 2.0, 0, .15, .26, False)
    pose(cuvier, 5.85, 1.75, 200); pose(foyer, 6.0, -2.75) if False else pose(foyer, 3.95, 1.9); pose(O4.bucher, 5.0, LY/2-.82, 180, 1.5, .8, .4, False); pose(O4.fagot, 6.55, .55, 90)
    pose(O.banc_u, -4.6, LY/2-.95, 180, 1.7, .46); pose(O.table_simple, -2.75, LY/2-1.05, 0, 1.5, .62, .8); pose(linge_plie, -3.15, LY/2-1.05, 4, 6, .44, .32, z=.8); pose(linge_plie, -2.55, LY/2-1.02, -8, 4, .4, .3, z=.8); pose(battoir, -2.15, LY/2-1.1, 70, z=.8)
    for x0, x1, c, L in ((-6.6, -5.75, '#d6ccb4', .85), (-5.6, -4.95, '#a9b4b0', .6), (4.75, 5.55, '#c9bb9b', .8)): drap_sur(F, x0, x1, 1.95 if x0 < 0 else 2.05, 1.92, L, c)          # les perches où le linge s'égoutte
    for a, b in (((-6.95, 1.95), (-3.6, 1.95)), ((4.3, 2.05), (6.95, 2.05))): F.tube([(a[0], a[1], 1.94), ((a[0]+b[0])/2, a[1], 1.9), (b[0], b[1], 1.94)], .028, B, nu(F, '#7a6249'), 8, 2); [F.tube([(x, a[1], 1.94), (x, a[1], H+.05)], .007, TI, nu(F, '#b9a47e'), 4) for x in (a[0]+.3, b[0]-.3)]
    for i, (x, w, c) in enumerate(((-3.1, 1.2, '#d9d0bd'), (-1.75, 1.0, '#c9bb9b'))): drap_sur(F, x, x+w, .18-2.9 if False else -LY/2+.42, 1.0, .75, c)
    with F.obj('chevalet'): [O.poutre_tordue(F, (x, -LY/2+.42+s*.28, .1), (x, -LY/2+.42-s*.04, 1.08), .06, .06, '#7a6249', .6, 5, False) for x in (-3.2, -.65) for s in (-1, 1)]; O.poutre_tordue(F, (-3.35, -LY/2+.42, 1.0), (-.5, -LY/2+.42, 1.0), .07, .07, '#8f6d49', .7, 6, False)
    pose(O.lanterne, -2.2, 1.0, 0, .3, .1, .5, z=H-.55) if False else None; pose(O.lanterne, 1.6, LY/2-.33, 0, .32, .1, z=1.02); pose(O2.balai, -6.85, 2.75, 0); pose(O.pot, -6.6, LY/2-.33, 0, .12, .2, 'gres', None, z=1.02); pose(O.sabots, .95, 1.75, 20)
    # l'escalier vers la rivière, l'anneau et la barque du passeur
    with F.obj('#marches du quai'): [F.bloc((4.6+.33*i, -LY/2-.42, -.17-.24*i-.6), (.36, .8, 1.2), P, .05, (0, 0, u(F, .02)), ton=nu(F, r.choice(GP), .7, .95)) for i in range(8)]; mur_sec(F, T((5.75, -LY/2-.8, 0)), 2.8, -3.2, 0, .04, GP, 1.1, haut=lambda x: -.05-.72*(x+1.4), mousse=.9)
    with F.obj('trop plein'): F.bloc((-5.6, -LY/2-.12, -.28), (.34, .6, .2), P, .04, ton=nu(F, '#8f8676')); F.nappe(lambda a, b: (-5.6+(b-.5)*.2*(1+.3*a), -LY/2-.38-.28*a, -.2-1.75*a**1.7+.01*math.sin(b*8+a*9)), 16, 6, 'Jet', (1, 1, 1)); [F.bloc((-5.6, GB[2]-.5-.38*i, .012), (.3, .36, .05), P, .02, ton=nu(F, '#7f776b')) for i in range(2)]
def _p(F, f, x, y, z, a, *q, **k):
    with F.obj(f.__name__.replace('_u', '')), F.dans(T((x, y, z)) @ R(math.radians(a), 4, 'Z')): f(F, *q, **k)
