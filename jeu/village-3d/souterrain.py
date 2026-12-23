"""Sous le village : le puits, l'escalier de la crypte, la crypte, la longue galerie et tout le donjon de l'enquête 3, salle par salle, d'après son plan (donjon-plan.json).
C'est une couche de vieille pierre brute, au-dessus de la ville d'Elyra : rien ici ne doit la trahir."""
import bpy, json, math, random, subprocess, sys, time
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.geometry import delaunay_2d_cdt
from scipy.spatial import Voronoi
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union, linemerge
from shapely.prepared import prep
from shapely.affinity import scale as etire, translate
from formes import Forme, matiere, lin
import catalogue2, catalogue3
from catalogue3 import runes, crane, os_, eclat
from catalogue import MUR, LIBRE, MURAL, PLAFOND, PETIT, SOL
from remplir import Piece, rect, MANQUE
T, R = Matrix.Translation, Matrix.Rotation; t0 = time.time(); r = random.Random(12)
node = lambda q: json.loads(subprocess.run(['node', 'hauteurs.js'], input=json.dumps(q), capture_output=True, text=True, check=True).stdout)
P = node({'plan':1}); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'
def coll(n): c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
C = {k:coll(n) for k, n in dict(roc='10 Murs et sols', pla='11 Plafonds', int='12 Objets', por='13 Portes et grilles', ani='14 Betes', rep='15 Reperes (ne pas exporter)').items()}
# ---------------------------------------------------------------- on cale le plan : le puits au-dessus de la première salle, le clocher au-dessus de la porte aux quatre signes
D = json.load(open('donjon-plan.json')); L = {b['id']:b for b in P['lieux']}; E = L['eglise']; a = math.radians(E['a']); puits = Vector((-52, 46.5)); clocher = Vector((E['x'], E['y']))+Vector((math.sin(a)*8.25, -math.cos(a)*8.25)); m0 = Vector((D['lieux']['porte4']['x']-1200, -(D['lieux']['porte4']['y']-750))); m1 = clocher-puits; S = m1.length/m0.length; TH = math.atan2(m1.y, m1.x)-math.atan2(m0.y, m0.x); GR = 1.22
def pl(p): return ((p[0]-1200)*S, -(p[1]-750)*S)
def monde2(x, y): return puits.x+math.cos(TH)*x-math.sin(TH)*y, puits.y+math.sin(TH)*x+math.cos(TH)*y
H = dict(puits=6.2, galerie=4.2, aeration=6.6, rats=5.0, reserve=3.9, canaux=6.0, givre=5.6, toiles=4.7, eboulis=4.5, atelier=6.2, bibliotheque=5.2, portes=5.6, crypte=4.1, ossuaire=6.0, camp=4.6, bassin=6.4, porte4=5.6, leo=4.5); HC = 3.0
SAL = {}
for k, v in D['lieux'].items():
    if v['couloir']: continue
    q = Polygon([pl(p) for p in v['poly']]).buffer(0); q = etire(q, GR, GR, origin='centroid'); SAL[k] = q.simplify(.05 if v['t'] != 'blob' else .12)
U = unary_union(list(SAL.values())); LARG = {'dalles':3.1, 'egouts':3.0}
COU = [(l, LineString([pl(p) for p in l['ligne']]).simplify(.05)) for l in D['liens'] if l['id'] != 'vieux']; CU = unary_union([q.buffer(LARG.get(l['id'], 2.4)/2, cap_style=2, join_style=1) for l, q in COU]+[Point(pl((1840, 925))).buffer(1.6)]); vieux = LineString([pl(p) for p in next(l for l in D['liens'] if l['id'] == 'vieux')['ligne']]).simplify(.05); CU = unary_union([CU, vieux.buffer(1.1, cap_style=1)])
# l'arrivée de la crypte : un escalier qui descend au sud de la première salle
ry = -SAL['puits'].bounds[1] if False else abs(SAL['puits'].bounds[1]); NM = 42; HM = .19; RUN = .3; ESC = LineString([(0, -ry+.4), (0, -ry-1.2)]); ZG = NM*HM; yb = -ry-1.2; yh = yb-NM*RUN; CU = unary_union([CU, box(-1.2, yb, 1.2, -ry+.3)]).difference(U)
COUL = [g for g in (CU.geoms if hasattr(CU, 'geoms') else [CU]) if g.area > .3]
ex, ey = (clocher-puits).x, (clocher-puits).y; loc = lambda X, Y: ((X-puits.x)*math.cos(TH)+(Y-puits.y)*math.sin(TH), -(X-puits.x)*math.sin(TH)+(Y-puits.y)*math.cos(TH))
Me = T((E['x'], E['y'], 0)) @ R(a, 4, 'Z'); eg = lambda x, y: loc(*(Me @ Vector((x, y, 0))).to_2d())     # un point de l'église -> le repère du donjon
fin_crypte = eg(0, -4.6); GAL = LineString([eg(0, -3.4), eg(0, -7.2), (0+9, yh-7.5), (0, yh-2.6), (0, yh+.1)]) if False else LineString([eg(0, -3.4), eg(0, -7.5), (14, yh-6.5), (3, yh-3.6), (0, yh-1.2), (0, yh+.05)])
ech = [monde2(*GAL.interpolate(i/60, True).coords[0]) for i in range(61)]; hg = min(h[0] for h in node({'pts':ech})[8:]); pts = [monde2(*p) for q in SAL.values() for p in q.exterior.coords]; hm = min(h[0] for h in node({'pts':pts})); F0 = min(hg-1.0-2.8-ZG, hm-8.4); HE = max(E['h'], 0)
print('échelle %.4f m par point, sol du donjon à %.1f m, galerie à %.1f m, terrain le plus bas au-dessus %.1f / %.1f' % (S, F0, F0+ZG, hg, hm)); MD = T((puits.x, puits.y, F0)) @ R(TH, 4, 'Z')
# ================================================================ la grosse pierre
def mur(F, ligne, H_, ouv=(), sens=1, zh=HC+.1, gros=1.0, fond=True):
    """de gros blocs à peine taillés. ligne = le bord de la salle ; sens = de quel côté est la roche ; ouv = les passages (distances le long du bord)"""
    LL = ligne.length; z = -.12; fer = ligne.is_ring if hasattr(ligne, 'is_ring') else False
    pt = lambda t: ligne.interpolate(max(0, min(LL, t)))
    while z < H_-.1:
        h_ = min(r.uniform(.52, .95)*gros, H_-z); h_ = H_-z if H_-z-h_ < .28 else h_; t = -r.uniform(0, .5) if fer else 0
        while t < LL-.05:
            l = r.uniform(.75, 1.65)*gros; l = min(l, LL-t)
            if z < zh-.1:
                for u, v in ouv:
                    if u-.02 < t < v: t = v; break
                if t >= LL-.05: break
                nx = [u for u, v in ouv if t < u < t+l+.25]
                if nx: l = min(nx)-t
            if l > .16:
                p, q = pt(t+l*.12), pt(t+l*.88); c = pt(t+l/2); d = Vector((q.x-p.x, q.y-p.y)); an = math.atan2(d.y, d.x) if d.length > .01 else 0; dev = r.uniform(-.1, .12); nx_, ny_ = math.sin(an)*sens, -math.cos(an)*sens; e = .62
                with F.dans(T((c.x+nx_*(e/2+dev-.02), c.y+ny_*(e/2+dev-.02), z+h_/2)) @ R(an+(0 if sens > 0 else math.pi)+r.uniform(-.03, .03), 4, 'Z')): F.bloc((0, 0, 0), (l*.975, e, h_*.965), 'Roche', r.uniform(.05, .11), (r.uniform(-.04, .03), r.uniform(-.02, .02), 0), ton=pier())
            t += max(l, .1)
        z += h_
    if fond:
        n = max(4, int(LL/.8)); cs = [ligne.interpolate(i/n, True) for i in range(n+1)]
        for i in range(n):
            tm = (i+.5)/n*LL; z0 = zh if any(u-.1 < tm < v+.1 for u, v in ouv) else -.3
            p, q = cs[i], cs[i+1]; d = Vector((q.x-p.x, q.y-p.y)).normalized() if (q.x-p.x)**2+(q.y-p.y)**2 > 1e-8 else Vector((1, 0)); nx_, ny_ = d.y*sens*.34, -d.x*sens*.34; f = [(p.x+nx_, p.y+ny_, z0), (q.x+nx_, q.y+ny_, z0), (q.x+nx_, q.y+ny_, H_+.3), (p.x+nx_, p.y+ny_, H_+.3)]; F.ajoute(f, [[0, 1, 2, 3] if sens < 0 else [3, 2, 1, 0]], 'Roche', .3)
def pier(): g = r.uniform(.62, 1.06); c = r.uniform(-.03, .05); return (g+c, g, g-c*.6)
def dalles(F, poly, pas=.95, trou=None, up=.0):
    """le sol : de grandes dalles usées, jamais deux pareilles"""
    if trou is not None: poly = poly.difference(trou)
    x0, y0, x1, y1 = poly.bounds; pts = []; y = y0-pas; k = 0
    while y < y1+pas:
        x = x0-pas+(pas/2 if k % 2 else 0)
        while x < x1+pas: pts.append((x+r.uniform(-.24, .24)*pas, y+r.uniform(-.22, .22)*pas)); x += pas
        y += pas*.86; k += 1
    if len(pts) < 5: return
    V = Voronoi(np.array(pts)); G = prep(poly); big = poly.buffer(.3); F.ajoute([(x, y, -.09+up) for x, y in ((x0-.4, y0-.4), (x1+.4, y0-.4), (x1+.4, y1+.4), (x0-.4, y1+.4))], [[0, 1, 2, 3]], 'Terre', .4) if trou is None and False else None
    for i in range(len(pts)):
        reg = V.regions[V.point_region[i]]
        if -1 in reg or len(reg) < 3: continue
        g = Polygon([V.vertices[j] for j in reg]).intersection(big)
        if g.is_empty or not G.intersects(g): continue
        g = g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda q: q.area)
        g = g.buffer(-.022, join_style=2).simplify(.03)
        if g.is_empty or g.geom_type != 'Polygon' or g.area < .03: continue
        c = list(g.exterior.coords)[:-1]; cx, cy = g.centroid.x, g.centroid.y; m = len(c); z = up+r.uniform(-.022, .012); ti = (r.uniform(-.012, .012), r.uniform(-.012, .012)); g_ = pier(); F.ajoute([(cx+(x-cx)*.95, cy+(y-cy)*.95, z+(x-cx)*ti[0]+(y-cy)*ti[1]) for x, y in c]+[(x, y, z-.03) for x, y in c]+[(x, y, up-.14) for x, y in c], [list(range(m))]+[[i, i+m, (i+1) % m+m, (i+1) % m] for i in range(m)]+[[i+m, i+2*m, (i+1) % m+2*m, (i+1) % m+m] for i in range(m)], 'Roche', tuple(v*1.08 for v in g_))
    for f2 in (poly.geoms if hasattr(poly, 'geoms') else [poly]): nappe(F, f2.buffer(.3 if trou is None else .06), lambda x, y: up-.075, 1.6, 'Terre', .42, haut=True)
def nappe(F, poly, z, pas, mat, ton, haut=True, lisse=False, bruit=.0):
    """une peau triangulée : fond du sol, voûte de roche, eau"""
    b = list(poly.exterior.coords)[:-1]; b = [p for i, p in enumerate(b) if math.dist(p, b[i-1]) > .03]; A = []; pts = []
    for ring in [b]+[list(i.coords)[:-1] for i in poly.interiors]: k = len(pts); pts += [Vector(p) for p in ring]; A += [(k+i, k+(i+1) % len(ring)) for i in range(len(ring))]
    G = prep(poly.buffer(-pas*.35)); x0, y0, x1, y1 = poly.bounds; y = y0
    while y < y1:
        x = x0
        while x < x1:
            q = (x+r.uniform(-.2, .2)*pas, y+r.uniform(-.2, .2)*pas)
            if G.contains(Point(q)): pts.append(Vector(q))
            x += pas
        y += pas
    vs, _, fs, *_ = delaunay_2d_cdt(pts, A, [], 0, 1e-4); Gp = prep(poly.buffer(.01)); ok = [f for f in fs if Gp.contains(Point(sum((vs[i] for i in f), Vector((0, 0)))/len(f)))]
    F.ajoute([(v.x, v.y, z(v.x, v.y)) for v in vs], [list(f) if haut else list(f)[::-1] for f in ok], mat, [((pier() if ton is None else ton)) for _ in ok], lisse)
def voute(F, poly, H_, trou=None, bosse=.55, pas=.8):
    q = poly.buffer(.4); q = q if trou is None else q.difference(trou); bd = poly.exterior; s = r.uniform(0, 50)
    def z(x, y): d = min(2.6, bd.distance(Point(x, y))) if poly.contains(Point(x, y)) else 0; return H_+.02+.34*d*.55+bosse*noise.noise(Vector((x*.55+s, y*.55, 3)))*min(1, d*.8)
    for g in (q.geoms if hasattr(q, 'geoms') else [q]): nappe(F, g, z, pas, 'Roche', None, haut=False)
    return z
def arc(F, p, q, H_, e=.5, zb=0, mont=1.0):
    """un arc de grosses pierres d'un mur à l'autre"""
    p, q = Vector(p), Vector(q); d = q-p; l = d.length; an = math.atan2(d.y, d.x); n = max(7, round(l/.62)); R1 = l/2-.3; zh = H_-.35-mont
    for s in (-1, 1): [F.bloc(tuple((p.lerp(q, .5+s*(R1+.0)/l)).to_3d()+Vector((0, 0, zb+.35+k*.7))), (.62+r.uniform(-.05, .05), e+r.uniform(-.05, .05), .68), 'Roche', .07, (0, 0, an+r.uniform(-.04, .04)), ton=pier()) for k in range(int((zh-zb)/.7)+1)]
    for i in range(n):
        u = (i+.5)/n*math.pi; c = p.lerp(q, .5); x, z = math.cos(u)*(R1), zh+.2+math.sin(u)*mont
        with F.dans(T((c.x+math.cos(an)*x, c.y+math.sin(an)*x, z)) @ R(an, 4, 'Z') @ R(math.atan2(-math.cos(u)*mont, -math.sin(u)*R1)*-1 if False else -math.atan2(math.cos(u)*mont, -math.sin(u)*R1), 4, 'Y')): F.bloc((0, 0, 0), (math.pi*(R1+mont)/2/n*1.04, e+r.uniform(-.06, .06), .5), 'Roche', .06, ton=pier())
# ================================================================ les salles
PCS = {}; OBJ = {}
def fin(nom, F, c): F.nom = nom; F.T = Matrix.Identity(4); o = F.objet(C[c]) if F.v else None; 
def ajout(o): o.matrix_world = MD @ o.matrix_world; return o
SUIVI = {}
def pose(nom, F, c, M=None):
    if not F.v: return None
    F.nom = nom; F.T = Matrix.Identity(4); SUIVI[nom] = [(k, f0, f1) for k, _, _, f0, f1 in F.objs]; o = F.objet(C[c]); o.matrix_world = M or MD; return o
for k, q in SAL.items():
    F = Forme(k, sum(map(ord, k))); G = Forme(k+' plafond'); nom = D['lieux'][k]['nom'].replace('’', "'"); co_ = list(q.exterior.coords)[:-1]; ia = max(range(len(co_)), key=lambda i: LineString([co_[i], co_[(i+1) % len(co_)]]).interpolate(.5, True).distance(CU)+.001*math.dist(co_[i], co_[(i+1) % len(co_)])); mi = tuple((a_+b_)/2 for a_, b_ in zip(co_[ia], co_[(ia+1) % len(co_)])); ring = LineString([mi]+co_[ia+1:]+co_[:ia+1]+[mi]); ccw = q.exterior.is_ccw; ou = []
    inter = ring.intersection(CU.buffer(.06)); LL = ring.length
    for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]):
        if g.length < .8: continue
        t = [ring.project(Point(c)) for c in g.coords]; a_, b_ = min(t), max(t)
        if b_-a_ > LL*.7: ou += [(0, min(x for x in t if x < LL/2) if False else sorted(t)[len(t)//2-1] if False else max([x for x in t if x < LL/2])), (min([x for x in t if x > LL/2]), LL)]
        else: ou.append((a_, b_))
    ou.sort(); m = []
    for u, v in ou:
        if m and u-m[-1][1] < .12: m[-1] = (m[-1][0], max(v, m[-1][1]))
        else: m.append((u, v))
    grotte = k in ('givre', 'eboulis'); mur(F, ring, H[k], m, 1 if ccw else -1, gros=.78 if q.area < 45 else 1.0)
    for u, v in m:                  # un linteau d'un seul bloc et deux jambages
        if v-u < 1: continue
        a_, b_ = ring.interpolate(u), ring.interpolate(v); an = math.atan2(b_.y-a_.y, b_.x-a_.x); c = ((a_.x+b_.x)/2, (a_.y+b_.y)/2); F.bloc((*c, HC-.12), (math.dist((a_.x, a_.y), (b_.x, b_.y))+.7, .95, .62), 'Roche', .1, (0, r.uniform(-.02, .02), an), ton=pier()); [[F.bloc((x, y, .33+i*.68), (.5, .95, .66), 'Roche', .08, (0, 0, an+r.uniform(-.05, .05)), ton=pier()) for i in range(4)] for x, y in ((a_.x-math.cos(an)*.16, a_.y-math.sin(an)*.16), (b_.x+math.cos(an)*.16, b_.y+math.sin(an)*.16))]
    x0, y0, x1, y1 = q.bounds; cx, cy = q.centroid.x, q.centroid.y; trou = haut = None
    if k == 'canaux': trou = box(cx-1.15, y0-2, cx+1.15, y1+2).intersection(q.buffer(.5))
    if k == 'bassin': trou = etire(q, .66, .56, origin='centroid')
    if k == 'bibliotheque': trou = None
    if k in ('puits', 'aeration'): haut = Point(cx, cy).buffer(1.12, 6)
    dalles(F, q, 1.1 if q.area > 60 else .9, trou) if not grotte else nappe(F, q.buffer(.4), lambda x, y: .07*noise.noise(Vector((x*.7, y*.7, 9)))-.03, .7, 'Roche', None)
    voute(G, q, H[k], haut)
    if k in ('rats', 'canaux', 'atelier', 'portes', 'toiles', 'bibliotheque', 'crypte', 'porte4', 'leo') :
        for f in ((.32, .68) if x1-x0 > 10 else (.5,)):
            X = x0+(x1-x0)*f
            if k == 'canaux' and abs(X-cx) < 1.8: X += 2
            arc(F, (X, y0+.02), (X, y1-.02), H[k], .55, 0, min(1.6, H[k]-3.2)) if not any(abs(ring.interpolate((u+v)/2).x-X) < 1.75 and v-u > 1 for u, v in m) else None
    # les pans de mur, pour ranger les objets
    qs = q.buffer(-.2, join_style=2).simplify(.3); co = list(qs.exterior.coords); co = co if qs.exterior.is_ccw else co[::-1]; murs = []
    for (ax, ay), (bx, by) in zip(co, co[1:]):
        l = math.dist((ax, ay), (bx, by))
        if l < .8: continue
        an = math.atan2(by-ay, bx-ax); tr = []; seg = LineString([(ax, ay), (bx, by)])
        for u, v in m: c = [seg.project(ring.interpolate(t)) for t in (u, v)]; d = seg.distance(ring.interpolate((u+v)/2)); d < .6 and tr.append((l/2-max(c)-.25, l/2-min(c)+.25, -.1, HC))
        murs.append(dict(nom=str(len(murs)), L=l, M=T(((ax+bx)/2, (ay+by)/2, 0)) @ R(an+math.pi, 4, 'Z'), trous=tr))
    zv = H[k]; A = Piece(Forme(k+' objets', 5), nom, qs, murs, .012, zv, [(x_, y0+.6, y1-.6, zv+.15) for x_ in [x0+.6+i*.7 for i in range(int((x1-x0-1.2)/.7)+1)]], k); A.muet = True; A.parterre = ('petits cailloux', 'crane seul', 'mousse au sol', 'petits cailloux'); A.rebord = False; A.quoi_plus = (); A.dessous = ('livres', 'pot', 'bouteille')
    if trou is not None: A.bloque(trou.buffer(.12), -.3, .6, 'eau')
    for u, v in m: p = ring.interpolate((u+v)/2); d = Vector((cx-p.x, cy-p.y)).normalized(); A.zone(Point(p.x+d.x*.6, p.y+d.y*.6).buffer(1.15)); A.cibles.append((p.x+d.x*1.2, p.y+d.y*1.2))
    PCS[k] = (A, F, G, q, (x0, y0, x1, y1, cx, cy), m, ring)
print('salles', len(PCS), round(time.time()-t0), 's')
# ---------------------------------------------------------------- les couloirs
F = Forme('Couloirs', 3); G = Forme('Couloirs plafond', 4); Us = unary_union([U.buffer(.12), box(-1.32, yb-.3, 1.32, yb+.25)]); K = Forme('Couloirs objets', 5)
for g in COUL:
    for ring in [g.exterior]+list(g.interiors):
        l = LineString(ring.coords).difference(Us); ps = linemerge(l) if l.geom_type == 'MultiLineString' else l; s = 1 if ring.is_ccw else -1
        for part in (ps.geoms if hasattr(ps, 'geoms') else [ps]):
            if part.length > .4: mur(F, part, HC, (), s, gros=.74, zh=HC)
    dalles(F, g, .82) if g.area < 400 else None; voute(G, g, HC-.12, None, .3, .9)
def deco_ligne(l, larg, nom):
    n = int(l.length/3.4)
    for i in range(1, n+1):
        t = i*l.length/(n+1); p, q_ = l.interpolate(t), l.interpolate(t+.1); p_ = Point(p.x, p.y)
        if U.distance(p_) < 1.0: continue
        an = math.atan2(q_.y-p.y, q_.x-p.x); N = Vector((-math.sin(an), math.cos(an)))
        if i % 3 == 0 and nom not in ('egouts', 'dalles'):      # des étais de mine
            with K.dans(T((p.x, p.y, 0)) @ R(an+math.pi/2, 4, 'Z')), K.obj('etai'): [K.poutre((s*(larg/2-.13), 0, .0), (s*(larg/2-.16), 0, HC-.42), .19, .19, ton=K.ton(.6, .9)) for s in (-1, 1)]; K.poutre((-larg/2+.02, 0, HC-.34), (larg/2-.02, 0, HC-.32), .2, .2, ton=K.ton(.6, .9)); [K.poutre((s*(larg/2-.2), 0, HC-.95), (s*(larg/2-.7), 0, HC-.42), .1, .1) for s in (-1, 1)]
        elif i % 3 == 1:
            with K.dans(T((p.x+N.x*(larg/2-.03), p.y+N.y*(larg/2-.03), 1.45)) @ R(an, 4, 'Z')), K.obj('torche'): MURAL['torche']['f'](K, r)
        for s in (-1, 1):
            if r.random() < .75:
                it = r.choice(('petits cailloux', 'mousse au sol', 'ossements', 'champignons luisants', 'petits cailloux', 'mousse au sol', 'crane seul', 'fougere pale', 'caisse pourrie', 'chaines au sol')); rr = SOL[it]['dim'][0]
                if larg/2-.12-rr < rr*.2: continue
                o = larg/2-.14-rr; u = r.uniform(.6, 1.6)
                with K.dans(T((p.x+N.x*o*s+math.cos(an)*u, p.y+N.y*o*s+math.sin(an)*u, .01)) @ R(r.uniform(0, 6), 4, 'Z')), K.obj(it): SOL[it]['f'](K, r)
for l, q in COU+[({'id':'vieux'}, vieux)]: deco_ligne(q, LARG.get(l['id'], 2.4), l['id'])
eg_l = next(q for l, q in COU if l['id'] == 'egouts'); can = eg_l.buffer(.5, cap_style=2).difference(U.buffer(.3)); [nappe(K, g, lambda x, y: .012, .8, 'Eau sombre', 1.6) for g in (can.geoms if hasattr(can, 'geoms') else [can])]; n = int(eg_l.length/.55)       # le caniveau des égouts
for i in range(n):
    p, q_ = eg_l.interpolate((i+.5)/n, True), eg_l.interpolate((i+.6)/n, True); an = math.atan2(q_.y-p.y, q_.x-p.x)
    if not U.buffer(.4).contains(Point(p.x, p.y)): [K.bloc((p.x-math.sin(an)*s*.6, p.y+math.cos(an)*s*.6, .05), (.52, .24, .16), 'Roche', .035, (0, 0, an), ton=K.ton(.65, 1)) for s in (-1, 1)]
dl = next(q for l, q in COU if l['id'] == 'dalles'); n = int(dl.length/.62)           # le damier : dalles claires, dalles sombres
for i in range(n):
    p, q_ = dl.interpolate((i+.5)/n, True), dl.interpolate((i+.6)/n, True); an = math.atan2(q_.y-p.y, q_.x-p.x)
    if U.contains(Point(p.x, p.y)): continue
    for j in range(5):
        o = (j-2)*.585; cl = (i*7+j*5) % 3 != 0; K.bloc((p.x-math.sin(an)*o, p.y+math.cos(an)*o, .035), (.58, .56, .1), 'Roche', .02, (0, 0, an), ton=1.45 if cl else .42)
        if (i+j) % 7 == 0:
            with K.dans(T((p.x-math.sin(an)*o, p.y+math.cos(an)*o, .088)) @ R(an, 4, 'Z') @ R(-math.pi/2, 4, 'X')): runes(K, [(0, 0, i+j)], .1)
fv = vieux.coords[-1]; [eclat(K, fv[0]+K.j(.8), fv[1]+K.j(.8), .02+.33*(i//7), r.uniform(.45, .85)) for i in range(34)]          # le vieux passage est bouché
pose('Couloirs du donjon', F, 'roc'); pose('Couloirs du donjon - plafond', G, 'pla'); pose('Couloirs du donjon - objets', K, 'int')
# ---------------------------------------------------------------- ce qu'il y a dans chaque salle
RUINE = ('petits cailloux', 'mousse au sol', 'ossements', 'crane seul', 'flaque', 'petits cailloux', 'fougere pale', 'chaines au sol'); lum = []
def torches(A, n): A.mural('torche', n)
def sale(A, plus=(), n=10): A.desordre(('gros rocher',), 2 if A.c.area < 60 else 4); A.desordre(RUINE+tuple(plus), n)
def base(A, pil=0, mousse=1, rac=1): A.mur('pilastre', pil); A.mural('mousse qui luit', mousse); A.mural('racines au mur', rac)
def _puits(A, F, B): 
    x0, y0, x1, y1, cx, cy = B; A.bloque(Point(cx, cy).buffer(.9), 0, 6, 'corde'); A.I.poutre((cx, cy, .3), (cx+.02, cy, 9.5), .035, .035, 'Tissu', .005, ton=.75); [A.I.poutre((cx+.1+math.cos(k*.45)*(.2+.004*k), cy-.05+math.sin(k*.45)*(.2+.004*k), .02+.0016*k), (cx+.1+math.cos(k*.45+.45)*(.204+.004*k), cy-.05+math.sin(k*.45+.45)*(.204+.004*k), .0216+.0016*k), .035, .035, 'Tissu', .005, ton=.75) for k in range(44)]; base(A, 3, 2, 3); torches(A, 3); A.milieu('coffre du donjon') if False else None; A.mural('signes graves'); sale(A, ('eboulis', 'champignons luisants', 'champignons luisants', 'tonneau creve'), 15)
def _galerie(A, F, B): [eclat(A.I, B[0]+r.uniform(.3, 3.6), r.uniform(B[1]+.3, B[3]-.3), .02+.4*(i//12), r.uniform(.5, 1.05)) for i in range(40)]; A.bloque(rect(B[0], B[0]+4.0, B[1], B[3]), 0, 3, 'eboulement'); base(A, 1, 1, 2); torches(A, 1); A.pendu('stalactites', 2); sale(A, ('eboulis', 'eboulis', 'caisse pourrie'), 12)
def _aeration(A, F, B): cx, cy = B[4:]; n = 7; [A.I.poutre((cx-1.05+i*.35, cy-1.05, H['aeration']+.35), (cx-1.05+i*.35, cy+1.05, H['aeration']+.35), .05, .05, 'Rouille') for i in range(n)]; [A.I.poutre((cx-1.05, cy-1.05+i*.35, H['aeration']+.4), (cx+1.05, cy-1.05+i*.35, H['aeration']+.4), .05, .05, 'Rouille') for i in range(n)]; [A.desordre(('champignons luisants', 'mousse au sol', 'fougere pale'), 8) for _ in (0, 1)]; base(A, 1, 4, 3); sale(A, ('eboulis',), 9)
def _rats(A, F, B): A.milieu('herse') if False else None; A.mur('tonneaux'); A.mur('pilastre', 3); torches(A, 3); A.mural('chaines', 3); A.mural('signes graves'); A.pendu('chaine pendue', 3); A.mural('racines au mur', 2); [A.desordre(('ossements', 'caisse pourrie', 'tonneau creve', 'paille', 'ossements'), 14)]; sale(A, ('eboulis',), 14)
def _reserve(A, F, B): A.milieu('coffre du donjon', x=B[4], y=B[5], a=0); A.mur('etagere', 2); A.mur('tonneaux', 2); A.mur('sacs'); A.mur('tas de bois'); torches(A, 2); A.pendu('toile pendue', 4); A.garnir(('pot', 'bouteille', 'boite', 'livres', 'bol'), .8); A.desordre(('caisse', 'caisse pourrie', 'tonneau creve', 'tonnelet', 'sac', 'crane seul', 'petits cailloux', 'pot casse'), 18)
def _canaux(A, F, B):
    x0, y0, x1, y1, cx, cy = B; I = A.I; nappe(I, box(cx-1.1, y0-.6, cx+1.1, y1+.6), lambda x, y: -.42+.012*math.sin(y*3+x), .5, 'Eau sombre', 1.7); [[I.bloc((cx+s*1.2, y0+.45+i*.98, -.24), (.32, .95, .62), 'Roche', .06, ton=I.ton(.65, 1.0)) for i in range(int((y1-y0)/.98))] for s in (-1, 1)]; I.bloc((cx, (y0+y1)/2, -.9), (2.3, y1-y0+1, .3), 'Roche', .02, ton=.4)
    py = cy-1.2; [I.bloc((cx-1.55+i*.29, py, .14+.12*math.sin((i+.5)/11*math.pi)), (.275, 1.7, .07), 'Bois clair', .015, (0, -.25*math.cos((i+.5)/11*math.pi)*.5, I.us(.02)), ton=I.ton(.55, .85)) for i in range(11)]; [I.poutre((cx-1.7, py+s*.8, .12), (cx+1.7, py+s*.8, .12), .14, .16) for s in (-1, 1)]; [[I.poutre((cx+u, py+s*.82, .1), (cx+u, py+s*.82, 1.05), .09, .09) for u in (-1.5, 0, 1.5)] for s in (-1, 1)]; [I.poutre((cx-1.6, py+s*.82, 1.0), (cx+1.6, py+s*.82, 1.02), .07, .07) for s in (-1, 1)]; A.bloque(rect(cx-1.8, cx+1.8, py-.95, py+.95), 0, 1.2, 'pont'); [I.poutre((cx-1+i*.25, y, -.6), (cx-1+i*.25, y, 1.7), .045, .045, 'Rouille') for y in (y0+.05, y1-.05) for i in range(9)]; [I.poutre((cx-1.1, y, z), (cx+1.1, y, z), .06, .04, 'Rouille') for y in (y0+.05, y1-.05) for z in (.4, 1.3)]
    A.milieu('roue des canaux', x=x1-2.2, y=y1-2.4, a=0); A.mur('pilastre', 4); torches(A, 3); A.mural('signes graves', 3); A.mural('mousse qui luit', 3); A.mural('racines au mur', 2); A.pendu('stalactites', 3); sale(A, ('eboulis', 'champignons luisants', 'tonneau creve'), 24)
def _givre(A, F, B): cx, cy = B[4:]; I = A.I; [A.desordre(('cristaux', 'cristaux', 'stalagmites', 'petits cailloux'), 16) for _ in (0, 1)]; A.pendu('stalactites', 9); A.mural('mousse qui luit', 2); [I.poutre((cx, cy, .02), (cx+math.cos(a)*.28, cy+math.sin(a)*.28, .34), .015, .09, 'Givre', .002) for a in [i/7*math.tau for i in range(7)]]; I.poutre((cx, cy, .02), (cx, cy, .62), .025, .025, 'Givre'); [I.ajoute([(cx, cy, .62), (cx+math.cos(a-.3)*.12, cy+math.sin(a-.3)*.12, .7), (cx+math.cos(a)*.22, cy+math.sin(a)*.22, .72), (cx+math.cos(a+.3)*.12, cy+math.sin(a+.3)*.12, .7)], [[0, 1, 2, 3], [3, 2, 1, 0]] if False else [[0, 1, 2, 3]], 'Givre', 1.2) for a in [i/6*math.tau for i in range(6)]]; I.boule((cx, cy, .66), .045, 'Cristal', 1, ton=1.3)
def _toiles(A, F, B): A.pendu('cocon', 11); A.pendu('toile pendue', 30); A.mur('caisse') if False else None; A.mur('tombe murale'); A.desordre(('oeufs d araignee', 'oeufs d araignee', 'champignons luisants'), 8); A.mur('pilastre', 3); torches(A, 2); A.mur('tonneaux'); A.mural('mousse qui luit', 3); A.mural('chaines'); sale(A, ('caisse pourrie', 'eboulis'), 18)
def _eboulis(A, F, B): cx, cy = B[4:]; [eclat(A.I, cx+math.cos(a)*q, cy+math.sin(a)*q*.7, .02, r.uniform(.5, 1.0)) for a, q in [(i*.42+r.uniform(-.1, .1), 3.0+r.uniform(-.3, .3)) for i in range(15) if abs(i*.42-1.57) > .5]]; A.desordre(('ossements', 'ossements', 'crane seul', 'eboulis', 'eboulis', 'petits cailloux', 'stalagmites'), 20); A.pendu('stalactites', 5); A.mural('niche aux cranes'); A.mural('racines au mur', 2); A.mural('mousse qui luit', 2)
def _atelier(A, F, B): cx, cy = B[4:]; A.milieu('cercle de runes', x=cx, y=cy, a=0); A.mur('engrenages', 2); A.mur('etabli des fondateurs', 2); A.milieu('golem en morceaux', 2); A.mur('pilastre', 3); torches(A, 3); A.mural('signes graves', 2); A.mural('outils', 2); A.pendu('chaine pendue', 5); A.garnir(('cristal', 'outils poses', 'fiole', 'livre ouvert', 'boite', 'rune', 'balance'), 1); sale(A, ('lingots', 'caisse pourrie', 'chaines au sol', 'eboulis'), 22)
def _biblio(A, F, B): A.mur('rayonnages noyes', 5); A.milieu('pupitre de pierre'); torches(A, 1); A.mur('pilastre', 1); A.pendu('toile pendue', 5); nappe(A.I, box(B[0]+.1, B[1]+.1, B[2]-.1, B[5]-.4), lambda x, y: .035+.006*math.sin(x*3+y*2), .6, 'Eau sombre', 1.8); [A.I.bloc((r.uniform(B[0]+.6, B[2]-.6), r.uniform(B[1]+.5, B[5]-.8), .06), (.26, .19, .04), r.choice(('Volet rouge', 'Volet bleu', 'Bois', 'Volet vert')), .008, (I.us(.1) if False else 0, 0, r.uniform(0, 6)), ton=.7) for _ in range(16)]; A.garnir(('bougie', 'livre ouvert', 'parchemin'), .6); A.desordre(('pile de livres', 'pile de livres', 'petits cailloux', 'mousse au sol', 'parterre') if False else ('pile de livres', 'pile de livres', 'petits cailloux', 'mousse au sol', 'caisse pourrie'), 16)
def _portes(A, F, B): cx, cy = B[4:]; A.milieu('cercle de runes', x=cx, y=cy, a=0); A.mur('pilastre', 5); torches(A, 4); A.mural('signes graves', 3); A.milieu('brasero', 2); A.mural('chaines', 2); sale(A, ('eboulis',), 18)
def _crypte(A, F, B): A.milieu('sarcophage', x=B[4], y=B[5], a=0); A.mur('tombe murale', 2); torches(A, 2); A.mural('niche aux cranes', 2); A.pendu('toile pendue', 5); A.mural('mousse qui luit'); sale(A, ('ossements', 'champignons luisants'), 16)
def _ossu(A, F, B): cx, cy = B[4:]; A.milieu('gisant', x=cx, y=cy, a=0); A.mural('niche aux cranes', 9); A.mural('niche aux cranes', 6, z=2.0); A.mur('tombe murale', 2); [A.milieu('brasero', 1) for _ in (0, 1)]; torches(A, 2); A.pendu('chaine pendue', 3); [A.desordre(('ossements', 'ossements', 'crane seul', 'crane seul'), 18) for _ in (0, 1)]; sale(A, (), 14)
def _camp(A, F, B): cx, cy = B[4:]; A.milieu('feu de camp', x=cx, y=cy, a=0); [A.milieu('rondins pour s asseoir', x=cx+math.cos(a)*1.7, y=cy+math.sin(a)*1.7, a=math.degrees(a)+90) for a in (.4, 2.3, 4.2)]; A.mur('couche de paille', 2); A.mur('tas de bois'); A.mur('tonneaux'); torches(A, 1); A.mural('mousse qui luit', 2); A.mural('racines au mur', 2); A.pendu('stalactites', 2); sale(A, ('buches', 'sac', 'cruchon et bol', 'caisse', 'buches'), 16)
def _bassin(A, F, B):
    q = etire(SAL['bassin'], .66, .56, origin='centroid'); I = A.I; nappe(I, q, lambda x, y: -.22+.02*noise.noise(Vector((x, y, 0))), .7, 'Eau sombre', 1.6, lisse=True); nappe(I, q, lambda x, y: -1.4, 1.5, 'Roche', .35); l = LineString(q.exterior.coords); n = int(l.length/.82)
    for i in range(n): p, u = l.interpolate((i+.5)/n, True), l.interpolate((i+.6)/n, True); an = math.atan2(u.y-p.y, u.x-p.x); I.bloc((p.x, p.y, .02), (l.length/n*.96, .52, .5), 'Roche', .09, (I.us(.03), I.us(.03), an), ton=pier()); I.bloc((p.x, p.y, -.8), (l.length/n*1.02, .4, 1.2), 'Roche', .03, (0, 0, an), ton=.45)
    for _ in range(12):
        x, y = q.centroid.x+r.uniform(-4, 4), q.centroid.y+r.uniform(-1.8, 1.8)
        if q.buffer(-.7).contains(Point(x, y)): k = r.uniform(.25, .5); m = 11; I.ajoute([(x, y, -.17)]+[(x+math.cos(i/m*5.9)*k, y+math.sin(i/m*5.9)*k, -.175) for i in range(m+1)], [[0, i, i+1] for i in range(1, m+1)], 'Feuillage', I.ton(.6, .95)); r.random() < .4 and [I.boule((x+math.cos(a)*.05, y+math.sin(a)*.05, -.1), (.05, .05, .07), 'Tissu', 1, ton=1.25) for a in (0, 2, 4)]
    A.mur('pilastre', 5); torches(A, 4); A.mural('mousse qui luit', 5); A.mural('racines au mur', 3); A.pendu('stalactites', 6); sale(A, ('champignons luisants', 'champignons luisants', 'eboulis', 'fougere pale'), 26)
def _porte4(A, F, B):
    """la grande porte ronde de pierre : l'œil, le chaudron, la lyre et l'étoile"""
    x0, y0, x1, y1, cx, cy = B; I = A.I; y = y0+.12; k = 1.75
    with I.dans(T((cx, y, 2.1)) @ R(math.pi, 4, 'Z')):
        I.rond((0, .25, 0), (0, -.12, 0), k, n=30, mat='Roche', ton=1.05); I.rond((0, -.12, 0), (0, -.2, 0), k*.86, n=30, mat='Roche', ton=.85); I.rond((0, -.2, 0), (0, -.25, 0), .3, n=14, mat='Roche', ton=1.15); [I.bloc((math.cos(a)*k*1.08, -.05, math.sin(a)*k*1.08), (.62, .5, .42), 'Roche', .07, (0, math.pi/2-a, 0), ton=pier()) for a in [i/18*math.tau for i in range(18)]]; [I.poutre((math.cos(a)*.32, -.215, math.sin(a)*.32), (math.cos(a)*k*.85, -.215, math.sin(a)*k*.85), .07, .06, 'Rouille') for a in (0, 1.571, 3.142, 4.712)]
        tr = lambda P, X, Z, s: [I.poutre((X+P[i][0]*s, -.225, Z+P[i][1]*s), (X+P[i+1][0]*s, -.225, Z+P[i+1][1]*s), .035, .03, 'Rune', .003) for i in range(len(P)-1)]; ce = lambda X, Z, s, n=12: tr([(math.cos(i/n*math.tau), math.sin(i/n*math.tau)) for i in range(n+1)], X, Z, s)
        tr([(-1, 0), (-.5, .45), (0, .58), (.5, .45), (1, 0), (.5, -.45), (0, -.58), (-.5, -.45), (-1, 0)], -.62, .62, .34); ce(-.62, .62, .1, 8); tr([(-.8, .4), (-.75, -.3), (-.3, -.75), (.3, -.75), (.75, -.3), (.8, .4), (-.8, .4)], .62, .56, .32); tr([(-.3, .7), (-.15, .95), (-.3, 1.2)], .62, .56, .32); tr([(.2, .7), (.35, .95), (.2, 1.2)], .62, .56, .32)
        tr([(-.55, 1), (-.8, .2), (-.45, -.7), (0, -.95), (.45, -.7), (.8, .2), (.55, 1)], -.62, -.62, .33); [tr([(x, .75), (x, -.75)], -.62, -.62, .33) for x in (-.25, 0, .25)]; tr([(math.sin(i*math.tau/10)*(1 if i % 2 == 0 else .42), math.cos(i*math.tau/10)*(1 if i % 2 == 0 else .42)) for i in range(11)], .62, -.62, .36)
    A.bloque(rect(cx-2.2, cx+2.2, y0-1, y0+.75), 0, 5, 'porte'); A.zone(rect(cx-1.6, cx+1.6, y0+.7, y0+2.2)); A.mur('pilastre', 3); torches(A, 3); A.milieu('brasero', 2); A.mural('signes graves', 2); A.mural('mousse qui luit', 2); sale(A, ('champignons luisants', 'eboulis'), 16)
def _leo(A, F, B): A.mur('couche de paille'); A.mur('table contre le mur'); A.mur('sacs'); A.mur('tonneaux'); A.mur('coffre'); torches(A, 2); A.mural('outils', 1); A.mural('chaines'); A.milieu('petite table'); A.pendu('chaine pendue'); A.pendu('toile pendue', 3); A.garnir(('lanterne', 'pain', 'bouteille', 'chope', 'papiers', 'fromage', 'panier', 'bol'), 1); sale(A, ('sac', 'panier de pain', 'caisse', 'bottes au sol', 'paille', 'cruchon et bol'), 16)
QUOI = dict(puits=_puits, galerie=_galerie, aeration=_aeration, rats=_rats, reserve=_reserve, canaux=_canaux, givre=_givre, toiles=_toiles, eboulis=_eboulis, atelier=_atelier, bibliotheque=_biblio, portes=_portes, crypte=_crypte, ossuaire=_ossu, camp=_camp, bassin=_bassin, porte4=_porte4, leo=_leo)
COUL_L = dict(puits=(.75, .9, 1), aeration=(.7, .95, .85), givre=(.6, .85, 1), bassin=(.6, .95, .8), toiles=(.8, .85, .9))
for k, (A, F, G, q, B, m, ring) in PCS.items():
    QUOI[k](A, F, B); nom = A.nom; pose(nom, F, 'roc'); pose(nom+' - plafond', G, 'pla'); pose(nom+' - objets', A.I, 'int'); lum.append((MD @ Vector((B[4]+.3, B[5]+.2, min(3.6, H[k]-1.3))), 60+q.area*3.0, COUL_L.get(k, (1, .72, .42)), nom))
print('objets dans le donjon', {k:v[0].compte for k, v in PCS.items()}, round(time.time()-t0), 's')
# les portes : celles de la salle aux trois portes et les grilles
A, F, G, q, B, m, ring = PCS['portes']
def porte_bois(nom, l, sg):
    F = Forme(nom, 3); [F.bloc((-l/2+(i+.5)*l/5+F.j(.01), 0, 1.24), (l/5-.015, .11, 2.44-F.r.uniform(0, .04)), 'Bois', .02, ton=F.ton(.6, .95)) for i in range(5)]; [F.bloc((0, -.07, z), (l*.94, .035, .14), 'Rouille', .01) for z in (.45, 1.25, 2.05)]; [F.boule((-l/2+.2+i*(l-.4)/4, -.09, z), .03, 'Rouille', 1) for z in (.45, 1.25, 2.05) for i in range(5)]; F.rond((0, -.08, 1.65), (0, -.13, 1.65), .3, n=16, mat='Roche', ton=1.1)
    P_ = {'oeil':[[(-1, 0), (-.5, .45), (0, .58), (.5, .45), (1, 0), (.5, -.45), (0, -.58), (-.5, -.45), (-1, 0)]], 'lune':[[(math.cos(a), math.sin(a)) for a in [.9+i*.45 for i in range(11)]], [(.62, .78), (.1, .45), (-.05, 0), (.1, -.45), (.62, -.78)]], 'gueule':[[(-1, .1), (-.5, -.45), (0, -.6), (.5, -.45), (1, .1), (.4, -.12), (0, -.18), (-.4, -.12), (-1, .1)], [(-.75, .35), (-.55, .65), (-.35, .35)], [(.35, .35), (.55, .65), (.75, .35)]]}[sg]
    [F.poutre((p[i][0]*.2, -.135, 1.65+p[i][1]*.2), (p[i+1][0]*.2, -.135, 1.65+p[i+1][1]*.2), .028, .02, 'Rune', .003) for p in P_ for i in range(len(p)-1)]; return F
for l, q_ in COU:
    if not l['porte']: continue
    i_ = q_.intersection(LineString(PCS['portes'][3].exterior.coords)); p = i_ if i_.geom_type == 'Point' else i_.geoms[0]; t = q_.project(p); u = q_.interpolate(t+.3); v = q_.interpolate(max(0, t-.3)); an = math.atan2(u.y-v.y, u.x-v.x); o = pose('Porte - '+l['porte'], porte_bois(l['porte'], 2.3, l['porte']), 'por', MD @ T((p.x+math.cos(an)*.05, p.y+math.sin(an)*.05, .02)) @ R(an-math.pi/2, 4, 'Z'))
# ---------------------------------------------------------------- le puits qui monte jusqu'au village, le conduit d'aération
def conduit(nom, x, y, z0, z1, ra, lierre=False):
    F = Forme(nom, 9); n = 11; z = z0
    while z < z1:
        h_ = min(r.uniform(.4, .6), z1-z); o = r.random()
        for i in range(n): a = (i+o)/n*math.tau; F.bloc((x+math.cos(a)*(ra+.2), y+math.sin(a)*(ra+.2), z+h_/2), (.42, math.tau*(ra+.1)/n*.97, h_*.96), 'Roche', .06, (0, 0, a), ton=pier())
        z += h_
    [F.boule((x+math.cos(a)*(ra-.02), y+math.sin(a)*(ra-.02), z), (.1, .1, .08), 'Feuillage' if i % 3 else 'Mousse luisante', 1, .2, ton=.7) for i, (a, z) in enumerate([(r.uniform(0, 6.3), r.uniform(z0, z1)) for _ in range(int((z1-z0)*4))])]; return F
hp = node({'pts':[[*puits]]})[0][0]; cz = PCS['puits'][4]; F = conduit('Le vieux puits', cz[4], cz[5], H['puits']+.2, hp-F0-3.1, 1.0); [F.poutre((cz[4]-.98*math.cos(.2), cz[5]+.25*s, 0), (0, 0, 0), .01, .01) for s in ()]; n = int((hp-F0-3.1-H['puits'])/.5); [F.bloc((cz[4]-.92, cz[5], H['puits']+.5+i*.5), (.2, .34, .06), 'Rouille', .012) for i in range(n)]; F.poutre((cz[4], cz[5], 6), (cz[4], cz[5], hp-F0-3.3), .035, .035, 'Tissu', .004, ton=.75); pose('Le vieux puits', F, 'roc')
ca = PCS['aeration'][4]; pose("Le conduit d'aération", conduit('c', ca[4], ca[5], H['aeration']+.45, H['aeration']+5.2, 1.0), 'roc'); FC = Forme('ciel'); FC.tour([(1.2, 0), (1.2, .02)], 14, 'Givre', (ca[4], ca[5], H['aeration']+5.2), ton=1.6); pose("Le conduit d'aération - jour", FC, 'pla')
# ---------------------------------------------------------------- l'escalier, la longue galerie
F = Forme('g', 7); G = Forme('gp', 7); K = Forme('go', 7)
for i in range(NM): F.bloc((F.j(.02), yb-(i+.5)*RUN, (i+1)*HM-.5), (2.5, RUN+.05, 1.0), 'Roche', .035, (0, 0, F.j(.01)), ton=pier())
for s in (-1, 1):
    for i in range(int(NM*RUN/.95)+1):
        y = yb-(i+.5)*.95; zb = max(0, (-(y-yb))/RUN*HM-.6); [F.bloc((s*1.48, y, zb+.35+k*.72), (.62, .93, .7), 'Roche', .08, (F.j(.03), F.j(.03), 0), ton=pier()) for k in range(6)]
n = int(NM*RUN/.8)+1; [G.bloc((0, yb-(i+.5)*.8, (i+.5)*.8/RUN*HM+3.25), (3.2, 1.02, .5), 'Roche', .09, (-math.atan(HM/RUN)*-1*-1, G.j(.03), 0), ton=pier()) for i in range(-1, n)]
DZ = E['h']-4.7-F0-ZG; NS = math.ceil(DZ/.185); T1 = 4.2+NS*.3; gz = lambda t: ZG+max(0, min(1, (T1-t)/(NS*.3)))*DZ; gm = lambda t: ZG+DZ*(1-max(0, min(NS, math.floor((t-4.2)/.3)+1))/NS); GL = GAL.length; pg = GAL.buffer(1.2, cap_style=2, join_style=1); rg = LineString(pg.exterior.coords); s_ = 1 if pg.exterior.is_ccw else -1; bouts = unary_union([Point(GAL.coords[0]).buffer(1.35), Point(GAL.coords[-1]).buffer(1.32)]); zt = lambda x, y: gz(GAL.project(Point(x, y)))
F2 = Forme('t', 8); ps = rg.difference(bouts); [mur(F2, p, 2.8, (), s_, gros=.74, zh=2.8) for p in (linemerge(ps).geoms if hasattr(linemerge(ps), 'geoms') else [linemerge(ps)]) if p.length > .5]; [dalles(F2, g_, .82) for g_ in (lambda q_: q_.geoms if hasattr(q_, 'geoms') else [q_])(pg.difference(LineString([GAL.interpolate(4.2+i*.1) for i in range(int(NS*3)+1)]).buffer(1.6, cap_style=2)))]; G2 = Forme('t', 8); voute(G2, pg, 2.68, None, .3, .9)
for Q in (F2, G2): Q.v = [Vector((v.x, v.y, v.z+zt(v.x, v.y))) for v in Q.v]
for i in range(NS): p, u = GAL.interpolate(4.2+(i+.5)*.3), GAL.interpolate(4.2+(i+.6)*.3); F2.bloc((p.x, p.y, gm(4.2+(i+.5)*.3)-.5), (.36, 2.5, 1.0), 'Roche', .035, (0, 0, math.atan2(u.y-p.y, u.x-p.x)), ton=pier())
n = int(GL/3.3)
for i in range(1, n):
    t = i*GL/n; p, u = GAL.interpolate(t), GAL.interpolate(t+.1); an = math.atan2(u.y-p.y, u.x-p.x); N = (-math.sin(an), math.cos(an)); z = gz(t)
    if i % 2:
        with K.dans(T((p.x, p.y, z)) @ R(an+math.pi/2, 4, 'Z')), K.obj('etai'): [K.poutre((s*1.07, 0, 0), (s*1.04, 0, 2.36), .19, .19, ton=K.ton(.6, .9)) for s in (-1, 1)]; K.poutre((-1.18, 0, 2.45), (1.18, 0, 2.47), .2, .2, ton=K.ton(.6, .9))
    else:
        s = 1 if i % 4 else -1
        with K.dans(T((p.x+N[0]*1.16*s, p.y+N[1]*1.16*s, z+1.45)) @ R(an+(0 if s > 0 else math.pi), 4, 'Z')), K.obj('torche'): MURAL['torche']['f'](K, r)
        with K.dans(T((p.x-N[0]*1.17*s, p.y-N[1]*1.17*s, z+(.75 if i % 3 else .45))) @ R(an+(math.pi if s > 0 else 0), 4, 'Z')), K.obj('racines'): MURAL['racines au mur' if i % 3 else 'niche aux cranes']['f'](K, r)
    for s in (-1, 1):
        it = r.choice(('petits cailloux', 'mousse au sol', 'ossements', 'champignons luisants', 'crane seul', 'fougere pale')); rr = SOL[it]['dim'][0]; o = 1.05-rr
        if 3.4 < t+1.2 < T1+.6: continue
        with K.dans(T((p.x+N[0]*o*s+math.cos(an)*1.2, p.y+N[1]*o*s+math.sin(an)*1.2, gz(t+1.2)+.012)) @ R(r.uniform(0, 6), 4, 'Z')), K.obj(it): SOL[it]['f'](K, r)
for t in range(6, int(GL), 13): p = GAL.interpolate(t); lum.append((MD @ Vector((p.x, p.y, gz(t)+2.0)), 55, (1, .72, .42), 'galerie'))
[lum.append((MD @ Vector((0, yb-RUN*NM*q, ZG*q+1.9)), 45, (1, .72, .42), 'escalier')) for q in (.2, .7)]; pose('Le long escalier', F, 'roc'); pose('Le long escalier - plafond', G, 'pla'); pose('La longue galerie', F2, 'roc'); pose('La longue galerie - plafond', G2, 'pla'); pose('La longue galerie - objets', K, 'int')
# ================================================================ la crypte sous l'église (elle est droite dans le repère de l'église)
MC = T((E['x'], E['y'], E['h']-4.7)) @ R(a, 4, 'Z'); F = Forme('cr', 5); G = Forme('crp', 5); x0, x1, y0, y1 = -4.4, 4.4, -3.4, 10.4; q = box(x0, y0, x1, y1); ring = LineString(list(q.exterior.coords)); HK = 3.35
pr = lambda x, y: ring.project(Point(x, y)); ou = sorted([tuple(sorted((pr(x0, 2.7), pr(x0, 4.5)))), tuple(sorted((pr(-1.2, y0), pr(1.2, y0))))]); mur(F, ring, HK, ou, 1 if q.exterior.is_ccw else -1, zh=2.55, gros=.78); dalles(F, q, .95); F.bloc((x0-.3, 3.6, 2.5), (.95, 2.5, .5), 'Roche', .09, ton=pier()); F.bloc((0, y0-.3, 2.75), (3.1, .95, .55), 'Roche', .09, ton=pier())
for Y0, Y1 in ((2.72, 2.4), (4.48, 4.8)): [F.bloc((-5.05, (Y0+Y1)/2, .35+k*.7), (1.5, .34, .68), 'Roche', .06, ton=pier()) for k in range(4)]
F.bloc((-5.2, 3.6, 2.62), (1.7, 2.3, .4), 'Roche', .06, ton=pier()); dalles(F, box(-6.2, 2.7, -4.3, 4.5), .8)
A = Piece(Forme('cro', 5), 'La crypte', q.buffer(-.16, join_style=2), [], .012, HK, [(x, y0+.6, y1-.6, HK+.02) for x in (-3, 0, 3)], 'crypte e'); A.muet = True; A.parterre = ('petits cailloux', 'crane seul', 'mousse au sol', 'petits cailloux'); A.rebord = False; A.quoi_plus = (); A.dessous = ('pot',)
for n_, (cx_, cy_, an, l) in dict(d=(x1-.16, (y0+y1)/2, -90, y1-y0), g=(x0+.16, (y0+y1)/2, 90, y1-y0), v=(0, y1-.16, 0, x1-x0), a=(0, y0+.16, 180, x1-x0)).items(): A.murs.append(dict(nom=n_, L=l-.4, M=T((cx_, cy_, 0)) @ R(math.radians(an), 4, 'Z'), trous=[(3.5-1.4-.1, 3.5+1.4-.1, -.1, 2.7)] if False else ([(3.6-3.5-1.3, 3.6-3.5+1.3, -.1, 2.7)] if n_ == 'g' else [(-1.5, 1.5, -.1, 2.7)] if n_ == 'a' else [])))
PX = [(x, y) for x in (-1.75, 1.75) for y in (-.6, 2.4, 5.4, 8.2)]
for x, y in PX:                     # des piliers trapus et des arcs en plein cintre d'un pilier à l'autre
    [F.tour([(ra, 0), (rb, h_)], 8, 'Roche', (x, y, z), ang=.39, ton=pier()) for ra, rb, z, h_ in ((.46, .4, 0, .3), (.33, .32, .3, .75), (.33, .32, 1.05, .7), (.34, .52, 1.75, .42))]; A.bloque(Point(x, y).buffer(.5), 0, 2.2, 'pilier')
def petit_arc(p, q, z=2.17):
    p, q = Vector(p), Vector(q); d = q-p; l = d.length; an = math.atan2(d.y, d.x); n = 7
    for i in range(n):
        u = (i+.5)/n*math.pi; c = p.lerp(q, .5); x = math.cos(u)*(l/2-.02); zz = z+.18+math.sin(u)*min(.86, l*.4)
        with F.dans(T((c.x+math.cos(an)*x, c.y+math.sin(an)*x, zz)) @ R(an, 4, 'Z') @ R(-math.atan2(math.cos(u)*min(.86, l*.4), -math.sin(u)*l/2), 4, 'Y')): F.bloc((0, 0, 0), (l*1.42/n, .44, .34), 'Roche', .05, ton=pier())
for x in (-1.75, 1.75): [petit_arc((x, y), (x, y+w)) for y, w in ((-.6, 3), (2.4, 3), (5.4, 2.8))]
for y in (-.6, 2.4, 5.4, 8.2): petit_arc((-1.75, y), (1.75, y)); petit_arc((-4.35, y), (-1.75, y)); petit_arc((1.75, y), (4.35, y))
voute(G, q, HK, None, .12, .8); A.zone(rect(x0, -2.6, 2.7, 4.5)); A.zone(rect(-1.2, 1.2, y0, 9)); A.cibles += [(-3.5, 3.6), (0, y0+.9), (0, 3.6), (0, 7)]
A.milieu('gisant', x=0, y=9.0, a=0); A.mur('tombe murale', 5); [A.milieu('sarcophage', x=x, y=y, a=90) for x, y in ((-3.2, 7.0), (3.2, .8), (3.2, 7))]; A.milieu('porte cierges', 2); A.mural('niche aux cranes', 5); A.mural('torche', 6); A.mural('signes graves', 2); A.mural('racines au mur', 4); A.mural('banniere', 2, z=1.2); A.mur('coffre', 2); A.mur('banc', 2); A.pendu('toile pendue', 9); A.pendu('chaine pendue', 2)
A.garnir(('bougie', 'bougie', 'livres', 'pot', 'plante en pot', 'grosse cle'), 1); [A.desordre(('ossements', 'crane seul', 'petits cailloux', 'mousse au sol', 'flaque', 'champignons luisants', 'seau', 'pile de livres', 'caisse pourrie', 'fougere pale'), 22) for _ in (0, 1)]
pose('La crypte', F, 'roc', MC); pose('La crypte - plafond', G, 'pla', MC); pose('La crypte - objets', A.I, 'int', MC); [lum.append((MC @ Vector((x, y, 2.3)), 70, (1, .72, .42), 'crypte')) for x, y in ((0, .9), (0, 6.8), (3, 4), (-3, 6.2))]; print('crypte', A.compte, 'objets')
for p, e, c_, n_ in lum: q_ = bpy.data.objects.new('Lumiere '+n_, bpy.data.lights.new('Lumiere '+n_, 'POINT')); q_.data.energy = e; q_.data.color = c_; q_.data.shadow_soft_size = .25; q_.location = p; C['rep'].objects.link(q_)
CH = {l['id']:[(*(MD @ Vector((*q_.interpolate(t*.15).coords[0], .02)))[:],) for t in range(int(q_.length/.15)+1)] for l, q_ in COU}; CH['escalier'] = [tuple(MD @ Vector((0, yb-t*.1, t*.1/RUN*HM+.02))) for t in range(int(NM*RUN/.1))]; CH['galerie'] = [tuple(MD @ Vector((*GAL.interpolate(t*.15).coords[0], gm(t*.15)+.02))) for t in range(int(GL/.15)+1)]; json.dump(CH, open('sortie/chemins-donjon.json', 'w')); json.dump(SUIVI, open('sortie/suivi-donjon.json', 'w'), ensure_ascii=False); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/village3d/sortie/Brumeval donjon.blend', compress=True)
print('triangles', sum(len(o.data.loop_triangles) if o.data.calc_loop_triangles() is None else 0 for c in C.values() for o in c.objects if o.type == 'MESH'), 'pièces 3D', sum(len(c.objects) for c in C.values()), round(time.time()-t0), 's')
