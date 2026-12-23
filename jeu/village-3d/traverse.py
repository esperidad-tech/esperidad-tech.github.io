"""Aucun objet n'en traverse un autre : on compare les vraies formes, deux à deux, et on mesure de combien l'une rentre dans l'autre."""
from mathutils.bvhtree import BVHTree
import collections
from mathutils import Vector
CONTENU = [{'panier de rouleaux', 'rouleaux'}, {'panier a linge', 'linge du panier'}, {'chaise', 'cape'}, {'poteau', 'dessin punaise'}, {'#cheminee', 'tete_ours'}, {'chevalet du soufflet', 'soufflet'}, {'billot', 'eclats'}, {'alambic_grand', 'col de cygne'}, {'echelle', '#sol'}, {'panier', 'fleurs'}, {'panier', 'herbes'}, {'panier a bois', 'petit bois'}, {'panier a laine', 'pelotes'}, {'bol', 'clous'}, {'tonneau', 'chaines'}, {'panier', 'oignons'}, {'pot', 'bouquet'}, {'foyer', 'tisonniers'}]
VEGE = ('houblon', 'linge etendu', 'rosier', 'guirlande', 'lierre', 'jardiniere', 'bac', 'fanions', 'torchon')
AXES = [Vector(q) for q in ((1, .03, .02), (-1, .02, -.03), (.02, 1, .03), (-.03, -1, .02), (.03, .02, 1), (.02, -.03, -1))]
def dedans(b, p):
    n = 0
    for d in AXES: h = b.ray_cast(p, d); n += h[0] is not None and h[1].dot(d) > 0
    return n >= 5
ENCASTRE = ({'tablette', '#pierres du mur'}, {'tablette', '#poteau'}, {'sabots', 'banc'}, {'chaise du Sage', 'cape'}, {'rambarde fleurie', '#reste'}, {'serpentin', 'col de cygne'}, {'#hotte', 'col de cygne'})
TAPIS = ('tapis', 'peau', 'grand_ours', 'drap_tache', '#plinthe', '#peinture', '#boiserie', '#pan de bois')
SCELLE = {'ex-voto', 'niche des anciens', 'banc de pierre', 'pont de pierre', 'statue', 'mousse', 'croix', 'cierge', 'coulures', 'bassin', 'fougere', 'toile', 'barreaux'}      # la pierre prise dans la pierre, la mousse, la cire
def traverse(o, objs, murs=None, seuil=.012, montre=40):
    me = o.data; V = [v.co.copy() for v in me.vertices]; P = [tuple(p.vertices) for p in me.polygons]; T = []; pris = bytearray(len(P))
    def lot(nom, V, f):
        ids = sorted({i for q in f for i in q})
        if not ids: return
        m = {i:j for j, i in enumerate(ids)}; vv = [V[i] for i in ids]; T.append((nom, BVHTree.FromPolygons(vv, [[m[i] for i in q] for q in f]), [min(x[i] for x in vv) for i in range(3)], [max(x[i] for x in vv) for i in range(3)], vv, [[m[i] for i in q] for q in f]))
    for nom, a, v1, b, f1 in objs:
        if nom[0] == '#' and nom not in ('#panneau', '#poteau'): pass
        lot(nom, V, P[b:f1]); pris[b:f1] = b'\1'*(f1-b)
    lot('#reste', V, [P[i] for i in range(len(P)) if not pris[i]])
    if murs: lot('#murs', [v.co.copy() for v in murs.data.vertices], [tuple(p.vertices) for p in murs.data.polygons])
    n = 0; L = []; T.sort(key=lambda t: t[2][0])
    for i, A in enumerate(T):
        for B in T[i+1:]:
            if B[2][0] > A[3][0]: break
            if A[0][0] == '#' and B[0][0] == '#' or '#sol' in (A[0], B[0]) or A[0] == B[0] == 'tapis' or '#peinture' in (A[0], B[0]) or any(A[2][k] > B[3][k] or B[2][k] > A[3][k] for k in (1, 2)): continue
            q = A[1].overlap(B[1])
            if not q: continue
            d, ou = 0, None
            for (X, Y, k) in ((A, B, 0), (B, A, 1)):
                if X[0][0] == '#' and len(X[4]) > 20000: continue
                for j in {j for t in q for j in X[5][t[k]]}:
                    p, nn, _, dist = Y[1].find_nearest(X[4][j])
                    if p and dist > d and dist < .5 and dedans(Y[1], X[4][j]): d, ou = dist, X[4][j]
            # deux choses fines qui se croisent sans qu'aucun sommet ne soit dedans
            if d < seuil and len(q) > 14 and d > .006: d = seuil
            if '#murs' in (A[0], B[0]) and {A[0], B[0]} & SCELLE: continue
            if {A[0], B[0]} in CONTENU or {A[0], B[0]} in ENCASTRE or A[0].startswith(TAPIS) or B[0].startswith(TAPIS): continue
            if d >= (.05 if A[0].startswith(VEGE) or B[0].startswith(VEGE) else seuil): L.append((d, A[0], B[0], ou))
    L.sort(key=lambda t: -t[0]); print('traversées :', len(L), 'sur', len(T), 'objets')
    for d, a, b, p in L[:montre]: print('  X %4.1f cm  %s / %s' % (d*100, a, b), [round(x, 2) for x in p])
    return L
