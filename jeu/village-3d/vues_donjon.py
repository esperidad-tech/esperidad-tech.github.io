"""Vues du donjon. plan : tout vu du dessus sans plafond ; oeil Nom@dx,dy,cap,pente : à hauteur d'yeux dans une salle"""
import bpy, math, sys, os
from mathutils import Vector, Matrix
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval donjon.blend'); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('S', 24)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'Standard'; os.makedirs('sortie/vues', exist_ok=True)
cam = bpy.data.objects.new('v', bpy.data.cameras.new('v')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 400; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; obj = bpy.data.objects
M = obj["L'entrée des souterrains"].matrix_world
if sys.argv[1] == 'plan':
    for o in bpy.data.collections['11 Plafonds'].objects: o.hide_render = True
    for o in obj:
        if o.name.startswith(('Le long escalier', 'La longue galerie', 'La crypte', 'Le vieux puits', 'Le conduit')): o.hide_render = True
    bg.inputs[0].default_value = (.55, .6, .75, 1); bg.inputs[1].default_value = .55; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 100; cam.data.clip_start = .1; cam.matrix_world = M @ Matrix.Translation((35, -8, 60)); cam.data.clip_start = 60-3.4; sc.render.resolution_x, sc.render.resolution_y = 1800, 1050; sc.view_settings.exposure = .9; sc.render.filepath = 'sortie/vues/donjon plan.jpg'; bpy.ops.render.render(write_still=True)
else:
    bg.inputs[1].default_value = 0.02; cam.data.lens = 16; sc.render.resolution_x, sc.render.resolution_y = 960, 600; sc.view_settings.exposure = 1.1
    for q in sys.argv[2:]:
        nom, p = q.split('@'); dx, dy, z, cap, pen = map(float, p.split(',')); o = next(o for o in bpy.data.collections['10 Murs et sols'].objects if nom.lower() in o.name.lower()); bb = [Vector(c) for c in o.bound_box]; c = sum(bb, Vector())/8; mw = o.matrix_world; cam.matrix_world = mw @ Matrix.Translation((c.x+dx, c.y+dy, z)) @ Matrix.Rotation(math.radians(cap), 4, 'Z') @ Matrix.Rotation(math.radians(90+pen), 4, 'X'); sc.render.filepath = 'sortie/vues/donjon %s.jpg' % o.name.replace("'", ' '); bpy.ops.render.render(write_still=True)
