# Le porte-dalle (modèle de Tripo, ramassé derrière sa dalle) : son squelette, ses pièces dures, ses films.
#   (modèle : origine/golems/tripo/porte-dalle-18.glb, 18 000 triangles — lire.py d'abord)
#   python3 porte_dalle.py peau   → /tmp/gol/pd/os.npy (voir : python3 vues.py /tmp/gol/pd /tmp/gol/pd/os.npy)
#   python3 porte_dalle.py films  → /tmp/gol/pd/rig.json, Pd.npy, Nd.npy, J0.npy (puis rodeur/construire_glb.mjs)
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from bipede import *
DOS = '/tmp/gol/pd'
def cote(n, x, y, z): return [(n + 'G', (x, y, z)), (n + 'D', (-x, y, z))]
OS = [('Hips', None, (0, 0.34, -0.05)), ('Torse', 'Hips', (0, 0.42, -0.06)), ('Tete', 'Torse', (0, 0.62, 0.04)),
      ('BrasG', 'Torse', (0.38, 0.57, -0.02)), ('BrasD', 'Torse', (-0.38, 0.57, -0.02)), ('Dalle', 'Torse', (0, 0.57, -0.02)),   # (la dalle tourne autour de la ligne des épaules, comme les bras qui la tiennent)
      ('CuisseG', 'Hips', (0.24, 0.31, -0.03)), ('JambeG', 'CuisseG', (0.33, 0.18, 0.11)), ('LeftFoot', 'JambeG', (0.35, 0.08, 0.06)),
      ('CuisseD', 'Hips', (-0.24, 0.31, -0.03)), ('JambeD', 'CuisseD', (-0.33, 0.18, 0.11)), ('RightFoot', 'JambeD', (-0.35, 0.08, 0.06))]
G = Bipede(DOS, OS); ix = G.ix; J = G.J
def peau():
    P = G.P; x, y, z = P.T; ax = np.abs(x); os = np.full(len(P), ix['Torse']); os[y < 0.40] = ix['Hips']
    for c, sg in (('G', 1), ('D', -1)):
        m = (x * sg > 0.17) & (y < 0.37) & (z > -0.10)
        d = np.stack([seg_dist(P, J[ix['Cuisse' + c]], J[ix['Jambe' + c]]) - 0.03, seg_dist(P, J[ix['Jambe' + c]], J[ix[('Left' if c == 'G' else 'Right') + 'Foot']]), 9 + 0 * x], 1)
        k = np.argmin(d, 1); noms = ['Cuisse' + c, 'Jambe' + c]
        for i, n in enumerate(noms): os[m & (k == i) & (d[:, i] < 0.17)] = ix[n]
        os[(x * sg > 0.15) & (y < 0.088)] = ix[('Left' if c == 'G' else 'Right') + 'Foot']
        epaule = J[ix['Bras' + c]]; poignet = np.array([0.38 * sg, 0.40, 0.17]); da = seg_dist(P, epaule, poignet) - 0.02
        os[(x * sg > 0.24) & (y > 0.30) & (y < 0.555) & (z > -0.07) & (da < 0.125) & (da < d[:, 0] + 0.03)] = ix['Bras' + c]
    os[(ax < 0.11) & (y > 0.60) & (z > -0.03) & (y < 0.80)] = ix['Tete']
    os[(z > 0.185) & (y > 0.075) & (y < 0.69) & ~((ax < 0.11) & (y > 0.665))] = ix['Dalle']
    return os
G.os = peau(); G.decouper()
if __name__ == '__main__' and sys.argv[1] == 'peau':
    np.save(DOS + '/os.npy', G.os); print({n: int((G.os == k).sum()) for k, n in enumerate(G.nom)})

# ---------------- ses films ----------------
def extra(q, r):   # la dalle suit les bras (elle tourne comme eux autour de la ligne des épaules), sauf si on dit autrement
    return {'Dalle': rz(q.get('dr', 0)) * rx(-q.get('dp', (q['agp'] + q['adp']) / 2))}
def bras(a, **k): return dict(agp=a, adp=a, **k)
S_MARCHE, T_MARCHE = 0.50, 0.465   # (2,4 pas par seconde dans le jeu, à sa taille de 2,0)
def marche(u):
    w = 2 * np.pi; q = G.pas(u, S_MARCHE, 0.6, 0.045); f = np.sin(w * (u - 0.05))
    q.update(by=-0.014 - 0.009 * np.cos(2 * w * (u - 0.05)), bx=0.02 * f, br=3.0 * f, bl=6 * f, tl=-4.5 * f, tr=-1.5 * f, tt=5 + 1.5 * np.cos(2 * w * u), hl=-1.5 * f, **bras(1.5 * np.sin(2 * w * u + 1)))
    return q
def charge(u):
    w = 2 * np.pi; q = G.pas(u, 0.62, 0.5, 0.075); f = np.sin(w * (u - 0.05))
    q.update(by=-0.035 - 0.012 * np.cos(2 * w * (u - 0.05)), bz=0.03, bx=0.015 * f, br=2.5 * f, bl=7 * f, tl=-6 * f, tt=17 + 2 * np.cos(2 * w * u), ht=-10, **bras(7 + 2 * np.sin(2 * w * u)))
    return q
def repos():
    def f(u):
        w = 2 * np.pi * u; return dict(by=-0.004 + 0.004 * np.sin(w), tt=1.2 * np.sin(w), bx=0.007 * np.sin(w), br=0.8 * np.sin(w), hl=7 * np.sin(w + 0.6), ht=2 * np.sin(2 * w), **bras(1.0 * np.sin(w + 1.2)))
    return G.film_boucle(f, 2.6, extra)
def leve():   # 0 → 1,2 s : il lève la dalle (le jeu place le film selon le cercle rouge) ; puis il l'abat, et se redresse
    cles = [(0, {}), (0.5, dict(by=-0.025, tt=-5, **bras(52), ht=-6)), (1.0, dict(by=0.0, tt=-12, bz=-0.02, **bras(108), ht=-14)), (1.2, dict(by=0.012, tt=-15, bz=-0.03, **bras(122), ht=-16)),
            (1.3, dict(by=-0.07, tt=22, bz=0.03, **bras(-13), ht=10, pgz=0.03)), (1.42, dict(by=-0.06, tt=18, bz=0.03, **bras(-9), ht=8, pgz=0.03)), (1.7, dict(by=-0.03, tt=8, **bras(-2))), (2.0, {})]
    return G.film_cles(cles, 2.0, extra)
def frappe():   # 0,5 s d'élan, puis le coup : il recule et cogne droit devant (avec la dalle, ou des deux poings s'il ne l'a plus)
    cles = [(0, {}), (0.2, dict(bz=-0.03, by=-0.02, tt=-5, **bras(8))), (0.42, dict(bz=-0.06, by=-0.035, tt=-10, **bras(15), ht=4)),
            (0.5, dict(bz=0.11, by=-0.025, tt=16, **bras(-6), ht=-6, pgz=0.09, pgy=0.012)), (0.58, dict(bz=0.125, by=-0.03, tt=17, **bras(-7), ht=-6, pgz=0.10)),
            (0.75, dict(bz=0.06, by=-0.015, tt=7, **bras(-2), pgz=0.05, pgy=0.02)), (0.9, {})]
    return G.film_cles(cles, 0.9, extra)
def coup():
    cles = [(0, {}), (0.08, dict(bz=-0.045, by=-0.01, tt=-11, br=4, hl=16, ht=-8, **bras(9))), (0.22, dict(bz=-0.03, tt=-5, br=2, hl=6, **bras(4))), (0.45, {})]
    return G.film_cles(cles, 0.45, extra)
def mort():   # il chancelle, ses genoux lâchent, il tombe en avant sur sa dalle
    cles = [(0, {}), (0.18, dict(bz=-0.035, tt=-12, ht=-14, **bras(10), br=3)), (0.55, dict(by=-0.10, bt=10, tt=8, ht=14, **bras(-10), br=-2)),
            (0.95, dict(by=-0.17, bz=0.10, bt=55, tt=14, ht=20, **bras(-4), dp=-28)), (1.15, dict(by=-0.215, bz=0.16, bt=80, tt=8, ht=24, **bras(4), dp=-30)),
            (1.25, dict(by=-0.205, bz=0.16, bt=77, tt=8, ht=22, **bras(4), dp=-30)), (1.5, dict(by=-0.215, bz=0.16, bt=80, tt=8, ht=24, **bras(4), dp=-30))]
    return G.film_cles(cles, 1.5, extra)
FILMS = {'repos': (repos, 2.6), 'marche': (lambda: G.film_boucle(marche, T_MARCHE, extra), T_MARCHE), 'charge': (lambda: G.film_boucle(charge, 0.34, extra), 0.34),
         'leve': (leve, 2.0), 'frappe': (frappe, 0.9), 'coup': (coup, 0.45), 'mort': (mort, 1.5)}
if __name__ == '__main__' and sys.argv[1] == 'films':
    G.ecrire({n: (f(), T) for n, (f, T) in FILMS.items()}, DOS); print('films écrits', list(FILMS))
