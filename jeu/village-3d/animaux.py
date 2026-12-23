"""Un fichier à part avec les 19 animaux, leur squelette et trois animations chacun (repos, marche, mange)."""
import bpy, animaux_dehors as betes
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; c = bpy.data.collections.new('Animaux'); sc.collection.children.link(c); B = betes.animaux(c); x = 0
for n, (ao, o) in B.items(): betes.animer(ao, n); ao.location.x = x; x += max(.7, ao.dimensions.x if False else o.dimensions.x)+.6; ao.hide_render = False
sc.render.fps = 24; sc.frame_end = 96; bpy.ops.wm.save_as_mainfile(filepath='/home/claude/village3d/sortie/Brumeval animaux.blend', compress=True)
bpy.ops.export_scene.gltf(filepath='/home/claude/village3d/sortie/Brumeval animaux.glb', export_animations=True, export_animation_mode='ACTIONS'); print('animaux', len(B), 'animations', len(bpy.data.actions))
