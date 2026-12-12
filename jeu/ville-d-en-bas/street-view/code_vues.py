# Pour chaque vue de l'avancée : quels bâtiments de la liste de image_code.py on voit, et où (pour le dire dans le texte donné au peintre).
# python3 code_vues.py <dossier des blocs> [i,j,...]   -> code_NN.png et code.json
import bpy, sys, os, json
from mathutils import Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); MAQ = os.path.join(HERE, '..', 'maquette3d'); sys.path.insert(0, MAQ)
import image_code as IC
D = sys.argv[1]; C = json.load(open(D + '/cameras.json'))
quels = [int(q) for q in sys.argv[2].split(',')] if len(sys.argv) > 2 else [s['i'] for s in C['stations']]
bpy.ops.wm.open_mainfile(filepath=MAQ + '/Brumeval ville d en bas maquette.blend')
sc = bpy.context.scene
for c_ in ('07 Voute de la caverne', '08 Arrets (cameras)'):
    if c_ in bpy.data.collections: bpy.data.collections[c_].hide_render = True
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'MATERIAL'; sh.show_shadows = False; sh.show_cavity = False
sc.view_settings.view_transform = 'Standard'; sc.world.color = (0, 0, 0)
sc.render.resolution_x, sc.render.resolution_y = C['largeur'] // 2, C['hauteur'] // 2
def mat_(nom, hexa):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom); m.diffuse_color = (*IC.lin(IC.hex_rgb(hexa)), 1.0); return m
GRIS = mat_('code : le reste', '#6e6e6e')
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    m = GRIS
    for (nom, motifs, hexa, _) in IC.BATIMENTS:
        if any(o.name.startswith(mo) for mo in motifs): m = mat_('code : ' + nom, hexa); break
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
cam = bpy.data.cameras.new('c'); cam.lens = C['focale']; cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL'; cam.clip_start = 0.05; cam.clip_end = 3000
ob = bpy.data.objects.new('c', cam); sc.collection.objects.link(ob); sc.camera = ob
for st in C['stations']:
    if st['i'] not in quels: continue
    ob.matrix_world = Matrix(st['matrice']); bpy.context.view_layer.update()
    sc.render.filepath = f"{D}/code_{st['i']:02d}.png"; bpy.ops.render.render(write_still=True); print('code', st['i'], flush=True)
# ce qu'on voit sur chaque image : part de l'image, boîte englobante (en % de la largeur et de la hauteur)
from PIL import Image
import numpy as np
res = {}
for st in C['stations']:
    if st['i'] not in quels: continue
    a = np.asarray(Image.open(f"{D}/code_{st['i']:02d}.png").convert('RGB')).astype(int); H, W = a.shape[:2]; vu = []
    for (nom, motifs, hexa, desc) in IC.BATIMENTS:
        c = np.array([int(hexa[k:k + 2], 16) for k in (1, 3, 5)]); m = (np.abs(a - c).sum(2) <= 6)
        if m.sum() > 0.002 * W * H:
            ys, xs = np.nonzero(m)
            vu.append({'nom': nom, 'desc': desc, 'part': round(m.mean() * 100, 1),
                       'x': [round(np.percentile(xs, 3) / W * 100), round(np.percentile(xs, 97) / W * 100)],
                       'y': [round(np.percentile(ys, 3) / H * 100), round(np.percentile(ys, 97) / H * 100)]})
    res[st['i']] = vu
old = json.load(open(D + '/code.json')) if os.path.exists(D + '/code.json') else {}
old.update({str(k): v for k, v in res.items()}); json.dump(old, open(D + '/code.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(res, ensure_ascii=False)[:3000])
