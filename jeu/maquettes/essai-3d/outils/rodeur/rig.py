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
# 3. les mouvements (rotations locales par rapport à la pose debout ; le bassin peut bouger)
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def pose_marche(t, T=0.9, A=24, lev=1.0):
    r = {}; ph = {'AvD': 0.0, 'ArG': 0.0, 'AvG': 0.5, 'ArD': 0.5}
    for c, f in ph.items():
        p = (t / T + f) % 1.0; st = 0.62
        if p < st: a = A * (1 - 2 * p / st); lift = 0
        else: q = (p - st) / (1 - st); a = -A + 2 * A * ss(q); lift = np.sin(np.pi * q) * lev
        av = c.startswith('Av')
        r[c + '1'] = rx(-a)
        if av: r[c + '2'] = rx(-28 * lift); r[c + '3'] = rx(55 * lift); r[c + '4'] = rx(-20 * lift)
        else: r[c + '2'] = rx(30 * lift); r[c + '3'] = rx(-45 * lift); r[c + '4'] = rx(25 * lift)
    w = 2 * np.pi * t / T
    r['Bassin'] = rz(2.5 * np.sin(w)) * rx(1.5 * np.sin(2 * w))
    r['Poitrine'] = rx(-2 * np.sin(2 * w + 0.6)) * ry(3 * np.sin(w))
    r['Cou'] = rx(3 * np.sin(2 * w + 1.4)); r['Tete'] = rx(-2 * np.sin(2 * w + 1.8))
    r['Machoire'] = rx(-4 - 4 * np.sin(w * 0.5) ** 2)
    for i in range(1, 5): r['Queue%d' % i] = ry(10 * np.sin(w - 0.7 * i)) * rx(-4)
    tr = np.array([0, -0.006 * np.cos(2 * w), 0])
    return r, tr
def pose_repos(t, T=2.4):
    w = 2 * np.pi * t / T; r = {}
    r['Poitrine'] = rx(1.2 * np.sin(w)); r['Cou'] = ry(9 * np.sin(w * 0.5 * 2)) * rx(2 * np.sin(w))
    r['Tete'] = rz(4 * np.sin(w + 1)); r['Machoire'] = rx(-3 - 9 * max(0, np.sin(w * 2)) ** 3)
    for i in range(1, 5): r['Queue%d' % i] = ry(7 * np.sin(w - 0.6 * i)) * rx(-3)
    return r, np.array([0, 0.003 * np.sin(w), 0])
def pose_attaque(t, T=1.2):
    # 0 → 0,6 T : il se ramasse (la zone rouge se remplit) ; 0,6 → 0,72 : il bondit, la gueule s'ouvre ; 0,7 : elle claque ; puis il revient
    u = t / T; r = {}; tr = np.zeros(3)
    a = ss(u / 0.6) * (1 - ss((u - 0.62) / 0.08))     # le ramassé
    b = ss((u - 0.6) / 0.1) * (1 - ss((u - 0.78) / 0.22))   # le bond
    gueule = ss(u / 0.6) * 30 * (1 - ss((u - 0.68) / 0.04)) + 6 * ss((u - 0.72) / 0.1) * (1 - ss((u - 0.85) / 0.15))
    tr = np.array([0, -0.035 * a + 0.03 * b, -0.04 * a + 0.13 * b])
    r['Bassin'] = rx(6 * a - 6 * b)
    r['Poitrine'] = rx(5 * a - 4 * b)
    r['Cou'] = rx(14 * a - 16 * b); r['Tete'] = rx(-8 * a - 6 * b); r['Machoire'] = rx(-gueule)
    for c in ['AvD', 'AvG']:
        r[c + '1'] = rx(14 * a - 38 * b); r[c + '2'] = rx(-30 * a + 10 * b); r[c + '3'] = rx(30 * a); r[c + '4'] = rx(-8 * a)
    for c in ['ArD', 'ArG']:
        r[c + '1'] = rx(-22 * a + 30 * b); r[c + '2'] = rx(30 * a - 10 * b); r[c + '3'] = rx(-28 * a + 12 * b); r[c + '4'] = rx(18 * a)
    for i in range(1, 5): r['Queue%d' % i] = rx(-10 * a - 6) * ry(14 * np.sin(u * 20) * a)
    return r, tr
def pose_coup(t, T=0.5):
    u = t / T; k = np.sin(np.pi * min(1, u / 0.25)) if u < 0.25 else 1 - ss((u - 0.25) / 0.75); k = max(0, k)
    r = {'Poitrine': rx(-8 * k), 'Cou': rx(-16 * k), 'Tete': rx(-6 * k), 'Machoire': rx(-20 * k), 'Bassin': rx(-3 * k)}
    for c in ['AvD', 'AvG']: r[c + '1'] = rx(10 * k)
    for i in range(1, 5): r['Queue%d' % i] = rx(8 * k)
    return r, np.array([0, 0.01 * k, -0.04 * k])
def pose_mort(t, T=1.6):
    u = t / T; a = ss(u / 0.25) * (1 - ss((u - 0.25) / 0.25)); f = ss((u - 0.2) / 0.45); r_ = ss((u - 0.45) / 0.4)
    r = {'Cou': rx(-25 * a + 28 * f), 'Tete': rx(-10 * a + 15 * f), 'Machoire': rx(-28 * a - 10 * f)}
    for c in ['AvD', 'AvG']: r[c + '1'] = rx(-35 * f); r[c + '2'] = rx(80 * f); r[c + '3'] = rx(-40 * f)
    for c in ['ArD', 'ArG']: r[c + '1'] = rx(-40 * f); r[c + '2'] = rx(70 * f); r[c + '3'] = rx(-60 * f)
    r['Bassin'] = rz(38 * r_) * rx(4 * f)
    for i in range(1, 5): r['Queue%d' % i] = rx(12 * f) * ry(10 * (1 - f) * np.sin(u * 25))
    return r, np.array([0, -0.12 * f, 0])
CLIPS = {'repos': (pose_repos, 2.4), 'marche': (pose_marche, 0.9), 'attaque': (pose_attaque, 1.2), 'coup': (pose_coup, 0.5), 'mort': (pose_mort, 1.6)}
clips = {}
for cn, (f, T) in CLIPS.items():
    n = int(round(T * 30)) + 1; ts = np.linspace(0, T, n); pistes = {k: [] for k in nom}; trs = []
    for t in ts:
        r, tr = f(t, T)
        for k in nom: pistes[k].append((r.get(k, Rr.identity())).as_quat().tolist())
        trs.append((Jd[0] + tr).tolist())
    clips[cn] = {'t': ts.tolist(), 'rot': pistes, 'bassin': trs}
# noms des pieds pour la mesure du pas du jeu (mesurerPas cherche LeftFoot / RightFoot) : les pattes arrière
REN = {'ArG4': 'LeftFoot', 'ArD4': 'RightFoot'}
os_out = [{'nom': REN.get(n, n), 'parent': (REN.get(OS[par[k]]['nom'], OS[par[k]]['nom']) if par[k] >= 0 else None), 'pos': Jd[k].tolist()} for k, n in enumerate(nom)]
for c in clips.values(): c['rot'] = {REN.get(k, k): v for k, v in c['rot'].items()}
json.dump({'os': os_out, 'clips': clips}, open('/tmp/rod/rig.json', 'w'))
np.save('/tmp/rod/Pd.npy', Pd.astype(np.float32)); np.save('/tmp/rod/Nd.npy', Nd.astype(np.float32)); np.save('/tmp/rod/J0.npy', OSV.astype(np.uint16))
print('ok', {k: len(v['t']) for k, v in clips.items()})
