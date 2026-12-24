"""Trouver les plantes faites à la main dans un objet (des petits morceaux verts), les enlever, et dire où poser les vraies."""
import bpy, math
import numpy as np
from mathutils import Vector, Matrix
def coupe(o_ou_m, garde):     # ne garder que certaines matières
    import bmesh
    m = o_ou_m; b = bmesh.new(); b.from_mesh(m); ids = {i for i, s in enumerate(m.materials) if s and s.name in garde}; bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index not in ids], context='FACES'); b.to_mesh(m); b.free()
def composantes(m, ids, vert=True, maxi=.45):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(m.vertices); f = len(m.polygons); g = lambda a, w, t=int: (lambda z: (a.foreach_get(w, z), z)[1])(np.empty(len(a), t)); mt = g(m.polygons, 'material_index'); ls = g(m.polygons, 'loop_start'); lt = g(m.polygons, 'loop_total'); lv = g(m.loops, 'vertex_index'); c = np.empty(n*3); m.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
    k, lab = connected_components(coo_matrix((np.ones(len(lv)), (np.repeat(lv[ls], lt), lv)), shape=(n, n)), directed=False); fl = lab[lv[ls]]; ok = np.isin(mt, ids)
    if vert:
        col = np.empty(len(m.loops)*4); m.attributes['Col'].data.foreach_get('color', col); fc = col.reshape(-1, 4)[ls][:, :3]; ok &= (fc[:, 1] > fc[:, 0]*1.04) & (fc[:, 1] > fc[:, 2]*1.15)
    mn = np.full((k, 3), 1e9); mx = -mn; np.minimum.at(mn, lab, c); np.maximum.at(mx, lab, c); G = np.unique(fl[ok]); G = G[(mx-mn)[G].max(1) < maxi]; return G, (mn+mx)/2, mx-mn, fl
def enleve(m, faces):
    import bmesh
    b = bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in faces], context='FACES'); b.to_mesh(m); b.free()
def remplace(met, U, objs, m, G, ce, ta, fl, kinds, pas, taille, pend=False, serre=1):
    """les feuilles faites à la main disparaissent ; tous les « pas » mètres, une vraie plante"""
    if not len(G): return 0
    cel = {}
    for g in G: cel.setdefault(tuple(np.floor(ce[g]/pas).astype(int)), []).append(ce[g])
    for o in objs:
        W = o.matrix_world
        for c in cel.values():
            q = W @ Vector(np.mean(c, 0))
            for _ in range(serre): met(kinds[int(U(0, len(kinds)))], q.x+U(-.03, .03), q.y+U(-.03, .03), q.z+(.06 if pend else -.05), large=U(*taille), rx=(math.pi if pend else 0)+U(-.5, .5), ry=U(-.5, .5))
    enleve(m, np.nonzero(np.isin(fl, G))[0]); return len(cel)
