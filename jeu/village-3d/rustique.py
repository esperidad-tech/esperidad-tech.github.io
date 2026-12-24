"""Le retour au rustique (Romain, nuit du 23 au 24 décembre) : « il y a de la couleur partout, on a perdu le côté rustique ».
Ici on tient la palette : chaux, torchis, terres, pierre apparente, bois brut, laine et lin. Tout ce qui se dessine dans une maison marquée « terre » passe par couleur()."""
import math, colorsys
from mathutils import Matrix, Vector, noise
from shapely.geometry import box
T, R, tau = Matrix.Translation, Matrix.Rotation, math.tau
def ns(x, y=0, z=0): return noise.noise(Vector((x, y, z)))
srgb = lambda c: c*12.92 if c <= .0031308 else 1.055*c**(1/2.4)-.055
liné = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
# ------------------------------------------------------------------ la teinture : chaque matière garde ce qu'elle pouvait avoir comme couleur à l'époque
def _bois(h, s, v):
    peint = not 8 <= h <= 48 and s > .12
    if peint: return 24+(h*7) % 12, .5, max(.24, min(.55, v*.82))
    if s < .2: return 33, .26 if v > .3 else s, v*.86                       # du bois blanchi, ou noirci par la fumée
    return max(23, min(36, h)), min(s, .57), min(v, .72)
def _enduit(h, s, v):
    if not 8 <= h <= 50 and s > .1: return 36, .13, v*.9
    return max(25, min(40, h)), min(s*.8, .36 if h < 26 else .4), min(v, .72 if h < 26 else .86)
def _pierre(h, s, v):
    if h < 26 and s > .36: return max(12, h), min(s, .56), min(v, .52)      # la brique, seulement les fours et les cheminées
    return (max(20, min(46, h)), min(s, .3), v) if 8 <= h <= 60 or s < .1 else (38, .12, v)
def _tissu(h, s, v):
    if s < .14: return 40, max(s, .1), min(v, .9)
    if h < 18 or h >= 338: return 14, min(s*.62, .42), min(v, .5)           # la garance, passée
    if h < 50: return max(24, h), min(s*.66, .38), min(v, .76)
    if h < 75: return 42, min(s*.6, .36), min(v, .78)                         # la gaude
    if h < 170: return 56+(h-75)*.14, min(s*.5, .25), min(v, .52)             # un vert de lichen
    if h < 262: return 208, min(s*.36, .19), min(v, .54)                      # la guède, bien passée
    return 14, min(s*.45, .3), min(v*.85, .56)
def _email(h, s, v):
    if s < .14: return h, s, min(v, .92)
    if h >= 262 and h < 345: return 12, min(s*.5, .36), min(v, .55)
    if 165 <= h < 262: return 208, min(s*.6, .4), min(v, .6)
    if 75 <= h < 165: return h*.6+22, min(s*.62, .42), min(v, .56)
    if h < 16 or h >= 345: return 14, min(s*.72, .56), min(v, .58)           # le rouge des pots : de la terre cuite
    return h, min(s*.8, .62), min(v, .84)
def _mat(h, s, v):
    if s < .14: return h, s, v
    if 165 <= h < 250: return h, min(s*.6, .42), min(v, .7)
    if h >= 290 and h < 350: return h, min(s*.6, .4), min(v, .76)
    return h, min(s*.86, .74), min(v, .9)
def _cire(h, s, v): return (max(24, min(46, h)), min(s, .5), v) if 14 < h < 75 or s < .14 else (12, min(s*.6, .5), min(v, .6)) if h < 14 or h > 335 else (40, .3, min(v, .8))
def _metal(h, s, v): return (h, min(s*.85, .6), v*.95) if 8 <= h <= 55 or s < .12 else (32, .1, v*.8)
def _cuir(h, s, v): return max(16, min(34, h)) if 8 <= h <= 60 else 22, min(s*.85, .5), min(v, .6)
def _papier(h, s, v): return 40, min(max(s, .16), .34), min(v, .88)
def _verre(h, s, v): return h, min(s, .2), v
FAM = {'Bois peint':_bois, 'Enduit':_enduit, 'Pierre peinte':_pierre, 'Tissu peint':_tissu, 'Osier':lambda h, s, v: (max(26, min(42, h)) if 10 < h < 80 else 34, min(s, .52), min(v, .82)), 'Email':_email, 'Mat':_mat, 'Cire':_cire, 'Metal peint':_metal, 'Cuir':_cuir, 'Papier':_papier, 'Verre':_verre}
_C = {}
def couleur(mat, t):
    """la couleur (linéaire) d'un morceau, ramenée à ce qu'un villageois pouvait avoir"""
    f = FAM.get(mat)
    if f is None: return t
    k = (mat, round(t[0], 2), round(t[1], 2), round(t[2], 2)); q = _C.get(k)
    if q is None:
        a = [max(.012, c) for c in k[1:]]; h, s, v = colorsys.rgb_to_hsv(*(min(1, srgb(c)) for c in a)); h2, s2, v2 = f(h*360, s, v); q = _C[k] = tuple(liné(c) for c in colorsys.hsv_to_rgb((h2 % 360)/360, s2, v2))+(1/max(.004, sum(a)),)
    g = min(1.6, max(.5, sum(t[:3])*q[3])); return (min(1, q[0]*g), min(1, q[1]*g), min(1, q[2]*g))
class vif:
    """with vif(I): … — ce qui garde ses vraies couleurs (la mosaïque de la potière, les potions de l'Alchimiste)"""
    def __init__(s, I): s.I = I
    def __enter__(s): s.a = getattr(s.I, 'terre', False); s.I.terre = False
    def __exit__(s, *a): s.I.terre = s.a
# ------------------------------------------------------------------ les murs : la recette de chaque maison
TONS = dict(chaux='#ddd2bd', chauxgrise='#c3baa8', gris='#a39a8b', suie='#8b8073', torchis='#bda37b', paille='#cbb48a', ocre='#bd9157', argile='#b78258', mi='#a87a5c', rouge='#8f5f4a', sang='#7a4c3e')
# v = fond, a = façade, g = gauche, d = droite ; bas = le pied du mur (pierre, planches ou rien) ; bois = les murs à colombages
def r_(v, a, g, d, bas=None, h=.6, bois='', trous=2): return dict(v=v, a=a, g=g, d=d, bas=bas, h=h, bois=bois, trous=trous)
MURS = {
 'boulangerie':(r_('torchis', 'chaux', 'chaux', 'pierre', None, 0, 'va'), r_('paille', 'paille', 'chaux', 'mi', 'planches', .8, 'vagd')),
 'potier':(r_('chaux', 'mi', 'rouge', 'chaux', 'pierre', .8, 'a'),),
 'alchimiste':(dict(r_('gris', 'gris', 'pierre', 'gris', None, 0, '03'), **{'0':'chauxgrise', '1':'gris', '2':'pierre', '3':'chauxgrise', '4':'pierre', '5':'gris', '6':'pierre', '7':'chauxgrise'}),),
 'boucherie':(r_('chaux', 'chaux', 'sang', 'pierre', 'pierre', .85, 'v'),),
 'barde':(r_('ocre', 'torchis', 'ocre', 'torchis', 'planches', .85, 'ad'),),
 'tannerie':(r_('argile', 'torchis', 'torchis', 'pierre', 'pierre', .8, 'ag'),),
 'pisteur':(r_('suie', 'suie', 'suie', 'suie'),),
 'basile':(r_('torchis', 'torchis', 'chaux', 'pierre', 'pierre', .8, 'va'),),
 'bastien':(r_('chauxgrise', 'chauxgrise', 'planches', 'rouge', 'pierre', .8, 'd'),),
 'silas':(r_('pierre', 'chaux', 'pierre', 'chaux'),),
 'voisin':(r_('gris', 'torchis', 'gris', 'torchis', 'planches', .8, 'ad'),),
 'm1':(r_('ocre', 'torchis', 'mi', 'torchis', None, 0, 'vagd'),),
 'm2':(r_('chauxgrise', 'planches', 'pierre', 'chauxgrise', 'planches', .9), r_('planches', 'chauxgrise', 'planches', 'chauxgrise', None, 0)),
 'm3':(r_('argile', 'torchis', 'torchis', 'pierre', 'pierre', .8, 'av'),),
 'm4':(r_('chaux', 'ocre', 'chaux', 'ocre', 'planches', .85, 'ag'), r_('paille', 'chaux', 'paille', 'chaux', None, 0, 'vd')),
 'm5':(r_('planches', 'chauxgrise', 'chauxgrise', 'planches', 'pierre', .8),),
 'm6':(r_('gris', 'chauxgrise', 'argile', 'gris', 'planches', .75, 'vd'), r_('suie', 'gris', 'suie', 'gris', None, 0, 'ag')),
 'odette':(r_('gris', 'chaux', 'mi', 'pierre', 'planches', .85, 'av'),),
 'cirier':(r_('ocre', 'ocre', 'chaux', 'pierre', 'pierre', .8, 'vg'), r_('chaux', 'chaux', 'ocre', 'ocre', 'planches', .8, 'va')),
 'poste':(r_('chaux', 'mi', 'chaux', 'mi', 'planches', .92, 'vg'), r_('chauxgrise', 'chauxgrise', 'ocre', 'torchis', None, 0, 'va')),
 'tim':(r_('torchis', 'torchis', 'chaux', 'pierre', None, 0, 'vag'),),
 'ecole':(r_('chaux', 'chaux', 'ocre', 'argile', 'planches', .92, 'vg'),),
 'ecurie':(r_('planches', 'pierre', 'planches', 'pierre', 'pierre', .8),),
 'moulin':(r_('chaux', 'chaux', 'rouge', 'pierre', 'pierre', .8, 'va'), r_('chaux', 'torchis', 'torchis', 'chaux', None, 0, 'vagd')),
 'ferme':(r_('chaux', 'torchis', 'torchis', 'ocre', 'pierre', .8, 'vg'), r_('torchis', 'chaux', 'chaux', 'mi', None, 0, 'gv'), r_('planches', 'pierre', 'pierre', 'planches', 'pierre', .9)),
 'eglise':(r_('chaux', 'chaux', 'chaux', 'chaux', 'pierre', .8), r_('pierre', 'pierre', 'pierre', 'pierre'), r_('chaux', 'chaux', 'pierre', 'chaux', None, 0)),
}
def recette(S):
    L = MURS.get(S.b.get('id'), (r_('chaux', 'torchis', 'torchis', 'chaux', 'pierre', .8, 'a'),)); n = S.I.__dict__.setdefault('_niveaux', [])
    if S.P.nom not in n: n.append(S.P.nom)
    return L[min(n.index(S.P.nom), len(L)-1)]
def moellons(I, M, x0, x1, z0, z1, trous=(), haut=None, gros=1.0, relief=.024, y=-.016, pal=('#a99a82', '#b9ab92', '#948872', '#a08d72', '#c2b69f', '#8d8373', '#b09a7c'), mousse=0, mat='Pierre peinte', noms='#moellons'):
    """des pierres de toutes les tailles, posées comme elles viennent ; trous = [(x0, x1, z0, z1)] ; haut(x) = jusqu'où monte le mur ; M = repère du mur, -y vers celui qui regarde"""
    from objets import C, mel
    r = I.r; z = z0; n = 0
    def une(xc, zc, w, h):
        nonlocal n
        N = 9 if max(w, h) < .2 else 11; k = r.uniform(3.0, 5.0); ph = r.uniform(0, tau); e = relief*r.uniform(.55, 1.4); o = []
        for i in range(N):
            a = ph+i/N*tau; c, s = math.cos(a), math.sin(a); q = (abs(c)**k+abs(s)**k)**(-1/k)*r.uniform(.9, 1.03); o.append((c*q*w/2, s*q*h/2))
        vs = [M @ Vector((xc+px, y+.012, zc+pz)) for px, pz in o]+[M @ Vector((xc+px*.93, y-e*.72, zc+pz*.92)) for px, pz in o]+[M @ Vector((xc+px*.72, y-e*r.uniform(.92, 1.08), zc+pz*.7)) for px, pz in o]
        c = C[r.choice(pal)]; g = r.uniform(.72, 1.12); c = tuple(min(1, v*g) for v in c); c = mel(c, '#5f6b3f', mousse*max(0, 1-(zc-z0)/.9)*r.uniform(0, 1)) if mousse else c; d = tuple(v*.8 for v in c)
        I.ajoute(vs, [[i, (i+1) % N, N+(i+1) % N, N+i] for i in range(N)]+[[N+i, N+(i+1) % N, 2*N+(i+1) % N, 2*N+i] for i in range(N)]+[list(range(2*N, 3*N))], mat, [d]*N+[c]*(N+1), True); n += 1
    with I.obj(noms):
        while z < z1-.03:
            h = min(r.choice((.1, .13, .16, .19, .22, .27))*gros*r.uniform(.9, 1.12), z1-z); h = z1-z if z1-z-h < .07 else h; x = x0-r.uniform(0, .1)
            while x < x1-.03:
                w = r.choice((.13, .18, .24, .3, .38, .5))*gros*r.uniform(.85, 1.15); a, b = max(x, x0), min(x+w, x1); b = x1 if x1-b < .07 else b; x = max(b, x+.04)
                if b-a < .05: continue
                for (za, zb) in ([(z, z+h*(q := r.uniform(.4, .6))), (z+h*q, z+h)] if h > .17*gros and b-a < .3*gros and r.random() < .45 else [(z, z+h)]):
                    P_ = [(a, b)]
                    for t in trous:
                        if za < t[3]-.01 and zb > t[2]+.01: P_ = [q for p0, p1 in P_ for q in ((p0, min(p1, t[0])), (max(p0, t[1]), p1)) if q[1]-q[0] > .045]
                    for p0, p1 in P_:
                        zc = (za+zb)/2+r.uniform(-.008, .008)
                        if haut and haut((p0+p1)/2) < zc: continue
                        une((p0+p1)/2, zc, p1-p0-.014, zb-za-.012)
            z += h
    return n
def brins(I, L, z0, z1, trous, n):
    """la paille prise dans la terre du torchis"""
    r = I.r; vs, fs, tn = [], [], []; from objets import C
    for _ in range(int(n)):
        x, z = r.uniform(-L/2+.05, L/2-.05), r.uniform(z0+.05, z1-.1)
        if any(t[0]-.06 < x < t[1]+.06 and t[2]-.06 < z < t[3]+.06 for t in trous): continue
        a = r.uniform(0, math.pi); l = r.uniform(.025, .06); e = r.uniform(.0014, .0028); c, s = math.cos(a), math.sin(a); y = -.034-r.uniform(0, .006); k = len(vs); vs += [Vector((x+p*c*l-q*s*e, y, z+p*s*l+q*c*e)) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fs.append([k, k+1, k+2, k+3]); g = r.uniform(.8, 1.15); tn.append(tuple(min(1, v*g) for v in C[r.choice(('#dcc48c', '#c9a867', '#a98548'))]))
    if fs: I.ajoute(vs, fs, 'Mat', tn)
def planches_mur(I, L, z0, z1, trous, c='#7f6548', noms='#planches du mur'):
    """un mur de planches brutes, debout, de toutes les largeurs"""
    from objets import nu, B
    r = I.r; x = -L/2
    with I.obj(noms):
        while x < L/2-.01:
            w = min(r.uniform(.13, .3), L/2-x); w = L/2-x if L/2-x-w < .08 else w; k = nu(I, c, .72, 1.12); xc = x+w/2; S_ = [(z0, z1)]
            for t in trous:
                if t[0]-.02 < x+w and t[1]+.02 > x:
                    if x+.03 < t[0] and x+w > t[0]+.03 or x < t[1]-.03 and x+w > t[1]+.03: pass
                    S_ = [q for a, b in S_ for q in ((a, min(b, t[2])), (max(a, t[3]), b)) if q[1]-q[0] > .06]
            for a, b in S_: I.bloc((xc, -.03-r.uniform(0, .008), (a+b)/2), (w-.006, .026, b-a), B, .006, (0, r.uniform(-.004, .004), 0), ton=k, main=.6)
            x += w
def murs(S, cadres=True):
    """les murs d'une maison, d'après sa recette"""
    import salles, objets as O; from objets import C, nu, mel, B, P
    q = recette(S); I, H = S.I, S.H; r = I.r
    for m in S.P.murs:
        n = m['nom']; quoi = q.get(n, q['v']); L = m['L']; T_ = sorted(m['trous']); xs = sorted({-L/2, L/2} | {max(-L/2, t[0]) for t in T_} | {min(L/2, t[1]) for t in T_}); joint = {'pierre':'#9b8c73', 'planches':'#3b2d22'}.get(quoi) or TONS[quoi]
        with I.dans(m['M'] @ T((0, 0, S.P.z))):
            with I.obj('#enduit'):
                for p, q_ in zip(xs, xs[1:]):
                    if q_-p < .01: continue
                    z = 0
                    for a, b_ in sorted((t[2], t[3]) for t in T_ if t[0] < (p+q_)/2 < t[1])+[(H, H)]:
                        if a-z > .01: salles.enduit(I, p, q_, z, a, joint, H, n)
                        z = max(z, b_)
            M = Matrix.Identity(4); W = [(t[0]-.02, t[1]+.02, t[2], t[3]) for t in T_]; bas = 0
            if quoi == 'pierre': moellons(I, M, -L/2, L/2, 0, H, W, None, r.uniform(1.0, 1.25))
            elif quoi == 'planches': planches_mur(I, L, .0, H, W)
            else:
                if q['bas'] == 'pierre': f = r.uniform(0, 9); bas = q['h']; moellons(I, M, -L/2, L/2, 0, bas+.25, W, lambda x: bas+.16*ns(x*.9+f)+.07*ns(x*3+f), 1.05)
                if q['bas'] == 'planches': bas = q['h']; planches_mur(I, L, 0, bas, W, '#7a5a3d', '#lambris'); [I.bloc(((a+b)/2, -.05, bas), (b-a-.004, .05, .06), B, .016, ton=nu(I, '#6b4c32')) for a, b in _bouts(L, [t for t in T_ if t[2] < bas < t[3]])]
                if quoi in ('torchis', 'paille'): 
                    with I.obj('#paille'): brins(I, L, bas, H, T_, L*(H-bas)*26)
                if n in q['bois']:
                    X = [-L/2+.09]; k = max(2, round(L/1.75)); X += [-L/2+L*(i+r.uniform(-.16, .16))/k for i in range(1, k)]+[L/2-.09]; X = [x for x in X if not any(t[0]-.36 < x < t[1]+.36 for t in T_)]
                    with I.obj('#pan de bois'):
                        [O.poutre_tordue(I, (x, -.012, max(0, bas-.03)), (x+r.uniform(-.06, .06), -.012, H-.02), r.uniform(.13, .19), .07, '#5d4430', .9) for x in X]
                        for i, (a, b) in enumerate(zip(X, X[1:])):
                            if .7 < b-a < 2.4 and not any(t[0]-.3 < b and t[1]+.3 > a for t in T_) and r.random() < .75: s = r.choice((-1, 1)); O.poutre_tordue(I, ((a if s > 0 else b), -.008, bas+.05), ((b if s > 0 else a), -.008, H-.28), r.uniform(.1, .14), .06, '#5d4430', .9, 7, False)
                for _ in range(q['trous'] if quoi.startswith('chaux') or quoi in ('gris', 'ocre', 'mi', 'rouge') else 0):       # l'enduit est tombé : on voit les pierres
                    if L < 2: continue
                    x, z = r.uniform(-L/2+.5, L/2-.5), r.uniform(bas+.4, H-.6)
                    if any(t[0]-.7 < x < t[1]+.7 for t in T_): continue
                    a, b = r.uniform(.28, .5), r.uniform(.16, .3); f = r.uniform(0, 9); moellons(I, M, x-a, x+a, z-b, z+b, (), lambda X_, x=x, z=z, a=a, b=b, f=f: z+b*math.sqrt(max(0, 1-((X_-x)/a)**2))*(1+.3*ns(X_*4+f))-.04, .8, .012, -.022)
            for t in T_:                                                                                                    # autour des fenêtres : du bois ou de la pierre, jamais pareil
                if t[2] < .4 or not cadres: continue
                e = r.random()
                if e < .55 and quoi != 'pierre':
                    c = nu(I, '#654a33', .85, 1.1)
                    with I.obj('#encadrement'): [O.poutre_tordue(I, ((t[0]-.07 if s < 0 else t[1]+.07), -.03, t[2]-.05), ((t[0]-.07 if s < 0 else t[1]+.07), -.03, t[3]+.08), .15, .09, '#654a33', .7, 5, False) for s in (-1, 1)]; O.poutre_tordue(I, (t[0]-.3, -.035, t[3]+.1), (t[1]+.3, -.035, t[3]+.1+r.uniform(-.02, .02)), .19, .11, '#5d4430', .8)
                else:
                    with I.obj('#pierres du mur'):
                        for s_ in (-1, 1):
                            z = t[2]-.02
                            while z < t[3]+.1: h = r.uniform(.13, .3); w = r.uniform(.14, .3); a = t[0] if s_ < 0 else t[1]; I.bloc((a+s_*(w/2+.035), -.035, z+h/2), (w, .07, h-.014), P, .024, (0, r.uniform(-.03, .03), 0), ton=nu(I, r.choice(('#b3a48b', '#a08f78', '#c0b197')), .8, 1.08)); z += h
                        O.poutre_tordue(I, (t[0]-.28, -.04, t[3]+.17), (t[1]+.28, -.04, t[3]+.17), .2, .11, '#5d4430', .8) if e < .8 else [I.bloc(((t[0]+t[1])/2+(i-2)*(t[1]-t[0]+.3)/5, -.035, t[3]+.19+.03*math.cos((i-2)*.8)), ((t[1]-t[0]+.3)/5-.012, .08, r.uniform(.17, .23)), P, .024, (0, (i-2)*.07, 0), ton=nu(I, '#b3a48b', .8, 1.08)) for i in range(5)]
                with I.obj('#appui'): I.bloc(((t[0]+t[1])/2, -.1, t[2]-.09), (t[1]-t[0]+.36, .2, .07), B, .02, (0, r.uniform(-.012, .012), 0), ton=nu(I, '#6b4c32'))
def _bouts(L, T_):
    V, a = [], -L/2
    for t in sorted(T_): V += [(a, t[0])] if t[0]-a > .06 else []; a = max(a, t[1])
    return V+([(a, L/2)] if L/2-a > .06 else [])
# ------------------------------------------------------------------ ce qu'on accroche au mur : rien de peint, rien d'encadré, tout sort des mains du village
def linge_plie(I, l=.3, p=.24, n=5):
    from objets import nu, TI
    for i in range(n):
        c = I.r.choice(('#d8c9a8', '#cdbb95', '#b9a47e', '#e2d6bb', '#94765a', '#9c5a44')); z = .022+.044*i; I.bloc((I.us(.008), I.us(.008), z), (l*I.r.uniform(.9, 1), p*I.r.uniform(.9, 1), .04), TI, .018, (0, 0, I.us(.05)), ton=nu(I, c))
def ecuelles(I, r=.1, h=.16, k=0):
    """de la vaisselle de bois : des écuelles, une pile de tranchoirs, un gobelet, un pot à cuillères"""
    from objets import nu, B; import objets as O
    c = I.r.choice(('#8a6a48', '#9c7a52', '#6f5238', '#a98a62'))
    if k == 0: [I.tour([(r*.45, .001), (r*.8, r*.22), (r*.98, r*.5), (r*.92, r*.52), (r*.6, r*.2), (.002, r*.12)], 16, B, (I.us(.004), I.us(.004), i*r*.27), ton=nu(I, c), irr=.03) for i in range(max(1, min(4, int((h-r*.4)/(r*.27)))))]
    elif k == 1: [I.tour([(r*.8, .001), (r*.98, .012), (r*.9, .016), (.002, .009)], 16, B, (I.us(.005), I.us(.005), i*.015), ton=nu(I, c), irr=.03) for i in range(max(2, min(7, int(h/.017))))]
    elif k == 2: q = min(h, r*1.5); I.tour([(r*.52, .001), (r*.6, q*.5), (r*.56, q), (r*.48, q), (r*.45, q*.2), (.002, q*.15)], 14, B, ton=nu(I, c), irr=.03); [I.tour([(r*(.545+.02*j), q*(.2+.5*j)), (r*(.6+.0*j), q*(.2+.5*j)+.006), (r*(.545+.02*j), q*(.2+.5*j)+.012)], 14, B, ton=nu(I, '#4d3826')) for j in (0, 1)]
    else: q = min(h*.6, r*1.2); I.tour([(r*.6, .001), (r*.68, q), (r*.56, q), (.002, q*.3)], 14, B, ton=nu(I, c), irr=.04); [I.tube([(0, 0, q*.4), (math.cos(a)*r*.4, math.sin(a)*r*.4, min(h, q*1.6))], .006, B, nu(I, '#a98a62'), 5) or I.boule((math.cos(a)*r*.43, math.sin(a)*r*.43, min(h, q*1.6)), (.017, .012, .022), B, 1, ton=nu(I, '#a98a62')) for a in (.4, 2.1, 3.9, 5.2)]
RELIEFS = ('oiseau', 'soleil', 'epi', 'poisson', 'feuille', 'cerf', 'arbre')
def sculpture(I, l=.36, h=.28, quoi=None, c=None):
    """une planche taillée au couteau : le dessin est en relief dans le bois"""
    import deco as D; from objets import nu, B
    q = quoi or I.r.choice(RELIEFS); c = c or I.r.choice(('#7d5c3e', '#8f6d49', '#6a4d35', '#9b7b55')); I.bloc((0, -.012, 0), (l, .024, h), B, .012, (0, I.us(.02), 0), ton=nu(I, c)); s = min(l, h); f = '#4b3524'
    d = {'oiseau':lambda: D.oiseau(s*.24, f, f), 'soleil':lambda: D.soleil(s*.34, f, f, 11)[:11]+D.rond(0, 0, s*.17, f, 14), 'epi':lambda: D.tr(D.epi(s*.72, f), 0, -s*.36), 'poisson':lambda: D.petale(-s*.34, 0, s*.62, s*.26, 0, f)+[([(-s*.28, 0), (-s*.44, s*.12), (-s*.44, -s*.12)], f)], 'feuille':lambda: D.tr(D.brin(s*.7, f), 0, -s*.34), 'cerf':lambda: D.petale(-s*.22, -s*.02, s*.46, s*.2, 0, f)+D.petale(s*.12, 0, s*.26, s*.09, 1.0, f)+D.petale(s*.22, s*.2, s*.16, s*.08, -.2, f)+sum((D.trait([(x, -s*.05), (x-.01*s, -s*.36)], s*.035, f, 1) for x in (-s*.16, -s*.08, s*.1, s*.17)), [])+D.trait([(s*.26, s*.24), (s*.2, s*.42)], s*.028, f, 1)+D.trait([(s*.23, s*.33), (s*.32, s*.42)], s*.024, f, 1), 'arbre':lambda: D.trait([(0, -s*.4), (0, s*.1)], s*.06, f, 1)+sum((D.petale(0, -s*.1+k*s*.08, s*.34, s*.13, a, f) for k, a in enumerate((.5, 2.64, .8, 2.3, 1.2, 1.9))), [])}[q]()
    import visages as V_; V_.pose_dessin(I, d, -.0255); [I.boule((x*(l/2-.025), -.026, z*(h/2-.025)), .007, 'Metal peint', 1, ton=nu(I, '#4d4742')) for x in (-1, 1) for z in (-1, 1)]
CHOSES = ('sculpture', 'faucille', 'couronne', 'van', 'sabots', 'cuilleres', 'fer', 'poupee', 'peau', 'sculpture', 'bois de cerf', 'laine', 'bouquet', 'entailles')
def accroche_u(I, l=.36, h=.28, k=None):
    """remplace les tableaux : ce qu'un clou retient chez les gens du village ; tient dans l x h, centré"""
    import objets as O; from objets import nu, B, ME, TI, OS, MA, CU, C
    from math import cos, sin, pi
    s = min(l, h); r = I.r; k = k or O.unique(I, 'accroche', k=CHOSES, n=(0, 1, 2, 3))['k']
    if k == 'faucille': n = 12; q = s*.42; P_ = [(cos(-.6+i/n*3.6)*q, -.03, sin(-.6+i/n*3.6)*q+s*.06) for i in range(n+1)]; I.tube(P_, [.006+.012*sin(i/n*pi) for i in range(n+1)], ME, nu(I, '#7d7a74'), 6, 0); I.tube([P_[0], (P_[0][0]+.0, -.03, P_[0][2]-s*.34)], .013, B, nu(I, '#8a6a48'), 7)
    elif k == 'couronne': [I.tube([(cos(a+j*.13)*s*(.36+.02*sin(a*5+j*2)), -.03-.012*cos(a*5+j*2), sin(a+j*.13)*s*(.36+.02*sin(a*5+j*2))) for a in [i/22*tau for i in range(22)]], .011, OS, nu(I, '#c4a263'), 5, 0, True) for j in range(3)]; [I.nappe(lambda a, b, t=t: (cos(t)*s*.36+cos(t+b*1.1+.4)*s*.16*b-sin(t)*(a-.5)*.02, -.045-.01*b, sin(t)*s*.36+sin(t+b*1.1+.4)*s*.16*b+cos(t)*(a-.5)*.02), 2, 4, MA, nu(I, '#cfae6a')) for t in [i/16*tau+I.us(.1) for i in range(16)]]
    elif k == 'van':
        with I.dans(T((0, -.012, 0)) @ R(pi/2, 4, 'X')): I.tour([(s*.44, .004), (s*.47, .03), (s*.49, .045), (s*.46, .046), (s*.42, .02), (.002, .012)], 26, OS, ton=nu(I, r.choice(('#b08d56', '#9a7846', '#c4a263'))), irr=.02)
    elif k == 'sabots': [I.boule((q*s*.17, -.055, -s*.06), (s*.13, .05, s*.3), B, 3, .03, ton=nu(I, '#a07f55')) or I.boule((q*s*.17, -.085, s*.1), (s*.08, .035, s*.1), MA, 2, ton=nu(I, '#3f2e20')) or I.tube([(q*s*.17, -.05, s*.2), (0, -.03, s*.42)], .005, TI, nu(I, '#b9a47e'), 5) for q in (-1, 1)]
    elif k == 'cuilleres':
        I.bloc((0, -.02, h*.3), (l*.94, .036, .07), B, .014, ton=nu(I, '#6f5238')); n = max(3, int(l/.075)); [I.tube([(x, -.046, h*.36), (x+I.us(.004), -.05, h*.36-(e := r.uniform(.5, .68)*h))], .0065, B, nu(I, '#a98a62'), 6) or I.boule((x, -.05, h*.36-e-.02), (.02, .011, .03), B, 2, ton=nu(I, '#a98a62')) for x in [(-.5+(i+.5)/n)*l*.88 for i in range(n)]]
    elif k == 'fer': q = s*.32; I.tube([(cos(a)*q, -.02, sin(a)*q*1.1) for a in [-.95+i/12*(pi+1.9) for i in range(13)]], .015, ME, nu(I, '#6b6661'), 7, 0)
    elif k == 'poupee':       # une poupée de paille tressée
        c = '#c9a867'; [I.tube([(0, -.03, s*.2), (x, -.035, -s*.12), (x*1.7, -.03, -s*.42)], [.007, .009, .004], OS, nu(I, c), 5, 1) for x in [(i-4)*.014*s/.28 for i in range(9)]]; I.tube([(-s*.24, -.03, s*.02), (0, -.04, s*.12), (s*.24, -.03, s*.02)], .013, OS, nu(I, c), 6, 2); I.boule((0, -.035, s*.27), (s*.09, .03, s*.1), OS, 2, ton=nu(I, c)); [I.tube([(cos(a)*.02, -.035+sin(a)*.018, z) for a in [i/8*tau for i in range(8)]], .004, TI, nu(I, '#8a4a38'), 4, 0, True) for z in (s*.18, -s*.02)]
    elif k == 'peau':
        import deco as D
        with I.dans(T((0, -.02, 0)) @ R(pi/2, 4, 'X') @ R(I.us(.2), 4, 'Z')): D.peau(I, h*.86, l*.62, r.choice(('#8a6a4a', '#6f5440', '#a8906c', '#7a5c44')))
    elif k == 'bois de cerf':
        I.bloc((0, -.015, -h*.2), (l*.24, .03, h*.42), B, .02, ton=nu(I, '#6a4d35')); c = nu(I, '#c2ad88')
        for q in (-1, 1): I.tube([(q*.015, -.03, -h*.12), (q*l*.17, -.06, h*.04), (q*l*.24, -.05, h*.26), (q*l*.17, -.04, h*.46)], [.012, .011, .009, .004], B, c, 7, 2); [I.tube([a, b], [.008, .003], B, c, 6) for a, b in (((q*l*.12, -.05, -h*.02), (q*l*.12, -.1, h*.14)), ((q*l*.22, -.055, h*.14), (q*l*.36, -.06, h*.26)), ((q*l*.235, -.05, h*.28), (q*l*.34, -.045, h*.42)))]
    elif k == 'laine': n = max(2, int(l/.1)); I.rond((-l*.46, -.04, h*.42), (l*.46, -.04, h*.42), .01, .01, 7, B, ton=nu(I, '#8a6a48')); [[I.tube([((-.5+(i+.5)/n)*l*.84+cos(a)*.026, -.04+.012*j, h*.42-h*.4*(1-sin(a))+I.us(.004)) for a in [t/14*tau+pi/2 for t in range(14)]], .008, TI, nu(I, c), 5, 0, True) for j in (-1, 0, 1)] for i, c in [(i, r.choice(('#d2c4a2', '#a58e6c', '#7a6350', '#94543f'))) for i in range(n)]]
    elif k == 'bouquet':
        with I.dans(T((0, -.05, h*.46))): O.bouquet_pendu(I, r.choice(('sauge', 'feuille', 'lavande')) if False else 'lavande', h*.9)
    elif k == 'entailles':    # la planchette où l'on compte les jours
        I.bloc((0, -.014, 0), (l*.34, .026, h*.94), B, .012, ton=nu(I, '#9b7b55')); n = max(4, int(h/.032)); [I.bloc((I.us(.004), -.028, -h*.38+i*h*.74/n), (l*(.24 if i % 5 else .3), .004, .006), MA, .001, (0, I.us(.09), 0), ton=C['#3f2d1f']) for i in range(n)]
    else: sculpture(I, l, h)
def rideau_r(I, l=.9, h=1.1, cols=None):
    """un rideau de lin ou de laine brute, sur une branche ; parfois un seul pan, parfois des volets de bois au-dedans"""
    import objets as O; from objets import nu, B, TI, C
    q = O.unique(I, 'rideau rustique', c=('#d3c4a0', '#c2ad83', '#dccfb2', '#a88f6c', '#94765a', '#b9a88a'), t=('droit', 'noue', 'un pan', 'court'), b=('#7a5c40', '#5d4430', '#8f6d49'), o=(0, 1, 2)); c = q['c']; I.tube([(-l/2-.12, 0, I.us(.01)), (-l*.15, -.006, .012), (l*.2, 0, -.006), (l/2+.12, -.004, I.us(.01))], [.013, .011, .012, .009], B, nu(I, q['b']), 7, 2); H = h*(.62 if q['t'] == 'court' else r_h(I))
    for s in ((-1, 1) if q['t'] != 'un pan' else (I.r.choice((-1, 1)),)):
        w = .3 if q['t'] != 'un pan' else l*.5; ph = I.us(5); no = q['t'] == 'noue'; W = (lambda b: w*(1-.62*math.exp(-((b-.62)/.2)**2))) if no else (lambda b: w*(1+.04*b)); bas = lambda a: 1+.03*math.sin(a*9+ph)
        I.nappe(lambda a, b: (s*(l/2+.06-a*W(b)-(.0 if not no else 0)), -.008-.017*math.sin(a*tau*2.7+ph+.6*b)*(.6+.5*b), -.005-b*H*bas(a)), 22, 20, TI, lambda a, b: nu(I, c, .8, .86) if q['o'] == 1 and .9 < b < .94 or q['o'] == 2 and int(a*22) % 7 == 3 else nu(I, c, .96, 1.04), tu=.3, tv=H)
        [I.tube([(s*(l/2+.06-w*t)+math.cos(a)*.0, -.02+math.sin(a)*.017, math.cos(a)*.017) for a in [i/8*tau for i in range(8)]], .0028, TI, nu(I, '#8f7a58'), 4, 0, True) for t in (.05, .28, .5, .72, .95)]
        if no: I.tube([(s*(l/2+.06), .01, -H*.62), (s*(l/2+.06-w*.19), -.04, -H*.62), (s*(l/2+.06-w*.4), 0, -H*.61)], .009, TI, nu(I, '#8f7a58'), 6, 2)
def r_h(I): return I.r.uniform(.84, .97)
def siege_u(I, c=None):
    """le grand siège à haut dossier, taillé dans la planche, avec sa peau de mouton"""
    import objets as O; from objets import nu, B, TI
    q = O.unique(I, 'grand siege', b=('#7a5a3d', '#5d4430', '#8f6d49'), dos=('planches', 'barreaux', 'arrondi'), h=(1.12, 1.24, 1.34), peau=('#cfc2a6', '#8a6f54', '#b6a487', '#5f4a3a')); b = q['b']; k = lambda a=.84, z=1.1: nu(I, b, a, z); X, H = .33, q['h']
    for s in (-1, 1): O.poutre_tordue(I, (s*X, -.3, .001), (s*X, -.31, .66), .06, .06, b, .5, 5, False); O.poutre_tordue(I, (s*X, .3, .001), (s*(X-.01), .35, H), .065, .06, b, .6, 6, False); O.poutre_tordue(I, (s*X, -.37, .67), (s*X, .33, .7), .09, .045, b, .5, 5, False); I.bloc((s*X, 0, .38), (.035, .56, .07), B, .012, ton=k()); I.bloc((s*X, 0, .16), (.03, .56, .045), B, .012, ton=k())
    [I.bloc(((i-1)*.215, 0, .43+I.us(.004)), (.21, .66, .045), B, .014, ton=k()) for i in range(3)]; I.bloc((0, -.3, .36), (.6, .035, .07), B, .012, ton=k())
    if q['dos'] == 'barreaux': [I.rond((x, .315, .45), (x*.97, .345, H-.08), .015, .015, 8, B, ton=k()) for x in (-.21, -.105, 0, .105, .21)]; O.poutre_tordue(I, (-X-.02, .35, H-.03), (X+.02, .35, H-.03), .1, .05, b, .7, 5, False)
    else: n = 4; [I.bloc((-.3+.6*(i+.5)/n, .33, .45+(H-.45+(.12*math.sin((i+.5)/n*math.pi) if q['dos'] == 'arrondi' else I.us(.03)))/2), (.6/n-.005, .03, H-.45+(.12*math.sin((i+.5)/n*math.pi) if q['dos'] == 'arrondi' else 0)), B, .012, (-.05, 0, 0), ton=k()) for i in range(n)]
    f = I.us(9); c = q['peau']                      # la peau : elle tombe du dossier jusque devant
    def g(a, v): x = (a-.5)*(.5+.07*math.sin(v*9+f)); t = v*1.55; y, z = (.3-.02*t, H-.12-t) if t < H-.6 else (.28-(t-(H-.6))*.98, .475) if t-(H-.6) < .62 else (-.335, .475-(t-(H-.6)-.62)); return (x, y-.02, z+.02*abs(ns(x*14+f, v*16)))
    I.nappe(g, 16, 34, TI, lambda a, v: nu(I, c, .88, 1.08))
def assiette_r(I, r=.13):
    """au mur : un tranchoir de bois, un van d'osier, une assiette de grès"""
    import objets as O; from objets import nu, B, EM, OS
    q = O.unique(I, 'assiette rustique', k=(0, 1, 2), c=('#8f6d49', '#6a4d35', '#a98a62', '#7d5c3e'), g=(0, 1, 2, 3)); m, c = ((B, q['c']), (OS, '#b08d56'), (EM, ('#b9a88a', '#7a4f34', '#8f8a76', '#c9b48c')[q['g']]))[q['k']]
    with I.dans(T((0, -.004, 0)) @ R(math.pi/2, 4, 'X')): I.tour([(r*.6, .002), (r*.95, .022), (r, .028), (r*.94, .031), (r*.62, .014), (.002, .013)], 22, m, ton=nu(I, c), irr=.02)
    if q['k'] != 1: [I.tube([(math.cos(a)*r*t, -.019-(.012 if t > .7 else 0), math.sin(a)*r*t) for a in [i/20*tau for i in range(20)]], .0025, m, nu(I, c, .55, .65), 4, 0, True) for t in (.45, .8)]
def ardoise_charbon(I, k=0, l=.24, h=.18):
    """un dessin d'enfant : au charbon, sur un bout de planche"""
    import deco as D, visages as V_; from objets import nu, B
    f = '#2f2823'; I.bloc((0, -.008, 0), (l, .016, h), B, .008, (0, I.us(.12), 0), ton=nu(I, '#a98a62')); d = {0:D.trait([(-.05, -.05), (-.05, .01), (0, .05), (.05, .01), (.05, -.05), (-.05, -.05)], .007, f, 1), 1:D.trait([(0, .02), (0, -.04)], .007, f, 1)+D.trait([(-.03, 0), (.03, 0)], .006, f, 1)+D.trait([(0, -.04), (-.02, -.07)], .006, f, 1)+D.trait([(0, -.04), (.02, -.07)], .006, f, 1)+D.rond(0, .04, .02, f, 10), 2:D.petale(-.06, -.01, .11, .05, 0, f)+D.rond(.05, .02, .02, f, 9)+sum((D.trait([(x, -.02), (x, -.06)], .006, f, 1) for x in (-.04, -.02, .02, .035)), []), 3:D.soleil(.045, f, f, 9)[:9]}[k % 4]; V_.pose_dessin(I, d, -.0175)
