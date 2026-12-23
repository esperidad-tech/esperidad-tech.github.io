import bpy, os
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval village.blend')
bpy.ops.object.select_all(action='DESELECT') if bpy.context.object else None
vl = bpy.context.view_layer
rep = set(bpy.data.collections['07 Reperes (ne pas exporter)'].objects)
for o in bpy.data.objects:
    if o not in rep and o.name in vl.objects: o.select_set(True)
f = '/home/claude/village3d/sortie/Brumeval village.glb'
bpy.ops.export_scene.gltf(filepath=f, use_selection=True, export_apply=False, export_vertex_color='MATERIAL', export_cameras=False, export_lights=False, export_yup=True, export_extras=True)
print('glb', round(os.path.getsize(f)/1e6, 1), 'Mo')
