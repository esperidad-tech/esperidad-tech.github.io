"""Remonte une vue du village à partir du SEUL paquet Unreal (scene.json, .glb, semis) : si cette image est juste, les places, les tailles et les couleurs du paquet sont justes."""
import bpy, json, sys, os, math, numpy as np
from mathutils import Matrix, Quaternion, Vector
P = os.environ.get('PAQUET', '/home/claude/paquet-unreal/Brumeval Unreal')+'/donnees/'; J = json.load(open(P+'scene.json')); vue = sys.argv[1]; R = float(sys.argv[2]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; D = bpy.data
c = next(c for c in J['cameras'] if c['titre'] == vue); inv = lambda p: Vector((p[0]/100, -p[1]/100, p[2]/100)); e, v = inv(c['oeil']), inv(c['vise']); cam = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(cam); cam.location = e; cam.rotation_euler = (v-e).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = c['focale']; sc.camera = cam; MT = {}
def matiere(n):
    if n in MT: return MT[n]
    q = J['matieres'][n]; m = MT[n] = D.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); im = lambda f, col: (lambda i: (setattr(i.colorspace_settings, 'name', 'sRGB' if col else 'Non-Color'), i)[1])(D.images.load(P+'textures/'+f, check_existing=True)); T = lambda f, col: (lambda x: (setattr(x, 'image', im(f, col)), x)[1])(t.nodes.new('ShaderNodeTexImage')); b.inputs['Roughness'].default_value = .8
    if q['genre'] in ('maison', 'pave'):
        a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; t.links.new(a.outputs[0], x.inputs[0]); t.links.new(a.outputs[0], x.inputs[1]); y = t.nodes.new('ShaderNodeVectorMath'); y.operation = 'MULTIPLY'; k = q.get('couleur', [.5, .45, .4]); y.inputs[1].default_value = [2*w for w in k]; t.links.new(x.outputs[0], y.inputs[0]); s = y.outputs[0]
        if q.get('dessin'): d = T(q['dessin'], False); z = t.nodes.new('ShaderNodeVectorMath'); z.operation = 'MULTIPLY'; t.links.new(s, z.inputs[0]); t.links.new(d.outputs[0], z.inputs[1]); s = z.outputs[0]
        t.links.new(s, b.inputs['Base Color'])
    elif q['genre'] == 'nature' and q.get('couleur'): d = T(q['couleur'], True); t.links.new(d.outputs[0], b.inputs['Base Color']); q.get('masque') and t.links.new(d.outputs[1], b.inputs['Alpha'])
    elif q['genre'] == 'sol': a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; t.links.new(a.outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (.3, .4, .4, 1)
    return m
B = {m['nom']:m for m in J['modeles']}; C = {}
def charge(n):
    if n in C: return C[n]
    av = set(D.objects); bpy.ops.import_scene.gltf(filepath=P+'modeles/'+n+'.glb', import_shading='NORMALS'); o = next(o for o in D.objects if o not in av and o.type == 'MESH'); me = o.data
    for x in [o for o in D.objects if o not in av]: D.objects.remove(x)
    for i, q in enumerate(B[n]['matieres']): me.materials[i] = matiere(q)
    C[n] = me; return me
def mat(t): x, y, z, qx, qy, qz, qw, sx, sy, sz = t; return Matrix.Translation((x/100, -y/100, z/100)) @ Quaternion((qw, -qx, qy, -qz)).to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1))
B = {m['nom']:m for m in J['modeles']}; n = 0
for p in J['places']:
    b = B[p['modele']]['boite']; ce = mat(p['t']) @ Vector(((b[0]+b[3])/200, -(b[1]+b[4])/200, (b[2]+b[5])/200)); r = math.dist(b[:3], b[3:])/200
    if (ce-e).length-r > R or 'haut' in p['modele'] or 'bas' in p['modele'].split('/')[-1]: continue
    o = D.objects.new(p['acteur'], charge(p['modele'])); o.matrix_world = mat(p['t']); sc.collection.objects.link(o); n += 1
for s in J['semis']:
    q = np.fromfile(P+s['fichier'], '<f4').reshape(-1, 8); d = np.hypot(q[:, 0]/100-e.x, -q[:, 1]/100-e.y); q = q[d < (R if 'apin' in s['sorte'] or 'Arbre' in s['sorte'] else R*.35)][:1500]
    if len(q): me = charge(s['modele'])
    for w in q: o = D.objects.new('s', me); o.matrix_world = mat([*map(float, w[:7]), *[float(w[7])]*3]); sc.collection.objects.link(o); n += 1
s = D.objects.new('S', D.lights.new('S', 'SUN')); s.data.energy = 5; s.data.color = (1, .8, .6); s.rotation_euler = Vector((-.8, .42, -.37)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(s); w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND').inputs[0].default_value = (.35, .45, .6, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.cycles.use_denoising = True; sc.cycles.debug_use_compact_bvh = True; sc.cycles.use_auto_tile = False; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = 800, 450; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = '/tmp/paquet.jpg'; print('objets', n, 'modeles', len(C)); bpy.ops.render.render(write_still=True)
