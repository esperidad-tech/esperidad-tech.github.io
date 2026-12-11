# La carte de profondeur de l'image des combats : depuis la « Camera de l image des combats », la distance (m) jusqu'à ce qu'on voit, pixel par pixel
# (400 x 225). build.py s'en sert (vu_combat) pour ne rien poser qui se verrait sur cette image. À refaire seulement si l'image des combats change.
# python3 profondeur_combat.py <la maquette de référence .blend>  →  vue_combats_profondeur.npz (à côté de ce fichier)
import bpy, sys, os, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
for o in list(bpy.data.collections['07 Voute de la caverne'].all_objects): bpy.data.objects.remove(o, do_unlink=True)      # la voûte n'est pas sur l'image
sc = bpy.context.scene; cam = bpy.data.objects['Camera de l image des combats']; sc.render.resolution_x, sc.render.resolution_y = 1600, 900
dg = bpy.context.evaluated_depsgraph_get(); fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]; tr, br, bl, tl = fr; o = cam.matrix_world.translation
NW, NH = 400, 225; P = np.full((NH, NW), 1e6)
for j in range(NH):
    for i in range(NW):
        u, v = (i + 0.5) / NW, (j + 0.5) / NH; top = tl + (tr - tl) * u; bot = bl + (br - bl) * u; p = top + (bot - top) * v; d = (p - o).normalized()
        hit, loc, nor, idx, ob, mat = sc.ray_cast(dg, o, d)
        if hit: P[j, i] = (loc - o).length
np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vue_combats_profondeur.npz'), P=P)
print('profondeur : de', round(float(P.min()), 1), 'a', round(float(P[P < 1e5].max()), 1), 'm ;', int((P >= 1e5).sum()), 'pixels sans rien')
