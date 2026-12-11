# Des images de contrôle d'un endroit de la maquette (moteur Workbench, rapide).
# python3 render_trajet.py <dossier> <x> <y> <taille en m> [vue=nom:x,y,z,vx,vy,vz ...] [arret=cle:cap ...] [dessus=non]
#   x, y : le centre de la vue de dessus, en unités du plan ; taille : sa largeur, en mètres ;
#   vue=nom:x,y,z,vx,vy,vz : une caméra placée en (x, y) du plan à z mètres, qui regarde le point (vx, vy) du plan à vz mètres ;
#   arret=cle:cap : à hauteur d'yeux (1,6 m) sur un arrêt, qui regarde vers le cap (0 = nord, 90 = est, 180 = sud, 270 = ouest).
import bpy, sys, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
OUT, X, Y, T = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=HERE + '/Brumeval ville d en bas maquette.blend')
sc = bpy.context.scene
bpy.data.collections['07 Voute de la caverne'].hide_render = 'voute=oui' not in sys.argv      # voute=oui : avec la voûte et les cristaux du plafond
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = True; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.shadow_intensity = 0.55
sc.display.light_direction = (0.45, 0.5, 0.74); sc.world.color = (0.05, 0.055, 0.07)
if 'voute=oui' in sys.argv: sh.show_shadows = False                  # (sinon la voûte fait de l'ombre sur toute la ville)
P = lambda x, y: ((x - 340) * 0.2, -(y - 350) * 0.2)
def rendre(nom, loc, rot, lens=24, w=1600, h=1000, ortho=None):
    cam = bpy.data.cameras.new(nom); cam.lens = lens; cam.clip_start = 0.05; cam.clip_end = 3000
    if ortho: cam.type = 'ORTHO'; cam.ortho_scale = ortho
    ob = bpy.data.objects.new(nom, cam); sc.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot; sc.camera = ob
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = f'{OUT}/{nom}.png'; bpy.ops.render.render(write_still=True); print('image', nom, flush=True)
if 'dessus=non' not in sys.argv:
    rendre('dessus', (*P(X, Y), 150), (0, 0, 0), w=1400, h=1400, ortho=T)
arrets = {o['arret']: o for o in bpy.data.collections['08 Arrets (cameras)'].objects if 'arret' in o.keys()}
for a in sys.argv[5:]:
    if a.startswith('vue='):
        nom, v = a[4:].split(':'); x, y, z, vx, vy, vz = map(float, v.split(','))
        loc = Vector((*P(x, y), z)); d = Vector((*P(vx, vy), vz)) - loc
        rendre(nom, loc, d.to_track_quat('-Z', 'Y').to_euler(), lens=22)
    if a.startswith('arret='):
        k, cap = a[6:].split(':'); o = arrets[k]
        rendre(f'arret_{k}_cap{cap}', o.location.copy(), (math.pi / 2, 0, math.radians(-float(cap))), lens=18)
print('ok', OUT)
