# Écrit une copie .glb de la maquette (s'ouvre dans n'importe quel Blender : Fichier > Importer > glTF 2.0)
import bpy, os
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=HERE+'/Brumeval ville d en bas maquette.blend')
bpy.ops.export_scene.gltf(filepath=HERE+'/Brumeval ville d en bas maquette.glb', export_format='GLB', export_cameras=True, export_lights=False, export_apply=True, export_yup=True)
print('ok', os.path.getsize(HERE+'/Brumeval ville d en bas maquette.glb')//1024, 'Ko')
