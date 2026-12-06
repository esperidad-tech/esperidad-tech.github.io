# Le javelot (modèle de Tripo, en garde de profil, la lance levée) : son squelette, ses pièces dures, ses films.
#   python3 lire.py ../../origine/golems/tripo/javelot.glb /tmp/gol/javelot 90   (son avant — la pointe de la lance — vers +z)
#   python3 javelot.py peau | films
# Il reste de profil, comme un escrimeur (dans les règles, c'est « le danseur ») : la jambe « G » est celle de devant, la « D » celle de
# derrière ; le bras « D » tient la lance, le bras « G » est tendu vers sa cible. Son torse regarde vers -x.
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from bipede import *
DOS = '/tmp/gol/javelot'
EP_D, CO_D, MA_D = (-0.01, 0.66, -0.07), (-0.02, 0.68, -0.20), (0.005, 0.83, -0.26)      # épaule, coude, main du bras de la lance
EP_G, CO_G, MA_G = (0.01, 0.62, 0.15), (0.01, 0.55, 0.25), (-0.006, 0.48, 0.42)          # le bras tendu
LA, LB = np.array([0.05, 0.79, -0.5]), np.array([-0.10, 0.905, 0.29])                    # la lance : du talon à la pointe
OS = [('Hips', None, (0.03, 0.43, 0.01)), ('Torse', 'Hips', (0.0, 0.47, 0.0)), ('Tete', 'Torse', (-0.01, 0.735, 0.0)),
      ('BrasG', 'Torse', EP_G), ('AvG', 'BrasG', CO_G), ('BrasD', 'Torse', EP_D), ('AvD', 'BrasD', CO_D), ('Lance', 'AvD', MA_D),
      ('CuisseG', 'Hips', (0.03, 0.41, 0.06)), ('JambeG', 'CuisseG', (-0.027, 0.31, 0.22)), ('LeftFoot', 'JambeG', (-0.06, 0.085, 0.29)),
      ('CuisseD', 'Hips', (0.05, 0.41, -0.03)), ('JambeD', 'CuisseD', (0.047, 0.22, -0.18)), ('RightFoot', 'JambeD', (0.06, 0.09, -0.33))]
G = Bipede(DOS, OS); ix = G.ix; J = G.J
def peau():
    P = G.P; x, y, z = P.T; os = np.full(len(P), ix['Torse'])
    os[y < 0.47] = ix['Hips']
    # les jambes : au plus près de l'une des deux chaînes hanche → genou → cheville
    dG = [seg_dist(P, J[ix['CuisseG']], J[ix['JambeG']]), seg_dist(P, J[ix['JambeG']], J[ix['LeftFoot']])]
    dD = [seg_dist(P, J[ix['CuisseD']], J[ix['JambeD']]), seg_dist(P, J[ix['JambeD']], J[ix['RightFoot']])]
    mG = np.minimum(*dG); mD = np.minimum(*dD); bas = y < 0.415
    for d, m, autre, noms, pied in ((dG, mG, mD, ('CuisseG', 'JambeG'), 'LeftFoot'), (dD, mD, mG, ('CuisseD', 'JambeD'), 'RightFoot')):
        sel = bas & (m < autre) & ((m < 0.06) | (y < 0.30))
        os[sel & (d[0] <= d[1])] = ix[noms[0]]; os[sel & (d[1] < d[0])] = ix[noms[1]]
        os[(y < 0.075) & (m < autre)] = ix[pied]
    os[(y > 0.335) & (y < 0.47) & (np.abs(z - 0.01) < 0.045) & (np.minimum(dG[0], dD[0]) > 0.035)] = ix['Hips']   # (le pagne, entre les cuisses)
    # la tête
    os[(y > 0.735) & (np.abs(z) < 0.10) & (np.abs(x + 0.02) < 0.11)] = ix['Tete']
    # le bras tendu (devant)
    a1, a2 = seg_dist(P, np.array(EP_G), np.array(CO_G)), seg_dist(P, np.array(CO_G), np.array(MA_G))
    av = (z > 0.165) & (y > 0.40) & (y < 0.665) & (x < 0.075) & (np.minimum(a1, a2) < 0.075)
    os[av & (a1 <= a2)] = ix['BrasG']; os[av & (a2 < a1)] = ix['AvG']; os[(z > 0.30) & (y > 0.40) & (y < 0.60)] = ix['AvG']
    # le bras de la lance (derrière)
    b1, b2 = seg_dist(P, np.array(EP_D), np.array(CO_D)), seg_dist(P, np.array(CO_D), np.array(MA_D))
    ar = (z < -0.105) & (y > 0.60) & (np.minimum(b1, b2) < 0.075)
    os[ar & (b1 <= b2)] = ix['BrasD']; os[ar & (b2 < b1)] = ix['AvD']; os[(z < -0.19) & (z > -0.34) & (y > 0.745) & (y < 0.88)] = ix['AvD']
    # la lance : tout ce qui est contre sa droite (et ses deux bouts)
    dl = seg_dist(P, LA, LB); t = ((P - LA) @ (LB - LA)) / ((LB - LA) @ (LB - LA))
    sur = (dl < 0.03) & (((t > 0.03) & (t < 0.20)) | ((t > 0.40) & (t < 0.55) & (y > 0.845)) | ((t > 0.72) & (t < 0.86)))   # (des bouts de hampe bien dégagés : on y ajuste la droite, en trois tours)
    for _ in range(3):
        c = P[sur].mean(0); u = np.linalg.svd(P[sur] - c)[2][0]; u *= np.sign(u[2]); a, b = c - u * 0.56, c + u * 0.56
        dl = seg_dist(P, a, b); t = ((P - a) @ (b - a)) / ((b - a) @ (b - a)); sur = sur & (dl < np.percentile(dl[sur], 85))
    rayon = float(np.percentile(dl[sur], 95)); main = (t > 0.20) & (t < 0.36)
    os[((dl < rayon * 1.5) & ~main) | ((dl < rayon * 1.15) & main) | ((dl < 0.05) & ((t < 0.19) | (t > 0.80)))] = ix['Lance']
    os[((z < -0.36) & (y > 0.7)) | ((z > 0.17) & (y > 0.86))] = ix['Lance']   # (ses deux bouts, en entier)
    return os
G.os = peau(); G.decouper()
if __name__ == '__main__' and sys.argv[1] == 'peau':
    import os as _o; _o.makedirs(DOS + '/v', exist_ok=True); np.save(DOS + '/v/os.npy', G.os); np.save(DOS + '/v/P.npy', G.P); np.save(DOS + '/v/I.npy', G.I); print({n: int((G.os == k).sum()) for k, n in enumerate(G.nom)})   # (voir : python3 vues.py /tmp/gol/javelot/v /tmp/gol/javelot/v/os.npy)

# ---------------- ses films ----------------
class Javelot(Bipede):
    DEF = dict(Bipede.DEF, kgl=0, kdl=0, sd=0, cd=0, ld=0, sg=0, cg=0)
    def pose(s, p, extra=None):   # (comme Bipede.pose, mais le plan du genou — kgl, kdl — se règle à part du pied)
        q = {**s.DEF, **p}; J = s.J; ix = s.ix
        Rb = ry(q['bl']) * rz(q['br']) * rx(q['bt']); B = J[ix['Hips']] + np.array([q['bx'], q['by'], q['bz']])
        r = {'Hips': Rb, 'Torse': ry(q['tl']) * rz(q['tr']) * rx(q['tt']), 'Tete': ry(q['hl']) * rz(q['hr']) * rx(q['ht'])}
        r.update(BrasD=rx(q['sd']), AvD=rx(q['cd']), Lance=rx(q['ld']), BrasG=rx(q['sg']), AvG=rx(q['cg']))
        for c, (cu, ja, pi) in {'g': ('CuisseG', 'JambeG', 'LeftFoot'), 'd': ('CuisseD', 'JambeD', 'RightFoot')}.items():
            H = B + Rb.apply(J[ix[cu]] - J[ix['Hips']]); cible = J[ix[pi]] + np.array([q['p%sx' % c], q['p%sy' % c], q['p%sz' % c]])
            R1, R2 = s.jambe((cu, ja, pi), H, ry(q['k%sl' % c]), cible); R3 = ry(q['p%sl' % c]) * rx(q['p%st' % c])
            r[cu] = Rb.inv() * R1; r[ja] = R1.inv() * R2; r[pi] = R2.inv() * R3
        return r, B
G.__class__ = Javelot
GARDE = dict(by=0.04, pgz=-0.13, pdz=0.15)                                   # en garde, de profil, les pieds moins écartés que dans le modèle
def avec(base, **k): d = dict(base); d.update(k); return d
S_MARCHE, T_MARCHE = 0.36, 0.5
def marche(u):   # il court vers l'avant : le bassin tourné vers sa cible, le torse resté de trois quarts, la lance levée
    w = 2 * np.pi; q = G.pas(u, S_MARCHE, 0.5, 0.06); f = np.sin(w * (u - 0.05))
    q['pgz'] += -0.29; q['pdz'] += 0.33
    q.update(bl=78 + 5 * f, tl=-58 - 9 * f, hl=-18 + 4 * f, by=0.035 - 0.012 * np.cos(2 * w * (u - 0.05)), bz=0.01, bt=5, tt=4, pgx=0.12, pdx=-0.12, pdl=75, pgl=-8,
             sd=4 + 3 * np.sin(2 * w * u), sg=14 + 14 * f, cg=10)
    return q
def repos():
    def f(u):
        w = 2 * np.pi * u; return avec(GARDE, by=0.04 + 0.006 * np.sin(w), tt=1.5 * np.sin(w), sd=3 * np.sin(w + 0.5), cd=2 * np.sin(w + 1), sg=6 + 4 * np.sin(w + 2), hl=6 * np.sin(w * 1 + 0.8), bz=0.008 * np.sin(w))
    return G.film_boucle(f, 2.4)
def arme():   # 0 → 1,0 s : il se fend et arme (le jeu place le film selon la ligne rouge) ; à 1,0 s le javelot du jeu part : le bras fouette juste là ; puis il en reprend un
    cles = [(0, GARDE), (0.4, avec(GARDE, by=0.01, pgz=-0.06, pdz=0.07, tt=-6, sd=-8, sg=-10, ld=12)), (0.85, dict(by=-0.02, bz=-0.035, tt=-15, sd=-20, cd=-14, ld=42, sg=-22, cg=-6, ht=6)),
            (0.94, dict(by=-0.025, bz=0.0, tt=-4, sd=18, cd=-22, ld=14, sg=-6)), (1.02, dict(by=-0.035, bz=0.07, tt=20, sd=86, cd=30, sg=30, cg=14, ht=-10, pdy=0.012, pdt=26, pdz=0.05)),
            (1.17, dict(by=-0.04, bz=0.085, tt=27, sd=118, cd=38, sg=38, cg=18, ht=-14, pdy=0.02, pdt=34, pdz=0.07)), (1.45, dict(by=-0.02, bz=0.05, tt=14, sd=70, cd=20, sg=22, pdz=0.07)),
            (1.8, avec(GARDE, tt=-4, sd=-28, cd=-40, ld=30, sg=8)), (2.05, GARDE)]
    return G.film_cles(cles, 2.05)
def pique():   # 0,5 s d'élan, puis il pique de haut en bas, droit devant
    cles = [(0, GARDE), (0.28, avec(GARDE, bz=-0.03, tt=-9, sd=-14, cd=-10, ld=18, sg=-12)), (0.44, avec(GARDE, bz=-0.035, tt=-11, sd=-16, cd=-12, ld=22, sg=-14)),
            (0.52, dict(by=-0.01, bz=0.07, pgz=-0.03, pdz=0.10, tt=16, sd=44, cd=12, ld=-22, sg=26, pdt=20)), (0.62, dict(by=-0.015, bz=0.08, pgz=-0.03, pdz=0.10, tt=19, sd=50, cd=14, ld=-26, sg=30, pdt=22)),
            (0.8, avec(GARDE, bz=0.03, tt=7, sd=20, cd=6, ld=-8)), (1.0, GARDE)]
    return G.film_cles(cles, 1.0)
def recul():   # un bond en arrière (0,5 s) : il se ramasse, décolle, les pieds remontent, il retombe en garde
    cles = [(0, GARDE), (0.08, avec(GARDE, by=-0.03, tt=8)), (0.25, avec(GARDE, by=0.05, pgy=0.07, pdy=0.05, pgz=-0.20, pdz=0.20, pgt=25, pdt=20, tt=-6, sg=-16, sd=-6)),
            (0.42, avec(GARDE, by=0.02, pgy=0.01, pdy=0.0, tt=2)), (0.5, avec(GARDE, by=-0.02, tt=7)), (0.7, GARDE)]
    return G.film_cles(cles, 0.7)
def coup():
    cles = [(0, GARDE), (0.08, avec(GARDE, bz=-0.04, tt=-13, ht=-10, sd=-10, sg=-18, br=5)), (0.22, avec(GARDE, bz=-0.02, tt=-5, sg=-8)), (0.42, GARDE)]
    return G.film_cles(cles, 0.42)
def mort():   # il chancelle, lâche prise, ses jambes plient, il s'effondre sur le dos
    cles = [(0, GARDE), (0.2, avec(GARDE, bz=-0.04, tt=-14, ht=-16, sd=-12, sg=-25, br=4)), (0.5, dict(by=-0.07, bz=-0.03, bt=-12, tt=-10, ht=-10, sd=30, cd=20, sg=10, br=-3)),
            (0.85, dict(by=-0.22, bz=-0.10, bt=-48, tt=-12, ht=-20, sd=62, cd=30, sg=-25, cg=-20, pgz=-0.06, pdz=0.04)),
            (1.1, dict(by=-0.335, bz=-0.17, bt=-80, tt=-8, ht=-12, sd=88, cd=34, sg=-52, cg=-24, pgz=-0.08, pdz=0.06, pgt=-20)),
            (1.2, dict(by=-0.325, bz=-0.17, bt=-77, tt=-8, ht=-14, sd=86, cd=34, sg=-50, cg=-24, pgz=-0.08, pdz=0.06, pgt=-20)), (1.45, dict(by=-0.335, bz=-0.17, bt=-80, tt=-8, ht=-12, sd=88, cd=34, sg=-52, cg=-24, pgz=-0.08, pdz=0.06, pgt=-20))]
    return G.film_cles(cles, 1.45)
FILMS = {'repos': (repos, 2.4), 'marche': (lambda: G.film_boucle(marche, T_MARCHE), T_MARCHE), 'arme': (arme, 2.05), 'pique': (pique, 1.0), 'recul': (recul, 0.7), 'coup': (coup, 0.42), 'mort': (mort, 1.45)}
if __name__ == '__main__' and sys.argv[1] == 'films':
    G.ecrire({n: (f(), T) for n, (f, T) in FILMS.items()}, DOS); print('films écrits', list(FILMS))
