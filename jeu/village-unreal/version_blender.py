"""Le village entier dans UN fichier Blender à ouvrir chez Romain et à visiter (affichage direct, EEVEE).
Rien n'est allégé (Romain, 25 décembre : « tu mets le fichier Blender tel qu'il est avec tous les intérieurs »). Les hautes herbes et les cailloux (1,2 milliard de triangles) sont dedans, décochés à l'ouverture. Les vues se changent avec les flèches gauche et droite.
python3 version_blender.py sortie.blend"""
import bpy, sys, math, os, json, time, numpy as np
from mathutils import Vector, Matrix
OUT = '/home/claude/vrai/'; ICI = os.path.dirname(os.path.abspath(__file__)); sortie = sys.argv[1]; t0 = time.time(); dit = lambda *a: print('%4ds' % (time.time()-t0), *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=OUT+'Village vrai.blend'); D = bpy.data; sc = bpy.context.scene; R = np.random.default_rng(25)
for s in list(D.scenes):
    if s != sc: D.scenes.remove(s)
for o in list(D.objects):
    if o.name.startswith(('Bonhomme', 'Modele')) or o.type == 'LIGHT': D.objects.remove(o)
nat = D.collections['10 Nature (modeles)']; sc.collection.children.unlink(nat)

# ---- les 37 intérieurs, chacun dans sa collection, avec leurs plantes
lieux = {q['id']:q for q in json.load(open('/home/claude/village3d/sortie/lieux.json'))}; import glob
[D.objects.remove(o) for o in list(D.collections['02c Interieurs'].objects)]; D.collections.remove(D.collections['02c Interieurs'])          # les mêmes reviennent avec leur maison
for q_ in sc.view_layers[0].layer_collection.children: q_.exclude = True          # rien à calculer pendant l'assemblage (mémoire)
bpy.context.view_layer.update()
tous = D.collections.new('05 Interieurs des maisons'); tous.use_fake_user = True; DEDANS = []
for f in sorted(glob.glob(OUT+'maisons/*.blend')):
    nom = os.path.basename(f)[:-6]
    with D.libraries.load(f) as (a, b): b.collections = [c for c in a.collections if c[:2] in ('04', '05')]
    boite = D.collections.new('Dedans - '+nom); tous.children.link(boite); DEDANS.append((nom, boite))
    for c in b.collections:
        for o in list(c.objects): boite.objects.link(o)
        D.collections.remove(c)
def base(n): return n[:-4] if len(n) > 4 and n[-4] == '.' and n[-3:].isdigit() else n
for m in list(D.materials):          # les mêmes matières, une seule fois
    b = D.materials.get(base(m.name))
    if b and b != m: m.user_remap(b); D.materials.remove(m)
for i in list(D.images):
    b = D.images.get(base(i.name))
    if b and b != i and b.size[:] == i.size[:]: i.user_remap(b); D.images.remove(i)
dit('interieurs')

# ---- les plantes, entières
TEINTE = (('Arbre dore', (.75, .5, .12)), ('Arbre', (.2, .45, .1)), ('Sapin', (.08, .28, .1)), ('Buisson', (.25, .5, .12)), ('Pre', (.35, .5, .12)), ('Herbe', (.33, .48, .12)), ('Tapis', (.35, .2, .1)), ('Caillou', (.5, .46, .4)), ('Gravier', (.5, .46, .4)), ('Rocher', (.42, .42, .38)), ('Fleurs roses', (.85, .35, .5)), ('Fleurs rouges', (.8, .15, .1)), ('Fleurs jaunes', (.9, .75, .15)), ('Fleurs blanches', (.9, .9, .85)), ('Lavande', (.45, .3, .7)), ('Gerbe', (.8, .62, .25)), ('Tronc', (.3, .2, .12)), ('Souche', (.3, .2, .12)), ('Branche', (.3, .2, .12)), ('Rameau', (.3, .2, .12)), ('Ecorces', (.3, .2, .12)))
LOURD = ('Pre ', 'Tapis', 'Caillou', 'Gravier', 'Gerbe', 'Ecorces', 'Branche')
Z = np.load(OUT+'semis.npz'); total = 0; poids = {}
rangs = {'arbres':D.collections.new('10 Arbres'), 'fleurs':D.collections.new('11 Buissons, fleurs, legumes et petites herbes'), 'herbes':D.collections.new('13 Hautes herbes, cailloux, feuilles mortes (LOURD : cocher pour voir)')}
for c in rangs.values(): sc.collection.children.link(c)
def rang(k): return 'arbres' if k.startswith(('Arbre', 'Sapin', 'Tronc', 'Souche')) else 'herbes' if k.startswith(LOURD) else 'fleurs'
def grappe(k, p, ou):
    m = D.meshes.new('S '+k); m.from_pydata([tuple(q) for q in p[:, :3]], [], []); at = m.attributes.new('rot', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', p[:, 3:6].astype(np.float32).ravel()); at = m.attributes.new('ech', 'FLOAT', 'POINT'); at.data.foreach_set('value', p[:, 6].astype(np.float32)); at = m.attributes.new('num', 'INT', 'POINT'); at.data.foreach_set('value', p[:, 7].astype(np.int32))
    o = D.objects.new(k, m); ou.objects.link(o); g = D.node_groups.new('S '+k, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes.new; e, s, i, ci = N('NodeGroupInput'), N('NodeGroupOutput'), N('GeometryNodeInstanceOnPoints'), N('GeometryNodeCollectionInfo'); l = g.links.new
    ci.inputs[0].default_value = D.collections['N '+k]; ci.inputs[1].default_value = True; ci.inputs[2].default_value = True; i.inputs['Pick Instance'].default_value = True
    def att(n, t): q = N('GeometryNodeInputNamedAttribute'); q.data_type = t; q.inputs['Name'].default_value = n; return q.outputs['Attribute']
    er = N('FunctionNodeEulerToRotation'); l(att('rot', 'FLOAT_VECTOR'), er.inputs[0]); l(er.outputs[0], i.inputs['Rotation']); l(att('ech', 'FLOAT'), i.inputs['Scale']); l(att('num', 'INT'), i.inputs['Instance Index']); mp = N('GeometryNodeMeshToPoints'); l(e.outputs[0], mp.inputs['Mesh']); l(mp.outputs[0], i.inputs['Points']); l(ci.outputs[0], i.inputs['Instance']); l(i.outputs[0], s.inputs[0]); md = o.modifiers.new('S', 'NODES'); md.node_group = g; o.hide_select = True
for k_ in Z.files:
    k = k_.replace('_', ' '); p = Z[k_]
    if len(p): grappe(k, p, rangs[rang(k)])
for nom, boite in DEDANS:
    f = OUT+'semis_maisons/'+nom+'.npz'
    if not os.path.exists(f): continue
    Y = np.load(f)
    for k_ in Y.files:
        if len(Y[k_]) and 'N '+k_.replace('_', ' ') in D.collections: grappe(k_.replace('_', ' '), Y[k_], boite)
for c in nat.children:
    t = next((v for q, v in TEINTE if c.name[2:].startswith(q)), (.3, .48, .14))
    for o in c.objects: o.color = (*t, 1)
nat.use_fake_user = True; dit('plantes')
D.orphans_purge(do_recursive=True)

# ---- la lumière chaude du matin
import photo_reglages as PR
SUN = Vector((-.80, .42, -.45)).normalized(); s = D.objects.new('Soleil', D.lights.new('Soleil', 'SUN')); s.data.energy = PR.SOLEIL; s.data.angle = .012; s.data.color = PR.COULEUR; s.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); s.location = (60, -30, 60); sc.collection.objects.link(s)
w = D.worlds.new('Ciel du matin'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'MULTIPLE_SCATTERING'; sk.sun_disc = False; sk.sun_elevation = math.asin(-SUN.z); sk.sun_rotation = math.atan2(-SUN.x, -SUN.y); bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = PR.CIEL*1.15; mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; q = [x for x in mu.inputs if x.type == 'RGBA']; next(x for x in mu.inputs if x.type == 'VALUE').default_value = 1; nt.links.new(sk.outputs[0], q[0]); q[1].default_value = (1.12, 1.0, .9, 1); nt.links.new(next(x for x in mu.outputs if x.type == 'RGBA'), bg.inputs[0]); o_ = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], o_.inputs[0])
sc.render.engine = 'BLENDER_EEVEE'; ev = sc.eevee
for a, v in (('taa_samples', 16), ('taa_render_samples', 64), ('use_shadows', True), ('use_raytracing', False), ('use_fast_gi', True), ('shadow_ray_count', 1), ('shadow_pool_size', '1024')):
    try: setattr(ev, a, v)
    except Exception as e: dit('reglage', a, e)
vs = sc.view_settings; vs.view_transform = 'Khronos PBR Neutral'; vs.look = 'None'; vs.exposure = float(os.environ.get('EXPO', .75)); vs.gamma = 1
sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.render.use_simplify = False; sc.render.use_compositing = False

# ---- les vues : une par image de la ligne de temps
for o in list(D.objects):
    if o.type == 'CAMERA': D.objects.remove(o)
cams = D.collections.new('00 Vues (fleches gauche et droite)'); sc.collection.children.link(cams); sc.timeline_markers.clear()
def vue(nom, M, foc):
    c = D.objects.new(nom, D.cameras.new(nom)); c.matrix_world = M; c.data.lens = foc; c.data.clip_start = .05; c.data.clip_end = 900; c.data.passepartout_alpha = 0; cams.objects.link(c); n = len(cams.objects); sc.timeline_markers.new(nom, frame=n).camera = c; return c
def photo(nom, f): m = np.load(OUT+'photos/'+f+'.npy'); return vue(nom, Matrix(m[7:].reshape(4, 4).tolist()), float(m[6]))
for nom, f in (('La place', 'Heros-place'), ('La rue des Lanternes', 'Heros-rue-des-Lanternes'), ('La taverne', 'Exterieur-taverne'), ('La forge', 'La-forge'), ("L'eglise", 'L-eglise')): photo(nom, f)
E_ = lieux['eglise']; ME = Matrix.Translation((E_['x'], E_['y'], E_['h'])) @ Matrix.Rotation(math.radians(E_['a']), 4, 'Z'); VD = json.load(open(ICI+'/vues_dedans.json'))['eglise']
for nom, k in (("Dans l'eglise", 'a'), ('Les vitraux', 'n'), ('La salle des cloches', 'h')): p = VD[k]; vue(nom, ME @ Matrix.Translation(p[:3]) @ Matrix.Rotation(math.radians(p[3]), 4, 'Z') @ Matrix.Rotation(math.radians(90+p[4]), 4, 'X'), p[5])
for nom, f in (('Le pont', 'Le-pont'), ('Le lavoir', 'Le-lavoir'), ('La cour cachee', 'Heros-cour-cachee'), ('La rue du Four', 'Heros-rue-du-Four'), ('Le potager', 'Potager'), ("La rue de l'herboriste", 'Rue-de-l-herboriste'), ('Chez le Sage', 'Exterieur-Sage'), ("Chez l'Alchimiste", 'Exterieur-Alchimiste'), ('Chez le Barde', 'Exterieur-Barde'), ('La cabane du Pisteur', 'Exterieur-Pisteur'), ('Le vieux puits', 'Puits-et-foret'), ('Le village vu du ciel', 'Vue-generale')): photo(nom, f)
sc.frame_start, sc.frame_end = 1, len(cams.objects); sc.frame_current = 1; sc.camera = cams.objects['La place']
dit('vues', len(cams.objects))
exec(open(ICI+'/version_blender_vitraux.py').read()) if os.path.exists(ICI+'/version_blender_vitraux.py') else None

# ---- un fichier moins lourd : arrondir au quart de millimètre, images embarquées
def rond(me):
    n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); me.vertices.foreach_set('co', np.round(v*4096)/4096)
    for u in me.uv_layers: x = np.empty(len(me.loops)*2, np.float32); u.uv.foreach_get('vector', x); u.uv.foreach_set('vector', np.round(x*2048)/2048)
for me in D.meshes:
    if not me.name.startswith('S '): rond(me)
os.makedirs('/home/claude/visite/tex', exist_ok=True); import cv2
for i in D.images:
    f = bpy.path.abspath(i.filepath); 
    if i.source != 'FILE' or not os.path.exists(f): dit('image sans fichier', i.name, f); continue
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED); 
    if im is None: dit('illisible', f); continue
    if im.dtype == np.uint16: im = (im/257).astype(np.uint8)
    h, l = im.shape[:2]; lim = 4096
    if max(h, l) > lim: im = cv2.resize(im, (l*lim//max(h, l), h*lim//max(h, l)), interpolation=cv2.INTER_AREA)
    alpha = im.ndim == 3 and im.shape[2] == 4 and im[..., 3].min() < 250; cs = i.colorspace_settings.name; b = base(i.name).replace(' ', '_'); b = b[:-4] if b.endswith(('.png', '.jpg')) else b
    if not alpha and im.ndim == 3 and im.shape[2] == 4: im = im[..., :3]
    g = '/home/claude/visite/tex/'+b+('.png' if alpha or 'alpha' in b or 'mask' in b else '.jpg'); cv2.imwrite(g, im, [] if g.endswith('png') else [cv2.IMWRITE_JPEG_QUALITY, 95]); i.filepath = g; i.reload(); i.colorspace_settings.name = cs; i.pack()
D.orphans_purge(do_recursive=True); dit('images', len(D.images), sum(i.packed_file.size for i in D.images if i.packed_file)/1e6, 'Mo')

sc.collection.children.link(tous); tous.use_fake_user = False
# ---- à l'ouverture : directement dans la vue, en couleurs
for ec in D.screens:
    for a in ec.areas:
        for sp in a.spaces:
            if sp.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'; sp.shading.color_type = 'VERTEX'; sp.shading.show_cavity = True; sp.shading.show_shadows = False; sp.shading.show_backface_culling = False; sp.clip_start = .05; sp.clip_end = 900; sp.lens = 24; sp.overlay.show_overlays = False; sp.show_gizmo = False; sp.region_3d.view_perspective = 'CAMERA'
D.collections['07 Reperes (ne pas exporter)'].hide_viewport = D.collections['07 Reperes (ne pas exporter)'].hide_render = True
for c in D.collections:
    if c.name[:2].isdigit() and c.name != '00 Vues (fleches gauche et droite)': c.hide_select = False
for q_ in sc.view_layers[0].layer_collection.children: q_.exclude = False
lc = next(c for c in sc.view_layers[0].layer_collection.children if c.name.startswith('13 ')); lc.exclude = True
dit('polygones uniques', sum(len(m.polygons) for m in D.meshes)/1e6)
bpy.ops.wm.save_as_mainfile(filepath=sortie, compress=True); dit('ENREGISTRE', os.path.getsize(sortie)/1e6, 'Mo')
