"""LES VITRAUX (Romain, 24 décembre : « qu'ils soient bien intégrés, de toutes les couleurs, pour que l'entrée du soleil fasse une église colorée »).
Chaque fenêtre est percée en arc dans le mur, avec sa pierre taillée, un meneau, et du vrai verre découpé morceau par morceau dans ses plombs.
Une seule matière, « Vitrail peint » : la couleur de chaque verre est dans ses points."""
import math, random
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely.affinity import translate, rotate, scale
tau = math.tau; GR = 2e-4
import shapely
def plat(g):          # seulement des surfaces, pas les bouts de lignes qui traînent
    if g.geom_type in ('Polygon', 'MultiPolygon'): return g
    return shapely.union_all([p for p in getattr(g, 'geoms', []) if p.geom_type in ('Polygon', 'MultiPolygon')]) if hasattr(g, 'geoms') else Polygon()
dif = lambda a, b: plat(shapely.difference(plat(a), plat(b), grid_size=GR))
inter = lambda a, b: plat(shapely.intersection(plat(a), plat(b), grid_size=GR))
def lin(h): return tuple(((c/255)/12.92 if c/255 <= .04045 else ((c/255+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16) for i in (1, 3, 5)))
V = dict(rouge='#f0332a', orange='#ff8a24', or_='#ffc63a', jaune='#ffe27a', vert='#3fc15a', sauge='#9fdc86', turquoise='#2fc7c0', ciel='#7fc8f5', bleu='#2f6be6', nuit='#2a3fb0', violet='#9a4fdc', rose='#ff7fae', blanc='#fff4dc', ambre='#e59a4a')
THEMES = [('rouge', 'orange', 'or_', 'rose'), ('orange', 'or_', 'jaune', 'rouge'), ('vert', 'sauge', 'jaune', 'turquoise'), ('turquoise', 'ciel', 'blanc', 'vert'), ('bleu', 'ciel', 'nuit', 'or_'), ('violet', 'rose', 'ciel', 'or_'), ('rose', 'rouge', 'jaune', 'violet'), ('or_', 'vert', 'jaune', 'bleu'), ('ciel', 'violet', 'blanc', 'bleu'), ('sauge', 'or_', 'orange', 'turquoise')]
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 2e-5] if not g.is_empty else []
def sans_trou(p):
    """un morceau de verre n'a pas de trou : on le coupe en deux jusqu'à ce qu'il n'y en ait plus"""
    if not p.interiors: return [p]
    c = Polygon(p.interiors[0]).centroid; a, b, x, z = p.bounds[0]-1, p.bounds[1]-1, p.bounds[2]+1, p.bounds[3]+1; return [r for d in (box(a, b, c.x, z), box(c.x, b, x, z)) for q in polys(inter(p, d)) for r in sans_trou(q)]
def lame(F, g, y0, y1, mat, ton, bords=True):
    """une plaque découpée (avec ses trous s'il y en a) entre y0 et y1"""
    for p in polys(g):
        R = [list(p.exterior.coords)[:-1]]+[list(i.coords)[:-1] for i in p.interiors]; P = [q for r in R for q in r]; n = len(P); T = tessellate_polygon([[Vector((x, z, 0)) for x, z in r] for r in R]); vs = [(x, y, z) for y in (y0, y1) for x, z in P]; fs = [list(t) for t in T]+[[n+i for i in t[::-1]] for t in T]; k = 0
        if bords:
            for r in R: m = len(r); fs += [[k+i, k+(i+1) % m, n+k+(i+1) % m, n+k+i] for i in range(m)]; k += m
        F.ajoute(vs, fs, mat, ton)
def verre(F, L, y, plomb=.011, region=None):
    """L = [(polygone, couleur)] du dessous vers le dessus : on découpe, on sertit dans le plomb"""
    r = F.r; pris = None; out = []
    for p, c in reversed(L):
        p = p.buffer(0); p = inter(p, region) if region is not None else p; q = p if pris is None else dif(p, pris); pris = p if pris is None else shapely.union(pris, p, grid_size=GR); out += [(s, c) for g in polys(q) for s in sans_trou(g)]
    v = []
    for p, c in out:
        for s in polys(p.buffer(-plomb/2, join_style=2)):
            s = s.simplify(.0015); P = list(s.exterior.coords)[:-1]
            if len(P) < 3: continue
            k = r.uniform(.82, 1.12); t = tuple(min(1, q*k) for q in lin(V[c])); F.ajoute([(x, y, z) for x, z in P], [list(range(len(P)))], 'Vitrail peint', t); v.append(s)
    lame(F, dif((region if region is not None else pris).buffer(.004), shapely.union_all(v, grid_size=GR)), y-.007, y+.007, 'Metal', .55, False); return len(v)
def lancette(l, h):
    """une fenêtre étroite en arc brisé : (0, 0) en bas au milieu"""
    a = l/2; s = h-l*.82; R = l*.95; n = 9; cx = R-a; t0 = math.acos(min(1, cx/R)); g = [(-(math.cos(t0*i/n)*R-cx), s+math.sin(t0*i/n)*R) for i in range(n+1)]; e = g[-1][1]; g = [(x, s+(z-s)*(h-s)/(e-s)) for x, z in g]; return Polygon([(-a, 0)]+g+[(-x, z) for x, z in g[::-1][1:]]+[(a, 0)])
def rond(x, z, r, n=24): return Point(x, z).buffer(r, n//4)
def dessin(D_, x, z, k=1): return [(Polygon(p) if len(p) > 2 else None, c) for p, c in [([(x+k*a, z+k*b) for a, b in P], c) for P, c in D_]]
def petale(x, z, L, l, a): p = Polygon([(0, 0), (L*.3, l*.42), (L*.65, l*.5), (L*.92, l*.22), (L, 0), (L*.92, -l*.22), (L*.65, -l*.5), (L*.3, -l*.42)]); return translate(rotate(p, a, (0, 0), True), x, z)
def motif(k, r):
    """un petit dessin au milieu d'un médaillon : ce que le village aime"""
    q = k % 10; o = []
    if q == 0: o = [(petale(0, 0, r*.95, r*.5, i/8*tau), ('or_', 'jaune')[i % 2]) for i in range(8)]+[(rond(0, 0, r*.34), 'orange')]          # un soleil
    if q == 1: o = [(petale(0, -r*.9, r*(1.0+.5*(i == 0)), r*.32, math.pi/2+s*i*.42), 'or_' if i else 'jaune') for i in (2, 1, 0) for s in ((-1, 1) if i else (1,))]          # une gerbe de blé
    if q == 2: o = [(petale(0, 0, r*.9, r*.6, i/6*tau+.3), ('rose', 'blanc')[i % 2]) for i in range(6)]+[(rond(0, 0, r*.26), 'or_')]          # une fleur
    if q == 3: a = Polygon([(-r*.62, -r*.5), (r*.62, -r*.5), (r*.42, -r*.2), (r*.33, r*.42), (r*.14, r*.68), (-r*.14, r*.68), (-r*.33, r*.42), (-r*.42, -r*.2)]); o = [(a, 'or_'), (rond(0, -r*.62, r*.15), 'orange'), (box(-r*.4, -r*.02, r*.4, r*.12), 'jaune')]          # une cloche
    if q == 4: o = [(petale(-r*.75, 0, r*1.35, r*.72, 0), 'turquoise'), (Polygon([(r*.45, 0), (r*.95, r*.42), (r*.85, 0), (r*.95, -r*.42)]), 'ciel'), (rond(-r*.4, r*.08, r*.09), 'blanc')]          # un poisson
    if q == 5: o = [(rond(0, 0, r*.82).difference(rond(r*.36, r*.1, r*.68)), 'jaune'), (Polygon([(r*.36+math.cos(math.pi/2+i*math.pi/5)*r*(.34 if i % 2 == 0 else .15), r*.12+math.sin(math.pi/2+i*math.pi/5)*r*(.34 if i % 2 == 0 else .15)) for i in range(10)]), 'or_')]          # la lune et son étoile
    if q == 6: o = [(box(-r*.09, -r*.9, r*.09, 0), 'ambre')]+[(rond(x*r, z*r, e*r), c) for x, z, e, c in ((-.36, .05, .4, 'vert'), (.36, .05, .4, 'sauge'), (0, .42, .44, 'vert'))]+[(rond(x*r, z*r, .1*r), 'rouge') for x, z in ((-.4, .12), (.3, .0), (.02, .5))]          # un pommier
    if q == 7: o = [(petale(-r*.7, -r*.12, r*1.25, r*.62, .1), 'blanc'), (petale(-r*.1, 0, r*.95, r*.44, 1.25), 'ciel'), (rond(r*.52, r*.16, r*.2), 'blanc'), (Polygon([(r*.68, r*.22), (r*.98, r*.14), (r*.68, r*.06)]), 'or_')]          # un oiseau
    if q == 8: o = [(rond(0, 0, r*.86).difference(rond(0, 0, r*.66)), 'ambre')]+[(rotate(box(-r*.05, 0, r*.05, r*.7), i*45, (0, 0)), 'or_') for i in range(8)]+[(rond(0, 0, r*.2), 'rouge')]          # une roue
    if q == 9: o = [(Polygon([(0, r*.85), (r*.42, r*.1), (r*.34, -r*.45), (0, -r*.75), (-r*.34, -r*.45), (-r*.42, r*.1)]), 'orange'), (Polygon([(0, r*.4), (r*.22, -r*.1), (0, -r*.55), (-r*.22, -r*.1)]), 'jaune')]          # une flamme
    return o
def fond(F, g, c1, c2, c3, pas=.15):
    """des losanges de deux couleurs, un plus clair de temps en temps"""
    x0, z0, x1, z1 = g.bounds; L = []; i = 0; z = z0-pas; e = pas*.72
    while z < z1+pas:
        x = x0-e+(e if i % 2 else 0)
        while x < x1+e*2: L.append((Polygon([(x-e, z), (x, z-pas), (x+e, z), (x, z+pas)]), c3 if F.r.random() < .17 else (c1, c2)[(i//1) % 2])); x += 2*e
        z += pas; i += 1
    return L
def bordure(F, g, larg, cs, pas=.15):
    """la frise tout autour : de petits verres carrés"""
    b = dif(g, g.buffer(-larg, join_style=2)); l = LineString(g.buffer(-larg/2).exterior.coords); n = max(6, round(l.length/pas)); L = []
    for i in range(n): a, m, c = (l.interpolate(((i+t)/n) % 1, True) for t in (0, .5, 1)); d = Vector((c.x-a.x, c.y-a.y)).normalized(); k = Vector((-d.y, d.x))*larg*.8; q = Vector((m.x, m.y)); e = d*pas*.56; L.append((Polygon([tuple(q-e-k), tuple(q+e-k), tuple(q+e+k), tuple(q-e+k)]).intersection(b), cs[i % len(cs)]))
    return L
def dans_lancette(F, g, k, t):
    a, b, c, d = t; x0, z0, x1, z1 = g.bounds; l, h = x1-x0, z1-z0; cx = (x0+x1)/2; i_ = g.buffer(-.06, join_style=2); L = [(inter(p, i_), q) for p, q in fond(F, g, a, b, 'blanc' if d != 'blanc' else 'jaune', l*.2)]; r = l*.31; n = max(2, int((h-l*.5)/(r*2.9)))
    for j in range(n):
        z = z0+l*.5+(h-l*1.12)*(j/(n-1) if n > 1 else .5); L += [(rond(cx, z, r*1.24), d if j % 2 else c)]; L += [(rond(cx, z, r), ('nuit', 'violet', 'bleu', 'vert', 'rouge')[(k*2+j) % 5])]; L += [(translate(p, cx, z), q) for p, q in motif(k*3+j*4, r*.88)]
    return L+bordure(F, g, .06, (c, d, a, 'blanc', b))
def percee(F, plein, vide, ep, mat='Pierre peinte', ton=None):
    """le trou du mur est carré : la pierre taillée remplit les coins et dessine l'arc"""
    lame(F, dif(plein, vide), .02, ep-.02, mat, ton or (.42, .37, .29))
def moulure(F, pts, e, y, mat='Pierre peinte', ton=None, ferme=False, prof=None):
    p = prof or e*1.5; F.tube([(x, y, z) for x, z in pts], 1, mat, ton or (.5, .44, .35), sect=[(-e, -p*.5), (-e*.35, -p), (e*.35, -p), (e, -p*.5), (e, p*.5), (e*.35, p), (-e*.35, p), (-e, p*.5)], ferme=ferme, plat=(0, 1, 0))
def fenetre(F, x, z, l, h, k, ep=.4, y=.17):
    """une grande baie : deux lancettes et une petite rose au-dessus, sous un arc en plein cintre ; l x h = le trou du mur"""
    t = THEMES[k % len(THEMES)]; a = l/2; s = h-a; arc = [(math.cos(math.pi*i/20)*a, s+math.sin(math.pi*i/20)*a) for i in range(21)]; baie = Polygon([(a, 0)]+arc+[(-a, 0)]); T_ = lambda g: translate(g, x, z)
    percee(F, T_(box(-a-.02, -.02, a+.02, h+.02)), T_(baie), ep)
    m = .05; w = a-m*1.5; hl = s-.02; lan = [translate(lancette(w, hl+w*.42), q*(w/2+m/2), .03) for q in (-1, 1)]; ro = a*.36; rz = s+a*.46; rose = rond(0, rz, ro, 28); L = []
    for i, g in enumerate(lan): L += dans_lancette(F, g, k+i*5, t if i == 0 else (t[1], t[0], t[3], t[2]))
    L += [(rose, t[2])]+[(petale(0, rz, ro*.98, ro*.62, i/8*tau), (t[0], t[3], 'blanc', t[1])[i % 4]) for i in range(8)]+[(rond(0, rz, ro*.3), 'or_')]; pl = unary_union(lan+[rose])
    reste = dif(baie.buffer(-.05), pl.buffer(.045)); ec = [p for p in polys(reste) if p.area > .006]; L += [(p, 'nuit' if i % 2 else 'violet') for i, p in enumerate(ec)]; region = unary_union([pl]+ec)
    n = verre(F, [(T_(p), c) for p, c in L if p is not None], y, region=T_(region)); reseau = dif(baie.buffer(.01), region.buffer(-.006)); lame(F, T_(reseau), y-.06, y+.06, 'Pierre peinte', (.52, .46, .37))          # le réseau de pierre
    [moulure(F, [(x+q[0], z+q[1]) for q in list(g.exterior.coords)[:-1]], .02, y, ton=(.58, .52, .42), ferme=True, prof=.075) for g in lan+[rose]]
    # autour, la pierre : des claveaux et des jambages, un appui en pente
    n_ = 11
    for i in range(n_): b = math.pi*(i+.5)/n_; q = a+.13; F.bloc((x+math.cos(b)*q, -.03, z+s+math.sin(b)*q), (q*math.pi/n_*1.02, .2, .27*(1.12 if i == n_//2 else 1)), 'Pierre', .035, (0, math.pi/2-b, 0), ton=F.ton(.98, 1.2))
    for q in (-1, 1):
        zz = 0; j = 0
        while zz < s-.05: hh = min(F.r.uniform(.24, .38), s-zz); hh = s-zz if s-zz-hh < .14 else hh; e = .3 if j % 2 else .21; F.bloc((x+q*(a+e/2-.02), -.03, z+zz+hh/2), (e, .2, hh-.008), 'Pierre', .035, ton=F.ton(.95, 1.18)); zz += hh; j += 1
    F.bloc((x, -.06, z-.07), (l+.62, .34, .17), 'Pierre', .04, (.12, 0, 0), ton=F.ton(1.0, 1.15)); return n
def grande_rose(F, x, z, r, k=0, ep=.5, y=.2, n=12):
    """la grande rose ronde : douze pétales, deux couronnes, tout l'arc-en-ciel"""
    trou = rond(0, 0, r, 64); T_ = lambda g: translate(g, x, z); percee(F, T_(box(-r-.02, -r-.02, r+.02, r+.02)), T_(trou), ep); arc = ('rouge', 'orange', 'or_', 'jaune', 'sauge', 'vert', 'turquoise', 'ciel', 'bleu', 'nuit', 'violet', 'rose'); L = []; G = []
    for i in range(n):
        a = i/n*tau; p = petale(math.cos(a)*r*.3, math.sin(a)*r*.3, r*.44, r*.27, a); G.append(p); L += [(p, arc[(i*12//n+k) % 12])]; L.append((petale(math.cos(a)*r*.36, math.sin(a)*r*.36, r*.3, r*.13, a), 'blanc' if i % 2 else 'jaune'))
        b = a+math.pi/n; c = rond(math.cos(b)*r*.79, math.sin(b)*r*.79, r*.135, 20); G.append(c); L += [(c, arc[(i*12//n+k+6) % 12]), (rond(math.cos(b)*r*.79, math.sin(b)*r*.79, r*.06, 14), 'or_')]
        c = rond(math.cos(a)*r*.885, math.sin(a)*r*.885, r*.07, 14); G.append(c); L.append((c, arc[(i*12//n+k+3) % 12]))
    c = rond(0, 0, r*.25, 32); G.append(c); L += [(c, 'nuit')]+[(petale(0, 0, r*.23, r*.13, i/8*tau), ('or_', 'orange')[i % 2]) for i in range(8)]+[(rond(0, 0, r*.075), 'rouge')]; region = unary_union(G); reste = dif(rond(0, 0, r*.965, 64), region.buffer(r*.022))
    for i in range(n*2):          # entre les pétales, du bleu et du violet : la lumière passe partout
        a0, a1 = (i-.44)/(2*n)*tau, (i+.44)/(2*n)*tau; q = inter(reste, Polygon([(0, 0), (math.cos(a0)*r*1.2, math.sin(a0)*r*1.2), (math.cos(a1)*r*1.2, math.sin(a1)*r*1.2)])).buffer(-r*.008); g = [p for p in polys(q) if p.area > r*r*.0022]; G += g; L += [(p, ('nuit', 'bleu', 'violet')[(i+j) % 3]) for j, p in enumerate(g)]
    region = unary_union(G); m = verre(F, [(T_(p), c) for p, c in L], y, region=T_(region)); lame(F, T_(dif(trou.buffer(.01), region.buffer(-.005))), y-.07, y+.07, 'Pierre peinte', (.52, .46, .37)); [moulure(F, [(x+q[0], z+q[1]) for q in list(g.exterior.coords)[:-1]], .016, y, ton=(.6, .54, .44), ferme=True, prof=.085) for g in polys(region) if g.area < .6]
    for i in range(18): a = (i+.5)/18*tau; q = r+.12; F.bloc((x+math.cos(a)*q, -.05, z+math.sin(a)*q), (q*tau/18*1.02, .24, .26), 'Pierre', .04, (0, math.pi/2-a, 0), ton=F.ton(.95, 1.18))
    return m

def autour_rond(x, z, r):
    """pour les pierres du mur : elles suivent le rond au lieu de laisser un carré vide"""
    o = []; n = round((r+.26)*2/.46); d = (r+.26)*2/n
    for i in range(n): zc = -(r+.26)+d*(i+.5); w = math.sqrt(max(0, (r+.26)**2-zc*zc)); o.append((x, z+zc-d/2+.12, 2*(w-.1), max(.01, d-.25))) if w > .25 else None
    return o
def autour_arc(x, z, l, h):
    a = l/2; s = h-a; o = [(x, z, l+.24, s-.12)]; R_ = a+.27; n = 4
    for i in range(n): zc = R_*(i+.5)/n; w = math.sqrt(max(0, R_*R_-zc*zc)); o.append((x, z+s+R_*i/n+.12, 2*(w-.1), max(.01, R_/n-.25)))
    return o
