# chaque sommet suit UN os : le plus proche (distance au segment de l'os, moins son « rayon »), puis on recolle les petits îlots
import numpy as np, json
P = np.load('/tmp/rod/P.npy'); I = np.load('/tmp/rod/I.npy'); OS = json.load(open('/tmp/rod/os.json'))
nom = [o['nom'] for o in OS]; idx = {n: i for i, n in enumerate(nom)}
enf = {}
for o in OS:
    if o['parent']: enf.setdefault(o['parent'], []).append(o['nom'])
segs = []
for o in OS:
    a = np.array(o['pos'])
    if o['bout']: b = np.array(o['bout'])
    else:
        cs = [c for c in enf.get(o['nom'], []) if not (o['nom'] in ('Bassin', 'Poitrine') and (c.startswith('Av') or c.startswith('Ar') or c.startswith('Queue')))]
        b = np.mean([OS[idx[c]]['pos'] for c in cs], 0) if cs else a
    if o['nom'] == 'Poitrine': b = np.array([0, 0.06, -0.17])
    segs.append((a, b, o['r']))
def dseg(Pt, a, b):
    ab = b - a; L = ab @ ab
    t = np.clip(((Pt - a) @ ab) / L, 0, 1) if L > 1e-12 else np.zeros(len(Pt))
    return np.linalg.norm(Pt - (a + t[:, None] * ab), axis=1)
D = np.stack([dseg(P, a, b) - r for a, b, r in segs], 1)
# (côtés : un sommet x>0 ne va pas à une patte gauche, et inversement — sauf tout près du milieu)
for j, n in enumerate(nom):
    if n.startswith(('AvD', 'ArD')): D[P[:, 0] < -0.02, j] = 9
    if n.startswith(('AvG', 'ArG')): D[P[:, 0] > 0.02, j] = 9
os_ = D.argmin(1)
# lissage : un sommet prend l'os le plus fréquent de ses voisins (deux passes) — pas de dents de scie sur les pièces
from scipy.sparse import coo_matrix
n = len(P); e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
for it in range(3):
    M = coo_matrix((np.ones(n), (np.arange(n), os_)), shape=(n, len(nom))).tocsr()
    V = (A @ M).toarray() + M.toarray() * 1.5
    os_ = V.argmax(1)
np.save('/tmp/rod/os_sommet.npy', os_)
cols = np.array([[(h * 97) % 255, (h * 53 + 80) % 255, (h * 191 + 30) % 255] for h in range(len(nom))], float)
np.save('/tmp/rod/col.npy', cols[os_])
for j, nn in enumerate(nom): print(nn, (os_ == j).sum())
