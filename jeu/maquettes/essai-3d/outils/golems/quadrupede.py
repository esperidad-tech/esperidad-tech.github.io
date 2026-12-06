# Outils pour les golems à quatre pattes (6 décembre) : comme bipede.py (squelette posé à la main, pièces dures, films), mais les pattes ne
# « visent » pas : chacune est une chaîne de deux ou trois morceaux qu'on tourne à la main (épaule ou hanche, puis les articulations
# du dessous). Pour des bêtes trapues, aux pattes courtes (le bélier, le mortier) : le mouvement se lit surtout dans le corps.
# Repère : il regarde vers +z, y en haut. Les angles des pattes : + = le pied part vers l'ARRIÈRE (il pousse) ; - = vers l'avant.
import numpy as np, json
from bipede import *
class Quadrupede(Bipede):
    PATTES = {}        # nom court -> [os du haut, os suivants…]  (ex. 'ag': ['EpauleG', 'AvG'])
    LIBRES = {}        # autres os : nom du chiffre -> (os, axe 'x' | 'y' | 'z')   (ex. 'ht': ('Tete', 'x'))
    DEF = dict(bx=0, by=0, bz=0, bt=0, bl=0, br=0)
    def pose(s, p, extra=None):
        q = {**s.DEF, **p}; J = s.J; ix = s.ix
        r = {s.nom[0]: ry(q['bl']) * rz(q['br']) * rx(q['bt'])}; B = J[0] + np.array([q['bx'], q['by'], q['bz']])
        for c, noms in s.PATTES.items():
            for k, n in enumerate(noms):
                a = q.get(c + 'abcd'[k], 0); e = q.get(c + 'e', 0) if k == 0 else 0
                r[n] = rz(e) * rx(a)                                     # (rx + : ce qui pend vers le bas part vers l'arrière)
        for cle, (n, axe) in s.LIBRES.items():
            v = q.get(cle, 0)
            if v: r[n] = r.get(n, Rr.identity()) * Rr.from_euler(axe, v, degrees=True)
        if extra: r.update(extra(q, r))
        return r, B
def nettoyer(G, lab, garder=(0,)):
    """ne garder que les triangles des morceaux voulus (des cailloux posés à côté du modèle, par exemple)"""
    ok = np.isin(lab[G.I[:, 0]], garder); G.I = G.I[ok]
def plus_proche(P, chaines):
    """chaines : {nom: [points…]} → pour chaque sommet, (indice de la chaîne la plus proche, indice du morceau dans la chaîne, distance)"""
    noms = list(chaines); D = []; K = []
    for n in noms:
        pts = [np.asarray(p, float) for p in chaines[n]]; d = np.stack([seg_dist(P, pts[i], pts[i + 1]) for i in range(len(pts) - 1)], 1)
        K.append(d.argmin(1)); D.append(d.min(1))
    D = np.stack(D, 1); c = D.argmin(1); return c, np.stack(K, 1)[np.arange(len(P)), c], D.min(1), noms
def au_sol(G, bouts, q, part=1.0, marge=0.0):
    """remonte ou descend le corps pour que le pied le plus bas touche juste le sol (bouts : {dernier os de la patte: le bout du pied})"""
    r, B = G.pose(q); Rw, Pw = G.fk(r, B)
    ys = [(Pw[G.ix[n]] + Rw[G.ix[n]].apply(np.asarray(p, float) - G.J[G.ix[n]]))[1] for n, p in bouts.items()]
    q['by'] = q.get('by', 0) - (min(ys) - marge) * part; return q
