import os
HERE = os.path.dirname(os.path.abspath(__file__))
import bpy, sys, time
bpy.ops.wm.open_mainfile(filepath=HERE+'/Brumeval ville d en bas maquette.blend')
sc=bpy.context.scene
bpy.data.collections['07 Voute de la caverne'].hide_render=True
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_shadows=True; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.shadow_intensity=0.55
sc.display.light_direction=(0.45,0.5,0.74)
sc.world.color=(0.05,0.055,0.07)
sc.render.film_transparent=False
for name,rx,ry in [('Vue ensemble',1800,1200),('Vue de dessus',1400,1440),('Vue rapprochee',1800,1200)]:
    sc.camera=bpy.data.objects[name]; sc.render.resolution_x=rx; sc.render.resolution_y=ry
    sc.render.filepath=HERE+'/check_'+name.replace(' ','_')+'.png'
    t=time.time(); bpy.ops.render.render(write_still=True); print(name, round(time.time()-t,1))
