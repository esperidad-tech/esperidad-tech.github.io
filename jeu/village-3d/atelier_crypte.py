"""Construit la crypte seule et la regarde. python3 atelier_crypte.py "Vue@x,y,z,cap,pente,focale" ... ; plan2.2 = vue de dessus coupée à 2,2 m"""
import sys, os, math, time; sys.path.insert(0, '/home/claude/village3d'); os.chdir('/home/claude/village3d'); t0 = time.time()
import bpy; from mathutils import Matrix, Vector
import salles, crypte
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; K = crypte.faire(); co = {k:bpy.data.collections.new(k) for k in ('murs', 'toit', 'int', 'ray')}; [sc.collection.children.link(c) for c in co.values()]
f = K['murs'].objet(co['murs']); g = K['plafond'].objet(co['toit']); i = K['objets'].objet(co['int']); w_ = K['eau'].objet(co['int']); ci = K['ciel'].objet(co['ray']); j = K['rayons'].objet(co['ray'])
for n, G, M in K['grilles']: q = G.objet(co['int']); q.name = n; q.matrix_world = M
print('triangles', {o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in (f, g, i, w_)}, 'objets', K['piece'].compte, '| conflits', len(salles.CONFLITS), round(time.time()-t0), 's'); [print('  !', *c) for c in salles.CONFLITS[:40]]
if os.environ.get('X', '1') == '1': import traverse; traverse.traverse(i, K['objets'].objs, f)
crypte.lumieres(K['lum'], sc.collection, float(os.environ.get('L', 1)))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.25, .35, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = float(os.environ.get('CIEL', .03))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_start = .03
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('S', 40)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16; sc.cycles.sample_clamp_indirect = 5; sc.render.resolution_x, sc.render.resolution_y = [int(q) for q in os.environ.get('T', '1120x630').split('x')]; sc.view_settings.view_transform = os.environ.get('VUE', 'Khronos PBR Neutral'); sc.view_settings.exposure = float(os.environ.get('E', 1.0)); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
for v in sys.argv[1:]:
    if v.startswith('plan'):
        z = float(v[4:] or 2.0); co['toit'].hide_render = co['ray'].hide_render = True; c.data.type = 'ORTHO'; c.data.ortho_scale = 15; c.matrix_world = Matrix.Translation((-.7, 3.4, 40)) @ Matrix.Rotation(math.pi/2, 4, 'Z'); c.data.clip_start = 40-z; a = bpy.data.objects.new('a', bpy.data.lights.new('a', 'AREA')); sc.collection.objects.link(a); a.location = (0, 3.4, z-.02); a.data.size = 14; a.data.energy = 1500; sc.cycles.samples = 10; sc.render.filepath = 'sortie/essais/crypte plan.jpg'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(a); co['toit'].hide_render = co['ray'].hide_render = False; sc.cycles.samples = int(os.environ.get('S', 40)); c.data.clip_start = .03; continue
    n, q = v.split('@'); x, y, z, cap, pen, foc = map(float, q.split(',')); c.data.type = 'PERSP'; c.data.lens = foc; c.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(cap), 4, 'Z') @ Matrix.Rotation(math.radians(90+pen), 4, 'X'); sc.render.filepath = 'sortie/essais/crypte %s.jpg' % n; bpy.ops.render.render(write_still=True); print(n, round(time.time()-t0), 's', flush=True)
