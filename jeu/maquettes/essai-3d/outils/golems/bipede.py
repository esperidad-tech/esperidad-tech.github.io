# Outils communs aux golems qui tiennent debout (5 décembre) : un squelette posé à la main, une peau en PIÈCES DURES (chaque sommet
# suit un seul os), des poses réglées par quelques chiffres, des jambes qui VISENT un point (deux morceaux : cuisse, jambe), des films.
# Même principe que le rôdeur (outils/rodeur/mouvements.py). Repère : il regarde vers +z, y en haut, sa gauche vers +x.
import numpy as np, json
from scipy.spatial.transform import Rotation as Rr
def rx(d): return Rr.from_euler('x', d, degrees=True)
def ry(d): return Rr.from_euler('y', d, degrees=True)
def rz(d): return Rr.from_euler('z', d, degrees=True)
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def cloche(x, a, b, c=None, d=None): return ss((x - a) / (b - a)) * (1 - (ss((x - c) / (d - c)) if c is not None else 0))
def arc(u, v):
    """la plus petite rotation qui amène la direction u sur v"""
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v); c = np.cross(u, v); s = np.linalg.norm(c); d = float(np.dot(u, v))
    if s < 1e-9: return Rr.identity() if d > 0 else Rr.from_rotvec(np.pi * np.array([1.0, 0, 0]))
    return Rr.from_rotvec(c / s * np.arctan2(s, d))
def seg_dist(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab + 1e-12), 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
class Corps:
    def __init__(s, dos, OS):
        s.dos = dos; s.nom = [o[0] for o in OS]; s.ix = {n: i for i, n in enumerate(s.nom)}; s.par = [s.ix[o[1]] if o[1] else -1 for o in OS]
        s.J = np.array([o[2] for o in OS], float); s.P = np.load(dos + '/P.npy'); s.N = np.load(dos + '/N.npy'); s.I = np.load(dos + '/I.npy'); s.os = np.zeros(len(s.P), int)
    def decouper(s):
        """Le modèle est une seule surface : un triangle à cheval sur deux pièces s'étirerait quand elles bougent. On le donne en entier
           à UNE pièce (celle de la majorité de ses coins) et on dédouble les sommets des coutures : chaque pièce se détache proprement."""
        T = s.I; o = s.os[T]; b = np.where(o[:, 1] == o[:, 2], o[:, 1], o[:, 0]); cle = T.astype(np.int64) * 64 + b[:, None]
        u, inv = np.unique(cle.ravel(), return_inverse=True); s.src = (u // 64).astype(np.int64); s.I = inv.reshape(-1, 3); s.P = s.P[s.src]; s.N = s.N[s.src]; s.os = (u % 64).astype(int)
    def fk(s, rot, racine):
        Rw = [None] * len(s.nom); Pw = [None] * len(s.nom)
        for k, n in enumerate(s.nom):
            r = rot.get(n, Rr.identity()); p = s.par[k]
            if p < 0: Rw[k] = r; Pw[k] = np.asarray(racine, float)
            else: Rw[k] = Rw[p] * r; Pw[k] = Pw[p] + Rw[p].apply(s.J[k] - s.J[p])
        return Rw, Pw
    def sommets(s, rot, racine, echelles=None):
        Rw, Pw = s.fk(rot, racine); V = np.zeros_like(s.P)
        for k in range(len(s.nom)):
            m = s.os == k
            if m.any(): V[m] = Rw[k].apply((s.P[m] - s.J[k]) * (echelles.get(s.nom[k], 1) if echelles else 1)) + Pw[k]
        return V
    # --- une jambe en deux morceaux qui vise un point ---
    def jambe(s, noms, H, Ry, cible):
        k1, k2, k3 = [s.ix[n] for n in noms]; d1 = s.J[k2] - s.J[k1]; d2 = s.J[k3] - s.J[k2]; L1 = np.linalg.norm(d1); L2 = np.linalg.norm(d2)
        v = np.asarray(cible, float) - H; D = np.linalg.norm(v); vn = v / (D + 1e-12); D = float(np.clip(D, abs(L1 - L2) * 1.02 + 1e-4, (L1 + L2) * 0.999))
        a0 = s.J[k3] - s.J[k1]; a0n = a0 / np.linalg.norm(a0); pole0 = d1 - a0n * (d1 @ a0n)
        if np.linalg.norm(pole0) < 1e-4: pole0 = np.array([0, 0, 1.0])
        pole = Ry.apply(pole0); pole = pole - vn * (pole @ vn); pole /= np.linalg.norm(pole) + 1e-12
        a = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = np.sqrt(max(L1 * L1 - a * a, 0)); K = H + vn * a + pole * h; A = H + vn * D
        return arc(Ry.apply(d1), K - H) * Ry, arc(Ry.apply(d2), A - K) * Ry
def poids_cr(ts, t):
    n = len(ts); t = min(max(t, ts[0]), ts[-1]); i = max(0, min(n - 2, int(np.searchsorted(ts, t, side='right')) - 1))
    D = ts[i + 1] - ts[i]; u = (t - ts[i]) / D; h00 = 2 * u**3 - 3 * u**2 + 1; h10 = u**3 - 2 * u**2 + u; h01 = -2 * u**3 + 3 * u**2; h11 = u**3 - u**2
    w = {i: h00, i + 1: h01}
    def aj(k, v): w[k] = w.get(k, 0) + v
    if i > 0: d = ts[i + 1] - ts[i - 1]; aj(i + 1, h10 * D / d); aj(i - 1, -h10 * D / d)
    else: aj(i + 1, h10); aj(i, -h10)
    if i + 2 < n: d = ts[i + 2] - ts[i]; aj(i + 2, h11 * D / d); aj(i, -h11 * D / d)
    else: aj(i + 1, h11); aj(i, -h11)
    return w
class Bipede(Corps):
    """os attendus : Hips, Torse, Tete, BrasG, BrasD, CuisseG, JambeG, LeftFoot, CuisseD, JambeD, RightFoot (+ d'autres, libres : 'extra')"""
    DEF = dict(bx=0, by=0, bz=0, bt=0, bl=0, br=0, tt=0, tl=0, tr=0, ht=0, hl=0, hr=0,
               agp=0, agr=0, agl=0, adp=0, adr=0, adl=0,                       # bras : p = levé vers l'avant, r = écarté, l = tourné
               pgx=0, pgy=0, pgz=0, pgt=0, pgl=0, pdx=0, pdy=0, pdz=0, pdt=0, pdl=0)   # pieds : où ils sont (par rapport à debout), pointe baissée, tournés
    def pose(s, p, extra=None):
        """p : les chiffres de la pose → (rotations locales par os, place du bassin). extra(p, Rw) -> {os: rotation locale} pour les os en plus"""
        q = {**s.DEF, **p}; J = s.J; ix = s.ix
        Rb = ry(q['bl']) * rz(q['br']) * rx(q['bt']); B = J[ix['Hips']] + np.array([q['bx'], q['by'], q['bz']])
        r = {'Hips': Rb, 'Torse': ry(q['tl']) * rz(q['tr']) * rx(q['tt']), 'Tete': ry(q['hl']) * rz(q['hr']) * rx(q['ht'])}
        r['BrasG'] = ry(q['agl']) * rz(-q['agr']) * rx(-q['agp']); r['BrasD'] = ry(q['adl']) * rz(q['adr']) * rx(-q['adp'])
        for c, (cu, ja, pi) in {'g': ('CuisseG', 'JambeG', 'LeftFoot'), 'd': ('CuisseD', 'JambeD', 'RightFoot')}.items():
            H = B + Rb.apply(J[ix[cu]] - J[ix['Hips']]); Ryj = ry(q['bl'] * 0.5 + q['p%sl' % c])
            cible = J[ix[pi]] + np.array([q['p%sx' % c], q['p%sy' % c], q['p%sz' % c]])
            R1, R2 = s.jambe((cu, ja, pi), H, Ryj, cible); R3 = ry(q['p%sl' % c]) * rx(q['p%st' % c])
            r[cu] = Rb.inv() * R1; r[ja] = R1.inv() * R2; r[pi] = R2.inv() * R3
        if extra: r.update(extra(q, r))
        return r, B
    def film_cles(s, cles, T, extra=None, couche=None, fps=30):
        """cles : [(t, {chiffres})] ; une courbe souple passe par les poses ; couche(t, q) : retouches au fil du temps"""
        ts = [k[0] for k in cles]; noms = set(s.DEF) | {a for k in cles for a in k[1]}; ps = [{a: k[1].get(a, s.DEF.get(a, 0)) for a in noms} for k in cles]
        out = []
        for t in np.linspace(0, T, int(round(T * fps)) + 1):
            w = poids_cr(ts, t); q = {a: sum(w[i] * ps[i][a] for i in w) for a in noms}
            if couche: couche(t, q)
            out.append(s.pose(q, extra))
        return out
    def film_boucle(s, f, T, extra=None, fps=30):
        return [s.pose(f(u % 1.0), extra) for u in np.linspace(0, 1, int(round(T * fps)) + 1)]
    def pas(s, u, S, beta, lever, dec=0.5, zt=None):
        """les deux pieds d'une marche : chacun se pose, recule sous le corps, se lève, revient. Rend les chiffres des pieds."""
        q = {}; zt = S * beta / 2 if zt is None else zt
        for c, f in (('g', 0.0), ('d', dec)):
            ph = (u - f) % 1.0
            if ph < beta: z = zt - S * ph; y = 0.0; t = 14 * ss((ph / beta - 0.6) / 0.4)
            else:
                k = (ph - beta) / (1 - beta); z0 = zt - S * beta; v = -S * (1 - beta); h00 = 2 * k**3 - 3 * k**2 + 1; h10 = k**3 - 2 * k**2 + k; h01 = -2 * k**3 + 3 * k**2; h11 = k**3 - k**2
                z = h00 * z0 + h10 * v * 0.5 + h01 * zt + h11 * v * 0.6; y = lever * np.sin(np.pi * k ** 0.85) ** 1.2; t = 14 + 10 * cloche(k, 0, 0.3, 0.4, 0.8) - 30 * ss((k - 0.55) / 0.4)
            q['p%sz' % c] = z; q['p%sy' % c] = y; q['p%st' % c] = t
        return q
    def ecrire(s, films, sortie, ren=None):
        """films : nom -> (liste de (rotations, place du bassin), durée)"""
        ren = ren or {}; clips = {}
        for cn, (im, T) in films.items():
            clips[cn] = {'t': np.linspace(0, T, len(im)).tolist(), 'rot': {ren.get(k, k): [r.get(k, Rr.identity()).as_quat().tolist() for r, _ in im] for k in s.nom}, 'bassin': [np.asarray(B).tolist() for _, B in im]}
        os_out = [{'nom': ren.get(n, n), 'parent': (ren.get(s.nom[s.par[k]], s.nom[s.par[k]]) if s.par[k] >= 0 else None), 'pos': s.J[k].tolist()} for k, n in enumerate(s.nom)]
        json.dump({'os': os_out, 'clips': clips}, open(sortie + '/rig.json', 'w'))
        np.save(sortie + '/Pd.npy', s.P.astype(np.float32)); np.save(sortie + '/Nd.npy', s.N.astype(np.float32)); np.save(sortie + '/J0.npy', s.os.astype(np.uint16))
        np.save(sortie + '/src.npy', getattr(s, 'src', np.arange(len(s.P))).astype(np.uint32)); np.save(sortie + '/I2.npy', s.I.astype(np.uint32))
