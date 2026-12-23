"""Construit UNE maison composée à la main, seule, et la regarde. python3 atelier.py taverne [plan] "Vue@x,y,z,cap,pente,focale" ..."""
import sys, json, subprocess, math, os, time; sys.path.insert(0, '/home/claude/village3d'); os.chdir('/home/claude/village3d'); t0 = time.time()
import bpy; from mathutils import Matrix, Vector
import batiments, interieurs, salles; from formes import Forme
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; qui = sys.argv[1]
b = next(q for q in json.loads(subprocess.run(['node', 'hauteurs.js'], input='{"plan":1}', capture_output=True, text=True).stdout)['lieux'] if q['id'] == qui); b.update(colle_g=False, colle_d=False, bas=.3); b.setdefault('roue', -.9)
F = batiments.FAIRE[qui](b); L, PI = interieurs.meubler(b, F.I); co = {k:bpy.data.collections.new(k) for k in ('murs', 'toit', 'int')}; [sc.collection.children.link(c) for c in co.values()]
F.G = getattr(F, 'G', None) or Forme('toit'); f = F.objet(co['murs']); g = F.G.objet(co['toit']); i = F.I.objet(co['int']); salles.finir(b, f, g) if hasattr(salles, 'finir') else None
print('faces', len(i.data.polygons), 'triangles', sum(len(p.vertices)-2 for p in i.data.polygons), 'objets', sum(p.compte for p in PI), '| conflits', len(salles.CONFLITS), round(time.time()-t0), 's'); [print('  !', *c) for c in salles.CONFLITS[:40]]
if os.environ.get('X', '1') == '1': import traverse; traverse.traverse(i, F.I.objs, f)
for k, (M, l, h, mt, sens) in enumerate(getattr(F, 'portes', [])): q = Forme.battant('porte %d' % k, l, h, mt, sens, True).objet(co['murs']); q.matrix_world = M
S = Forme('sol'); S.bloc((0, 0, -.6), (90, 90, .2), 'Herbe', .001); S.objet(co['murs'])
for p, e, c in L: q = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); sc.collection.objects.link(q); q.location = p; q.data.energy = e*2.2; q.data.color = c; q.data.shadow_soft_size = .12
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .42, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = float(os.environ.get('CIEL', .8))
s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(s); s.data.energy = float(os.environ.get('SOLEIL', 2.5)); s.data.color = (1, .8, .55); s.rotation_euler = (math.radians(58), 0, math.radians(float(os.environ.get('CAP', 25))))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_start = .03
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('S', 40)); sc.cycles.use_denoising = True; sc.render.use_persistent_data = True; sc.cycles.max_bounces = 6; sc.cycles.sample_clamp_indirect = 6; sc.render.resolution_x, sc.render.resolution_y = [int(q) for q in os.environ.get('T', '1120x630').split('x')]; sc.view_settings.view_transform = os.environ.get('VUE', 'Khronos PBR Neutral'); sc.view_settings.exposure = float(os.environ.get('E', .9)); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
for v in sys.argv[2:]:
    if v.startswith('plan'):
        z = float(v[4:] or 2.3); z0 = 0; co['toit'].hide_render = True; c.data.type = 'ORTHO'; c.data.ortho_scale = max(b['w'], b['d']*1.78)+1.2; c.location = (0, 0, 40); c.rotation_euler = (0, 0, 0); c.data.clip_start = 40-z; a = bpy.data.objects.new('a', bpy.data.lights.new('a', 'AREA')); sc.collection.objects.link(a); a.location = (0, 0, z-.02); a.data.size = b['w']; a.data.energy = 900; sc.cycles.samples = 10; sc.render.filepath = 'sortie/essais/%s plan.jpg' % qui; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(a); co['toit'].hide_render = False; sc.cycles.samples = int(os.environ.get('S', 40)); c.data.clip_start = .03; continue
    n, q = v.split('@'); x, y, z, cap, pen, foc = map(float, q.split(',')); c.data.type = 'PERSP'; c.data.lens = foc; c.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(cap), 4, 'Z') @ Matrix.Rotation(math.radians(90+pen), 4, 'X'); sc.render.filepath = 'sortie/essais/%s %s.jpg' % (qui, n); bpy.ops.render.render(write_still=True); print(n, round(time.time()-t0), 's', flush=True)
