# Des vues « à la Riven » : depuis un arrêt, on regarde vers l'arrêt suivant (on voit le chemin et l'endroit où l'on va).
# python3 render_enchainement.py <largeur> <échantillons> <dossier> A:B [A:B ...] [focale=24] [haut=1.0]
# Pour chaque paire A:B : l'image en blocs <A>_vers_<B>_blocs.png, et une ligne « POINT » qui dit où tombe l'arrêt B dans l'image
# (x, y de 0 à 1 depuis le coin haut gauche) : c'est là qu'on cliquera pour avancer.
# Autre forme : A:B@x,y:C = on se place À L'ENDROIT QU'ON VOIT au point (x, y) de la vue A:B (là où est posé le rond jaune), et on regarde
# vers l'arrêt C. Romain : « quand tu cliques dans un endroit, il faut que tu arrives à cet endroit-là ». Image : <A>_<x>_<y>_vers_<C>_blocs.png.
import bpy, sys, os, math, time, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
W, S, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
paires = [a.split(':') for a in sys.argv[4:] if ':' in a and '=' not in a]; FOC, HAUT = 24.0, 1.0
for a in sys.argv[4:]:
    if a.startswith('focale='): FOC = float(a[7:])
    if a.startswith('haut='): HAUT = float(a[5:])
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=HERE + '/Brumeval ville d en bas maquette.blend')
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = S; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2
sc.render.resolution_x = W; sc.render.resolution_y = int(W * 9 / 16); sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
for ob in bpy.data.collections['07 Voute de la caverne'].objects:
    ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False
vm = bpy.data.materials['voute']; nb = vm.node_tree.nodes.get('Principled BSDF')
nb.inputs['Emission Color'].default_value = (0.2, 0.19, 0.18, 1); nb.inputs['Emission Strength'].default_value = 0.5
arrets = {o['arret']: o for o in bpy.data.collections['08 Arrets (cameras)'].objects if 'arret' in o.keys()}
cam = bpy.data.cameras.new('vue'); cam.lens = FOC; cam.clip_start = 0.05; cam.clip_end = 2000
ob = bpy.data.objects.new('vue', cam); sc.collection.objects.link(ob); sc.camera = ob
OEIL = 1.6
for pr in paires:
    A, B = pr[0], pr[1].split('@')[0]; nom = f'{A}_vers_{B}'
    a, b = arrets[A].location.copy(), arrets[B].location.copy()
    ob.location = a; sol_b = b - Vector((0, 0, OEIL)); vise = sol_b + Vector((0, 0, HAUT))
    ob.rotation_euler = (vise - a).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    if '@' in pr[1]:                                           # on vise le point (x, y) de cette vue, on y va, et on regarde vers C
        u, v = [float(q) for q in pr[1].split('@')[1].split(',')]; C = pr[2]
        f = [ob.matrix_world @ c for c in cam.view_frame(scene=sc)]          # coins : haut droit, bas droit, bas gauche, haut gauche
        hd, bd, bg, hg = f; cible = hg + (hd - hg) * u + (bg - hg) * v; d = (cible - a).normalized()
        ok, pt, nrm, idx, quoi, mw = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), a + d * 0.3, d)
        if not ok: print('RIEN au point', u, v); continue
        print('ENDROIT', json.dumps({'vue': A + ':' + B, 'x': u, 'y': v, 'sol': [round(q, 2) for q in pt], 'a_m': round((pt - a).length, 1), 'sur': quoi.name}), flush=True)
        a = pt + Vector((0, 0, OEIL)); b = arrets[C].location.copy(); ob.location = a; sol_b = b - Vector((0, 0, OEIL)); vise = sol_b + Vector((0, 0, HAUT))
        ob.rotation_euler = (vise - a).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); A, B = f'{A}_{u}_{v}', C; nom = f'{A}_vers_{C}'
    p = world_to_camera_view(sc, ob, sol_b)
    print('POINT', json.dumps({'de': A, 'vers': B, 'x': round(p.x, 4), 'y': round(1 - p.y, 4), 'distance_m': round((b - a).length, 1),
                               'oeil': [round(v, 2) for v in a], 'sol_suivant': [round(v, 2) for v in sol_b]}), flush=True)
    sc.render.filepath = f'{OUT}/{nom}_blocs.png'; t = time.time(); bpy.ops.render.render(write_still=True); print('BLOCS', A, B, round(time.time() - t, 1), flush=True)
