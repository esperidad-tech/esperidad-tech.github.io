"""LE CLOCHER (Romain, 24 décembre : « faire en sorte qu'on puisse monter au clocher, il va y avoir une scène là, donc agrandir la salle du clocher »).
Une tour de pierre, un escalier de bois qui tourne le long des murs, et tout en haut une grande salle de charpente, plus large que la tour, ouverte sur tout le village : la Grosse Marie dans son cadre de poutres, une corde de chaque côté.
Repère : la tour, z = 0 au sol de l'église, la porte vers -y."""
import math
from mathutils import Vector, Matrix
import objets as O, objets2 as O2, objets3 as O3, facades as FA, roues
from objets import nu, u, C, B, ME, TI, P, MA, mel
T = Matrix.Translation; R = Matrix.Rotation; tau = math.tau
H1, H2, TI_, TC = 4.755, 10.3, 4.3, 7.8          # le plancher d'Anselme, celui des cloches ; largeur du dedans de la tour ; largeur de la salle des cloches
ZP = H2+3.75          # le dessous du toit
L1, L2 = 3.5, H1+2.76          # les deux petits paliers
VOL = [((-1.70, -2.02, 0), (-1.70, 1.25, L1)), ((-1.2, 1.70, L1), (.55, 1.70, H1)), ((1.70, 1.2, H1), (1.70, -1.25, L2)), ((1.22, -1.70, L2), (-1.42, -1.70, H2))]
TR1 = [(-2.15, -1.2, .35, 2.15), (-1.2, .55, 1.24, 2.15)]; TR2 = [(-1.42, .8, -2.15, -1.24)]
CHEM = [(-1.70, -2.05, 0), (-1.70, 1.25, L1), (-1.70, 1.70, L1), (-1.2, 1.70, L1), (.55, 1.70, H1), (1.70, 1.70, H1), (1.70, 1.2, H1), (1.70, -1.25, L2), (1.70, -1.70, L2), (1.22, -1.70, L2), (-1.42, -1.70, H2), (-1.85, -1.70, H2)]
def volee(I, a, b, larg=.88, rampe=0, c='#94705a', c2='#6a4630'):
    """un escalier de meunier : deux limons ployés, des marches creusées par les pas, une main courante du côté du vide (rampe = -1, 0 ou 1)"""
    a, b = Vector(a), Vector(b); d = Vector((b.x-a.x, b.y-a.y, 0)); L = d.length; d /= L; k = Vector((-d.y, d.x, 0)); hh = b.z-a.z; n = max(3, round(hh/.205)); an = math.atan2(d.y, d.x)
    for s in (-1, 1): e = k*s*(larg/2-.035); O.poutre_tordue(I, a+e+Vector((0, 0, .05))-d*.05, b+e+Vector((0, 0, -.1))+d*.02, .07, .24, c2, .5, 6, False)
    for i in range(n-1): z = a.z+hh*(i+1)/n; q = a+d*(L*(i+.5)/(n-1)); I.bloc((q.x, q.y, z-.025), (L/(n-1)+.07, larg-.09, .05), B, .014, (u(I, .008), 0, an+u(I, .012)), ton=nu(I, c, .85, 1.12))
    if rampe:
        e = k*rampe*(larg/2-.02); m = max(2, round(L/1.1)); H_ = .92
        for i in range(m+1): q = a+(b-a)*(i/m)+e; O.poutre_tordue(I, q+Vector((0, 0, -.02)), q+Vector((0, 0, H_)), .065, .065, c2, .5, 5, False)
        O.poutre_tordue(I, a+e+Vector((0, 0, H_))-d*.08, b+e+Vector((0, 0, H_))+d*.08, .08, .07, c, .6, 5, False); O.poutre_tordue(I, a+e+Vector((0, 0, H_*.52)), b+e+Vector((0, 0, H_*.52)), .05, .045, c2, .6, 5, False)
def garde(I, pts, c='#94705a', c2='#6a4630', h=.95):
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); m = max(1, round((b-a).length/.95)); [O.poutre_tordue(I, a+(b-a)*(i/m), a+(b-a)*(i/m)+Vector((0, 0, h)), .07, .07, c2, .5, 5, False) for i in range(m+1)]; [O.poutre_tordue(I, a+Vector((0, 0, z)), b+Vector((0, 0, z)), .075, .06, c, .6, 5, False) for z in (h, h*.5)]
def plancher(I, x0, x1, y0, y1, z, trous=(), c='#94705a', c2='#6a4630', solives=True, dessous=True):
    """des planches de toutes les largeurs, trouées là où passe l'escalier"""
    y = y0
    while y < y1-.01:
        h = min(I.r.uniform(.17, .28), y1-y); h = y1-y if y1-y-h < .09 else h; S = [(x0, x1)]
        for a, b, c_, d in trous:
            if y+h > c_+.01 and y < d-.01: S = [q for p0, p1 in S for q in ((p0, min(p1, a)), (max(p0, b), p1)) if q[1]-q[0] > .05]
        for p0, p1 in S:
            x = p0
            while x < p1-.02: l = min(I.r.uniform(1.8, 3.2), p1-x); l = p1-x if p1-x-l < .5 else l; I.bloc((x+l/2, y+h/2, z-.03+u(I, .003)), (l-.006, h-.005, .06), B, .008, ton=nu(I, c, .8, 1.12)); x += l
        y += h
    if dessous:
        for (a, b, c_, d) in [(x0, x1, y0, y1)]:
            ys = sorted({c_, d} | {t for q in trous for t in q[2:]}); 
            for p, q in zip(ys, ys[1:]):
                S = [(a, b)]
                for t in trous:
                    if t[2] < (p+q)/2 < t[3]: S = [w for p0, p1 in S for w in ((p0, min(p1, t[0])), (max(p0, t[1]), p1)) if w[1]-w[0] > .05]
                [I.bloc(((p0+p1)/2, (p+q)/2, z-.075), (p1-p0, q-p, .02), B, .001, ton=nu(I, '#3a2a20')) for p0, p1 in S]
    if solives:
        n = max(3, round((y1-y0)/.8))
        for i in range(n):
            y = y0+.12+(y1-y0-.24)*i/(n-1); S = [(x0, x1)]
            for a, b, c_, d in trous:
                if c_-.08 < y < d+.08: S = [q for p0, p1 in S for q in ((p0, min(p1, a-.06)), (max(p0, b+.06), p1)) if q[1]-q[0] > .15]
            [O.poutre_tordue(I, (p0, y, z-.17), (p1, y, z-.17), .14, .18, c2, .5) for p0, p1 in S]
        libre = lambda x, y: not any(t[0]-.02 < x < t[1]+.02 and t[2]-.02 < y < t[3]+.02 for t in trous)
        for a, b, c_, d in trous: [O.poutre_tordue(I, (max(x0, a-.06), yy, z-.17), (min(x1, b+.06), yy, z-.17), .12, .18, c2, .4) for yy in (c_-.06, d+.06) if y0+.1 < yy < y1-.1 and libre((a+b)/2, yy)]; [O.poutre_tordue(I, (xx, max(y0, c_), z-.17), (xx, min(y1, d), z-.17), .12, .18, c2, .4) for xx in (a-.06, b+.06) if x0+.1 < xx < x1-.1 and libre(xx, max(y0, c_)+.15) and libre(xx, min(y1, d)-.15)]
def cloche(I, k=1.0, c='laiton', rub='#8f3340', noms=True):
    """une vraie cloche : cerveau, robe, pince, ses anses, son battant ; z = 0 en haut des anses"""
    z = -1.12*k; pr = [(.62, 0), (.635, .035), (.6, .09), (.52, .2), (.45, .36), (.405, .55), (.375, .74), (.34, .84), (.24, .905), (.1, .935), (.003, .94)]; I.tour([(a*k, b*k) for a, b in pr], 40, ME, (0, 0, z), ton=nu(I, c)); I.tour([(.585*k, .004*k), (.49*k, .2*k), (.41*k, .37*k), (.36*k, .56*k), (.32*k, .78*k), (.003, .85*k)], 32, ME, (0, 0, z), ton=nu(I, c, .42, .5)); I.tour([(.62*k, 0), (.585*k, .004*k)], 40, ME, (0, 0, z), ton=nu(I, c, .7, .8))
    [I.tube([(math.cos(a)*q*k, math.sin(a)*q*k, z+zz*k) for a in [i/48*tau for i in range(48)]], e*k, ME, nu(I, c, .85, .95), 7, 0, True) for zz, q, e in ((.115, .585, .011), (.15, .56, .007), (.6, .4, .008), (.635, .396, .012), (.67, .39, .008), (.8, .362, .007))]
    [I.tube([(math.cos(a)*.05*k, math.sin(a)*.05*k, z+.9*k), (math.cos(a)*.15*k, math.sin(a)*.15*k, z+1.0*k), (math.cos(a)*.1*k, math.sin(a)*.1*k, z+1.1*k), (0, 0, z+1.12*k)], .032*k, ME, nu(I, c), 8, 3) for a in [i/6*tau for i in range(6)]]
    import vie, salle_eglise as SE
    for i in range(12): a = i/12*tau; vie.V_.pose_dessin(I, vie.D.etoile(.05*k, c if i % 2 else '#f1e6cf', 5), 0, T((math.cos(a)*.424*k, math.sin(a)*.424*k, z+.47*k)) @ R(a+math.pi/2, 4, 'Z') @ R(-.2, 4, 'X'), .004*k)
    I.tube([(0, 0, z+.86*k), (.02*k, 0, z+.4*k), (.0, 0, z+.03*k)], [.022*k, .026*k, .034*k], ME, C['fer'], 9, 2); I.boule((0, 0, z-.0*k), .085*k, ME, 3, ton=nu(I, 'fer')); I.tube([(0, 0, z-.06*k), (0, 0, z-.17*k)], [.03*k, .018*k], ME, C['fer'], 8)
def corde(I, x, y, z0, z1, c='#8f3340'):
    """la corde, sa grosse poignée de laine, le nœud du bout"""
    I.tube([(x, y, z1), (x+.01, y, (z0+z1)/2), (x, y, z0+.25), (x+.03, y-.02, z0)], .017, TI, nu(I, '#b9a47e'), 7, 3); [I.boule((x, y, z0+.75+.058*j), (.042-.012*abs(j-6)/6, .042-.012*abs(j-6)/6, .035), TI, 1, ton=nu(I, c if j % 4 < 2 else '#e6dcc4')) for j in range(13)]; I.boule((x+.03, y-.02, z0-.02), .045, TI, 2, ton=nu(I, '#b9a47e'))
def chambre(F, b):
    """la salle des cloches, dans la charpente"""
    r = F.r; c, c2, gr = '#8c6a4e', '#6a4a33', '#94785a'; h = TC/2; X = [-h+.16, -1.3, 1.3, h-.16]
    with F.obj('#salle des cloches'):
        plancher(F, -h, h, -h, h, H2, TR2, gr, c2)
        for q in range(4):          # les grandes consoles qui portent la salle, et la sablière
            with F.dans(R(q*math.pi/2, 4, 'Z')):
                O.poutre_tordue(F, (-h-.1, -h+.12, H2-.3), (h+.1, -h+.12, H2-.3), .3, .32, c2, .5); O.poutre_tordue(F, (-h+.1, -h+.1, H2+.06), (h-.1, -h+.1, H2+.06), .2, .16, c2, .4)
                for x in ((-2.45, -.85, .85, 2.45) if q != 2 else (-2.5, 2.5)):
                    F.tube([(x, -2.62, H2-1.75), (x, -2.85, H2-1.15), (x, -3.3, H2-.68), (x, -h+.1, H2-.42)], [.13, .14, .13, .11], B, nu(F, c2), 8, 4); O.poutre_tordue(F, (x, -2.4, H2-.32), (x, -h-.12, H2-.32), .2, .22, c, .4)
                # les poteaux, les arcs, le garde-corps de planches
                for i, x in enumerate(X[:-1]): O.poutre_tordue(F, (x, -h+.16, H2), (x, -h+.16, ZP), .24 if i else .28, .24 if i else .28, c, .5)
                O.poutre_tordue(F, (-h-.05, -h+.16, ZP+.08), (h+.05, -h+.16, ZP+.08), .28, .28, c2, .4)
                for x0, x1 in zip(X, X[1:]):
                    m, l = (x0+x1)/2, (x1-x0)/2-.1; za = ZP-1.15
                    F.tube([(m-l*math.cos(a), -h+.16, za+math.sin(a)*1.05) for a in [i/14*math.pi for i in range(15)]], [.085]*15, B, nu(F, c), 8, 1)          # un arc de bois cintré
                    x = x0+.12
                    while x < x1-.16: w = min(r.uniform(.15, .26), x1-.12-x); F.bloc((x+w/2, -h+.1+r.uniform(0, .02), H2+.5+r.uniform(-.02, .02)), (w-.012, .045, .98), B, .012, (0, u(F, .008), 0), ton=nu(F, gr, .78, 1.12)); x += w
                    O.poutre_tordue(F, (x0, -h+.13, H2+1.03), (x1, -h+.13, H2+1.03), .16, .1, c, .4); O.poutre_tordue(F, (x0, -h+.18, H2+.3), (x1, -h+.18, H2+.3), .08, .1, c2, .4)
    garde(F, [(-1.42, -1.16, H2), (.88, -1.16, H2), (.88, -2.23, H2), (-1.42, -2.23, H2)])          # autour du trou de l'escalier (on sort par la gauche)
    with F.obj('#charpente du clocher'):
        for s in (-1, 1): O.poutre_tordue(F, (-h+.1, s*1.9, ZP+.12), (h-.1, s*1.9, ZP+.12), .22, .24, c2, .5); O.poutre_tordue(F, (s*2.75, -h+.1, ZP+.34), (s*2.75, h-.1, ZP+.34), .2, .22, c2, .5)
        [O.poutre_tordue(F, (sx*(h-.05), sy*(h-.05), ZP+.2), (sx*.12, sy*.12, ZP+6.1), .2, .22, c2, .4) for sx in (-1, 1) for sy in (-1, 1)]; O.poutre_tordue(F, (0, 0, ZP+2.2), (0, 0, ZP+6.2), .2, .2, c2, .4); [O.poutre_tordue(F, (-1.95, 0, ZP+2.55), (1.95, 0, ZP+2.55), .18, .2, c2, .4), O.poutre_tordue(F, (0, -1.95, ZP+2.75), (0, 1.95, ZP+2.75), .18, .2, c2, .4)]
    # le beffroi : deux chevalets, et la Grosse Marie dedans
    yb = .85; za = H2+2.92; k = 1.42
    with F.obj('beffroi'):
        for s in (-1, 1):
            x = s*1.62; O.poutre_tordue(F, (x, yb-1.25, H2+.12), (x, yb+1.25, H2+.12), .26, .24, c2, .3); [O.poutre_tordue(F, (x, yb+q*1.1, H2+.2), (x, yb+q*.2, za-.16), .2, .2, c, .5) for q in (-1, 1)]; O.poutre_tordue(F, (x, yb-.62, H2+1.55), (x, yb+.62, H2+1.55), .18, .16, c2, .3); F.bloc((x, yb, za-.12), (.28, .62, .26), B, .03, ton=nu(F, c)); F.bloc((x, yb, za+.04), (.16, .2, .1), ME, .02, ton=C['fer'])
            [F.rond((x-.15, yb+q*1.0, H2+.3+j*.0), (x+.15, yb+q*1.0, H2+.3), .025, .025, 8, B, ton=nu(F, gr)) for q in (-1, 1) for j in (0,)]
        for q in (-1, 1): O.poutre_tordue(F, (-1.75, yb+q*1.18, H2+.14), (1.75, yb+q*1.18, H2+.14), .22, .22, c2, .4); [O.poutre_tordue(F, (s*1.6, yb+q*1.1, H2+.75), (s*.75, yb+q*1.17, H2+.2), .13, .13, c, .4) for s in (-1, 1)]
        O.poutre_tordue(F, (-1.5, yb, za+.14), (1.5, yb, za+.14), .34, .38, c, .3); [F.rond((s*1.45, yb, za+.05), (s*1.72, yb, za+.05), .05, .045, 12, ME, ton=C['fer']) for s in (-1, 1)]; [F.bloc((s*.2, yb, za+.13), (.07, .42, .46), ME, .012, ton=C['fer']) for s in (-1, 1)]
        for s in (-1, 1):          # une grande roue de chaque côté, sa corde dans la gorge
            with F.dans(T((s*1.22, yb, za+.05)) @ R(math.pi/2, 4, 'Z')): roues.roue(F, .92, 'miel', 8, .05, False); F.tube([(math.cos(a)*.965, 0, math.sin(a)*.965) for a in [i/24*math.pi+math.pi*.0 for i in range(25)]], .016, TI, nu(F, '#b9a47e'), 6)
    with F.obj('Grosse Marie'), F.dans(T((0, yb, za-.02))): cloche(F, k, 'laiton', '#8f3340')
    for s, cc in ((-1, '#8f3340'), (1, '#4f7fa5')):
        with F.obj('corde de la Grosse Marie'): corde(F, s*1.22, yb-.965, H2+.42, za+.05, cc)
    for s, kk, cc in ((-1, .62, 'cuivre'), (1, .5, '#c9a86a')):          # ses deux filles, au fond
        with F.obj('petite cloche'), F.dans(T((s*2.75, 2.35, ZP+.2))): cloche(F, kk, cc, '#4f7f68')
        with F.obj('petite cloche'): corde(F, s*2.75+.05, 2.0, H2+1.0, ZP+.12, '#4f7f68')
    # ce que le sonneur a monté là-haut
    pose = lambda f, x, y, a=0, *q, z=H2, **k_: _pose(F, f, x, y, z, a, *q, **k_)
    pose(O.banc_u, -1.9, 3.1, 180, 1.7, .46); pose(O.tabouret_u if hasattr(O, 'tabouret_u') else O.banc_u, 3.0, -.4, 30, *(() if hasattr(O, 'tabouret_u') else (.5, .46))); pose(O2.balai, -3.35, -3.25, 20); pose(O.seau, 3.25, 1.1, 0, .15, .26, False); pose(O.panier, -3.2, 1.3, 40, .19, .2); pose(O.lanterne, -3.3, 2.6, 0, .3, .1)
    for x, y, n in ((3.15, -3.1, 6), (2.7, -3.25, 4)):
        with F.obj('rouleau de corde'): [F.tube([(x+math.cos(a)*(.2-.008*j), y+math.sin(a)*(.2-.008*j), H2+.025+.036*j) for a in [i/20*tau for i in range(20)]], .018, TI, nu(F, '#b9a47e'), 6, 0, True) for j in range(n)]
    for i, (x, y, kk, cc) in enumerate(((-3.1, -.5, .34, 'cuivre'), (-2.7, -.85, .22, 'laiton'), (-3.3, -1.05, .16, '#9aa5a8'))):
        with F.obj('cloche posee'), F.dans(T((x, y, H2+1.12*kk+.002))): cloche(F, kk, cc)
    with F.obj('caisse du sonneur'):
        F.bloc((3.2, 2.9, H2+.24), (.72, .56, .46), B, .012, (0, 0, .1), ton=nu(F, gr)); [F.bloc((3.2+d, 2.9, H2+z), (.05 if e else .76, .6, .5 if e else .05), B, .01, (0, 0, .1), ton=nu(F, c2)) for d, z, e in ((-.33, .24, 1), (.33, .24, 1), (0, .47, 0))]
    with F.obj('planche au clou'): F.bloc((-1.62, yb-.72, H2+1.62), (.34, .05, .24), B, .012, (0, .03, 0), ton=nu(F, gr)); F.tube([(-1.62, yb-.74, H2+1.66), (-1.62, yb-.83, H2+1.67)], .009, ME, C['fer'], 6)          # le clou près de la corde
    with F.obj('nid'): [F.tube([(2.75+math.cos(a)*.13+u(F, .02), -2.9+math.sin(a)*.13+u(F, .02), ZP+.46+u(F, .03)), (2.75+math.cos(a+.9)*.14, -2.9+math.sin(a+.9)*.14, ZP+.47+u(F, .03))], .006, B, nu(F, '#7a6249'), 4) for a in [i*.41 for i in range(46)]]; [F.boule((2.75+x, -2.9+y, ZP+.5), (.022, .022, .028), B, 2, ton=nu(F, '#cfe0dc')) for x, y in ((0, 0), (.04, .02), (-.02, .04))]
def _pose(F, f, x, y, z, a, *q, **k):
    with F.obj(f.__name__.replace('_u', '')), F.dans(T((x, y, z)) @ R(math.radians(a), 4, 'Z')): f(F, *q, **k)
def fleche(G):
    """le toit : quatre pans qui s'évasent en bas, couverts de bardeaux, et le coq"""
    h = TC/2; PR = [(h+.62, ZP-.12), (h-.72, ZP+1.02), (.03, ZP+7.1)]
    for q in range(4):
        with G.dans(R(q*math.pi/2, 4, 'Z')):
            for (r0, z0), (r1, z1) in zip(PR, PR[1:]):
                L = math.hypot(r0-r1, z1-z0); an = math.atan2(z1-z0, r0-r1); n = max(2, round(L/.46)); e = .09; dx, dz = math.sin(an)*e, math.cos(an)*e
                G.ajoute([(-r0, -r0, z0), (r0, -r0, z0), (r1, -r1, z1), (-r1, -r1, z1), (-r0, -r0-dx, z0+dz), (r0, -r0-dx, z0+dz), (r1, -r1-dx, z1+dz), (-r1, -r1-dx, z1+dz)], [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [3, 0, 4, 7]], 'Bois', .62)
                for k in range(n):
                    t = (k+.42)/n; rr = r0+(r1-r0)*(k/n); l = 2*rr+.02; m = max(1, round(l/.36)); X = [(-l/2+l*i/m+(G.r.uniform(-.05, .05) if 0 < i < m else 0)) for i in range(m+1)]
                    for a, b in zip(X, X[1:]): G.plaque(T(((a+b)/2, -(r0+(r1-r0)*t)-dx-.035, z0+(z1-z0)*t+dz+.02)) @ R(an-.09, 4, 'X') @ R(G.r.uniform(-.03, .03), 4, 'Z'), (b-a)-.012, L/n*1.32+G.r.uniform(-.04, .04), .05, 'Bois clair', G.ton(.52, .86))
            [G.bloc((0, 0, 0), (.01, .01, .01), 'Bois', .001)] if False else None
            for (r0, z0), (r1, z1) in zip(PR, PR[1:]):          # les arêtiers
                n = max(2, round(math.dist((r0, z0), (r1, z1))*1.2/.42))
                for k in range(n): p, s = [Vector((-(r0+(r1-r0)*t)-.03, -(r0+(r1-r0)*t)-.03, z0+(z1-z0)*t+.1)) for t in (k/n, min(1, (k+1.18)/n))]; G.poutre(p, s, .17, .1, 'Bois clair', .03, ton=G.ton(.5, .75))
    G.poutre((0, 0, ZP+6.9), (0, 0, ZP+8.4), .07, .07, 'Metal', .01); G.boule((0, 0, ZP+7.25), .13, 'Metal', 2)
    with G.obj('#coq du clocher'), G.dans(T((0, 0, ZP+7.45))): O2.girouette(G, 1.35)
def dedans(I):
    """les escaliers dans la tour"""
    with I.obj('#escalier du clocher'):
        volee(I, *VOL[0], rampe=-1); volee(I, *VOL[1], rampe=-1); volee(I, *VOL[2], rampe=-1); volee(I, *VOL[3], rampe=-1)
        for x0, x1, y0, y1, z in ((-2.15, -1.2, 1.25, 2.15, L1), (1.22, 2.15, -2.15, -1.25, L2)): plancher(I, x0, x1, y0, y1, z, (), solives=False); [O.poutre_tordue(I, (x0, yy, z-.14), (x1, yy, z-.14), .12, .14, '#6a4630', .4, 5, False) for yy in (y0+.08, y1-.08)]; [O.poutre_tordue(I, (x, y, z-.2), (x+(sx)*.55, y, z-.85), .1, .1, '#6a4630', .4, 5, False) for x, sx in (((x1-.05), -1),) for y in (y0+.1, y1-.1)] if z < 4 else [O.poutre_tordue(I, (x0+.05, y, z-.2), (x0+.65, y, z-.85), .1, .1, '#6a4630', .4, 5, False) for y in (y0+.1, y1-.1)]
        garde(I, [(-1.22, 1.24, L1), (-1.22, 1.24, L1)]) if False else None
    with I.obj('#plancher du clocher'): plancher(I, -2.15, 2.15, -2.15, 2.15, H1, TR1)
    with I.obj('#rampes du clocher'): garde(I, [(-2.1, .29, H1), (-1.14, .29, H1), (-1.14, 1.18, H1), (.52, 1.18, H1)])
