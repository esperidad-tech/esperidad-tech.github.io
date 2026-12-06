# Le colosse (modèle de Tripo : énorme, un fourneau dans le ventre, deux cheminées dans le dos avec leurs flammes) : squelette, pièces dures, films.
#   python3 lire.py ../../origine/golems/tripo/colosse.glb /tmp/gol/colosse ; python3 colosse.py peau | films
# Les flammes des cheminées sont modelées « en dur » : elles ont leur os à elles (« Flammes »), que le jeu fait trembler et grandir sans arrêt.
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from quadrupede import *
DOS = '/tmp/gol/colosse'
CH = {'jg': [(0.10, 0.31, 0.17), (0.145, 0.19, 0.19), (0.165, 0.08, 0.19), (0.16, 0.0, 0.22)], 'jd': [(-0.10, 0.31, 0.17), (-0.13, 0.19, 0.19), (-0.163, 0.08, 0.20), (-0.166, 0.0, 0.25)],
      'bg': [(0.33, 0.50, 0.14), (0.355, 0.29, 0.177), (0.366, 0.10, 0.25)], 'bd': [(-0.33, 0.50, 0.13), (-0.353, 0.28, 0.172), (-0.353, 0.10, 0.22)]}
OS = [('Hips', None, (0, 0.33, 0.14)), ('Torse', 'Hips', (0, 0.37, 0.12)), ('Tete', 'Torse', (0.0, 0.63, 0.10)), ('BrasG', 'Torse', CH['bg'][0]), ('BrasD', 'Torse', CH['bd'][0]), ('Flammes', 'Torse', (0.14, 0.845, -0.13)),
      ('CuisseG', 'Hips', CH['jg'][0]), ('JambeG', 'CuisseG', CH['jg'][1]), ('LeftFoot', 'JambeG', CH['jg'][2]),
      ('CuisseD', 'Hips', CH['jd'][0]), ('JambeD', 'CuisseD', CH['jd'][1]), ('RightFoot', 'JambeD', CH['jd'][2])]
G = Bipede(DOS, OS); ix = G.ix; J = G.J
def peau():
    P = G.P; x, y, z = P.T; os = np.full(len(P), ix['Torse']); os[(y < 0.345) & (np.abs(x) < 0.27)] = ix['Hips']
    c, k, d, noms = plus_proche(P, CH)
    for i, n in enumerate(noms):
        cote = x > 0 if n[1] == 'g' else x < 0
        if n[0] == 'j':
            sel = cote & (y < 0.335) & (np.abs(x) > 0.04) & (np.abs(x) < 0.265) & ((d < 0.14) | (y < 0.27))   # (toute la jambe, jusqu'à sa surface : sinon des éclats restent en l'air quand elle bouge)
            cu, ja, pi = ('CuisseG', 'JambeG', 'LeftFoot') if n[1] == 'g' else ('CuisseD', 'JambeD', 'RightFoot')
            os[sel & (k == 0)] = ix[cu]; os[sel & (k >= 1)] = ix[ja]; os[sel & (y < 0.065)] = ix[pi]
        else: os[cote & (np.abs(x) > 0.265) & (y < 0.475)] = ix['BrasG' if n[1] == 'g' else 'BrasD']   # (tout le bras sous l'épaulière, poing compris)
    os[(np.abs(x) < 0.105) & (y > 0.615) & (y < 0.76) & (z > 0.04)] = ix['Tete']
    os[y > 0.848] = ix['Flammes']
    return os
G.os = peau(); G.decouper()
if __name__ == '__main__' and sys.argv[1] == 'peau':
    import os as _o; _o.makedirs(DOS + '/v', exist_ok=True); np.save(DOS + '/v/os.npy', G.os); np.save(DOS + '/v/P.npy', G.P); np.save(DOS + '/v/I.npy', G.I); print({n: int((G.os == k).sum()) for k, n in enumerate(G.nom)})

# ---------------- ses films ----------------
def avec(base, **k): d = dict(base); d.update(k); return d
def bras(g, d=None, **k): return dict(agp=g, adp=g if d is None else d, **k)
S_MARCHE, T_MARCHE = 0.34, 1.2   # (6 décembre, Romain : « imposant dans ses pas » — à sa taille de 5,1, un pas tous les 0,87 m : à sa vitesse du jeu, un pas toutes les 0,58 s, au lieu de quatre petits pas par seconde)
def marche(u):   # un géant : il lève haut le pied, le pose de tout son poids — le corps s'enfonce d'un coup, puis remonte lentement — et bascule d'un pied sur l'autre, ses poings se balancent au ras du sol
    w = 2 * np.pi; q = G.pas(u, S_MARCHE, 0.66, 0.07)   # (un pied se pose à u = 0, l'autre à u = 0,5 : c'est là que le jeu fait trembler le sol et sonner le pas)
    ph = (u % 0.5) / 0.5; choc = np.exp(-ph / 0.16) * (1 - np.exp(-ph / 0.025)); f = np.sin(w * (u - 0.08))
    q.update(by=-0.018 - 0.022 * choc + 0.004 * np.cos(2 * w * u), bx=0.04 * f, br=6.5 * f, bl=9 * f, tl=-7 * f, tr=-4.5 * f, tt=4 + 4 * choc, hl=-3 * f, ht=3 * choc,
             agp=13 - 15 * f, adp=13 + 15 * f, agr=14, adr=14)   # (ses poings touchent le sol au repos : les bras un peu levés et écartés, sinon ils s'y enfoncent quand le corps descend)
    return q
def repos():
    def f(u):
        w = 2 * np.pi * u; return dict(by=-0.005 + 0.005 * np.sin(w), tt=1.2 * np.sin(w), hl=8 * np.sin(w + 0.7), agp=1.5 * np.sin(w + 1), adp=1.5 * np.sin(w + 2), agr=1.5 + 1.5 * np.sin(w), adr=1.5 + 1.5 * np.sin(w))
    return G.film_boucle(f, 3.4)
def pilon():   # 0 → 1,0 s : il lève ses deux poings au-dessus de sa tête (le jeu place le film selon la zone rouge) ; puis il les abat : tout tremble
    cles = [(0, {}), (0.45, dict(by=0.01, tt=-8, bz=-0.02, **bras(75), agr=8, adr=8, ht=-6)), (1.0, dict(by=0.02, tt=-15, bz=-0.035, **bras(150), agr=12, adr=12, ht=-12)),
            (1.1, dict(by=-0.045, tt=26, bz=0.05, **bras(28), ht=12)), (1.18, dict(by=-0.06, tt=32, bz=0.06, **bras(6), ht=15)), (1.26, dict(by=-0.05, tt=29, bz=0.055, **bras(9), ht=14)),
            (1.6, dict(by=-0.025, tt=13, bz=0.03, **bras(5))), (1.95, {})]
    return G.film_cles(cles, 1.95)
def chaine():   # il lance sa chaîne : un bras part droit devant (0,3 s), puis il tire à lui (0,45 s)
    cles = [(0, {}), (0.14, dict(tt=-6, tl=-14, **bras(0, 30), bz=-0.02)), (0.3, dict(tt=10, tl=16, **bras(4, 92), bz=0.03, ht=4)), (0.42, dict(tt=11, tl=18, **bras(4, 96), bz=0.035, ht=4)),
            (0.75, dict(tt=-5, tl=-10, **bras(2, 50), bz=-0.025)), (1.0, {})]
    return G.film_cles(cles, 1.0)
def coup():
    cles = [(0, {}), (0.1, dict(bz=-0.025, tt=-6, br=3, hl=10, ht=-5, **bras(-6))), (0.26, dict(bz=-0.012, tt=-3, br=1)), (0.5, {})]
    return G.film_cles(cles, 0.5)
def mort():   # il tombe à genoux, puis de tout son long en avant ; ses poings touchent le sol les premiers
    cles = [(0, {}), (0.25, dict(bz=-0.03, tt=-9, ht=-12, **bras(-10), br=3)), (0.7, dict(by=-0.09, bt=6, tt=10, ht=10, **bras(18))), (1.0, dict(by=-0.14, bt=14, tt=18, ht=14, **bras(40))),
            (1.45, dict(by=-0.215, bz=0.12, bt=58, tt=22, ht=18, **bras(72), agr=16, adr=16)), (1.65, dict(by=-0.265, bz=0.17, bt=80, tt=12, ht=20, **bras(86), agr=24, adr=24)),
            (1.76, dict(by=-0.255, bz=0.17, bt=77, tt=12, ht=19, **bras(86), agr=24, adr=24)), (2.0, dict(by=-0.265, bz=0.17, bt=80, tt=12, ht=20, **bras(86), agr=24, adr=24))]
    return G.film_cles(cles, 2.0)
FILMS = {'repos': (repos, 3.4), 'marche': (lambda: G.film_boucle(marche, T_MARCHE), T_MARCHE), 'pilon': (pilon, 1.95), 'chaine': (chaine, 1.0), 'coup': (coup, 0.5), 'mort': (mort, 2.0)}
if __name__ == '__main__' and sys.argv[1] == 'films':
    G.ecrire({n: (f(), T) for n, (f, T) in FILMS.items()}, DOS); print('films écrits', list(FILMS))
