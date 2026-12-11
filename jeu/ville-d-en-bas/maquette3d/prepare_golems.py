# Prépare les golems d'Elyra pour la maquette de la ville d'en bas (le hangar sous le palais) : une seule fois, ou quand les modèles changent.
# python3 prepare_golems.py → golems_maquette.blend (à côté) : un objet par golem, maillage allégé (FACES : moins pour les petits, entier pour le colosse), sans texture, à sa vraie taille,
# les pieds au sol (z = 0), au milieu (x = y = 0), tourné vers +Y. Les modèles d'origine : jeu/maquettes/essai-3d/origine/golems/glb/<nom>-base.glb
# (Meshy, 30 000 triangles, texturés ; ne pas les jeter) ; leurs tailles (README de l'essai 3D) : rôdeur 1,6 m, faucheur 2,4 m, porte-dalle 2 m,
# colosse 3 m, bélier 2,4 m, tourbillon 1,9 m, frondeur 1,9 m.
import bpy, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'maquettes', 'essai-3d', 'origine', 'golems', 'glb')
TAILLES = {'rodeur': 1.6, 'tourbillon': 1.9, 'frondeur': 1.9, 'porte-dalle': 2.0, 'faucheur': 2.4, 'belier': 2.4, 'colosse': 3.0}
FACES = {'rodeur': 3000, 'tourbillon': 4500, 'frondeur': 4500, 'porte-dalle': 6000, 'faucheur': 9000, 'belier': 14000, 'colosse': 40000}   # 11 décembre : dans le hangar, les gros font 7 m et 13 m — trop allégés, ils se voyaient en éclats
bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new('golem d Elyra (maquette)'); mat.diffuse_color = (0.42, 0.40, 0.37, 1)
gardes = []
for nom, h in TAILLES.items():
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, f'{nom}-base.glb'))
    neufs = [o for o in bpy.data.objects if o not in avant]
    meshes = [o for o in neufs if o.type == 'MESH' and len(o.data.polygons) > 1000]      # (chaque fichier contient aussi une « Icosphere » de 80 faces, à laisser)
    for o in neufs: o.animation_data_clear() if o.animation_data else None
    bpy.context.view_layer.update()
    # le maillage tel qu'on le voit (posé en A), puis plus rien d'autre
    dg = bpy.context.evaluated_depsgraph_get(); parts = []
    for o in meshes:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); me.transform(o.matrix_world); parts.append(me)
    for o in neufs: bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new(f'Golem {nom}', parts[0]); bpy.context.scene.collection.objects.link(ob)
    for me in parts[1:]:
        o2 = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o2)
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.collection.objects:
        if o.name == ob.name or o.name.startswith('p'): o.select_set(True)
    bpy.context.view_layer.objects.active = ob
    if len(parts) > 1: bpy.ops.object.join()
    me = ob.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.materials.clear(); me.materials.append(mat)
    for att in [a.name for a in me.color_attributes]: me.color_attributes.remove(me.color_attributes[att])
    n0 = len(me.polygons)
    dec = ob.modifiers.new('allege', 'DECIMATE'); dec.ratio = min(1.0, FACES[nom] / max(n0, 1))
    bpy.ops.object.modifier_apply(modifier='allege')
    # à sa taille, les pieds à z = 0, au milieu
    vs = [v.co for v in me.vertices]; zmin = min(v.z for v in vs); zmax = max(v.z for v in vs)
    cx = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
    k = h / (zmax - zmin)
    for v in me.vertices: v.co = Vector(((v.co.x - cx) * k, (v.co.y - cy) * k, (v.co.z - zmin) * k))
    # tourné vers +Y (glTF regarde vers +Z, qui devient -Y dans Blender)
    for v in me.vertices: v.co = Vector((-v.co.x, -v.co.y, v.co.z))
    me.update()
    for o in list(bpy.context.scene.collection.objects):
        if o is not ob and o.type != 'MESH' or (o is not ob and o.name.startswith('p')): bpy.data.objects.remove(o, do_unlink=True)
    print(nom, ':', n0, '->', len(me.polygons), 'faces ;', round(h, 2), 'm ; largeur', round(max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices), 2), 'm')
for o in list(bpy.data.objects):
    if not o.name.startswith('Golem '): bpy.data.objects.remove(o, do_unlink=True)
for b in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures, bpy.data.actions):
    for d in list(b):
        if d.users == 0: b.remove(d)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'golems_maquette.blend'), compress=True)
print('golems :', sorted(o.name for o in bpy.data.objects))
