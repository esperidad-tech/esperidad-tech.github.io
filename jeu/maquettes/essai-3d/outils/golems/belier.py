# Le bélier (modèle de Tripo, ramassé, les pattes avant étendues : il gratte le sol avant de charger) : squelette, pièces dures, films.
#   python3 lire.py ../../origine/golems/tripo/belier.glb /tmp/gol/belier ; python3 belier.py peau | films
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from quadrupede import *
DOS = '/tmp/gol/belier'
CH = {'ag': [(0.19, 0.27, 0.05), (0.19, 0.14, 0.10), (0.22, 0.06, 0.22), (0.26, 0.0, 0.33)], 'ad': [(-0.20, 0.27, 0.08), (-0.235, 0.15, 0.16), (-0.25, 0.07, 0.29), (-0.245, 0.0, 0.40)],
      'pg': [(0.09, 0.27, -0.24), (0.075, 0.13, -0.42), (0.08, 0.0, -0.40)], 'pd': [(-0.11, 0.27, -0.22), (-0.165, 0.13, -0.335), (-0.16, 0.0, -0.30)]}
OS = [('Hips', None, (0, 0.33, -0.05)), ('Tete', 'Hips', (0, 0.34, 0.29)), ('Queue', 'Hips', (0, 0.36, -0.37)),
      ('EpauleG', 'Hips', CH['ag'][0]), ('CoudeG', 'EpauleG', CH['ag'][1]), ('MainG', 'CoudeG', CH['ag'][2]),
      ('EpauleD', 'Hips', CH['ad'][0]), ('CoudeD', 'EpauleD', CH['ad'][1]), ('MainD', 'CoudeD', CH['ad'][2]),
      ('CuisseG', 'Hips', CH['pg'][0]), ('LeftFoot', 'CuisseG', CH['pg'][1]), ('CuisseD', 'Hips', CH['pd'][0]), ('RightFoot', 'CuisseD', CH['pd'][1])]
G = Quadrupede(DOS, OS); ix = G.ix; J = G.J
G.PATTES = {'ag': ['EpauleG', 'CoudeG', 'MainG'], 'ad': ['EpauleD', 'CoudeD', 'MainD'], 'pg': ['CuisseG', 'LeftFoot'], 'pd': ['CuisseD', 'RightFoot']}
G.LIBRES = {'ht': ('Tete', 'x'), 'hl': ('Tete', 'y'), 'hr': ('Tete', 'z'), 'qt': ('Queue', 'x'), 'ql': ('Queue', 'y')}
nettoyer(G, np.load(DOS + '/lab.npy'))
def peau():
    P = G.P; x, y, z = P.T; os = np.full(len(P), ix['Hips'])
    c, k, d, noms = plus_proche(P, CH)
    for i, n in enumerate(noms):
        av = n[0] == 'a'; cote = x > 0 if n[1] == 'g' else x < 0
        zone = cote & (y < 0.30) & ((z > -0.03) & (np.abs(x) > 0.115) if av else (z < -0.15) & (np.abs(x) > 0.025))
        sel = zone & (c == i) & (d < (0.085 if av else 0.075)) & ~((y > 0.2) & (d > 0.05))
        for j, o in enumerate(G.PATTES[n]): os[sel & (k == min(j, len(G.PATTES[n]) - 1))] = ix[o]
        os[sel & (k >= len(G.PATTES[n]) - 1)] = ix[G.PATTES[n][-1]]
    os[(z > 0.295) & (y > 0.09) & ((np.abs(x) < 0.125) | (y > 0.19))] = ix['Tete']                # (la tête et ses cornes)
    os[(z < -0.375) & (y > 0.215) & (np.abs(x) < 0.14)] = ix['Queue']
    return os
G.os = peau(); G.decouper()
if __name__ == '__main__' and sys.argv[1] == 'peau':
    import os as _o; _o.makedirs(DOS + '/v', exist_ok=True); np.save(DOS + '/v/os.npy', G.os); np.save(DOS + '/v/P.npy', G.P); np.save(DOS + '/v/I.npy', G.I); print({n: int((G.os == k).sum()) for k, n in enumerate(G.nom)})

# ---------------- ses films ----------------
BOUTS = {'MainG': CH['ag'][3], 'MainD': CH['ad'][3], 'LeftFoot': CH['pg'][2], 'RightFoot': CH['pd'][2]}
def sol(q, part=1.0): return au_sol(G, BOUTS, q, part, 0.012)
def avec(base, **k): d = dict(base); d.update(k); return d
DEBOUT = dict(bt=-8, aga=30, agb=-6, agc=-16, ada=30, adb=-6, adc=-16, pga=5, pgb=0, pda=5, pdb=0, ht=4)     # debout sur ses quatre pattes, la tête un peu basse
S_MARCHE, T_MARCHE = 0.30, 0.5
def marche(u):   # au trot : les pattes vont par deux, en diagonale ; le coude et le poignet plient quand la patte revient vers l'avant
    w = 2 * np.pi * u; s, c = np.sin(w), np.cos(w); pl = lambda v: max(0.0, v)
    q = avec(DEBOUT, aga=30 + 17 * s, agb=-6 - 20 * pl(c), agc=-16 + 26 * pl(c), ada=30 - 17 * s, adb=-6 - 20 * pl(-c), adc=-16 + 26 * pl(-c),
             pga=5 - 15 * s, pgb=14 * pl(-c), pda=5 + 15 * s, pdb=14 * pl(c), br=2.2 * s, bl=2.5 * s, bx=0.006 * s, ht=4 + 2.5 * np.cos(2 * w), hl=-3 * s, qt=8 * np.sin(2 * w + 1), ql=10 * s)
    return sol(q)
def repos():
    def f(u):
        w = 2 * np.pi * u; return sol(avec(DEBOUT, bt=-8 + 0.8 * np.sin(w), ht=4 + 3 * np.sin(w + 0.6), hl=7 * np.sin(w * 1 + 2), qt=6 * np.sin(2 * w), ql=14 * np.sin(w + 1)))
    return G.film_boucle(f, 2.8)
def gratte():   # ramassé, la tête basse (la pose du modèle) : une patte avant racle le sol vers l'arrière, deux fois par tour ; la queue fouette
    def f(u):
        w = 2 * np.pi * u; k = (2 * u) % 1.0; g = np.sin(np.pi * min(1, k / 0.55)) ** 1.5 if k < 0.55 else 0.0; lev = np.sin(np.pi * min(1, k / 0.55))
        q = dict(ada=4 + 44 * (k / 0.55 if k < 0.55 else 1 - (k - 0.55) / 0.45) , adb=-22 * lev, adc=18 * lev, ht=10 + 5 * np.sin(2 * w), hl=3 * np.sin(w), qt=-14 + 8 * np.sin(4 * w), ql=18 * np.sin(2 * w), bz=-0.012 + 0.008 * np.sin(2 * w), bt=1.5 * np.sin(2 * w))
        return q
    return G.film_boucle(f, 0.9)
def charge(u):   # au galop : les deux pattes avant ensemble, les deux arrière ensemble, le corps qui bascule, la tête basse, cornes en avant
    w = 2 * np.pi * u; pl = lambda v: max(0.0, v); a = np.sin(w); h = np.sin(w + 2.3)
    q = dict(bt=-6 + 8 * np.sin(w + 0.9), aga=22 + 36 * a, agb=-8 - 26 * pl(np.cos(w)), agc=-10 + 30 * pl(np.cos(w)), ada=22 + 36 * np.sin(w - 0.35), adb=-8 - 26 * pl(np.cos(w - 0.35)), adc=-10 + 30 * pl(np.cos(w - 0.35)),
             pga=4 + 34 * h, pgb=22 * pl(np.cos(w + 2.3)), pda=4 + 34 * np.sin(w + 2.0), pdb=22 * pl(np.cos(w + 2.0)), ht=16 - 5 * np.sin(w + 0.9), qt=-25 + 6 * np.sin(2 * w), ql=6 * a)
    q = sol(q); q['by'] += 0.035 * pl(np.sin(w + 3.6)) ** 1.3; return q   # (un temps en l'air à chaque foulée)
def tete():   # 0,38 s d'élan (il recule, la tête rentrée), puis le coup de tête : tout le corps part en avant, la tête remonte
    cles = [(0, DEBOUT), (0.2, avec(DEBOUT, bz=-0.05, bt=-3, ht=22, aga=38, ada=38, pga=-4, pda=-4)), (0.33, avec(DEBOUT, bz=-0.06, bt=-2, ht=26, aga=40, ada=40, pga=-6, pda=-6)),
            (0.4, avec(DEBOUT, bz=0.10, bt=-13, ht=-22, aga=8, ada=8, pga=24, pda=24)), (0.5, avec(DEBOUT, bz=0.11, bt=-14, ht=-26, aga=6, ada=6, pga=26, pda=26)),
            (0.7, avec(DEBOUT, bz=0.04, ht=-6, aga=22, ada=22, pga=12, pda=12)), (0.9, DEBOUT)]
    return G.film_cles(cles, 0.9, couche=lambda t, q: sol(q))
def coup():
    cles = [(0, DEBOUT), (0.08, avec(DEBOUT, bz=-0.04, bt=-12, ht=-12, br=5, hl=14, aga=38, ada=36)), (0.22, avec(DEBOUT, bz=-0.02, bt=-10, ht=-4, br=2)), (0.42, DEBOUT)]
    return G.film_cles(cles, 0.42, couche=lambda t, q: sol(q))
def mort():   # ses pattes lâchent, il s'affaisse sur le flanc
    cles = [(0, DEBOUT), (0.18, avec(DEBOUT, bz=-0.03, bt=-12, ht=-14, br=4)), (0.5, avec(DEBOUT, bt=-2, by=-0.05, ht=14, br=-10, aga=10, ada=44, pga=22, pda=-8, agb=-20, adb=-24)),
            (0.85, dict(bt=-2, by=-0.10, br=-52, bx=-0.06, ht=18, hr=10, aga=-8, ada=40, pga=30, pda=-10, agb=-30, adb=-30, pgb=20, pdb=24, qt=20)),
            (1.05, dict(bt=-1, by=-0.135, br=-84, bx=-0.10, ht=14, hr=16, aga=-14, ada=36, pga=34, pda=-12, agb=-36, adb=-32, pgb=26, pdb=28, qt=30)),
            (1.15, dict(bt=-1, by=-0.125, br=-80, bx=-0.10, ht=13, hr=15, aga=-14, ada=36, pga=34, pda=-12, agb=-36, adb=-32, pgb=26, pdb=28, qt=30)),
            (1.4, dict(bt=-1, by=-0.135, br=-84, bx=-0.10, ht=14, hr=16, aga=-14, ada=36, pga=34, pda=-12, agb=-36, adb=-32, pgb=26, pdb=28, qt=30))]
    return G.film_cles(cles, 1.4, couche=lambda t, q: sol(q, part=max(0.0, 1 - t / 0.5)))
FILMS = {'repos': (repos, 2.8), 'marche': (lambda: G.film_boucle(marche, T_MARCHE), T_MARCHE), 'gratte': (gratte, 0.9), 'charge': (lambda: G.film_boucle(charge, 0.36), 0.36),
         'tete': (tete, 0.9), 'coup': (coup, 0.42), 'mort': (mort, 1.4)}
if __name__ == '__main__' and sys.argv[1] == 'films':
    G.ecrire({n: (f(), T) for n, (f, T) in FILMS.items()}, DOS); print('films écrits', list(FILMS))
