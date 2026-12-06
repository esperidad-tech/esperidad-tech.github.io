# Le mortier (modèle de Tripo : une bête trapue à quatre pattes, une catapulte sur le dos, une boule de braise dans son godet).
#   python3 lire.py ../../origine/golems/tripo/mortier.glb /tmp/gol/mortier -90   (sa tête vers +z) ; python3 mortier.py peau | films
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from quadrupede import *
DOS = '/tmp/gol/mortier'
PIEDS = {'ag': (0.318, 0.254), 'ad': (-0.248, 0.424), 'pg': (0.118, -0.368), 'pd': (-0.333, -0.292)}                       # (x, z) de chaque pied
HAUTS = {'ag': (0.23, 0.27, 0.21), 'ad': (-0.205, 0.27, 0.33), 'pg': (0.10, 0.27, -0.25), 'pd': (-0.25, 0.27, -0.20)}      # le haut de chaque patte
PIVOT, BOULE = np.array([-0.02, 0.52, 0.085]), np.array([-0.066, 0.699, -0.377])   # (le centre de la boule : une sphère ajustée sur ses sommets, rayon 0,119)
OS = [('Hips', None, (0, 0.30, 0)), ('Tete', 'Hips', (-0.07, 0.30, 0.27)), ('Bras', 'Hips', tuple(PIVOT)), ('Boule', 'Bras', tuple(BOULE)),
      ('EpauleG', 'Hips', HAUTS['ag']), ('EpauleD', 'Hips', HAUTS['ad']), ('LeftFoot', 'Hips', HAUTS['pg']), ('RightFoot', 'Hips', HAUTS['pd'])]
G = Quadrupede(DOS, OS); ix = G.ix; J = G.J
G.PATTES = {'ag': ['EpauleG'], 'ad': ['EpauleD'], 'pg': ['LeftFoot'], 'pd': ['RightFoot']}
G.LIBRES = {'ht': ('Tete', 'x'), 'hl': ('Tete', 'y'), 'hr': ('Tete', 'z'), 'ca': ('Bras', 'x')}
CH = {c: [HAUTS[c], (PIEDS[c][0], 0.0, PIEDS[c][1])] for c in PIEDS}
def peau():
    P = G.P; x, y, z = P.T; os = np.full(len(P), ix['Hips'])
    c, k, d, noms = plus_proche(P, CH)
    for i, n in enumerate(noms): os[(c == i) & (y < 0.255) & (d < 0.125) & (np.sign(x) == np.sign(PIEDS[n][0])) & (np.sign(z) == np.sign(PIEDS[n][1]))] = ix[G.PATTES[n][0]]
    os[(z > 0.285) & (y > 0.10) & (y < 0.43) & (np.hypot(x + 0.07, z - 0.40) < 0.2) & (os == ix['Hips'])] = ix['Tete']
    da = seg_dist(P, PIVOT, BOULE); os[(da < 0.05) & (z < 0.06) & (y > 0.5)] = ix['Bras']                                # le bras de la catapulte
    rb = np.linalg.norm(P - BOULE, axis=1); os[rb < 0.17] = ix['Bras']; os[rb < 0.1225] = ix['Boule']                   # son godet (avec le bras), et la boule dedans
    return os
G.os = peau(); G.decouper()
if __name__ == '__main__' and sys.argv[1] == 'peau':
    import os as _o; _o.makedirs(DOS + '/v', exist_ok=True); np.save(DOS + '/v/os.npy', G.os); np.save(DOS + '/v/P.npy', G.P); np.save(DOS + '/v/I.npy', G.I); print({n: int((G.os == k).sum()) for k, n in enumerate(G.nom)})

# ---------------- ses films ----------------
BOUTS = {G.PATTES[c][0]: (PIEDS[c][0], 0.0, PIEDS[c][1]) for c in PIEDS}
def sol(q, part=1.0): return au_sol(G, BOUTS, q, part, 0.0)
def avec(base, **k): d = dict(base); d.update(k); return d
S_MARCHE, T_MARCHE = 0.24, 0.9
def marche(u):   # lourd et lent : les pattes par deux, en diagonale ; tout le dos roule d'un côté sur l'autre, la boule tangue au bout du bras
    w = 2 * np.pi * u; s = np.sin(w)
    return sol(dict(aga=13 * s, pda=13 * s, ada=-13 * s, pga=-13 * s, br=3.5 * s, bl=3 * s, bx=0.012 * s, bt=1.2 * np.cos(2 * w), ht=2 + 3 * np.cos(2 * w), hl=-4 * s, ca=2.2 * np.cos(2 * w + 0.6)))
def repos():
    def f(u):
        w = 2 * np.pi * u; return sol(dict(by=0.005 * np.sin(w), bt=0.8 * np.sin(w), ht=3 * np.sin(w + 0.5), hl=9 * np.sin(w + 2.0), ca=1.2 * np.sin(w + 1)))
    return G.film_boucle(f, 3.2)
def tire():   # 0 → 0,5 s : il s'arc-boute, le bras tire encore un peu en arrière ; à 0,5 s il lâche : le bras fouette, tout le corps encaisse ; puis il réarme lentement
    cles = [(0, {}), (0.3, dict(by=-0.02, bt=-3, ca=-6, ht=8, aga=-5, ada=-5, pga=6, pda=6)), (0.48, dict(by=-0.028, bt=-4, ca=-9, ht=10, aga=-6, ada=-6, pga=7, pda=7)),
            (0.56, dict(by=-0.012, bt=7, bz=0.02, ca=104, ht=-6, aga=8, ada=8, pga=-4, pda=-4)), (0.66, dict(by=0.01, bt=5, bz=0.015, ca=112, ht=-8, aga=6, ada=6, pga=-3, pda=-3)),
            (0.8, dict(by=-0.01, bt=-3, bz=-0.012, ca=100, ht=2)), (1.0, dict(bt=1, ca=96)), (1.9, dict(ca=10)), (2.1, dict(ca=-3)), (2.25, {})]
    return G.film_cles(cles, 2.25, couche=lambda t, q: q)
def coup():
    cles = [(0, {}), (0.08, dict(bz=-0.03, bt=-6, br=4, ht=-10, hl=12, ca=5)), (0.24, dict(bz=-0.015, bt=-3, br=1, ca=-3)), (0.45, {})]
    return G.film_cles(cles, 0.45)
def mort():   # ses pattes s'écartent, il s'écrase à plat ventre ; le bras de la catapulte retombe en avant, la boule roule
    cles = [(0, {}), (0.2, dict(bt=-5, ht=-12, br=3, ca=6)), (0.55, dict(by=-0.07, bt=3, ht=10, aga=-22, ada=-22, pga=22, pda=22, age=18, ade=-18, pge=16, pde=-16, ca=30)),
            (0.9, dict(by=-0.155, bt=5, ht=16, aga=-48, ada=-48, pga=46, pda=46, age=30, ade=-30, pge=26, pde=-26, ca=96)),
            (1.0, dict(by=-0.145, bt=4, ht=14, aga=-46, ada=-46, pga=44, pda=44, age=30, ade=-30, pge=26, pde=-26, ca=108)),
            (1.3, dict(by=-0.155, bt=5, ht=16, aga=-48, ada=-48, pga=46, pda=46, age=30, ade=-30, pge=26, pde=-26, ca=104))]
    return G.film_cles(cles, 1.3)
FILMS = {'repos': (repos, 3.2), 'marche': (lambda: G.film_boucle(marche, T_MARCHE), T_MARCHE), 'tire': (tire, 2.25), 'coup': (coup, 0.45), 'mort': (mort, 1.3)}
if __name__ == '__main__' and sys.argv[1] == 'films':
    G.ecrire({n: (f(), T) for n, (f, T) in FILMS.items()}, DOS); print('films écrits', list(FILMS))
