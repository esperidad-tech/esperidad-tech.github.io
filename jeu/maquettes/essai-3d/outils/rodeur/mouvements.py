# Les mouvements du rôdeur, calculés (5 décembre, refaits : « un vrai saut de loup, pas un truc tout rigide »).
# Chaque patte VISE un point (au sol ou sous le corps) : elle se plie et se tend toute seule, en gardant son zigzag de patte.
# Le dos se creuse et s'arrondit (le bassin et la poitrine tournent l'un contre l'autre), la tête reste droite, la queue suit en retard.
import numpy as np, json
from scipy.spatial.transform import Rotation as Rr
DOS = '/tmp/rod'
Z = np.load(DOS + '/debout.npz'); Jd = Z['Jd']; par = Z['par'].tolist(); INFO = json.load(open(DOS + '/debout.json')); nom = INFO['nom']; ix = {n: i for i, n in enumerate(nom)}
PATTES = ['AvD', 'AvG', 'ArD', 'ArG']; iB, iP = ix['Bassin'], ix['Poitrine']
def rx(d): return Rr.from_euler('x', d, degrees=True)
def ry(d): return Rr.from_euler('y', d, degrees=True)
def rz(d): return Rr.from_euler('z', d, degrees=True)
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def cloche(x, a, b, c=None, d=None):   # monte de a à b, (reste), redescend de c à d
    return ss((x - a) / (b - a)) * (1 - (ss((x - c) / (d - c)) if c is not None else 0))
# ---------------- une patte : trois morceaux en zigzag + le pied ----------------
TEN = {'Av': np.array([4., 0, 6]), 'Ar': np.array([6., -12, 2])}; RAM = {'Av': np.array([34., -34, 34]), 'Ar': np.array([40., -62, 26])}
class Patte:
    def __init__(s, c):
        s.c = c; s.av = c.startswith('Av'); s.ks = [ix[c + str(i)] for i in range(1, 5)]; pts = Jd[s.ks]; v = pts[1:] - pts[:-1]
        s.L = np.hypot(v[:, 1], v[:, 2]); s.A0 = np.degrees(np.arctan2(v[:, 2], -v[:, 1])); s.dA = RAM[c[:2]] - TEN[c[:2]]
        s.s0 = float(np.mean((s.A0 - TEN[c[:2]]) / s.dA))          # (où elle en est, debout, entre tendue 0 et ramassée 1)
        s.hanche0 = pts[0]; s.j4 = pts[3]; s.cote = np.sign(pts[0][0])
        s.orteil = np.array([pts[3][0], 0, INFO['pattes'][c]['orteil'][0]]); s.talon = np.array([pts[3][0], 0, INFO['pattes'][c]['talon'][0]])
        s.ds = np.linspace(-0.25 - s.s0, 2.15 - s.s0, 240); e = np.array([s.bout(x) for x in s.ds]); s.lon = np.hypot(e[:, 0], e[:, 1])
        k = int(np.argmax(s.lon)); s.ds = s.ds[k:]; s.lon = s.lon[k:]   # (au-delà, elle ne s'allonge plus)
    def bout(s, ds):
        A = np.radians(s.A0 + ds * s.dA); return np.array([np.sum(s.L * np.sin(A)), -np.sum(s.L * np.cos(A))])   # (z, y)
    def resoudre(s, dz, dy):
        d = np.hypot(dz, dy); ds = float(np.interp(-d, -s.lon, s.ds)); e = s.bout(ds)
        phi = np.degrees(np.arctan2(dz, -dy) - np.arctan2(e[0], -e[1]))
        return s.A0 + ds * s.dA + phi, max(0.0, d - s.lon[0])
LEG = {c: Patte(c) for c in PATTES}
# ---------------- une pose : le corps, puis les pattes qui visent ----------------
DEF = dict(mx=0, my=0, mz=0, pb=0, pp=0, lb=0, lp=0, rb=0, rp=0, cou=0, tete=0, cl=0, tl=0, tr=0, gueule=0,
           q1=0, q2=0, q3=0, q4=0, ql1=0, ql2=0, ql3=0, ql4=0, eAv=0, eAr=0)
def corps(p):
    M = Jd[iP] + np.array([p['mx'], p['my'], p['mz']])
    Rbl = ry(p['lb']) * rz(p['rb']); Rb = Rbl * rx(-p['pb']); Rpl = ry(p['lp']) * rz(p['rp']); Rp = Rpl * rx(-p['pp'])
    B = M - Rb.apply(Jd[iP] - Jd[iB])
    return dict(M=M, Rb=Rb, Rp=Rp, Rbl=Rbl, Rpl=Rpl, B=B)
def hanche(c, C):
    L = LEG[c]; return C['M'] + C['Rp'].apply(L.hanche0 - Jd[iP]) if L.av else C['B'] + C['Rb'].apply(L.hanche0 - Jd[iB])
def cible(c, spec, C, p4, avance=0.0):
    """où va l'articulation du pied. 's' : par rapport à sa place debout, au sol (il roule sur l'orteil si le talon se lève) ;
       'c' : par rapport à la hanche, dans le repère du morceau de corps qui la porte"""
    mode, z, y = spec[0], spec[1], spec[2]; L = LEG[c]
    if mode == 'c': return hanche(c, C) + (C['Rp'] if L.av else C['Rb']).apply([0, y, z])
    piv = L.orteil if p4 >= 0 else L.talon
    return piv + np.array([0, y, z - avance]) - rx(p4).apply(piv - L.j4)
MANQUE = {}
def rotations(p, cibles, p4s):
    """p : paramètres du corps ; cibles : c -> point visé (monde) ; p4s : c -> pied (0 à plat, + talon levé) → rotations locales, place du bassin"""
    C = corps(p); r = {'Bassin': C['Rb'], 'Poitrine': C['Rb'].inv() * C['Rp']}
    Rc = C['Rpl'] * ry(p['cl']) * rx(-p['cou']); Rt = C['Rpl'] * ry(p['cl'] + p['tl']) * rz(p['tr']) * rx(-p['tete'])
    r['Cou'] = C['Rp'].inv() * Rc; r['Tete'] = Rc.inv() * Rt; r['Machoire'] = rx(-p['gueule'])
    for i in range(1, 5): r['Queue%d' % i] = ry(p['ql%d' % i]) * rx(p['q%d' % i])
    for c in PATTES:
        L = LEG[c]; Rl = C['Rpl'] if L.av else C['Rbl']; prev = C['Rp'] if L.av else C['Rb']
        d = Rl.inv().apply(cibles[c] - hanche(c, C)); A, manque = L.resoudre(d[2], d[1]); MANQUE[c] = max(MANQUE.get(c, 0), manque)
        ec = rz((p['eAv'] if L.av else p['eAr']) * L.cote)
        for i in range(3):
            Rw = Rl * ec * rx(-(A[i] - L.A0[i])); r[c + str(i + 1)] = prev.inv() * Rw; prev = Rw
        Rw = Rl * rx(p4s[c]); r[c + '4'] = prev.inv() * Rw
    return r, C['B']
def pattes_de(k):   # 'Av' / 'Ar' valent pour les deux pattes
    out = {}
    for c in PATTES: out[c] = k.get(c, k.get(c[:2], ('s', 0, 0, 0)))
    return out
# ---------------- les mouvements à poses-clés (une courbe souple passe par les poses) ----------------
def poids_cr(ts, t):
    """les poids des 4 poses voisines (courbe de Catmull-Rom, temps inégaux)"""
    n = len(ts); t = min(max(t, ts[0]), ts[-1]); i = max(0, min(n - 2, int(np.searchsorted(ts, t, side='right')) - 1))
    D = ts[i + 1] - ts[i]; u = (t - ts[i]) / D; h00 = 2 * u**3 - 3 * u**2 + 1; h10 = u**3 - 2 * u**2 + u; h01 = -2 * u**3 + 3 * u**2; h11 = u**3 - u**2
    w = {i: h00, i + 1: h01}
    def aj(k, v): w[k] = w.get(k, 0) + v
    if i > 0: d = ts[i + 1] - ts[i - 1]; aj(i + 1, h10 * D / d); aj(i - 1, -h10 * D / d)
    else: aj(i + 1, h10); aj(i, -h10)
    if i + 2 < n: d = ts[i + 2] - ts[i]; aj(i + 2, h11 * D / d); aj(i, -h11 * D / d)
    else: aj(i + 1, h11); aj(i, -h11)
    return w
def clip_cles(cles, T, avance=None, extra=None, fps=30):
    """cles : [(t, {paramètres, 'Av':…, 'Ar':…, 'AvD':…})] ; avance(t) : de combien le jeu l'a déjà fait avancer (pattes posées = fixes au sol)"""
    ts = [k[0] for k in cles]; ps = [{**DEF, **{a: b for a, b in k[1].items() if a in DEF}} for k in cles]; pat = [pattes_de(k[1]) for k in cles]
    n = int(round(T * fps)) + 1; out = []
    for t in np.linspace(0, T, n):
        w = poids_cr(ts, t); p = {a: sum(w[i] * ps[i][a] for i in w) for a in DEF}
        p4 = {c: sum(w[i] * pat[i][c][3] for i in w) for c in PATTES}; hy = {c: 0.0 for c in PATTES}
        if extra: extra(t, p, p4, hy)
        C = corps(p); av = avance(t) if avance else 0.0
        cib = {c: sum(w[i] * cible(c, pat[i][c], C, p4[c], av) for i in w) + np.array([0, hy[c], 0]) for c in PATTES}
        out.append(rotations(p, cib, p4))
    return out
# ---------------- les allures (en boucle) : chaque patte se pose, recule sous le corps, se lève, revient ----------------
def allure(u, S, beta, TD, ZT, H, corps_de, pic=0.5, k0=1.0, k1=1.0, lever=38):
    K0 = k0 if isinstance(k0, dict) else {'Av': k0, 'Ar': k0}
    p = {**DEF, **corps_de(u)}; C = corps(p); cib = {}; p4 = {}
    for c in PATTES:
        g = c[:2]; ph = (u - TD[c]) % 1.0; zt = ZT[g]
        if ph < beta:
            q = ph / beta; z = zt - S * ph; y = 0.0; a = lever * ss((q - 0.55) / 0.45) - 10 * (1 - ss(q / 0.2))
        else:
            q = (ph - beta) / (1 - beta); z0 = zt - S * beta; v = -S * (1 - beta)
            h00 = 2 * q**3 - 3 * q**2 + 1; h10 = q**3 - 2 * q**2 + q; h01 = -2 * q**3 + 3 * q**2; h11 = q**3 - q**2
            z = h00 * z0 + h10 * v * K0[g] + h01 * zt + h11 * v * k1
            y = H[g] * np.sin(np.pi * q ** (np.log(0.5) / np.log(pic[g] if isinstance(pic, dict) else pic))) ** 1.15
            a = lever + (62 - lever) * cloche(q, 0, 0.3, 0.35, 0.8) - (lever + 10) * ss((q - 0.55) / 0.4)
        p4[c] = a; cib[c] = cible(c, ('s', z, y), C, a)
    return rotations(p, cib, p4)
S_COURSE, T_COURSE = 0.80, 0.62; S_MARCHE, T_MARCHE = 0.50, 0.74
def corps_course(u):
    w = 2 * np.pi; tang = 9 * np.sin(w * (u - 0.02)); pli = 15 * np.cos(w * (u - 0.93))
    d = dict(my=-0.05 - 0.012 * np.cos(2 * w * (u - 0.2)) + 0.02 * pli / 15, pb=tang + 0.55 * pli, pp=tang - 0.45 * pli)
    tr = 8 * np.sin(w * (u - 0.10)); d.update(cou=-10 + 0.35 * tr, tete=3 - 0.15 * tr, gueule=7 + 5 * np.sin(w * u))
    for i in range(1, 5): d['q%d' % i] = [-16, -10, -12, -18][i - 1] + 0.5 * d['pb'] * (i == 1) + 9 * np.sin(w * (u - 0.12 * i) + 2.2); d['ql%d' % i] = 3 * np.sin(w * (u - 0.1 * i))
    return d
def course(u):
    return allure(u, S_COURSE, 0.30, {'ArG': 0.00, 'ArD': 0.09, 'AvD': 0.47, 'AvG': 0.56}, {'Ar': 0.07, 'Av': 0.17}, {'Ar': 0.10, 'Av': 0.13}, corps_course, pic={'Ar': 0.42, 'Av': 0.5}, k0={'Ar': 1.7, 'Av': 1.0}, lever=45)
def corps_marche(u):
    w = 2 * np.pi; d = dict(my=-0.02 - 0.007 * np.cos(2 * w * (u - 0.14)), pb=1.5 * np.sin(2 * w * u), pp=-1.5 * np.sin(2 * w * u + 0.5),
                            lb=3.5 * np.sin(w * (u + 0.1)), lp=-3 * np.sin(w * (u + 0.1)), rb=2 * np.sin(w * (u + 0.3)), mx=0.006 * np.sin(w * (u + 0.25)))
    d.update(cou=-4 + 2.5 * np.sin(2 * w * (u - 0.2)), tete=1 - 1.5 * np.sin(2 * w * (u - 0.25)), gueule=5 + 3 * np.sin(w * u) ** 2)
    for i in range(1, 5): d['q%d' % i] = [-8, -4, -4, -6][i - 1] + 3 * np.sin(2 * w * (u - 0.1 * i)); d['ql%d' % i] = 11 * np.sin(w * (u - 0.14 * i))
    return d
def marche(u):
    return allure(u, S_MARCHE, 0.54, {'AvD': 0.0, 'ArG': 0.03, 'AvG': 0.5, 'ArD': 0.53}, {'Ar': 0.135, 'Av': 0.145}, {'Ar': 0.055, 'Av': 0.07}, corps_marche, pic=0.45, k0=0.6, k1=0.5, lever=30)
def clip_boucle(f, T, fps=30):
    n = int(round(T * fps)) + 1; return [f(u % 1.0) for u in np.linspace(0, 1, n)]
# ---------------- le repos ----------------
def repos():
    T = 2.4; out = []
    for t in np.linspace(0, T, int(T * 30) + 1):
        w = 2 * np.pi * t / T; p = {**DEF}
        p.update(my=0.004 * np.sin(w) - 0.004, pp=1.2 * np.sin(w), mx=0.007 * np.sin(w * 0.5), rb=1.2 * np.sin(w * 0.5), cou=2 * np.sin(w) - 2, cl=5 * np.sin(w * 0.5), tl=7 * np.sin(w * 0.5 + 0.4), tr=3 * np.sin(w + 1),
                 gueule=4 + 9 * max(0, np.sin(w * 2)) ** 3)
        for i in range(1, 5): p['ql%d' % i] = 9 * np.sin(w - 0.6 * i); p['q%d' % i] = -3 + 2 * np.sin(w * 2 - 0.5 * i)
        C = corps(p); out.append(rotations(p, {c: cible(c, ('s', 0, 0), C, 0) for c in PATTES}, {c: 0 for c in PATTES}))
    return out
# ---------------- il guette (la zone rouge se remplit) : il se ramasse, l'arrière-train frétille, il se charge ----------------
FIN_GUETTE = dict(my=-0.135, mz=-0.075, pb=11, pp=-5, cou=-20, tete=10, gueule=18, q1=10, q2=8, q3=6, q4=4)
def guette():
    cles = [(0, {}),
            (0.28, dict(my=-0.09, mz=-0.02, pb=3, pp=-7, cou=-14, tete=6, gueule=8, q1=-10, q2=-6, q3=-6, q4=-8)),
            (0.75, dict(my=-0.11, mz=-0.045, pb=6, pp=-8, cou=-18, tete=8, gueule=11, q1=4, q2=6, q3=8, q4=10)),
            (1.10, FIN_GUETTE)]
    def extra(t, p, p4, hy):
        e = cloche(t, 0.3, 0.5, 0.92, 1.08); f = 2 * np.pi * 3.6 * t
        p['lb'] += 6 * e * np.sin(f); p['mx'] += 0.006 * e * np.sin(f); p['rb'] += 2.5 * e * np.sin(f + 1)
        hy['ArG'] += 0.018 * e * max(0, np.sin(f)); hy['ArD'] += 0.018 * e * max(0, -np.sin(f))
        for i in range(1, 5): p['ql%d' % i] += 20 * cloche(t, 0.2, 0.4, 0.95, 1.1) * np.sin(2 * np.pi * 2.3 * t - 0.6 * i)
    return clip_cles(cles, 1.10, extra=extra)
# ---------------- il bondit (0,6 s dans le jeu ; le film suit le saut) : détente, vol étiré, les pattes avant qui s'abattent ----------------
L_SAUT = 1.5   # (de combien le jeu le fait avancer pendant le saut, en mesures du modèle : pour que ses pattes arrière restent au sol à la détente)
FIN_SAUT = dict(my=-0.07, pb=-2, pp=-24, cou=-12, tete=2, gueule=30, q1=6, q2=4, q3=0, q4=-4, Av=('c', 0.14, -0.18, 0), Ar=('c', 0.10, -0.24, 10))
def saut():
    cles = [(0, FIN_GUETTE),
            (0.045, dict(my=-0.06, mz=-0.01, pb=20, pp=26, cou=-4, tete=6, gueule=22, q1=2, q2=0, q3=-4, q4=-8, Ar=('s', 0, 0, 22), Av=('c', 0.06, -0.19, 30))),
            (0.085, dict(my=0.01, mz=0.02, pb=15, pp=24, cou=-4, tete=5, gueule=24, q1=-8, q2=-8, q3=-10, q4=-14, Ar=('s', 0, 0.0, 58), Av=('c', 0.10, -0.15, 45))),
            (0.18, dict(my=0.07, pb=9, pp=16, cou=-4, tete=4, gueule=26, q1=-12, q2=-8, q3=-10, q4=-14, Ar=('c', -0.27, -0.16, 62), Av=('c', 0.13, -0.15, 40))),
            (0.30, dict(my=0.10, pb=2, pp=2, cou=-6, tete=3, gueule=32, q1=-6, q2=-6, q3=-8, q4=-12, Ar=('c', -0.21, -0.20, 50), Av=('c', 0.24, -0.14, 5))),
            (0.42, dict(my=0.07, pb=-4, pp=-14, cou=-10, tete=1, gueule=36, q1=4, q2=0, q3=-4, q4=-8, Ar=('c', -0.04, -0.19, 30), Av=('c', 0.26, -0.19, -25))),
            (0.54, dict(my=0.0, pb=-6, pp=-22, cou=-12, tete=1, gueule=36, q1=10, q2=6, q3=2, q4=-2, Ar=('c', 0.06, -0.22, 14), Av=('c', 0.20, -0.24, -18))),
            (0.60, FIN_SAUT)]
    return clip_cles(cles, 0.60, avance=lambda t: L_SAUT * t / 0.6)
# ---------------- il retombe sur sa proie (après un plaquage réussi) ----------------
def reception():
    cles = [(0, dict(my=0.02, pb=-6, pp=-22, cou=-12, tete=1, gueule=34, q1=10, q2=6, q3=2, q4=-2, Av=('s', 0.04, 0, 0), Ar=('c', 0.06, -0.22, 14))),
            (0.10, dict(my=-0.11, mz=0.02, pb=6, pp=-17, cou=-24, tete=-6, gueule=30, q1=14, q2=12, q3=8, q4=4, Av=('s', 0.04, 0, 0), Ar=('s', 0.03, 0, 0))),
            (0.26, dict(my=-0.075, mz=0.01, pb=3, pp=-11, cou=-22, tete=-8, gueule=20, q1=16, q2=14, q3=10, q4=8, Av=('s', 0.04, 0, 0), Ar=('s', 0.03, 0, 0))),
            (0.50, dict(my=-0.035, pb=1, pp=-6, cou=-16, tete=-4, gueule=14, q1=10, q2=8, q3=6, q4=4, Av=('s', 0.02, 0, 0), Ar=('s', 0.01, 0, 0)))]
    def extra(t, p, p4, hy):
        for i in range(1, 5): p['ql%d' % i] += 16 * cloche(t, 0.1, 0.2, 0.4, 0.5) * np.sin(2 * np.pi * 3 * t - 0.6 * i)
    return clip_cles(cles, 0.50, extra=extra)
# ---------------- il s'étale (plaquage raté) : il s'écrase, glisse sur le ventre, secoue la tête, se relève ----------------
def etale():
    cles = [(0, FIN_SAUT),
            (0.10, dict(my=-0.17, mz=0.02, pb=8, pp=-13, cou=-28, tete=14, gueule=10, eAv=22, eAr=6, q1=12, q2=10, q3=6, q4=2, Av=('s', 0.15, 0, -8), Ar=('s', 0.02, 0, 0))),
            (0.22, dict(my=-0.205, mz=0.03, pb=-1, pp=-5, cou=-32, tete=18, gueule=6, eAv=30, eAr=24, q1=-16, q2=-12, q3=-10, q4=-10, Av=('s', 0.17, 0, -8), Ar=('s', -0.15, 0, 55))),
            (0.52, dict(my=-0.2, mz=0.02, pb=-1, pp=-2, cou=-14, tete=8, gueule=12, eAv=28, eAr=22, q1=-14, q2=-10, q3=-8, q4=-8, Av=('s', 0.16, 0, -6), Ar=('s', -0.15, 0, 50))),
            (0.76, dict(my=-0.10, mz=-0.01, pb=-3, pp=11, cou=-8, tete=2, gueule=10, eAv=8, eAr=10, q1=-4, q2=-2, q3=0, q4=0, Av=('s', 0.05, 0, 0), Ar=('s', -0.05, 0, 20))),
            (1.0, {})]
    def extra(t, p, p4, hy):
        p['tl'] += 16 * cloche(t, 0.36, 0.44, 0.62, 0.72) * np.sin(2 * np.pi * 6 * (t - 0.36))
        hy['ArG'] += 0.03 * cloche(t, 0.74, 0.82, 0.86, 0.96); hy['ArD'] += 0.03 * cloche(t, 0.68, 0.76, 0.8, 0.9); hy['AvD'] += 0.03 * cloche(t, 0.6, 0.68, 0.72, 0.8); hy['AvG'] += 0.03 * cloche(t, 0.66, 0.74, 0.78, 0.86)
    return clip_cles(cles, 1.0, extra=extra)
# ---------------- il mord (le jeu : il se ramasse 0,5 s, puis ça claque) ----------------
def mord():
    cles = [(0, {}),
            (0.14, dict(my=-0.03, mz=-0.03, cou=6, tete=-4, gueule=10, q1=4, q2=4, q3=2, q4=2)),
            (0.42, dict(my=-0.07, mz=-0.085, pb=7, pp=-3, cou=15, tete=-15, gueule=34, q1=14, q2=12, q3=8, q4=6)),
            (0.50, dict(my=-0.05, mz=0.13, pb=-3, pp=-8, cou=-22, tete=6, gueule=40, q1=-6, q2=-4, q3=-6, q4=-8, AvD=('s', 0.09, 0.035, 10))),
            (0.54, dict(my=-0.05, mz=0.15, pb=-3, pp=-9, cou=-25, tete=3, gueule=0, q1=-10, q2=-8, q3=-8, q4=-10, AvD=('s', 0.12, 0, 0))),
            (0.68, dict(my=-0.04, mz=0.12, pb=-2, pp=-6, cou=-18, tete=0, gueule=3, q1=-2, q2=0, q3=0, q4=0, AvD=('s', 0.12, 0, 0))),
            (0.84, dict(my=-0.02, mz=0.04, cou=-6, gueule=6, AvD=('s', 0.05, 0.035, 20))),
            (0.95, {})]
    def extra(t, p, p4, hy):
        e = cloche(t, 0.535, 0.56, 0.66, 0.74); p['tl'] += 15 * e * np.sin(2 * np.pi * 7.5 * (t - 0.535)); p['tr'] += 8 * e * np.sin(2 * np.pi * 7.5 * (t - 0.535) + 1)
        p['gueule'] = max(0.0, p['gueule'])
        for i in range(1, 5): p['ql%d' % i] += 12 * cloche(t, 0.1, 0.3, 0.45, 0.5) * np.sin(2 * np.pi * 4 * t - 0.5 * i)
    return clip_cles(cles, 0.95, extra=extra)
# ---------------- le petit bond (0,35 s dans le jeu) : une foulée de course, plus haute ----------------
L_BOND = 0.5
def bond():
    cles = [(0, dict(my=-0.04, pb=7, pp=-8, cou=-8, tete=4, gueule=10, Ar=('s', 0.08, 0, 0), Av=('c', 0.02, -0.20, 40))),
            (0.08, dict(my=-0.01, pb=2, pp=11, cou=-6, tete=4, gueule=14, q1=-8, q2=-6, q3=-8, q4=-12, Ar=('s', 0.08, 0, 45), Av=('c', 0.16, -0.17, 10))),
            (0.17, dict(my=0.04, pb=-4, pp=8, cou=-8, tete=4, gueule=18, q1=-12, q2=-8, q3=-10, q4=-14, Ar=('c', -0.25, -0.18, 58), Av=('c', 0.25, -0.16, -15))),
            (0.27, dict(my=0.0, pb=-2, pp=-8, cou=-10, tete=3, gueule=14, q1=-4, q2=-4, q3=-6, q4=-10, Ar=('c', -0.10, -0.20, 40), Av=('c', 0.16, -0.25, -5))),
            (0.35, dict(my=-0.03, pb=5, pp=-10, cou=-10, tete=3, gueule=10, q1=4, q2=0, q3=-4, q4=-8, Ar=('c', 0.06, -0.21, 20), Av=('c', 0.04, -0.27, 0)))]
    return clip_cles(cles, 0.35, avance=lambda t: L_BOND * t / 0.35)
# ---------------- touché ----------------
def coup():
    cles = [(0, {}),
            (0.07, dict(my=-0.02, mz=-0.06, pp=8, pb=2, cou=16, tete=-10, tl=22, tr=10, gueule=24, q1=-14, q2=-10, q3=-8, q4=-6, AvG=('s', -0.04, 0.06, 30))),
            (0.2, dict(my=-0.02, mz=-0.04, pp=3, cou=6, tete=-4, tl=8, gueule=14, q1=-6, q2=-4, q3=-2, q4=0, AvG=('s', -0.03, 0, 0))),
            (0.5, {})]
    return clip_cles(cles, 0.5)
# ---------------- il meurt : il se cabre, ses pattes avant lâchent, il tombe sur le flanc ----------------
def mort():
    flanc = dict(Av=('c', 0.09, -0.27, 30), Ar=('c', -0.07, -0.28, 35))
    cles = [(0, {}),
            (0.16, dict(my=0.02, mz=-0.03, pp=11, pb=3, cou=22, tete=-12, gueule=32, q1=10, q2=8, q3=6, q4=4)),
            (0.45, dict(my=-0.12, pp=-15, pb=2, cou=-6, tete=6, gueule=20, rp=6, rb=4, q1=-6, q2=-6, q3=-6, q4=-6)),
            (0.75, dict(my=-0.2, pp=-6, pb=-2, rp=42, rb=36, mx=0.03, cou=-12, tete=4, gueule=14, q1=-14, q2=-10, q3=-10, q4=-10, Av=('c', 0.06, -0.22, 20), Ar=('s', 0, 0, 0))),
            (1.02, dict(my=-0.275, pp=-2, pb=-1, rp=84, rb=80, mx=0.07, cou=-14, tete=6, tr=6, gueule=10, q1=-22, q2=-14, q3=-10, q4=-10, **flanc)),
            (1.14, dict(my=-0.262, pp=-1, pb=-1, rp=79, rb=76, mx=0.07, cou=-10, tete=4, tr=6, gueule=14, q1=-18, q2=-12, q3=-8, q4=-8, **flanc)),
            (1.3, dict(my=-0.275, pp=-2, pb=-1, rp=84, rb=80, mx=0.07, cou=-16, tete=8, tr=8, gueule=8, q1=-24, q2=-16, q3=-12, q4=-12, **flanc)),
            (1.6, dict(my=-0.275, pp=-2, pb=-1, rp=84, rb=80, mx=0.07, cou=-16, tete=8, tr=8, gueule=8, q1=-24, q2=-16, q3=-12, q4=-12, **flanc))]
    return clip_cles(cles, 1.6)
CLIPS = {'repos': (repos, 2.4), 'marche': (lambda: clip_boucle(marche, T_MARCHE), T_MARCHE), 'course': (lambda: clip_boucle(course, T_COURSE), T_COURSE),
         'guette': (guette, 1.10), 'saut': (saut, 0.60), 'reception': (reception, 0.50), 'etale': (etale, 1.0), 'mord': (mord, 0.95), 'bond': (bond, 0.35),
         'coup': (coup, 0.5), 'mort': (mort, 1.6)}
if __name__ == '__main__':
    import sys
    lesquels = sys.argv[1:] or list(CLIPS); clips = {}
    REN = {'ArG4': 'LeftFoot', 'ArD4': 'RightFoot'}
    for cn in lesquels:
        MANQUE.clear(); f, T = CLIPS[cn]; im = f(); n = len(im)
        clips[cn] = {'t': np.linspace(0, T, n).tolist(), 'rot': {REN.get(k, k): [r[k].as_quat().tolist() for r, _ in im] for k in nom}, 'bassin': [B.tolist() for _, B in im]}
        print('%-10s %2d images ; trop loin pour la patte : %s' % (cn, n, {c: round(v, 3) for c, v in MANQUE.items() if v > 0.004}))
    if len(lesquels) == len(CLIPS):
        os_out = [{'nom': REN.get(n_, n_), 'parent': (REN.get(nom[par[k]], nom[par[k]]) if par[k] >= 0 else None), 'pos': Jd[k].tolist()} for k, n_ in enumerate(nom)]
        json.dump({'os': os_out, 'clips': clips, 'pas': {'course': S_COURSE, 'marche': S_MARCHE}}, open(DOS + '/rig.json', 'w')); print('rig.json écrit')
