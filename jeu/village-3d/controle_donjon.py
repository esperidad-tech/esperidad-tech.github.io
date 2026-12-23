"""Dans le donjon : aucun objet ne doit en traverser un autre ; aucune face exactement posée sur une autre dans une même pièce."""
import bpy, json, collections
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval donjon.blend'); S = json.load(open('/home/claude/village3d/sortie/suivi-donjon.json')); tot = collections.Counter(); ex = {}; n = 0
for o in bpy.data.collections['12 Objets'].objects:
    me = o.data; v = [x.co.copy() for x in me.vertices]; L = [t for t in S.get(o.name, []) if t[0][0] != '#']; T = []
    for k, a, b in L:
        f = [tuple(me.polygons[i].vertices) for i in range(a, b)]; ids = sorted({i for q in f for i in q}); m = {i:j for j, i in enumerate(ids)}; w = [v[i] for i in ids]; T.append((k, BVHTree.FromPolygons(w, [[m[i] for i in q] for q in f]), [min(x[i] for x in w) for i in range(3)], [max(x[i] for x in w) for i in range(3)]))
    n += len(T); T.sort(key=lambda t: t[2][0])
    for i, A in enumerate(T):
        for B in T[i+1:]:
            if B[2][0] > A[3][0]: break
            if any(A[2][k] > B[3][k] or B[2][k] > A[3][k] for k in (1, 2)) or {A[0], B[0]} & {'flaque'}: continue
            if A[1].overlap(B[1]): k = tuple(sorted((A[0], B[0]))); tot[k] += 1; ex.setdefault(k, o.name)
print('objets du donjon contrôlés', n, '| qui se traversent', sum(tot.values())); [print('  X', c, ' / '.join(k), ex[k]) for k, c in tot.most_common(20)]
