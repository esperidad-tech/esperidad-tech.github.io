"""Un héros de 1,70 m monte-t-il jusqu'aux cloches ? python3 monte.py   (après : python3 maisons.py eglise)"""
import bpy, json, math
from mathutils import Vector, Matrix
import clocher as CL
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/maisons/Église et clocher.blend'); D = bpy.data; b = next(q for q in json.load(open('/home/claude/village3d/sortie/lieux.json')) if q['id'] == 'eglise'); W = Matrix.Translation((b['x'], b['y'], b['h'])) @ Matrix.Rotation(math.radians(b['a']), 4, 'Z') @ Matrix.Translation((0, -b['d']/2+2.75, 0)); sc = bpy.context.scene
for c in D.collections:
    if c.name.startswith('03'): [setattr(o, 'hide_viewport', True) for o in c.objects]
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); R3 = W.to_3x3()
def ray(p, d, l): r = sc.ray_cast(dg, W @ p, (R3 @ d).normalized(), distance=l); return ((W.inverted() @ r[1])-p).length, r[4].name.split(' - ')[-1] if r[4] else '?' if r[0] else None, W.inverted() @ r[1] if r[0] else None
def ray(p, d, l):
    r = sc.ray_cast(dg, W @ p, (R3 @ d).normalized(), distance=l); return (((W.inverted() @ r[1])-p).length, r[4].name.split(' - ')[-1]) if r[0] else None
pb = {}; n = 0
for a, c in zip(CL.CHEM, CL.CHEM[1:]):
    a, c = Vector(a), Vector(c); L = (c-a).length; d = (c-a); d.z = 0; d.normalize(); k = Vector((-d.y, d.x, 0))
    for i in range(int(L/.1)+1):
        p = a+(c-a)*min(1, i*.1/L); s = ray(p+Vector((0, 0, .75)), Vector((0, 0, -1)), 1.6); n += 1
        if not s: pb.setdefault('trou sous les pieds', []).append([round(v, 1) for v in p]); continue
        z = p.z+.75-s[0]; h = ray(Vector((p.x, p.y, z+.35)), Vector((0, 0, 1)), 1.4)
        if h: pb.setdefault('tête : '+h[1], []).append([round(v, 1) for v in p]+[round(h[0]+.35, 2)])
        for q in (-1, 1):
            e = ray(Vector((p.x, p.y, z+1.15)), k*q, .27)
            if e: pb.setdefault('épaule : '+e[1], []).append([round(v, 1) for v in p]+[round(e[0], 2)])
        if abs(z-p.z) > .3: pb.setdefault('marche trop haute', []).append([round(v, 1) for v in p]+[round(z-p.z, 2)])
print(n, 'pas,', 'on monte jusqu\'aux cloches' if not pb else {k: (len(v), v[:4]) for k, v in pb.items()})
