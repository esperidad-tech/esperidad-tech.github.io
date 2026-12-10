# Une vue normale (pas 360) depuis un arrêt, pour les essais de peinture par-dessus.
# python3 render_vue.py <clé d'arrêt> <cap en degrés> <largeur> <échantillons> <dossier> [depth]
import bpy, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
key, cap, W, S, OUT = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
DEPTH = len(sys.argv) > 6 and sys.argv[6] == 'depth'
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
src = {o['arret']: o for o in bpy.data.collections['08 Arrets (cameras)'].objects if 'arret' in o.keys()}[key]
cam = bpy.data.cameras.new('vue'); cam.lens = 24; cam.clip_start = 0.05; cam.clip_end = 2000
ob = bpy.data.objects.new('vue', cam); sc.collection.objects.link(ob)
ob.location = src.location; ob.rotation_euler = (math.pi / 2, 0, math.radians(-cap)); sc.camera = ob
name = src.name.replace(' - ', '_').replace(' ', '_').replace("'", '') + f'_cap{int(cap)}'
sc.render.filepath = f'{OUT}/{name}_blocs.png'; t = time.time(); bpy.ops.render.render(write_still=True); print('BLOCS', name, round(time.time() - t, 1), flush=True)
if DEPTH:
    dm = bpy.data.materials.new('profondeur'); dm.use_nodes = True; nt = dm.node_tree; nt.nodes.clear()
    cd = nt.nodes.new('ShaderNodeCameraData'); m1 = nt.nodes.new('ShaderNodeMath'); m2 = nt.nodes.new('ShaderNodeMath'); em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
    m1.operation = 'MULTIPLY_ADD'; m1.inputs[1].default_value = 1 / 6.0; m1.inputs[2].default_value = 1.0
    m2.operation = 'DIVIDE'; m2.inputs[0].default_value = 1.0
    nt.links.new(cd.outputs['View Distance'], m1.inputs[0]); nt.links.new(m1.outputs[0], m2.inputs[1]); nt.links.new(m2.outputs[0], em.inputs['Color']); nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    bpy.context.view_layer.material_override = dm; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Raw'
    sc.render.filepath = f'{OUT}/{name}_profondeur.png'; bpy.ops.render.render(write_still=True); print('PROFONDEUR', name, flush=True)
