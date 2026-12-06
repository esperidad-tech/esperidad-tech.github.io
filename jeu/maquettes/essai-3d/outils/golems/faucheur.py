# Le faucheur (modèle de Tripo DISPONIBLE le 6 décembre : en garde, les jambes très écartées, la faux levée sur l'épaule, tenue à deux mains,
# un bouclier rond devant le torse). Le modèle « debout, de face » attend des crédits Higgsfield (image : origine/golems/debout/faucheur.jpg).
#   python3 lire.py ../../origine/golems/tripo/faucheur.glb /tmp/gol/faucheur ; python3 faucheur.py peau | films
# Les deux bras, le bouclier et la faux ne font qu'UNE pièce (« Faux ») qui tourne autour des épaules : ses mains tiennent le manche, soudées.
# La jambe « G » (x > 0) est la jambe pliée, la « D » la jambe tendue.
import sys, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from quadrupede import *
DOS = '/tmp/gol/faucheur'
CH = {'jg': [(0.07, 0.39, -0.06), (0.215, 0.225, -0.01), (0.27, 0.07, 0.015), (0.31, 0.0, 0.04)], 'jd': [(-0.09, 0.40, -0.03), (-0.245, 0.225, -0.02), (-0.385, 0.07, -0.04), (-0.425, 0.0, -0.03)]}
OS = [('Hips', None, (0, 0.42, -0.03)), ('Torse', 'Hips', (0, 0.47, -0.03)), ('Tete', 'Torse', (0.01, 0.675, -0.01)), ('Faux', 'Torse', (0.03, 0.64, -0.05)),
      ('CuisseG', 'Hips', CH['jg'][0]), ('JambeG', 'CuisseG', CH['jg'][1]), ('LeftFoot', 'JambeG', CH['jg'][2]),
      ('CuisseD', 'Hips', CH['jd'][0]), ('JambeD', 'CuisseD', CH['jd'][1]), ('RightFoot', 'JambeD', CH['jd'][2])]
class Faucheur(Bipede):
    DEF = dict(Bipede.DEF, kgl=0, kdl=0, fz=0, fx=0, fy=0)
    def pose(s, p, extra=None):   # (comme Bipede.pose ; le plan de chaque genou — kgl, kdl — se règle à part ; fz, fx, fy : la pièce « Faux »)
        q = {**s.DEF, **p}; J = s.J; ix = s.ix
        Rb = ry(q['bl']) * rz(q['br']) * rx(q['bt']); B = J[ix['Hips']] + np.array([q['bx'], q['by'], q['bz']])
        r = {'Hips': Rb, 'Torse': ry(q['tl']) * rz(q['tr']) * rx(q['tt']), 'Tete': ry(q['hl']) * rz(q['hr']) * rx(q['ht']), 'Faux': ry(q['fy']) * rx(q['fx']) * rz(q['fz'])}
        for c, (cu, ja, pi) in {'g': ('CuisseG', 'JambeG', 'LeftFoot'), 'd': ('CuisseD', 'JambeD', 'RightFoot')}.items():
            H = B + Rb.apply(J[ix[cu]] - J[ix['Hips']]); cible = J[ix[pi]] + np.array([q['p%sx' % c], q['p%sy' % c], q['p%sz' % c]])
            R1, R2 = s.jambe((cu, ja, pi), H, ry(q['k%sl' % c]), cible); R3 = ry(q['p%sl' % c]) * rx(q['p%st' % c])
            r[cu] = Rb.inv() * R1; r[ja] = R1.inv() * R2; r[pi] = R2.inv() * R3
        return r, B
G = Faucheur(DOS, OS); ix = G.ix; J = G.J
def peau():
    P = G.P; x, y, z = P.T; os = np.full(len(P), ix['Hips'])
    c, k, d, noms = plus_proche(P, CH)
    for i, n in enumerate(noms):
        cote = x > 0.02 if n[1] == 'g' else x < -0.02
        sel = cote & (c == i) & (y < 0.40) & ((d < 0.10) | (y < 0.20)) & ~((x > 0.30) & (y > 0.245))
        cu, ja, pi = ('CuisseG', 'JambeG', 'LeftFoot') if n[1] == 'g' else ('CuisseD', 'JambeD', 'RightFoot')
        os[sel & (k == 0)] = ix[cu]; os[sel & (k >= 1)] = ix[ja]; os[sel & (y < 0.06)] = ix[pi]
    haut = y > 0.47
    os[haut] = ix['Faux']                                                                          # les bras, le bouclier, la faux : une seule pièce…
    os[haut & (np.abs(x) < 0.125) & (y < 0.69) & (z < 0.07) & (z > -0.16)] = ix['Torse']            # … sauf le torse, derrière le bouclier
    os[(np.abs(x - 0.01) < 0.115) & (y > 0.665) & (y < 0.86) & (np.abs(z) < 0.135) & ~((x > 0.085) & (z < -0.085))] = ix['Tete']   # … et la tête (le manche passe juste derrière elle)
    os[(x > 0.30) & (y > 0.245) & (y <= 0.47)] = ix['Faux']                                        # le talon du manche, qui descend plus bas
    bas = (y > 0.41) & (y <= 0.47)
    os[bas & (((x > 0.11) & (z > 0.02)) | (np.abs(x) > 0.16) | (z > 0.2))] = ix['Faux']                # l'avant-bras qui tient le bas du manche, la pointe de la lame
    os[bas & (y > 0.42) & (z > 0.07) & (np.abs(x + 0.015) < 0.12)] = ix['Faux']                    # le bas du bouclier
    return os
G.os = peau(); G.decouper()
if __name__ == '__main__' and sys.argv[1] == 'peau':
    import os as _o; _o.makedirs(DOS + '/v', exist_ok=True); np.save(DOS + '/v/os.npy', G.os); np.save(DOS + '/v/P.npy', G.P); np.save(DOS + '/v/I.npy', G.I); print({n: int((G.os == k).sum()) for k, n in enumerate(G.nom)})

# ---------------- ses films ----------------
def avec(base, **k): d = dict(base); d.update(k); return d
GARDE = dict(pgx=-0.11, pdx=0.19, by=0.0, kgl=-35, kdl=35)        # debout : les pieds ramenés sous lui (le modèle les a très écartés)
S_MARCHE, T_MARCHE = 0.46, 0.5   # (à sa taille de 2,5 : un peu plus de deux pas doubles par seconde)
def marche(u):   # il avance d'un pas lourd, la faux toujours levée sur l'épaule, prête
    w = 2 * np.pi; q = G.pas(u, S_MARCHE, 0.56, 0.055); f = np.sin(w * (u - 0.05))
    q.update(GARDE); q.update(kgl=-62, kdl=62, by=-0.006 - 0.009 * np.cos(2 * w * (u - 0.05)), bx=0.016 * f, br=3 * f, bl=7 * f, tl=-6 * f, tt=4 + 1.5 * np.cos(2 * w * u), hl=-2 * f, fz=3 * np.sin(2 * w * u + 0.5), fx=2 * f)
    return q
def repos():
    def f(u):
        w = 2 * np.pi * u; return avec(GARDE, by=0.004 * np.sin(w), tt=1.2 * np.sin(w), hl=9 * np.sin(w + 0.7), fz=2.5 * np.sin(w + 1), fx=1.5 * np.sin(w))
    return G.film_boucle(f, 3.0)
# Ses coups : les bras, le bouclier et la faux sont UNE pièce — elle ne peut pas tourner beaucoup sans se décoller du torse. C'est donc tout le
# haut du corps qui fauche : le bassin (bl), le torse (tl) et un peu les épaules (fy) tournent ensemble, de l'arrière d'un côté à l'autre côté.
def fauche():   # 0 → 1,0 s : il se tord en arrière, la faux derrière lui (le jeu place le film selon l'éventail rouge) ; à 1,0 s elle balaie le demi-cercle devant lui
    cles = [(0, GARDE), (0.45, avec(GARDE, by=-0.01, bl=-10, tl=-18, fy=-6, tt=-4, hl=20, fz=-5)), (1.0, avec(GARDE, by=-0.025, bl=-18, tl=-32, fy=-12, tt=-8, tr=-4, hl=40, fz=-10)),
            (1.06, avec(GARDE, by=-0.05, bl=0, tl=10, fy=8, tt=14, hl=0, fx=8)), (1.13, avec(GARDE, by=-0.06, bl=20, tl=50, fy=30, tt=22, hl=-25, fx=14)),
            (1.19, avec(GARDE, by=-0.06, bl=28, tl=62, fy=40, tt=24, hl=-40, fx=15)), (1.3, avec(GARDE, by=-0.055, bl=30, tl=66, fy=44, tt=24, hl=-42, fx=15)),
            (1.6, avec(GARDE, by=-0.03, bl=14, tl=30, fy=18, tt=10, hl=-18, fx=6)), (1.9, GARDE)]
    return G.film_cles(cles, 1.9)
def coupe():   # son petit coup (le jeu frappe à 0,5 s) : un demi-tour du torse, plus court
    cles = [(0, GARDE), (0.3, avec(GARDE, bl=-5, tl=-15, fy=-5, tt=-6, hl=12, fz=-6)), (0.42, avec(GARDE, by=-0.02, bl=5, tl=15, fy=10, tt=14, fx=10)),
            (0.5, avec(GARDE, by=-0.035, bl=12, tl=40, fy=22, tt=20, hl=-20, fx=14)), (0.6, avec(GARDE, by=-0.035, bl=14, tl=46, fy=26, tt=21, hl=-22, fx=14)),
            (0.85, avec(GARDE, by=-0.01, bl=5, tl=15, fy=8, tt=6)), (1.05, GARDE)]
    return G.film_cles(cles, 1.05)
def volte():   # son bond (0,5 s ; c'est le jeu qui le soulève) : il se ramasse, replie les jambes, retombe en garde
    cles = [(0, GARDE), (0.07, avec(GARDE, by=-0.03, tt=8)), (0.25, avec(GARDE, pgy=0.07, pdy=0.08, pgt=20, pdt=22, tt=-5, fz=-6)), (0.43, avec(GARDE, pgy=0.015, pdy=0.02, tt=2)),
            (0.5, avec(GARDE, by=-0.03, tt=8)), (0.68, GARDE)]
    return G.film_cles(cles, 0.68)
def coup():
    cles = [(0, GARDE), (0.08, avec(GARDE, bz=-0.035, tt=-10, br=4, hl=14, ht=-6, fz=-8)), (0.22, avec(GARDE, bz=-0.02, tt=-4, br=2)), (0.42, GARDE)]
    return G.film_cles(cles, 0.42)
def mort():   # il chancelle, lâche prise : la faux bascule, ses genoux plient, il tombe en avant
    cles = [(0, GARDE), (0.2, avec(GARDE, bz=-0.03, tt=-10, ht=-12, fz=-10, br=3)), (0.6, avec(GARDE, by=-0.09, bt=8, tt=10, ht=10, fz=30, fx=10)),
            (1.0, dict(by=-0.24, bz=0.10, bt=50, tt=18, ht=18, fz=70, fx=20, pgx=-0.05, pdx=0.09)), (1.2, dict(by=-0.33, bz=0.16, bt=78, tt=10, ht=20, fz=96, fx=24, pgx=-0.05, pdx=0.09)),
            (1.3, dict(by=-0.32, bz=0.16, bt=75, tt=10, ht=19, fz=94, fx=24, pgx=-0.05, pdx=0.09)), (1.55, dict(by=-0.33, bz=0.16, bt=78, tt=10, ht=20, fz=96, fx=24, pgx=-0.05, pdx=0.09))]
    return G.film_cles(cles, 1.55)
FILMS = {'repos': (repos, 3.0), 'marche': (lambda: G.film_boucle(marche, T_MARCHE), T_MARCHE), 'fauche': (fauche, 1.9), 'coupe': (coupe, 1.05), 'volte': (volte, 0.68), 'coup': (coup, 0.42), 'mort': (mort, 1.55)}
if __name__ == '__main__' and sys.argv[1] == 'films':
    G.ecrire({n: (f(), T) for n, (f, T) in FILMS.items()}, DOS); print('films écrits', list(FILMS))
