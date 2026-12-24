"""Le village avec la vraie nature. On part du village fini ; on enlève toutes les plantes et les pierres faites à la main,
et on remet à leur place des modèles scannés ; la terre, les pavés et la rivière sont refaits.
Sortie : /home/claude/vrai/Village vrai.blend  +  semis.npz (où va chaque plante, chaque caillou)."""
import bpy, math, json, re, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, noise, Euler
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
V = '/home/claude/village3d/sortie/'; OUT = '/home/claude/vrai/'; TEX = '/home/claude/nature/tex/'; t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=V+'Brumeval village.blend'); D = bpy.data; sc = bpy.context.scene; R = np.random.default_rng(24)
def dit(*a): print('%4ds' % (time.time()-t0), *a, flush=True)
# ------------------------------------------------------------ la bibliothèque
avant = set(D.collections)
with D.libraries.load(OUT+'Nature.blend') as (a, b): b.collections = [c for c in a.collections if c.startswith('N ')]
LIB = {}
nat = D.collections.new('10 Nature (modeles)'); sc.collection.children.link(nat)
for c in b.collections: nat.children.link(c); LIB[c.name[2:]] = [(o.name, max(v[2] for v in o.bound_box), max(o.dimensions.x, o.dimensions.y)) for o in sorted(c.objects, key=lambda o: o.name)]
bpy.context.view_layer.update()
S = {k:[] for k in LIB}
FAC = 0          # 1 = une plante accrochée à une maison (dans Unreal, elle vient avec la maison)
POIDS = {}
COMME = {'Arbuste':'Buisson rond', 'Buisson':'Buisson rond', 'Arbuste dore':'Buisson rond', 'Jeune sapin':'Sapin moyen'}          # tout le vert un peu gros est dessiné dans le même style
def met(k, x, y, z, haut=None, large=None, ech=None, rz=None, pente=.06, rx=None, ry=None, i=None):
    k = COMME.get(k, k); L = LIB[k]; i = int(R.choice(len(L), p=POIDS[k]) if k in POIDS else R.integers(len(L))) if i is None else i % len(L); n, h, w = L[i]; e = ech if ech else haut/max(h, .01) if haut else large/max(w, .01)
    S[k].append((x, y, z, R.normal(0, pente) if rx is None else rx, R.normal(0, pente) if ry is None else ry, R.uniform(0, 6.2832) if rz is None else rz, e, i, FAC))
U = R.uniform
# ------------------------------------------------------------ le sol, pour poser dessus
te = D.objects['Terrain']; tm = te.data; nv = len(tm.vertices); co = np.empty(nv*3); tm.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nf = len(tm.polygons); mi = np.empty(nf, int); tm.polygons.foreach_get('material_index', mi)
SOLB = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(p.vertices) for p in tm.polygons]); bas_ = Vector((0, 0, -1))
def sol(x, y):
    r = SOLB.ray_cast(Vector((x, y, 60)), bas_); return (r[0].z, r[2]) if r[0] else (None, None)
def z_(x, y): z = sol(x, y)[0]; return z if z is not None else 0
# les anciens pavés : on relit chaque pavé, on le refera arrondi et usé
PAV = []
for o in D.collections['03b Paves'].objects:
    m = o.data; col = m.attributes['Col'].data; W = o.matrix_world
    i = 0; P_ = m.polygons        # chaque pavé : son dessus (n points), puis 2 fois n côtés
    while i < len(P_):
        p = P_[i]; n = len(p.vertices); PAV.append(([W @ m.vertices[j].co for j in p.vertices], tuple(col[p.loop_start].color)[:3])); i += 1+2*n
dit('pavés relus', len(PAV)); PC = np.array([(sum(v.x for v in q)/len(q), sum(v.y for v in q)/len(q)) for q, _ in PAV]); KP = cKDTree(PC)
# où sont les maisons
MAI = []; LI_ = {q['nom'].replace('’', "'"):q for q in json.load(open(V+'lieux.json'))}          # la vraie emprise des murs (pas les enseignes, les tonneaux ni la salle des cloches)
for b in D.collections['02 Batiments'].objects:
    if b.type != 'MESH': continue
    q = LI_[b.name]; w_, d_ = q['w']/2+.02, q['d']/2+.02; MAI.append((b.matrix_world.inverted(), -w_, w_, -d_, d_, b.name))
def dans_maison(x, y, m=0):          # le nom de la maison, ou rien
    for W, a, b, c, d, n in MAI:
        q = W @ Vector((x, y, 0))
        if a-m < q.x < b+m and c-m < q.y < d+m: return n
# ------------------------------------------------------------ 1. les herbes et le sous-bois
FO = []; PR = []
for o in list(D.collections['06 Herbes et cultures'].objects):
    if not o.name.startswith('Semis - '): continue
    n = o.name[8:]; m = o.data; N = len(m.vertices); P = np.empty(N*3); m.vertices.foreach_get('co', P); P = P.reshape(-1, 3); K = np.empty(N); m.attributes['k'].data.foreach_get('value', K)
    (FO if n in ('Fougere', 'Herbe de sous-bois', 'Feuilles mortes', 'Branches mortes', 'Ronces', 'Jeune sapin') else PR).append(P)
    for (x, y, z), k in zip(P, K):
        loin = x*x+y*y > 68**2
        def autour(kind, c, q=.26, **a):
            for _ in range(c):
                X, Y = x+U(-q, q), y+U(-q, q); met(kind, X, Y, z_(X, Y)-.012, **{u:(U(*v) if isinstance(v, tuple) else v) for u, v in a.items()})
        r_ = math.hypot(x, y)
        if n.startswith('Herbe haute'): autour('Pre haut' if (noise.noise(Vector((x*.11, y*.11, 21))) > -.12 or loin) and r_ > 24 else 'Pre moyen', 1, .1, ech=(.8*k, 1.2*k))
        elif n.startswith('Herbe rase'): autour('Pre ras' if U() < .7 else 'Pre moyen', 1, .1, ech=(.75, 1.1))
        elif n == 'Herbe de sous-bois': autour('Tapis de foret', 1, .1, ech=(.8, 1.4))
        elif n == 'Fougere': autour('Fougere', 1, .05, ech=(1.1*k, 2.0*k))
        elif n.startswith('Fleurs'):
            autour({'rouges':'Pre rouge', 'lavande':'Pre mauve', 'jaunes':'Pre jaune', 'blanches':'Pre blanc'}[n.split()[1]], 1, .06, ech=(.85, 1.25))
        elif n in ('Arbuste 1', 'Arbuste fleuri'): autour('Arbuste', 1, .05, haut=(.9*k, 1.45*k)); autour('Fleurs roses', 3, .7, ech=(1, 1.6))
        elif n == 'Arbuste 2': autour('Buisson', 1, .05, haut=(.7*k, 1.1*k))
        elif n == 'Arbuste dore': autour('Arbuste dore', 2, .3, haut=(.5*k, .9*k))
        elif n == 'Ronces': autour('Ronces', 2, .3, haut=(.45, .8)); autour('Ortie', 2, .4, haut=(.4, .75))
        elif n == 'Branches mortes': autour('Branche morte', 1, .1, ech=(.8, 1.3)); U() < .5 and autour('Ecorces', 1, ech=(.8, 1.2))
        elif n == 'Feuilles mortes': autour('Tapis de foret', 1, ech=(.7, 1.0)); U() < .3 and autour('Mousse', 2, ech=(1.5, 3))
        elif n == 'Jeune sapin': autour('Jeune sapin', 1, .05, haut=(1.2*k, 2.3*k))
        elif n == 'Jeune arbre': autour('Arbre', 1, .05, haut=(2.3*k, 3.1*k))
FO = np.vstack(FO)[:, :2]; PR = np.vstack(PR)[:, :2]; dit('herbes', sum(map(len, S.values())))
# ------------------------------------------------------------ 2. les arbres, les cultures, les souches, les rochers
for c in ('05 Arbres', '06 Herbes et cultures'):
    for o in D.collections[c].objects:
        if o.type != 'MESH' or o.name.startswith('Semis - '): continue
        n = re.sub(r'\.\d+$', '', o.data.name); W = o.matrix_world; x, y, z = W.translation; k = W.to_scale().z; rz = W.to_euler().z; r = math.hypot(x, y)
        if n.startswith('Sapin'):
            H = {'1':10.8, '2':8.5, '3':10.8}[n[-1]]*k
            if U() < .42 or H < 7: met('Sapin moyen', x, y, z-.05, haut=H*U(.75, .95), pente=.015)
            else: met('Sapin grand', x, y, z-.08, haut=H*U(1.15, 1.5), pente=.015)
        elif n == 'Arbre dore': met('Arbre dore', x, y, z-.05, haut=6.7*k*U(.95, 1.1), pente=.02)
        elif n.startswith('Arbre'): met('Arbre', x, y, z-.05, haut=7.6*k*U(.95, 1.2), pente=.02)
        elif n.startswith('Ble'):
            for i in range(6):
                q = W @ Vector((-1.05+(i+.5)*.35+U(-.05, .05), U(-.12, .12), 0)); met('Gerbe', q.x, q.y, z_(q.x, q.y)-.02, ech=U(.85, 1.15), pente=.05)
        elif n == 'Lavande': [met('Lavande', x+U(-.28, .28), y+U(-.28, .28), z, haut=U(.45, .7)) for _ in range(5)]
        elif n == 'Touffe d herbe': met('Pre haut', x, y, z-.01, ech=U(.8, 1.2))
        elif n == 'Roseaux': [met('Roseau', x+U(-.4, .4), y+U(-.4, .4), z-.05, haut=U(.9, 1.7), pente=.05) for _ in range(9)]
        elif n.startswith('Souche'): met('Souche', x, y, z-.03, large=1.4*k, rz=rz, pente=.02); [met('Mousse', x+U(-.6, .6), y+U(-.6, .6), z, ech=U(1.5, 3)) for _ in range(6)]
        elif n.startswith('Tronc couche'): met('Tronc couche', x, y, z-.05, large=3.4*k, rz=rz, rx=0, ry=0); [met('Fougere', x+U(-1.4, 1.4), y+U(-.7, .7), z-.02, ech=U(.9, 1.5)) for _ in range(4)]
        elif n.startswith('Rocher moussu'): met('Rocher moussu', x, y, z-.1, large=2.1*k); [met('Rocher moussu', x+U(-1.4, 1.4), y+U(-1.2, 1.2), z-.06, large=U(.3, .8)) for _ in range(2)]
        elif n == 'Rocher': met('Rocher', x, y, z-.12, large=1.9*k); [met('Caillou', x+U(-1.3, 1.3), y+U(-1, 1), z-.02, large=U(.12, .4)) for _ in range(5)]
        elif n.startswith('Pied de mur - fleurs'): f = ('Fleurs jaunes', 'Fleurs roses', 'Fleurs blanches', 'Lavande', 'Fleurs rouges')[int(U(0, 5))]; [met(f, x+U(-.16, .16), y+U(-.16, .16), z-.01, ech=U(.8, 1.4)) for _ in range(3)]; met('Herbe touffe', x, y, z-.01, ech=U(.6, 1.1))
        elif n.startswith('Pied de mur - fougere'): met('Fougere', x, y, z-.02, ech=U(.7, 1.3)); met('Herbe rase', x, y, z, ech=1.2)
        elif n.startswith(('Pied de mur - mousse', 'Pied de mur - champi')): [met('Mousse', x+U(-.16, .16), y+U(-.16, .16), z, ech=U(1.4, 2.8), pente=.1) for _ in range(4)]; met('Herbe joint', x, y, z, ech=U(.8, 1.4))
        elif n.startswith('Pied de mur - pierre'): met('Caillou', x, y, z_(x, y)-.09, large=U(.28, .5), pente=.2); met('Herbe touffe', x+U(-.2, .2), y+U(-.2, .2), z-.01, ech=U(.6, 1))
        elif n.startswith('Pied de mur - cailloux'): [met('Caillou' if _ < 2 else 'Gravier', x+U(-.16, .16), y+U(-.16, .16), z-.008, large=U(.08, .17), pente=.3) for _ in range(6)]
        elif n.startswith('Pied de poteau'):
            for i in range(8): a = i/8*6.283+U(-.2, .2); X, Y, l_ = x+math.cos(a)*.27*k, y+math.sin(a)*.27*k, U(.2, .34); met('Caillou', X, Y, z_(X, Y)-l_*.24, large=l_, pente=.2)          # chaque pierre a le pied dans la terre
            [met('Herbe touffe', x+U(-.5, .5), y+U(-.5, .5), z-.01, ech=U(.5, .9)) for _ in range(3)]
        else: print('   pas prévu :', n)
dit('arbres et cultures', sum(map(len, S.values())))
# ------------------------------------------------------------ 3. le potager et les plantes collées aux objets
from vert import coupe, composantes, enleve, remplace
CULT = {'CHOUX':('P chou', 4, 2, 'large', .5, .62), 'CHOUX ROUGES':('P chou rouge', 4, 2, 'large', .45, .58), 'CAROTTES':('P fanes', 14, 3, 'haut', .2, .32), 'POIREAUX':('P poireau', 12, 3, 'haut', .32, .46), 'OIGNONS':('P poireau', 14, 3, 'haut', .22, .32), 'SALADES':('P salade', 7, 3, 'large', .26, .34), 'FÈVES':('P tige', 9, 2, 'haut', .5, .8), 'BETTES':('P bette', 7, 2, 'large', .34, .46), 'FRAISES':('P trefle', 10, 3, 'large', .2, .3), 'NAVETS':('P fanes', 9, 3, 'haut', .16, .26), 'RHUBARBE':('P grandes feuilles', 4, 1, 'haut', .4, .6), 'HERBES':('Lavande', 8, 3, 'haut', .2, .34), 'COURGES':('P grandes feuilles', 9, 2, 'haut', .2, .32), 'PETITS POIS':('P tige', 14, 1, 'haut', .9, 1.3)}
vus = set()
for o in list(D.collections['04b Potager'].objects):
    if o.type != 'MESH' or not o.data.name.startswith('Legumes - '): continue
    n = re.sub(r' \d+$', '', re.sub(r'\.\d+$', '', o.data.name))[10:]; W = o.matrix_world; k, c, rg, s, a, b_ = CULT[n]
    for j in range(rg):
        for i in range(c): q = W @ Vector((-1+(i+.5)*2/c+U(-.03, .03), (j-(rg-1)/2)*.36+U(-.03, .03), -.012)); met(k, *q, **{s:U(a, b_)}, pente=.08)
    if n in ('PETITS POIS', 'COURGES'):
        if o.data.name not in vus: vus.add(o.data.name); coupe(o.data, {'Bois clair', 'Automne'})
    else: D.objects.remove(o)
PLANTES = {}
for c in D.collections:
    if c.name[:2] in ('02', '03', '04'):
        for o in c.objects:
            if o.type == 'MESH': PLANTES.setdefault(o.data, []).append(o)
for m, objs in PLANTES.items():
    FAC = int(any(c.name.startswith('02') for c in objs[0].users_collection))
    n = m.name; noms = [s.name if s else '' for s in m.materials]
    if n.startswith('Arche fleurie'):
        for o in objs:
            for _ in range(150):
                a = U(-1.55, 3.05); q = Vector((-1.05 if a < 0 else 1.05, U(-.12, .12), 0)) if False else None
            for s_ in (-1, 1):
                for i in range(26): q = o.matrix_world @ Vector((s_*1.05+U(-.14, .14), U(-.16, .16), U(.1, 2.3))); met('Rameau' if i % 4 else 'Fleurs roses', *q, large=U(.28, .5), rx=U(-1, 1), ry=U(-1, 1))
            for i in range(40): q = o.matrix_world @ Vector((U(-1.2, 1.2), U(-.2, .2), U(2.3, 2.5))); met('Rameau' if i % 4 else 'Fleurs roses', *q, large=U(.28, .5), rx=U(-1, 1), ry=U(-1, 1))
        coupe(m, {'Bois'}); continue
    if n.startswith(('Objet - citrouille', 'Objet - panier', 'Objet - sac', 'Compost', 'Brouette')) or 'Col' not in m.attributes: continue
    ids = [i for i, q in enumerate(noms) if q in ('Mat', 'Feuillage')]
    if not ids: continue
    G, ce, ta, fl = composantes(m, ids)
    if 'choux' in n or 'charrette' in n or n.startswith(('Etal', 'Tonneaux')): continue
    pend = 'claies' in n or 'sechoir' in n or n.startswith(('Herboristerie', 'Halle')); toit = 'toit' in n
    if len(G) >= 5: k = remplace(met, U, objs, m, G, ce, ta, fl, ['Lavande', 'P fanes', 'Rameau'] if pend else ['Mousse', 'Herbe rase'] if toit else ['Mousse'] if 'bucher' in n else ['Rameau', 'Rameau', 'P trefle'] if 'pot' not in n and 'Bac' not in n else ['Fleurs roses', 'Rameau', 'P trefle'], .16 if pend else .13, (.18, .3) if pend else (.2, .34), pend); dit('  vraies plantes sur', n, len(G), '->', k)
FAC = 0; dit('potager et façades', sum(map(len, S.values())))
# ------------------------------------------------------------ 4. les pavés, refaits : bords arrondis, dessus usé, jamais plats
def pave(q, col, V_, F_, C_):
    n = len(q); c = sum(q, Vector())/n; e = max((v-c).length for v in q); P = []
    for i in range(n):          # on coupe les coins deux fois : un galet taillé, pas un polygone
        a, b = q[i], q[(i+1) % n]; P += [a.lerp(b, .11), a.lerp(b, .5), a.lerp(b, .89)] if (b-a).length > .07 else [a.lerp(b, .5)]
    q = P; P = []
    for i in range(len(q)):
        a, b = q[i], q[(i+1) % len(q)]; P += [a.lerp(b, .25), a.lerp(b, .75)] if (b-a).length > .05 else [a.lerp(b, .5)]
    m = len(P); s = len(V_); g = U(0, 50); bosse = U(.006, .016); j = [1.185+noise.noise(v*7+Vector((g, 0, 0)))*.07 for v in P]
    for e_, dz in ((1.0, -.07), (1.0, -.02), (.975, -.006), (.91, .3*bosse), (.6, .8*bosse)):
        for v, k in zip(P, j):
            w = c+(v-c)*e_*k; V_.append((w.x, w.y, w.z+dz-.004+noise.noise(w*9+Vector((0, g, 0)))*.0045*(dz > -.06))); C_.append(col)
    V_.append((c.x, c.y, c.z+bosse)); C_.append(col); t = len(V_)-1
    for r in range(4): F_ += [(s+r*m+i, s+r*m+(i+1) % m, s+(r+1)*m+(i+1) % m, s+(r+1)*m+i) for i in range(m)]
    F_ += [(s+4*m+i, s+4*m+(i+1) % m, t) for i in range(m)]
for o in list(D.collections['03b Paves'].objects): D.objects.remove(o)
import pieds
from shapely.geometry import Polygon as PG_, MultiPoint as MP_
from shapely.ops import unary_union as UU_
from shapely.prepared import prep as prep_
from shapely.strtree import STRtree
dur = []
for o in D.collections['03 Pont et marches'].objects:
    if o.type == 'MESH' and o.name.startswith(('Marches', 'Pont')):
        Pp = pieds.points(o)
        if o.name.startswith('Pont'): dur.append(MP_(Pp[:, :2]).convex_hull) if o.name == 'Pont - pavage' else None; continue
        for g_ in pieds.composantes(o.data)[1]: h_ = MP_(Pp[g_][:, :2]).convex_hull; dur.append(h_) if h_.geom_type == 'Polygon' else None
LAV_ = [o for o in D.collections['04 Decor'].objects if o.name.startswith('Lavoir')]
if LAV_: q_ = pieds.points(LAV_[0]); dur.append(MP_(q_[q_[:, 2] > LAV_[0].location.z-.4][:, :2]).convex_hull.buffer(-.55))
dur = UU_([p_.buffer(.02) for p_ in dur]); PG = [PG_([(v.x, v.y) for v in q]).buffer(0) for q, _ in PAV]; T_ = STRtree(PG); garde_ = []; ote = [0, 0]; mort = set()
for i, g_ in enumerate(PG):
    if g_.area < 1e-4 or g_.intersection(dur).area > .06*g_.area: ote[0] += 1; mort.add(i); continue
    if any(j < i and j not in mort and PG[j].intersection(g_).area > .3*min(g_.area, PG[j].area) for j in T_.query(g_)): ote[1] += 1; mort.add(i); continue
    garde_.append(i)
PAV = [PAV[i] for i in garde_]; PC = PC[garde_]; KP = cKDTree(PC); dit('pavés enlevés : sous une marche, le pont ou le lavoir', ote[0], '; sur un autre pavé', ote[1])
def loin_maison(P_, m=2.2):          # distance aux murs, en mètres
    r = np.full(len(P_), 9.)
    for W, a, b, c, d, n in MAI:
        A_ = np.array(W); q = P_[:, :2] @ A_[:2, :2].T+A_[:2, 3]; dx = np.maximum(np.maximum(a-q[:, 0], q[:, 0]-b), 0); dy = np.maximum(np.maximum(c-q[:, 1], q[:, 1]-d), 0); r = np.minimum(r, np.hypot(dx, dy))
    return r
SOLP = pieds.Sol([te]+[o for o in D.collections['03 Pont et marches'].objects if o.type == 'MESH' and o.name != 'Pont'])
def dehors_(x, y, o): q = o.matrix_world.inverted() @ Vector((x, y, 0)); W = next(t for t in MAI if t[5] == o.name); return max(W[1]-q.x, q.x-W[2], W[3]-q.y, q.y-W[4]) > .02
EMP, ne = pieds.empreintes([(o, None) for o in D.collections['04 Decor'].objects if o.type == 'MESH' and not o.name.startswith(('Lavoir', 'Lanterne de la place', 'Cordes', 'Touffe', 'Pied de poteau', 'Pied de mur', 'Fontaine d'))]+[(o, o) for o in D.collections['02 Batiments'].objects if o.type == 'MESH'], SOLP, dehors_); dit('choses posées au sol', ne, 'en', len(EMP), 'endroits')
de_ = np.minimum(loin_maison(PC), cKDTree(np.array([c_ for p_ in EMP for c_ in p_.exterior.coords])).query(PC)[0]+.12)
for i in range(len(PAV)):          # sales et humides au pied des murs et des objets, usés et propres au milieu de la rue ; jamais deux pareils
    q, col = PAV[i]; x, y = PC[i]; n_ = noise.noise(Vector((x*.8, y*.8, 5))); f_ = math.exp(-max(0, de_[i]-.05)/.62)*(1+.5*n_); v_ = U(.8, 1.14)*(U(.62, .8) if U() < .09 else 1)*(1+.12*noise.noise(Vector((x*.21, y*.21, 9)))); t_ = U(-.05, .05); sale_ = 1-.62*min(1, max(0, f_)); ve = .1*min(1, max(0, f_))*(n_ > 0)
    PAV[i] = (q, (min(1, col[0]*v_*sale_*(1+t_)*(1-ve*.6)), min(1, col[1]*v_*sale_*(1+ve*.3)), min(1, col[2]*v_*sale_*(1-t_)*(1-ve))))
HAUT_ = pieds.Sol([o for o in D.collections['03 Pont et marches'].objects if o.type == 'MESH' and o.name != 'Pont'], [q for q, _ in PAV]); del SOLP
BL = {}; bords = []
for (q, col), (x, y) in zip(PAV, PC):
    B = BL.setdefault((int(x//24), int(y//24)), ([], [], [])); pave(q, col, *B)
    for i in range(len(q)): a, b = q[i], q[(i+1) % len(q)]; bords.append((a, b, x, y))
mp = D.materials.new('Pave'); tri = 0
for (i, j), (v, f, c) in BL.items():
    m = D.meshes.new('Paves %d %d' % (i, j)); m.from_pydata(v, [], f); m.materials.append(mp); m.shade_smooth(); A = m.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); A.data.foreach_set('color', np.c_[np.array(c), np.ones(len(c))].ravel()); m.attributes.active_color = A; o = D.objects.new(m.name, m); D.collections['03b Paves'].objects.link(o); tri += sum(len(q)-2 for q in f)
dit('pavés refaits', len(PAV), 'triangles', tri)
# les petites herbes entre les pavés, par endroits
nb = 0
for a, b, x, y in bords:
    n1 = noise.noise(Vector((x*.23, y*.23, 11)))+.55*noise.noise(Vector((x*.9, y*.9, 4))); bord = KP.query_ball_point((x, y), .75, return_length=True) < 7; mur = dans_maison(x, y, 1.0) is not None; seuil = .1-.3*bord-.25*mur
    if n1 < seuil or U() > min(1, .35+1.5*(n1-seuil)): continue
    q = a.lerp(b, U(.1, .9)); d = Vector((q.x-x, q.y-y, 0)); q += d.normalized()*.016; k = 'Mousse' if U() < .3 else 'Herbe joint'; n_b = 1 if k == 'Mousse' else int(U(1, 4.5))
    for _ in range(n_b): w = a.lerp(b, U(.05, .95)); dw = Vector((w.x-x, w.y-y, 0)).normalized()*.02; met(k, w.x+dw.x, w.y+dw.y, w.z-.03, ech=U(.85, 1.6)*(1.5 if bord or mur else 1) if k == 'Herbe joint' else U(1.0, 1.9)); nb += 1
dit('herbes entre les pavés', nb)
# ------------------------------------------------------------ 5. la terre
KF, KR = cKDTree(FO), cKDTree(PR)
md = te.modifiers.new('fin', 'SUBSURF'); md.subdivision_type = 'SIMPLE'; md.levels = md.render_levels = 2; dg = bpy.context.evaluated_depsgraph_get(); m2 = D.meshes.new_from_object(te.evaluated_get(dg)); te.modifiers.clear(); te.data = m2; m2.name = 'Terrain'
nv = len(m2.vertices); C = np.empty(nv*3); m2.vertices.foreach_get('co', C); C = C.reshape(-1, 3); nf = len(m2.polygons); M = np.empty(nf, int); m2.polygons.foreach_get('material_index', M); lt = np.empty(nf, int); m2.polygons.foreach_get('loop_total', lt); lv = np.empty(len(m2.loops), int); m2.loops.foreach_get('vertex_index', lv)
def flou(w, n):          # adoucir une carte, de voisin en voisin
    fi = np.repeat(np.arange(nf), lt)
    for _ in range(n): fm = np.bincount(fi, w[lv], nf)/lt; w = np.bincount(lv, fm[fi], nv)/np.maximum(1, np.bincount(lv, minlength=nv))
    return w
fi = np.repeat(np.arange(nf), lt); cnt = np.maximum(1, np.bincount(lv, minlength=nv)); par = lambda s: np.bincount(lv, np.isin(M, s)[fi].astype(float), nv)/cnt
terre, berge = flou(par([1, 2]), 4), flou(par([3]), 3); XY = C[:, :2]
dp = KP.query(XY)[0]; pave_ = np.clip((.75-dp)/.35, 0, 1)
a, b = KF.query_ball_point(XY, 1.6, return_length=True), KR.query_ball_point(XY, 1.6, return_length=True); foret = flou(np.where(a+b > 0, a/np.maximum(1, a+b), 0), 6); foret = np.clip((foret-.25)/.5, 0, 1); far = np.hypot(XY[:, 0], XY[:, 1]) > 90; foret[far & (terre < .3)] = 1
def bruit(P, s, o=4, g=0):
    r = np.zeros(len(P)); a = 1; rng = np.random.default_rng(g+99)
    for k in range(o):
        G = rng.random((256, 256)); q = P/s*2**k+rng.random(2)*200; i = np.floor(q).astype(int); f = q-i; f = f*f*(3-2*f); g_ = lambda u, v: G[(i[:, 0]+u) % 256, (i[:, 1]+v) % 256]; r += a*((g_(0, 0)*(1-f[:, 0])+g_(1, 0)*f[:, 0])*(1-f[:, 1])+(g_(0, 1)*(1-f[:, 0])+g_(1, 1)*f[:, 0])*f[:, 1]-.5); a *= .5
    return r
def loin_maison(P_, m=2.2):          # distance aux murs, en mètres
    r = np.full(len(P_), 9.)
    for W, a, b, c, d, n in MAI:
        A_ = np.array(W); q = P_[:, :2] @ A_[:2, :2].T+A_[:2, 3]; dx = np.maximum(np.maximum(a-q[:, 0], q[:, 0]-b), 0); dy = np.maximum(np.maximum(c-q[:, 1], q[:, 1]-d), 0); r = np.minimum(r, np.hypot(dx, dy))
    return r
dm = loin_maison(C); terre = np.maximum(terre, np.clip((.72-dm)/.4, 0, 1)*(1-pave_))
libre = np.clip((dp-.55)/.6, 0, 1)*np.clip((dm-.6)/1.0, 0, 1); C[:, 2] += (bruit(XY, 1.7)*.085+bruit(XY, .5, 2, 3)*.022)*libre*(1-.65*terre) + .004*pave_; m2.vertices.foreach_set('co', C.ravel())
A = m2.attributes.new('Masque', 'FLOAT_COLOR', 'POINT'); A.data.foreach_set('color', np.c_[np.clip(terre, 0, 1), foret, np.clip(berge, 0, 1), pave_].ravel()); m2.shade_smooth(); mt = D.materials.new('Sol vrai'); m2.materials.clear(); m2.materials.append(mt); z0 = np.zeros(nf, int); m2.polygons.foreach_set('material_index', z0); m2.update(); dit('terrain', nv, 'points')
def attribut(o, v):
    m = o.data; q = m.attributes.get('Masque') or m.attributes.new('Masque', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', np.tile(np.array(v, float), len(m.vertices)))
KV = cKDTree(np.vstack([np.array([q[:2] for q in S[k]]) for k in S if len(S[k]) and k not in ('Gravier', 'Caillou', 'Herbe joint', 'Mousse')])); KT = cKDTree(XY); nr = 0
for y in np.arange(-91, 91, .44):
    for x in np.arange(-91, 91, .44):
        X, Y = x+U(-.15, .15), y+U(-.15, .15); i = KT.query((X, Y))[1]
        if terre[i] > .55 or pave_[i] > .25 or berge[i] > .45 or KV.query((X, Y))[0] < .4 or dans_maison(X, Y, .15): continue
        met('Pre ras' if U() < .6 else 'Pre moyen', X, Y, z_(X, Y)-.012, ech=U(.7, 1.1)); nr += 1
dit('herbe ajoutée là où il n\'y avait rien', nr)
# la rivière continue sous la brume : on allonge ses deux bouts, et le terrain se creuse dessous
import bmesh
from shapely.geometry import Polygon as Poly_, Point as Pt_
from shapely.ops import unary_union as uni_
ri = D.objects['Riviere']; rc_ = np.array([(ri.matrix_world @ w.co)[:] for w in ri.data.vertices]).reshape(-1, 4, 3); bouts = []
b_ = bmesh.new(); b_.from_mesh(ri.data); Wi_ = ri.matrix_world.inverted()
for A_, B_ in ((rc_[0], rc_[2]), (rc_[-1], rc_[-3])):
    di = A_.mean(0)-B_.mean(0); di[2] = 0; di /= np.linalg.norm(di); av = [b_.verts.new(Wi_ @ Vector(q)) for q in A_]
    for k in range(1, 5):
        ap = [b_.verts.new(Wi_ @ Vector(q+di*k*22)) for q in A_]
        for i in range(3): f_ = b_.faces.new([av[i], av[i+1], ap[i+1], ap[i]]); f_.normal_update(); f_.normal_flip() if f_.normal.z < 0 else None
        av = ap
    bouts.append(Poly_([A_[0][:2], A_[3][:2], (A_[3]+di*95)[:2], (A_[0]+di*95)[:2]]))
b_.to_mesh(ri.data); b_.free(); EAU_ = uni_([Poly_([w[:2] for w in (rc_[i, 0], rc_[i, 3], rc_[i+1, 3], rc_[i+1, 0])]).buffer(.01) for i in range(len(rc_)-1)]+bouts); KE = cKDTree(rc_[:, 1, :2])
# le pays autour : le terrain continue, couvert de sapins, jusque dans la brume
def loin_z(x, y):
    a, b = max(-91, min(91, x)), max(-91, min(91, y)); e = math.hypot(x-a, y-b); return z_(a, b)+noise.noise(Vector((x*.035, y*.035, 5)))*min(1, e/14)*3.2+min(e, 70)*.05-.12*min(1, e/3)
def loin_z2(x, y):          # avec le lit de la rivière
    z = loin_z(x, y); d = EAU_.distance(Pt_(x, y))
    if d > 9: return z
    ze = rc_[KE.query((x, y))[1], 1, 2]; f = min(1, max(0, (d-.5)/8.5)); f = f*f*(3-2*f); return (ze-.9)*(1-f)+max(z, ze+.2)*f
ex_ = [91.3, 93.5, 96, 99]+list(np.arange(102, 191, 3.2)); ne_ = len(ex_); g_ = [-q for q in ex_[::-1]]+list(np.linspace(-88, 88, 60))+ex_; n_ = len(g_); vs = [(x, y, loin_z2(x, y)) if max(abs(x), abs(y)) > 90 else (x, y, 0) for y in g_ for x in g_]; fs = [(j*n_+i, j*n_+i+1, (j+1)*n_+i+1, (j+1)*n_+i) for j in range(n_-1) for i in range(n_-1) if not (ne_-1 <= i < n_-ne_ and ne_-1 <= j < n_-ne_)]
ml = D.meshes.new('Terrain autour'); ml.from_pydata(vs, [], fs); ml.materials.append(mt); ml.shade_smooth(); ol = D.objects.new('Terrain autour', ml); D.collections['01 Terrain'].objects.link(ol); attribut(ol, (0, 1, 0, 0)); na = 0; pris = []
for _ in range(9000):
    x, y = U(-165, 165), U(-165, 165)
    if max(abs(x), abs(y)) < 90 or math.hypot(x, y) > 172 or any((x-a)**2+(y-b)**2 < 2.6**2 for a, b in pris[-900:]): continue
    if noise.noise(Vector((x*.05, y*.05, 9)))+U(-.5, .7) < -.1: continue
    if EAU_.distance(Pt_(x, y)) < 4: continue
    pris.append((x, y)); z = loin_z2(x, y); na += 1; f = U()
    met(*(('Sapin grand' if f < .55 else 'Sapin moyen' if f < .85 else 'Arbre'), x, y, z-.1), haut=U(12, 20) if f < .55 else U(6, 10) if f < .85 else U(7, 11), pente=.02)
    if math.hypot(x, y) < 130: [met('Fougere', x+U(-2, 2), y+U(-2, 2), loin_z(x, y)-.05, ech=U(1.5, 2.6)) for _ in range(2)]
dit('arbres autour', na)
# ------------------------------------------------------------ 6. les cailloux
def tirage(m, W, faces, dens):      # des points au hasard sur des faces, « dens » par m²
    m.calc_loop_triangles(); L = [t for t in m.loop_triangles if faces is None or faces[t.polygon_index]]
    if not L: return []
    v = np.empty(len(m.vertices)*3); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ np.array(W.to_3x3()).T+np.array(W.translation); T = v[np.array([t.vertices[:] for t in L])]; ar = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; n = R.poisson(ar.sum()*dens); i = R.choice(len(L), n, p=ar/ar.sum()); u, w = R.random(n), R.random(n); f = u+w > 1; u[f], w[f] = 1-u[f], 1-w[f]; return T[i, 0]+(T[i, 1]-T[i, 0])*u[:, None]+(T[i, 2]-T[i, 0])*w[:, None]
tf = np.bincount(fi, terre[lv], nf)/lt; bf = np.bincount(fi, berge[lv], nf)/lt; pf = np.bincount(fi, pave_[lv], nf)/lt; I4 = Matrix(); cg = 0
for faces, dg_, dc, dr in (((tf > .5) & (pf < .3), 5, .8, 0), ((bf > .4), 7, 3.2, .22), ((tf < .5) & (bf < .4) & (pf < .3), .1, .05, .004)):
    for k, d, (a, b) in (('Gravier', dg_, (.03, .085)), ('Caillou', dc, (.07, .24)), ('Rocher moussu', dr, (.35, 1.1))):
        if d: 
            for x, y, z in tirage(m2, I4, faces, d):
                if noise.noise(Vector((x*.7, y*.7, 7)))+U(-.35, .5) < 0 or dans_maison(x, y): continue
                met(k, x, y, z-.006, large=a+(b-a)*U()**2.2, pente=.35); cg += 1
eau = D.objects['Riviere']
for o in D.collections['02e Pied des murs'].objects:
    o.data.materials.clear(); o.data.materials.append(mt); attribut(o, (1, 0, 0, 0)); o.data.shade_smooth(); W_ = o.matrix_world; Wi = W_.inverted(); vm = [W_ @ q.co for q in o.data.vertices]; dd = loin_maison(np.array([q[:] for q in vm]))
    for q, w, e in zip(o.data.vertices, vm, dd):
        if e > .22:
            zt = z_(w.x, w.y); f = min(1, (e-.22)/.3); q.co = Wi @ Vector((w.x, w.y, w.z*(1-f)+min(w.z, zt-.03)*f))
    for k, d, (a, b) in (('Gravier', 14, (.03, .09)), ('Caillou', 2.2, (.08, .26)), ('Mousse', 2.0, None), ('Herbe joint', 5, None), ('Herbe rase', 1.6, None), ('Herbe touffe', .5, None)) if False else (('Gravier', 14, (.03, .09)), ('Caillou', 2.2, (.08, .26)), ('Mousse', 2.0, (.1, .2)), ('Herbe joint', 5, (.05, .12)), ('Herbe rase', 1.6, (.12, .25)), ('Herbe touffe', .5, (.2, .4))):
        for x, y, z in tirage(o.data, o.matrix_world, None, d):
            if noise.noise(Vector((x*.8, y*.8, len(k)*3)))+U(-.3, .5) < 0: continue
            met(k, x, y, z-.006, **({'ech':U(.7, 1.5)} if k in ('Mousse', 'Herbe joint', 'Herbe rase') else {'large':U(a, b)}), pente=.3 if k in ('Gravier', 'Caillou') else .06); cg += 1
for o in D.collections['04b Potager'].objects:      # la terre des planches de culture
    if o.type == 'MESH':
        for i, s in enumerate(o.data.materials):
            if s and s.name in ('Terre', 'Terre battue') and o.data.name.startswith(('Planche', 'Compost', 'Brouette')): o.data.materials[i] = mt; attribut(o, (1, 0, 0, .0)); o.data['potager'] = 1; pt = o.data.attributes.get('Potager') or o.data.attributes.new('Potager', 'FLOAT', 'POINT'); pt.data.foreach_set('value', np.ones(len(o.data.vertices)))
dit('cailloux', cg)
nb_, np__ = pieds.bourrelet(EMP, pieds.Sol2(HAUT_, C.reshape(-1, 3)), U, met, lambda x, y: KP.query((x, y))[0] < .34, D.collections['02e Pied des murs'], mt); dit('pieds cachés', nb_, 'avec', np__, 'pierres, mousses et herbes')
po_ = D.objects.get('Pont - pavage')
if po_:          # sur le pont : la terre des joints est de la vraie terre, un peu de mousse et d'herbe contre les parapets
    tt = D.objects['Pont - terre']; tt.data.materials.clear(); tt.data.materials.append(mt); attribut(tt, (1, 0, 0, 0)); SP_ = pieds.Sol([tt]); L__ = max(abs(v.co.x) for v in po_.data.vertices)
    for _ in range(620):
        y_ = U(1.35, 1.92)*(1 if U() < .5 else -1) if U() < .75 else U(-1.3, 1.3); w_ = po_.matrix_world @ Vector((U(-L__, L__), y_, 0)); z__ = SP_(w_.x, w_.y)
        if z__ is not None: met('Mousse' if U() < .4 else 'Herbe joint' if U() < .75 else 'Gravier', w_.x, w_.y, z__-.004, **({'large':U(.04, .09)} if False else {'ech':U(.9, 1.8)}))
# ------------------------------------------------------------ 7. on enlève l'ancienne nature
for c in ('05 Arbres', '06 Herbes et cultures', '08 Modeles a semer'):
    if c in D.collections: [D.objects.remove(o) for o in list(D.collections[c].objects)]; D.collections.remove(D.collections[c])
D.collections.remove(D.collections['07 Reperes']) if False else None
for g in list(D.node_groups):
    if g.name.startswith('Semer'): D.node_groups.remove(g)
for o in D.collections['03 Pont et marches'].objects:
    if o.type == 'MESH' and 'Col' in o.data.attributes:
        for i, s_ in enumerate(o.data.materials):
            if s_ and s_.name in ('Pierre peinte', 'Pierre') and o.name == 'Pont - pavage': o.data.materials[i] = mp          # la roche des pavés est projetée d'en haut : sur un parapet ou une marche, elle s'étire
import matieres; matieres.tout(mt, mp, D.objects['Riviere'])
nat.hide_render = False
MURS = pieds.murs([o for c_ in ('02 Batiments', '02b Toits') for o in D.collections[c_].objects if o.type == 'MESH']+[o for c_ in ('04 Decor', '03 Pont et marches', '04b Potager') if c_ in D.collections for o in D.collections[c_].objects if o.type == 'MESH' and o.name.startswith(('Barriere', 'Cloture', 'Muret', 'Lanterne sur', 'Lavoir', 'Pont', 'Carriole', 'Charrette', 'Etal', 'Puits', 'Panneau', 'Dehors', 'Cour', 'Banc', 'Tombe', 'Corde', 'Plessis', 'Haie'))]); dit('plantes hors des murs', pieds.ecarter(S, LIB, MURS, loin_maison)); del MURS
for k, L in S.items(): S[k] = np.array(L, np.float32) if L else np.zeros((0, 9), np.float32)
# rien ne pousse dans une maison
for k in S:
    if k in ('Rameau', 'P trefle', 'Lavande', 'P fanes', 'Fleurs roses', 'Mousse'): continue
    if len(S[k]): S[k] = S[k][[dans_maison(p[0], p[1]) is None for p in S[k]]]
np.savez_compressed(OUT+'semis.npz', **{k.replace(' ', '_'):v for k, v in S.items()}); json.dump({k:[n for n, *_ in L] for k, L in LIB.items()}, open(OUT+'modeles.json', 'w'), indent=0)
print({k:len(v) for k, v in S.items()}, 'TOTAL', sum(map(len, S.values())))
bpy.ops.outliner.orphans_purge(do_recursive=True)
def huit(p):          # 16 bits ne servent à rien ici, et prennent quatre fois plus de mémoire
    import cv2
    if p.endswith('.exr'):
        import OpenEXR
        with OpenEXR.File(p) as e: c = e.parts[0].channels; q = next((v.pixels for k, v in c.items() if v.pixels.ndim == 3), None); q = q if q is not None else next(iter(c.values())).pixels
        q = np.clip(np.asarray(q, np.float32), 0, 1); q = q[..., 2::-1] if q.ndim == 3 else q; os.remove(p); p = p[:-4]+'.png'; cv2.imwrite(p, (q*255).round().astype(np.uint8)); return p
    q = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if q is not None and q.dtype == np.uint16: cv2.imwrite(p, (q/257).round().astype(np.uint8))
    return p
os.makedirs(OUT+'textures', exist_ok=True)          # les images à côté du fichier, pas dedans : la mémoire est petite
for i in D.images:
    if i.packed_file:
        e = {'PNG':'.png', 'JPEG':'.jpg', 'OPEN_EXR':'.exr'}.get(i.file_format, '.png'); p = OUT+'textures/'+re.sub(r'[^\w.-]', '_', re.sub(r'\.(png|jpg|exr)$', '', i.name))+e; open(p, 'wb').write(i.packed_file.data); p = huit(p); i.unpack(method='REMOVE'); i.filepath = i.filepath_raw = p
bpy.ops.wm.save_as_mainfile(filepath=OUT+'Village vrai.blend', compress=False); dit('enregistré', os.path.getsize(OUT+'Village vrai.blend')/1e6, 'Mo')
