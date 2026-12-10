# Mesure chaque chemin de la maquette : sa pente la plus forte (sur 2 m) et s'il monte puis redescend entre deux arrêts.
# Romain, 10 décembre : « sur des montées quasiment à la verticale, tu peux pas mettre des escaliers » ; « on peut pas établir des règles ? »
# python3 mesure_chemins.py [pente maximale en degrés, 35 par défaut]   → la liste des chemins qui ne respectent pas la règle
import bpy, json, math, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); MAXI = float(sys.argv[1]) if len(sys.argv) > 1 else 35.0
bpy.ops.wm.open_mainfile(filepath=HERE + '/Brumeval ville d en bas maquette.blend')
P = json.load(open(HERE + '/plan.json')); wx = lambda x: (x - 340) * 0.2; wy = lambda y: -(y - 350) * 0.2
me = bpy.data.objects['Allees et escaliers'].evaluated_get(bpy.context.evaluated_depsgraph_get()); inv = me.matrix_world.inverted()
def sol(x, y):
    ok, pt, n, i = me.ray_cast(inv @ Vector((x, y, 120)), Vector((0, 0, -1))); return (me.matrix_world @ pt).z if ok else None
res = []
for a, b in P['edges']:
    A = Vector((wx(P['stops'][a][0]), wy(P['stops'][a][1]))); B = Vector((wx(P['stops'][b][0]), wy(P['stops'][b][1]))); L = (B - A).length; n = max(2, int(L / 0.5))
    h = [(k * L / n, v) for k, v in enumerate(sol(*(A + (B - A) * k / n)) for k in range(n + 1)) if v is not None]
    if len(h) < 6: res.append((a, b, None, None)); continue
    pente = 0
    for i in range(len(h)):
        for j in range(i + 1, len(h)):
            d = h[j][0] - h[i][0]
            if 1.8 <= d <= 2.4: pente = max(pente, math.degrees(math.atan(abs(h[j][1] - h[i][1]) / d))); break
    zs = [v for _, v in h]; res.append((a, b, pente, max(max(zs) - max(zs[0], zs[-1]), min(zs[0], zs[-1]) - min(zs))))
ok = [r for r in res if r[2] is not None]
print('chemins mesures :', len(ok), 'sur', len(res))
print('trop raides (plus de %g degres) :' % MAXI, sum(1 for r in ok if r[2] > MAXI), '| presque a la verticale (plus de 60) :', sum(1 for r in ok if r[2] > 60))
print('qui montent puis redescendent (plus de 0,6 m) :', sum(1 for r in ok if r[3] > 0.6))
for r in sorted(ok, key=lambda r: -r[2]):
    if r[2] > MAXI or r[3] > 0.6: print('  %s-%s : pente %.0f degres, bosse ou creux %.1f m' % r)
