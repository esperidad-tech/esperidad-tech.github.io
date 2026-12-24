"""Écrit un objet Blender dans un fichier .glb, directement (rapide, peu de mémoire). Un fichier = un seul modèle, sans déplacement : la place est dans scene.json.
Blender (x, y, z en mètres) -> glTF (x, z, -y). Unreal le relit en (x, -y, z) × 100."""
import json, struct, numpy as np
def tableau(m, mat=None, couleur='Col', mats=None):
    """points uniques (place, normale, dessin, couleur) et triangles par matière"""
    m.calc_loop_triangles(); nl = len(m.loops); nt = len(m.loop_triangles)
    if not nt: return None
    vi = np.empty(nl, np.int32); m.loops.foreach_get('vertex_index', vi); co = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]
    no = np.empty(nl*3, np.float32); m.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); uv = np.zeros((nl, 2), np.float32)
    if m.uv_layers: q = np.empty(nl*2, np.float32); m.uv_layers[0].data.foreach_get('uv', q); uv = q.reshape(-1, 2).copy()
    c = np.ones((nl, 4), np.float32); a = m.attributes.get(couleur)
    if a:
        q = np.empty(len(a.data)*4, np.float32); a.data.foreach_get('color', q); q = q.reshape(-1, 4); c = q if a.domain == 'CORNER' else q[vi] if a.domain == 'POINT' else c
    if mat is not None:
        M = np.array(mat, np.float32); co = co @ M[:3, :3].T+M[:3, 3]; N = np.linalg.inv(M[:3, :3]); no = no @ N; no /= np.maximum(1e-9, np.linalg.norm(no, axis=1, keepdims=True))
        if np.linalg.det(M[:3, :3]) < 0: no = -no
    tl = np.empty(nt*3, np.int32); m.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(-1, 3); tm = np.empty(nt, np.int32); m.loop_triangles.foreach_get('material_index', tm)
    if mat is not None and np.linalg.det(np.array(mat)[:3, :3]) < 0: tl = tl[:, ::-1]
    return co, no, uv, c, tl, tm, [s.name if s else 'Mat' for s in (mats or m.materials)] or ['Mat']
def joindre(L):
    L = [t for t in L if t is not None]
    if not L: return None
    noms = []; [noms.append(n) for t in L for n in t[6] if n not in noms]; o = 0; T_, M_ = [], []
    for t in L: T_.append(t[4]+o); M_.append(np.array([noms.index(n) for n in t[6]])[np.minimum(t[5], len(t[6])-1)]); o += len(t[0])
    return tuple(np.concatenate([t[i] for t in L]) for i in range(4))+(np.concatenate(T_), np.concatenate(M_), noms)
def ecrire(f, t, nom, echelle_col=1.0):
    co, no, uv, c, tl, tm, noms = t; no = np.round(no, 2); c8 = np.clip(np.round(c*echelle_col*255), 0, 255).astype(np.uint8)
    # réunir les points identiques
    K = np.empty(len(co), dtype=[('a', 'i4', 3), ('b', 'i1', 3), ('c', 'i4', 2), ('d', 'u1', 4)]); K['a'] = np.round(co*5000); K['b'] = np.round(no*100); K['c'] = np.round(uv*2000); K['d'] = c8; u, i, inv = np.unique(K.view('V%d' % K.itemsize), return_index=True, return_inverse=True); inv = inv.reshape(-1); co, no, uv, c8 = co[i], no[i], uv[i], c8[i]; tl = inv[tl]
    bon = (tl[:, 0] != tl[:, 1]) & (tl[:, 1] != tl[:, 2]) & (tl[:, 0] != tl[:, 2]); tl, tm = tl[bon], tm[bon]; no = no/np.maximum(1e-9, np.linalg.norm(no, axis=1, keepdims=True)); no[np.abs(no).sum(1) < .1] = (0, 0, 1)
    # ranger les points dans l'ordre des triangles et arrondir au dixième de millimètre : le fichier se comprime trois fois mieux
    o = np.argsort(tm, kind='stable'); tl, tm = tl[o], tm[o]; _, pr_ = np.unique(tl.ravel(), return_index=True); ordre = tl.ravel()[np.sort(pr_)]; rang = np.empty(len(co), np.int64); rang[ordre] = np.arange(len(ordre)); tl = rang[tl].astype(np.int32); co, no, uv, c8 = co[ordre], no[ordre], uv[ordre], c8[ordre]
    co = np.round(co*8192)/8192; no = np.round(no*64)/64; uv = np.round(uv*1024)/1024
    P = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1).astype('<f4'); N = np.stack([no[:, 0], no[:, 2], -no[:, 1]], 1).astype('<f4'); U = np.stack([uv[:, 0], 1-uv[:, 1]], 1).astype('<f4')
    B = bytearray(); V, A = [], []
    def vue(a, ct, ty, cible, mn=None):
        while len(B) % 4: B.append(0)
        o = len(B); b = a.tobytes(); B.extend(b); V.append({'buffer':0, 'byteOffset':o, 'byteLength':len(b), 'target':cible}); e = {'bufferView':len(V)-1, 'componentType':ct, 'count':len(a) if ty != 'SCALAR' else a.size, 'type':ty}
        if ct == 5121: e['normalized'] = True
        if mn: e['min'] = a.min(0).tolist(); e['max'] = a.max(0).tolist()
        A.append(e); return len(A)-1
    at = {'POSITION':vue(P, 5126, 'VEC3', 34962, True), 'NORMAL':vue(N, 5126, 'VEC3', 34962), 'TEXCOORD_0':vue(U, 5126, 'VEC2', 34962)}; pr = []; mt = []
    if c8.min() != c8.max(): at['COLOR_0'] = vue(c8, 5121, 'VEC4', 34962)
    for k, n in enumerate(noms):
        q = tl[tm == k]
        if len(q): pr.append({'attributes':at, 'indices':vue(q.astype('<u4').ravel(), 5125, 'SCALAR', 34963), 'material':len(mt)}); mt.append({'name':n, 'pbrMetallicRoughness':{'baseColorFactor':[.8, .8, .8, 1], 'metallicFactor':0, 'roughnessFactor':.8}})
    J = {'asset':{'version':'2.0', 'generator':'Brumeval'}, 'scene':0, 'scenes':[{'nodes':[0]}], 'nodes':[{'mesh':0, 'name':nom}], 'meshes':[{'name':nom, 'primitives':pr}], 'materials':mt, 'accessors':A, 'bufferViews':V, 'buffers':[{'byteLength':len(B)}]}
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4); B.extend(b'\0'*(-len(B) % 4))
    with open(f, 'wb') as h: h.write(struct.pack('<III', 0x46546C67, 2, 28+len(j)+len(B))); h.write(struct.pack('<II', len(j), 0x4E4F534A)); h.write(j); h.write(struct.pack('<II', len(B), 0x004E4942)); h.write(B)
    return len(tl), len(co), [m['name'] for m in mt]
