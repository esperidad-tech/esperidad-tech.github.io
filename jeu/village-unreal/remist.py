"""refaire la brume et la lumière d'une photo déjà calculée : python3 remist.py nom dens tour expo"""
import sys, bpy, numpy as np, os
from mathutils import Matrix
import brume
class Cam: pass
f, *a = sys.argv[1:]; m = np.load(f+'.npy', allow_pickle=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
if len(m) > 6: c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); c.data.lens = m[6]; c.matrix_world = Matrix(np.array(m[7:23]).reshape(4, 4).tolist()); sc.camera = c; bpy.context.view_layer.update()
a = list(map(float, a)); brume.faire(f, sc, dens=a[0] if a else .0042, tour=a[1] if len(a) > 1 else .055, expo=a[2] if len(a) > 2 else None, sortie=os.environ.get('SORTIE'))
