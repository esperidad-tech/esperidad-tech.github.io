"""Rues pavées, herbes hautes, sous-bois, grand potager, arrière-cours, place des Lanternes."""
import bpy, math, random, json, csv
import numpy as np
from mathutils import Matrix, Vector, noise
from scipy.spatial import Voronoi, cKDTree
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.prepared import prep
from formes import Forme
from catalogue import SOL, MUR, LIBRE
import catalogue2
from catalogue2 import texte
from batiments import _tonneau, _caisse, _banc, lanterne, roue
T, R = Matrix.Translation, Matrix.Rotation
# ============================================================ les pavés
def pavage(P, PL, G, murs, h, C):
    r = random.Random(5); pts = []; gr = {}
    def libre(x, y, d):
        i, j = int(x//.5), int(y//.5); return all((x-a)**2+(y-b)**2 > d*d for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b in gr.get((i+u, j+v), ()))
    def met(x, y, d):
        if libre(x, y, d): gr.setdefault((int(x//.5), int(y//.5)), []).append((x, y)); pts.append((x, y)); return True
    esc = unary_union([LineString([p[:2] for p in v['c']]).buffer(v['w']/2+.05, cap_style=2) for v in P['voies'] if v['type'] == 'escalier' and v['id'] != 'cour'])
    p, q = P['pont']['n'], P['pont']['s']; esc = unary_union([esc, LineString([p, q]).buffer(2.7, cap_style=2), Point(0, 2).buffer(2.62)]); G = G.difference(esc).difference(murs); GP = prep(G); dedans = prep(G.buffer(.02))
    place = prep(box(PL['x0'], PL['y0'], PL['x1'], PL['y1'])); ray = 2.85
    while ray < 21:                     # la place : des ronds autour de la fontaine
        n = max(8, int(math.tau*ray/.43)); o = r.random()
        for i in range(n): a = (i+o)/n*math.tau; x, y = math.cos(a)*ray+r.uniform(-.045, .045), 2+math.sin(a)*ray+r.uniform(-.045, .045); place.contains(Point(x, y)) and dedans.contains(Point(x, y)) and met(x, y, .27)
        ray += .4
    for v in sorted(P['voies'], key=lambda v: -v['w']):
        l = LineString([p[:2] for p in v['c']]); s = 0; k = 0
        while s < l.length:
            a, b = l.interpolate(s), l.interpolate(min(l.length, s+.2)); d = Vector((b.x-a.x, b.y-a.y)); d = d.normalized() if d.length > 1e-4 else d0; d0 = d; t = -v['w']/2+(.23 if k % 2 else 0)
            while t < v['w']/2+.1: x, y = a.x-d.y*t+d.x*r.uniform(-.09, .09)+r.uniform(-.06, .06), a.y+d.x*t+d.y*r.uniform(-.09, .09)+r.uniform(-.06, .06); dedans.contains(Point(x, y)) and met(x, y, .3); t += .46
            s += .39; k += 1
    x0, y0, x1, y1 = G.bounds; y = y0; k = 0
    while y < y1:                       # le reste : les coins, le long des murs
        x = x0+(.21 if k % 2 else 0)
        while x < x1: X, Y = x+r.uniform(-.06, .06), y+r.uniform(-.06, .06); dedans.contains(Point(X, Y)) and met(X, Y, .33); x += .42
        y += .38; k += 1
    n = len(pts); bord = []
    y = y0-1
    while y < y1+1:
        x = x0-1
        while x < x1+1:
            if not dedans.contains(Point(x, y)) and G.distance(Point(x, y)) < 1.1: bord.append((x, y))
            x += .5
        y += .5
    V = Voronoi(np.array(pts+bord)); F = {}; nb = 0; tri = 0
    for i in range(n):
        reg = V.regions[V.point_region[i]]
        if -1 in reg or len(reg) < 3: continue
        pg = Polygon([V.vertices[j] for j in reg])
        if not GP.contains(pg):
            pg = pg.intersection(G)
            if pg.geom_type != 'Polygon': pg = max(getattr(pg, 'geoms', [pg]), key=lambda g: g.area)
        if pg.is_empty or pg.area > .6: continue
        pg = pg.buffer(-.016, join_style=2).simplify(.02)
        if pg.is_empty or pg.geom_type != 'Polygon' or pg.area < .018: continue
        c = list(pg.exterior.coords)[:-1]; cx, cy = pg.centroid.x, pg.centroid.y; m = len(c); up = .034+r.uniform(-.012, .016); ti = (r.uniform(-.03, .03), r.uniform(-.03, .03)); f = F.setdefault((int(cx//26), int(cy//26)), Forme('Paves'))
        ha = [h(x, y) for x, y in c]; k = r.uniform(.8, .88); top = [(cx+(x-cx)*k, cy+(y-cy)*k, z+up+(x-cx)*ti[0]+(y-cy)*ti[1]) for (x, y), z in zip(c, ha)]; mid = [(x, y, z+up*.35) for (x, y), z in zip(c, ha)]; bas = [(x, y, z-.05) for (x, y), z in zip(c, ha)]
        g = noise.noise(Vector((cx*.12, cy*.12, 3)))*.1+r.uniform(-.11, .1); ch = r.uniform(-.035, .045); ton = (1.0+g+ch, .97+g, .92+g-ch); f.ajoute(top+mid+bas, [list(range(m))]+[[i, i+m, (i+1) % m+m, (i+1) % m] for i in range(m)]+[[i+m, i+2*m, (i+1) % m+2*m, (i+1) % m+m] for i in range(m)], 'Pierre', ton); nb += 1
    for (i, j), f in F.items(): f.nom = 'Paves %d %d' % (i, j); f.objet(C['pav'])
    print('pavés', nb, 'en', len(F), 'morceaux'); return G
# ============================================================ semer : des milliers de copies d'un même modèle, sans alourdir le fichier
SEMIS = {}
def semer(nom, me, pts, coll):
    """un nuage de points + un petit montage de nœuds qui pose le modèle sur chacun"""
    if not pts: return
    SEMIS[nom] = pts; mo = bpy.data.objects.new('Modele - '+nom, me); mo.hide_render = True; mo.hide_viewport = True; MOD.objects.link(mo)
    m = bpy.data.meshes.new('Semis - '+nom); m.from_pydata([p[:3] for p in pts], [], []); a = m.attributes.new('rz', 'FLOAT', 'POINT'); a.data.foreach_set('value', [p[3] for p in pts]); a = m.attributes.new('k', 'FLOAT', 'POINT'); a.data.foreach_set('value', [p[4] for p in pts])
    o = bpy.data.objects.new('Semis - '+nom, m); coll.objects.link(o); g = bpy.data.node_groups.new('Semer '+nom, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes.new; e, s, i, ob, cx = N('NodeGroupInput'), N('NodeGroupOutput'), N('GeometryNodeInstanceOnPoints'), N('GeometryNodeObjectInfo'), N('ShaderNodeCombineXYZ')
    ob.inputs['Object'].default_value = mo; l = g.links.new
    def att(n): q = N('GeometryNodeInputNamedAttribute'); q.data_type = 'FLOAT'; q.inputs['Name'].default_value = n; return q.outputs['Attribute']
    l(att('rz'), cx.inputs[2]); rot = i.inputs['Rotation']
    if rot.type == 'ROTATION': er = N('FunctionNodeEulerToRotation'); l(cx.outputs[0], er.inputs[0]); l(er.outputs[0], rot)
    else: l(cx.outputs[0], rot)
    l(att('k'), i.inputs['Scale']); mp = N('GeometryNodeMeshToPoints'); l(e.outputs[0], mp.inputs['Mesh']); l(mp.outputs[0], i.inputs['Points']); l(ob.outputs['Geometry'], i.inputs['Instance']); l(i.outputs[0], s.inputs[0]); md = o.modifiers.new('Semer', 'NODES'); md.node_group = g; return o
# ------------------------------------------------------------ les herbes et le sous-bois
def brins(n, h0, h1, ra, larg=.022, m='Herbe', c=(1, 1, 1), epi=None, plie=.35):
    def f(F):
        for i in range(n):
            a = F.r.random()*math.tau; q = ra*math.sqrt(F.r.random()); x, y = math.cos(a)*q, math.sin(a)*q; H = F.r.uniform(h0, h1); d = a+F.r.uniform(-.8, .8); b = F.r.uniform(.1, plie)*H; dx, dy = math.cos(d), math.sin(d); w = larg*F.r.uniform(.8, 1.3); u = F.r.random()*math.pi; px, py = math.cos(u)*w, math.sin(u)*w; g = F.r.uniform(.78, 1.2); t = (c[0]*g, c[1]*g, c[2]*g)
            F.ajoute([(x-px, y-py, -.05), (x+px, y+py, -.05), (x+dx*b*.3+px*.8, y+dy*b*.3+py*.8, H*.55), (x+dx*b*.3-px*.8, y+dy*b*.3-py*.8, H*.55), (x+dx*b, y+dy*b, H)], [[0, 1, 2, 3], [3, 2, 4]], m, [(t[0]*.72, t[1]*.74, t[2]*.72), t], True)
            if epi and F.r.random() < epi[1]: F.boule((x+dx*b, y+dy*b, H), (.02, .02, epi[2]), epi[0], 1, ton=F.ton(.9, 1.2), lisse=False)
    return f
def fougere_g(F):
    for i in range(9):
        a = i/9*math.tau+F.j(.25); L = F.r.uniform(.45, .75); n = 6; ta = F.ton(.75, 1.15)
        for k in range(1, n+1): q = k/n; x, y, z = math.cos(a)*L*q, math.sin(a)*L*q, .02+.62*L*math.sin(q*2.3); w = .17*L*(1.15-q)*2; q2 = q-1/n*.8; x2, y2, z2 = math.cos(a)*L*q2, math.sin(a)*L*q2, .02+.62*L*math.sin(q2*2.3); F.ajoute([(x2, y2, z2), (x-math.sin(a)*w, y+math.cos(a)*w, z-.03), (x, y, z), (x+math.sin(a)*w, y-math.cos(a)*w, z-.03)], [[0, 1, 2], [0, 2, 3]], 'Feuillage', ta)
def feuillage(F, L, m, t=.11, bas=1.7):
    """des petites feuilles pointues, un peu pliées, posées sur les boules (x, y, z, rayon, combien) : un buisson n'est pas une boule"""
    for x, y, z, R, n in L:
        for i in range(n):
            u = 1-bas*(i+.5)/n; a = i*2.39996+F.j(.3); q = math.sqrt(max(0, 1-u*u)); N = Vector((math.cos(a)*q, math.sin(a)*q, u)); T = N.cross(Vector((0, 0, 1))); T = T.normalized() if T.length > .05 else Vector((1, 0, 0)); B = N.cross(T); an = F.r.uniform(0, math.tau); D = (T*math.cos(an)+B*math.sin(an)+N*.75).normalized(); S = N.cross(D).normalized(); k = t*F.r.uniform(.8, 1.35); p = Vector((x, y, z))+N*R*F.r.uniform(.9, 1.03); c = p+D*k*.8+N*.02
            if any((p.x-a_)**2+(p.y-b_)**2+(p.z-c_)**2 < (r_*.93)**2 for a_, b_, c_, r_, *_ in L if (a_, b_, c_) != (x, y, z)): continue
            F.ajoute([tuple(p), tuple(c-S*k*.42), tuple(p+D*k*1.9-Vector((0, 0, k*.35))), tuple(c+S*k*.42)], [[0, 1, 2], [0, 2, 3]], m, F.ton(.78, 1.3))
def etage_sapin(F, r, z, H, n, t=1.0):
    """un étage de sapin : un cône sombre au cœur et une couronne de branches pointues qui retombent"""
    F.tour([(r*.42, .1), (r*.74, .02), (r*.44, H*.32), (.05, H)], 11, 'Sapin', (0, 0, z), ang=F.r.random(), etoile=.12, ton=[F.ton(.66, .84)*t for _ in range(35)])
    for c, (l, dz) in enumerate(((1.12, 0), (.86, .17), (.6, .36))):
        for i in range(max(6, round(n*(1-.22*c)))):
            a = (i+c*.5)/max(6, round(n*(1-.22*c)))*math.tau+F.j(.12); L = r*l*F.r.uniform(.86, 1.1); w = max(.07, L*.17)*F.r.uniform(.85, 1.2); x, y = math.cos(a), math.sin(a); h = z+dz*H; b = L*.3; P_ = lambda d, s, k: (x*d-y*s, y*d+x*s, h+k)
            F.ajoute([P_(L*.12, 0, H*.3), P_(L*.62, w, H*.02-b*.12), P_(L*.66, 0, H*.1), P_(L*.62, -w, H*.02-b*.12), P_(L, 0, -b*.62)], [[0, 2, 1], [0, 3, 2], [1, 2, 4], [2, 3, 4]], 'Sapin', F.ton(.86, 1.22)*t)
def arbuste(m, h=1.0, fl=None):
    def f(F):
        [F.poutre((0, 0, -.1), (F.j(.25), F.j(.25), h*.6), .035, .035, 'Bois', .004) for _ in range(4)]
        for i in range(7): a = i*2.4; q = .3*math.sqrt(i/6)*h; R = F.r.uniform(.22, .3)*h; o = (math.cos(a)*q, math.sin(a)*q, h*(.62-.05*i+F.j(.08))); F.boule(o, (R, R, R*.9), m, 1, .22, ton=[F.ton(.62, .85) for _ in range(80)], lisse=False); feuillage(F, [(*o, R, 34)], m, .1*h)
        if fl:
            for i in range(22): a = i*2.4; e = F.r.uniform(.1, 1.2); F.boule((math.cos(a)*.52*h*math.sin(e+.3), math.sin(a)*.52*h*math.sin(e+.3), h*(.5+.42*math.cos(e))), (.035, .035, .03), fl, 1, ton=F.ton(1, 1.3))
    return f
def ronce(F):
    for i in range(8): a = i*.8+F.j(.3); L = F.r.uniform(.5, .9); p = [(math.cos(a)*L*q, math.sin(a)*L*q, .5*math.sin(q*2.9)*F.r.uniform(.8, 1.1)) for q in (0, .35, .7, 1)]; [F.poutre(p[k], p[k+1], .014, .014, 'Bois', .001) for k in range(3)]; [F.boule((x+F.j(.07), y+F.j(.07), z+.02), (.07, .06, .025), 'Feuillage', 1, .2, ton=F.ton(.65, 1), lisse=False) for x, y, z in p[1:] for _ in (0, 1)]; F.boule(p[2], .025, 'Volet rouge' if i % 2 else 'Creux', 1, ton=1.4)
def tronc_couche(F): F.rond((-1.6, 0, .2), (1.5, .15, .16), .24, .17, 10, 'Bois', ton=.85); F.rond((-1.62, 0, .2), (-1.6, 0, .2), .2, .2, 10, 'Bois clair'); [F.poutre((x, 0, .25), (x+.3, s*.45, .6), .06, .05, 'Bois') for x, s in ((-.6, 1), (.4, -1), (.9, 1))]; [F.boule((-1.2+i*.42, F.j(.1), .38-.02*i), (F.r.uniform(.14, .26), .12, .05), 'Feuillage', 1, .15, ton=F.ton(.65, .9)) for i in range(6)]; [F.boule((-1+i*.5, .2, .22), (.05, .07, .025), 'Automne', 1) for i in range(4)]
def souche(F): F.tour([(.5, -.1), (.36, .12), (.3, .42)], 11, 'Bois', etoile=.06, ton=.8); F.tour([(.28, 0), (.28, .012)], 11, 'Bois clair', (0, 0, .42)); [F.rond((math.cos(a)*.25, math.sin(a)*.25, .2), (math.cos(a)*.8, math.sin(a)*.8, -.08), .11, .04, 6, 'Bois', ton=.8) for a in (.3, 1.7, 2.9, 4.1, 5.4)]; [F.boule((math.cos(a)*.36, math.sin(a)*.36, .13), (.12, .1, .05), 'Feuillage', 1, .2, ton=F.ton(.6, .85)) for a in (1, 2.4, 4.7)]; [F.boule((.33*math.cos(a), .33*math.sin(a), z), (.08, .08, .02), 'Automne', 1, ton=1.05) for a, z in ((2, .3), (2.3, .22), (5, .28))]
def rocher_moussu(F): F.boule((0, 0, .18), (.8, .62, .5), 'Pierre', 2, .2, ton=[F.ton(.78, 1.05) for _ in range(320)], lisse=False); F.boule((.8, .35, .05), (.4, .34, .3), 'Pierre', 1, .2, ton=.9, lisse=False); [F.boule((F.j(.4), F.j(.3), .58), (.26, .2, .07), 'Feuillage', 1, .2, ton=F.ton(.65, .9)) for _ in range(3)]
def branches(F): [F.poutre((F.j(.5), F.j(.5), .03), (F.j(.6), F.j(.6), .06), .03, .03, 'Bois', .003, ton=F.ton(.7, 1)) for _ in range(5)]
def feuilles(F): [F.ajoute([(x-.04, y-.03, .012+z), (x+.04, y-.03, .02+z), (x+.03, y+.05, .014+z), (x-.03, y+.04, .025+z)], [[0, 1, 2, 3]], 'Automne' if F.r.random() < .6 else 'Chaume', F.ton(.7, 1.15)) for x, y, z in [(F.j(.45), F.j(.45), F.r.uniform(0, .02)) for _ in range(26)]]
def jeune_sapin(F): F.tour([(.06, -.2), (.03, .6)], 6, 'Bois'); [etage_sapin(F, r_, z, .62, k) for r_, z, k in ((.62, .25, 13), (.5, .62, 11), (.38, .98, 9), (.24, 1.32, 7))]
def jeune_arbre(F): F.poutre((0, 0, -.2), (F.j(.1), F.j(.1), 1.5), .07, .07); [(F.boule(o, R, 'Feuillage', 1, .2, ton=[F.ton(.65, .9) for _ in range(80)], lisse=False), feuillage(F, [(*o, R, 46)], 'Feuillage', .13)) for o, R in [((F.j(.3), F.j(.3), 1.5+F.j(.35)), F.r.uniform(.3, .46)) for _ in range(5)]]
def tapis_fleurs(m):
    def f(F): brins(8, .1, .22, .26)(F); [(F.poutre((x, y, 0), (x, y, z), .008, .008, 'Feuillage', .001), F.boule((x, y, z+.01), (.032, .032, .02), m, 1, ton=F.ton(1, 1.3)), F.boule((x, y, z+.028), (.012, .012, .01), 'Ble', 1)) for x, y, z in [(F.j(.27), F.j(.27), F.r.uniform(.15, .34)) for _ in range(9)]]
    return f
HERBES = {'Herbe haute 1':brins(15, .45, .85, .27), 'Herbe haute 2':brins(14, .35, .7, .28, c=(1.12, 1.03, .8), epi=('Ble', .35, .05)), 'Herbe haute 3':brins(16, .4, .95, .24, c=(.9, 1.02, .95), plie=.5), 'Herbe rase 1':brins(16, .08, .2, .26, .016), 'Herbe rase 2':brins(14, .1, .26, .25, .018, c=(1.1, 1.05, .85)), 'Fleurs rouges':tapis_fleurs('Volet rouge'), 'Fleurs lavande':tapis_fleurs('Lavande'), 'Fleurs jaunes':tapis_fleurs('Ble'), 'Fleurs blanches':tapis_fleurs('Tissu'),
    'Fougere':fougere_g, 'Herbe de sous-bois':brins(13, .25, .55, .3, .026, c=(.75, .88, .78), plie=.6), 'Arbuste 1':arbuste('Feuillage', 1.05), 'Arbuste 2':arbuste('Sapin', .85), 'Arbuste fleuri':arbuste('Feuillage', .9, 'Volet rouge'), 'Arbuste dore':arbuste('Automne', .95), 'Ronces':ronce, 'Branches mortes':branches, 'Feuilles mortes':feuilles, 'Jeune sapin':jeune_sapin, 'Jeune arbre':jeune_arbre}
def herbes(P, C, piece, PIECES, h, eau, G, interdits, cercles, foret, r, pota):
    """toute la surface libre : ras près des rues, haut dans les prés, touffu sous les arbres"""
    global MOD
    MOD = bpy.data.collections.new('08 Modeles a semer'); bpy.context.scene.collection.children.link(MOD); [piece(n, f, 300+i) for i, (n, f) in enumerate(HERBES.items())]; no = prep(interdits); GB = G; arbre = cKDTree(np.array([c[:2] for c in cercles])); rc = np.array([c[2] for c in cercles]); rmax = float(rc.max()); S = {n:[] for n in HERBES}; gros = []
    pas = .47; xs = []; y = -91.
    while y < 91:
        x = -91.+(pas/2 if int(y/pas) % 2 else 0)
        while x < 91:
            coeur = -64 < x < 68 and -60 < y < 70
            if coeur or r.random() < .55: xs.append((x+r.uniform(-.17, .17), y+r.uniform(-.17, .17)))
            x += pas
        y += pas
    he = eau(xs); Gp = prep(GB); G1 = prep(GB.buffer(.85)); PO = prep(pota)
    for (x, y), (z, d) in zip(xs, he):
        p = Point(x, y)
        if abs(d) < 5.0 or no.contains(p) or Gp.contains(p): continue
        q = arbre.query_ball_point((x, y), rmax+.12)
        if q and any(math.hypot(x-cercles[i][0], y-cercles[i][1]) < rc[i]+.12 for i in q): continue
        fo = foret(x, y); a = r.random(); k = r.uniform(.85, 1.25); n1 = noise.noise(Vector((x*.13, y*.13, 2)))
        if PO.contains(p):
            if a > .7: continue
            n = 'Herbe rase %d' % r.randint(1, 2); k *= .8
        elif G1.contains(p): n = 'Herbe rase %d' % r.randint(1, 2) if a < .78 else ('Fleurs rouges', 'Fleurs lavande', 'Fleurs jaunes', 'Fleurs blanches')[int(abs(n1*9)) % 4]
        elif fo > .33:
            n = 'Fougere' if a < .2 else 'Herbe de sous-bois' if a < .62 else 'Feuilles mortes' if a < .74 else 'Branches mortes' if a < .79 else 'Ronces' if a < .83 else 'Herbe haute 3' if a < .9 else ('Jeune sapin', 'Jeune arbre', 'Arbuste 1', 'Arbuste 2', 'Arbuste 1', 'Arbuste dore')[r.randrange(6)]
        else: n = 'Herbe haute %d' % (1+(n1 > .05)+(n1 > .3)) if a < .74 else 'Herbe rase 2' if a < .82 else ('Fleurs rouges', 'Fleurs lavande', 'Fleurs jaunes', 'Fleurs blanches')[int(abs(noise.noise(Vector((x*.09, y*.09, 8)))*11)) % 4] if a < .965 else 'Fougere' if a < .985 else ('Arbuste 1', 'Arbuste fleuri', 'Arbuste fleuri')[r.randrange(3)]
        if n.startswith(('Arbuste', 'Jeune', 'Ronces')):
            ra = .75
            if any((x-a_)**2+(y-b_)**2 < (ra+c_)**2 for a_, b_, c_ in gros[-400:]): n = 'Herbe de sous-bois' if fo > .33 else 'Herbe haute 1'
            else: gros.append((x, y, ra)); k = r.uniform(.8, 1.5)
        S[n].append((x, y, h(x, y), r.uniform(0, 6.283), k))
    for n, pts in S.items(): semer(n, PIECES[n], pts, C['her'])
    print('herbes et sous-bois :', sum(len(v) for v in S.values()), {k:len(v) for k, v in S.items()}); return gros
# ============================================================ le grand potager
def rang(n, f, L=2.0, larg=.5):
    def g(F): [f(F, -L/2+(i+.5)*L/n+F.j(.03), F.j(.03)) for i in range(n)]
    return g
def feuille(F, x, y, z, a, L, w, m='Feuillage', ton=1, mont=.6): F.ajoute([(x, y, z), (x+math.cos(a)*L*.55-math.sin(a)*w, y+math.sin(a)*L*.55+math.cos(a)*w, z+L*mont*.8), (x+math.cos(a)*L, y+math.sin(a)*L, z+L*mont), (x+math.cos(a)*L*.55+math.sin(a)*w, y+math.sin(a)*L*.55-math.cos(a)*w, z+L*mont*.8)], [[0, 1, 2], [0, 2, 3]], m, ton)
def _chou(F, x, y): F.boule((x, y, .15), (.13, .13, .12), 'Feuillage', 1, .1, ton=F.ton(1.05, 1.3)); [feuille(F, x, y, .05, a*.9, .27, .12, ton=F.ton(.8, 1.1), mont=.45) for a in range(7)]
def _chour(F, x, y): F.boule((x, y, .15), (.13, .13, .12), 'Lavande', 1, .1, ton=F.ton(.7, .9)); [feuille(F, x, y, .05, a*.9, .27, .12, 'Lavande', ton=F.ton(.55, .8), mont=.45) for a in range(7)]
def _salade(F, x, y): [feuille(F, x, y, .02, a*.7, .17-.01*(a//5), .075, ton=F.ton(1.1, 1.45), mont=.5+.25*(a > 5)) for a in range(10)]
def _carotte(F, x, y): F.rond((x, y, -.03), (x, y, .035), .02, .024, 6, 'Automne'); [F.poutre((x, y, .03), (x+math.cos(a)*.1, y+math.sin(a)*.1, .3+F.j(.05)), .01, .03, 'Feuillage', .001, ton=F.ton(1, 1.3)) for a in (0, 1.3, 2.6, 3.9, 5.2)]
def _poireau(F, x, y): F.rond((x, y, -.03), (x, y, .18), .02, .022, 7, 'Tissu', ton=1.15); [feuille(F, x, y, .16, a, .34, .025, ton=F.ton(.75, 1), mont=1.05) for a in (0, 3.14, .5, 3.6)]
def _oignon(F, x, y): F.boule((x, y, .02), (.04, .04, .035), 'Chaume', 1); [F.poutre((x, y, .04), (x+math.cos(a)*.06, y+math.sin(a)*.06, .33), .012, .012, 'Feuillage', .001) for a in (0, 2, 4)]
def _pois(F, x, y): F.poutre((x, y-.16, -.05), (x+F.j(.03), y, 1.35), .02, .02, 'Bois clair', .002); F.poutre((x, y+.16, -.05), (x+F.j(.03), y, 1.35), .02, .02, 'Bois clair', .002); [F.boule((x+F.j(.07), y+F.j(.1)*(1.3-z), z), (.075, .06, .06), 'Feuillage', 1, .25, ton=F.ton(.9, 1.25), lisse=False) for z in (.15, .3, .45, .6, .75, .9, 1.05, 1.2)]; [F.poutre((x+F.j(.08), y+s*.06, z), (x+F.j(.08), y+s*.07, z-.08), .012, .018, 'Feuillage', .002, ton=1.5) for z, s in ((.5, 1), (.8, -1), (1.05, 1))]
def _courge(F, x, y): F.boule((x, y+F.j(.1), .13), (.19, .19, .13), 'Automne', 2, ton=F.ton(.85, 1.2)); F.poutre((x, y, .24), (x+.03, y, .31), .03, .03, 'Feuillage', .004); [feuille(F, x+F.j(.25), y+F.j(.25), .02, a*1.3, .3, .15, ton=F.ton(.8, 1.1), mont=.6) for a in range(6)]
def _feve(F, x, y): F.poutre((x, y, 0), (x, y, .75), .018, .018, 'Feuillage', .002); [feuille(F, x, y, .12+.1*k, k*2.1, .14, .05, ton=F.ton(.8, 1.15), mont=.35) for k in range(7)]; [F.boule((x+F.j(.05), y+F.j(.05), .5+.08*k), (.02, .02, .025), 'Tissu', 1) for k in range(3)]
def _bette(F, x, y): [(F.poutre((x+math.cos(a)*.03, y+math.sin(a)*.03, 0), (x+math.cos(a)*.1, y+math.sin(a)*.1, .24), .03, .012, 'Volet rouge', .002, ton=1.1), feuille(F, x+math.cos(a)*.09, y+math.sin(a)*.09, .22, a, .2, .08, ton=F.ton(.7, .95), mont=.9)) for a in (0, 1.3, 2.5, 3.8, 5)]
def _fraise(F, x, y): [feuille(F, x, y, .03, a, .15, .06, ton=F.ton(.85, 1.1), mont=.7) for a in range(6)]; [F.boule((x+math.cos(a)*.14, y+math.sin(a)*.14, .045), (.022, .022, .028), 'Volet rouge', 1, ton=1.25) for a in (.4, 2.3, 4.4)]
def _tournesol(F, x, y): F.poutre((x, y, 0), (x+F.j(.05), y+F.j(.05), 1.75), .03, .03, 'Feuillage', .003); [feuille(F, x, y, .4+.25*k, k*2.4, .26, .1, ton=F.ton(.8, 1.05), mont=.2) for k in range(5)]; F.rond((x, y-.01, 1.76), (x, y-.05, 1.77), .1, n=10, mat='Bois'); [feuille(F, x+math.cos(a)*.09, y-.03, 1.765+math.sin(a)*.09, 0, .001, .001) if False else F.ajoute([(x+math.cos(a-.2)*.09, y-.03, 1.765+math.sin(a-.2)*.09), (x+math.cos(a)*.21, y-.045, 1.765+math.sin(a)*.21), (x+math.cos(a+.2)*.09, y-.03, 1.765+math.sin(a+.2)*.09)], [[0, 1, 2], [2, 1, 0]] if False else [[0, 1, 2]], 'Ble', F.ton(1, 1.25)) for a in [i/13*math.tau for i in range(13)]]
def _herbe(F, x, y): m = F.r.choice(('Feuillage', 'Lavande', 'Feuillage', 'Tissu')); F.boule((x, y, .12), (.13, .13, .12), 'Feuillage', 1, .25, ton=F.ton(.8, 1.25), lisse=False); [F.boule((x+F.j(.1), y+F.j(.1), .25), (.018, .018, .03), m, 1, ton=1.15) for _ in range(5)]
def _rhubarbe(F, x, y): [(F.poutre((x, y, 0), (x+math.cos(a)*.2, y+math.sin(a)*.2, .32), .035, .025, 'Volet rouge', .003), feuille(F, x+math.cos(a)*.18, y+math.sin(a)*.18, .3, a, .36, .19, ton=F.ton(.85, 1.1), mont=.3)) for a in (0, 1.1, 2.2, 3.3, 4.4, 5.5)]
def _navet(F, x, y): F.boule((x, y, .03), (.055, .055, .05), 'Tissu', 1, ton=1.15); F.boule((x, y, .06), (.045, .045, .03), 'Lavande', 1); [feuille(F, x, y, .07, a*1.25, .24, .05, ton=F.ton(.85, 1.15), mont=1) for a in range(5)]
LEGUMES = [('CHOUX', _chou, 4, 2), ('CAROTTES', _carotte, 12, 3), ('POIREAUX', _poireau, 11, 3), ('PETITS POIS', _pois, 6, 1), ('SALADES', _salade, 6, 3), ('COURGES', _courge, 3, 1), ('OIGNONS', _oignon, 13, 3), ('FÈVES', _feve, 8, 2), ('BETTES', _bette, 6, 2), ('FRAISES', _fraise, 7, 3), ('NAVETS', _navet, 9, 3), ('CHOUX ROUGES', _chour, 4, 2), ('RHUBARBE', _rhubarbe, 3, 1), ('HERBES', _herbe, 7, 3)]
def potager(P, C, piece, pose, une, h, libre_, POSES, zone=(-69, -37.5, -30, 1.5)):
    x0, x1, y0, y1 = zone; r = random.Random(21); cx, cy = (x0+x1)/2, (y0+y1)/2; zs = lambda x, y: h(x, y)
    for n, f, k, rg in LEGUMES:
        def g(F, f=f, k=k, rg=rg): [f(F, -1+(i+.5)*2/k+F.j(.025), (j-(rg-1)/2)*.36+F.j(.02)) for j in range(rg) for i in range(k)]
        [piece('Legumes - %s %d' % (n, v), g, 500+v) for v in (0, 1)]
    def bac(F):         # une planche de culture : bordure de bois, terre bombée
        L, W = 6.3, 1.25
        for q in (-1, 1): [F.bloc((-L/2+(i+.5)*L/3+F.j(.02), q*W/2, .09), (L/3-.02, .055, .3), 'Bois clair', .015, (0, F.j(.012), F.j(.01)), ton=F.ton(.6, .9)) for i in range(3)]; F.bloc((q*L/2, 0, .09), (.055, W-.06, .3), 'Bois clair', .015, ton=F.ton(.6, .9)); [F.poutre((x, q*(W/2+.05), -.2), (x, q*(W/2+.05), .28), .06, .05, 'Bois') for x in (-3.1, -1.05, 1.05, 3.1)]
        nx, ny = 16, 5; F.ajoute([(-L/2+.03+(L-.06)*i/nx, -W/2+.03+(W-.06)*j/ny, .15+.05*math.sin(j/ny*math.pi)+F.j(.012)) for i in range(nx+1) for j in range(ny+1)], [[i*(ny+1)+j, (i+1)*(ny+1)+j, (i+1)*(ny+1)+j+1, i*(ny+1)+j+1] for i in range(nx) for j in range(ny)], 'Terre', [F.ton(.75, 1.05) for _ in range(nx*ny)], True)
    [piece('Planche de culture %d' % k, bac, 520+k) for k in range(3)]; [piece('Etiquette - '+n, lambda F, n=n: (F.poutre((0, 0, -.2), (0, 0, .55), .05, .04, 'Bois clair'), F.bloc((0, -.035, .5), (max(.36, len(n)*.062+.1), .03, .17), 'Bois clair', .012, ton=1.0), texte(F, n, 0, -.0515, .5, .085)), 530) for n, *_ in LEGUMES]
    k = 0; beds = []
    for qx in (0, 1):
        for col in (0, 1):
            for qy in (0, 1):
                for li in range(7):
                    X = (x0+.9+3.15 if qx == 0 else cx+1.35+3.15)+col*(7.05); Y = (y0+1.3 if qy == 0 else cy+1.55)+li*1.98; z = zs(X, Y); a = r.uniform(-.012, .012)
                    pose('Planche de culture %d' % r.randrange(3), X, Y, a, z=z, c='pot'); n = LEGUMES[(k*5+li+col*3) % len(LEGUMES)][0]; [pose('Legumes - %s %d' % (n, r.randrange(2)), X-2.08+i*2.08, Y, a+(math.pi if r.random() < .5 else 0), z=z+.185, c='pot') for i in range(3)]; pose('Etiquette - '+n, X+(3.3 if qx == 0 and col else -3.3 if qx else 3.3), Y-.45, 0, z=z, c='pot'); beds.append((X, Y)); k += 1
    # la croix des allées, le bassin au milieu, la clôture d'osier, la cabane, le compost
    def bassin(F): F.tour([(1.1, -.4), (1.08, .5), (.85, .5), (.85, .1)], 10, 'Pierre', ton=.85); [F.bloc((math.cos(a)*.97, math.sin(a)*.97, .53), (.3, .6, .13), 'Pierre', .045, (0, 0, a), ton=F.ton(.85, 1.1)) for a in [i/10*math.tau for i in range(10)]]; F.tour([(.86, 0), (.86, .02)], 10, 'Eau', (0, 0, .36)); F.poutre((1.25, 0, -.3), (1.25, 0, 1.5), .15, .15); F.poutre((1.25, 0, 1.42), (.35, 0, 1.5), .1, .1); F.poutre((.38, 0, 1.45), (.38, 0, 1.0), .012, .012, 'Tissu', .001); F.tour([(.1, 0), (.14, .22)], 9, 'Bois clair', (.38, 0, .76))
    une('Bassin du potager', cx, cy, bassin); POSES.append((cx, cy, 1.6))
    def plessis(F): [F.poutre((-1+i*.4, 0, -.3), (-1+i*.4+F.j(.02), 0, .98+F.j(.05)), .055, .055, 'Bois') for i in range(6)]; [[F.poutre((-1.02+i*.4, (.035 if (i+k) % 2 else -.035), .1+k*.115), (-.6+i*.4 if i < 4 else 1.02, (-.035 if (i+k) % 2 else .035), .1+k*.115+F.j(.012)), .035, .03, 'Bois clair', .006, ton=F.ton(.6, .95)) for i in range(5)] for k in range(7)]
    piece('Cloture d osier', plessis); trous = [(cx, y1), (x1, cy), (cx, y0)]
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        D = math.dist(a, b); m = round(D/2)
        for i in range(m):
            q = (i+.5)/m; X, Y = a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q
            if any(math.dist((X, Y), t) < 1.5 for t in trous): continue
            pose('Cloture d osier', X, Y, math.atan2(b[1]-a[1], b[0]-a[0]), k=(D/m/2, 1, 1), c='pot')
    def arche(F): [F.poutre((q*1.05, 0, -.4), (q*1.05, 0, 2.3), .14, .14) for q in (-1, 1)]; [F.poutre((-1.25, y, 2.32), (1.25, y, 2.32), .1, .1) for y in (-.12, .12)]; [F.boule((q*(1.05-.0*z), F.j(.08), z), (.17, .14, .15), 'Feuillage', 1, .25, ton=F.ton(.8, 1.15), lisse=False) for q in (-1, 1) for z in (.4, .7, 1, 1.3, 1.6, 1.9, 2.2)]; [F.boule((-1.0+i*.25, F.j(.1), 2.45), (.18, .15, .13), 'Feuillage', 1, .25, ton=F.ton(.8, 1.15), lisse=False) for i in range(9)]; [F.boule((-1.0+i*.17, -.17, 2.4+F.j(.12)), (.045, .035, .045), 'Volet rouge' if i % 2 else 'Tissu', 1, ton=1.2) for i in range(13)]
    piece('Arche fleurie', arche); pose('Arche fleurie', cx, y1, 0, c='pot'); pose('Arche fleurie', x1, cy, math.pi/2, c='pot'); pose('Arche fleurie', cx, y0, 0, c='pot')
    def cabane(F):
        [F.poutre((a*1.05, b*.85, -.3), (a*1.05, b*.85, 1.95 if b < 0 else 2.35), .13, .13) for a in (-1, 1) for b in (-1, 1)]; [F.bloc((-1.0+i*.2, .87, 1.05), (.19, .035, 2.4), 'Bois clair', .01, ton=F.ton(.6, .95)) for i in range(11)]; [[F.bloc((s*1.07, -.75+i*.19, 1.0), (.035, .18, 2.0+.03*i), 'Bois clair', .01, ton=F.ton(.6, .95)) for i in range(9)] for s in (-1, 1)]; [F.bloc((-1.02+i*.29, -.02, 2.32), (.28, 2.3, .05), 'Bois clair', .012, (.22, 0, F.j(.01)), ton=F.ton(.5, .85)) for i in range(8)]
        MUR['outils']['f'] if False else None; F.bloc((0, .55, .82), (1.9, .5, .06), 'Bois clair', .015); [F.poutre((x, .4, 0), (x, .4, .8), .08, .08) for x in (-.85, .85)]; [F.tour([(.06, 0), (.09, .13), (.08, .13)], 9, 'Tuile', (-.7+i*.22, .55+F.j(.08), .853), ton=F.ton(.8, 1.1)) for i in range(7)]; [F.poutre((-.95+i*.12, .75, 0), (-.95+i*.12, .82, 1.6), .035, .035, 'Bois clair') for i in range(3)]; [F.bloc((-.95+i*.12, .81, 1.66), (.12, .05, .16), 'Metal', .008) for i in range(3)]
    def compost(F): [[F.bloc((s*.75, 0, .12+k*.2), (.06, 1.5, .15), 'Bois clair', .012, ton=F.ton(.55, .85)) for k in range(4)] for s in (-1, 1)]; [F.bloc((0, .75, .12+k*.2), (1.5, .06, .15), 'Bois clair', .012, ton=F.ton(.55, .85)) for k in range(4)]; F.boule((0, .05, .3), (.68, .65, .4), 'Terre', 2, .15, ton=.75); [F.boule((F.j(.45), F.j(.4), .62), (.08, .07, .04), m, 1) for m in ('Feuillage', 'Automne', 'Volet rouge', 'Feuillage', 'Chaume', 'Feuillage')]; F.poutre((.2, -.2, .5), (.5, -.5, 1.5), .035, .035, 'Bois clair')
    def brouette(F): F.bloc((0, 0, .5), (.95, .6, .06), 'Bois clair', .015); [F.bloc((0, s*.33, .66), (.95, .04, .3), 'Bois clair', .012, (s*-.25, 0, 0)) for s in (-1, 1)]; F.bloc((.5, 0, .66), (.04, .62, .3), 'Bois clair', .012, (0, .25, 0)); roue(F, .85, 0, .27, .25); [F.poutre((-1.05, s*.27, .55), (.85, s*.13, .3), .06, .05) for s in (-1, 1)]; [F.poutre((-.35, s*.27, .02), (-.3, s*.27, .5), .06, .06) for s in (-1, 1)]; F.boule((0, 0, .62), (.4, .26, .17), 'Terre', 2, .12, ton=.8); [F.boule((F.j(.25), F.j(.15), .8), (.1, .09, .08), m, 1, .1) for m in ('Feuillage', 'Automne', 'Feuillage')]
    piece('Brouette', brouette); piece('Compost', compost)
    une('Cabane du potager', x0+1.6, y1+1.9, cabane, 0); POSES.append((x0+1.6, y1+1.9, 1.6)); [pose('Compost', x0+4.6+i*1.9, y1+1.6, 0, c='pot') for i in range(2)]; POSES.append((x0+5.5, y1+1.6, 2.0)); [pose('Brouette', *q, a, c='pot') for *q, a in ((cx+.1, cy+6, 1.7), (cx-.1, cy-7.5, -1.4), (x1+1.4, cy-3, .5))]
    for i in range(12): X, Y = r.choice(((cx+r.choice((-.7, .7)), r.uniform(y0+2, y1-2)), (r.uniform(x0+2, x1-2), cy+r.choice((-.75, .75))))); n = r.choice(('corbeille', 'arrosoir', 'seau', 'citrouille', 'sac ouvert', 'cagette vide', 'panier de pain')); pose_objet(piece, pose, n, X, Y, r.uniform(0, 6), 'pot')
    ep = [(cx-8, cy+8.2), (cx+8, cy-8.2)]; return ep, Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
FAITS = set()
def pose_objet(piece, pose, n, x, y, a, c='dec', src=SOL, k=1):
    nom = 'Objet - '+n
    if nom not in FAITS: FAITS.add(nom); piece(nom, lambda F: src[n]['f'](F, random.Random(4)))
    return pose(nom, x, y, a, c=c, k=k)
# ============================================================ les arrière-cours, les bords de rue, la place
def bois_couvert(F): [[F.rond((-.95+i*.2+(k % 2)*.1, -.35, .12+k*.17), (-.95+i*.2+(k % 2)*.1, .35, .12+k*.17), F.r.uniform(.08, .095), n=7, mat='Bois clair', ton=F.ton(.55, .95)) for i in range(10-(k % 2))] for k in range(6)]; [F.poutre((a*1.12, b*.38, -.3), (a*1.12, b*.38, 1.35+.2*(b > 0)), .1, .1) for a in (-1, 1) for b in (-1, 1)]; [F.bloc((-1.15+i*.255, 0, 1.52), (.25, 1.15, .045), 'Bois clair', .01, (.25, 0, F.j(.012)), ton=F.ton(.5, .85)) for i in range(10)]
def poulailler(F):
    [F.poutre((a*.8, b*.6, -.3), (a*.8, b*.6, .7), .11, .11) for a in (-1, 1) for b in (-1, 1)]; F.bloc((0, 0, .72), (1.8, 1.4, .07), 'Bois clair', .015); [[F.bloc((-.75+i*.215, s*.62, 1.15), (.205, .035, .8), 'Bois clair', .01, ton=F.ton(.6, .95)) for i in range(8) if not (s < 0 and i in (3, 4))] for s in (-1, 1)]; [[F.bloc((s*.84, -.5+i*.2, 1.2), (.035, .19, .9), 'Bois clair', .01, ton=F.ton(.6, .95)) for i in range(6)] for s in (-1, 1)]
    F.ecailles(-1.0, 1.0, 1.3, 1.55, .5, 'Bois clair', o=.15, tx=.3, ty=.35); F.bloc((0, -1.05, .38), (.35, 1.05, .035), 'Bois clair', .008, (.68, 0, 0)); [F.bloc((0, -.72-i*.17, .66-.137*i), (.34, .03, .03), 'Bois', .004) for i in range(5)]; [F.boule((F.j(.3), F.j(.3), .77), (.18, .15, .03), 'Ble', 1, .3, lisse=False) for _ in range(5)]
def clapier(F): [F.poutre((a*.8, b*.28, -.2), (a*.8, b*.28, 1.35), .09, .09) for a in (-1, 1) for b in (-1, 1)]; [F.bloc((0, 0, z), (1.65, .62, .05), 'Bois clair', .01) for z in (.35, .85, 1.36)]; F.bloc((0, .28, .85), (1.6, .03, 1.0), 'Bois clair', .005, ton=.75); [[F.poutre((-.7+i*.1, -.29, z), (-.7+i*.1, -.29, z+.44), .012, .012, 'Bois', .001) for i in range(15)] for z in (.38, .88)]; [F.boule((x, 0, z), (.15, .1, .09), 'Tissu', 1, ton=t) for x, z, t in ((-.35, .47, 1.15), (.3, .97, .7), (.4, .47, .9))]; [F.poutre((x+.12, s*.03, z+.06), (x+.09, s*.05, z+.2), .025, .015, 'Tissu', .004, ton=t) for x, z, t in ((-.35, .47, 1.15), (.3, .97, .7), (.4, .47, .9)) for s in (-1, 1)]
def ruches(F): F.bloc((0, 0, .42), (2.3, .55, .06), 'Bois clair', .015); [F.poutre((x, y, -.2), (x, y, .4), .08, .08) for x in (-1, 1) for y in (-.2, .2)]; [[F.tour([(a, 0), (b, .11)], 12, 'Ble', (x, 0, .455+i*.1), ton=.85+.1*(i % 2)) for i, (a, b) in enumerate(((.25, .26), (.265, .25), (.25, .21), (.21, .15), (.15, .07), (.07, .02)))] for x in (-.75, 0, .75)]; [F.bloc((x, -.262, .5), (.08, .03, .045), 'Creux', .003) for x in (-.75, 0, .75)]
def table_dehors(F): [F.bloc((0, -.3+i*.2, .75), (1.9+F.j(.03), .19, .06), 'Bois clair', .02, ton=F.ton(.65, .95)) for i in range(4)]; [F.bloc((x, 0, .35), (.12, .7, .72), 'Bois', .02) for x in (-.7, .7)]; _banc(F, 0, -.85, 0, 1.8); _banc(F, 0, .85, 0, 1.8); F.tour([(.05, 0), (.09, .1), (.05, .2), (.06, .24)], 9, 'Tuile', (.3, .05, .782)); [F.tour([(.05, 0), (.058, .12)], 8, 'Bois clair', (x, y, .782)) for x, y in ((-.5, .15), (.05, -.2), (-.2, .1))]; F.tour([(.1, 0), (.16, .1), (.14, .1), (.08, .03)], 11, 'Ble', (-.05, .12, .782)) if False else None
def abreuvoir(F): F.rond((-.95, 0, .35), (.95, 0, .35), .3, n=10, mat='Bois clair', ton=.7); F.bloc((0, 0, .57), (1.7, .4, .1), 'Eau', .01); [F.bloc((s*.7, 0, .06), (.16, .75, .2), 'Bois', .02) for s in (-1, 1)]
def meule_foin(F): F.tour([(1.05, -.05), (1.2, .5), (1.05, 1.2), (.6, 1.9), (.12, 2.35)], 16, 'Ble', ton=[F.ton(.78, 1.05) for _ in range(66)], etoile=.05); F.poutre((0, 0, 2.2), (.03, 0, 2.8), .07, .07); [F.boule((math.cos(a)*1.2, math.sin(a)*1.2, .06), (.3, .24, .08), 'Ble', 1, .3, ton=F.ton(.8, 1), lisse=False) for a in (.4, 1.9, 3.1, 4.6, 5.6)]; F.poutre((1.05, -.6, 0), (.75, -.35, 1.6), .04, .04, 'Bois clair')
def bac_fleurs(F):
    """un demi-tonneau plein de terre, du thym, de la sauge, quelques fleurs des champs"""
    import objets as O, objets2 as O2; r = F.r; O2.tonneau_ouvert(F, .36, .42, (.12, .08, .05), 'gris'); c = r.choice(('#75804f', '#83896a', '#6b7a48')); fl = r.choice(('#cbbfa0', '#a593a5', '#b98a5a'))
    for i in range(90): a = r.uniform(0, math.tau); q = math.sqrt(r.random())*.3; b = r.uniform(0, math.tau); O.feuille(F, (math.cos(a)*q, math.sin(a)*q, .4+r.uniform(-.02, .14)), (math.cos(b)*.7+math.cos(a)*.4, math.sin(b)*.7+math.sin(a)*.4, r.uniform(.3, 1.1)), r.uniform(.12, .22), r.uniform(.04, .08), O.nu(F, c, .72, 1.2))
    for i in range(14): a = r.uniform(0, math.tau); q = math.sqrt(r.random())*.3; p = (math.cos(a)*q*1.1, math.sin(a)*q*1.1, r.uniform(.58, .78)); F.tube([(p[0]*.9, p[1]*.9, .4), p], .005, 'Mat', O.nu(F, c), 4); O.fleur(F, p, .035, O.nu(F, fl), 6)
def banc_rue(F):
    """un tronc fendu en deux sur deux billots"""
    import objets as O
    F.bloc((0, 0, .47), (1.7, .38, .11), 'Bois peint', .04, (0, F.j(.012), 0), ton=O.nu(F, '#8f7354')); [F.tour([(.16, 0), (.14, .2), (.15, .42)], 10, 'Bois peint', (s*.55, 0, 0), ton=O.nu(F, '#6b5642')) for s in (-1, 1)]
def carre_herbes(F): [F.bloc((0, s*.62, .1), (1.5, .06, .28), 'Bois clair', .012, ton=F.ton(.6, .9)) for s in (-1, 1)]; [F.bloc((s*.76, 0, .1), (.06, 1.3, .28), 'Bois clair', .012, ton=F.ton(.6, .9)) for s in (-1, 1)]; F.bloc((0, 0, .1), (1.46, 1.18, .2), 'Terre', .02, ton=.8); [_herbe_h(F, -.5+i*.33, -.4+j*.4) for i in range(4) for j in range(3)]
def _herbe_h(F, x, y):
    with F.dans(T((0, 0, .19))): _herbe(F, x, y)
def pierres_tas(F): [F.bloc((F.j(.5), F.j(.4), .12+.16*(i//5)), (F.r.uniform(.25, .45), F.r.uniform(.22, .35), F.r.uniform(.2, .3)), 'Pierre', .06, (F.j(.3), F.j(.3), F.r.uniform(0, 3)), ton=F.ton(.78, 1.12)) for i in range(11)]
def poulies(F): pass
def eau_pluie(F): _tonneau(F, 0, 0, 0, .42, 1.05); F.tour([(.33, 0), (.33, .015)], 10, 'Eau', (0, 0, 1.0)); F.tour([(.1, 0), (.14, .22)], 9, 'Bois clair', (.62, .1, 0))
def tonnelle(F):
    """une treille : quatre perches tordues, des lattes, une vieille vigne"""
    import objets as O; from facades import pan
    r = F.r; [pan(F, (a*1.1, b*.6, -.4), (a*1.1+F.j(.05), b*.6+F.j(.05), 2.2), .11, .11, 'gris') for a in (-1, 1) for b in (-1, 1)]; [pan(F, (-1.35, y, 2.2), (1.35, y, 2.2), .09, .09, 'gris') for y in (-.6, .6)]; [pan(F, (-1.2+i*.4, -.8, 2.28), (-1.2+i*.4+F.j(.04), .8, 2.28), .05, .05, 'miel') for i in range(7)]
    for a, b in ((-1, 1), (1, 1), (1, -1)): F.tube([(a*1.1, b*.6-.1, -.1), (a*1.16, b*.6-.08, .8), (a*1.02, b*.6-.1, 1.6), (a*.9, b*.45, 2.3), (a*.2, 0, 2.36)], [.04, .034, .028, .02, .01], 'Bois peint', O.nu(F, '#6b5642'), 6, 2)
    for i in range(330): x, y, z = (r.uniform(-1.3, 1.3), r.uniform(-.8, .8), 2.33+r.uniform(-.12, .1)) if i % 3 else (r.choice((-1, 1))*1.1+F.j(.16), .6+F.j(.16), r.uniform(.4, 2.2)); a = r.uniform(0, math.tau); O.feuille(F, (x, y, z), (math.cos(a), math.sin(a), r.uniform(-.7, .3)), r.uniform(.11, .18), r.uniform(.08, .13), O.nu(F, '#6f7f4a', .72, 1.2))
    for x, y in ((-.7, -.2), (0, .3), (.6, -.1), (.2, -.5)): [F.boule((x+F.j(.05), y+F.j(.05), 2.2-k*.03), .028, 'Mat', 1, ton=O.nu(F, '#5f4a63')) for k in range(9)]
    with F.dans(T((0, .35, 0))): banc_rue(F)
def meule_dehors(F): __import__('autour')._meulon(F)
COURS = {'Bois couvert':(bois_couvert, 1.35), 'Poulailler':(poulailler, 1.7), 'Clapier':(clapier, 1.0), 'Ruches':(ruches, 1.3), 'Table dehors':(table_dehors, 1.45), 'Abreuvoir':(abreuvoir, 1.1), 'Meule de foin':(meule_dehors, 1.6), 'Bac a fleurs':(bac_fleurs, .7), 'Banc de rue':(banc_rue, .9), 'Carre d herbes':(carre_herbes, 1.1), 'Tas de pierres':(pierres_tas, .8), 'Eau de pluie':(eau_pluie, .7), 'Tonnelle':(tonnelle, 1.5)}
GOUTS = dict(ferme=('Poulailler', 'Meule de foin', 'Abreuvoir', 'Clapier', 'Bois couvert'), grange=('Meule de foin', 'Meule de foin', 'Meule de foin'), ecurie=('Abreuvoir', 'Meule de foin', 'Eau de pluie'), taverne=('Table dehors', 'Table dehors', 'Tonnelle', 'Bois couvert', 'Table dehors'), herboristerie=('Carre d herbes', 'Carre d herbes', 'Carre d herbes', 'Bac a fleurs', 'Ruches'), m5=('Ruches', 'Ruches', 'Carre d herbes', 'Bac a fleurs'), odette=('Bac a fleurs', 'Carre d herbes', 'Banc de rue'), forge=('Bois couvert', 'Eau de pluie', 'Tas de pierres'), eglise=('Bac a fleurs', 'Banc de rue', 'Bac a fleurs', 'Banc de rue'), mairie=('Bac a fleurs', 'Bac a fleurs', 'Banc de rue', 'Bac a fleurs'), basile=('Carre d herbes', 'Poulailler', 'Eau de pluie', 'Clapier'))
def cours(P, piece, pose, une, libre, r):
    n = 0
    for b in P['lieux']:
        g = GOUTS.get(b['id'], ('Bois couvert', 'Bac a fleurs', 'Banc de rue', 'Eau de pluie', r.choice(('Clapier', 'Poulailler', 'Carre d herbes', 'Table dehors', 'Tonnelle', 'Carre d herbes'))))
        for q in g:
            ra = COURS[q][1]; dev = q in ('Bac a fleurs', 'Banc de rue', 'Table dehors'); x, y = r.uniform(-.5, .5)*b['w'], (-b['d']/2-1.1-ra if dev else b['d']/2+.5+ra); v = b['M'] @ Vector((x, y, 0)); k = libre(v.x, v.y, ra, True, 260)
            if k: pose('Cour - '+q, k[0], k[1], math.radians(b['a'])+(0 if dev else math.pi)+r.uniform(-.12, .12)); n += 1
    print('arrière-cours et devants :', n)
def place_lanternes(P, PL, piece, pose, une, h, libre, POSES, C):
    """huit mâts, des guirlandes de lampions au-dessus de la place, des étals, des bancs, des bacs à fleurs"""
    def mat(F): F.bloc((0, 0, .15), (.62, .62, .5), 'Pierre', .07); F.poutre((0, 0, .2), (0, 0, 4.7), .17, .17); F.boule((0, 0, 4.78), .13, 'Volet rouge', 1); F.tour([(.42, .4), (.5, .72), (.45, .72)], 9, 'Bois clair', ton=.75) if False else None
    import objets as O, objets4 as Q; from facades import pan, nu, C as CO
    def mat(F):      # un tronc planté, calé par des pierres, avec sa fourche
        F.tube([(0, 0, -.5), (.05, .02, 1.3), (-.04, .0, 3.1), (0, 0, 4.7)], [.13, .115, .1, .085], 'Bois peint', nu(F, '#7a6249'), 10, 3); [F.tube([(0, 0, 4.4), (s*.12, 0, 4.66), (s*.16, 0, 4.92)], [.05, .042, .03], 'Bois peint', nu(F, '#7a6249'), 7) for s in (-1, 1)]; [F.bloc((math.cos(a)*.3, math.sin(a)*.3, .08), (.24, .3, .3), 'Pierre peinte', .05, (F.j(.2), F.j(.2), a), ton=nu(F, ('#a99a82', '#8c8375', '#b9ab92')[k % 3])) for k, a in enumerate([k/7*math.tau for k in range(7)])]
    def lanterne_place(k):
        def f(F): O.lanterne(F, .3, .1, .05, 'fer')
        return f
    piece('Mat de la place', mat); [piece('Lanterne de la place %d' % k, lanterne_place(k), 640+k) for k in range(5)]; M = []; [piece('Cour - '+k, f, 560+i) for i, (k, (f, _)) in enumerate(COURS.items())]
    for i in range(8): a = i/8*math.tau+.39; x, y = 0+math.cos(a)*11.2, 2+math.sin(a)*9.2; k = libre(x, y, .5, False, 200) or (x, y); pose('Mat de la place', k[0], k[1], a); POSES.append((k[0], k[1], .4)); M.append((k[0], k[1], h(*k)+4.62))
    F = Forme('Cordes des lanternes'); F.peint = F.terre = True; nb = 0          # le village des lanternes : de simples cordes de chanvre, et de vraies lanternes de fer et de corne
    for i, j, fl in [(i, (i+1) % 8, .5) for i in range(8)]+[(0, 4, 1.0), (2, 6, .9)]:
        a, b = Vector(M[i]), Vector(M[j]); L_ = (b-a).length; n = max(6, round(L_/.9)); f = lambda t: a.lerp(b, t)-Vector((0, 0, fl*4*t*(1-t))); F.tube([f(k/n) for k in range(n+1)], .014, 'Tissu peint', nu(F, '#a08c68'), 5); m = max(1, round(L_/3.4))
        for k in range(1, m+1): q = f((k-.5)/m); pose('Lanterne de la place %d' % (nb % 5), q.x, q.y, nb*1.7, z=q.z); nb += 1
    F.objet(C['dec'])
    def etal(m, pl, toit):
        def f(F):
            [pan(F, (a*1.05, b*.6, -.3), (a*1.05+F.j(.04), b*.6, 2.35 if b < 0 else 2.0), .09, .09, 'chene') for a in (-1, 1) for b in (-1, 1)]; [pan(F, (-1.2, b*.6, z), (1.2, b*.6, z), .08, .08, 'chene') for b, z in ((-1, 2.32), (1, 1.98))]; [F.bloc((0, -.5+i*.25, .86), (2.15+F.j(.05), .24, .05), 'Bois peint', .015, (0, F.j(.006), 0), ton=nu(F, '#8f7354', .76, 1.12)) for i in range(5)]; [F.poutre((x+F.j(.03), y, 0), (x, y*.8, .84), .08, .08, 'Bois peint', .015, ton=nu(F, '#6a5644')) for x in (-.9, .9) for y in (-.45, .45)]
            if toit == 'toile': n = 24; F.nappe(lambda s, t: (-1.28+2.56*s, -.92+1.75*t, 2.5-.0*t-.38*max(0, t-.35)-.3*max(0, .35-t)-.06*math.sin(s*math.pi)*(1+.4*math.sin(t*5))), n, 8, 'Tissu peint', lambda s, t: nu(F, m, .93, 1.04)); F.nappe(lambda s, t: (-1.28+2.56*s, -.93-.01*t, 2.39-t*(.15+.03*math.sin(s*22))-.06*math.sin(s*math.pi)), n, 2, 'Tissu peint', nu(F, m, .84, .94))
            else:
                x = -1.3
                while x < 1.3: w = F.r.uniform(.17, .3); F.bloc((x+w/2, -.03, 2.27+F.j(.008)), (w-.012, 1.85, .035), 'Bois peint', .01, (-.27, F.j(.02), 0), ton=nu(F, m, .76, 1.12)); x += w
            for i in range(4): x = -.78+i*.52; F.bloc((x, -.1, .97), (.46, .66, .16), 'Bois peint', .015, (.12, 0, 0), ton=nu(F, '#7a6249')); [F.boule((x-.14+.14*(k % 3)+F.j(.01), -.32+.15*(k//3), 1.085-.018*(k//3)+.02), (.065, .065, .06), 'Mat', 1, .1, ton=nu(F, pl[i], .8, 1.15)) for k in range(12)]
            with F.dans(Matrix.Translation((-.5, .98, 0))): O.panier(F, .24, .26, True, 'miel'); [F.boule((F.j(.12), F.j(.12), .2+F.j(.02)), (.07, .07, .065), 'Mat', 1, .1, ton=nu(F, pl[0], .8, 1.15)) for _ in range(7)]
            with F.dans(Matrix.Translation((.5, .98, 0))): O.tonneau(F, .22, .55, 'gris')
        return f
    for i, (m, pl, t) in enumerate((('#cdbd9a', ('#a5553c', '#7d8a5c', '#b5743a', '#c2a35f'), 'toile'), ('#8a7a64', ('#cbb68e', '#a8743f', '#d2c4a4', '#94593f'), 'planches'), ('#b9a27c', ('#8a7590', '#7d8a5c', '#a5553c', '#94704a'), 'toile'), ('#7a6249', ('#b5743a', '#b5743a', '#7d8a5c', '#a5553c'), 'planches'), ('#c9bfa8', ('#c2a35f', '#a8743f', '#d2c4a4', '#94593f'), 'toile'))): piece('Etal %d' % i, etal(m, pl, t), 580+i)
    for i, (x, y) in enumerate(((-9.5, 8.5), (-3.5, -7), (4.5, -7), (10.5, -4.5), (-10.5, -4.5))):
        k = libre(x, y, 1.6, False, 300)
        if k: pose('Etal %d' % i, k[0], k[1], math.atan2(2-k[1], -k[0])+math.pi/2); POSES.append((k[0], k[1], 1.4))
    for i in range(6):
        a = i/6*math.tau+.2; k = libre(math.cos(a)*4.6, 2+math.sin(a)*4.4, .95, False, 160)
        if k: pose('Cour - Banc de rue' if i % 2 else 'Cour - Bac a fleurs', k[0], k[1], a+math.pi/2+(math.pi if i % 2 else 0)); POSES.append((k[0], k[1], .8))
def rues_meublees(P, pose, libre, r):
    n = 0
    for v in P['voies']:
        if v['type'] == 'escalier' or v.get('secret'): continue
        l = LineString([p[:2] for p in v['c']]); s = 7; k = 0
        while s < l.length-4:
            a, b = l.interpolate(s), l.interpolate(s+.3); d = math.atan2(b.y-a.y, b.x-a.x); c = 1 if k % 2 else -1; o = v['w']/2+.15; x, y = a.x-math.sin(d)*o*c, a.y+math.cos(d)*o*c
            q = 'Lanterne sur poteau' if k % 2 == 0 else r.choice(('Cour - Bac a fleurs', 'Cour - Banc de rue', 'Cour - Bac a fleurs', 'Cour - Eau de pluie')); p = libre(x, y, .62 if k % 2 == 0 else .8, True, 90)
            if p: pose(q, p[0], p[1], d-math.pi/2*c if k % 2 == 0 else d+(math.pi if c < 0 else 0)); n += 1
            s += 6.5; k += 1
    print('bords de rue :', n)
def foret_sol(P, piece, pose, foret, eau, interdits, cercles, h, r):
    """troncs couchés, souches, rochers moussus entre les arbres"""
    for n, f in (('Tronc couche', tronc_couche), ('Souche', souche), ('Rocher moussu', rocher_moussu)): [piece('%s %d' % (n, k), f, 600+k) for k in (0, 1)]
    no = prep(interdits); q = [(r.uniform(-90, 90), r.uniform(-90, 90)) for _ in range(2600)]; m = 0
    for (x, y), (z, d) in zip(q, eau(q)):
        t = r.choice(('Tronc couche', 'Souche', 'Rocher moussu', 'Rocher moussu', 'Souche')); ra = {'Tronc couche':1.5, 'Souche':.7, 'Rocher moussu':.95}[t]; fo = foret(x, y)
        if abs(d) < 6.5 or r.random() > (.5 if fo > .33 else .07) or no.intersects(Point(x, y).buffer(ra)) or any((x-a)**2+(y-b)**2 < (ra+c)**2 for a, b, c in cercles): continue
        pose('%s %d' % (t, r.randrange(2)), x, y, r.uniform(0, 6), k=r.uniform(.7, 1.25), c='her'); cercles.append((x, y, ra)); m += 1
        if m > 230: break
    print('sous-bois, gros morceaux :', m)
def exporter_semis(chemin):
    with open(chemin, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(('modele', 'x_cm', 'y_cm', 'z_cm', 'rotation_degres', 'echelle'))
        for n, pts in SEMIS.items():
            for x, y, z, a, k in pts: w.writerow((n, round(x*100), round(-y*100), round(z*100), round(-math.degrees(a)), round(k, 2)))

def nettoyer(C):
    """enlève tout ce qui, posé au hasard, toucherait une maison, un escalier ou une tombe"""
    from mathutils.bvhtree import BVHTree
    def lot(o): M = o.matrix_basis if o.parent is None else o.parent.matrix_basis @ o.matrix_local; v = [M @ x.co for x in o.data.vertices]; return BVHTree.FromPolygons(v, [tuple(p.vertices) for p in o.data.polygons]), [min(x[i] for x in v) for i in range(3)], [max(x[i] for x in v) for i in range(3)]
    dur = [lot(o) for k in ('bat', 'toit', 'por', 'rue') for o in C[k].objects if o.type == 'MESH']+[lot(o) for o in C['dec'].objects if o.name.startswith(('Tombe', 'Muret', 'Fontaine', 'Lavoir'))]; n = 0; parti = []
    for k in ('dec', 'her'):
        for o in list(C[k].objects):
            if not o.name.startswith(('Cour - ', 'Lanterne sur poteau', 'Dehors - ', 'Pied de mur - pierre', 'Tonneaux et caisses', 'Etal')): continue
            b = lot(o)
            if any(all(b[1][i] <= d[2][i] and d[1][i] <= b[2][i] for i in range(3)) and b[0].overlap(d[0]) for d in dur): parti.append((o.location.x, o.location.y)); bpy.data.objects.remove(o); n += 1
    print('objets mal placés enlevés :', n); return parti
