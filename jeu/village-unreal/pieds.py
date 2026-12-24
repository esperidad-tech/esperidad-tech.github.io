"""LE PIED DES CHOSES (Romain, 24 décembre, 17 h 06 : « que chaque objet posé au sol ait quelque chose à la base, des petits rochers, des petites herbes, de la terre en relief : sinon on voit les lignes »).
Autour de tout ce qui touche le sol : un bourrelet de terre, des petites pierres, du gravier, de la mousse, des brins d'herbe.
Et les plantes : aucune ne rentre dans un mur, un toit ou une barrière."""
import bpy, math, numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import MultiPoint, Polygon, Point
from shapely.ops import unary_union
from scipy.spatial import cKDTree
D = bpy.data; CO = {}
def composantes(m):
    if m.name not in CO:
        n = len(m.vertices); lv = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', lv); ls = np.empty(len(m.polygons), int); m.polygons.foreach_get('loop_start', ls); lt = np.empty(len(m.polygons), int); m.polygons.foreach_get('loop_total', lt); k, lab = connected_components(coo_matrix((np.ones(len(lv), bool), (np.repeat(lv[ls], lt), lv)), shape=(n, n)), directed=False); o = np.argsort(lab, kind='stable'); CO[m.name] = (k, np.split(o, np.cumsum(np.bincount(lab, minlength=k))[:-1]))
    return CO[m.name]
def points(o): m = o.data; v = np.empty(len(m.vertices)*3); m.vertices.foreach_get('co', v); W = np.array(o.matrix_world); return v.reshape(-1, 3) @ W[:3, :3].T+W[:3, 3]
class Sol:
    """le vrai dessus du sol : la terre et les pavés, le pont, les marches"""
    def __init__(s, objs, plus=()):
        V, F, n = [], [], 0
        for o in objs: c = points(o); V.append(c); F += [tuple(n+i for i in p.vertices) for p in o.data.polygons]; n += len(c)
        for q in plus: V.append(np.array([v[:] for v in q])); F.append(tuple(range(n, n+len(q)))); n += len(q)
        s.b = BVHTree.FromPolygons(np.vstack(V).tolist(), F); s.bas = Vector((0, 0, -1))
    def __call__(s, x, y, z=60): r = s.b.ray_cast(Vector((x, y, z)), s.bas); return r[0].z if r[0] else None
def empreintes(objs, sol, dehors):
    """les contours, vus d'en haut, de tout ce qui touche le sol"""
    E = []; nb = 0
    for o, maison in objs:
        P = points(o); k, G = composantes(o.data)
        if k > 40000: continue
        L = []
        for g in G:
            q = P[g]; lo, hi = q.min(0), q.max(0); t = hi-lo
            if t[2] < .045 or max(t[0], t[1]) > 5 or t[0]*t[1] > 5 or lo[2] > 40: continue
            c = (lo+hi)/2
            if maison and not dehors(c[0], c[1], maison): continue
            z = sol(c[0], c[1], lo[2]+1.2)
            if z is None or lo[2] > z+.07 or hi[2] < z+.035: continue
            b = q[q[:, 2] < max(lo[2]+.05, z+.16)]; b = b if len(b) > 3 else q[np.argsort(q[:, 2])[:max(4, len(q)//2)]]; h = MultiPoint(b[:, :2]).convex_hull
            if h.geom_type != 'Polygon' or h.area < 2e-4: continue
            L.append(h); nb += 1
        if L: E.append(unary_union([p.buffer(.015) for p in L]))
    u = unary_union(E); return [p for p in (u.geoms if hasattr(u, 'geoms') else [u]) if p.geom_type == 'Polygon'], nb
def bourrelet(polys, sol, U, met, sur_pave, coll, mat):
    """la terre remontée au pied, et ce qui s'y accroche"""
    BL = {}; n = 0; np_ = 0
    for p in polys:
        p = p.simplify(.012); s = math.sqrt(p.area/math.pi)
        if p.area > 9: continue
        L = p.exterior.length; m = max(9, int(L/.085)); w = min(.27, max(.075, .06+.42*s)); h1 = min(.1, max(.022, .012+.2*s)); g = U(0, 80); q = [p.exterior.interpolate(i/m, True) for i in range(m)]; q = [(a.x, a.y) for a in q]; sens = 1 if p.exterior.is_ccw else -1; N = []
        for i in range(m): a, b = q[i-1], q[(i+1) % m]; dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy)+1e-9; N.append((dy/l*sens, -dx/l*sens))
        zs = [sol(x+nx*.06, y+ny*.06, 60) for (x, y), (nx, ny) in zip(q, N)]
        if any(z is None for z in zs): continue
        zm = float(np.median(zs)); zs = [min(z, zm+.14) for z in zs]; B = BL.setdefault((int(p.centroid.x//24), int(p.centroid.y//24)), ([], [])); s0 = len(B[0])
        for e, hh in ((-.035, 1.0), (.012, .94), (.32, .55), (.66, .2), (1.0, -.3)):
            for i, ((x, y), (nx, ny)) in enumerate(zip(q, N)):
                k = .72+.75*noise.noise(Vector((x*5+g, y*5, 0)))+.5*noise.noise(Vector((x*14, y*14+g, 3))); k = max(.35, 1+k-.72); d = e*w*k if e > .02 else e; X, Y = x+nx*d, y+ny*d; z = zs[i] if e < .3 else (sol(X, Y, 60) or zs[i]); z = min(z, zm+.16); B[0].append((X, Y, z+(h1*hh*(.75+.35*k) if hh > 0 else -.03)))
        for r in range(4): B[1].extend((s0+r*m+i, s0+r*m+(i+1) % m, s0+(r+1)*m+(i+1) % m, s0+(r+1)*m+i) if sens > 0 else (s0+r*m+(i+1) % m, s0+r*m+i, s0+(r+1)*m+i, s0+(r+1)*m+(i+1) % m) for i in range(m))
        n += 1
        for _ in range(int(L/.075)+3):
            i = int(U(0, m)); (x, y), (nx, ny) = q[i], N[i]; t = U(0, 1)**1.4; d = .01+t*w*1.15; X, Y = x+nx*d+U(-.02, .02), y+ny*d+U(-.02, .02); z = min(sol(X, Y, 60) or zs[i], zm+.2)+max(0, h1*(1-t*1.1))*.8; pv = sur_pave(X, Y); a = U()
            if a < (.42 if pv else .36): l = min(.24, U(.035, .06+.3*s)); met('Caillou', X, Y, z-l*.16, large=l, pente=.3)
            elif a < .58: met('Gravier', X, Y, z-.006, large=U(.04, .1), pente=.3)
            elif a < .76: met('Herbe joint', X, Y, z-.02, ech=U(.9, 1.9))
            elif a < .88: met('Mousse', X, Y, z-.006, ech=U(.9, 1.9), pente=.15)
            elif not pv: met('Herbe rase', X, Y, z-.015, ech=U(.7, 1.35))
            np_ += 1
        if s > .09 and not sur_pave(*q[0]) and U() < .6: i = int(U(0, m)); met('Herbe touffe', q[i][0]+N[i][0]*.09, q[i][1]+N[i][1]*.09, zs[i]-.01, ech=U(.5, .85))
    for (i, j), (v, f) in BL.items():
        me = D.meshes.new('Pied terre %d %d' % (i, j)); me.from_pydata(v, [], f); me.materials.append(mat); me.shade_smooth(); at = me.attributes.new('Masque', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.tile(np.array((1, 0, 0, 0), float), len(v))); o = D.objects.new(me.name, me); coll.objects.link(o)
    return n, np_
class murs:
    """les murs, les toits, les barrières : un nuage de points tous les 10 cm (léger, alors que toutes les pierres pèsent des gigaoctets)"""
    def __init__(s, objs, pas=.1):
        L = []
        for o in objs:
            P = points(o); L.append(np.unique(np.round(P/pas).astype(np.int32), axis=0))
            big = [p for p in o.data.polygons if p.area > .06]          # les grandes faces n'ont pas de points au milieu : on en met
            for p in big[:20000]:
                q = [np.array((o.matrix_world @ o.data.vertices[i].co)[:]) for i in p.vertices]; c = sum(q)/len(q); m = int(max(np.linalg.norm(v-c) for v in q)/pas/1.2)+1
                if m < 2 or m > 60: continue
                t = np.linspace(0, 1, m+1)[:, None]; E = np.vstack([c+(a_*(1-u)+b_*u-c)*t for a_, b_ in zip(q, q[1:]+q[:1]) for u in np.linspace(0, 1, m, endpoint=False)]); L.append(np.unique(np.round(E/pas).astype(np.int32), axis=0))
        s.P = np.unique(np.vstack(L), axis=0).astype(np.float32)*pas; s.k = cKDTree(s.P)
    def find_nearest(s, q, r):
        d, i = s.k.query((q.x, q.y, q.z), distance_upper_bound=r)
        return (Vector(s.P[i].tolist()), None, None, float(d)) if np.isfinite(d) else (None, None, None, None)
class Sol2:
    """le dessus du sol, léger : les pavés d'abord, sinon la terre"""
    def __init__(s, haut, T): s.h = haut; s.T = T; s.k = cKDTree(T[:, :2])
    def __call__(s, x, y, z=60):
        a = s.h(x, y, z)
        if a is not None: return a
        d, i = s.k.query((x, y), k=3); w = 1/(d+.02); return float((s.T[i, 2]*w).sum()/w.sum()) if d[0] < 1.5 else None
def ecarter(S, LIB, M, loin):
    """aucune plante dans un mur : on la pousse, sinon on la rapetisse, sinon on l'enlève"""
    st = dict(poussees=0, reduites=0, enlevees=0)
    def libre(p, sph):
        """le manque de place (0 = rien ne touche) et la direction où pousser"""
        pire, dr = 0, None
        for dz, r in sph:
            q = Vector((p[0], p[1], p[2]+dz)); h = M.find_nearest(q, r)
            if h[0] is not None and r-h[3] > pire: pire = r-h[3]; d = q-h[0]; d.z = 0; dr = d.normalized() if d.length > 1e-4 else Vector((1, 0, 0))
        return pire, dr
    for k, (gros, F_) in {'Arbre':(1, ((.2, .05), (.62, .4), (.78, .3))), 'Arbre dore':(1, ((.2, .05), (.62, .4), (.78, .3))), 'Sapin grand':(1, ((.28, .38), (.5, .25), (.75, .1))), 'Sapin moyen':(1, ((.28, .38), (.5, .25), (.75, .1))), 'Buisson rond':(0, ((.45, .47),)), 'Ronces':(0, ((.4, .4),))}.items():
        o = []
        for p in S.get(k, []):
            p = list(p); n, h, w = LIB[k][int(p[7]) % len(LIB[k])]; ok = False
            for t in range(9):
                e = p[6]; pire, d = libre(p, [(h*e*a, w*e*b) for a, b in F_])
                if pire < .015: ok = True; break
                if t < 5: v = min(pire+.03, .9 if gros else .45); p[0] += d.x*v; p[1] += d.y*v; st['poussees'] += t == 0
                else: p[6] *= .8; st['reduites'] += t == 5
            if ok: o.append(tuple(p))
            else: st['enlevees'] += 1
        S[k] = o
    for k in S:          # les herbes et les fleurs : pas la moitié dans le mur
        if k in ('Rameau', 'P trefle', 'Mousse', 'Caillou', 'Gravier', 'Herbe joint', 'Ecorces') or k in ('Arbre', 'Arbre dore', 'Sapin grand', 'Sapin moyen', 'Buisson rond', 'Ronces') or not len(S[k]): continue
        A = np.array([q[:9] for q in S[k]], float); W = np.array([q[2] for q in LIB[k]])[A[:, 7].astype(int) % len(LIB[k])]*A[:, 6]*.36; dm = loin(A[:, :2]); fac = A[:, 8] > .5 if A.shape[1] > 8 else np.zeros(len(A), bool); mal = (dm < W) & ~fac; f = np.clip(dm/np.maximum(W, 1e-6), 0, 1); jete = mal & (f < .42); A[mal, 6] *= f[mal]; st['reduites'] += int((mal & ~jete).sum()); st['enlevees'] += int(jete.sum()); S[k] = [tuple(q) for q in A[~jete]]
    return st
