"""Vues de contrôle des intérieurs. python3 vues.py plan  -> toutes les pièces vues du dessus ; python3 vues.py oeil Nom  -> à hauteur d'yeux"""
import bpy, math, sys, os
from mathutils import Vector, Matrix
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/'+os.environ.get('F', 'Brumeval village')+'.blend'); sc = bpy.context.scene; mode = sys.argv[1]; qui = sys.argv[2:]
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 14 if mode == 'plan' else 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.image_settings.file_format = 'JPEG'
for o in list(bpy.data.objects):
    if o.type == 'LIGHT' : o.hide_render = mode == 'plan'
bat = [o for o in bpy.data.collections['02 Batiments'].objects if o.type == 'MESH']; tout = [o for o in bpy.data.objects if o.type == 'MESH']; os.makedirs('sortie/vues', exist_ok=True)
cam = bpy.data.objects.new('v', bpy.data.cameras.new('v')); sc.collection.objects.link(cam); sc.camera = cam
la = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); sc.collection.objects.link(la); la.data.shape = 'RECTANGLE'
if mode == 'plan':
    sc.view_settings.exposure = 0
    if sc.world and sc.world.node_tree: pass
    for b in bat:
        if qui and not any(q.lower() in b.name.lower() for q in qui): continue
        I = [c for c in b.children if 'interieur' in c.name]
        if not I: continue
        fam = {b, *b.children}; 
        for o in tout: o.hide_render = o not in fam or 'toit' in o.name
        bb = [Vector(c) for c in I[0].bound_box]; x0, x1, y0, y1 = min(c.x for c in bb), max(c.x for c in bb), min(c.y for c in bb), max(c.y for c in bb); etages = [(2.55, 'bas')]+([(5.0, 'haut')] if 'etage' in b else [])
        if 'glise' in b.name: etages = [(3.3, 'bas'), (7.4, 'haut')]
        if 'Sage' in b.name: etages = [(2.55, 'bas'), (6.9, 'haut')]
        for z, n in etages:
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(x1-x0, (y1-y0)*4/3)+1.2; cam.matrix_world = b.matrix_world @ Matrix.Translation(((x0+x1)/2, (y0+y1)/2, 30)); cam.data.clip_start = 30-z; cam.data.clip_end = 60
            la.matrix_world = b.matrix_world @ Matrix.Translation(((x0+x1)/2, (y0+y1)/2, z-.02)); la.data.size = x1-x0; la.data.size_y = y1-y0; la.data.energy = (x1-x0)*(y1-y0)*9
            sc.render.resolution_x, sc.render.resolution_y = 720, 540; sc.render.filepath = 'sortie/vues/plan %s %s.jpg' % (b.name, n); bpy.ops.render.render(write_still=True)

else:       # à hauteur d'yeux, depuis l'entrée ou depuis un coin
    S = {k:s for k, *s in [a.split('=') for a in qui if '=' in a]}; cam.data.type = 'PERSP'; cam.data.lens = 17; cam.data.clip_start = .05; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .9; la.hide_render = True; sc.render.resolution_x, sc.render.resolution_y = 960, 600; sc.cycles.samples = int(os.environ.get('S', 24)); bpy.data.objects['Bonhomme repere 1,70 m'].hide_render = True
    for q in qui:           # Nom@x,y,z,cap,pente
        nom, p = q.split('@'); x, y, z, cap, pen = map(float, p.split(',')); b = next(b for b in bat if nom.lower() in b.name.lower()); fam = {b, *b.children}
        for o in tout: o.hide_render = o not in fam and (b.matrix_world.translation-o.matrix_world.translation).length > 45 and o.name != 'Terrain'
        cam.matrix_world = b.matrix_world @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(cap), 4, 'Z') @ Matrix.Rotation(math.radians(90+pen), 4, 'X')
        sc.render.filepath = 'sortie/vues/oeil %s %s.jpg' % (b.name, '-haut' if z > 3 else ''); bpy.ops.render.render(write_still=True)
