import os
HERE = os.path.dirname(os.path.abspath(__file__))
import bpy, sys, time, os
keys=sys.argv[1].split(',')
DEPTH=len(sys.argv)<6 or sys.argv[5]!='nodepth'; W=int(sys.argv[2]); SAMPLES=int(sys.argv[3]); OUT=sys.argv[4]
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=HERE+'/Brumeval ville d en bas maquette.blend')
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True
sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=2; sc.cycles.use_adaptive_sampling=True
sc.render.resolution_x=W; sc.render.resolution_y=W//2; sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.render.image_settings.file_format='PNG'
# la voûte : visible, mais ne bloque pas la lumière de travail
for ob in bpy.data.collections['07 Voute de la caverne'].objects:
    ob.visible_shadow=False; ob.visible_diffuse=False; ob.visible_glossy=False
vm=bpy.data.materials['voute']; b=vm.node_tree.nodes.get('Principled BSDF'); b.inputs['Emission Color'].default_value=(0.2,0.19,0.18,1); b.inputs['Emission Strength'].default_value=0.5
# matériau de profondeur : blanc = près, noir = loin (0 à 120 m)
dm=bpy.data.materials.new('profondeur'); dm.use_nodes=True; nt=dm.node_tree; nt.nodes.clear()
cd=nt.nodes.new('ShaderNodeCameraData'); m1=nt.nodes.new('ShaderNodeMath'); m2=nt.nodes.new('ShaderNodeMath'); em=nt.nodes.new('ShaderNodeEmission'); out=nt.nodes.new('ShaderNodeOutputMaterial')
m1.operation='MULTIPLY_ADD'; m1.inputs[1].default_value=1/6.0; m1.inputs[2].default_value=1.0   # 1 + d/6
m2.operation='DIVIDE'; m2.inputs[0].default_value=1.0                                            # 1/(1+d/6) : blanc = près
nt.links.new(cd.outputs['View Distance'],m1.inputs[0]); nt.links.new(m1.outputs[0],m2.inputs[1]); nt.links.new(m2.outputs[0],em.inputs['Color']); nt.links.new(em.outputs['Emission'],out.inputs['Surface'])
cams={o['arret']:o for o in bpy.data.collections['08 Arrets (cameras)'].objects if 'arret' in o.keys()}
if keys==['ALL']: keys=sorted(cams)
vl=bpy.context.view_layer
for k in keys:
    ob=cams[k]; sc.camera=ob; name=ob.name.replace(' - ','_').replace(' ','_').replace("'",'')
    vl.material_override=None; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True; sc.render.image_settings.color_depth='8'; sc.view_settings.view_transform='Standard'
    sc.render.filepath=f'{OUT}/{name}_blocs.png'; t=time.time(); bpy.ops.render.render(write_still=True); t1=time.time()-t
    if not DEPTH: print('ARRET',k,name,round(t1,1),flush=True); continue
    vl.material_override=dm; sc.cycles.samples=1; sc.cycles.use_denoising=False; sc.render.image_settings.color_depth='16'; sc.view_settings.view_transform='Raw'
    sc.render.filepath=f'{OUT}/{name}_profondeur.png'; t=time.time(); bpy.ops.render.render(write_still=True)
    print('ARRET',k,name,round(t1,1),round(time.time()-t,1),flush=True)
