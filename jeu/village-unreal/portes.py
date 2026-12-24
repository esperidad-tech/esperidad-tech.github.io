"""Fermer les portes : elles sont modelées ouvertes, le pivot sur les gonds. On cherche le sens où la porte remplit juste le trou du mur."""
import math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
def murs_bvh(objs):
    V, F = [], []
    for o in objs:
        n = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [tuple(n+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)
def fermee(o, T, angle_maison):
    """rend la matrice de la porte fermée, ou None si on ne trouve pas"""
    xs = [v.co.x for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]; s = 1 if max(xs)+min(xs) > 0 else -1; l = max(xs) if s > 0 else -min(xs); h = max(zs); p = o.matrix_world.translation; act = o.matrix_world.to_euler().z; best = None
    for k in range(4):
        a = angle_maison+k*math.pi/2; d = Vector((math.cos(a), math.sin(a), 0))*s; n = Vector((-d.y, d.x, 0)); e = 0
        for z in (h*.3, h*.55, h*.75):
            for dec in (0, .06, -.06):          # du gond, vers le bout de la porte : on doit toucher l'autre côté du trou juste après la porte
                r = T.ray_cast(p+n*dec+Vector((0, 0, z))+d*.12, d, 3); e += min(1, abs((r[3]+.12 if r[0] else 3)-l-.03))
            for q in (.3, .6): m = p+d*l*q+Vector((0, 0, z)); e += sum(.5 for w in (1, -1) if (lambda r: r[0] is not None)(T.ray_cast(m, n*w, .45)))          # rien ne bouche le passage
        tour = abs((a-act+math.pi) % (2*math.pi)-math.pi); e += 0 if .8 < tour < 2.4 else 1.2          # une porte ouverte a tourné d'environ un quart de tour
        if best is None or e < best[0]: best = (e, a)
    return (Matrix.Translation(p) @ Matrix.Rotation(best[1], 4, 'Z') @ Matrix.Diagonal((*o.matrix_world.to_scale(), 1)), round(best[0], 2)) if best[0] < 4.5 else (None, round(best[0], 2))
