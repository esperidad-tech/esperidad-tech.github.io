"""Rien ne flotte ? (Romain, 24 décembre) : dans tout le village, chaque groupe de morceaux qui se touchent doit toucher le sol, un mur ou un pavé. python3 flotte.py"""
import bpy, json, math, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval village.blend'); D = bpy.data
def data(o): m = o.data; v = np.empty(len(m.vertices)*3); m.vertices.foreach_get('co', v); W = np.array(o.matrix_world); return v.reshape(-1, 3)@W[:3, :3].T+W[:3, 3]
print([ (c.name, len(c.objects)) for c in D.collections if len(c.objects)][:40])
V, F = [], []; n = 0
for c_ in ('01 Terrain', '03b Paves', '03 Pont et marches'):
    for o in D.collections[c_].objects:
        if o.type == 'MESH' and o.name != 'Riviere': c = data(o); V.append(c); F += [tuple(n+i for i in p.vertices) for p in o.data.polygons]; n += len(c)
SOL = BVHTree.FromPolygons(np.vstack(V).tolist(), F); del V, F
def sol(x, y, z): r = SOL.ray_cast(Vector((x, y, z+25)), Vector((0, 0, -1)), 60); return r[0].z if r[0] else None
CACHE = {}
def comp(m):
    if m.name in CACHE: return CACHE[m.name]
    lv = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', lv); ls = np.empty(len(m.polygons), int); m.polygons.foreach_get('loop_start', ls); lt = np.empty(len(m.polygons), int); m.polygons.foreach_get('loop_total', lt); k, lab = connected_components(coo_matrix((np.ones(len(lv), bool), (np.repeat(lv[ls], lt), lv)), shape=(len(m.vertices),)*2), directed=False); CACHE[m.name] = (k, lab); return k, lab
tot = 0
def voir(o, mur=None):
    global tot
    c = data(o); k, lab = comp(o.data); mi, ma = np.full((k, 3), 1e9), np.full((k, 3), -1e9); np.minimum.at(mi, lab, c); np.maximum.at(ma, lab, c); idx = list(np.argsort(mi[:, 0])); pa = list(range(k))
    def r(i):
        while pa[i] != i: pa[i] = pa[pa[i]]; i = pa[i]
        return i
    act = []; e = .025
    for i in idx:
        act = [j for j in act if ma[j, 0] > mi[i, 0]-e]
        for j in act:
            if mi[i, 1] < ma[j, 1]+e and mi[j, 1] < ma[i, 1]+e and mi[i, 2] < ma[j, 2]+e and mi[j, 2] < ma[i, 2]+e: pa[r(i)] = r(j)
        act.append(i)
    g = {}; [g.setdefault(r(i), []).append(i) for i in range(k)]; R = []
    for q in g.values():
        lo, hi = mi[q].min(0), ma[q].max(0)
        if mur is not None and len(q) > 200: continue
        ec = []
        for i in sorted(q, key=lambda i: mi[i, 2])[:6]:
            for x, y in (((mi[i, 0]+ma[i, 0])/2, (mi[i, 1]+ma[i, 1])/2), (mi[i, 0], mi[i, 1]), (ma[i, 0], ma[i, 1])): s = sol(x, y, mi[i, 2]); ec.append(mi[i, 2]-s if s is not None else -9)
        if min(ec) > .035: W = o.matrix_world.inverted(); p = W @ Vector((lo+hi)/2); R.append((round(float(min(ec)), 2), [round(v, 1) for v in p], [round(float(v), 2) for v in hi-lo]))
    if R: tot += len(R); print(o.name, tuple(round(v, 1) for v in o.location), len(R), sorted(R, reverse=True)[:6])
for o in D.collections['02 Batiments'].objects:
    if o.type == 'MESH': voir(o, 1)
for c in D.collections:
    if c.name.startswith(('02e', '04', '03 ')):
        for o in c.objects:
            if o.type == 'MESH' and len(o.data.polygons) < 60000 and not o.name.startswith(('Touffe', 'Arbre', 'Sapin', 'Herbe')): voir(o)
print('groupes qui flottent :', tot)
