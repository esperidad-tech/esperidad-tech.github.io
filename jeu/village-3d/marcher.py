"""Un héros virtuel (1,76 m de haut, 68 cm de large, comme celui d'Unreal par défaut) essaie d'entrer par chaque porte."""
import bpy, math
from mathutils import Vector, Matrix
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval village.blend'); [bpy.data.objects.remove(o) for c_ in ('06 Herbes et cultures', '08 Modeles a semer', '09 Animaux', '04b Potager', '05 Arbres') for o in list(bpy.data.collections[c_].objects)]; sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
def ray(o, d, l): r = sc.ray_cast(dg, o, d, distance=l); return (r[4].name, (r[1]-o).length) if r[0] else None
bat = bpy.data.collections['02 Batiments'].objects; mauvais = 0; n = 0; haut = []
OUV = {'Écurie':[(0, 0)], 'Forge':[(-.6, 0)], 'Grange et grenier':[(0, 0)], 'Halle du marché':[(0, 0)]}
for p in bpy.data.collections['02d Portes'].objects:
    o = p.parent; M = o.matrix_world; loc = p.matrix_local.translation; s = -1 if p.data.vertices[0].co.x < -.01 or min(v.co.x for v in p.data.vertices) < -.3 else 1; l = max(abs(v.co.x) for v in p.data.vertices)
    R0 = p.matrix_local.to_3x3() @ Matrix.Rotation(math.radians(-99*s), 3, 'Z'); axe = R0 @ Vector((1, 0, 0)); entre = Vector((-axe.y, axe.x, 0)); c = loc+axe*s*l/2; n += 1; pb = []; zs = []; prev = None
    for k in range(-14, 13):
        q = M @ (c+entre*k*.12); r = ray(q+Vector((0, 0, 1.2)), Vector((0, 0, -1)), 6); z = q.z+1.2-r[1] if r else None
        if z is None: pb.append('trou'); break
        if prev is not None and abs(z-prev) > .34: pb.append('marche de %.2f m' % (z-prev))
        prev = z; zs.append(z); hd = ray(Vector((q.x, q.y, z+.4)), Vector((0, 0, 1)), 1.45)
        if hd: pb.append('tête : '+hd[0])
        for h in (.45, .95, 1.5):
            for a in range(8):
                d = M.to_3x3() @ (Matrix.Rotation(a*math.pi/4, 3, 'Z') @ entre); t = ray(Vector((q.x, q.y, z+h)), d.normalized(), .34)
                if t and -12 < k: pb.append('%s à %.1f m' % (t[0], k*.12))
    haut.append((round(zs[-1]-zs[0], 2) if zs else 0, o.name))
    if pb: mauvais += 1; print('X', o.name, sorted(set(pb))[:5])
print('portes testées', n, 'bloquées', mauvais); print('hauteur à monter pour entrer :', sorted(haut)[::-1][:12])
# les escaliers : on monte marche par marche, la tête ne doit rien toucher, et on doit pouvoir sortir en haut
ne = 0
for o in bat:
    if 'escalier' not in o: continue
    e = [Vector(o['escalier'][i:i+3]) for i in (0, 3, 6, 9)]; M = o.matrix_world; pb = []; ne += 1; d = (e[2]-e[1]); L = math.hypot(d.x, d.y); u = Vector((d.x/L, d.y/L, 0))
    for k in range(0, int(L/.12)+1):
        q = M @ (e[1]+d*(k*.12/L)); r = ray(q+Vector((0, 0, .5)), Vector((0, 0, -1)), 1.5)
        if not r: pb.append('trou'); continue
        z = q.z+.5-r[1]; h = ray(Vector((q.x, q.y, z+.3)), Vector((0, 0, 1)), 1.55)
        if h: pb.append('tête à %.2f m sous %s (marche à %.1f m)' % (h[1]+.3, h[0], k*.12))
        for s in (-1, 1):
            t = ray(Vector((q.x, q.y, z+1.1)), (M.to_3x3() @ Vector((-u.y*s, u.x*s, 0))).normalized(), .34)
            if t: pb.append('épaule : '+t[0])
    w_ = M @ Vector(o['etage']); h = ray(w_+Vector((0, 0, .4)), Vector((0, 0, 1)), 1.4)
    if h: pb.append('étage bas de plafond : '+h[0])
    if pb: print('X escalier', o.name, sorted(set(pb))[:4])
print('escaliers testés', ne)

# rien de la colline ne doit ressortir dans une pièce
for p in bpy.data.collections['02c Interieurs'].objects:
    o = p.parent; M = o.matrix_world; bb = [Vector(c) for c in p.bound_box]; x0, x1 = min(c.x for c in bb)+.15, max(c.x for c in bb)-.15; y0, y1 = min(c.y for c in bb)+.15, max(c.y for c in bb)-.15; k = 0; t = 0
    for i in range(15):
        for j in range(15):
            q = M @ Vector((x0+(x1-x0)*i/14, y0+(y1-y0)*j/14, 0)); r = sc.ray_cast(dg, Vector((q.x, q.y, q.z+.02)), Vector((0, 0, 1)), distance=2); t += 1; k += bool(r[0] and r[4].name == 'Terrain' and 'toit' in str((sc.ray_cast(dg, r[1]+Vector((0, 0, .05)), Vector((0, 0, 1)), distance=14)[4] or p).name))
    if k: print('X la colline ressort dans', o.name, k, 'points sur', t)
print('pièces testées', len(bpy.data.collections['02c Interieurs'].objects))
