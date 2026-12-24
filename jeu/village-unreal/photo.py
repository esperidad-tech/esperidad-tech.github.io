"""Une photo du village (calculée par Blender, PAS par Unreal). python3 photo.py L H finesse "Vue" ["nom@x,y,z,cap,pente,focale" ...]
Le soleil du matin, le ciel, et la brume calculée comme dans Unreal (brume de hauteur, plus épaisse tout autour du village)."""
import bpy, sys, math, os, numpy as np, time
from mathutils import Vector, Matrix, Euler
OUT = '/home/claude/vrai/'; a = sys.argv[1:]; W, H, S = int(a[0]), int(a[1]), int(a[2]); os.makedirs(OUT+'photos', exist_ok=True)
if len(a) > 4:
    import subprocess
    for n in a[3:]: r = subprocess.run([sys.executable, __file__, *a[:3], n], capture_output=True, text=True); print(((r.stdout.strip().splitlines() or ['?'])[-1]), '' if r.returncode == 0 else r.stderr[-400:], flush=True)
    sys.exit()
t0 = time.time(); nom = a[3]; bpy.ops.wm.open_mainfile(filepath=OUT+'Village vrai.blend'); D = bpy.data; sc = bpy.context.scene; r = sc.render
if '@' in nom:
    nom, p = nom.split('@'); x, y, z, cap, pen, foc = map(float, p.split(',')); c = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(c); c.data.lens = foc; c.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(cap), 4, 'Z') @ Matrix.Rotation(math.radians(90+pen), 4, 'X')
else:
    dec = (0, 0, 0)
    if '+' in nom: nom, q = nom.split('+'); dec = tuple(map(float, q.split(',')))          # « Vue+dx,dy,dz » : la même vue, un peu décalée
    c = D.objects[nom]; c.matrix_world = Matrix.Translation(dec) @ c.matrix_world
sc.camera = c; c.data.clip_start = .05; c.data.clip_end = 600; c.data.dof.use_dof = False; bpy.context.view_layer.update()
P = c.matrix_world.translation.copy(); F = -(c.matrix_world.to_3x3().col[2]); ang = math.atan(18/c.data.lens)*1.12+.05
SUN = Vector(eval(os.environ.get('SOLEIL', '(-.80, .42, -.45)'))).normalized()
# ---- les maisons grandes ouvertes : on y remet ce qu'il y a dedans, si on est devant
import json
for b_ in json.load(open('/home/claude/village3d/sortie/lieux.json')):
    if b_['id'] == 'forge' and math.hypot(b_['x']-P.x, b_['y']-P.y) < 26 and P.z < 20:
        with D.libraries.load(OUT+'maisons/Forge.blend') as (a_, d_): d_.collections = [c_ for c_ in a_.collections if c_[:2] in ('04', '05')]
        for c_ in d_.collections: sc.collection.children.link(c_)
        bpy.context.view_layer.update()
# ---- ce que la caméra ne voit pas, et qui n'y fait pas d'ombre, s'en va
def garde(p, R, ombre):
    d = p-np.array(P); L = np.linalg.norm(d, axis=1)+1e-6; cs = np.clip(d @ np.array(F)/L, -1, 1); an = np.arccos(cs); return (an-np.arcsin(np.minimum(1, R/L)) < ang) | (L-R < ombre)
nat = D.collections['10 Nature (modeles)']; [s.collection.children.unlink(nat) for s in D.scenes if nat.name in s.collection.children]; NAT = {o for q in nat.children for o in q.objects}
for o in list(D.objects):
    if o in NAT: continue
    if o.name.startswith(('Bonhomme', 'Modele')): D.objects.remove(o); continue
    if o.type == 'LIGHT': D.objects.remove(o); continue
    if o.type != 'MESH' or o.modifiers or not o.users_scene: continue
    bb = [o.matrix_world @ Vector(v) for v in o.bound_box]; m = sum(bb, Vector())/8; ra = max((v-m).length for v in bb); L = (m-P).length
    sol_ = o.name.startswith(('Paves', 'Terrain', 'Riviere')); dedans = 'interieur' in o.name
    if not garde(np.array([m]), ra, 1 if sol_ else 12 if dedans or ra < 1.5 else 34)[0] or (L-ra > 60 and ra < .9) or (dedans and (L-ra > 24 or P.z > 45)) or (P.z > 45 and ra < .7): D.objects.remove(o)
for q_ in [o for o in D.objects if o.name.startswith(('Paves', 'Terrain'))]:
    te = q_.data; nf = len(te.polygons); ce = np.empty(nf*3); te.polygons.foreach_get('center', ce); ce = ce.reshape(-1, 3); g = garde(ce, .5, 6)       # du terrain et des pavés, seulement ce qu'on voit
    if q_.name.startswith('Paves'): nz = np.empty(nf*3); te.polygons.foreach_get('normal', nz); g &= (nz.reshape(-1, 3)[:, 2] > .8) | (np.linalg.norm(ce-np.array(P), axis=1) < 28)      # au loin, le dessus suffit
    if g.mean() > .8: continue
    import bmesh
    b = bmesh.new(); b.from_mesh(te); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(~g)[0]], context='FACES'); b.to_mesh(te); b.free()
# ---- les pierres des murs qu'on voit de dos ou qui sont hors du cadre : le mur plein, derrière, fait toujours l'ombre
MAIGRE = bool(os.environ.get('MAIGRE'))          # pour les vues très larges : on enlève aussi le dos des toits, et une partie des herbes au loin
for q_ in [o for c_ in (('02 Batiments', '02b Toits') if MAIGRE else ('02 Batiments',)) for o in D.collections[c_].objects if o.type == 'MESH' and len(o.data.polygons) > (3000 if MAIGRE else 20000)]:
    te = q_.data; nf = len(te.polygons); W_ = np.array(q_.matrix_world); ce = np.empty(nf*3); te.polygons.foreach_get('center', ce); ce = ce.reshape(-1, 3) @ W_[:3, :3].T+W_[:3, 3]; nz = np.empty(nf*3); te.polygons.foreach_get('normal', nz); nz = nz.reshape(-1, 3) @ W_[:3, :3].T; mi_ = np.empty(nf, int); te.polygons.foreach_get('material_index', mi_); pi_ = [i for i, m_ in enumerate(te.materials) if m_ and (m_.name.startswith('Pierre') or MAIGRE)]
    d_ = ce-np.array(P); d_ /= np.linalg.norm(d_, axis=1, keepdims=True)+1e-6; ote = np.isin(mi_, pi_) & (((nz*d_).sum(1) > .12) | ~garde(ce, .3, 4))
    if ote.sum() < 5000: continue
    import bmesh
    b = bmesh.new(); b.from_mesh(te); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(ote)[0]], context='FACES'); b.to_mesh(te); b.free()
for m in list(D.meshes):
    if not m.users: D.meshes.remove(m)
print('triangles gardes', sum(len(m.polygons) for m in D.meshes)/1e6, flush=True)
Z = np.load(OUT+'semis.npz'); tot = 0
GROS = {'Sapin grand':12, 'Sapin moyen':6, 'Arbre':6, 'Arbre dore':6, 'Buisson rond':1.6, 'Tronc couche':3}; [GROS.pop(k, 0) for k in ()]; LOIN = {'Gravier':30, 'Herbe joint':34, 'Mousse':34, 'Caillou':60, 'Herbe rase':60, 'Ecorces':45, 'Pre ras':80}; rng = np.random.default_rng(3)
def grappe(k, p):
    m = D.meshes.new('S '+k); m.from_pydata([tuple(q) for q in p[:, :3]], [], []); at = m.attributes.new('rot', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', p[:, 3:6].astype(np.float32).ravel()); at = m.attributes.new('ech', 'FLOAT', 'POINT'); at.data.foreach_set('value', p[:, 6].astype(np.float32)); at = m.attributes.new('num', 'INT', 'POINT'); at.data.foreach_set('value', p[:, 7].astype(np.int32))
    o = D.objects.new('S '+k, m); sc.collection.objects.link(o); g = D.node_groups.new('S '+k, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes.new; e, s, i, ci = N('NodeGroupInput'), N('NodeGroupOutput'), N('GeometryNodeInstanceOnPoints'), N('GeometryNodeCollectionInfo'); l = g.links.new
    ci.inputs[0].default_value = D.collections['N '+k]; ci.inputs[1].default_value = True; ci.inputs[2].default_value = True; i.inputs['Pick Instance'].default_value = True
    def att(n, t): q = N('GeometryNodeInputNamedAttribute'); q.data_type = t; q.inputs['Name'].default_value = n; return q.outputs['Attribute']
    er = N('FunctionNodeEulerToRotation'); l(att('rot', 'FLOAT_VECTOR'), er.inputs[0]); l(er.outputs[0], i.inputs['Rotation']); l(att('ech', 'FLOAT'), i.inputs['Scale']); l(att('num', 'INT'), i.inputs['Instance Index']); mp = N('GeometryNodeMeshToPoints'); l(e.outputs[0], mp.inputs['Mesh']); l(mp.outputs[0], i.inputs['Points']); l(ci.outputs[0], i.inputs['Instance']); l(i.outputs[0], s.inputs[0]); md = o.modifiers.new('S', 'NODES'); md.node_group = g
for k_ in Z.files:
    k = k_.replace('_', ' '); p = Z[k_]
    if not len(p): continue
    R = GROS.get(k, .6); g = garde(p[:, :3], R, 45 if R > 4 else 9 if R > .9 else 3.5); L = np.linalg.norm(p[:, :3]-np.array(P), axis=1); g &= L < LOIN.get(k, 400)
    if P.z > 45 and R < 1.2 and not k.startswith(('Pre', 'Tapis', 'Gerbe', 'P ')): continue
    if R < 1: u = rng.random(len(p)); g &= (L < 45) | (u < (.3 if P.z > 45 or MAIGRE else .55)); p = p.copy(); p[(L > 45), 6] *= 1.25
    if g.any(): grappe(k, p[g]); tot += g.sum()
for q_ in list(nat.children):
    if 'S '+q_.name[2:] not in D.objects: [D.objects.remove(o) for o in list(q_.objects)]
for m in list(D.meshes):
    if not m.users: D.meshes.remove(m)
print('polygones', sum(len(m.polygons) for m in D.meshes)/1e6, flush=True)
import photo_reglages as PR; PR.matieres(D)
# ---- le soleil et le ciel du matin
s = D.objects.new('Soleil', D.lights.new('Soleil', 'SUN')); s.data.energy = PR.SOLEIL; s.data.angle = .012; s.data.color = PR.COULEUR; s.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(s)
w = D.worlds.new('matin'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'MULTIPLE_SCATTERING'; sk.sun_disc = False; sk.sun_elevation = math.asin(-SUN.z); sk.sun_rotation = math.atan2(-SUN.x, -SUN.y); bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = PR.CIEL; o = nt.nodes.new('ShaderNodeOutputWorld'); lp, bw, mu, mi_ = (nt.nodes.new(q) for q in ('ShaderNodeLightPath', 'ShaderNodeRGBToBW', 'ShaderNodeMix', 'ShaderNodeMix')); mu.data_type = mi_.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; e_ = lambda n, k: [q for q in n.inputs if q.type == 'RGBA'][k]; s_ = lambda n: [q for q in n.outputs if q.type == 'RGBA'][0]; tt = lambda n: next(q for q in n.inputs if q.type == 'VALUE')
tt(mu).default_value = 1; nt.links.new(sk.outputs[0], bw.inputs[0]); nt.links.new(bw.outputs[0], e_(mu, 0)); e_(mu, 1).default_value = PR.OMBRE; ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = -PR.CHALEUR; ma.inputs[2].default_value = PR.CHALEUR; nt.links.new(lp.outputs['Is Camera Ray'], ma.inputs[0]); nt.links.new(ma.outputs[0], tt(mi_)); nt.links.new(sk.outputs[0], e_(mi_, 0)); nt.links.new(s_(mu), e_(mi_, 1)); nt.links.new(s_(mi_), bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])          # les ombres : moins bleues, plus douces (Romain : « ce côté froid, un peu triste »)
r.engine = 'CYCLES'; cy = sc.cycles; cy.samples = S; cy.use_denoising = True; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 22; cy.sample_clamp_indirect = 4; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .08; cy.use_light_tree = False; cy.adaptive_min_samples = 12; cy.caustics_reflective = cy.caustics_refractive = False; cy.debug_use_spatial_splits = False; cy.debug_use_compact_bvh = True; cy.use_auto_tile = False
r.use_simplify = True; cy.texture_limit_render = '512' if MAIGRE else '1024'          # les images de matières prennent la moitié de la mémoire
try: cy.debug_bvh_layout = 'BVH2' if MAIGRE else cy.debug_bvh_layout          # moins de mémoire
except Exception: pass
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_persistent_data = False; vl = sc.view_layers[0]; vl.use_pass_position = True; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'; f = OUT+'photos/'+nom.replace(' ', '-'); r.filepath = f+'.exr'; t1 = time.time(); bpy.ops.render.render(write_still=True); t2 = time.time()
np.save(f+'.npy', np.array([*P, *(-SUN), c.data.lens, *[v for l in c.matrix_world for v in l]])); import brume; brume.faire(f, sc); print(nom, 'ok', 'instances', tot, 'preparation %ds rendu %ds' % (t1-t0, t2-t1), flush=True)
