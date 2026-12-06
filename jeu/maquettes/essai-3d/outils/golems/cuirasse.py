# Le cuirassé debout (modèle de Tripo : voûté sous sa carapace, bras griffus) : squelette, pièces dures, films. (Sa boule : cuirasse-boule.glb, à part.)
#   python3 lire.py ../../origine/golems/tripo/cuirasse-debout.glb /tmp/gol/cuirasse-debout ; python3 cuirasse.py peau | films
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from quadrupede import *
DOS = '/tmp/gol/cuirasse-debout'
CH = {'jg': [(0.11, 0.27, -0.10), (0.14, 0.17, -0.085), (0.15, 0.07, -0.14), (0.18, 0.0, -0.10)], 'jd': [(-0.115, 0.27, -0.075), (-0.135, 0.17, -0.05), (-0.175, 0.07, -0.115), (-0.18, 0.0, -0.08)],
      'bg': [(0.24, 0.44, -0.09), (0.265, 0.29, -0.117), (0.276, 0.17, -0.08)], 'bd': [(-0.22, 0.445, -0.02), (-0.265, 0.29, -0.03), (-0.28, 0.17, 0.0)]}
OS = [('Hips', None, (0, 0.27, -0.10)), ('Torse', 'Hips', (0, 0.31, -0.10)), ('Tete', 'Torse', (0.0, 0.43, 0.0)), ('BrasG', 'Torse', CH['bg'][0]), ('BrasD', 'Torse', CH['bd'][0]),
      ('CuisseG', 'Hips', CH['jg'][0]), ('JambeG', 'CuisseG', CH['jg'][1]), ('LeftFoot', 'JambeG', CH['jg'][2]),
      ('CuisseD', 'Hips', CH['jd'][0]), ('JambeD', 'CuisseD', CH['jd'][1]), ('RightFoot', 'JambeD', CH['jd'][2])]
G = Bipede(DOS, OS); G.P[:, 0] += 0.185; ix = G.ix; J = G.J      # (le modèle n'était pas au milieu : il était posé à côté de sa boule)
def peau():
    P = G.P; x, y, z = P.T; os = np.full(len(P), ix['Torse']); os[(y < 0.30) & (z > -0.19) & (np.abs(x) < 0.2)] = ix['Hips']   # (le bas de la carapace, derrière, reste avec le dos)
    c, k, d, noms = plus_proche(P, CH)
    for i, n in enumerate(noms):
        cote = x > 0 if n[1] == 'g' else x < 0
        if n[0] == 'j':
            sel = cote & (c == i) & (y < 0.295) & (d < 0.105) & (np.abs(x) > 0.02)
            cu, ja, pi = ('CuisseG', 'JambeG', 'LeftFoot') if n[1] == 'g' else ('CuisseD', 'JambeD', 'RightFoot')
            os[sel & (k == 0)] = ix[cu]; os[sel & (k >= 1)] = ix[ja]; os[sel & (y < 0.06)] = ix[pi]
        else: os[cote & (c == i) & (d < 0.085) & (np.abs(x) > 0.19) & (y < 0.50)] = ix['BrasG' if n[1] == 'g' else 'BrasD']
    os[(np.abs(x) < 0.10) & (y > 0.375) & (y < 0.535) & (z > -0.005)] = ix['Tete']
    return os
G.os = peau(); G.decouper()
if __name__ == '__main__' and sys.argv[1] == 'peau':
    import os as _o; _o.makedirs(DOS + '/v', exist_ok=True); np.save(DOS + '/v/os.npy', G.os); np.save(DOS + '/v/P.npy', G.P); np.save(DOS + '/v/I.npy', G.I); print({n: int((G.os == k).sum()) for k, n in enumerate(G.nom)})

# ---------------- ses films ----------------
def avec(base, **k): d = dict(base); d.update(k); return d
def bras(g, d=None, **k): return dict(agp=g, adp=g if d is None else d, **k)
S_MARCHE, T_MARCHE = 0.17, 0.42
def marche(u):   # il se dandine, lourd : petits pas, la carapace qui roule d'une épaule à l'autre, les bras qui balancent à contre-temps
    w = 2 * np.pi; q = G.pas(u, S_MARCHE, 0.58, 0.035); f = np.sin(w * (u - 0.05))
    q.update(by=-0.008 - 0.006 * np.cos(2 * w * (u - 0.05)), bx=0.016 * f, br=4.5 * f, bl=7 * f, tl=-5 * f, tr=-2.5 * f, tt=4 + 1.5 * np.cos(2 * w * u), hl=-3 * f, agp=-9 * f, adp=9 * f)
    return q
def repos():
    def f(u):
        w = 2 * np.pi * u; return dict(by=-0.004 + 0.004 * np.sin(w), tt=1.5 * np.sin(w), hl=10 * np.sin(w + 0.7), ht=3 * np.sin(2 * w), agp=2 * np.sin(w + 1), adp=2 * np.sin(w + 2), agr=2 + 2 * np.sin(w), adr=2 + 2 * np.sin(w))
    return G.film_boucle(f, 3.0)
def frappe():   # 0,8 s d'élan : il se redresse, lève ses deux bras griffus ; puis il les abat devant lui (le coup du jeu tombe à 0,8 s)
    cles = [(0, {}), (0.35, dict(by=0.012, tt=-10, bz=-0.02, **bras(70, 80), agr=10, adr=10, ht=-8)), (0.72, dict(by=0.02, tt=-17, bz=-0.03, **bras(128, 140), agr=14, adr=14, ht=-14)),
            (0.8, dict(by=-0.03, tt=24, bz=0.05, **bras(35, 30), ht=12, pdz=0.04)), (0.88, dict(by=-0.04, tt=30, bz=0.06, **bras(12, 8), ht=14, pdz=0.05)),
            (1.1, dict(by=-0.02, tt=14, bz=0.03, **bras(6))), (1.35, {})]
    return G.film_cles(cles, 1.35)
def ramasse():   # il se met en boule : les genoux plient, le dos s'arrondit vers l'avant, la tête et les bras rentrent (à la fin, le jeu montre la boule)
    cles = [(0, {}), (0.3, dict(by=-0.04, tt=18, ht=20, **bras(20), agr=-8, adr=-8)), (0.7, dict(by=-0.085, tt=48, bz=0.02, ht=38, **bras(55), agr=-16, adr=-16)),
            (1.0, dict(by=-0.105, tt=68, bz=0.03, bt=8, ht=46, **bras(70), agr=-20, adr=-20))]
    return G.film_cles(cles, 1.0)
def coup():
    cles = [(0, {}), (0.08, dict(bz=-0.035, tt=-9, br=4, hl=14, ht=-6, **bras(-10))), (0.22, dict(bz=-0.02, tt=-4, br=2)), (0.42, {})]
    return G.film_cles(cles, 0.42)
def mort():   # il chancelle et tombe en avant, sur le ventre, la carapace en l'air
    cles = [(0, {}), (0.2, dict(bz=-0.03, tt=-10, ht=-12, **bras(-14), br=3)), (0.55, dict(by=-0.06, bt=12, tt=14, ht=12, **bras(20))),
            (0.9, dict(by=-0.14, bz=0.09, bt=52, tt=22, ht=20, **bras(50), agr=20, adr=20)), (1.08, dict(by=-0.185, bz=0.14, bt=78, tt=14, ht=24, **bras(64), agr=28, adr=28)),
            (1.18, dict(by=-0.175, bz=0.14, bt=75, tt=14, ht=22, **bras(64), agr=28, adr=28)), (1.4, dict(by=-0.185, bz=0.14, bt=78, tt=14, ht=24, **bras(64), agr=28, adr=28))]
    return G.film_cles(cles, 1.4)
FILMS = {'repos': (repos, 3.0), 'marche': (lambda: G.film_boucle(marche, T_MARCHE), T_MARCHE), 'frappe': (frappe, 1.35), 'ramasse': (ramasse, 1.0), 'coup': (coup, 0.42), 'mort': (mort, 1.4)}
if __name__ == '__main__' and sys.argv[1] == 'films':
    G.ecrire({n: (f(), T) for n, (f, T) in FILMS.items()}, DOS); print('films écrits', list(FILMS))
