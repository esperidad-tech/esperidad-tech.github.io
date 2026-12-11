# Prépare les golems d'Elyra pour la maquette de la ville d'en bas (le hangar sous le palais) : une seule fois, ou quand les modèles changent.
# python3 prepare_golems.py → golems_maquette.blend (à côté) : un objet par golem, maillage allégé (FACES : moins pour les petits, entier pour le colosse), sans texture, à sa vraie taille,
# les pieds au sol (z = 0), au milieu (x = y = 0), tourné vers +Y. Les modèles d'origine : jeu/maquettes/essai-3d/origine/golems/glb/<nom>-base.glb
# (Meshy, 30 000 triangles, texturés ; ne pas les jeter) ; leurs tailles (README de l'essai 3D) : rôdeur 1,6 m, faucheur 2,4 m, porte-dalle 2 m,
# colosse 3 m, bélier 2,4 m, tourbillon 1,9 m, frondeur 1,9 m.
import bpy, bmesh, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'maquettes', 'essai-3d', 'origine', 'golems', 'glb')
# 11 décembre, 18 h 05 — Romain : « tu t'étais trompé de modèle de golem, t'as dû prendre les anciens modèles… on les avait utilisés pour la phase 1 et 2 du
# Pisteur de l'enquête 10 » : ce sont maintenant LES NEUF GOLEMS DE TRIPO du combat du Pisteur en 3D (essai-3d/origine/golems/tripo/ et rodeur-3d/tripo.glb),
# à leur taille du combat (MOD3, combat-pisteur-3d/src/rendu3d.js). Tripo les fait regarder vers +x (glTF) ; le javelot et le réparateur vers -z ; le mortier
# vers +z ; le rôdeur (rodeur-3d) vers -y : ROT = le quart de tour pour qu'ils regardent vers +Y dans Blender (vérifié sur une image de face).
TRIPO = os.path.join(HERE, '..', '..', 'maquettes', 'essai-3d', 'origine', 'golems', 'tripo')
MODELES = {'rodeur': (os.path.join(TRIPO, '..', 'rodeur-3d', 'tripo.glb'), 1.45, 0), 'belier': (os.path.join(TRIPO, 'belier.glb'), 1.5, 90),
           'reparateur': (os.path.join(TRIPO, 'reparateur.glb'), 1.9, 0), 'porte-dalle': (os.path.join(TRIPO, 'porte-dalle.glb'), 2.0, 90),
           'mortier': (os.path.join(TRIPO, 'mortier.glb'), 2.2, 180), 'javelot': (os.path.join(TRIPO, 'javelot.glb'), 2.3, 0),
           'cuirasse': (os.path.join(TRIPO, 'cuirasse-debout.glb'), 2.3, 90), 'faucheur': (os.path.join(TRIPO, 'faucheur.glb'), 2.5, 90),
           'colosse': (os.path.join(TRIPO, 'colosse.glb'), 5.1, 90)}
TAILLES = {k_: v_[1] for k_, v_ in MODELES.items()}
FACES = {'rodeur': 3000, 'belier': 6000, 'reparateur': 5000, 'porte-dalle': 6000, 'mortier': 6000, 'javelot': 6000, 'cuirasse': 6000, 'faucheur': 9000, 'colosse': 30000}   # 11 décembre : dans le hangar, les gros font 7 m et 13 m — trop allégés, ils se voyaient en éclats
bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new('golem d Elyra (maquette)'); mat.diffuse_color = (0.42, 0.40, 0.37, 1)
gardes = []
for nom, h in TAILLES.items():
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=MODELES[nom][0])
    neufs = [o for o in bpy.data.objects if o not in avant]
    meshes = [o for o in neufs if o.type == 'MESH' and len(o.data.polygons) > 1000]      # (les anciens fichiers contenaient aussi une « Icosphere » de 80 faces, à laisser)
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
    def souder_(me):                                                       # (les coutures de Tripo : sommets doublés, petits trous ; soudés et bouchés, l'ombre de la maquette
        bm_ = bmesh.new(); bm_.from_mesh(me); bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=1e-4)      # n'a plus de traînées)
        bmesh.ops.holes_fill(bm_, edges=[e_ for e_ in bm_.edges if e_.is_boundary], sides=0)
        bmesh.ops.delete(bm_, geom=[e_ for e_ in bm_.edges if not e_.link_faces], context='EDGES'); bm_.to_mesh(me); bm_.free()
    souder_(me)
    n0 = len(me.polygons)
    dims_ = ob.dimensions; rm_ = ob.modifiers.new('etanche', 'REMESH'); rm_.mode = 'VOXEL'; rm_.voxel_size = max(dims_) / 260.0      # une peau fermée, sans trou :
    bpy.ops.object.modifier_apply(modifier='etanche')                                                                                   # l'ombre de la maquette n'a pas de traînées
    dec = ob.modifiers.new('allege', 'DECIMATE'); dec.ratio = min(1.0, FACES[nom] / max(len(me.polygons), 1))
    bpy.ops.object.modifier_apply(modifier='allege')
    souder_(me)
    # à sa taille, les pieds à z = 0, au milieu
    vs = [v.co for v in me.vertices]; zmin = min(v.z for v in vs); zmax = max(v.z for v in vs)
    cx = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cy = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
    k = h / (zmax - zmin)
    for v in me.vertices: v.co = Vector(((v.co.x - cx) * k, (v.co.y - cy) * k, (v.co.z - zmin) * k))
    # tourné vers +Y (ROT : le quart de tour, en degrés, autour de la verticale)
    a_ = math.radians(MODELES[nom][2]); c_, s_ = math.cos(a_), math.sin(a_)
    for v in me.vertices: v.co = Vector((c_ * v.co.x - s_ * v.co.y, s_ * v.co.x + c_ * v.co.y, v.co.z))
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
