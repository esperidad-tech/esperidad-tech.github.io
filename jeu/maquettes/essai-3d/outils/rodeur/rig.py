# le rôdeur : pose debout (cuite dans le modèle), puis ses mouvements (repos, marche, attaque, coup, mort), os par os
import numpy as np, json
from scipy.spatial.transform import Rotation as Rr
P0 = np.load('/tmp/rod/P.npy'); OSV = np.load('/tmp/rod/os_sommet.npy'); OS = json.load(open('/tmp/rod/os.json'))
import sys; sys.path.insert(0, '/tmp/luth'); from glb import GLB
g = GLB('/home/claude/src/brumeval/jeu/maquettes/essai-3d/origine/golems/rodeur-3d/tripo.glb')
N0 = g.lire(g.j['meshes'][0]['primitives'][0]['attributes']['NORMAL']).astype(float)
# 1. on le tourne (la tête vers +z, comme les autres modèles)
R180 = np.diag([-1, 1, -1.0])
P = P0 @ R180.T; Nn = N0 @ R180.T
nom = [o['nom'] for o in OS]; ix = {n: i for i, n in enumerate(nom)}; par = [ix[o['parent']] if o['parent'] else -1 for o in OS]
J = np.array([o['pos'] for o in OS]) @ R180.T
BOUT = {o['nom']: np.array(o['bout']) @ R180.T for o in OS if o['bout']}
def fk(rot, trans_bassin=np.zeros(3), J=None):
    """rot : nom -> Rotation locale ; rend (R monde, position monde de l'articulation) de chaque os"""
    Rw = [None] * len(OS); Pw = [None] * len(OS)
    for k in range(len(OS)):
        r = rot.get(nom[k], Rr.identity())
        if par[k] < 0: Rw[k] = r; Pw[k] = J[k] + trans_bassin
        else: p = par[k]; Rw[k] = Rw[p] * r; Pw[k] = Pw[p] + Rw[p].apply(J[k] - J[p])
    return Rw, Pw
def rx(deg): return Rr.from_euler('x', deg, degrees=True)
def ry(deg): return Rr.from_euler('y', deg, degrees=True)
def rz(deg): return Rr.from_euler('z', deg, degrees=True)
# 2. la pose debout : chaque morceau de patte prend un angle voulu (0 = droit vers le bas, + = vers l'avant, dans le plan y-z)
def angle(d): return np.degrees(np.arctan2(d[2], -d[1]))
# chaque patte : une famille de poses, de tendue (c=0) à ramassée (c=1) ; on cherche c pour que le dessous de la patte touche le sol
TENDUE = {'Av': [4, 0, 6, 82], 'Ar': [6, -12, 2, 82]}; RAMASSEE = {'Av': [34, -34, 34, 82], 'Ar': [40, -62, 26, 82]}
def angles_patte(c, s): return [TENDUE[c[:2]][i] * (1 - s) + RAMASSEE[c[:2]][i] * s for i in range(4)]
ROULIS = {}
def rot_patte(c, ang):
    pts = [J[ix[c + str(i)]] for i in range(1, 5)] + [BOUT[c + '4']]; out = {}; cumul = 0
    for i in range(4):
        rest = angle(pts[i + 1] - pts[i]); th = rest - ang[i] - cumul; out[c + str(i + 1)] = rx(th); cumul += th
    out[c + '1'] = rz(ROULIS.get(c, 0)) * out[c + '1']
    return out
def x_patte(c, s, pitch):
    r = rot_patte(c, angles_patte(c, s)); r['Bassin'] = rx(pitch); Rw_, Pw_ = fk(r, J=J); k = ix[c + '4']; m = OSV == k
    return (Rw_[k].apply(P[m] - J[k]) + Pw_[k])[:, 0].mean()
def bas_patte(c, s, pitch=0.0):
    r = rot_patte(c, angles_patte(c, s)); r['Bassin'] = rx(pitch)
    if c.startswith('Ar'): pass
    Rw_, Pw_ = fk(r, J=J); y = 1e9
    for i in (3, 4):
        k = ix[c + str(i)]; m = OSV == k
        y = min(y, (Rw_[k].apply(P[m] - J[k]) + Pw_[k])[:, 1].min())
    return y
for passe in range(3):
    # le corps penché (le bassin tourne) pour que les quatre pattes puissent toucher le même sol, le moins penché possible
    meilleur = None
    for pitch in np.arange(-20, 20.1, 1.0):
        lo_ = max(bas_patte(c, 0.0, pitch) for c in ['AvD', 'AvG', 'ArD', 'ArG']); hi_ = min(bas_patte(c, 1.0, pitch) for c in ['AvD', 'AvG', 'ArD', 'ArG'])
        if lo_ + 0.015 < hi_:
            cout = abs(pitch)
            if meilleur is None or cout < meilleur[0]: meilleur = (cout, pitch, lo_, hi_)
    print('penché', meilleur)
    _, PITCH, lo_, hi_ = meilleur
    sol0 = lo_ + min(0.03, (hi_ - lo_) * 0.35)
    debout = {'Bassin': rx(PITCH)}
    for c in ['AvD', 'AvG', 'ArD', 'ArG']:
        lo, hi = 0.0, 1.0
        for it in range(30):
            m_ = (lo + hi) / 2
            if bas_patte(c, m_, PITCH) < sol0: lo = m_
            else: hi = m_
        s_ = (lo + hi) / 2; debout.update(rot_patte(c, angles_patte(c, s_))); print(c, 'ramassé %.2f' % s_, 'bas %.3f' % bas_patte(c, s_, PITCH))
    
    for c in ['AvD', 'AvG', 'ArD', 'ArG']:
        k1 = ix[c + '1']; cote = np.sign(J[k1][0]); xv = 0.12 * cote; xp = x_patte(c, 0.4, PITCH); h = J[k1][1] - sol0
        ROULIS[c] = ROULIS.get(c, 0) - 0.8 * np.degrees(np.arctan2(xp - xv, h))
    print('roulis', {k: round(v, 1) for k, v in ROULIS.items()})
# la tête un peu relevée, la queue un peu moins haute
debout['Cou'] = rx(-30); debout['Tete'] = rx(16); debout['Machoire'] = rx(-6)
Rw, Pw = fk(debout, J=J)
# les sommets dans la pose debout
Pd = np.zeros_like(P); Nd = np.zeros_like(Nn)
for k in range(len(OS)):
    m = OSV == k
    Pd[m] = Rw[k].apply(P[m] - J[k]) + Pw[k]; Nd[m] = Rw[k].apply(Nn[m])
Jd = np.array(Pw)
sol = Pd[:, 1].min(); Pd[:, 1] -= sol; Jd[:, 1] -= sol
print('pose debout : hauteur %.3f (tête %.3f), longueur %.3f' % (Pd[:, 1].max(), Pd[OSV == ix['Tete'], 1].max(), Pd[:, 2].max() - Pd[:, 2].min()))
# 3. on garde la pose debout ; les mouvements sont calculés par mouvements.py (5 décembre : refaits, un vrai loup)
PAT = {}
for c in ['AvD', 'AvG', 'ArD', 'ArG']:
    k = ix[c + '4']; m = OSV == k; V = Pd[m]; bas = V[V[:, 1] < 0.014]
    PAT[c] = {'orteil': [float(bas[:, 2].max()), 0.0], 'talon': [float(bas[:, 2].min()), 0.0]}
np.savez('/tmp/rod/debout.npz', Jd=Jd, par=np.array(par), OSV=OSV)
json.dump({'nom': nom, 'pattes': PAT}, open('/tmp/rod/debout.json', 'w'))
np.save('/tmp/rod/Pd.npy', Pd.astype(np.float32)); np.save('/tmp/rod/Nd.npy', Nd.astype(np.float32)); np.save('/tmp/rod/J0.npy', OSV.astype(np.uint16))
print('pose debout gardée', PAT)
