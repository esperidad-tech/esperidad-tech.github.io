# Essai « Street View » (12 décembre 2026) : une avancée tous les 5 m, du belvédère (b1) au kiosque de la place du pont (b4),
# par l'escalier du belvédère (b1 -> b2) puis le chemin b2 -> b4.
# python3 render_avancee.py apercu <dossier> [largeur]            : aperçus Workbench rapides + stations.json
# python3 render_avancee.py cycles <dossier> <largeur> <hauteur> <échantillons> [i,j,...] : les vues en blocs (Cycles) + les positions
#   de chaque pixel dans le monde (EXR multicouche, passe « Position ») : c'est ce qui permet de reporter la peinture d'une vue sur la suivante.
import bpy, sys, os, math, json
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); MAQ = os.path.join(HERE, '..', 'maquette3d')
MODE, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
PAS, OEIL, REGARD, HAUT_VISE, FOC = 5.0, 1.6, 8.0, 1.0, 24.0
bpy.ops.wm.open_mainfile(filepath=MAQ + '/Brumeval ville d en bas maquette.blend')
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
ch = json.load(open(MAQ + '/chemins.json'))
W = lambda p: Vector(((p[0] - 340) * 0.2, -(p[1] - 350) * 0.2))
def arete(a, b):
    for e in ch['edges']:
        if e['a'] == a and e['b'] == b: return e['P']
        if e['a'] == b and e['b'] == a: return e['P'][::-1]
pts = [W(p) for p in arete('b1', 'b2')] + [W(p) for p in arete('b2', 'b4')[1:]]
zs = {k: ch['stops'][k][2] for k in ('b1', 'b2', 'b4')}
# hauteur du sol sous chaque point du chemin : un rayon vers le bas, parti de 3 m au-dessus de l'estimation
n1 = len(arete('b1', 'b2'))
def sol(xy, zest):
    ok, pt, *_ = sc.ray_cast(dg, Vector((xy.x, xy.y, zest + 3.0)), Vector((0, 0, -1)))
    return pt.z if ok else zest
S, Z = [0.0], []
for i, p in enumerate(pts):
    if i: S.append(S[-1] + (p - pts[i - 1]).length)
    t = i / (n1 - 1) if i < n1 else (i - n1 + 1) / (len(pts) - n1)
    zest = zs['b1'] + (zs['b2'] - zs['b1']) * t if i < n1 else zs['b2'] + (zs['b4'] - zs['b2']) * t
    Z.append(sol(p, zest))
L = S[-1]
# pour savoir où regarder, le chemin continue après le kiosque vers l'escalier suivant (b4 -> v) : on regarde là où il va
ext = [W(p) for p in arete('b4', 'v')[1:]]
for j, p in enumerate(ext):
    S.append(S[-1] + (p - pts[-1 if j == 0 else len(pts) - 1]).length); pts.append(p)
    Z.append(sol(p, zs['b4'] + (ch['stops']['v'][2] - zs['b4']) * (j + 1) / len(ext)))
fin = (pts[-1] - pts[-6]).normalized()
def au(s):                                    # point du chemin (x, y, sol) à la distance s ; au-delà de la fin, tout droit
    if s >= S[-1]: q = pts[-1] + fin * (s - S[-1]); return Vector((q.x, q.y, Z[-1]))
    for i in range(1, len(S)):
        if S[i] >= s:
            t = (s - S[i - 1]) / max(1e-6, S[i] - S[i - 1]); q = pts[i - 1].lerp(pts[i], t)
            return Vector((q.x, q.y, Z[i - 1] + (Z[i] - Z[i - 1]) * t))
N = max(1, round(L / PAS)); stations = []
for k in range(N + 1):
    s = L * k / N; p = au(s); oeil = p + Vector((0, 0, OEIL))
    v = au(s + REGARD); vise = v + Vector((0, 0, HAUT_VISE))
    if k == 0:                                  # au belvédère : on regarde la ville (8° vers le bas), pas le dallage
        d = (vise - oeil); dh = Vector((d.x, d.y, 0)).length; vise = oeil + Vector((d.x, d.y, -dh * math.tan(math.radians(8))))
    stations.append({'i': k, 's': round(s, 2), 'oeil': [round(c, 3) for c in oeil], 'vise': [round(c, 3) for c in vise]})
print('LONGUEUR', round(L, 1), 'm ;', N, 'pas de', round(L / N, 2), 'm', flush=True)
json.dump({'longueur': L, 'pas': L / N, 'focale': FOC, 'stations': stations,
           'chemin': [[round(p.x, 2), round(p.y, 2), round(z, 2), round(q, 2)] for p, z, q in zip(pts, Z, S)]}, open(OUT + '/stations.json', 'w'), indent=1)
cam = bpy.data.cameras.new('sv'); cam.lens = FOC; cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL'; cam.clip_start = 0.05; cam.clip_end = 3000
ob = bpy.data.objects.new('sv', cam); sc.collection.objects.link(ob); sc.camera = ob
def placer(st):
    a, b = Vector(st['oeil']), Vector(st['vise']); ob.location = a
    ob.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    st['matrice'] = [list(r) for r in ob.matrix_world]
if MODE == 'apercu':
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 800
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = True; sh.show_cavity = True; sh.shadow_intensity = 0.55
    sc.display.light_direction = (0.45, 0.5, 0.74); sc.world.color = (0.05, 0.055, 0.07)
    bpy.data.collections['07 Voute de la caverne'].hide_render = True
    sc.render.resolution_x, sc.render.resolution_y = w, round(w * 9 / 16)
    for st in stations:
        placer(st); sc.render.filepath = f"{OUT}/apercu_{st['i']:02d}.png"; bpy.ops.render.render(write_still=True)
        print('apercu', st['i'], st['s'], st['oeil'], flush=True)
else:
    w, h, smp = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    quels = [int(q) for q in sys.argv[6].split(',')] if len(sys.argv) > 6 else [st['i'] for st in stations]
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = smp; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    for o in bpy.data.collections['07 Voute de la caverne'].objects:
        o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    nb = bpy.data.materials['voute'].node_tree.nodes.get('Principled BSDF')
    nb.inputs['Emission Color'].default_value = (0.2, 0.19, 0.18, 1); nb.inputs['Emission Strength'].default_value = 0.5
    vl = sc.view_layers[0]; vl.use_pass_position = True; vl.use_pass_z = True
    sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '32'
    import time
    for st in stations:
        if st['i'] not in quels: continue
        placer(st); t = time.time()
        sc.render.filepath = f"{OUT}/vue_{st['i']:02d}.exr"; bpy.ops.render.render(write_still=True)
        print('RENDU', st['i'], round(time.time() - t, 1), 's', flush=True)
    for st in stations:
        if 'matrice' not in st: placer(st)
    json.dump({'longueur': L, 'pas': L / N, 'focale': FOC, 'largeur': w, 'hauteur': h, 'stations': stations},
              open(OUT + '/cameras.json', 'w'), indent=1)
