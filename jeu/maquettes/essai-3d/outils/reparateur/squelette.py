# squelette.py : le squelette du réparateur, posé à la main sur ses vues (vues.py, membre.py), et sa peau en PIÈCES DURES (chaque sommet suit UN os).
# Le modèle de Tripo (origine/golems/tripo/reparateur.glb) : y en haut, IL REGARDE VERS −z ; TROIS pattes (gauche, avant droite, arrière droite),
# TROIS bras (la lanterne en haut à gauche, la truelle en bas à gauche, le burin à droite), une hotte de pierres sur le dos.
# Chaque patte : hanche → genou → cheville → pied (la cuisse, le tibia, le canon avec ses griffes).
import numpy as np, json, sys
D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/rep'
P = np.load(D + '/P.npy'); I = np.load(D + '/I.npy')
PATTES = dict(   # hanche, genou, cheville, dessous du pied
    G=[(-0.04, -0.13, 0.18), (-0.16, -0.20, 0.09), (-0.22, -0.30, 0.065), (-0.24, -0.465, 0.05)],
    AvD=[(0.11, -0.09, 0.075), (0.125, -0.185, -0.065), (0.145, -0.31, -0.16), (0.15, -0.465, -0.23)],
    ArD=[(0.08, -0.09, 0.25), (0.22, -0.10, 0.37), (0.28, -0.245, 0.425), (0.30, -0.443, 0.435)])   # (son pied arrière est 2 cm plus haut que les autres dans le modèle : le mouvement le pose au sol)
LANT = dict(epaule=(-0.15, 0.07, 0.02), coude=(-0.276, 0.11, -0.16), main=(-0.30, 0.21, -0.43), pivot=(-0.30, 0.15, -0.42), bas=(-0.30, -0.22, -0.42))   # (le bras part de l'épaule gauche, descend vers l'avant jusqu'à la boule du coude, puis l'avant-bras remonte jusqu'au poing)
TRU = dict(epaule=(-0.14, 0.06, 0.08), coude=(-0.227, -0.10, 0.07), main=(-0.175, -0.19, -0.13), bout=(-0.15, -0.30, -0.40))
BUR = dict(coude=(0.32, 0.07, 0.16), main=(0.33, -0.17, -0.09), bout=(0.36, -0.275, -0.28))
OS = [('Corps', None, (0.03, -0.06, 0.13))]
for c, (h, k, a, f) in PATTES.items(): OS += [(c + '1', 'Corps', h), (c + '2', c + '1', k), (c + '3', c + '2', a)]
OS += [('BL1', 'Corps', LANT['epaule']), ('BL2', 'BL1', LANT['coude']), ('Lanterne', 'BL2', LANT['pivot']),
       ('BT1', 'Corps', TRU['epaule']), ('BT2', 'BT1', TRU['coude']), ('BB', 'Corps', BUR['coude'])]
nom = [o[0] for o in OS]; ix = {n: i for i, n in enumerate(nom)}
# qui attrape quoi : (os, segment a→b, grosseur, boîte du membre, départ) — « départ » : la part du segment, près du corps, qui n'attrape rien
B_G, B_AV, B_AR = ((-0.36, -0.02), (-0.48, 0.0), (-0.06, 0.26)), ((0.02, 0.27), (-0.48, 0.0), (-0.34, 0.14)), ((0.05, 0.42), (-0.48, 0.0), (0.14, 0.53))
B_L, B_T, B_B = ((-0.42, -0.10), (0.0, 0.34), (-0.53, 0.03)), ((-0.36, -0.03), (-0.36, 0.10), (-0.47, 0.13)), ((0.24, 0.43), (-0.36, 0.14), (-0.45, 0.24))
SEG = []
for c, bo in (('G', B_G), ('AvD', B_AV), ('ArD', B_AR)):
    h, k, a, f = [np.array(x) for x in PATTES[c]]; SEG += [(c + '1', h, k, 0.050, bo, 0.3), (c + '2', k, a, 0.048, bo, 0), (c + '3', a, f, 0.045, bo, 0), (c + '3', f + [0, 0.02, 0], f + [0, 0.03, 0], 0.085, bo, 0)]
L = {k: np.array(v) for k, v in LANT.items()}; T = {k: np.array(v) for k, v in TRU.items()}; Bu = {k: np.array(v) for k, v in BUR.items()}
SEG += [('BL1', L['epaule'], L['coude'], 0.058, B_L, 0.3), ('BL2', L['coude'], L['main'], 0.060, B_L, 0), ('BL2', L['main'], L['main'] + [0, 0, -0.03], 0.075, B_L, 0),
        ('BT1', T['epaule'], T['coude'], 0.050, B_T, 0.35), ('BT2', T['coude'], T['main'], 0.050, B_T, 0), ('BT2', T['main'], T['bout'], 0.050, B_T, 0),
        ('BB', Bu['coude'], Bu['main'], 0.055, B_B, 0), ('BB', Bu['main'], Bu['bout'], 0.045, B_B, 0)]
def dseg(Pt, a, b, depart):
    ab = b - a; t = np.clip(((Pt - a) @ ab) / (ab @ ab), depart, 1); return np.linalg.norm(Pt - (a + t[:, None] * ab), axis=1)
os_ = np.zeros(len(P), int); mieux = np.full(len(P), 0.0)   # (marge : distance − grosseur ; < 0 = attrapé ; sinon le corps)
for n, a, b, r, bo, dep in SEG:
    lo = np.array([bo[0][0], bo[1][0], bo[2][0]]); hi = np.array([bo[0][1], bo[1][1], bo[2][1]]); dans = ((P >= lo) & (P <= hi)).all(1)
    d = dseg(P, a, b, dep) - r; d[~dans] = 9; m = d < mieux; os_[m] = ix[n]; mieux[m] = d[m]
# LES BOULES des articulations restent d'un seul bloc, avec le morceau d'au-dessus (la boule du genou avec la cuisse, celle de la cheville avec le
# tibia, celle du coude avec le haut du bras) : le morceau d'en dessous tourne autour du centre de la boule, son bout reste contre elle, rien ne s'ouvre.
BOULES = []
for c in PATTES: h, k, a_, f = [np.array(x) for x in PATTES[c]]; BOULES += [(k, 0.040, c + '1', (c + '1', c + '2')), (a_, 0.036, c + '2', (c + '2', c + '3'))]
BOULES += [(L['coude'], 0.045, 'BL1', ('BL1', 'BL2')), (T['coude'], 0.045, 'BT1', ('BT1', 'BT2')), (Bu['coude'], 0.050, 'Corps', ('BB',))]
def boules():
    for centre, r, a_qui, de in BOULES:
        m = (np.linalg.norm(P - centre, axis=1) < r) & np.isin(os_, [ix[x] for x in de]); os_[m] = ix[a_qui]
boules()
# la lanterne : tout ce qui pend sous le poing (une boîte)
lan = (P[:, 0] > -0.40) & (P[:, 0] < -0.20) & (P[:, 2] > -0.52) & (P[:, 2] < -0.33) & (P[:, 1] < 0.165) & (P[:, 1] > -0.24); os_[lan] = ix['Lanterne']
# lissage : chaque sommet prend l'os le plus fréquent autour de lui (pas de dents de scie au bord des pièces) ; les sommets à la même place restent ensemble
from scipy.sparse import coo_matrix
cle = np.round(P, 5); _, inv = np.unique(cle, axis=0, return_inverse=True); inv = inv.ravel(); n = inv.max() + 1
e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); e = inv[e]; e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
ou = np.zeros(n, int); ou[inv] = os_
for it in range(3):
    M = coo_matrix((np.ones(n), (np.arange(n), ou)), shape=(n, len(nom))).tocsr(); ou = np.asarray((A @ M + M * 1.5).todense()).argmax(1)
os_ = ou[inv]; boules()
# CHAQUE TRIANGLE appartient en entier à UN os (celui de la majorité de ses coins ; à égalité, le plus près du corps) : on dédouble les sommets
# au bord des pièces, comme pour l'armure de Grosbec — plus aucun triangle étiré entre deux pièces quand elles tournent.
prof = {n: 0 for n in nom}
for n, p_, _ in OS:
    if p_: prof[n] = prof[p_] + 1
T3 = os_[I]; ost = np.where(T3[:, 0] == T3[:, 1], T3[:, 0], np.where(T3[:, 1] == T3[:, 2], T3[:, 1], np.where(T3[:, 0] == T3[:, 2], T3[:, 0], -1)))
seul = ost < 0; ost[seul] = [min(t, key=lambda j: prof[nom[j]]) for t in T3[seul]]
# LES ÎLOTS : un petit bout d'une pièce resté tout seul (un éperon de la patte compté avec le corps, un éclat du corps compté avec une patte)
# rejoint la pièce qui l'entoure — sinon il flotte en l'air quand la patte bouge.
from scipy.sparse.csgraph import connected_components
W3 = inv[I]; nw = int(inv.max()) + 1
for passe in range(3):
    change = 0
    for b in range(len(nom)):
        tb = np.where(ost == b)[0]
        if len(tb) == 0: continue
        e2 = np.concatenate([W3[tb][:, [0, 1]], W3[tb][:, [1, 2]]]); nc, lab = connected_components(coo_matrix((np.ones(len(e2)), (e2[:, 0], e2[:, 1])), shape=(nw, nw)), directed=False); lt = lab[W3[tb][:, 0]]
        cnt = np.bincount(lt); gros = cnt.argmax()
        for comp in np.unique(lt):
            if comp == gros or cnt[comp] > 0.3 * cnt[gros]: continue
            tri = tb[lt == comp]; som = np.unique(W3[tri]); vois = np.isin(W3, som).any(1) & (ost != b)
            if vois.sum() == 0: continue
            ost[tri] = np.bincount(ost[vois]).argmax(); change += len(tri)
    print('   îlots rattachés, passe', passe + 1, ':', change, 'triangles')
    if change == 0: break
# les sommets : chacun prend l'os de la majorité de ses triangles ; au bord des pièces, il est dédoublé
vote = np.zeros((len(P), len(nom)), int); np.add.at(vote, (I.ravel(), np.repeat(ost, 3)), 1); os_ = vote.argmax(1)
src = list(range(len(P))); osn = list(os_); double = {}; I2 = I.copy()
for t in range(len(I)):
    for k in range(3):
        v = I[t, k]
        if os_[v] != ost[t]:
            cle2 = (v, ost[t])
            if cle2 not in double: double[cle2] = len(src); src.append(v); osn.append(ost[t])
            I2[t, k] = double[cle2]
src = np.array(src); os_ = np.array(osn); print('sommets dédoublés au bord des pièces :', len(double), '→', len(src), 'sommets')
np.save(D + '/src.npy', src.astype(np.int32)); np.save(D + '/I2.npy', I2.astype(np.int32))
np.save(D + '/J0.npy', os_.astype(np.uint16)); cols = np.array([[(h * 97 + 40) % 255, (h * 53 + 80) % 255, (h * 191 + 30) % 255] for h in range(len(nom))], float); cols[0] = (150, 150, 150); np.save(D + '/col.npy', cols[os_]); np.save(D + '/col0.npy', cols[os_[:len(P)]])
json.dump(dict(nom=nom, parent=[o[1] for o in OS], pos=[list(o[2]) for o in OS], pattes={c: [list(x) for x in v] for c, v in PATTES.items()}, lanterne={k: list(v) for k, v in LANT.items()},
               truelle={k: list(v) for k, v in TRU.items()}, burin={k: list(v) for k, v in BUR.items()}), open(D + '/squelette.json', 'w'), indent=1)
print(' '.join('%s:%d' % (nn, (os_ == j).sum()) for j, nn in enumerate(nom)))
