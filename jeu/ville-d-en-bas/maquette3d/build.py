import os
HERE = os.path.dirname(os.path.abspath(__file__))
# Maquette en blocs du quartier de la ville d'en bas (Brumeval) — construite dans Blender
import bpy, bmesh, json, math, random
import numpy as np
from mathutils import Vector

random.seed(7)
D = json.load(open(HERE+'/plan.json'))
G = D['grid']; X0, Y0, ST, NX, NY = G['x0'], G['y0'], G['step'], G['nx'], G['ny']
Hh = np.array(G['h'], dtype=np.float64).reshape(NY, NX)   # hauteurs en unités du plan
SX = 0.2      # 1 unité du plan = 0,2 m
SZ = 0.25     # 1 unité de hauteur = 0,25 m
CX, CY = 340.0, 350.0

def wx(x): return (x - CX) * SX
def wy(y): return -(y - CY) * SX

# ---------- outils de distance ----------
def dist_poly(P, X, Y):
    m = np.full(X.shape, 1e9)
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        dx, dy = c - a, d - b
        t = np.clip(((X - a) * dx + (Y - b) * dy) / (dx * dx + dy * dy), 0, 1)
        m = np.minimum(m, np.hypot(a + t * dx - X, b + t * dy - Y))
    return m

xs = X0 + np.arange(NX) * ST; ys = Y0 + np.arange(NY) * ST
GX, GY = np.meshgrid(xs, ys)
Z = Hh * SZ                                   # mètres

CANAL = [[452, 40]] + D['canal'] + [[140, 800], [120, 960]]
CANAL_IN = D['canal']
dc = dist_poly(D['canal'] + [[140, 800], [120, 960]], GX, GY)
# canal creusé, quais droits
bed = -1.3
Z = np.where(dc < 11, bed, np.where(dc < 13.5, np.minimum(Z, bed + (dc - 11) / 2.5 * (np.maximum(Z, 0.6) - bed)), np.maximum(Z, 0.6 * np.clip((dc - 11) / 6, 0, 1))))
# ruisseaux : petit lit
for S in D['streams']:
    ds = dist_poly(S, GX, GY)
    Z = np.where(ds < 3.5, Z - 0.35 * (1 - ds / 3.5), Z)

def hz_raw(x, y):
    fi = min(max((x - X0) / ST, 0), NX - 1.001); fj = min(max((y - Y0) / ST, 0), NY - 1.001)
    i, j = int(fi), int(fj); u, v = fi - i, fj - j
    return Z[j, i] * (1 - u) * (1 - v) + Z[j, i + 1] * u * (1 - v) + Z[j + 1, i] * (1 - u) * v + Z[j + 1, i + 1] * u * v

def flatten_rect(x0, y0, x1, y1, level=None, mode='mid', margin=3):
    global Z
    m = (GX >= x0) & (GX <= x1) & (GY >= y0) & (GY <= y1)
    if level is None:
        vals = Z[m]; level = {'mid': float(np.median(vals)), 'max': float(vals.max()), 'min': float(vals.min())}[mode]
    d = np.maximum(np.maximum(x0 - GX, GX - x1), np.maximum(y0 - GY, GY - y1))
    w = np.clip(1 - d / margin, 0, 1)
    Z = Z * (1 - w) + level * w
    return level

def flatten_disc(cx, cy, r, level=None, margin=3):
    global Z
    d = np.hypot(GX - cx, GY - cy)
    if level is None: level = hz_raw(cx, cy)
    w = np.clip(1 - (d - r) / margin, 0, 1)
    Z = Z * (1 - w) + level * w
    return level

LV = {}
LV['belv'] = flatten_rect(277, 29, 393, 80, mode='max')
LV['obs'] = flatten_disc(509, 184, 60)
LV['amph'] = flatten_disc(140, 194, 64, level=hz_raw(140, 230))
LV['marche'] = flatten_rect(332, 396, 400, 468, level=max(hz_raw(366, 432), 1.2))
LV['etoile'] = flatten_disc(530, 360, 43)
LV['cour'] = flatten_rect(295, 527, 395, 583, mode='mid')
LV['temple'] = flatten_rect(302, 590, 387, 653, mode='max')
LV['hangar'] = flatten_rect(552, 30, 654, 88, mode='mid')
LV['thermes'] = flatten_rect(30, 150, 70, 228, mode='mid')
LV['serre'] = flatten_rect(161, 437, 225, 479, mode='mid')
LV['pont'] = None
# cratère
dcr = np.hypot(GX - 452, GY - 500)
Z = np.where(dcr < 30, Z - 5.5 * np.clip(1 - (dcr / 30) ** 2, 0, 1), Z)
# bassin du parc
dpo = np.hypot((GX - 108) / 24, (GY - 272) / 12)
pond_level = hz_raw(108, 272)
Z = np.where(dpo < 1.15, np.minimum(Z, pond_level - 0.5 * np.clip(1.15 - dpo, 0, 1) * 2), Z)

def hz(x, y): return hz_raw(x, y)

# ---------- scène ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'

def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c); return c
C_TER = coll('01 Terrain'); C_EAU = coll('02 Eau'); C_MAI = coll('03 Maisons'); C_BAT = coll('04 Grands batiments')
C_VEG = coll('05 Vegetation'); C_LOIN = coll('06 Ville au loin'); C_VOUTE = coll('07 Voute de la caverne'); C_CAM = coll('08 Arrets (cameras)'); C_DIV = coll('09 Divers')

def mat(name, col, emit=0.0, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*col, 1); return m
M = dict(
    roche=mat('sol jardins en terrasses', (0.40, 0.47, 0.34)), maison=mat('maison poussiereuse', (0.55, 0.52, 0.47)), propre=mat('maison propre', (0.82, 0.74, 0.58)),
    bat=mat('grand batiment', (0.72, 0.66, 0.54)), toit=mat('toit', (0.50, 0.43, 0.32)), eau=mat('eau', (0.16, 0.42, 0.62), rough=0.25),
    voie=mat('voie sacree', (0.66, 0.60, 0.48)), pave=mat('pave', (0.58, 0.54, 0.46)), temple=mat('temple', (0.93, 0.90, 0.82)),
    v0=mat('arbre zone loin d Elyra', (0.16, 0.42, 0.20)), v1=mat('arbre zone moyenne', (0.16, 0.42, 0.20)), v2=mat('arbre zone pres d Elyra', (0.16, 0.42, 0.20)),
    cx1=mat('cristal geant turquoise', (0.10, 0.85, 1.0), emit=0.9), cx2=mat('cristal geant violet', (0.55, 0.25, 1.0), emit=0.9), cx3=mat('cristal geant ambre', (1.0, 0.62, 0.15), emit=0.9), marbre=mat('pilier de la voute', (0.86, 0.84, 0.78)),
    tronc=mat('tronc', (0.30, 0.24, 0.18)), verre=mat('serre', (0.55, 0.78, 0.74), rough=0.2), bois=mat('bois', (0.48, 0.38, 0.26)),
    automate=mat('laiton', (0.72, 0.56, 0.26)), golemE=mat('golem d Elyra', (0.62, 0.60, 0.54)), cristal=mat('cristal Elyra', (1, 1, 1), emit=4),
    raban=mat('cristal Raban', (0.85, 0.15, 0.2), emit=3), pilier=mat('pilier', (0.30, 0.31, 0.37)), allume=mat('pilier allume', (1.0, 0.9, 0.6), emit=3),
    loin=mat('ville au loin', (0.40, 0.38, 0.35)), voute=mat('voute', (0.18, 0.17, 0.16)), feu=mat('feu', (1.0, 0.5, 0.15), emit=3),
    etal1=mat('etal rouge', (0.60, 0.28, 0.25)), etal2=mat('etal bleu', (0.25, 0.42, 0.55)), etal3=mat('etal ocre', (0.62, 0.52, 0.22)), noir=mat('trou', (0.02, 0.02, 0.02)),
)

def add_mesh(name, verts, faces, material, collection, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); collection.objects.link(ob); me.materials.append(material)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def box(name, cx, cy, w, d, z0, z1, rot=0.0, material=None, collection=None):
    """cx,cy,w,d en unités du plan ; z en mètres ; rot = angle du plan (radians, sens écran)"""
    c, s = math.cos(rot), math.sin(rot); vs = []
    for z in (z0, z1):
        for (u, v) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            px, py = cx + u * c - v * s, cy + u * s + v * c
            vs.append((wx(px), wy(py), z))
    fs = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return add_mesh(name, vs, fs, material or M['bat'], collection or C_BAT)

def rect(name, x0, y0, x1, y1, z0, z1, material=None, collection=None):
    return box(name, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z0, z1, 0, material, collection)

def cyl(name, cx, cy, r, z0, z1, n=20, material=None, collection=None, r_top=None):
    r_top = r if r_top is None else r_top; vs = []; fs = []
    for k in range(n):
        a = 2 * math.pi * k / n
        vs.append((wx(cx + math.cos(a) * r), wy(cy + math.sin(a) * r), z0))
    for k in range(n):
        a = 2 * math.pi * k / n
        vs.append((wx(cx + math.cos(a) * r_top), wy(cy + math.sin(a) * r_top), z1))
    for k in range(n):
        k2 = (k + 1) % n; fs.append((k, n + k, n + k2, k2))
    fs.append(tuple(range(n))); fs.append(tuple(range(2 * n - 1, n - 1, -1)))
    return add_mesh(name, vs, fs, material or M['bat'], collection or C_BAT)

def ground_minmax(cx, cy, w, d, rot=0.0):
    c, s = math.cos(rot), math.sin(rot); hs = []
    for (u, v) in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5), (0, 0), (0, -.5), (0, .5), (-.5, 0), (.5, 0)):
        hs.append(hz(cx + u * w * c - v * d * s, cy + u * w * s + v * d * c))
    return min(hs), max(hs)

def building(name, x0, y0, x1, y1, h, material=None, roof=True, collection=None):
    """grand bâtiment : enfoncé dans la roche, toit plat avec un rebord"""
    lo, hi = ground_minmax((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
    top = hi + h
    rect(name, x0, y0, x1, y1, lo - 0.6, top, material or M['bat'], collection)
    if roof: rect(name + ' toit', x0 - 1.5, y0 - 1.5, x1 + 1.5, y1 + 1.5, top, top + 0.5, M['toit'], collection)
    return lo, hi, top

# ---------- terrain ----------
def grid_mesh(name, Zg, material, collection):
    ny, nx = Zg.shape
    V = np.empty((ny * nx, 3), dtype=np.float32)
    V[:, 0] = ((GX - CX) * SX).ravel(); V[:, 1] = (-(GY - CY) * SX).ravel(); V[:, 2] = Zg.ravel()
    ii, jj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
    a = (jj * nx + ii).ravel(); F = np.stack([a, a + nx, a + nx + 1, a + 1], axis=1).astype(np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate()
    ob = bpy.data.objects.new(name, me); collection.objects.link(ob); me.materials.append(material); return ob
grid_mesh('Terrain', Z, M['roche'], C_TER)

# ---------- eau ----------
def ribbon(name, P, width, zfun, material, collection, step=2.0, lift=0.0):
    pts = []
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        L = math.hypot(c - a, d - b); n = max(1, int(L / step))
        for k in range(n): pts.append((a + (c - a) * k / n, b + (d - b) * k / n))
    pts.append(tuple(P[-1])); vs = []; fs = []
    for k, (x, y) in enumerate(pts):
        x2, y2 = pts[min(k + 1, len(pts) - 1)]; x1, y1 = pts[max(k - 1, 0)]
        tx, ty = x2 - x1, y2 - y1; L = math.hypot(tx, ty) or 1; nxn, nyn = -ty / L, tx / L
        z = zfun(x, y) + lift
        vs.append((wx(x + nxn * width / 2), wy(y + nyn * width / 2), z)); vs.append((wx(x - nxn * width / 2), wy(y - nyn * width / 2), z))
    for k in range(len(pts) - 1): fs.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    return add_mesh(name, vs, fs, material, collection)
ribbon('Grand canal', D['canal'] + [[140, 800], [120, 960]], 24, lambda x, y: -0.45, M['eau'], C_EAU)
for i, S in enumerate(D['streams']):
    ribbon(f'Ruisseau {i+1}', S, 5.5, lambda x, y: hz(x, y), M['eau'], C_EAU, step=1.0, lift=0.2)
# chute d'eau (rideau vertical) + bassin
top_fall = hz(452, 60) + 0.5
ribbon_v = add_mesh("Chute d'eau", [(wx(430), wy(78), -0.4), (wx(450), wy(78), -0.4), (wx(452), wy(70), max(top_fall, 8)), (wx(432), wy(70), max(top_fall, 8))], [(0, 1, 2, 3)], M['eau'], C_EAU)
cyl('Bassin de la chute', 440, 84, 13, -0.5, -0.4, 24, M['eau'], C_EAU)
cyl('Bassin du parc', 108, 272, 20, pond_level - 0.5, pond_level - 0.25, 28, M['eau'], C_EAU)

# ---------- voie sacrée, ponts ----------
ribbon('Voie sacree', D['voie'], 14, hz, M['voie'], C_DIV, step=1.5, lift=0.24)
def xsec(a, b, c, d, e, f, g, h):
    den = (c - a) * (h - f) - (d - b) * (g - e)
    if abs(den) < 1e-9: return None
    t = ((e - a) * (h - f) - (f - b) * (g - e)) / den; u = ((e - a) * (d - b) - (f - b) * (c - a)) / den
    return (a + t * (c - a), b + t * (d - b)) if (0 < t < 1 and 0 <= u <= 1) else None
SP = D['stops']
for (s1, s2) in D['edges']:
    (a, b), (c, d) = SP[s1], SP[s2]
    for (e, f), (g, h) in zip(CANAL_IN[:-1], CANAL_IN[1:]):
        q = xsec(a, b, c, d, e, f, g, h)
        if q and math.hypot(q[0] - 358, q[1] - 262) > 30:
            ang = math.atan2(d - b, c - a); L = math.hypot(c - a, d - b); ux, uy = (c - a) / L, (d - b) / L
            zb = max(hz(q[0] + ux * 19, q[1] + uy * 19), hz(q[0] - ux * 19, q[1] - uy * 19), 0.9)
            box(f'Pont {s1}-{s2}', q[0], q[1], 40, 9, zb - 0.35, zb, ang, M['bois'], C_DIV)
            for sgn in (-1, 1): box(f'Pont {s1}-{s2} garde', q[0] - uy * 4.2 * sgn, q[1] + ux * 4.2 * sgn, 40, 0.6, zb, zb + 0.9, ang, M['bois'], C_DIV)
# place du pont (au croisement de la voie sacrée et du canal)
zp = max(hz(338, 262), hz(378, 262), 1.2) + 0.1
box('Place du pont', 358, 262, 34, 34, zp - 0.5, zp, math.pi / 4, M['pave'], C_DIV)
box('Passerelle du parc', 150, 326, 8, 17, hz(150, 316) + 0.05, hz(150, 316) + 0.3, -0.14, M['bois'], C_DIV)

# ---------- ruelles libres : aucun bloc sur un arrêt ou sur un chemin ----------
PTS = []
for (s1, s2) in D['edges']:
    (a, b_), (c, d) = SP[s1], SP[s2]; L = math.hypot(c - a, d - b_); n = max(1, int(L / 1.5))
    for k in range(n + 1): PTS.append((a + (c - a) * k / n, b_ + (d - b_) * k / n))
PTS = np.array(PTS)
def off_stream(x, y):
    for S in D['streams']:
        for it in range(10):
            d0 = dist_poly(S, np.array([x]), np.array([y]))[0]
            if d0 >= 8: break
            gx = dist_poly(S, np.array([x + 1]), np.array([y]))[0] - dist_poly(S, np.array([x - 1]), np.array([y]))[0]
            gy = dist_poly(S, np.array([x]), np.array([y + 1]))[0] - dist_poly(S, np.array([x]), np.array([y - 1]))[0]
            L = math.hypot(gx, gy)
            if L < 1e-6: gx, gy, L = 0.6, -0.8, 1.0
            x += gx / L * 1.5; y += gy / L * 1.5
    return x, y
SPX = {}
for key, (x, y) in SP.items():
    if key == 'mk': x += 8
    SPX[key] = off_stream(x, y)
STOPS = np.array(list(SPX.values()), dtype=float)
def clear_lot(x, y, a, hw=14.0, hd=11.0, margin=3.5):
    c, s = math.cos(a), math.sin(a)
    for it in range(18):
        dx = PTS[:, 0] - x; dy = PTS[:, 1] - y
        u = dx * c + dy * s; v = -dx * s + dy * c
        inside = (np.abs(u) < hw + margin) & (np.abs(v) < hd + margin)
        if not inside.any():
            if dist_poly(CANAL_IN, np.array([x]), np.array([y]))[0] < 25: return None
            return x, y
        k = int(np.argmin(np.where(inside, dx * dx + dy * dy, 1e9)))
        ex, ey = -dx[k], -dy[k]; L = math.hypot(ex, ey)
        if L < 0.5: ex, ey, L = -s, c, 1.0
        x += ex / L * 2.0; y += ey / L * 2.0
    return None
moved = dropped = 0; LOTS = []
for (x, y, a, kind, t, v) in D['lots']:
    q = clear_lot(x, y, a)
    if q is None: dropped += 1; continue
    if abs(q[0] - x) + abs(q[1] - y) > 0.1: moved += 1
    LOTS.append((q[0], q[1], a, kind, t, v))
print('maisons deplacees', moved, 'retirees', dropped, 'gardees', len(LOTS))

# ---------- maisons ----------
for k, (x, y, a, kind, t, v) in enumerate(LOTS):
    lo, hi = ground_minmax(x, y, 28, 22, a)
    if kind == 'maison':
        h = random.choice([4.6, 5.4, 6.2, 7.0, 7.8])
        box(f'Maison {k:03d}', x, y, 28, 22, lo - 0.5, hi + h, a, M['propre'] if t > 0.45 else M['maison'], C_MAI)
        box(f'Maison {k:03d} toit', x, y, 30, 24, hi + h, hi + h + 0.25, a, M['toit'], C_MAI)
    elif kind == 'rubble':
        for q in range(9):
            s = 2 + random.random() * 5
            box(f'Ruine {k:03d}-{q}', x + (random.random() - .5) * 24, y + (random.random() - .5) * 18, s, s, lo - 0.3, hi + 0.3 + random.random() * 1.6, random.random() * 3, M['maison'], C_MAI)
    else:
        box(f'Jardin {k:03d} ({kind})', x, y, 28, 22, lo - 0.5, hi + 0.25, a, M['pave'], C_MAI)
        c, s = math.cos(a), math.sin(a)
        for (u, w_, ww, dd) in ((0, -11, 28, 1), (0, 11, 28, 1), (-14, 0, 1, 22), (14, 0, 1, 22)):
            box(f'Jardin {k:03d} muret', x + u * c - w_ * s, y + u * s + w_ * c, ww, dd, hi + 0.25, hi + 0.95, a, M['maison'], C_MAI)
        if kind == 'potager':
            vm = M['v2'] if v > .55 else (M['v1'] if v > .25 else M['v0'])
            for i in range(3):
                for j in range(2):
                    u, w_ = -8.9 + i * 8.6, -5.3 + j * 10
                    box(f'Potager {k:03d}-{i}{j}', x + u * c - w_ * s, y + u * s + w_ * c, 7.2, 8.4, hi + 0.25, hi + 0.6, a, vm, C_VEG)

# ---------- végétation ----------
def tree_meshes():
    out = {}
    for key in ('v0', 'v1', 'v2'):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for vtx in bm.verts: vtx.co.z = vtx.co.z * 1.15 + 2.1
        me = bpy.data.meshes.new('houppier ' + key); bm.to_mesh(me); bm.free(); me.materials.append(M[key])
        for p in me.polygons: p.use_smooth = True
        out[key] = me
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.16, radius2=0.12, depth=1.6)
    for vtx in bm.verts: vtx.co.z += 0.8
    tr = bpy.data.meshes.new('tronc'); bm.to_mesh(tr); bm.free(); tr.materials.append(M['tronc'])
    return out, tr
CROWN, TRUNK = tree_meshes()
for k, (x, y, s, t) in enumerate(D['trees']):
    key = 'v2' if t > .55 else ('v1' if t > .25 else 'v0'); r = max(0.6, s * SX * 1.7); z = hz(x, y)
    if np.hypot(PTS[:, 0] - x, PTS[:, 1] - y).min() < (3.0 if s < 3.2 else 5.5) or np.hypot(STOPS[:, 0] - x, STOPS[:, 1] - y).min() < (6 if s < 3.2 else 13): continue
    if s < 3.2:   # haie, buisson
        o = bpy.data.objects.new(f'Buisson {k:03d}', CROWN[key]); o.location = (wx(x), wy(y), z - 1.3 * r); o.scale = (r, r, r * 0.8); C_VEG.objects.link(o); continue
    o = bpy.data.objects.new(f'Arbre {k:03d}', CROWN[key]); o.location = (wx(x), wy(y), z + 0.2); o.scale = (r, r, r); C_VEG.objects.link(o)
    o2 = bpy.data.objects.new(f'Arbre {k:03d} tronc', TRUNK); o2.location = (wx(x), wy(y), z - 0.2); o2.scale = (r, r, r * 1.1); C_VEG.objects.link(o2)

# ---------- grands lieux ----------
# Belvédère et ses jardins
zb = LV['belv']
rect('Belvedere terrasse', 277, 29, 393, 80, zb - 4, zb + 0.3, M['pave'])
for (x0, y0, x1, y1) in ((277, 29, 393, 30.5), (277, 29, 278.5, 80), (391.5, 29, 393, 80), (277, 78.5, 326, 80), (344, 78.5, 393, 80)):
    rect('Belvedere balustrade', x0, y0, x1, y1, zb + 0.3, zb + 1.3, M['bat'])
def gs(lx, ly, cx, cy, k): return cx + (lx - cx) * k, cy + (ly - cy) * k
for bx0 in (299, 343):
    for i in range(2):
        for j in range(2):
            x0, y0 = gs(bx0 + i * 15, 43 + j * 11, 335, 55, 1.35); x1, y1 = gs(bx0 + i * 15 + 13, 43 + j * 11 + 9, 335, 55, 1.35)
            rect('Belvedere massif', x0, y0, x1, y1, zb + 0.3, zb + 1.0, M['v0'], C_VEG)
for (tx, ty) in ((299, 41), (372, 41), (299, 67), (372, 67), (328, 42), (345, 42), (328, 66), (345, 66)):
    x, y = gs(tx, ty, 335, 55, 1.35)
    o = bpy.data.objects.new('Belvedere arbre', CROWN['v0']); o.location = (wx(x), wy(y), zb + 0.4); o.scale = (1.1, 1.1, 1.1); C_VEG.objects.link(o)
    o2 = bpy.data.objects.new('Belvedere arbre tronc', TRUNK); o2.location = (wx(x), wy(y), zb + 0.2); o2.scale = (1.1, 1.1, 1.2); C_VEG.objects.link(o2)
fx, fy = gs(336, 52, 335, 55, 1.35); cyl('Belvedere fontaine', fx, fy, 5, zb + 0.3, zb + 0.9, 16, M['bat']); cyl('Belvedere fontaine eau', fx, fy, 4, zb + 0.9, zb + 0.95, 16, M['eau'], C_EAU)

# Observatoire (L'Oeil)
zo = LV['obs']
cyl('Observatoire parvis', 509, 184, 60, zo - 3, zo + 0.3, 48, M['pave'])
for k in range(20):
    a = 2 * math.pi * k / 20; cyl('Observatoire colonne', 509 + math.cos(a) * 52, 184 + math.sin(a) * 52, 2.2, zo + 0.3, zo + 6.3, 10, M['temple'])
def ring(name, cx, cy, r0, r1, z0, z1, material, n=48):
    vs = []; fs = []
    for k in range(n):
        a = 2 * math.pi * k / n
        for (r, z) in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)): vs.append((wx(cx + math.cos(a) * r), wy(cy + math.sin(a) * r), z))
    for k in range(n):
        b0 = 4 * k; b1 = 4 * ((k + 1) % n)
        for (p, q) in ((0, 1), (1, 2), (2, 3), (3, 0)): fs.append((b0 + p, b0 + q, b1 + q, b1 + p))
    return add_mesh(name, vs, fs, material, C_BAT)
ring('Observatoire anneau', 509, 184, 49, 55, zo + 6.3, zo + 7.1, M['bat'])
cyl('Observatoire tour', 509, 184, 26, zo + 0.3, zo + 11, 32, M['bat'])
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=26 * SX)
for vtx in list(bm.verts):
    if vtx.co.z < -0.01: bm.verts.remove(vtx)
me = bpy.data.meshes.new('Observatoire coupole'); bm.to_mesh(me); bm.free(); me.materials.append(M['temple'])
o = bpy.data.objects.new('Observatoire coupole', me); o.location = (wx(509), wy(184), zo + 11); C_BAT.objects.link(o)
cyl("Observatoire l'oeil", 509, 184, 7, zo + 11 + 26 * SX - 0.3, zo + 11 + 26 * SX + 0.4, 16, M['cristal'])

# Amphithéâtre (La Lyre) : gradins au nord, scène au sud
za = LV['amph']
def half_ring(name, cx, cy, r0, r1, z0, z1, material):
    n = 28; vs = []; fs = []
    for k in range(n + 1):
        a = math.pi + math.pi * k / n
        for (r, z) in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)):
            vs.append((wx(cx + math.cos(a) * r), wy(cy + math.sin(a) * r), z))
    for k in range(n):
        b = 4 * k
        for (p, q) in ((0, 1), (1, 2), (2, 3), (3, 0)): fs.append((b + p, b + q, b + 4 + q, b + 4 + p))
    fs.append((0, 1, 2, 3)); fs.append((4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n))
    return add_mesh(name, vs, fs, material, C_BAT)
radii = [20, 28, 36, 44, 52, 60]
for i in range(5): half_ring(f'Amphitheatre gradin {i+1}', 140, 196, radii[i], radii[i + 1], za - 1, za + 0.7 * (i + 1), M['bat'])
half_ring('Amphitheatre mur du fond', 140, 196, 60, 63, za - 1, za + 6.5, M['bat'])
rect('Amphitheatre scene', 108, 198, 172, 220, za - 1, za + 1.0, M['pave'])
rect('Amphitheatre mur de scene', 108, 220, 172, 224, za - 1, za + 5.5, M['bat'])

# Parc de la Lyre : kiosque à musique
zk = hz(172, 298)
cyl('Kiosque socle', 172, 298, 10, zk - 0.5, zk + 0.5, 8, M['pave'])
for k in range(8):
    a = k * math.pi / 4 + .39; cyl('Kiosque poteau', 172 + math.cos(a) * 8.5, 298 + math.sin(a) * 8.5, .7, zk + 0.5, zk + 3.6, 6, M['bois'])
cyl('Kiosque toit', 172, 298, 11, zk + 3.6, zk + 5.4, 8, M['toit'], r_top=0.6)

# Grand marché
zm = LV['marche']
rect('Marche dalle', 332, 396, 400, 468, zm - 3, zm + 0.15, M['pave'])
for (px, py) in ((338, 400), (350, 400), (362, 400), (338, 410), (350, 410), (362, 410)): cyl('Halle poteau', px, py, .8, zm, zm + 4.5, 6, M['bois'])
rect('Halle toit', 335.5, 397.5, 364.5, 412.5, zm + 4.5, zm + 5.1, M['toit'])
rect('Four a pain', 383, 399, 396, 410, zm, zm + 2.6, M['bat']); cyl('Four a pain dome', 389.5, 404.5, 5.2, zm + 2.6, zm + 4.2, 12, M['toit'], r_top=1.2); cyl('Four a pain feu', 389.5, 411, 1.5, zm + 0.4, zm + 1.2, 8, M['feu'])
em = [M['etal1'], M['etal2'], M['etal3']]; n = 0
for y in (418, 431, 444, 457):
    for x in (338, 351, 374, 387):
        if y == 431 and x in (351, 374): continue
        rect('Etal comptoir', x, y + 2, x + 10, y + 5.5, zm + 0.15, zm + 1.05, M['bois'])
        for (px, py) in ((x + .5, y + .5), (x + 9.5, y + .5), (x + .5, y + 6.5), (x + 9.5, y + 6.5)): cyl('Etal poteau', px, py, .3, zm + 0.15, zm + 2.4, 5, M['bois'])
        rect('Etal toile', x - .5, y - .5, x + 10.5, y + 7.5, zm + 2.4, zm + 2.5, em[n % 3]); n += 1
cyl('Marche fontaine', 366, 434, 5, zm + 0.15, zm + 0.9, 16, M['bat']); cyl('Marche fontaine eau', 366, 434, 4.2, zm + 0.9, zm + 0.95, 16, M['eau'], C_EAU)
rect('Ponton', 304, 426, 333, 433, -0.1, 0.15, M['bois'], C_DIV)
box('Barque', 294, 444, 18, 6, -0.45, 0.05, math.radians(124), M['bois'], C_DIV)

# bâtiments du village
building('Auberge', 272, 211, 328, 247, 9.0)
building('Forge', 367, 91, 409, 122, 6.0); cyl('Forge cheminee', 400.6, 100.2, 4, hz(400, 100), hz(400, 100) + 11.5, 10, M['bat']); cyl('Forge feu', 400.6, 100.2, 2.6, hz(400, 100) + 11.5, hz(400, 100) + 11.8, 10, M['feu'])
building('Fonderie', 261, 130, 311, 162, 7.0); cyl('Fonderie four', 321, 145, 8, hz(321, 145) - 0.5, hz(321, 145) + 12.5, 14, M['bat'], r_top=5); cyl('Fonderie feu', 321, 145, 4.2, hz(321, 145) + 12.5, hz(321, 145) + 12.8, 12, M['feu'])
lo, hi, top = building('Moulin', 278, 369, 312, 395, 7.0)
# roue du moulin (dans le canal)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=2.6, radius2=2.6, depth=1.1)
me = bpy.data.meshes.new('Moulin roue'); bm.to_mesh(me); bm.free(); me.materials.append(M['bois'])
o = bpy.data.objects.new('Moulin roue', me); o.location = (wx(317), wy(382), 0.9); o.rotation_euler = (0, math.pi / 2, -math.atan2(425 - 360, 302 - 334) + math.pi / 2); C_BAT.objects.link(o)
zl = hz(156, 592)
for (px, py) in ((142, 584), (170, 584), (142, 601), (170, 601)): cyl('Lavoir poteau', px, py, .7, zl - 0.3, zl + 2.8, 6, M['bois'])
rect('Lavoir toit', 139, 581, 173, 604, zl + 2.8, zl + 3.2, M['toit']); rect('Lavoir bassin', 145, 587, 167, 598, zl - 0.2, zl + 0.2, M['eau'], C_EAU)
building('Ecole des apprentis', 578, 522, 620, 550, 8.0); rect('Ecole cour muret', 578, 551, 620, 565, hz(599, 558) - 0.3, hz(599, 558) + 1.0, M['maison'])
lo, hi, top = building('Maison du conseil', 459, 293, 505, 324, 9.5)
for k in range(7): cyl('Conseil colonne', 462 + k * 6.7, 328, 1.3, hz(462 + k * 6.7, 328) - 0.3, top, 8, M['temple'])
rect('Conseil fronton', 458, 324, 506, 331, top, top + 0.8, M['toit'])
building('Atelier des golems', 584, 97, 651, 131, 8.0)
for (px, py) in ((592, 138), (604, 142), (636, 137), (645, 142)): cyl('Atelier piece', px, py, 2.6, hz(px, py), hz(px, py) + 0.5, 10, M['automate'], C_DIV)
building('Arsenal', 494, 452, 567, 478, 8.5)
zy = hz(530, 489); rect('Arsenal cour muret', 494, 498, 567, 499.5, zy - 0.3, zy + 1.6, M['maison'])
box('Baliste affut', 517, 489, 4, 16, zy, zy + 1.2, 0, M['bois'], C_DIV); box('Baliste arc', 517, 483, 22, 1.5, zy + 1.1, zy + 1.5, 0, M['bois'], C_DIV)
for k in range(5): box('Carreaux', 541 + k * 5, 488, 1.2, 12, zy, zy + 0.5, 0, M['pilier'], C_DIV)
lo, hi, top = building('Grand laboratoire', 31, 465, 99, 504, 9.5)
cyl('Laboratoire cheminee', 106, 474, 7, hz(106, 474) - 0.5, hz(106, 474) + 17, 14, M['bat'], r_top=4.5); cyl('Laboratoire lueur', 106, 474, 3.6, hz(106, 474) + 17, hz(106, 474) + 17.3, 12, mat('lueur verte', (0.45, 0.95, 0.78), emit=3))
for k in range(4): cyl('Alambic', 42 + k * 15.6, 514, 3.6, hz(42 + k * 15.6, 514), hz(42 + k * 15.6, 514) + 2.2, 10, M['automate'], C_DIV, r_top=1.2)
# Serres du Chaudron
zs = LV['serre']; rect('Serre', 161.5, 437, 224.5, 479, zs - 0.4, zs + 3.6, M['verre']); rect('Serre faite', 161.5, 453, 224.5, 463, zs + 3.6, zs + 5.0, M['verre'])
# Thermes
zt = LV['thermes']
rect('Thermes sol', 30, 150, 70, 228, zt - 2, zt + 0.3, M['pave'])
for (x0, y0, x1, y1) in ((30, 150, 70, 152), (30, 226, 70, 228), (30, 150, 32, 228)): rect('Thermes mur', x0, y0, x1, y1, zt + 0.3, zt + 4.5, M['bat'])
for k in range(8): cyl('Thermes colonne', 69, 154 + k * 10.3, 1.2, zt + 0.3, zt + 4.5, 8, M['temple'])
rect('Thermes linteau', 67.5, 150, 70.5, 228, zt + 4.5, zt + 5.1, M['toit'])
for py in (156, 192): rect('Thermes bassin', 35, py, 65, py + 30, zt + 0.3, zt + 0.42, M['eau'], C_EAU)
# Hangar : les golems d'Elyra endormis, marques du corbeau de Grosbec (Bible 0b.7 quater)
zh = LV['hangar']
for (x0, y0, x1, y1) in ((556, 34, 650, 36), (648, 34, 650, 84), (556, 82, 650, 84), (556, 34, 558, 51), (556, 67, 558, 84)): rect('Hangar mur', x0, y0, x1, y1, zh - 1.5, zh + 10, M['bat'])
rect('Hangar linteau', 556, 51, 558, 67, zh + 7, zh + 10, M['bat']); rect('Hangar toit', 554, 32, 652, 86, zh + 10, zh + 10.6, M['toit']); rect('Hangar sol', 556, 34, 650, 84, zh - 1.5, zh + 0.1, M['pave'])
for i in range(6):
    x = 570 + i * 14
    for gy in (40, 54, 68):
        cyl("Golem d'Elyra endormi corps", x, gy, 4.6, zh + 0.1, zh + 2.6, 10, M['golemE'], C_DIV, r_top=3.6); cyl("Golem d'Elyra endormi tete", x, gy, 2.0, zh + 2.6, zh + 3.4, 8, M['golemE'], C_DIV)
        box('Corbeau peint', x, gy + 4.2, 3, 0.4, zh + 1.4, zh + 2.2, 0, M['noir'], C_DIV)
# Tour des guetteurs
ztw = hz(615, 351)
cyl('Tour socle rocheux', 615, 351, 24, ztw - 2.5, ztw + 2.5, 14, M['roche'], r_top=19)
cyl('Tour des guetteurs', 615, 351, 16, ztw + 2.0, ztw + 24, 20, M['bat'])
cyl('Tour chemin de ronde', 615, 351, 19, ztw + 24, ztw + 24.6, 20, M['toit'])
for k in range(16):
    if k % 2 == 0:
        a = k * math.pi / 8; box('Tour creneau', 615 + math.cos(a) * 17.5, 351 + math.sin(a) * 17.5, 3.4, 5, ztw + 24.6, ztw + 25.8, a, M['bat'])
cyl('Salle des cartes', 615, 351, 10.5, ztw + 24.6, ztw + 28, 16, M['bat']); cyl('Salle des cartes toit', 615, 351, 12.5, ztw + 28, ztw + 31, 16, M['toit'], r_top=0.6)
box('Entree du dedale', 588, 368, 12, 8, ztw - 1.5, ztw + 2.6, 0.5, M['noir'])
# Place de l'Etoile
ze = LV['etoile']
cyl("Place de l'Etoile", 530, 360, 42, ze - 2, ze + 0.12, 40, M['pave'])
vs = []; n = 16
for k in range(n):
    a = k * math.pi / 8 - math.pi / 2; q = 12 if k % 2 else 34
    vs.append((wx(530 + math.cos(a) * q), wy(360 + math.sin(a) * q), ze + 0.2))
add_mesh("Etoile au sol", vs, [tuple(range(n - 1, -1, -1))], M['temple'], C_BAT)
cyl('Etoile bassin', 530, 360, 7.2, ze + 0.12, ze + 0.8, 16, M['bat']); cyl('Etoile bassin eau', 530, 360, 6.2, ze + 0.8, ze + 0.85, 16, M['eau'], C_EAU)
# Citerne, mémorial
zc = hz(430, 298); cyl('Citerne margelle', 430, 298, 9, zc - 1, zc + 1.0, 16, M['bat']); cyl('Citerne puits', 430, 298, 6.5, zc + 0.95, zc + 1.02, 16, M['noir'])
zmm = hz(422, 598); cyl('Memorial socle', 422, 598, 8, zmm - 0.5, zmm + 0.5, 8, M['pave']); box('Memorial stele', 422, 597.5, 5, 2, zmm + 0.5, zmm + 3.2, 0, M['temple'])
# Cratère : gravats
for k in range(40):
    a = random.random() * 6.283; q = 27 + random.random() * 14; x, y = 452 + math.cos(a) * q, 500 + math.sin(a) * q; s = 2 + random.random() * 5
    box('Cratere gravats', x, y, s, s, hz(x, y) - 0.3, hz(x, y) + 0.3 + random.random() * 1.5, random.random() * 3, M['maison'], C_DIV)
# Cour d'Elyra
zcour = LV['cour']
rect("Cour d'Elyra", 295, 527, 395, 583, zcour - 3, zcour + 0.15, M['pave'])
for (px, py) in ((310, 555), (380, 555)):
    cyl('Cour bassin', px, py, 6.5, zcour + 0.15, zcour + 0.7, 16, M['bat']); cyl('Cour bassin eau', px, py, 5.5, zcour + 0.7, zcour + 0.75, 16, M['eau'], C_EAU)
# Temple d'Elyra
zt2 = max(LV['temple'], zcour + 1.2)
rect('Temple podium', 302, 590, 387, 653, zcour - 3, zt2 + 0.6, M['temple'])
rect('Temple marches', 330, 583, 360, 590, zcour - 1, zcour + 0.15 + (zt2 + 0.6 - zcour) / 2, M['temple'])
cols = [(x, 594) for x in np.linspace(306, 383, 10)] + [(x, 649) for x in np.linspace(306, 383, 10)] + [(306, y) for y in np.linspace(603, 640, 5)] + [(383, y) for y in np.linspace(603, 640, 5)]
for (px, py) in cols: cyl('Temple colonne', px, py, 1.7, zt2 + 0.6, zt2 + 11.6, 10, M['temple'])
rect('Temple toit', 302, 590, 387, 653, zt2 + 11.6, zt2 + 13.0, M['temple'])
for (x0, y0, x1, y1) in ((317, 603, 319, 640), (370, 603, 372, 640), (317, 638, 372, 640), (317, 603, 337, 605), (352, 603, 372, 605)): rect('Temple cella mur', x0, y0, x1, y1, zt2 + 0.6, zt2 + 11.6, M['temple'])
def crystal(name, x, y, z, r, h, material):
    vs = [(wx(x), wy(y), z)] + [(wx(x + math.cos(a) * r), wy(y + math.sin(a) * r), z + h * .45) for a in [k * math.pi / 3 for k in range(6)]] + [(wx(x), wy(y), z + h)]
    fs = [(0, 1 + (k + 1) % 6, 1 + k) for k in range(6)] + [(7, 1 + k, 1 + (k + 1) % 6) for k in range(6)]
    return add_mesh(name, vs, fs, material, C_DIV)
crystal('Elyra (cristal)', 334, 622, zt2 + 1.2, 5, 5.5, M['cristal']); crystal('Raban dans son cristal', 357, 622, zt2 + 1.0, 4.5, 4.6, M['raban'])
for (ax, ay) in ((312, 566), (380, 578), (316, 604), (376, 612), (346, 640), (300, 590), (392, 596)):
    x, y = gs(ax, ay, 345, 590, 1.85); z = hz(x, y)
    if 302 < x < 387 and 590 < y < 653: z = zt2 + 0.6
    cyl("Petit golem d'Elyra corps", x, y, 1.6, z, z + 1.5, 8, M['golemE'], C_DIV, r_top=1.2); cyl("Petit golem d'Elyra tete", x, y, .9, z + 1.5, z + 2.0, 8, M['golemE'], C_DIV)
# Piliers géants qui portent la voûte (les 4 du plan + d'autres au loin) et cristaux géants
def ceil_z(X, Y): return 62 - 74.8 * max(0.0, math.hypot(X, Y) / 180.0 - 0.55) ** 1.6
def spike(name, X, Y, Z, r, h, material, collection, down=False, tilt=(0.0, 0.0)):
    """cristal : pointe à 6 côtés ; (X, Y, Z) en mètres = le pied (ou l'attache au plafond si down)"""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * 0.12, depth=h)
    for v in bm.verts: v.co.z += h / 2
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(material)
    o = bpy.data.objects.new(name, me); o.location = (X, Y, Z); o.rotation_euler = ((math.pi if down else 0) + tilt[0], tilt[1], random.random() * 6.28); collection.objects.link(o); return o
CXM = ['cx1', 'cx2', 'cx3', 'cx1', 'cx2']
def cluster_up(name, px, py, z, size, collection=None):
    rr = random.Random(int(px * 7 + py * 13))
    for k in range(5):
        a = k * 1.2566 + rr.uniform(-.3, .3); d = 0 if k == 0 else size * 0.22
        h = size * (1.0 if k == 0 else rr.uniform(0.45, 0.8))
        spike(name, wx(px) + math.cos(a) * d, wy(py) + math.sin(a) * d, z - 0.3, size * 0.16, h, M[CXM[(k + int(px)) % 5]], collection or C_DIV, tilt=(0 if k == 0 else math.sin(a) * 0.35, 0 if k == 0 else -math.cos(a) * 0.35))
def cluster_down(name, X, Y, size, collection):
    rr = random.Random(int(X * 3 + Y * 5)); zc0 = ceil_z(X, Y) + 2
    for k in range(rr.randint(4, 7)):
        a = rr.uniform(0, 6.28); d = 0 if k == 0 else rr.uniform(0.1, 0.35) * size
        h = size * (1.0 if k == 0 else rr.uniform(0.35, 0.75))
        spike(name, X + math.cos(a) * d, Y + math.sin(a) * d, zc0, size * 0.11, h, M[CXM[(k + int(abs(X))) % 5]], collection, down=True, tilt=(rr.uniform(-.12, .12), rr.uniform(-.12, .12)))
def giant_pillar(name, px, py, lit, collection):
    X, Y = wx(px), wy(py); z = hz(px, py); top = ceil_z(X, Y)
    cyl(name + ' socle', px, py, 26, z - 2, z + 1.2, 28, M['marbre'], collection); cyl(name + ' base', px, py, 20, z + 1.2, z + 3.2, 28, M['marbre'], collection, r_top=15)
    cyl(name + ' fut', px, py, 15, z + 3.2, top - 9, 28, M['marbre'], collection, r_top=13)
    for zz in (z + 12, z + 24, z + 36): cyl(name + ' anneau', px, py, 16.5, zz, zz + 0.9, 28, M['marbre'], collection)
    cyl(name + ' chapiteau', px, py, 13, top - 9, top + 4, 28, M['marbre'], collection, r_top=34)
    for k in range(6):
        a = k * math.pi / 3
        spike(name + (' cristal allume' if lit else ' cristal eteint'), X + math.cos(a) * 3.6, Y + math.sin(a) * 3.6, z + 7.5, 0.55, 3.2, M['allume'] if lit else M['pilier'], collection, tilt=(math.sin(a) * 0.5, -math.cos(a) * 0.5))
for i, (px, py, lit) in enumerate(D['pillars']): giant_pillar(f'Pilier de la voute {i+1}', px, py, lit, C_BAT)
for i, (px, py) in enumerate([(-120, 120), (-150, 480), (100, -140), (420, -170), (800, 60), (830, 420), (780, 760), (380, 860), (60, 840), (-190, 760)]):
    giant_pillar(f'Pilier de la voute au loin {i+1}', px, py, False, C_LOIN)
# cristaux géants : au plafond (à la place des stalactites) et sur les fontaines, les places, le parvis
rngc = random.Random(11)
cluster_down('Cristal geant du plafond (centre)', -4.0, -6.0, 30.0, C_VOUTE)
for k in range(34):
    X, Y = rngc.uniform(-120, 120), rngc.uniform(-120, 120)
    cluster_down('Cristal geant du plafond', X, Y, rngc.uniform(9, 20), C_VOUTE)
fxb, fyb = gs(336, 52, 335, 55, 1.35)
for (px, py, z, size) in [(530, 360, ze + 0.8, 5.0), (366, 434, zm + 0.9, 3.6), (fxb, fyb, zb + 0.9, 3.0), (108, 272, pond_level - 0.3, 4.2), (310, 555, zcour + 0.7, 3.4), (380, 555, zcour + 0.7, 3.4),
                          (112, 226, za, 3.0), (168, 226, za, 3.0), (452, 150, zo + 0.3, 3.6), (566, 150, zo + 0.3, 3.6), (452, 218, zo + 0.3, 3.6), (566, 218, zo + 0.3, 3.6),
                          (300, 588, zcour + 0.15, 3.8), (390, 588, zcour + 0.15, 3.8)]:
    cluster_up('Cristal geant', px, py, z, size)

# ---------- ville au loin (hors du quartier visité) ----------
rng = random.Random(3); n = 0
for gy in range(-228, 930, 33):
    for gx in range(-228, 910, 37):
        x = gx + rng.uniform(-9, 9); y = gy + rng.uniform(-8, 8)
        if 6 < x < 674 and 10 < y < 690: continue
        if dist_poly(CANAL, np.array([x]), np.array([y]))[0] < 26: continue
        w, d = rng.uniform(24, 34), rng.uniform(20, 28); a = rng.uniform(0, 3.14)
        lo, hi = ground_minmax(x, y, w, d, a)
        if hi - lo > 6: continue
        box(f'Loin {n:04d}', x, y, w, d, lo - 0.5, hi + rng.choice([4.6, 5.4, 6.2, 7, 7.8, 9.5]), a, M['loin'], C_LOIN); n += 1
print('maisons au loin', n)

# ---------- voûte de la caverne ----------
nv = 60; vs = []; fs = []; rng = random.Random(5)
for j in range(nv + 1):
    for i in range(nv + 1):
        x = -420 + i * 14; y = -410 + j * 14
        d = math.hypot((x) / 300, (y) / 300)
        z = 62 - 34 * max(0, d - 0.55) ** 1.6 * 2.2 + 5 * math.sin(x * .031) * math.cos(y * .027) + rng.uniform(-1.5, 1.5)
        vs.append((x * 1.0 * 0.6, y * 1.0 * 0.6, z))
for j in range(nv):
    for i in range(nv):
        a = j * (nv + 1) + i; fs.append((a, a + 1, a + nv + 2, a + nv + 1))
add_mesh('Voute', vs, fs, M['voute'], C_VOUTE, smooth=True)

# ---------- arrêts : une caméra panoramique par arrêt ----------
NOMS = dict(b1='Belvedere', b2='Escalier du belvedere', w1="Chute d'eau", b4='Place du pont', a='Sortie de la Lyre', o="Pied de l'observatoire", v='Voie sacree haut',
            e="Place de l'Etoile", c='Jardins du Chaudron', t='Serres', k='Cratere', y1="Cour d'Elyra", y2='Dans le temple', n1='Quartier nord-ouest', p1='Pilier nord-ouest',
            n4='Ruelle haute', a2='Gradins de la Lyre', wl1='Parc cote ouest', wl2='Sous le parc', g2='Jardins hauts', g3='Jardins bas', p3='Pilier sud-ouest', g4='Rive sud-ouest',
            s1='Jardins du temple ouest', s2='Derriere le temple ouest', s3='Rive du temple', s4='Entree de la cour', s5='Derriere le temple est', s6='Quartier propre', p4='Pilier allume',
            e2='Pilier est', e3='Sous la tour des guetteurs', e4='Arsenal', ne1='Porte du hangar', ne2='Atelier des golems', o2="Derriere l'observatoire", m2='Rive ouest',
            v2='Voie sacree bas', m4='Quai du marche', pk='Parc de la Lyre', ab='Auberge', fg='Forge et fonderie', mk='Grand marche', lb='Grand laboratoire')
PLAT = [('r', (277, 29, 393, 80), zb + 0.3), ('r', (332, 396, 400, 468), zm + 0.15), ('r', (295, 527, 395, 583), zcour + 0.15), ('r', (302, 590, 387, 653), zt2 + 0.6),
        ('d', (530, 360, 42), ze + 0.12), ('d', (509, 184, 60), zo + 0.3), ('r', (108, 198, 172, 220), za + 1.0), ('l', (358, 262, 24), zp)]
def stand(x, y):
    z = hz(x, y)
    for kind, p, top in PLAT:
        if kind == 'r' and p[0] <= x <= p[2] and p[1] <= y <= p[3]: z = max(z, top)
        if kind == 'd' and math.hypot(x - p[0], y - p[1]) <= p[2]: z = max(z, top)
        if kind == 'l' and abs(x - p[0]) + abs(y - p[1]) <= p[2]: z = max(z, top)
    return z
POS = {}
for i, (key, (x, y)) in enumerate(sorted(SP.items())):
    x, y = SPX[key]; z = stand(x, y); POS[key] = (x, y, z)
    cam = bpy.data.cameras.new(f'Arret {key}'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; cam.clip_start = 0.05; cam.clip_end = 2000
    ob = bpy.data.objects.new(f'Arret {i+1:02d} {key} - {NOMS.get(key, key)}', cam); ob.location = (wx(x), wy(y), z + 1.6); ob.rotation_euler = (math.pi / 2, 0, 0)
    ob['arret'] = key; C_CAM.objects.link(ob)

# caméras de contrôle
def look_at(ob, target):
    d = Vector(target) - ob.location; ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.cameras.new('Vue ensemble'); cam.lens = 30; cam.clip_end = 3000
ob = bpy.data.objects.new('Vue ensemble', cam); ob.location = (-30, -150, 105); C_CAM.objects.link(ob); look_at(ob, (0, -6, 4)); sc.camera = ob
cam = bpy.data.cameras.new('Vue de dessus'); cam.type = 'ORTHO'; cam.ortho_scale = 142; cam.clip_end = 3000
ob = bpy.data.objects.new('Vue de dessus', cam); ob.location = (0, 0, 200); C_CAM.objects.link(ob)

# lumière
sun = bpy.data.lights.new('Soleil de travail', 'SUN'); sun.energy = 2.5; sun.angle = 0.2
so = bpy.data.objects.new('Soleil de travail', sun); so.rotation_euler = (math.radians(50), 0, math.radians(-40)); sc.collection.objects.link(so)
w = bpy.data.worlds.new('Monde'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.6, 0.7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.55

bpy.ops.wm.save_as_mainfile(filepath=HERE+'/Brumeval ville d en bas maquette.blend')
print('objets', len(bpy.data.objects))
