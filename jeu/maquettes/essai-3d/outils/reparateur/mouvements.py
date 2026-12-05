# mouvements.py (dossier de travail : REP=…, /tmp/rep sinon) : les mouvements du réparateur, CALCULÉS, en pièces dures (Romain, 5 déc. : « il faut qu'ils soient animés proprement »).
# Entrées : P.npy, I.npy (lire.py), J0.npy et squelette.json (squelette.py), N.npy (les normales). Sorties : Pd.npy, Nd.npy, rig.json (pour
# rodeur/construire_glb.mjs). Le modèle est retourné (il regarde vers +z, comme les autres) et posé au sol (y = 0 sous ses griffes).
#
# Le principe (celui du rôdeur) : on ne tourne pas les os un par un. Le CORPS a sa place et son inclinaison ; chaque PIED vise un point au sol
# (il reste posé tant qu'il porte, puis se lève et revient par une courbe) ; la cuisse et le tibia se plient tout seuls pour l'atteindre ;
# le canon (le bas de la patte, avec ses griffes) reste droit et bascule un peu quand le pied se lève. Il n'a que TROIS pattes : une seule se
# lève à la fois, et le corps se déporte vers les deux qui portent. La lanterne PEND : elle reste d'aplomb et se balance en retard.
import numpy as np, json, sys, os
from scipy.spatial.transform import Rotation as Rr
D = os.environ.get('REP', '/tmp/rep')   # (le dossier de travail)
SQ = json.load(open(D + '/squelette.json')); nom = SQ['nom']; par = SQ['parent']; ix = {n: i for i, n in enumerate(nom)}
SOL = 0.465; tourne = lambda v: np.array(v, float) * [-1, 1, -1] + [0, SOL, 0]          # (retourné, posé au sol)
J = np.array([tourne(p) for p in SQ['pos']]); PAT = {c: [tourne(p) for p in v] for c, v in SQ['pattes'].items()}; LAN = {k: tourne(v) for k, v in SQ['lanterne'].items()}
C0 = J[0]; PATTES = ['ArD', 'G', 'AvD']
def arc(a, b):   # la plus petite rotation qui amène la direction a sur b
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v); c = float(a @ b)
    return Rr.identity() if s < 1e-9 else Rr.from_rotvec(v / s * np.arctan2(s, c))
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
E = lambda ax, d: Rr.from_euler(ax, d, degrees=True)
class Patte:
    def __init__(s, c):
        s.c = c; s.H0, s.K0, s.A0, s.F0 = PAT[c]; s.r1 = s.K0 - s.H0; s.r2 = s.A0 - s.K0; s.r3 = s.F0 - s.A0; s.L1 = np.linalg.norm(s.r1); s.L2 = np.linalg.norm(s.r2)
        ax = (s.A0 - s.H0) / np.linalg.norm(s.A0 - s.H0); p = s.K0 - s.H0; s.pole = p - (p @ ax) * ax; s.pole /= np.linalg.norm(s.pole)
    def poser(s, Cw, Rc, F, bascule=0.0, lacet=0.0):
        """le pied en F (son dessous), le canon basculé de « bascule » degrés (les griffes vers le bas) → les trois rotations du monde"""
        R3 = E('y', lacet) * E('x', bascule); A = F - R3.apply(s.r3); H = Cw + Rc.apply(s.H0 - C0)
        v = A - H; d = np.linalg.norm(v); d2 = np.clip(d, abs(s.L1 - s.L2) + 1e-3, s.L1 + s.L2 - 1e-4); ax = v / d
        a = (s.L1 ** 2 - s.L2 ** 2 + d2 ** 2) / (2 * d2); h = np.sqrt(max(s.L1 ** 2 - a ** 2, 0)); po = Rc.apply(s.pole); po = po - (po @ ax) * ax; po /= np.linalg.norm(po)
        K = H + a * ax + h * po; A2 = H + d2 * ax
        R1 = arc(Rc.apply(s.r1), K - H) * Rc; R2 = arc(R1.apply(s.r2), A2 - K) * R1
        return R1, R2, R3, d - d2
LEG = {c: Patte(c) for c in PATTES}
def pose(C=(0, 0, 0), tangage=0, roulis=0, lacet=0, pieds=None, bl1=(0, 0, 0), bl2=(0, 0, 0), lant=(0, 0), bt1=(0, 0, 0), bt2=(0, 0, 0), bb=(0, 0, 0)):
    """une pose entière → (place du corps, rotations locales de tous les os). pieds[c] = (décalage du pied (x, y, z), bascule, lacet)"""
    Rc = E('y', lacet) * E('x', tangage) * E('z', roulis); Cw = C0 + np.array(C, float); W = {0: Rc}
    for c in PATTES:
        dF, bas, lac = (pieds or {}).get(c, ((0, 0, 0), 0, 0)); R1, R2, R3, _ = LEG[c].poser(Cw, Rc, LEG[c].F0 * [1, 0, 1] + np.array(dF, float), bas, lac)   # (le dessous du pied au sol)
        W[ix[c + '1']], W[ix[c + '2']], W[ix[c + '3']] = R1, R2, R3
    eu = lambda a: E('y', a[1]) * E('x', a[0]) * E('z', a[2])                       # (tangage, lacet, roulis)
    W[ix['BL1']] = Rc * eu(bl1); W[ix['BL2']] = W[ix['BL1']] * eu(bl2); W[ix['Lanterne']] = E('x', lant[0]) * E('z', lant[1])   # (la lanterne : d'aplomb dans le monde)
    W[ix['BT1']] = Rc * eu(bt1); W[ix['BT2']] = W[ix['BT1']] * eu(bt2); W[ix['BB']] = Rc * eu(bb)
    loc = []
    for i in range(len(nom)): loc.append((W[ix[par[i]]].inv() * W[i]) if par[i] else W[i])
    return Cw, loc, W
# ------------------------------------------------------------------ les mouvements ------------------------------------------------------------------
IPS = 30
def boucle(duree, f): n = int(round(duree * IPS)); return [f(k / n) for k in range(n + 1)], [k * duree / n for k in range(n + 1)]
PAS, T_MARCHE = 0.20, 0.50            # (ce qu'il avance par tour de marche, en taille du modèle ; la durée d'un tour)
# Debout, ses pattes sont presque tendues (96 à 99 % de leur longueur) : pour marcher il se tasse (BAS) et ramène ses pieds sous lui (RAMENE :
# la part du chemin entre le pied et l'aplomb de sa hanche), sinon la patte n'arrive pas au bout de son pas.
BAS, RAMENE = 0.032, 0.24
CENTRE = {c: np.array([(LEG[c].H0[0] - LEG[c].F0[0]) * RAMENE, 0, (LEG[c].H0[2] - LEG[c].F0[2]) * RAMENE]) for c in PATTES}
PHASE = {'ArD': 0.0, 'G': 1 / 3, 'AvD': 2 / 3}; LEVE = 0.30   # (la part du tour où le pied est en l'air)
def pied_marche(c, u):
    u = (u + PHASE[c]) % 1
    if u < 1 - LEVE: return tuple(CENTRE[c] + [0, 0, PAS * (0.5 - u / (1 - LEVE))]), 0.0, False
    w = (u - (1 - LEVE)) / LEVE; z = PAS * (-0.5 + ss(w) + 0.06 * np.sin(2 * np.pi * w) * 0); y = 0.06 * np.sin(np.pi * w) ** 0.8
    return tuple(CENTRE[c] + [0, y, z]), 26 * np.sin(np.pi * min(1, w * 1.6)) * (1 - ss((w - 0.55) / 0.45)) - 8 * np.sin(np.pi * ss((w - 0.6) / 0.4)), True
def marche(u):
    pieds = {}; porte = []
    for c in PATTES:
        dF, bas, enlair = pied_marche(c, u); pieds[c] = (dF, bas, 0)
        if not enlair: porte.append(LEG[c].F0 + dF)
    # le corps se déporte vers les pieds qui portent (lissé : la moyenne sur un petit moment), monte et descend trois fois par tour
    def appui(v):
        p = [LEG[c].F0 + np.array(pied_marche(c, v)[0]) for c in PATTES if not pied_marche(c, v)[2]]; return np.mean(p, 0)
    m = np.mean([appui(u + d) for d in np.linspace(-0.09, 0.09, 7)], 0); tous = np.mean([LEG[c].F0 + CENTRE[c] for c in PATTES], 0); dep = (m - tous) * 0.5
    k = 2 * np.pi * 3 * u
    return pose(C=(dep[0], -BAS - 0.010 + 0.010 * np.cos(k + 0.6), dep[2] * 0.35), tangage=1.5 * np.sin(k + 1.2), roulis=-dep[0] * 55, lacet=2.2 * np.sin(2 * np.pi * u + 0.4), pieds=pieds,
                bl1=(3 * np.sin(k), 0, 0), bl2=(2.5 * np.sin(k - 0.8), 0, 0), lant=(9 * np.sin(k - 1.3), 5 * np.sin(2 * np.pi * u - 0.6)),
                bt1=(-4 + 3 * np.sin(2 * np.pi * u), 0, 0), bt2=(-10 + 5 * np.sin(2 * np.pi * u - 0.7), 0, 0), bb=(-8 + 5 * np.sin(2 * np.pi * u + np.pi), 0, 0))   # (les outils relevés : leur pointe ne touche pas le sol)
# le rayon : campé sur ses trois pattes, le corps un peu cabré, il lève sa lanterne vers Grosbec (en haut des marches) et la tient ; ses outils frémissent
LEVER = dict(bl1=(-36, 0, 0), bl2=(-20, 0, 0))   # (la lanterne en avant et au-dessus de sa tête, vers le haut des marches)
def rayon(u):
    k = 2 * np.pi * u
    return pose(C=(0, -0.022 + 0.005 * np.sin(k), -0.012), tangage=-7 + 0.8 * np.sin(k), roulis=1.0 * np.sin(k + 1), bl1=(LEVER['bl1'][0] + 1.5 * np.sin(2 * k), 0, 0), bl2=(LEVER['bl2'][0] + 2 * np.sin(2 * k + 1), 0, 0),
                lant=(2.5 * np.sin(2 * k), 2 * np.sin(k + 0.5)), bt1=(8 + 2 * np.sin(3 * k), 0, 6), bt2=(-14 + 4 * np.sin(3 * k + 1), 0, 0), bb=(-10 + 4 * np.sin(3 * k + 2), 0, 0))
def attend(u):   # debout, il respire
    k = 2 * np.pi * u
    return pose(C=(0, -0.012 + 0.004 * np.sin(k), 0), tangage=0.6 * np.sin(k), lant=(1.5 * np.sin(k), 1.5 * np.sin(k + 1)), bt2=(2 * np.sin(k), 0, 0), bb=(2 * np.sin(k + 2), 0, 0))
# la mort : touché, il sursaute en arrière, ses pattes s'écartent et lâchent, il s'affale sur le côté, la lanterne tombe
def mort(u):
    a = ss(u / 0.18); b = ss((u - 0.16) / 0.5); c = ss((u - 0.55) / 0.45); rebond = 0.018 * np.sin(np.pi * np.clip((u - 0.66) / 0.2, 0, 1))
    ec = {'ArD': (-0.06, 0, -0.07), 'G': (0.11, 0, -0.02), 'AvD': (-0.07, 0, 0.09)}
    pieds = {p: (tuple(np.array(ec[p]) * b), 0, 0) for p in PATTES}
    return pose(C=(0.03 * b, -0.01 * a - M_BAS * b + rebond, -0.035 * a + 0.02 * b), tangage=-10 * a * (1 - b) + M_TANG * b, roulis=M_ROUL * b, lacet=-6 * b, pieds=pieds,
                bl1=(-18 * a * (1 - b) + M_BL1 * b, 0, 0), bl2=(M_BL2 * b, 0, 0), lant=(30 * a * (1 - b) + M_LANT * c, 10 * b),
                bt1=(M_BT1 * b, 0, 0), bt2=(M_BT2 * b, 0, 0), bb=(M_BB * b, 0, 0))
M_BAS, M_TANG, M_ROUL, M_BL1, M_BL2, M_LANT, M_BT1, M_BT2, M_BB = 0.225, 4, -12, 14, 6, 78, -8, -34, -26   # (réglés avec sol.py : tout repose au sol, rien ne passe dessous)
CLIPS = {}
def ajoute(nomc, duree, f, ferme=True):
    P, t = boucle(duree, f); CLIPS[nomc] = dict(t=[round(x, 4) for x in t], bassin=[[round(float(v), 5) for v in p[0]] for p in P],
                                                 rot={n: [[round(float(v), 6) for v in p[1][i].as_quat()] for p in P] for i, n in enumerate(nom)}); return P
if __name__ == '__main__':
    ajoute('repos', 0.1, lambda u: pose()); ajoute('marche', T_MARCHE, marche); ajoute('rayon', 2.4, rayon); ajoute('attend', 2.0, attend); ajoute('mort', 1.1, mort)
    for nc, c in CLIPS.items():   # (les quaternions se suivent sans saut de signe)
        for n, q in c['rot'].items():
            q = np.array(q)
            for k in range(1, len(q)):
                if q[k] @ q[k - 1] < 0: q[k] = -q[k]
            c['rot'][n] = q.round(6).tolist()
    src = np.load(D + '/src.npy'); P = np.load(D + '/P.npy')[src]; N = np.load(D + '/N.npy')[src]; np.save(D + '/Pd.npy', (P * [-1, 1, -1] + [0, SOL, 0]).astype(np.float32)); np.save(D + '/Nd.npy', (N * [-1, 1, -1]).astype(np.float32))
    json.dump({'os': [{'nom': n, 'parent': par[i], 'pos': [round(float(v), 5) for v in J[i]]} for i, n in enumerate(nom)], 'clips': CLIPS, 'pas': {'marche': PAS},
               'lanterne': {k: [round(float(x), 4) for x in v] for k, v in LAN.items()}, 'haut': 0.931}, open(D + '/rig.json', 'w')); print('rig.json écrit :', {k: len(v['t']) for k, v in CLIPS.items()})
    for nc, f in (('marche', marche), ('rayon', rayon), ('attend', attend), ('mort', mort)):   # (contrôle : chaque patte arrive-t-elle là où on l'envoie ?)
        pire = 0
        for u in np.linspace(0, 1, 50):
            Cw, loc, W = f(u)
            for c in PATTES:
                A = Cw + W[0].apply(LEG[c].H0 - C0) + W[ix[c + '1']].apply(LEG[c].r1) + W[ix[c + '2']].apply(LEG[c].r2); F = A + W[ix[c + '3']].apply(LEG[c].r3); pire = min(pire, F[1])
        print('   %s : le pied le plus enfoncé %.3f' % (nc, pire))
    for c in PATTES:
        manque = max(LEG[c].poser(*((lambda Cw, loc, W: (Cw, W[0]))(*marche(u))), LEG[c].F0 * [1, 0, 1] + np.array(pied_marche(c, u)[0]), pied_marche(c, u)[1])[3] for u in np.linspace(0, 1, 60))
        print('   patte %s : il lui manque au pire %.3f pendant la marche' % (c, manque))
