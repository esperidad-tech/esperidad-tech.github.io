"""Le pied des murs et des poteaux : une bande de terre relevée, de grosses pierres, des plantes et ce que chacun laisse devant chez lui."""
import math, random
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep
from formes import Forme
from catalogue import SOL, MUR
T, R = Matrix.Translation, Matrix.Rotation
GENS = dict(mairie=('grande plante', 'grande plante', 'tonnelet'), cirier=('caisse', 'seau', 'tonnelet', 'corbeille'), boulangerie=('sac', 'sac', 'corbeille', 'buches', 'sac ouvert'), taverne=('tonnelet', 'tonnelet', 'caisse', 'buches', 'cruche'), boucherie=('tonnelet', 'seau', 'caisse', 'buches'), poste=('caisse', 'caisse', 'sac', 'corbeille'), ecurie=('seau', 'sac', 'sac ouvert', 'paille', 'caisse'), forge=('charbon', 'charbon', 'seau', 'lingots', 'caisse', 'tonnelet'), couture=('corbeille', 'corbeille', 'grande plante', 'caisse'), potier=('cruche', 'cruche', 'cruche', 'pot casse', 'pot casse', 'sac'), herboristerie=('grande plante', 'grande plante', 'grande plante', 'arrosoir', 'corbeille'), ecole=('jouet au sol', 'corbeille', 'grande plante', 'caisse'), odette=('chat', 'chat', 'grande plante', 'gamelle', 'seau'), tim=('seau', 'gamelle', 'charbon', 'buches', 'caisse'), basile=('citrouille', 'citrouille', 'arrosoir', 'grande plante', 'sac ouvert'), bastien=('caisse', 'tonnelet', 'buches', 'seau'), barde=('cruche', 'tonnelet', 'buches', 'pot casse'), voisin=('grande plante', 'seau', 'cruche'), silas=('seau', 'buches', 'tonnelet'), eglise=('grande plante', 'grande plante', 'cruche'), sage=('grande plante', 'pile de livres', 'cruche', 'buches'), alchimiste=('cruche', 'pot casse', 'caisse', 'charbon', 'tonnelet'), moulin=('sac', 'sac', 'sac ouvert', 'tonnelet', 'chat'), tannerie=('seau', 'sac', 'tonnelet', 'caisse'), ferme=('seau', 'sac', 'citrouille', 'paille', 'corbeille', 'chat'), grange=('paille', 'paille', 'sac', 'citrouille', 'caisse'), m1=('seau', 'seau', 'corbeille', 'cruche'), m2=('jouet au sol', 'seau', 'buches', 'caisse'), m3=('grande plante', 'grande plante', 'seau', 'chat'), m4=('corbeille', 'corbeille', 'tonnelet', 'tonnelet'), m5=('grande plante', 'grande plante', 'caisse', 'arrosoir'), m6=('corbeille', 'seau', 'seau', 'tonnelet'))
def fleurs(F, m='Volet rouge'):
    """une touffe de fleurs des champs au pied du mur"""
    import objets as O; r = F.r; k = {'Volet rouge':'#a5604a', 'Lavande':'#9282a0', 'Ble':'#c9a95c', 'Tissu':'#d6cdb8', 'Automne':'#b98a5a'}[m]; F.peint = F.terre = True
    for i in range(26): a = r.uniform(0, math.tau); O.feuille(F, (math.cos(a)*r.uniform(0, .08), math.sin(a)*r.uniform(0, .08), -.02), (math.cos(a), math.sin(a), r.uniform(.6, 1.8)), r.uniform(.12, .22), r.uniform(.03, .055), O.nu(F, '#6f7f4a', .75, 1.2))
    for i in range(8): a = i*1.05+F.j(.3); q = r.uniform(.04, .15); z = r.uniform(.2, .34); F.tube([(math.cos(a)*q*.5, math.sin(a)*q*.5, 0), (math.cos(a)*q, math.sin(a)*q, z)], .004, 'Mat', O.nu(F, '#6f7f4a'), 4); O.fleur(F, (math.cos(a)*q, math.sin(a)*q, z), .03, O.nu(F, k), 6)
def fougere(F):
    for i in range(7): a = i/7*math.tau+F.j(.2); L = F.r.uniform(.28, .4); p = [(math.cos(a)*L*q, math.sin(a)*L*q, .02+.3*math.sin(q*2.2)) for q in (.05, .4, .75, 1)]; w = (.03, .075, .06, .004); vs = [(x-math.sin(a)*k*s, y+math.cos(a)*k*s, z) for (x, y, z), k in zip(p, w) for s in (-1, 1)]; F.ajoute(vs+[(x, y, z-.012) for x, y, z in vs], [[2*j, 2*j+1, 2*j+3, 2*j+2] for j in range(3)]+[[8+2*j+2, 8+2*j+3, 8+2*j+1, 8+2*j] for j in range(3)]+[[2*j, 2*j+2, 10+2*j, 8+2*j] for j in range(3)]+[[2*j+3, 2*j+1, 9+2*j, 11+2*j] for j in range(3)]+[[0, 8, 9, 1], [6, 7, 15, 14]], 'Feuillage', F.ton(.8, 1.15))
def champi(F): [(F.tour([(.018*k, -.02), (.014*k, .07*k)], 6, 'Tissu', (x, y, 0), ton=1.1), F.boule((x, y, .075*k), (.05*k, .05*k, .032*k), 'Automne', 1, ton=F.ton(.8, 1.05))) for x, y, k in ((0, 0, 1.3), (.09, .03, .9), (-.05, .08, .8), (.03, -.08, .65))]
def mousse(F): [F.boule((F.j(.14), F.j(.1), .01), (F.r.uniform(.07, .13), F.r.uniform(.06, .1), .04), 'Feuillage', 1, .15, ton=F.ton(.7, .95)) for _ in range(4)]
def pierre(F): F.bloc((0, 0, -.04), (F.r.uniform(.34, .6), F.r.uniform(.24, .3), F.r.uniform(.46, .6)), 'Pierre', .075, (F.j(.12), F.j(.08), 0), haut=(.88, .84), ton=F.ton(.78, 1.12))
def cailloux(F): [F.boule((F.j(.2), F.j(.13), .02), (F.r.uniform(.05, .1), F.r.uniform(.05, .09), F.r.uniform(.04, .07)), 'Pierre', 1, .15, ton=F.ton(.8, 1.15), lisse=False) for _ in range(5)]
def collier(F, terre='Terre battue'):       # au pied d'un poteau : la terre tassée, un cercle de pierres, trois brins d'herbe
    n = 12; rs = ((.02, .15), (.2, .15), (.36, .1), (.54, .0), (.7, -.16)); k = [[1+F.j(.09) if j > 1 else 1 for _ in range(n)] for j in range(5)]
    F.ajoute([(math.cos(i/n*math.tau)*r*k[j][i], math.sin(i/n*math.tau)*r*k[j][i], z) for j, (r, z) in enumerate(rs) for i in range(n)], [[j*n+i, (j+1)*n+i, (j+1)*n+(i+1) % n, j*n+(i+1) % n] for j in range(4) for i in range(n)]+[list(range(n))], terre, .92, True)
    m = 7
    for i in range(m):
        if F.r.random() < .85: a = i/m*math.tau+F.j(.12); r = .37+F.j(.03); F.bloc((math.cos(a)*r, math.sin(a)*r, -.06), (.17+F.j(.03), F.r.uniform(.2, .28), .42+F.j(.05)), 'Pierre', .045, (F.j(.1), F.j(.1), a), ton=F.ton(.8, 1.12))
def racines(F): [F.rond((math.cos(a)*.12, math.sin(a)*.12, .55), (math.cos(a)*(.75+F.j(.12)), math.sin(a)*(.75+F.j(.12)), -.14), .17, .06, 6, 'Bois', ton=F.ton(.75, .9)) for a in [i/5*math.tau+F.j(.25) for i in range(5)]]

def facades(b):
    """les murs au sol : matrice de façade (dehors = -y), longueur, ouvertures"""
    w, d = b['w'], b['d']; f = Forme.face; i = b['id']; vis = 'av'+('' if b['colle_g'] else 'g')+('' if b['colle_d'] else 'd')
    if i in ('halle', 'scierie', 'bois', 'pisteur'): return []
    if i == 'citerne': return [(R(k/12*math.tau, 4, 'Z') @ T((0, -2.42, 0)), 1.25, [(0, -.1, 1.4, 1)] if k == 0 else []) for k in range(12)]
    if i == 'alchimiste': return [(R(k/8*math.tau, 4, 'Z') @ T((0, -4.02, 0)), 3.3, [(0, -.1, 1.15, 2.3)] if k == 0 else []) for k in range(8)]
    if i == 'eglise': n = d-5.4; yc = (d-n)/2; return [(T((0, yc, 0)) @ f(c, w, n), n if c in 'gd' else w, []) for c in 'vgd']+[(T((0, -d/2+2.75, 0)) @ f(c, 5.3, 5.3), 5.3 if c == 'a' else 5.0, [(0, -.1, 1.6, 2.7)] if c == 'a' else []) for c in 'agd']
    if i == 'ferme': A, B = b['parts']; return [(T((-w/4, 0, 0)) @ f(c, w/2, d), w/2 if c in 'av' else d, A['O'][c]) for c in 'avg']+[(T((w/4, .5, 0)) @ f(c, w/2, d-1), w/2 if c in 'av' else d-1, B['O'][c]) for c in 'av'+('' if b['colle_d'] else 'd')]
    r = [(f(c, w, d), w if c in 'av' else d, b['O'][c]) for c in vis if not (i == 'sage' and c == 'g')]
    if i == 'sage': r += [(T((-w/2-1.75, 1.6, 0)) @ R(k/16*math.tau, 4, 'Z') @ T((0, -2.2, 0)), .9, []) for k in range(16) if k not in (2, 3, 4, 5, 6)]+[(f('g', w, d) @ T((x, 0, 0)), 1.2, []) for x in (w*.5-1.0, ) if d/2 > 3.6]
    return r
def habiller(P, C, PIECES, piece, pose, h, L, rnd, rues, portes, POSES):
    r = random.Random(77); coul = ('Volet rouge', 'Lavande', 'Ble', 'Tissu', 'Automne')
    for k in range(5): piece('Pied de mur - pierre %d' % k, pierre, 100+k)
    for k in range(3): piece('Pied de mur - cailloux %d' % k, cailloux, 110+k); piece('Pied de mur - fougere %d' % k, fougere, 120+k); piece('Pied de mur - mousse %d' % k, mousse, 130+k)
    for k, m in enumerate(coul): piece('Pied de mur - fleurs %d' % k, lambda F, m=m: fleurs(F, m), 140+k)
    piece('Pied de mur - champignons', champi, 150)
    for k in range(3): piece('Pied de poteau %d' % k, collier, 160+k)
    for nom, a in SOL.items():
        if any(nom in v for v in GENS.values()):
            for k in range(2): piece('Dehors - %s %d' % (nom, k), lambda F, a=a, k=k: a['f'](F, random.Random(k*7+3)), 170+k)
    rue = prep(unary_union(rues)); axes = unary_union([LineString([p[:2] for p in v['c']]).buffer(max(.75, v['w']/2-.75), cap_style=2) for v in P['voies']]); axe = prep(axes); etroit = prep(unary_union([LineString([p[:2] for p in v['c']]).buffer(.85, cap_style=2) for v in P['voies']])); empr = [Polygon([tuple((b['M'] @ Vector((x*b['w']/2, y*b['d']/2, 0))).to_2d()) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for b in P['lieux']]; nb = [0, 0, 0]
    pris = [tuple(q) for q in POSES]; pts_portes = [Vector(p.translation[:2]) for _, p in portes]
    def ok(p, q, rr, hh, B, b, serre=axe):       # p : point du monde ; q : dans le repère de la maison
        if serre.intersects(Point(p.x, p.y).buffer(rr*.8)) or any((p.x-x)**2+(p.y-y)**2 < (rr+s)**2 for x, y, s in pris) or any((v-p.to_2d()).length < 1.05+rr for v in pts_portes): return False
        if any(e.distance(Point(p.x, p.y)) < rr+.12 for e, o in zip(empr, P['lieux']) if o is not b): return False
        for z in (.12, .4, .7, 1.0):
            if z > hh+.12: break
            n = B.find_nearest(q+Vector((0, 0, z)), rr+.03)
            if n[0] is not None and n[3] < rr+.015: return False
        return True
    for b in P['lieux']:
        F = b['F']; M = b['M']; Mi = M.inverted(); B = BVHTree.FromPolygons(F.v, [f[0] for f in F.f]); X = Forme(F.nom+' - pied des murs'); gens = GENS.get(b['id'], ('seau', 'buches', 'caisse', 'grande plante')); hm = lambda v: h(*(M @ v).to_2d())-M.translation.z
        for A, Lg, tr in facades(b):
            coupe = sorted((t[0]-t[2]/2-.45, t[0]+t[2]/2+.45) for t in tr if t[1] < .2); bouts = []; a = -Lg/2
            for u, v in coupe+[(Lg/2, 9)]:
                if u-a > .5: bouts.append((a, u))
                a = max(a, v)
            for a, e in bouts:
                n = max(2, round((e-a)/.4)); g = []
                for i in range(n+1):
                    x = a+(e-a)*i/n; bout = i in (0, n); j = r.uniform(-.05, .05)
                    for y, z in ((.05, .19), (-.16, .16), (-.34, .07), (-.56, -.09)):
                        y2 = y+(j if y < -.2 else 0); p = A @ Vector((x+r.uniform(-.04, .04)*(not bout), y2, 0)); p.z = hm(p)+z*(1+r.uniform(-.2, .2)*(z > 0))-(.24 if bout else 0); g.append(p)
                c = (M @ (A @ Vector(((a+e)/2, -.4, 0)))); m = 'Terre battue' if rue.contains(Point(c.x, c.y)) else 'Berge'; f = [[4*i+k, 4*i+k+1, 4*i+5+k, 4*i+4+k] for i in range(n) for k in range(3)]; X.ajoute([Vector(p) for p in g], f, m, [X.ton(.84, .96) for _ in f], True)
                # les grosses pierres du bas, puis les plantes dans les trous
                x = a+.1
                while x < e-.2:
                    l = r.uniform(.35, .75); u = x+l/2; q = A @ Vector((u, -.3+r.uniform(-.03, .03), 0)); p = M @ q; ang = math.atan2((A @ Vector((1, 0, 0, 0))).y if False else (A.to_3x3() @ Vector((1, 0, 0))).y, (A.to_3x3() @ Vector((1, 0, 0))).x)+math.radians(b['a']); t = r.random(); q.z = hm(q)
                    if t < .36: s = 'Pied de mur - pierre %d' % r.randrange(5); rr, k, dz = .26, r.uniform(.8, 1.15), .03
                    elif t < .46: s = 'Pied de mur - cailloux %d' % r.randrange(3); rr, k, dz = .2, 1, .05
                    elif t < .6: s = 'Pied de mur - fleurs %d' % r.randrange(5); rr, k, dz = .17, r.uniform(.9, 1.3), .04
                    elif t < .74: s = 'Touffe d herbe'; rr, k, dz = .15, r.uniform(.7, 1.1), .02
                    elif t < .84: s = 'Pied de mur - fougere %d' % r.randrange(3); rr, k, dz = .3, r.uniform(.7, 1), .04
                    elif t < .9: s = 'Pied de mur - mousse %d' % r.randrange(3); rr, k, dz = .12, 1.1, .06
                    elif t < .92: s = 'Pied de mur - champignons'; rr, k, dz = .1, 1, .08
                    else: s = None
                    if s and ok(p, q, rr*(.95 if 'pierre' in s else .62)*k, .3, B, b, etroit): pose(s, p.x, p.y, ang+(0 if 'pierre' in s else r.uniform(0, 6)), k=k, c='her', dz=dz); pris.append((p.x, p.y, rr*.7)); nb[0] += 1
                    x += l
            # ce que les gens laissent devant chez eux
            for _ in range(int(Lg*1.1)):
                nom = r.choice(gens); rr, hh = SOL[nom]['dim']; u = r.uniform(-Lg/2+rr, Lg/2-rr); q = A @ Vector((u, -.2-rr-r.uniform(.02, .3), 0)); q.z = hm(q); p = M @ q
                if any(t[1] < .2 and abs(u-t[0]) < t[2]/2+rr+.35 for t in tr) or not ok(p, q, rr, hh, B, b): continue
                zz = [h(p.x+math.cos(a)*rr*.7, p.y+math.sin(a)*rr*.7) for a in (0, 1.57, 3.14, 4.71)]+[h(p.x, p.y)]
                if max(zz)-min(zz) > .16: continue
                pose('Dehors - %s %d' % (nom, r.randrange(2)), p.x, p.y, r.uniform(0, 6.3), z=(max(zz)+min(zz))/2+(.075 if rr > .24 else .06)*(r.random() < 0)+.0); pris.append((p.x, p.y, rr)); nb[1] += 1
        if X.v: X.T = Matrix.Identity(4); o = X.objet(C['bat2'], (b['x'], b['y'], b['h']), math.radians(b['a']))
    # les poteaux : lanternes, panneaux, corde à linge, pilotis de la cabane, halles
    def col(x, y, k=1): pose('Pied de poteau %d' % r.randrange(3), x, y, r.uniform(0, 6), k=k, c='her'); nb[2] += 1; [pose('Touffe d herbe', x+math.cos(a)*.52*k, y+math.sin(a)*.52*k, a, k=r.uniform(.5, .8), c='her', dz=.0) for a in (r.uniform(0, 2), r.uniform(2.4, 4), r.uniform(4.4, 6))]
    for o in list(C['dec'].objects):
        n = o.name.split('.')[0]; p = lambda x, y=0: (o.matrix_basis @ Vector((x, y, 0)))[:2]
        if n == 'Lanterne sur poteau': col(*p(0), 1.12)
        if n == 'Panneau d affichage': [col(*p(x), .72) for x in (-.8, .8)]
        if n == 'Corde a linge': [col(*p(x), .7) for x in (-2.6, 2.6)]
        if n == 'Puits condamne': [col(*p(x), .7) for x in (-1.45, 1.45)]
        if n == 'Epouvantail': col(*p(0), .6)
        if n == 'Barriere de bois': [col(*p(x), .42) for x in (-.95, 0)]
    b = L['pisteur']; w, d = b['w']-.5, b['d']-1.4; [col(*(b['M'] @ Vector((x*(w/2-.3), .6+y*(d/2-.3), 0)))[:2], 1.35) for x in (-1, 0, 1) for y in (-1, 1)]; [col(*(b['M'] @ Vector((x*w/2, .6-d/2-1.95, 0)))[:2], .8) for x in (-1, .15, 1)]
    print('pied des murs :', nb[0], 'pierres et plantes,', nb[1], 'objets devant les maisons,', nb[2], 'pieds de poteaux'); return pris
