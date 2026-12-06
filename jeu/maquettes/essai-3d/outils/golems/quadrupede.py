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

# ---------- (6 décembre, après « le bélier se déplace de façon assez moche ») : des pattes qui VISENT ----------
# Avant, chaque patte tournait toute seule (un balancier) : les pieds glissaient sur le sol. Ici, chaque pied a sa place sur le sol : il s'y
# pose, y reste pendant que le corps passe au-dessus, se lève, revient. C'est le corps qui avance, les pattes suivent.
def _dir(v): return np.degrees(np.arctan2(-v[2], -v[1]))   # la direction d'un morceau de patte, vue de côté : 0 = vers le bas, + = vers l'arrière (le sens de rx)
def viser(G, c, bout, q, cible, sens=1, pli=0.0, semelle=None, marge=0.004):
    """Règle les angles de la patte c pour que son bout touche la cible (un point, dans le repère du modèle). Le corps (bx…br de q) doit
    déjà être choisi. sens = +1 : le coude (le jarret) pointe vers l'arrière.
    - patte à trois morceaux (épaule, coude, main) : la MAIN garde l'inclinaison du modèle (sa semelle reste à plat sur le sol), plus « pli »
      (degrés : elle se replie quand la patte est en l'air) ; l'épaule et le coude amènent le poignet où il faut ;
    - patte à deux morceaux : les deux amènent le bout sur la cible.
    semelle : des points du dernier morceau (dans le modèle) ; si l'un d'eux passe sous le sol, la cible est remontée d'autant."""
    noms = G.PATTES[c]; J = G.J; ix = G.ix; cible = np.asarray(cible, float).copy()
    Rb = ry(q.get('bl', 0)) * rz(q.get('br', 0)) * rx(q.get('bt', 0)); B = J[0] + np.array([q.get('bx', 0), q.get('by', 0), q.get('bz', 0)])
    for essai in range(3):
        d = Rb.inv().apply(cible - B) - (J[ix[noms[0]]] - J[0])   # de l'épaule à la cible, dans le repère du corps
        v1 = J[ix[noms[1]]] - J[ix[noms[0]]]
        if len(noms) == 3:
            am = pli - q.get('bt', 0)                             # l'inclinaison de la main dans le repère du corps (0 dans le monde = comme le modèle)
            d = d - rx(am).apply(np.asarray(bout, float) - J[ix[noms[2]]]); v2 = J[ix[noms[2]]] - J[ix[noms[1]]]   # … donc où doit être le poignet
        else: v2 = np.asarray(bout, float) - J[ix[noms[1]]]
        L1 = np.hypot(v1[1], v1[2]); L2 = np.hypot(v2[1], v2[2]); D = float(np.clip(np.hypot(d[1], d[2]), abs(L1 - L2) + 1e-4, L1 + L2 - 1e-4)); phi = _dir(d)
        al = np.degrees(np.arccos(np.clip((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1))); ga = np.degrees(np.arccos(np.clip((L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2), -1, 1)))
        a1 = phi + sens * al; a2 = a1 - sens * (180 - ga)
        q[c + 'a'] = a1 - _dir(v1); q[c + 'b'] = (a2 - _dir(v2)) - q[c + 'a']
        if len(noms) == 3: q[c + 'c'] = am - q[c + 'a'] - q[c + 'b']
        if semelle is None: break
        r, Bq = G.pose(q); Rw, Pw = G.fk(r, Bq); b = ix[noms[-1]]; bas = (Pw[b] + Rw[b].apply(semelle - J[b]))[:, 1].min()
        if bas >= marge - 1e-4: break
        cible[1] += marge - bas
    return q
def semelles(G, n=60):
    """pour chaque patte : des points de son dernier morceau (les plus bas et les plus au bord), pour vérifier qu'il ne passe pas sous le sol"""
    S = {}
    for c, noms in G.PATTES.items():
        V = G.P[G.os == G.ix[noms[-1]]]; o = np.argsort(V[:, 1])[:n]; e = [V[:, 2].argmin(), V[:, 2].argmax(), V[:, 0].argmin(), V[:, 0].argmax()]; S[c] = V[np.unique(np.concatenate([o, e]))]
    return S
def allure(G, u, S, beta, phases, lever, corps, pieds, bouts, sens, plis=None, haut=0.012, semelle=None):
    """Une allure à quatre pattes. S : ce que le corps avance par tour ; beta : la part du tour où un pied est posé ; phases : {patte: quand elle
    se pose} ; lever : la hauteur du pied en l'air ; corps(u) : le corps (un dictionnaire bx…br, la tête, la queue) ; pieds : {patte: z du
    pied au milieu de son appui} ; bouts : {patte: le bout du pied, dans le modèle} ; plis : {patte: le pli du poignet en l'air}."""
    q = corps(u)
    for c in G.PATTES:
        ph = (u - phases[c]) % 1.0; zm = pieds[c]; zt = zm + S * beta / 2; z0 = zm - S * beta / 2; pli = 0.0
        if ph < beta: z = zt - S * ph; y = 0.0
        else:
            k = (ph - beta) / (1 - beta); v = -S * (1 - beta); h00 = 2 * k**3 - 3 * k**2 + 1; h10 = k**3 - 2 * k**2 + k; h01 = -2 * k**3 + 3 * k**2; h11 = k**3 - k**2
            z = h00 * z0 + h10 * v * 0.5 + h01 * zt + h11 * v * 0.6; y = lever * np.sin(np.pi * k ** 0.9) ** 1.15; pli = (plis or {}).get(c, 0.0) * np.sin(np.pi * k)
        viser(G, c, bouts[c], q, (bouts[c][0], y + haut, z), sens.get(c, 1), pli, (semelle or {}).get(c))
    return q
