"""Construit le village de Brumeval à partir du plan (plan.js) et écrit « Brumeval village.blend » et « .glb »."""
import bpy, json, math, random, subprocess, sys, time
from mathutils import Vector, Matrix, noise
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep
import formes, batiments, interieurs, dehors, nature, autour, animaux_dehors as betes
from formes import Forme, matiere
from batiments import T, R, FAIRE, ordinaire, tonneau, caisse, banc, lanterne, roue
t0 = time.time(); node = lambda q: json.loads(subprocess.run(['node', 'hauteurs.js'], input=json.dumps(q), capture_output=True, text=True, check=True).stdout)
P = node({'plan':1}); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; rnd = random.Random(3)
def coll(n): c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
C = {k:coll(n) for k, n in dict(sol='01 Terrain', bat='02 Batiments', bat2='02e Pied des murs', toit='02b Toits', int='02c Interieurs', por='02d Portes', rue='03 Pont et marches', pav='03b Paves', pot='04b Potager', dec='04 Decor', arb='05 Arbres', her='06 Herbes et cultures', ani='09 Animaux', rep='07 Reperes (ne pas exporter)').items()}
L = {b['id']:b for b in P['lieux']}; PL = P['place']

# ---------------------------------------------------------------- le sol et les rues : UNE seule peau, donc rien ne peut scintiller
def bord(poly, amp=.13, pas=.6):
    def anneau(r):
        l = LineString(r.coords); n = max(8, int(l.length/pas)); o = []
        for i in range(n): p = l.interpolate(i/n, True); q = Vector((p.x*.55, p.y*.55, 4)); o.append((p.x+amp*noise.noise(q)*2, p.y+amp*noise.noise(q+Vector((9, 9, 9)))*2))
        return o
    return Polygon(anneau(poly.exterior), [anneau(i) for i in poly.interiors if Polygon(i).area > 1.2])
rues = [LineString([p[:2] for p in v['c']]).buffer(v['w']/2, cap_style=1) for v in P['voies']]
cour = Polygon([(-.4, -20.3), (13.4, -20.3), (13.4, -31), (7.6, -31), (7.2, -38.6), (-.4, -38.6)])
rues = unary_union(rues+[box(PL['x0'], PL['y0'], PL['x1'], PL['y1']).buffer(.3), cour, LineString([(-17, 46), (-12, 41)]).buffer(1)]).buffer(.5).buffer(-.5).intersection(box(-91, -91, 91, 91))
batp = {b['id']:Polygon([(b['x']+b['u'][0]*b['w']/2*i+b['f'][0]*b['d']/2*j, b['y']+b['u'][1]*b['w']/2*i+b['f'][1]*b['d']/2*j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) for b in P['lieux']}; pied = unary_union(list(batp.values())).buffer(.7)
rues = unary_union([rues, pied]).buffer(.35).buffer(-.35); rues = [bord(g) for g in (rues.geoms if hasattr(rues, 'geoms') else [rues])]; champ = bord(Polygon([(-24, -64), (20, -61.5), (25, -68), (23, -84), (-20, -86), (-28, -76)]), .3)
potager = bord(Polygon([(-69, -30), (-37.5, -30), (-37.5, 1.5), (-69, 1.5)]), .1); lav = bord(Polygon([(-26.4, -16), (-23.2, -16), (-23.2, -25), (-26.4, -25)]), .1)
# sous une maison creuse, le sol s'arrête dans l'épaisseur des murs : sinon la colline ressort dans la pièce
def loc(b, l): return Polygon([(b['x']+b['u'][0]*x-b['f'][0]*y, b['y']+b['u'][1]*x-b['f'][1]*y) for x, y in l])
def rec(b, x0, x1, y0, y1): return loc(b, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
def creux(b):
    w, d, i = b['w'], b['d'], b['id']; c = lambda x, y, r, n=8, a=math.pi/8: loc(b, [(x+math.cos(a+k/n*math.tau)*r, y+math.sin(a+k/n*math.tau)*r) for k in range(n)])
    if i == 'eglise': return unary_union([rec(b, -w/2, w/2, -d/2+5.0, d/2), rec(b, -2.65, 2.65, -d/2+.1, -d/2+6), rec(b, -8.05, -4.9, -5.0, 4.8)])
    if i == 'alchimiste': return c(0, 0, 5.72)
    if i == 'sage': return unary_union([rec(b, -w/2, w/2, -d/2, d/2), c(-w/2-1.75, 1.6, 2.02, 16, 0)])
    if i == 'ferme': return unary_union([rec(b, -w/2, .1, -d/2, d/2), rec(b, 0, w/2, -d/2+1, d/2)])
    if i == 'pisteur': return rec(b, -(w-.5)/2, (w-.5)/2, .6-(d-1.4)/2, .6+(d-1.4)/2)
    return rec(b, -w/2, w/2, -d/2, d/2)
vide = unary_union([Point(-52, 46.5).buffer(1.2, 8)]+[creux(b).buffer(.01) for b in P['lieux'] if b['id'] not in ('halle', 'scierie', 'bois', 'citerne')]).buffer(-.17, join_style=2); vides = [g for g in vide.geoms]
lignes = [r for g in rues+[champ, potager, lav]+vides for r in [g.exterior]+list(g.interiors)]; barre = unary_union(lignes).buffer(.3); pb = prep(barre)
pts, are = [], []
for r in lignes:
    k = len(pts); c = list(r.coords)[:-1]; pts += [Vector(p[:2]) for p in c]; are += [(k+i, k+(i+1) % len(c)) for i in range(len(c))]
def fin(x, y): return -60 < x < 66 and -58 < y < 68
y = -92.
while y <= 92.01:
    x = -92.
    while x <= 92.01:
        f = fin(x, y); b = abs(x) > 91.9 or abs(y) > 91.9; q = Vector((x, y) if b else (x+rnd.uniform(-.2, .2), y+rnd.uniform(-.2, .2)))
        if (f or (round((x+92)/.8) % 2 == 0 and round((y+92)/.8) % 2 == 0)) and not pb.contains(Point(q)): pts.append(q)
        x += .8
    y += .8
vs, _, fs, *_ = delaunay_2d_cdt(pts, are, [], 0, 1e-4); hs = node({'pts':[[round(v.x, 4), round(v.y, 4)] for v in vs]})
R_, CH, PO, LA = [[prep(g) for g in l] for l in (rues, [champ], [potager], [lav])]; F = Forme('Terrain')
Z = [h[0]+.05*noise.noise(Vector((v.x*.5, v.y*.5, 0))) for v, h in zip(vs, hs)]
for nm in ('Herbe', 'Terre battue', 'Terre', 'Berge'): F.mats.append(nm)
F.v = [Vector((v.x, v.y, z)) for v, z in zip(vs, Z)]
mur = prep(unary_union(list(batp.values())).buffer(.55)); dessous = prep(vide); batp = list(batp.values())
for f in fs:
    c = sum((vs[i] for i in f), Vector((0, 0)))/len(f); p = Point(c); d = sum(abs(hs[i][1]) for i in f)/len(f); n = noise.noise(Vector((c.x*.07, c.y*.07, 1)))*.34+noise.noise(Vector((c.x*.45, c.y*.45, 7)))*.14; z = sum(Z[i] for i in f)/len(f)
    if dessous.contains(p): continue                     # rien sous les maisons : moins de polygones
    if any(g.contains(p) for g in R_): m, t = 1, (1.02+n*.6,)*3
    elif any(g.contains(p) for g in CH+PO+LA): m, t = 2, (.95+n,)*3
    elif d < 5.3 or z < 1.9: m, t = 3, (.95+n,)*3
    else: m = 0; t = (1+n+.12*max(0, -n), 1+n*.8, .95+n*.5)
    if m == 1 and mur.contains(p): t = (.88+n*.5, .87+n*.5, .82+n*.5)
    F.f.append((list(f), m, t, True))
sol = F.objet(C['sol']); bvh = BVHTree.FromObject(sol, bpy.context.evaluated_depsgraph_get()); solb = BVHTree.FromPolygons(F.v, [f[0] for f in F.f])
def h(x, y): r = solb.ray_cast(Vector((x, y, 200)), Vector((0, 0, -1))); return r[0].z if r[0] else hnode(x, y)
def hnode(x, y): return node({'pts':[[x, y]]})[0][0]
print('terrain', len(F.f), 'faces', round(time.time()-t0), 's')
F = Forme('Riviere'); riv = P['riv']; n = len(riv)
for i, p in enumerate(riv):
    a, b = riv[max(0, i-1)], riv[min(n-1, i+1)]; d = Vector((b[0]-a[0], b[1]-a[1])).normalized(); F.v += [Vector((p[0]-d.y*q, p[1]+d.x*q, p[2])) for q in (-6.2, -2, 2, 6.2)]
F.mats.append('Eau'); F.f = [([4*i+j, 4*i+j+1, 4*i+5+j, 4*i+4+j], 0, 1, True) for i in range(n-1) for j in range(3) if max(abs(riv[i][0]), abs(riv[i+1][0])) < 96]; F.objet(C['sol'])

# ---------------------------------------------------------------- les bâtiments
def dans(b, x, y, m=0): X, Y = x-b['x'], y-b['y']; return abs(X*b['u'][0]+Y*b['u'][1]) < b['w']/2+m and abs(X*b['f'][0]+Y*b['f'][1]) < b['d']/2+m
def monde(b, x, y): return b['x']+b['u'][0]*x-b['f'][0]*y, b['y']+b['u'][1]*x-b['f'][1]*y
for b in P['lieux']:
    for k, q in (('colle_g', -1), ('colle_d', 1)):
        t = [monde(b, q*(b['w']/2+.2), y*b['d']) for y in (-.38, 0, .38)]; b[k] = sum(any(dans(o, *p, .02) for p in t) for o in P['lieux'] if o is not b) > 0 and sum(any(dans(o, *p, .02) for o in P['lieux'] if o is not b) for p in t) >= 2
    dv = [h(*monde(b, x, -b['d']/2-1.5)) for x in (-1.6, 0, 1.6)]; b['h'] = max(b['h'], sum(dv)/3+.12) if b['id'] not in ('halle',) else sum(dv)/3-.02; b['bas'] = b['h']-sum(dv)/3
L['odette']['h'] += .14; L['odette']['bas'] += .14
for i in ('moulin',): L[i]['roue'] = .75-L[i]['h']+1.35
L['scierie']['h'] = L['moulin']['h']; noms = {}; PORTES = []; SUIVI = {}; import assise; assise.relever(P, lambda x, y: (lambda r: r[0].z if r[0] else float('nan'))(solb.ray_cast(Vector((x, y, 200)), Vector((0, 0, -1)))), monde)
import os, gc; TOUT = os.environ.get('INT') == '1'; OUVERTS = ('halle', 'bois', 'scierie', 'citerne')      # les bâtiments sans murs : ce qu'il y a dedans se voit de la rue
for b in P['lieux']:
    if b['cat'] == 'maison': b['nom'] = 'Maison '+b['id'][1]
    b['bas'] = max(-.05, b['bas']); (FAIRE.get(b['id']) or ordinaire)(b); gc.collect()      # un premier passage pour connaître la hauteur de chacun
for b in P['lieux']:
    for c, q in (('g', -1), ('d', 1)):
        v = [o for o in P['lieux'] if o is not b and dans(o, *monde(b, q*(b['w']/2+.2), 0), .02)]
        if v and 'top' in b and b[('colle_g', 'colle_d')[q > 0]]: o = v[0]; b['libre_'+c] = b['h']+b['top']+b['rise']-(o['h']+o.get('top', 3.4)+o.get('rise', 3.4))
json.dump([{k:v for k, v in b.items() if isinstance(v, (int, float, str, bool)) or k in ('f', 'u')} for b in P['lieux']], open('sortie/lieux.json', 'w'), ensure_ascii=False)      # la place exacte de chaque maison, pour maisons.py
for b in P['lieux']:
    F = (FAIRE.get(b['id']) or ordinaire)(b); SUIVI_N = assise.asseoir(F, b); F.nom = b['nom'].replace('’', "'")
    if TOUT or b['id'] in OUVERTS: lum, PI = interieurs.meubler(b, F.I) if getattr(F, 'I', None) else ([], [])
    else: lum, PI = [], []; F.I = None          # le dedans est dans son propre fichier : maisons.py
    b['pieces'] = PI
    SUIVI[F.nom] = [(k_, f0, f1) for k_, _, _, f0, f1 in F.objs]
    o = F.objet(C['bat'], (b['x'], b['y'], b['h']), math.radians(b['a'])); o['role'] = b['note']; noms[b['id']] = o; b['F'] = F; b['M'] = Matrix.Translation((b['x'], b['y'], b['h'])) @ Matrix.Rotation(math.radians(b['a']), 4, 'Z')
    if hasattr(F, 'esc'): o['escalier'] = [c for v in F.esc for c in v]; o['etage'] = list(F.pal)
    for X, co in ((getattr(F, 'G', None), 'toit'), (getattr(F, 'I', None), 'int')):
        if X and X.v: X.nom = X.nom.replace('’', "'"); X.T = Matrix.Identity(4); SUIVI[X.nom] = [(k_, f0, f1) for k_, _, _, f0, f1 in X.objs]; q = X.objet(C[co]); q.parent = o
    for p_, f_, c_ in lum: q = bpy.data.objects.new('Lumiere '+F.nom, bpy.data.lights.new('Lumiere '+F.nom, 'POINT')); q.data.energy = f_*2.2; q.data.color = c_; q.data.shadow_soft_size = .15; C['rep'].objects.link(q); q.location = Matrix.Translation((b['x'], b['y'], b['h'])) @ Matrix.Rotation(math.radians(b['a']), 4, 'Z') @ Vector(p_)
    for k, (M, l, hh, mt, sens) in enumerate(getattr(F, 'portes', [])):
        q = Forme.battant(F.nom+' - porte'+(' %d' % (k+1) if k else ''), l, hh, mt, sens, b['id'] in batiments.SALLES).objet(C['por']); q.parent = o; q.matrix_local = M; PORTES.append((b['id'], o.matrix_basis @ M))
    F.f = [(tuple(f_[0]),) for f_ in F.f]; F.objs = []; F.G = F.I = None; gc.collect()          # on ne garde que la forme : les pierres serrées pèsent lourd
json.dump(SUIVI, open('sortie/suivi.json', 'w'), ensure_ascii=False); print('objets posés', sum(q.compte for b in P['lieux'] for q in b.get('pieces', [])), 'dans', sum(len(b.get('pieces', [])) for b in P['lieux']), 'pièces ; sans place :', len(interieurs.MANQUE)); json.dump([(q.nom, q.compte) for b in P['lieux'] for q in b.get('pieces', [])]+interieurs.MANQUE, open('sortie/pieces.json', 'w'), ensure_ascii=False)
print('bâtiments', {k:sum(len(o.data.polygons) for o in C[k].objects) for k in ('bat', 'toit', 'int', 'por')}, 'faces', round(time.time()-t0), 's')

# ---------------------------------------------------------------- pont, marches
p, q = P['pont']['n'], P['pont']['s']; F = Forme('Pont'); F.peint = F.terre = True; LG = math.hypot(p[0]-q[0], p[1]-q[1])/2+1.8; W = 2.35; hd = lambda v: 1.15*(1-(v/LG)**2); ha = lambda v: -4.05+3.9*math.sqrt(max(0, 1-(v/4.9)**2)) if abs(v) < 4.9 else -5.2
n = 22; st = [-LG+2*LG*i/n for i in range(n+1)]; V = [c for v in st for c in ((v, -W, ha(v)), (v, W, ha(v)), (v, W, hd(v)), (v, -W, hd(v)))]
F.ajoute(V, [[4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j] for i in range(n) for j in range(4)]+[[0, 1, 2, 3], [4*n+3, 4*n+2, 4*n+1, 4*n]], 'Pierre', .82)
for i in range(n):
    for y in (-W, W): v = (st[i]+st[i+1])/2; F.bloc((v, y*.96, hd(v)+.42+F.j(.03)), (2*LG/n*.97, .42, .95), 'Pierre', .07, (0, -math.atan(-2*v*1.15/LG**2)*1, 0), ton=F.ton(.8, 1.15))
for i in range(15): a = math.pi*(i+.5)/15; [F.bloc((-math.cos(a)*5.05, y*1.02, -4.05+math.sin(a)*4.05), (.62, .3, .95), 'Pierre', .06, (0, -(math.pi/2-a), 0), ton=F.ton(.82, 1.12)) for y in (-W, W)]
for i in range(26):
    for j in range(5): v = -LG+.25+i*(2*LG-.5)/25; F.bloc((v+F.j(.06), -1.75+j*.87+F.j(.05), hd(v)+.02), (.5, .78, .12), 'Pierre', .05, (0, math.atan(2*v*1.15/LG**2), F.j(.08)), ton=F.ton(.85, 1.15))
o = F.objet(C['rue'], ((p[0]+q[0])/2, (p[1]+q[1])/2, P['pont']['h']), math.atan2(q[1]-p[1], q[0]-p[0]))
for v in P['voies']:
    if v['type'] != 'escalier': continue
    F = Forme('Marches '+('de l eglise' if 'eglise' in v['id'] else 'de la cour cachee')); F.peint = F.terre = True; c = v['c']; k = 0
    while k < len(c)-1:
        a, b = c[k], c[k+1]; pente = abs(b[2]-a[2])/max(.01, math.dist(a[:2], b[:2])); haut = pente > .12 and not (v['id'] == 'cour' and a[1] > -20.6)
        if haut:
            for q in (.25, .75):
                m = [a[i]+(b[i]-a[i])*q for i in range(3)]
                if unary_union(batp).distance(Point(m[0], m[1])) < .75: continue
                ang = math.atan2(b[1]-a[1], b[0]-a[0]); nb = 3; F.pas = 0; [F.bloc((m[0]-math.sin(ang)*w_, m[1]+math.cos(ang)*w_, m[2]-.17), (.62, v['w']/nb*.97, .52), 'Pierre', .06, (0, 0, ang+F.j(.05)), ton=F.ton(.82, 1.12)) for w_ in [(-1+i)*v['w']/nb for i in range(nb)]]
        k += 1
    F.objet(C['rue'])

# ---------------------------------------------------------------- le décor : chaque pièce est faite une fois, puis reposée
PIECES = {}; ARBRES = []; POSES = [(0, 2, 2.7)]; _pot = prep(potager.buffer(.4)); _champ = prep(unary_union([champ, lav]).buffer(.2))
def hnode2(x, y): z = h(x, y); return all(abs(h(x+a, y+b)-z) < .3 for a, b in ((.8, 0), (-.8, 0), (0, .8), (0, -.8))) and z > 1.2
_axes = prep(unary_union([LineString([p[:2] for p in v['c']]).buffer(max(.8, v['w']/2-.7) if v['type'] != 'escalier' else v['w']/2+.35, cap_style=2) for v in P['voies']])); _murs = unary_union(batp+[creux(b) for b in P['lieux']]); _ph = [Vector(p.translation[:2]) for _, p in PORTES]
RATES = set()
def libre(x, y, r, serre=True, essais=None):
    """la place libre la plus proche : ni dans un mur, ni devant une porte, ni au milieu du passage"""
    for k in range(essais or 400):
        d = .16*math.sqrt(k); a = k*2.4; X, Y = x+math.cos(a)*d, y+math.sin(a)*d; p = Point(X, Y)
        if _murs.distance(p) > r+.32 and not (_pot.intersects(p.buffer(r)) or _champ.intersects(p.buffer(r))) and hnode2(X, Y) and not (serre and _axes.intersects(p.buffer(r*.9))) and all((v-Vector((X, Y))).length > r+1.75 for v in _ph) and all(math.dist((X, Y), q[:2]) > r+q[2] for q in POSES+ARBRES): POSES.append((X, Y, r)); return X, Y
    if essais: return None
    print('pas de place', x, y, r); RATES.add((x, y)); return x, y
for b in P['lieux']:          # les poteaux, les étals et les auvents des façades : rien d'autre ne se posera dedans
    cel = set(); w_, d_ = b['w']/2, b['d']/2
    if b['id'] in ('halle', 'scierie', 'bois', 'citerne', 'pisteur', 'eglise', 'alchimiste'): continue
    for v in b['F'].v:
        if v.z < 1.7 and v.z > -b['bas']-.3 and (abs(v.x) > w_+.3 or abs(v.y) > d_+.3): cel.add((round(v.x/.4), round(v.y/.4)))
    for i, j in cel: q = b['M'] @ Vector((i*.4, j*.4, 0)); POSES.append((q.x, q.y, .26))
_portes = [(Vector(m.translation[:2]), (m.to_3x3() @ Vector((0, 0, 1)))) for _, m in PORTES]; _nb, _rate = 0, {}
_larges = prep(unary_union([LineString([p[:2] for p in v['c']]).buffer(max(.95, v['w']/2-.55), cap_style=2) for v in P['voies']]))
def _ok(x, y, r, mur):
    p = Point(x, y)
    if _larges.intersects(p.buffer(r*.85)) or _pot.contains(p) or _champ.intersects(p.buffer(r)): return False
    if not mur and _murs.distance(p) < r*.8: return False
    if any(e.distance(p) < r*.7 for e in _autres): return False
    return all((v-Vector((x, y))).length > r+1.0 for v in _ph) and all(math.dist((x, y), q[:2]) > (r+q[2])*.9 for q in POSES)
for b in P['lieux']:
    Mi_ = b['M']; _autres = [e for e, o in zip(batp, P['lieux']) if o is not b]; n_, r_t = autour.poser(b, C['dec'], lambda x, y, b=b: h(*(b['M'] @ Vector((x, y, 0))).to_2d())-b['h'], _ok, POSES, b['M']); _nb += n_
    if r_t: _rate[b['id']] = r_t
print('autour des maisons :', _nb, 'objets ; sans place :', _rate)
def pose(nom, x, y, rz=0, z=None, k=1, c='dec', dz=0):
    o = bpy.data.objects.new(nom, PIECES[nom]); o.location = (x, y, (h(x, y) if z is None else z)+dz); o.rotation_euler.z = rz; o.scale = (k, k, k) if isinstance(k, (int, float)) else k; C[c].objects.link(o); return o
PEINTS = ('Lanterne', 'Panneau', 'Carriole', 'Charrette', 'Lavoir', 'Puits', 'Epouvantail', 'Tombe', 'Muret', 'Barriere', 'Tonneaux', 'Corde', 'Cour -', 'Etal', 'Mat de', 'Dehors', 'Fontaine', 'Pied de mur - pierre', 'Pied de poteau')      # le bois, la pierre et le fer du décor : faits à la main, en couleurs de terre
def piece(nom, f, g=None):
    F = Forme(nom, g); F.peint = F.terre = nom.startswith(PEINTS); f(F); o = F.objet(C['dec']); PIECES[nom] = o.data; bpy.data.objects.remove(o)
def une(nom, x, y, f, rz=0, z=None, dz=0): piece(nom, f); return pose(nom, x, y, rz, z, dz=dz)
def fontaine(F):
    F.tour([(2.5, -.5), (2.45, .12), (2.1, .14), (2.1, -.2)], 8, 'Pierre', ang=math.pi/8, ton=.8)
    for i in range(8):
        with F.dans(R(i/8*math.tau, 4, 'Z') @ T((0, -1.95, 0))): [F.bloc((x, 0, .45), (.8, .34, .85), 'Pierre', .07, ton=F.ton(.82, 1.12)) for x in (-.4, .4)]; F.bloc((0, 0, .92), (1.74, .5, .16), 'Pierre', .05, ton=1.05)
    F.tour([(1.85, 0), (1.85, .72)], 8, 'Eau', ang=math.pi/8); F.bloc((0, 0, 1.2), (.62, .62, 2.4), 'Pierre', .08, haut=(.8, .8)); F.bloc((0, 0, 2.5), (.85, .85, .24), 'Pierre', .07); F.boule((0, 0, 2.78), .24, 'Pierre', 1)
    for i in range(4):
        with F.dans(R(i*math.pi/2, 4, 'Z')): F.bloc((0, -.5, 1.74), (.2, .62, .1), 'Pierre', .03, (.08, 0, 0), ton=.9); [F.bloc((q*.085, -.52, 1.81), (.05, .6, .08), 'Pierre', .02, (.08, 0, 0), ton=1.0) for q in (-1, 1)]; pj = [(0, -.8-.24*t, 1.78-.02*t-1.05*t*t) for t in (0, .2, .4, .6, .8, 1)]; [F.rond(pj[k], pj[k+1], .03-.002*k, .028-.002*k, n=7, mat='Jet') for k in range(5)]; F.tour([(.05, 0), (.17, .02), (.19, .005)], 10, 'Jet', (0, -1.04, .72))
une('Fontaine', 0, 2, fontaine, z=PL['h'])
def lampadaire(F): F.bloc((0, 0, -.1), (.55, .55, .8), 'Pierre', .06); F.poutre((0, 0, .1), (F.j(.06), 0, 3.15), .2, .2); F.poutre((-.1, 0, 2.95), (.75, 0, 2.98), .12, .12); F.poutre((0, 0, 2.35), (.45, 0, 2.95), .09, .09); lanterne(F, .62, 0, 2.62)
piece('Lanterne sur poteau', lampadaire)
for x, y, a in ((-8.2, 13.4, 0), (8.6, 13.4, 3.1), (-14.2, -7.2, 0), (1, -9.6, 1.6), (14.3, 11, 3.1), (26.9, -8.9, 2.6), (20.6, -37.4, 3), (-22.7, 14.2, 0), (-16.8, 39.8, 2), (-13.2, -38.8, 1), (6.2, 47, 0), (-33, 18.5, -1.5), (18.2, -43.2, 2.6)): x, y = libre(x, y, .62); pose('Lanterne sur poteau', x, y, a)
def panneau(F): [F.poutre((x, 0, -.4), (x, 0, 2.3), .16, .16) for x in (-.8, .8)]; [F.bloc((0, 0, 1+i*.26), (1.6, .07, .24), 'Bois clair', .015) for i in range(4)]; F.ecailles(-1.05, 1.05, .5, 2.2, .3, 'Bois clair', o=.12, tx=.35, ty=.3); [F.bloc((x, -.06, z), (.42, .02, .5), 'Tissu', .004, (0, a, 0), ton=1.15) for x, z, a in ((-.45, 1.5, .05), (.08, 1.42, -.08), (.52, 1.56, .03))]
une('Panneau d affichage', *libre(9.6, 12.2, 1.1), panneau, .1)
def carriole(F):
    F.bloc((0, 0, .95), (2.9, 1.5, .16), 'Bois clair', .03); [F.bloc((0, y, 1.08+.17*j), (2.9+F.j(.03), .08, .155), 'Bois clair', .02, (0, F.j(.006), 0), ton=F.ton(.6, .85)) for y in (-.72, .72) for j in range(3)]; [F.bloc((x, 0, 1.08+.17*j), (.08, 1.45, .155), 'Bois clair', .02, ton=F.ton(.6, .85)) for x in (-1.42, 1.42) for j in range(3)]
    for x in (-.9, .9): [roue(F, x, y, .55, .55) for y in (-.9, .9)]
    N = 9; vs = [(x, math.cos(a)*.78, 1.5+math.sin(a)*1.05) for x in (-1.35, -.45, .45, 1.35) for a in [i/(N-1)*math.pi for i in range(N)]]; vs += [(v[0], v[1]*.94, v[2]-.05) for v in vs]; m = 4*N
    F.ajoute(vs, [[i*N+j, i*N+j+1, i*N+N+j+1, i*N+N+j] for i in range(3) for j in range(N-1)]+[[m+i*N+j, m+i*N+N+j, m+i*N+N+j+1, m+i*N+j+1] for i in range(3) for j in range(N-1)], 'Tissu', [[1.1, .8, 1.1][i] for i in range(3) for j in range(N-1)]*2, True)
    [F.poutre((1.4, y, .95), (3.0, y*.8, .5), .1, .1) for y in (-.45, .45)]; [F.tour([(.05, 0), (.13, .03), (.16, .12), (.14, .2), (.15, .22), (.12, .21)], 14, 'Metal', (-.9+i*.45, -.93, 1.28), ton=.6) for i in range(4)]; lanterne(F, -1.55, 0, 2.2)
une('Carriole de Fortune', *libre(-9.6, 4.2, 2.1, False), carriole, .5)
def charrette(F): F.bloc((0, 0, .85), (2.8, 1.5, .14), 'Bois clair', .03); [F.poutre((-1.4, y, 1.25), (1.4, y, 1.25), .1, .08) for y in (-.7, .7)]; [F.poutre((x, y, .85), (x, y, 1.3), .09, .09) for x in (-1.3, 0, 1.3) for y in (-.7, .7)]; [roue(F, -.2, y, .7, .7) for y in (-.9, .9)]; [F.poutre((1.3, y, .85), (3.1, y, .35), .11, .11) for y in (-.5, .5)]; [F.boule((-.7+i*.7, F.j(.2), 1.15), (.5, .55, .33), 'Ble', 2, .12) for i in range(3)]
une('Charrette de Bastien', *libre(26.5, -37.5, 2.0), charrette, 2.3)
def lavoir(F):
    F.bloc((0, 0, -1.2), (7.4, 4.2, 2.5), 'Pierre', .08, ton=.85); [F.bloc((x, y, .3), (l, e, .5), 'Pierre', .06, ton=F.ton(.9, 1.1)) for x, y, l, e in ((0, -1.45, 6.4, .5), (0, 1.45, 6.4, .5), (-3.1, 0, .5, 3), (3.1, 0, .5, 3))]; F.bloc((0, 0, .15), (5.8, 2.6, .5), 'Eau', .02)
    batiments.halle(F, 8.2, 5, 2.7, 1.7, 'bardeau', 3); [F.boule((x, -1.9, .3), (.36, .28, .2), 'Tissu', 2, .15, ton=1.15) for x in (-1.7, 1.2)]
une('Lavoir', 4, -46.8, lavoir, -.16, dz=.25)
def puits(F):
    for k in range(3): [F.bloc((math.cos(a)*1.25, math.sin(a)*1.25, .1+k*.32), (.42, .78, .3), 'Pierre', .06, (0, 0, a), ton=F.ton(.75, 1.1)) for a in [(i+(k % 2)*.5)/10*math.tau for i in range(10)]]
    n_ = 14; F.ajoute([(math.cos(i/n_*math.tau)*1.06, math.sin(i/n_*math.tau)*1.06, z) for z in (.9, -3.2) for i in range(n_)], [[(i+1) % n_, i, i+n_, (i+1) % n_+n_] for i in range(n_)], 'Pierre', .45); [F.bloc((math.cos(a)*1.02, math.sin(a)*1.02, -.25-.42*k), (.1, .5, .36), 'Pierre', .03, (0, 0, a), ton=F.ton(.4, .7)) for k in range(7) for a in [(i+(k % 2)*.5)/12*math.tau for i in range(12)]]; F.tour([(1.0, -3.2), (1.0, -3.19)], 14, 'Creux', ton=.5); [F.bloc((F.j(.06), -.95+i*.38, 1.08), (2.9, .32, .1), 'Bois clair', .02, (0, 0, F.j(.09)), ton=F.ton(.5, .8)) for i in range(6)]; [F.poutre((-1.2, -1.1*q, 1.2), (1.2, 1.1*q, 1.2), .2, .08, ton=.7) for q in (-1, 1)]   # condamné par des planches
    [F.poutre((x, 0, 0), (x, 0, 2.7), .17, .17) for x in (-1.45, 1.45)]; F.ecailles(-1.8, 1.8, 1.9, 2.6, .95, 'Bois clair', o=.2, tx=.36, ty=.5)
une('Puits condamne', -52, 46.5, puits, .3)
b_ = L['eglise']; M_ = b_['M']; hl = lambda x, y: h(*(M_ @ Vector((x, y, 0))).to_2d())-b_['h']
def crypte_escalier(F):         # l'escalier qui descend le long de l'église jusqu'à la grille de la crypte
    g0 = hl(-7, -5.6); zf = -4.7; n = math.ceil((g0-zf)/.19); run = 7.3/n
    for i in range(n): z = g0-(i+1)*(g0-zf)/n; F.bloc((-7.0+F.j(.02), -4.75+(i+.5)*run, z-.6), (1.72, run+.06, 1.2), 'Pierre', .03, (0, 0, F.j(.01)), ton=F.ton(.78, 1.05))
    F.bloc((-7.0, 3.62, zf-.2), (1.8, 2.2, .4), 'Pierre', .02, ton=.85)
    for x, y0, y1, s in ((-7.98, -4.9, 4.8, 1), (-6.02, -4.9, 2.55, -1)):          # les murs qui retiennent la terre
        for k in range(17):
            z = zf+.15+k*.36; y = y0+(.25 if k % 2 else 0)
            while y < y1-.1:
                l = min(F.r.uniform(.5, .95), y1-y); bas = zf if y > 2.4 else g0-(y+4.75)/7.3*(g0-zf)-.5; top = hl(x-s*.4, y+l/2)+.75
                if bas-.4 < z < top: F.bloc((x, y+l/2, z), (.34, l*.96, .345), 'Pierre', .05, (F.j(.02), F.j(.03), 0), ton=F.ton(.72, 1.08))
                y += l
    for k in range(17):
        x = -7.9
        while x < -6.1: l = min(F.r.uniform(.45, .8), -6.05-x); z = zf+.15+k*.36; z < hl(-7, 5.2)+.75 and F.bloc((x+l/2, 4.84, z), (l*.96, .34, .345), 'Pierre', .05, ton=F.ton(.72, 1.08)); x += l
    [F.bloc((-6.02, y, z), (.42, .36, .34), 'Pierre', .05, ton=F.ton(.8, 1.1)) for y in (2.62, 4.56) for z in [zf+.17+i*.345 for i in range(6)]]; [F.bloc((-6.02, 3.59+math.cos(a)*1.0, zf+2.05+math.sin(a)*.62), (.44, .42, .3), 'Pierre', .05, (math.pi/2-a if False else a-math.pi/2, 0, 0), ton=F.ton(.85, 1.1)) for a in [(i+.5)/8*math.pi for i in range(8)]]
    for k in range(17):
        y = 2.7
        while y < 4.6: l = min(F.r.uniform(.45, .8), 4.65-y); z = zf+3.0+k*.36; z < hl(-5.6, 3.6)+.2 and F.bloc((-6.02, y+l/2, z), (.34, l*.96, .345), 'Pierre', .05, ton=F.ton(.72, 1.08)); y += l
    [F.poutre((-6.05, 2.86+i*.185, zf+.03), (-6.05, 2.86+i*.185, zf+2.05+.5*math.sin((i+.7)/9*math.pi)), .035, .035, 'Rouille', .005) for i in range(9)]; [F.poutre((-6.05, 2.8, zf+z), (-6.05, 4.4, zf+z), .05, .035, 'Rouille', .005) for z in (.35, 1.1, 1.9)]; F.bloc((-6.1, 4.2, zf+1.1), (.07, .16, .22), 'Rouille', .01)
    [F.boule((-7.9+F.r.random()*1.8, F.r.uniform(-4, 4.4), -9), .01, 'Pierre', 1) for _ in range(0)]; [lanterne(F, -7.6, y, zf+2.6) for y in (3.0,)]
F = Forme('Escalier de la crypte'); F.peint = F.terre = True; crypte_escalier(F); q_ = F.objet(C['rue']); q_.matrix_world = M_
def epouvantail(F): F.poutre((0, 0, -.4), (0, 0, 2.6), .1, .1); F.poutre((-.95, 0, 1.85), (.95, .05, 1.9), .09, .09); F.bloc((0, 0, 1.5), (.6, .32, .95), 'Volet rouge', .08, haut=(.8, 1)); [F.rond((q*.25, 0, 1.85), (q*.98, 0, 1.75), .13, .17, 7, 'Volet rouge', ton=.9) for q in (-1, 1)]; F.boule((0, 0, 2.3), .25, 'Tissu', 2); F.tour([(.55, 0), (.5, .05), (.24, .08), (.18, .42)], 10, 'Ble', (0, 0, 2.42), ton=.8)
une('Epouvantail', 2, -75, epouvantail, .4)
def tombe(F): F.bloc((0, 0, .45), (.75, .2, 1.3), 'Pierre', .07, (F.j(.12), F.j(.1), 0), haut=(.82, 1), ton=F.ton(.75, 1)); F.boule((0, 0, .98), (.33, .11, .22), 'Pierre', 1, ton=.85); F.bloc((0, .95, 0), (.8, 1.6, .22), 'Terre', .06)
for i in range(3): piece('Tombe %d' % (i+1), tombe, i)
ch = math.radians(-30); u = (math.cos(ch), math.sin(ch)); f = (math.sin(ch), -math.cos(ch))
for i in range(9): X, Y = (i % 3-1)*3, (i//3-1)*4; pose('Tombe %d' % (i % 3+1), 39.8+X*u[0]+Y*f[0], 46.4+X*u[1]+Y*f[1], ch+rnd.uniform(-.1, .1), k=rnd.uniform(.9, 1.15))
def muret(F):
    for k in range(2): x = -1; [F.bloc((-1+(i+.5+(k % 2)*.0)*2/(4-k), F.j(.03), .1+k*.36), (2/(4-k)*.95, .45, .36), 'Pierre', .07, (0, 0, F.j(.06)), ton=F.ton(.76, 1.12)) for i in range(4-k)]
    F.bloc((0, 0, -.35), (2, .4, .6), 'Pierre', .05, ton=.8)
piece('Muret', muret)
def cloture(F): [F.poutre((x, 0, -.4), (x+F.j(.06), F.j(.04), 1.0+F.j(.08)), .11, .11) for x in (-.95, 0)]; [F.poutre((-1.02, F.j(.05), z), (1.02, F.j(.05), z+F.j(.06)), .07, .06, 'Bois clair') for z in (.38, .75)]
piece('Barriere de bois', cloture)
def long(nom, pts, ferme=True, trou=()):
    n = len(pts)
    for i in range(n if ferme else n-1):
        a, b = pts[i], pts[(i+1) % n]; D = math.dist(a, b); m = max(1, round(D/2))
        for k in range(m):
            if (i, k) in trou: continue
            q = (k+.5)/m; pose(nom, a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q, math.atan2(b[1]-a[1], b[0]-a[0]), k=(D/m/2, 1, 1), c='dec')
def au(X, Y): return (39.8+X*u[0]+Y*f[0], 46.4+X*u[1]+Y*f[1])
long('Muret', [au(-5.4, 6.8), au(5.4, 6.8), au(5.4, -6.6), au(-5.4, -6.6)], trou=((0, 1), (3, 2), (3, 3)))
long('Barriere de bois', [(64, -76), (70, -76), (70, -88), (50, -88)], False)
for x, y, n in ((-15, -36.6, 2), (12.6, 24.6, 0), (12.3, -22, 3), (.6, -23.2, 1), (27.2, -33, 1), (-9.5, 27.5, 1), (15.9, 14.9, 2)):
    nom = 'Tonneaux et caisses %d' % n
    if nom not in PIECES: piece(nom, [lambda F: (tonneau(F, 0, 0), tonneau(F, .75, .2), caisse(F, .3, -.7, 0, .6)), lambda F: (caisse(F, 0, 0, 0, .8), caisse(F, .1, 0, .5, .6, 'Tuile'), tonneau(F, -.8, .1)), lambda F: (tonneau(F, 0, 0), caisse(F, .85, 0, 0, .75, 'Feuillage')), lambda F: (tonneau(F, 0, 0), tonneau(F, .1, .75), tonneau(F, .75, .3), caisse(F, -.2, -.8, 0, .7))][n])
    x, y = libre(x, y, 1.2)
    if (x, y) not in RATES: pose(nom, x, y, rnd.uniform(0, 6))          # pas de place : on n'en met pas, plutôt que d'en mettre un de travers
def linge(F):      # le linge de la cour cachée
    [F.poutre((x, 0, -.3), (x, 0, 2.5), .13, .13) for x in (-2.6, 2.6)]; F.poutre((-2.6, 0, 2.3), (2.6, 0, 2.3), .03, .03, 'Tissu', .005)
    for x, l, H, m in ((-1.7, .9, 1.1, 'Tissu'), (-.6, .8, .8, 'Volet bleu'), (.5, 1, 1.2, 'Tissu'), (1.6, .7, .75, 'Volet rouge')): F.ajoute([(x+i*l/4-l/2, .05*math.sin(i*2+x)+(.0 if z else .06), 2.3-z*H) for z in (0, 1) for i in range(5)], [[i, i+1, i+6, i+5] for i in range(4)], 'Tissu' if m == 'Tissu' else m, 1.1); F.ajoute([(x+i*l/4-l/2, .03+.05*math.sin(i*2+x)+(.0 if z else .06), 2.3-z*H) for z in (0, 1) for i in range(5)], [[i+5, i+6, i+1, i] for i in range(4)], m, 1.05)
une('Corde a linge', 9.8, -26.5, linge, 1.35)

# ---------------------------------------------------------------- cultures, arbres
def epi(F):
    for i in range(16):
        x, y = -.95+(i % 8)*.27+F.j(.06), (i//8)*.32-.16+F.j(.05); z = F.r.uniform(.8, 1.05); F.poutre((x, y, -.1), (x+F.j(.1), y+F.j(.08), z), .045, .045, 'Ble', .008, ton=F.ton(.8, 1)); F.boule((x+F.j(.05), y, z+.08), (.06, .06, .15), 'Ble', 1, ton=F.ton(.95, 1.15), lisse=False)
for i in range(3): piece('Ble %d' % (i+1), epi, i)
dch = prep(champ.buffer(-.7)); y = -85.
while y < -61:
    x = -27.
    while x < 25:
        if dch.contains(Point(x, y)) and math.dist((x, y), (2, -75)) > 1.3: pose('Ble %d' % rnd.randint(1, 3), x, y, rnd.choice((0, math.pi))+rnd.uniform(-.06, .06), k=rnd.uniform(.9, 1.12), c='her')
        x += 2.1
    y += .95
def lavande(F):
    F.boule((0, 0, .2), (.42, .42, .3), 'Feuillage', 2, .15, ton=.9)
    for i in range(16): a = F.r.random()*6.3; r = F.r.uniform(.05, .4); F.boule((math.cos(a)*r, math.sin(a)*r, .55+F.j(.08)-r*.3), (.06, .06, .18), 'Lavande', 1, ton=F.ton(.85, 1.15), lisse=False)
piece('Lavande', lavande)
for i in range(3):
    for j in range(9): pose('Lavande', -25.8+i*1.05, -24.3+j*.98, rnd.uniform(0, 6), k=rnd.uniform(.9, 1.2), c='her')
def sapin(F):
    H = F.r.uniform(7.5, 10); F.tour([(.36, -.5), (.24, 1.8)], 7, 'Bois', ton=.8); n = 6
    for i in range(n): q = i/n; r = (1-q)*2.1+.3; nature.etage_sapin(F, r, 1.1+q*(H-2.1), H*.27, 13+round(8*(1-q)), .85+.25*q)
def feuillu(m):
    def f(F):
        F.tour([(.42, -.5), (.27, 1.2), (.24, 2.4)], 7, 'Bois', dx=F.j(.2), ton=.85); dehors.racines(F); [F.poutre((0, 0, 1.7), (F.j(1), F.j(1), 3), .15, .15) for _ in range(2)]
        B = [(0, 0, 3.9, 1.6)]+[(math.cos(a)*1.25, math.sin(a)*1.25, 3.4+F.j(.35), F.r.uniform(.85, 1.15)) for a in [i/5*math.tau+F.j(.3) for i in range(5)]]+[(F.j(.4), F.j(.4), 4.95, 1.05)]
        for x, y, z, R in B: F.boule((x, y, z), R, m, 2 if R > 1.5 else 1, .06, ton=[F.ton(.6, .74) for _ in range(320)])
        nature.feuillage(F, [(x, y, z, R, round(R*R*230)) for x, y, z, R in B], m, .17, 2)          # de vraies feuilles autour des boules
    return f
for i in range(3): piece('Sapin %d' % (i+1), sapin, i)
for i in range(3): piece('Arbre %d' % (i+1), feuillu('Feuillage'), i)
piece('Arbre dore', feuillu('Automne'), 9)
def buisson(F): [(F.boule(o, R, 'Feuillage', 1, .16, ton=[F.ton(.62, .86) for _ in range(80)], lisse=False), nature.feuillage(F, [(*o, R, 90)], 'Feuillage', .13)) for o, R in [((F.j(.45), F.j(.45), .3+F.j(.08)), F.r.uniform(.35, .55)) for _ in range(4)]]
def touffe(F):
    for i in range(9): a = F.r.random()*6.3; r = F.r.uniform(0, .16); q = F.r.uniform(.25, .5); x, y = math.cos(a)*r, math.sin(a)*r; F.ajoute([(x-.035, y, 0), (x+.035, y, 0), (x+math.cos(a)*.14, y+math.sin(a)*.14, q)], [[0, 1, 2]], 'Herbe', F.ton(.85, 1.2)); F.ajoute([(x-.035, y+.004, 0), (x+.035, y+.004, 0), (x+math.cos(a)*.14, y+math.sin(a)*.14+.004, q)], [[2, 1, 0]], 'Herbe', F.ton(.85, 1.2))
def rocher(F): F.boule((0, 0, .15), (.75, .6, .5), 'Pierre', 1, .22, ton=[F.ton(.8, 1.08) for _ in range(80)], lisse=False); F.boule((.7, .3, .05), (.35, .3, .28), 'Pierre', 1, .2, ton=.9, lisse=False)
def roseau(F): [F.poutre((x, y, -.4), (x+F.j(.15), y+F.j(.15), F.r.uniform(.9, 1.5)), .04, .03, 'Feuillage', .006) for x, y in [(F.j(.45), F.j(.45)) for _ in range(12)]]; [F.boule((F.j(.35), F.j(.35), F.r.uniform(1.2, 1.5)), (.05, .05, .16), 'Bois', 1) for _ in range(3)]
for n, f in (('Buisson', buisson), ('Touffe d herbe', touffe), ('Rocher', rocher), ('Roseaux', roseau)): piece(n, f)
prise = unary_union(rues+[champ, potager, lav]+batp+[Point(39.8, 46.4).buffer(9), Point(-52, 46.5).buffer(4), Point(4, -47).buffer(6), Point(L['sage']['x']-4, L['sage']['y']+3).buffer(4), box(48, -90, 72, -74), Point(*monde(L['moulin'], 0, 7)).buffer(5), Point(*monde(L['potier'], 1.4, 5.6)).buffer(2), box(-66, -56, -44, -46), Point(L['pisteur']['x'], L['pisteur']['y']).buffer(6.5), Point(L['bois']['x'], L['bois']['y']).buffer(6.5)]); S = lambda a, b, x: (lambda t: t*t*(3-2*t))(max(0, min(1, (x-a)/(b-a))))
libre2 = prep(prise.buffer(2.6)); libre1 = prep(prise.buffer(.5)); mis = []; q = [(rnd.uniform(-91, 91), rnd.uniform(-91, 91)) for _ in range(15000)]; hq = node({'pts':q})
def foret_(x, y): return max(S(56, 70, y+6*math.sin(x/13)), S(42, 62, -x+y*.2+5*math.sin(y/9))*(y > -34)*.9, S(36, 56, x+y*.2)*(y > 8)*.85, S(74, 90, -y)*.35, S(74, 90, x)*.5)
for (x, y), (z, d) in zip(q, hq):
    if len(mis) > 760: break
    foret = foret_(x, y); k = rnd.uniform(.75, 1.15)
    if False: foret = max(S(56, 70, y+6*math.sin(x/13)), S(42, 62, -x+y*.2+5*math.sin(y/9))*(y > -34)*.9, S(36, 56, x+y*.2)*(y > 8)*.85, S(74, 90, -y)*.35, S(74, 90, x)*.5); k = rnd.uniform(.75, 1.15)
    if rnd.random() > foret+.05 or abs(d) < 8.5 or libre2.contains(Point(x, y)) or any(math.dist((x, y), m[:2]) < 2.7*(k+m[2])*.66 for m in mis): continue
    mis.append((x, y, k)); ARBRES.append((x, y, 1.5*k)); pose(('Sapin %d' % rnd.randint(1, 3)) if rnd.random() < (.66 if foret > .4 else .12) else ('Arbre dore' if rnd.random() < .13 else 'Arbre %d' % rnd.randint(1, 3)), x, y, rnd.uniform(0, 6.3), k=k*(1.05 if foret > .4 else .85), c='arb')
for (x, y), (z, d) in list(zip(q, hq))[::-1][:2600]:
    p = Point(x, y); a = abs(d)
    if 4.1 < a < 5.6 and rnd.random() < .5: pose(rnd.choice(('Roseaux', 'Rocher', 'Rocher')), x, y, rnd.uniform(0, 6), k=rnd.uniform(.6, 1.2), c='her'); continue
r_ = random.Random(9); eau = lambda q: node({'pts':q})
nature.place_lanternes(P, PL, piece, pose, une, h, libre, POSES, C); nature.rues_meublees(P, pose, libre, r_) if False else None
ep, zp = nature.potager(P, C, piece, pose, une, h, libre, POSES); [une('Epouvantail du potager %d' % i, *e, epouvantail, .6+i) for i, e in enumerate(ep)]
nature.cours(P, piece, pose, une, libre, r_); nature.rues_meublees(P, pose, libre, r_)
pris = dehors.habiller(P, C, PIECES, piece, pose, h, L, rnd, rues, PORTES, POSES)
partis = nature.nettoyer(C); pris = [c_ for c_ in pris if not any(abs(c_[0]-x_)+abs(c_[1]-y_) < .02 for x_, y_ in partis)]; zx0, zy0, zx1, zy1 = zp.bounds; croix = unary_union([LineString([((zx0+zx1)/2, zy0+.3), ((zx0+zx1)/2, zy1+2.6)]).buffer(.85, cap_style=2), LineString([(zx0+.6, (zy0+zy1)/2), (zx1+8.4, (zy0+zy1)/2)]).buffer(.85, cap_style=2)]).difference(Point((zx0+zx1)/2, (zy0+zy1)/2).buffer(1.15)); G = nature.pavage(P, PL, unary_union(list(rues)+[croix]), _murs, h, C); cercles = list(pris)+[(m[0], m[1], .45*m[2]) for m in mis]+[(36+i, 44+j, .1) for i in (0,) for j in (0,)]
empr = []
for o in list(C['dec'].objects)+list(C['rue'].objects)+list(C['pot'].objects):
    bb = [o.matrix_basis @ Vector(v) for v in o.bound_box]; x_ = [v.x for v in bb]; y_ = [v.y for v in bb]; ra = max(max(x_)-min(x_), max(y_)-min(y_))/2
    if ra < 3.4 and min(v.z for v in bb) < h((max(x_)+min(x_))/2, (max(y_)+min(y_))/2)+.6: empr.append(Polygon([bb[i][:2] for i in (0, 3, 7, 4)]).buffer(-.05))
interdit = unary_union([g for g in empr if g.is_valid and not g.is_empty]+[_murs.buffer(.12), champ.buffer(-.4), lav, Point(4, -46.8).buffer(4.3), LineString([P['pont']['n'], P['pont']['s']]).buffer(2.9, cap_style=2), Point(0, 2).buffer(2.7)]+[LineString([p[:2] for p in v['c']]).buffer(v['w']/2, cap_style=2) for v in P['voies'] if v['type'] == 'escalier'])
ou = []; ANI = [('Vache rousse', 34, -66, 4, 7), ('Vache noire', 44, -64, 3, 7), ('Vache rousse', -66, 36, 2, 5), ('Cheval bai', 60, -82, 2, 4), ('Cheval gris', 38, -22, 1, 4), ('Cochon', 52, -70, 4, 4), ('Mouton', -30, -10, 6, 7), ('Mouton', 38, 20, 5, 7), ('Chevre', 24, 52, 3, 5), ('Chevre', -46, 34, 2, 5), ('Chien', -22, 31, 1, 2), ('Chat roux', -10, 25, 2, 3), ('Chat gris', -9, 27, 2, 4), ('Chat roux', 20, -10, 1, 4), ('Chat gris', -18, -6, 1, 4), ('Lapin', -20, 66, 4, 8), ('Lapin', 40, 58, 4, 8), ('Poule rousse', 40, -70, 6, 4), ('Poule blanche', 43, -70, 5, 4), ('Poule noire', 39, -71, 3, 4), ('Coq', 41, -69, 1, 2), ('Poussin', 41, -71, 7, 1.6), ('Poule rousse', -48, 28, 5, 3), ('Poule blanche', -46, 27, 3, 3), ('Coq', -50, 28, 1, 2), ('Poule noire', -9, -38, 4, 3), ('Poule rousse', 2, 12, 3, 5), ('Oie', 9, -42, 5, 3), ('Canard', -2, -43, 3, 3), ('Cane', -4, -43, 3, 3)]
for n_, x, y, nb, ra in ANI:
    for i in range(nb):
        gros_ = n_[:3] in ('Vac', 'Che', 'Coc', 'Mou'); p_ = libre(x+r_.uniform(-ra, ra), y+r_.uniform(-ra, ra), .85 if gros_ else .16 if n_ == 'Poussin' else .3, False, 260)
        if p_: ou.append((n_, p_[0], p_[1], h(*p_)-.01, r_.uniform(0, 6.28), r_.random() < (.55 if n_[:3] not in ('Chi', 'Cha') else 0))); cercles.append((p_[0], p_[1], .25 if gros_ else .12))
betes.poser(C['ani'], ou); print('animaux', len(ou))
nature.foret_sol(P, piece, pose, foret_, eau, unary_union([interdit, G, potager]), cercles, h, r_); nature.herbes(P, C, piece, PIECES, h, eau, G, interdit, cercles, foret_, r_, potager); nature.exporter_semis('sortie/Brumeval herbes (positions).csv'); print('décor', len(C['dec'].objects), 'arbres', len(C['arb'].objects), 'herbes', len(C['her'].objects), round(time.time()-t0), 's')

# ---------------------------------------------------------------- repères : un bonhomme de 1,70 m, les caméras, le soleil
F = Forme('Bonhomme repere 1,70 m'); F.tour([(.2, 0), (.24, .75), (.29, 1.05), (.2, 1.3), (.08, 1.36)], 12, 'Volet bleu', lisse=True); F.boule((0, 0, 1.5), .21, 'Tissu', 2); F.tour([(.33, 0), (.3, .04), (.17, .06), (.12, .26)], 12, 'Volet vert', (0, 0, 1.6)); mann = F.objet(C['rep'], (0, 0, h(4, -6)))
def cam(nom, o, v, f=32): c = bpy.data.objects.new(nom, bpy.data.cameras.new(nom)); c.data.lens = f; c.data.clip_end = 900; c.location = o; c.rotation_euler = (Vector(v)-Vector(o)).to_track_quat('-Z', 'Y').to_euler(); C['rep'].objects.link(c); return c
def dedans(nom, i, o_, v_, f=18):
    b = L[i]; M = Matrix.Translation((b['x'], b['y'], b['h'])) @ Matrix.Rotation(math.radians(b['a']), 4, 'Z'); return cam(nom, M @ Vector(o_), M @ Vector(v_), f)
K = dedans('Dedans taverne', 'taverne', (5.7, -4.1, 2.05), (-2.6, 1.6, .9), 17); b = L['taverne']; M = Matrix.Translation((b['x'], b['y'], b['h'])) @ Matrix.Rotation(math.radians(b['a']), 4, 'Z'); q = M @ Vector((1.0, .9, 0)); K['heros'] = [q.x, q.y, q.z, 0]
dedans('Crypte escalier', 'eglise', (-7.45, -7.3, 2.0), (-6.5, 3.4, -3.3), 18); dedans('Dedans forge', 'forge', (-1.2, -7.4, 1.9), (1.2, .5, 1.1), 24)
K = dedans('Dedans Odette', 'odette', (2.95, -2.85, 1.95), (-1.0, 1.2, .75), 17); b = L['odette']; M = Matrix.Translation((b['x'], b['y'], b['h'])) @ Matrix.Rotation(math.radians(b['a']), 4, 'Z'); q = M @ Vector((-1.5, -1.6, 0)); K['heros'] = [q.x, q.y, q.z, 0]
s = bpy.data.objects.new('Soleil', bpy.data.lights.new('Soleil', 'SUN')); s.data.energy = 4.6; s.data.angle = .03; s.data.color = (1, .88, .7); s.rotation_euler = Vector((-.5, .72, -.6)).to_track_quat('-Z', 'Y').to_euler(); C['rep'].objects.link(s)
cam('Vue generale', (-52, -128, 88), (0, -4, 2), 38)
for n_, e_, dz, v_, f_ in (('Potager', (-35.5, -33), 4.2, (-54, -12, 8.6), 24), ('Exterieur eglise', (11.8, 25.0), 1.75, (20.6, 32.6, 21.0), 17), ('Exterieur foret', (.6, 48.6), 1.75, (5.5, 74, 17.5), 24), ('Exterieur ferme', (35.2, -60.6), 1.75, (41, -74.8, 7), 24), ('Exterieur moulin', (44.7, -3.7), 1.75, (49.6, -17.5, 7.2), 24), ('Exterieur Sage', (-21.6, 42.3), 1.75, (-32.9, 38, 19.7), 24), ('Exterieur Alchimiste', (-9.3, -42.2), 1.75, (-28.6, -45.3, 6.7), 28), ('Exterieur Barde', (-21, 16.6), 1.75, (-33.8, 13.5, 13.5), 24), ('Exterieur Pisteur', (9.1, 50.6), 1.75, (-3.2, 58.5, 18.7), 26), ('Rue de l herboriste', (-28.2, -34), 2.1, (-22, -14, 10.5), 22), ('Puits et foret', (-43.5, 45.6), 1.9, (-53, 46.7, 18.6), 24), ('Exterieur taverne', (.4, -5.2), 1.75, (-17, .5, 12.4), 24)): cam(n_, (e_[0], e_[1], h(*e_)+dz), v_, f_)
cam('Depuis le pont', (28.5, -57, 7.2), (6, -4, 9.5), 26)
# la caméra du jeu : 4 m derrière le héros, dans la rue des Lanternes, la rue du Four, la ruelle
for nom, v, i in (('Heros rue des Lanternes', 'lanternes-bas', 9), ('Heros rue du Four', 'four', 26), ('Heros place', 'esc-eglise', 0), ('Heros cour cachee', 'cour', 26)):
    c = next(x for x in P['voies'] if x['id'] == v)['c']; sens = -1 if v in ('four', 'cour') else 1; a = c[i]; b = c[max(0, min(len(c)-1, i+sens*4))]; d = Vector((b[0]-a[0], b[1]-a[1])).normalized() if nom != 'Heros place' else Vector((-.55, .83)); a = (a[0], a[1]) if nom != 'Heros place' else (7, -5.5); z = h(*a); p_ = Vector((a[0]-d.x*4.2+d.y*.5, a[1]-d.y*4.2-d.x*.5)); K = cam(nom, (p_.x, p_.y, max(z, h(*p_))+2.5), (a[0]+d.x*5, a[1]+d.y*5, z+2.1), 24); K['heros'] = [a[0], a[1], z, math.atan2(d.y, d.x)]
w = bpy.data.worlds.new('Ciel'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*formes.lin('#a9c8dc'), 1); bg.inputs[1].default_value = .7
sc.camera = bpy.data.objects['Vue generale']; bpy.ops.wm.save_as_mainfile(filepath='/home/claude/village3d/sortie/Brumeval village.blend', compress=True)
tot = sum(len(o.data.loop_triangles) if o.data.calc_loop_triangles() is None else 0 for c in C.values() for o in c.objects if o.type == 'MESH'); uni = {o.data.name:o.data for c in C.values() for o in c.objects if o.type == 'MESH'}
print('triangles affichés', tot, '| modèles différents', len(uni), '| triangles uniques', sum(len(m.loop_triangles) for m in uni.values()), round(time.time()-t0), 's')
