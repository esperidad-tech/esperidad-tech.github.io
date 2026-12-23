import bpy, math, time
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = bpy.data.collections.new('b'); sc.collection.children.link(c)
import animaux_dehors as betes; t = time.time(); B = betes.animaux(c); print(len(B), 'bêtes', round(time.time()-t), 's', {k:len(o.data.polygons) for k, (a, o) in B.items()})
pos = {'Vache rousse':(0, 0), 'Vache noire':(0, 2), 'Cheval bai':(2.8, 0), 'Cheval gris':(2.8, 2), 'Cochon':(-2, -.6), 'Mouton':(-2, .6), 'Chevre':(-2, 1.8), 'Chien':(-3.4, 1.5), 'Chat roux':(-3.2, -.1), 'Chat gris':(-3.2, .5), 'Lapin':(-3.2, -.6), 'Poule rousse':(-1.2, -1.6), 'Poule blanche':(-.7, -1.7), 'Poule noire':(-.2, -1.6), 'Coq':(.4, -1.6), 'Poussin':(-1.6, -1.8), 'Oie':(1.1, -1.6), 'Canard':(1.8, -1.6), 'Cane':(2.4, -1.6)}
for k, (a, o) in B.items(): a.location = (pos[k][0], pos[k][1], 0); a.rotation_euler.z = -.6
bpy.ops.mesh.primitive_plane_add(size=40); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .8, .9, 1); s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3; s.rotation_euler = (.7, .3, .4); sc.collection.objects.link(s)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); cam.location = (-.3, -9, 3.2); cam.rotation_euler = (Vector((0, 0, .6))-cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 42; sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1400, 700; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = '/tmp/betes.png'; bpy.ops.render.render(write_still=True)
