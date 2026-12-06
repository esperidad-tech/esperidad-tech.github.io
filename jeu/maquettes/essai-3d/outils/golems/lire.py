# lire.py <modèle allégé .glb> <dossier de travail> [z | 90 | -90 | 180] : les sommets (tournés : il regarde vers +z), les triangles, les morceaux qui se tiennent
import sys, numpy as np
sys.path.insert(0, '/tmp/luth'); from glb import GLB
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
src, dos = sys.argv[1], sys.argv[2]; vers_z = len(sys.argv) > 3 and sys.argv[3] == 'z'
g = GLB(src); p = g.j['meshes'][0]['primitives'][0]
P = g.lire(p['attributes']['POSITION']).astype(float); N = g.lire(p['attributes']['NORMAL']).astype(float); I = g.lire(p['indices']).astype(int).reshape(-1, 3)
if not vers_z: P = np.stack([-P[:, 2], P[:, 1], P[:, 0]], 1); N = np.stack([-N[:, 2], N[:, 1], N[:, 0]], 1)   # (Tripo : il regarde vers +x)
if len(sys.argv) > 3 and sys.argv[3].lstrip('-').isdigit():           # (un quart de tour de plus : « 90 » = son avant était vers +x de la vue de face, « -90 » = vers -x)
    q = int(sys.argv[3]) // 90 % 4
    for _ in range(q): P = np.stack([-P[:, 2], P[:, 1], P[:, 0]], 1); N = np.stack([-N[:, 2], N[:, 1], N[:, 0]], 1)
P[:, 1] -= P[:, 1].min(); P[:, 0] -= (P[:, 0].min() + P[:, 0].max()) / 2 * 0   # (posé sur le sol)
cle = np.round(P, 4); _, inv = np.unique(cle, axis=0, return_inverse=True); inv = inv.ravel(); n = inv.max() + 1
e = inv[np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]])]
nc, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False); lab = lab[inv]
cnt = np.bincount(lab); ordre = np.argsort(-cnt); rang = np.empty(nc, int); rang[ordre] = np.arange(nc); lab = rang[lab]
print('sommets', len(P), 'triangles', len(I), 'morceaux', nc, '; boîte', P.min(0).round(3), P.max(0).round(3))
for k in range(min(nc, 14)):
    m = lab == k; print('  morceau %2d : %6d sommets, x %.2f…%.2f  y %.2f…%.2f  z %.2f…%.2f' % (k, m.sum(), *np.stack([P[m].min(0), P[m].max(0)], 1).ravel()))
np.save(dos + '/P.npy', P); np.save(dos + '/N.npy', N); np.save(dos + '/I.npy', I); np.save(dos + '/lab.npy', lab)
