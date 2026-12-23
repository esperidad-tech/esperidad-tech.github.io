import bpy, sys, math, numpy as np
from PIL import Image
a = sys.argv[1:]; W, H, S = int(a[0]), int(a[1]), int(a[2]); bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval village.blend'); sc = bpy.context.scene; r = sc.render
r.engine = 'CYCLES'; sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; r.resolution_x, r.resolution_y = W, H; r.threads_mode = 'AUTO'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .1; m = bpy.data.objects['Bonhomme repere 1,70 m']
vl = sc.view_layers[0]
# la brume : une deuxième image dit où elle est (loin du centre du village), puis on mélange
bm = bpy.data.materials.new('brume'); bm.use_nodes = True; t = bm.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); cx = t.nodes.new('ShaderNodeCombineXYZ'); ln = t.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; mr = t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; mr.inputs[1].default_value = 62; mr.inputs[2].default_value = 93; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial')
L = t.links.new; L(g.outputs['Position'], sx.inputs[0]); L(sx.outputs[0], cx.inputs[0]); L(sx.outputs[1], cx.inputs[1]); L(cx.outputs[0], ln.inputs[0]); L(ln.outputs['Value'], mr.inputs[0]); L(mr.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0])
bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'); ciel = list(bg.inputs[0].default_value); force = bg.inputs[1].default_value; r.image_settings.file_format = 'PNG'
def lis(f): return np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255
for n in a[3:]:
    c = bpy.data.objects[n]; sc.camera = c; hs = c.get('heros'); m.hide_render = hs is None
    if hs: m.location = hs[:3]; m.rotation_euler.z = hs[3]
    sc.view_settings.exposure = 1.0 if n.startswith('Dedans') and 'forge' not in n else .15
    f = '/home/claude/village3d/sortie/'+n.replace(' ', '-')+'.png'; r.filepath = f; bpy.ops.render.render(write_still=True); A = lis(f)
    if n.startswith(('Dedans', 'Ferme', 'Foret', 'Puits', 'Crypte', 'Exterieur')): print(n, 'ok', flush=True); continue
    vl.material_override = bm; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1; sc.cycles.samples = 6; sc.view_settings.exposure = 0; r.filepath = '/tmp/masque.png'; bpy.ops.render.render(write_still=True); M = lis('/tmp/masque.png')[..., :1]
    vl.material_override = None; bg.inputs[0].default_value = ciel; bg.inputs[1].default_value = force; sc.cycles.samples = S; 
    haut = np.linspace(0, 1, A.shape[0])[:, None, None]; ciel_ = np.array([.66, .79, .87])*(1-haut)+np.array([.90, .92, .90])*haut if not n.startswith('Vue') else np.array([.87, .91, .90])
    M = M*.96; Image.fromarray((np.clip(A*(1-M)+ciel_*M, 0, 1)*255).astype(np.uint8)).save(f); print(n, 'ok', flush=True)
