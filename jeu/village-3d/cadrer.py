"""Cherche une bonne place de caméra à hauteur d'homme : rien devant l'objectif, la cible bien visible. python3 cadrer.py"""
import bpy, math, json, random
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/village3d/sortie/Brumeval village.blend')
for o in list(bpy.data.objects):
    if o.type == 'MESH' and any(m.type == 'NODES' for m in o.modifiers): bpy.data.objects.remove(o)
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; T = bpy.data.objects['Terrain']; random.seed(4)
def bat(n): return next(o for o in bpy.data.collections['02 Batiments'].objects if n.lower() in o.name.lower() and not o.parent)
def ray(a, d, m): return sc.ray_cast(dg, a, d.normalized(), distance=m)
def sol(x, y):
    ok, p, n, i, o, _ = sc.ray_cast(dg, Vector((x, y, 60)), Vector((0, 0, -1)), distance=90)
    return (p.z, o.name) if ok else (None, '')
def cherche(nom, cibles, dmin, dmax, f, seul=None, haut=1.75, secteur=None):
    c = sum((Vector(k) for k in cibles), Vector())/len(cibles); best = []
    for _ in range(900):
        an = random.uniform(*(secteur or (0, 360))); d = random.uniform(dmin, dmax); x, y = c.x+math.cos(math.radians(an))*d, c.y+math.sin(math.radians(an))*d
        z, on = sol(x, y)
        if z is None or not any(k in on for k in (seul or ('Terrain', 'Pave', 'pave'))): continue
        o = Vector((x, y, z+haut)); v = c-o; r = Vector((-v.y, v.x, 0)).normalized(); vu = 0
        for k in cibles:
            k = Vector(k); ok, p, *_r = ray(o, k-o, (k-o).length); vu += (not ok) or (p-k).length < 1.2
        libre = 0; h = math.atan(18/f)
        for a in range(-4, 5):
            for b in (-.3, 0, .3):
                w = (v.normalized()+r*math.tan(h*a/4)+Vector((0, 0, b))); ok, p, *_r = ray(o, w, 14); libre += min(1, ((p-o).length if ok else 14)/9)
        best.append((vu/len(cibles)*2+libre/27, [round(q, 1) for q in o], [round(q, 1) for q in c], round(vu/len(cibles), 2)))
    best.sort(reverse=True); print(nom, f, best[:3], flush=True)
def pts(b, L): M = b.matrix_world; return [M @ Vector(k) for k in L]
for o in bpy.data.collections['02 Batiments'].objects:
    if not o.parent and any(k in o.name for k in ('glise', 'Ferme', 'Taverne', 'Moulin', 'Sage', 'Alchi', 'Barde', 'Pisteur')): print(o.name, [round(v, 1) for v in o.matrix_world.translation], [round(v, 1) for v in o.dimensions])
E = bat('glise'); cherche('Eglise', pts(E, [(0, -8, 9), (0, -14, 14), (4, -4, 5), (4, 4, 5), (0, -14, 3)]), 17, 34, 20)
F_ = bat('Ferme'); cherche('Ferme', pts(F_, [(-6, -5, 2), (0, -5, 3), (6, -5, 2), (0, 0, 7)]), 13, 26, 24)
V = bat('Taverne'); cherche('Taverne', pts(V, [(-4, -5.4, 3), (0, -5.4, 3.5), (4, -5.4, 3), (0, 0, 8)]), 9, 20, 24)
for n, k in (('Moulin', 5), ('Sage', 4), ('Alchi', 4), ('Barde', 4), ('Pisteur', 3)): B = bat(n); cherche(n, pts(B, [(-3, -4.5, 2.5), (3, -4.5, 2.5), (0, 0, 6)]), 10, 22, 24)
cherche('Foret', [(-14, 78, sol(-14, 78)[0]+2), (-10, 84, sol(-10, 84)[0]+3), (-20, 82, sol(-20, 82)[0]+3)], 9, 26, 22)
