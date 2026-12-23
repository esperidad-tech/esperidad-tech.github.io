"""Un héros (1,76 m, 68 cm de large) suit chaque couloir du donjon, le long escalier et la galerie."""
import bpy, json, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval donjon.blend'); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); CH = json.load(open('/home/claude/village3d/sortie/chemins-donjon.json')); portes = {o.name for o in bpy.data.collections['13 Portes et grilles'].objects} | {'La crypte - rayons de lune'}
def ray(o, d, l):
    r = sc.ray_cast(dg, o, d, distance=l)
    while r[0] and r[4].name in portes: o = r[1]+d*.01; r = sc.ray_cast(dg, o, d, distance=l)
    return (r[4].name, (r[1]-o).length, r[1]) if r[0] else None
n = 0
for k, P in CH.items():
    pb = {}; prev = None
    for i, p in enumerate(P):
        p = Vector(p); f = ray(p+Vector((0, 0, 1.0)), Vector((0, 0, -1)), 2.5)
        if not f: pb['trou'] = i; continue
        z = f[2].z
        if prev is not None and abs(z-prev) > .32: pb['marche %.2f' % (z-prev)] = i
        prev = z; t = ray(Vector((p.x, p.y, z+.35)), Vector((0, 0, 1)), 1.5)
        if t: pb['tête : %s à %.2f m en %s' % (t[0], t[1]+.35, [round(c, 1) for c in sc.objects['La salle aux trois portes'].matrix_world.inverted() @ t[2]])] = i
        for h in (.5, 1.0, 1.5):
            for a in range(8):
                q = ray(Vector((p.x, p.y, z+h)), Vector((math.cos(a*.785), math.sin(a*.785), 0)), .34)
                if q: pb['épaule : '+q[0]] = i
    n += 1
    if pb: print('X', k, len(P), dict(list(pb.items())[:5]))
print('passages testés', n)
