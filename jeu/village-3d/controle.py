"""Le contrôle qualité : 1) aucun objet n'en traverse un autre  2) aucune face n'est posée exactement sur une autre (ce qui scintille dans Unreal)."""
import bpy, json, sys, math, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely.geometry import Polygon
from shapely.strtree import STRtree
PEND = {'herbes', 'tresse d ail', 'jambon', 'saucisses', 'chandelles', 'lampion', 'panier pendu', 'lustre', 'fioles pendues', 'echarpes', 'houblon', 'roue lustre', 'draperie', 'mais et piments'}
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval village.blend'); S = json.load(open('/home/claude/village3d/sortie/suivi.json')); qui = [a for a in sys.argv[1:] if not a.startswith('-')]; long = '-v' in sys.argv
total = collections.Counter(); sup = collections.Counter(); ex = {}; nobj = 0; nf = 0; caches = 0
for b in bpy.data.collections['02 Batiments'].objects:
    if b.type != 'MESH' or qui and not any(q.lower() in b.name.lower() for q in qui): continue
    fam = [b]+list(b.children); lots = []; faces = []; faces_brutes = []; dec = 0
    for o in fam:
        if o.type != 'MESH': continue
        me = o.data; M = o.matrix_local if o is not b else None; v = [(M @ x.co if M else x.co.copy()) for x in me.vertices]; L = S.get(o.name, []); part = o.name.split(' - ')[-1] if ' - ' in o.name else 'murs'; pris = bytearray(len(me.polygons))
        L = sorted(L, key=lambda t: t[1]-t[2]); 
        for k, f0, f1 in [t for t in L if t[0][0] != '#']: lots.append((k, v, [tuple(me.polygons[i].vertices) for i in range(f0, f1)])); pris[f0:f1] = b'\1'*(f1-f0)
        faces_brutes.append((v, dec, [tuple(p.vertices) for p in me.polygons])); dec += len(v)
        reste = [tuple(p.vertices) for p in me.polygons if not pris[p.index]]
        if reste: lots.append(('#'+part, v, reste))
        R = M.to_3x3() if M else None; noms = ['#'+part]*len(me.polygons)
        for k, f0, f1 in L: noms[f0:f1] = [k]*(f1-f0)
        for p in me.polygons:
            if p.area > 3e-4: n = (R @ p.normal if R else p.normal); faces.append((n.normalized(), v[p.vertices[0]], [v[i] for i in p.vertices], noms[p.index]))
    # 1. les objets
    T = []; 
    for k, v, f in lots:
        ids = sorted({i for q in f for i in q}); m = {i:j for j, i in enumerate(ids)}; vv = [v[i] for i in ids]; T.append((k, BVHTree.FromPolygons(vv, [[m[i] for i in q] for q in f]), [min(x[i] for x in vv) for i in range(3)], [max(x[i] for x in vv) for i in range(3)], vv, [[m[i] for i in q] for q in f]))
    nobj += sum(k[0] != '#' for k, *_ in T); ordre = sorted(range(len(T)), key=lambda i: T[i][2][0])
    for a, i in enumerate(ordre):
        for j in ordre[a+1:]:
            A, B = T[i], T[j]
            if B[2][0] > A[3][0]: break
            if A[0][0] == '#' and B[0][0] == '#' or {A[0], B[0]} == {'enseigne', '#murs'} or ({A[0], B[0]} & PEND and {A[0], B[0]} & {'#interieur'}) or any(A[2][k] > B[3][k] or B[2][k] > A[3][k] for k in (1, 2)): continue
            q = A[1].overlap(B[1])
            if q: k = tuple(sorted((A[0], B[0]))); total[k] += 1; W = (B if A[0][0] == '#' else A); ex.setdefault(k, []).append((b.name, [round(sum(c[t] for c in [W[4][z] for z in W[5][q[0][W is B]]])/len(W[5][q[0][W is B]]), 2) for t in range(3)], len(q)))
    # 2. les faces superposées
    tout = BVHTree.FromPolygons([x for t in faces_brutes for x in t[0]], [[i+t[1] for i in q] for t in faces_brutes for q in t[2]])
    def cache(p):           # le point est-il à l'intérieur de la matière ? (on compte les entrées et les sorties)
        r = 0
        for d in (Vector((.31, .22, .92)), Vector((-.83, .41, .37)), Vector((.12, -.93, .33))):
            q, k = p.copy(), 0
            for _ in range(60):
                h = tout.ray_cast(q, d)
                if h[0] is None: break
                k += sum((1 if n_.dot(d) > 0 else -1) for _, n_, _, _ in tout.find_nearest_range(h[0], 3e-5) if abs(n_.dot(d)) > .02); q = h[0]+d*1.2e-4
            r += k > 0
        return r >= 2
    nf += len(faces); G = collections.defaultdict(list)
    for n, p, vs, k in faces: d = n.dot(p); G[(round(n.x*40), round(n.y*40), round(n.z*40))].append((d, n, vs, k))
    for g in G.values():
        g.sort(key=lambda t: t[0]); i = 0
        while i < len(g):
            j = i+1
            while j < len(g) and g[j][0]-g[j-1][0] < .0009: j += 1
            if j-i > 1:
                n = g[i][1]; u = n.orthogonal().normalized(); w = n.cross(u); P = [Polygon([(x.dot(u), x.dot(w)) for x in t[2]]) for t in g[i:j]]; P = [p if p.is_valid else p.buffer(0) for p in P]; tr = STRtree(P)
                for a, p in enumerate(P):
                    for c in tr.query(p):
                        if c > a and abs(g[i+a][0]-g[i+c][0]) < .0009 and g[i+a][1].dot(g[i+c][1]) > .9999:
                            ar = p.intersection(P[c]).area
                            if ar > 1e-3:
                                z_ = p.intersection(P[c]).representative_point(); w3 = u*z_.x+w*z_.y+n*g[i+a][0]
                                if abs(g[i+c][1].dot(w3)-g[i+c][0]) > .0009 or abs(g[i+a][1].dot(w3)-g[i+a][0]) > .0009: continue
                                if cache(w3+n*.003): caches += 1; continue
                                k = tuple(sorted((g[i+a][3], g[i+c][3]))); sup[k] += 1; ex.setdefault(('s',)+k, []).append((b.name, [round(x, 2) for x in w3], round(ar, 3), [round(x, 1) for x in n]))
            i = j
print('objets contrôlés', nobj, '| objets qui se traversent', sum(total.values()), '| faces contrôlées', nf, '| faces superposées visibles', sum(sup.values()), '(cachées dans la matière :', caches, ')')
for k, n in total.most_common(60 if long else 45): print('  X', n, ' / '.join(k), *ex[k][:3 if long else 1])
for k, n in sup.most_common(60 if long else 40): print('  =', n, ' / '.join(k), *ex[('s',)+k][::max(1, n//9)] if long else ex[('s',)+k][:1])
# 3. dehors : tonneaux, sacs, lanternes, arbres… contre les maisons et entre eux
P = []
def lot(o, garde=lambda n: True):
    me = o.data; M = o.matrix_world; v = [M @ x.co for x in me.vertices]; return o.name, BVHTree.FromPolygons(v, [tuple(p.vertices) for p in me.polygons]), [min(x[i] for x in v) for i in range(3)], [max(x[i] for x in v) for i in range(3)], o
if not qui:
    M_ = [lot(o) for o in bpy.data.collections['02 Batiments'].objects if o.type == 'MESH']+[lot(o) for o in bpy.data.collections['02b Toits'].objects]+[lot(o) for o in bpy.data.collections['02d Portes'].objects]; D = [lot(o) for c in ('04 Decor', '05 Arbres', '03 Pont et marches') for o in bpy.data.collections[c].objects]+[lot(o) for o in bpy.data.collections['06 Herbes et cultures'].objects if 'pierre' in o.name]
    voulu = lambda a, b: {a.split('.')[0], b.split('.')[0]} <= {'Barriere de bois', 'Muret'} or all('pierre' in q or 'Marches' in q for q in (a, b)); n = 0; vu = collections.Counter(); e2 = {}
    for i, a in enumerate(D):
        for b in M_+D[i+1:]:
            if any(a[2][k] > b[3][k] or b[2][k] > a[3][k] for k in range(3)) or voulu(a[0], b[0]) or not a[1].overlap(b[1]): continue
            k = tuple(sorted((a[0].split('.')[0].rstrip(' 0123456789'), b[0].split('.')[0].rstrip(' 0123456789')))); vu[k] += 1; e2.setdefault(k, (a[0], b[0], [round(x, 1) for x in a[4].matrix_world.translation]))
    print('dehors :', len(D), 'objets, qui se traversent :', sum(vu.values())); [print('  D', n, ' / '.join(k), e2[k]) for k, n in vu.most_common(40)]
