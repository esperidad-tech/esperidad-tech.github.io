"""La grosse pierre taillée à la main : des blocs bombés aux bords ronds, des murs par assises, des arcs, des voûtes à nervures, des dalles usées, une rigole.
Sert à la crypte, et servira à tout ce qui est sous le village. Repère d'un mur : x le long du mur, z en haut, -y vers la salle."""
import math, random
import numpy as np
from mathutils import Matrix, Vector, noise
from scipy.spatial import Voronoi
from shapely.geometry import Polygon, Point, LineString
from shapely.prepared import prep
import peinture
from objets import C, nu, mel, u, P, MA, LI
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
PM = 'Pierre mouillee'; peinture.SURF[PM] = ('pierre', .2, 0, .8, (1.1, 1.1))
SABLE = ('#a88c69', '#977d5e', '#b29a7a', '#86725b', '#9d8b74', '#8c7d69', '#a78a6e', '#9a7a5c', '#a39a88')
def ns(x, y, z): return noise.noise(Vector((x, y, z)))
def teinte(I, z=9, froid=0.0, mousse=.35, pal=SABLE):
    """la couleur d'une pierre : sable, un peu grise, verdie en bas là où l'eau passe"""
    k = nu(I, I.r.choice(pal), .62, 1.12); k = mel(k, '#77726c', froid*I.r.uniform(.5, 1)); return mel(k, '#5c6a3c', mousse*max(0, 1-z/.7)*I.r.uniform(.0, 1)) if z < .7 else k
def pierre(I, M, l, e, h, r=.07, ton=None, dos=True, mat=P, bosse=1.0, use=1.0):
    """un bloc bombé, aux arêtes rondes et usées, jamais deux fois le même ; dos=False : la face cachée (+y) n'est pas faite"""
    H = (l/2, e/2, h/2); r = min(r, *(q*.92 for q in H)); o = (I.r2.random()*90, I.r2.random()*90, I.r2.random()*90); A = []
    for q in H: k = [-q, -q+r*.42, -q+r]; mi = [0] if q-r > .16 else []; mi = [-(q-r)*.36, (q-r)*.36] if q-r > .36 else mi; A.append(k+mi+[-v for v in k[::-1]])
    am = min(.034, .05*min(l, h))*use; bo = .055*min(l, h)*bosse; s1, s2, s3 = (I.r.uniform(-.05, .05) for _ in range(3)); ix, vs = {}, []; n = [len(a) for a in A]
    def v(i, j, k):
        if (i, j, k) not in ix:
            p = Vector((A[0][i], A[1][j], A[2][k])); q = Vector([max(-(H[a]-r), min(H[a]-r, p[a])) for a in range(3)]); d = p-q; N = d.normalized() if d.length > 1e-6 else Vector((0, -1, 0)); p = q+N*r
            X, Y, Z = (p[a]/H[a] for a in range(3)); g = ns(p.x*2.1+o[0], p.y*2.1+o[1], p.z*2.1+o[2])*am*1.5+ns(p.x*6+o[1], p.y*6+o[2], p.z*6+o[0])*am*.6
            p = p+N*(g+bo*(1-X*X)*(1-Z*Z)*(abs(N.y) > .5)+bo*.5*(1-X*X)*(1-Y*Y)*(abs(N.z) > .5)); p = Vector((p.x*(1+s1*Z), p.y, p.z*(1+s2*X))); ix[i, j, k] = len(vs); vs.append(M @ p)
        return ix[i, j, k]
    f = []
    for a in range(3):
        b, c = [q for q in range(3) if q != a]
        for s in (0, n[a]-1):
            if a == 1 and s and not dos: continue
            for i in range(n[b]-1):
                for j in range(n[c]-1):
                    L = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)): t = [0, 0, 0]; t[a] = s; t[b] = i+di; t[c] = j+dj; L.append(v(*t))
                    f.append(L)
    t = teinte(I) if ton is None else (C[ton] if isinstance(ton, str) else ton); tn = [tuple(min(1, q*k) for q in t) for k in [1+.1*ns(i*.31+o[0], o[1], 0) for i in range(len(f))]]; I.ajoute(vs, f, mat, tn, True)
def assises(F, pt, L, z0, z1, haut=None, trous=(), gros=1.0, froid=0.0, mousse=.35, fond=True, ferme=False, prof=.34, moyen=.0, seuil=.0):
    """un mur par assises. pt(t) = le repère au point t du bord ; haut(t) = la hauteur utile ; trous = [(t, demi-largeur, bas, naissance, flèche, anneau)] : des ouvertures en arc"""
    def creux(t0, a, zb, zs, hr, an, z):
        if z < zb: return 0
        if z <= zs: return a+an
        q = (z-zs)/(hr+an); return (a+an)*math.sqrt(1-q*q) if q < 1 else 0
    if fond:
        n = max(2, math.ceil(L/.09)); m = max(2, math.ceil((z1-z0)/.09)); vs = [pt(i/n*L) @ Vector((0, .02, z0+(z1-z0)*j/m)) for j in range(m+1) for i in range(n+1)]; fs = []
        for j in range(m):
            for i in range(n):
                t, z = (i+.5)/n*L, z0+(j+.5)/m*(z1-z0)
                if not any(abs(t-q[0]) < creux(*q[:5], min(.12, q[5]*.55), z) for q in trous): fs.append([j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i])
        with F.obj('#mortier'): F.ajoute(vs, fs, P, [nu(F, '#6b5a45', .5, .7) for _ in fs], True)
    z = z0; faites = []
    with F.obj('#pierres'):
        while z < z1-.05:
            k = 1-.32*(z-z0)/max(.1, z1-z0); h = min(F.r.uniform(.36, .6)*gros*k, z1-z); h = z1-z if z1-z-h < .2 else h; t = -F.r.uniform(0, .4); iv = []
            for q in trous: c = max(creux(*q, z+.03), creux(*q, z+h*.45)); iv += [(q[0]-c, q[0]+c)] if c > .02 else []
            iv.sort()
            while t < L-.03:
                l = F.r.uniform(.34, 1.25)*gros*(k*.4+.6); a = max(0, t)
                for p, q in iv:
                    if p-.02 <= a < q: a = q; t = q
                    if a < p < a+l+.2: l = p-a
                b = min(L, a+l) if a > t else min(L, t+l); b = L if L-b < .22 else b; t = b if b > t else t+.05
                if b-a < .1: continue
                m = (a+b)/2
                if haut and max(haut(a), haut(m), haut(b)) < z+.02: continue
                faites.append((m, z+h/2, b-a, h))
                dv = F.r.uniform(-.045, .035); deux = h > .36 and b-a < .62 and F.r.random() < .4; faites[-1] = (0, 0, 0, 0) if deux else faites[-1]; q = F.r.uniform(.4, .6) if deux else 1
                for zz, hh in (((z, h*q), (z+h*q, h*(1-q))) if deux else ((z, h),)): pierre(F, pt(m) @ T((0, prof/2-.1+dv+u(F, .012), zz+hh/2)) @ R(u(F, .022), 4, 'Y') @ R(u(F, .03), 4, 'Z'), (b-a)-.024, prof, hh-.024, F.r.uniform(.055, .12), teinte(F, zz+hh*.3-seuil, froid, mousse), dos=False, bosse=F.r.uniform(.7, 1.5), use=F.r.uniform(.8, 1.5))
            z += h
    return faites
def droit(p, q):
    """le bord d'un mur droit de p à q (la salle est à gauche quand on va de p à q... vue du dessus, -y du repère = vers la salle)"""
    p, q = Vector((*p, 0)), Vector((*q, 0)); d = (q-p).normalized(); M = Matrix((d, Vector((-d.y, d.x, 0)), Vector((0, 0, 1)))).transposed().to_4x4(); return lambda t: T(p+d*t) @ M
def rondeur(cx, cy, r, a0, a1):
    """un mur rond vu de dedans, de l'angle a0 à l'angle a1 (dans le sens des aiguilles d'une montre)"""
    s = -1 if a1 < a0 else 1; return lambda t: T((cx+math.cos(a0+s*t/r)*r, cy+math.sin(a0+s*t/r)*r, 0)) @ R(a0+s*t/r-math.pi/2, 4, 'Z')
def arche(F, M, a, zs, hr, ep=.34, y0=-.16, prof=.6, z0=0, jambes=True, froid=.0, n=None, seuil=.0, dos=True):
    """un arc de pierres taillées en coin ; a = demi-largeur, zs = naissance, hr = flèche, ep = épaisseur de l'anneau"""
    with F.obj('#arc'):
        if jambes:
            for s in (-1, 1):
                z = z0; k = 0
                while z < zs-.02:
                    h = min(F.r.uniform(.3, .5), zs-z); h = zs-z if zs-z-h < .2 else h; w = ep*(1.22 if k % 2 else .98)*F.r.uniform(.95, 1.05); pierre(F, M @ T((s*(a+w/2-.012+u(F, .008)), y0+prof/2+u(F, .012), z+h/2)), w, prof, h-.016, F.r.uniform(.05, .075), teinte(F, z+h/2-seuil, froid), dos=dos); z += h; k += 1
        A, H = a+ep/2, hr+ep/2; Q = [(math.cos(t)*A, zs+math.sin(t)*H, t) for t in [i/80*math.pi for i in range(81)]]; S = [0]; [S.append(S[-1]+math.dist(Q[i][:2], Q[i+1][:2])) for i in range(80)]; n = n or max(5, round(S[-1]/.33)); n += 1-n % 2; cou = sorted([0, S[-1]]+[S[-1]*(i+u(F, .1))/n for i in range(1, n)])
        for p, q in zip(cou, cou[1:]):
            m = (p+q)/2; i = min(79, max(j for j in range(81) if S[j] <= m)); t = Q[i][2]+(m-S[i])/(S[i+1]-S[i])*math.pi/80; x, z = math.cos(t)*A, zs+math.sin(t)*H; phi = math.atan2(math.sin(t)/H, math.cos(t)/A); e = ep*F.r.uniform(.95, 1.12)
            pierre(F, M @ T((x, y0+prof/2+u(F, .014), z)) @ R(-phi, 4, 'Y'), e, prof, (q-p)*1.0-.012, F.r.uniform(.045, .07), teinte(F, 9, froid), dos=dos)
def pilier(F, x, y, h, c=.84, froid=0):
    """un gros pilier : des blocs ronds empilés, un socle, un chapiteau en bandeau"""
    with F.obj('#pilier'):
        z = 0; pierre(F, T((x, y, .2)) @ R(u(F, .03), 4, 'Z'), c*1.2, c*1.2, .42, .12, teinte(F, .2, froid)); z = .4; m = h-.29; n = 3
        for i in range(n): hh = (m-.4)/n*(1+(.16, -.04, -.12)[i]); pierre(F, T((x+u(F, .012), y+u(F, .012), z+hh/2)) @ R(u(F, .03), 4, 'Z'), c*F.r.uniform(.96, 1.03), c*F.r.uniform(.96, 1.03), hh-.012, .2, teinte(F, z+hh/2, froid), bosse=.8); z += hh
        pierre(F, T((x, y, h-.15)), c*1.16, c*1.16, .3, .1, teinte(F, 9, froid))
def voute_nervures(F, G, x, y, a, b, zs, h, froid=.35, ep=.12, clef='cloche'):
    """une travée de voûte : la peau (deux berceaux qui se croisent), l'enduit qui s'écaille, et les deux nervures"""
    n = 26; U = [math.sin((i/n*2-1)*math.pi/2) for i in range(n+1)]; o = F.r.random()*50; zf = lambda p, q: zs+h*max(math.sqrt(max(0, 1-p*p)), math.sqrt(max(0, 1-q*q))); vs, fs, tn = [], [], []
    for q in U:
        for p in U: X, Y = x+p*a, y+q*b; vs.append((X, Y, zf(p, q)+.03*ns(X*1.1+o, Y*1.1, 2)+.012*ns(X*4+o, Y*4, 5)))
    def co(v): X, Y = v[0], v[1]; e = ns(X*.9+o, Y*.9, 7)+.4*ns(X*2.7, Y*2.7+o, 9); e = max(0, min(1, e*2.2+.4)); e = e*e*(3-2*e); g = 1+.16*ns(X*3+o, Y*3, 1); return tuple(min(1, a*g*.82) for a in mel(mel('#84725b', '#6a6765', froid), mel('#b9a98c', '#a9adb0', froid), e))
    for j in range(n):
        for i in range(n):
            q = [j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i]; dg = (i+j) == n-1; P1 = ([q[0], q[1], q[3]], [q[1], q[2], q[3]]) if dg or (i < n/2) != (j < n/2) else ([q[0], q[1], q[2]], [q[0], q[2], q[3]])
            for f in P1:
                fs.append(f[::-1]); tn.append([co(vs[k]) for k in f[::-1]])
    if 0:
        for _ in ():
            for f in ():
                X, Y = (sum(vs[k][c] for k in f)/3 for c in (0, 1)); e = ns(X*.9+o, Y*.9, 7)+.4*ns(X*2.7, Y*2.7+o, 9); e = max(0, min(1, e*1.6+.4)); e = e*e*(3-2*e); k = mel(mel('#84725b', '#6a6765', froid), mel('#b9a98c', '#a9adb0', froid), e); g = 1+.16*ns(X*3+o, Y*3, 1); fs.append(f[::-1]); tn.append(tuple(min(1, v*g*.82) for v in k))
    with G.obj('#voute'): G.ajoute(vs, fs, P, tn, True)
    la = Vector((0, 0, 0))
    with G.obj('#nervure'):
        for sx, sy in ((1, 1), (1, -1)):
            for bt in (-1, 1):
                N = 7; lat = Vector((-b*sy*bt, a*sx*bt, 0)).normalized()
                for k in range(N):
                    w = []; 
                    for t in [((k+i/3*.985)/N) for i in range(4)]: th = t*math.pi/2; s = math.cos(th); w.append((x+sx*bt*a*s*.985, y+sy*bt*b*s*.985, zs+h*math.sin(th)-.08))
                    c = teinte(G, 9, froid); G.tube(w, 1, P, c, sect=[(-.1, -.1), (-.04, -.14), (.09, -.15), (.09, .15), (-.04, .14), (-.1, .1), (-.12, 0)] if True else None, plat=lat)
    with G.obj('#clef'): G.tour([(.02, -.2), (.13, -.19), (.21, -.13), (.24, -.02), (.2, .06)], 18, P, (x, y, zs+h-.02), ton=nu(G, SABLE[2])); 
def voute_berceau(G, x0, x1, yc, a, zs, h, froid=.1, axe='x', arcs=()):
    """une voûte en berceau, le long de x (ou de y)"""
    def co(i, j): e = max(0, min(1, ns(j*.12+o, i*.16, 3)*2.2+.4)); e = e*e*(3-2*e); g = .84*(1+.14*ns(j*.45, i*.45+o, 1)); return tuple(v*g for v in mel(mel('#84725b', '#6a6765', froid), mel('#baa684', '#a9a8a0', froid), e))
    n, m = 28, max(2, round(abs(x1-x0)/.1)); o = G.r.random()*50; vs, fs, tn = [], [], []; pt = (lambda s, t, z: (s, t, z)) if axe == 'x' else (lambda s, t, z: (t, s, z))
    for j in range(m+1):
        for i in range(n+1): t = math.pi*i/n; s = x0+(x1-x0)*j/m; vs.append(pt(s, yc+math.cos(t)*a*1.02, zs+math.sin(t)*h+.028*ns(s*1.3+o, i*.22, 1)))
    for j in range(m):
        for i in range(n): q = [j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i]; fs.append(q); tn.append([co(k % (n+1), k//(n+1)) for k in q])
    with G.obj('#voute'): G.ajoute(vs, fs, P, tn, True)
def coupole(G, cx, cy, ra, zs, h, froid=.6):
    def co(i, j): e = max(0, min(1, ns(math.cos(i/n*tau)*1.8+o, math.sin(i/n*tau)*1.8, j*.2)*2.2+.4)); e = e*e*(3-2*e); g = .82*(1+.16*ns(i*.4, j*.4, o)); return tuple(v*g for v in mel(mel('#7d6d58', '#62615f', froid), mel('#b5a78c', '#a5adb3', froid), e))
    n, m = 64, 18; o = G.r.random()*50; vs, fs, tn = [], [], []
    for j in range(m+1):
        t = j/m*math.pi/2
        for i in range(n): w = i/n*tau; q = math.cos(t)*ra*1.02; vs.append((cx+math.cos(w)*q, cy+math.sin(w)*q, zs+math.sin(t)*h+.03*ns(math.cos(w)*1.5+o, math.sin(w)*1.5, j*.5)))
    for j in range(m):
        for i in range(n): q = [j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n]; fs.append(q); tn.append([co(k % n, k//n) for k in q])
    with G.obj('#voute'): G.ajoute(vs, fs, P, tn, True)
def pavage(F, poly, pas=.8, z=0, eau=None, froid=.25, gr=3):
    """de grandes dalles usées aux coins ronds ; près de l'eau, elles brillent"""
    x0, y0, x1, y1 = poly.bounds; pts = []; y = y0-pas; k = 0
    while y < y1+pas:
        x = x0-pas+(pas*.5 if k % 2 else 0)
        while x < x1+pas: pts.append((x+u(F, .42*pas), y+u(F, .34*pas))); x += pas*1.12
        y += pas*.82; k += 1
    V = Voronoi(np.array(pts)); G = prep(poly)
    with F.obj('#terre'): F.ajoute([(x0-.3, y0-.3, z-.07), (x1+.3, y0-.3, z-.07), (x1+.3, y1+.3, z-.07), (x0-.3, y1+.3, z-.07)], [[0, 1, 2, 3]], P, nu(F, '#4c3f31', .6, .7)) if poly.area > .1 and eau is None else None
    with F.obj('#dalles'):
        for i in range(len(pts)):
            reg = V.regions[V.point_region[i]]
            if -1 in reg or len(reg) < 3: continue
            g = Polygon([V.vertices[j] for j in reg])
            if not G.intersects(g): continue
            g = g.intersection(poly)
            for q in (g.geoms if hasattr(g, 'geoms') else [g]):
                if q.geom_type != 'Polygon' or q.area < .02: continue
                q = q.buffer(-.075, join_style=1).buffer(.062, join_style=1, quad_segs=2).simplify(.007)
                if q.geom_type != 'Polygon' or q.is_empty or q.area < .008: continue
                L = q.exterior.length; n = max(9, min(26, round(L/.13))); S = [q.exterior.interpolate(j/n, True) for j in range(n)]; cx, cy = q.centroid.x, q.centroid.y; o = F.r.random()*90; mo = eau is not None and eau.distance(q) < F.r.uniform(.05, .8); tx, ty = u(F, .008), u(F, .008); zz = z+F.r.uniform(-.012, .006)
                an = lambda k, dz: [(cx+(p.x-cx)*k, cy+(p.y-cy)*k, zz+dz+(p.x-cx)*tx+(p.y-cy)*ty+.006*ns(p.x*3+o, p.y*3, k*3)) for p in S]; vs = an(1.0, -.07)+an(1.0, -.026)+an(.965, -.006)+an(.8, .002)+an(.4, .003)+[(cx, cy, zz+.002)]
                fs = [[j*n+i_, j*n+(i_+1) % n, (j+1)*n+(i_+1) % n, (j+1)*n+i_] for j in range(4) for i_ in range(n)]+[[4*n+i_, 4*n+(i_+1) % n, 5*n] for i_ in range(n)]; c = teinte(F, 9, froid); c = tuple(v*(.6 if mo else .85) for v in c); F.ajoute(vs, fs, PM if mo else P, [tuple(min(1, v*(1+.09*ns(i_*.4+o, 1, 2))) for v in c) for i_ in range(len(fs))], True)
def rigole(F, W, ligne, larg=.3, zf=lambda t: 0, sauf=()):
    """la rigole : un fond de pierre, deux bords de petits blocs, l'eau noire qui file ; zf(t) = le niveau du sol le long de la ligne"""
    L = ligne.length; n = round(L/.12)
    def rep(t): p, q = ligne.interpolate(max(0, t-.04)), ligne.interpolate(min(L, t+.04)); d = Vector((q.x-p.x, q.y-p.y)).normalized(); m = ligne.interpolate(t); return Vector((m.x, m.y, zf(t))), Vector((-d.y, d.x, 0)), math.atan2(d.y, d.x)
    K = [rep(i/n*L) for i in range(n+1)]
    with F.obj('#rigole'):
        pr = [(-larg/2-.03, .0), (-larg/2, -.03), (-larg/2+.03, -.17), (larg/2-.03, -.17), (larg/2, -.03), (larg/2+.03, .0)]; m = len(pr); F.ajoute([c+N*a+Vector((0, 0, z)) for c, N, _ in K for a, z in pr], [[i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j] for i in range(n) for j in range(m-1)], PM, nu(F, '#4d4a3a', .7, .8), True)
        for s in (-1, 1):
            t = 0
            while t < L-.05:
                l = min(F.r.uniform(.24, .52), L-t); c, N, an = rep(t+l/2); t += l
                if any(p < t-l/2 < q for p, q in sauf): continue
                sl = math.atan2(zf(min(L, t))-zf(t-l), l); pierre(F, T(c+N*s*(larg/2+.065)+Vector((0, 0, -.035+u(F, .006)))) @ R(an+u(F, .03), 4, 'Z') @ R(-sl, 4, 'Y'), l-.014, .15+u(F, .012), .16, .045, teinte(F, .1, .2, .8))
    with W.obj('eau'):
        vs = [c+N*a+Vector((0, 0, -.062+.006*ns(i*.45, a*9, 1))) for i, (c, N, _) in enumerate(K) for a in (-larg/2-.0, -larg/6, larg/6, larg/2)]; W.ajoute(vs, [[i*4+j, i*4+j+1, i*4+5+j, i*4+4+j] for i in range(n) for j in range(3)], LI, (.018, .03, .034), True)

def enduit_use(F, pt, L, z0, z1, haut=None, trous=(), seuil=.05, froid=0.0, g0=0, y=-.128):
    """ce qui reste d'un vieil enduit : des plaques qui s'écaillent et laissent voir les pierres"""
    bo = lambda q, t, z: max((abs(t-q[0])-(q[1]+q[5])) if z < q[3] else math.hypot(t-q[0], (z-q[3])*(q[1]+q[5])/(q[4]+q[5]))-(q[1]+q[5]), q[2]-.08-z); pas = .06; n, m = round(L/pas), round((z1-z0)/pas); o = F.r.random()*60; vs, ok, fs, tn = [], [], [], []
    co = lambda i, j, e: (lambda g: tuple(min(1, v*g*.86) for v in mel('#c9b18a', '#a6a9ad', froid)))(1+.13*ns(i*pas*2+o, j*pas*2, 8)-.22*max(0, 1-max(0, e)/.12))
    for j in range(m+1):
        for i in range(n+1):
            t, z = i/n*L, z0+(z1-z0)*j/m; e = ns(t*.75+o, z*.9, g0)+.42*ns(t*2.6, z*2.6+o, 3)+.2*ns(t*7+o, z*7, 5)-seuil; e = -1 if haut and haut(t) < z-.02 else e; e = min([e]+[bo(q, t, z)*1.6 for q in trous]); k = max(0, min(1, e/.1)); ok.append(e); vs.append(pt(t) @ Vector((0, .03+(y-.03)*k**.6+.012*ns(t*2, z*2, o)*k, z)))
    for j in range(m):
        for i in range(n):
            q = [j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i]
            if max(ok[k] for k in q) > 0: fs.append(q); tn.append([co(k % (n+1), k//(n+1), ok[k]) for k in q])
    with F.obj('#vieil enduit'): F.ajoute(vs, fs, EN_, tn, True)
EN_ = 'Enduit'
