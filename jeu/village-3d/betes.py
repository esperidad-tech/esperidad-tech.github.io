"""Les animaux : un vrai volume lisse (des muscles fondus ensemble), des couleurs, et un squelette prêt à animer."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from formes import matiere, lin
def _cap(p, a, b, ra, rb): ab = b-a; t = np.clip(((p-a)@ab)/max(1e-9, ab@ab), 0, 1); return np.linalg.norm(p-(a+t[:, None]*ab), axis=1)-(ra+(rb-ra)*t)
def _ell(p, c, r): q = (p-c)/r; k0 = np.linalg.norm(q, axis=1); k1 = np.linalg.norm(q/r, axis=1); return np.where(k1 > 1e-9, k0*(k0-1)/np.maximum(k1, 1e-9), -min(r))
def bete(nom, formes_, os_, couleur, pas, lisse=.05, cible=2600, coll=None):
    """formes_ : ('c', a, b, ra, rb, k) capsule ou ('e', centre, rayons, k) ellipsoïde ; k = fondu. Symétrie gauche/droite : on écrit y>0 et 's' double."""
    F = []
    for f in formes_:
        sy = f[-1] == 's'; f = f[:-1] if sy else f; F.append(f)
        if sy: m = lambda v: (v[0], -v[1], v[2]); F.append(('c', m(f[1]), m(f[2]), *f[3:]) if f[0] == 'c' else ('e', m(f[1]), *f[2:]))
    lo = np.array([1e9]*3); hi = -lo
    for f in F:
        for c, r in (((f[1], f[3]), (f[2], f[4])) if f[0] == 'c' else ((f[1], max(f[2])),)) if f[0] == 'c' else (((f[1], max(f[2]))),): pass
        P_ = [(f[1], f[3]), (f[2], f[4])] if f[0] == 'c' else [(f[1], max(f[2]))]
        for c, r in P_: lo = np.minimum(lo, np.array(c)-r); hi = np.maximum(hi, np.array(c)+r)
    lo -= pas*3; hi += pas*3; n = np.ceil((hi-lo)/pas).astype(int)+1; g = np.stack(np.meshgrid(*[lo[i]+pas*np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); D = None
    for f in F:
        d = _cap(g, np.array(f[1], float), np.array(f[2], float), f[3], f[4]) if f[0] == 'c' else _ell(g, np.array(f[1], float), np.array(f[2], float)); k = (f[5] if f[0] == 'c' and len(f) > 5 else f[3] if f[0] == 'e' and len(f) > 3 else lisse)
        if D is None: D = d; continue
        h = np.clip(.5+.5*(D-d)/k, 0, 1); D = D*(1-h)+d*h-k*h*(1-h)
    V, T_, *_ = marching_cubes(D.reshape(n), 0, spacing=(pas,)*3); V += lo; me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in t[::-1]) for t in T_]); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, cible/len(T_)); m2 = o.modifiers.new('l', 'SMOOTH'); m2.iterations = 2; m2.factor = .35; dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); me2.name = nom
    for p in me2.polygons: p.use_smooth = True
    me2.materials.clear(); me2.materials.append(matiere('Pelage')); ca = me2.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); uv = me2.uv_layers.new(name='UV')
    for l in me2.loops: v = me2.vertices[l.vertex_index]; c = couleur(v.co, v.normal); ca.data[l.index].color_srgb = (*[max(0, min(1, x)) for x in c], 1); uv.data[l.index].uv = (v.co.x, v.co.z)
    o = bpy.data.objects.new(nom, me2); coll.objects.link(o)
    # le squelette : chaque point suit l'os le plus proche
    ar = bpy.data.armatures.new(nom+' - squelette'); ao = bpy.data.objects.new(nom+' - squelette', ar); coll.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT'); E = {}
    for k, a, b, par in os_: e = ar.edit_bones.new(k); e.head, e.tail = a, b; E[k] = e; e.parent = E.get(par)
    bpy.ops.object.mode_set(mode='OBJECT'); co = np.array([v.co[:] for v in me2.vertices]); W = np.stack([np.maximum(1e-4, _cap(co, np.array(a, float), np.array(b, float), 0, 0)) for _, a, b, _ in os_], 1); W = 1/W**4; idx = np.argsort(-W, 1)[:, :2]
    vg = [o.vertex_groups.new(name=k) for k, *_ in os_]
    for i in range(len(co)): w = W[i, idx[i]]; w = w/w.sum(); [vg[idx[i, j]].add([i], float(w[j]), 'REPLACE') for j in (0, 1) if w[j] > .04]
    mo = o.modifiers.new('Squelette', 'ARMATURE'); mo.object = ao; o.parent = ao; ao.hide_render = True; return ao, o
def quadru(L, H, corps, cou, tete, pattes, extra=(), queue=None):
    return corps+cou+tete+pattes+list(extra)+(queue or [])
def os_quadru(x0, x1, zd, epaule, tete0, tete1, ya, za, gen, pied, queue=None, yb=None):
    yb = yb or ya; o = [('bassin', (x0, 0, zd), ((x0+x1)/2, 0, zd), None), ('dos', ((x0+x1)/2, 0, zd), (x1, 0, epaule), 'bassin'), ('cou', (x1, 0, epaule), tete0, 'dos'), ('tete', tete0, tete1, 'cou')]
    for c, s in (('g', 1), ('d', -1)): o += [('avant_haut_'+c, (x1, s*ya, za), (x1+.0, s*ya, gen), 'dos'), ('avant_bas_'+c, (x1, s*ya, gen), (x1, s*ya, pied), 'avant_haut_'+c), ('arriere_haut_'+c, (x0, s*yb, za), (x0-.02, s*yb, gen), 'bassin'), ('arriere_bas_'+c, (x0-.02, s*yb, gen), (x0, s*yb, pied), 'arriere_haut_'+c)]
    if queue: o.append(('queue', queue[0], queue[1], 'bassin'))
    return o
def oeil_noir(c, yeux, r=.022, noir=(.03, .025, .02)): return next((noir for y in yeux if (c-Vector(y)).length < r or (c-Vector((y[0], -y[1], y[2]))).length < r), None)
def animaux(coll):
    """rend {nom: (squelette, maillage)} ; tous regardent vers +x"""
    from mathutils import noise; B = {}
    # ---------------- vache (1,40 m au garrot)
    taches = lambda c, s: noise.noise(Vector((c.x*1.9+s, abs(c.y)*1.2+s*.3, c.z*1.9))) > .06
    def col_vache(s, brun):
        def f(c, n):
            y = oeil_noir(c, [(1.42, .13, 1.36)], .03)
            if y: return y
            if c.z < .09: return (.12, .1, .09)
            if c.x > 1.56: return (.75, .5, .45)
            if c.z < .72 and .62 > c.x > -.5 and abs(c.y) < .2 and c.x < -.12: return (.86, .6, .56)
            if c.x > 1.02 and c.z > 1.5: return (.78, .72, .6)
            t = 1 if not taches(c, s) else 0; return (.88, .85, .8) if t else brun
        return f
    f = [('e', (0, 0, 1.0), (.78, .33, .36)), ('e', (-.5, 0, 1.06), (.38, .32, .34)), ('e', (.52, 0, 1.04), (.36, .3, .38)), ('c', (.75, 0, 1.12), (1.15, 0, 1.3), .2, .15), ('e', (1.28, 0, 1.33), (.19, .125, .14)), ('c', (1.36, 0, 1.28), (1.58, 0, 1.17), .1, .082), ('e', (1.62, 0, 1.15), (.06, .085, .065)), ('c', (1.2, .1, 1.42), (1.18, .27, 1.4), .03, .035, .03, 's'), ('c', (1.24, .07, 1.45), (1.27, .17, 1.58), .026, .012, .02, 's'), ('e', (-.35, 0, .68), (.2, .15, .13)),
        ('c', (.55, .19, .95), (.56, .19, .5), .115, .07, .08, 's'), ('c', (.56, .19, .5), (.55, .19, .1), .055, .045, .03, 's'), ('c', (.55, .19, .09), (.585, .19, .035), .055, .06, .02, 's'), ('c', (-.6, .19, 1.0), (-.62, .2, .55), .16, .075, .09, 's'), ('c', (-.62, .2, .55), (-.68, .2, .4), .065, .052, .03, 's'), ('c', (-.68, .2, .4), (-.63, .2, .1), .05, .045, .03, 's'), ('c', (-.63, .2, .09), (-.595, .2, .035), .055, .06, .02, 's'), ('c', (-.86, 0, 1.24), (-.95, 0, .75), .03, .02, .03), ('e', (-.96, 0, .66), (.04, .04, .1), .02)]
    o = os_quadru(-.6, .55, 1.15, 1.15, (1.18, 0, 1.33), (1.65, 0, 1.15), .19, .95, .5, .03, ((-.86, 0, 1.24), (-.96, 0, .6)))
    B['Vache rousse'] = bete('Vache rousse', f, o, col_vache(3.1, (.42, .2, .1)), .032, .1, 3400, coll); B['Vache noire'] = bete('Vache noire', f, o, col_vache(8.7, (.07, .06, .06)), .032, .1, 3400, coll)
    # ---------------- cheval (1,55 m)
    def col_ch(base, crin):
        def f(c, n):
            y = oeil_noir(c, [(1.5, .1, 1.86)], .028)
            if y: return y
            if c.z < .09: return (.1, .08, .07)
            if (c.x > .72 and abs(c.y) < .05 and n.x < .3 and c.z > 1.38 and c.x < 1.45) or c.x < -.84: return crin
            if c.z < .42: return tuple(v*.55 for v in base)
            if c.x > 1.72: return tuple(v*.6 for v in base)
            return base
        return f
    f = [('e', (0, 0, 1.18), (.72, .27, .3)), ('e', (-.55, 0, 1.24), (.34, .29, .32)), ('e', (.52, 0, 1.2), (.32, .26, .35)), ('c', (.68, 0, 1.32), (1.2, 0, 1.78), .2, .115), ('c', (.6, 0, 1.52), (1.22, 0, 1.96), .035, .045, .05), ('e', (1.36, 0, 1.84), (.17, .1, .125)), ('c', (1.42, 0, 1.78), (1.7, 0, 1.55), .092, .07), ('e', (1.74, 0, 1.52), (.07, .065, .075)), ('c', (1.27, .055, 1.94), (1.26, .075, 2.07), .03, .012, .02, 's'),
        ('c', (.52, .16, 1.08), (.54, .16, .62), .11, .065, .08, 's'), ('c', (.54, .16, .62), (.53, .16, .16), .05, .038, .03, 's'), ('c', (.53, .16, .16), (.58, .16, .04), .045, .06, .03, 's'), ('c', (-.62, .16, 1.15), (-.6, .17, .7), .165, .08, .09, 's'), ('c', (-.6, .17, .7), (-.72, .17, .55), .065, .055, .03, 's'), ('c', (-.72, .17, .55), (-.67, .17, .16), .048, .038, .03, 's'), ('c', (-.67, .17, .16), (-.62, .17, .04), .045, .06, .03, 's'), ('c', (-.85, 0, 1.38), (-1.0, 0, 1.1), .045, .07, .04), ('c', (-1.0, 0, 1.1), (-1.02, 0, .6), .075, .03, .05)]
    o = os_quadru(-.62, .53, 1.35, 1.35, (1.25, 0, 1.85), (1.78, 0, 1.52), .16, 1.08, .62, .03, ((-.85, 0, 1.38), (-1.02, 0, .6)))
    B['Cheval bai'] = bete('Cheval bai', f, o, col_ch((.36, .18, .09), (.05, .04, .035)), .032, .09, 3400, coll); B['Cheval gris'] = bete('Cheval gris', f, o, col_ch((.55, .54, .52), (.8, .78, .74)), .032, .09, 3400, coll)
    # ---------------- cochon
    def col_co(c, n):
        y = oeil_noir(c, [(.56, .1, .5)], .018)
        if y: return y
        return (.6, .4, .37) if c.z < .05 else (.88, .58, .54) if c.x < .66 else (.8, .45, .43)
    f = [('e', (0, 0, .47), (.52, .235, .245)), ('e', (.32, 0, .48), (.26, .21, .22)), ('e', (-.35, 0, .48), (.24, .22, .235)), ('e', (.55, 0, .47), (.17, .13, .14)), ('c', (.62, 0, .44), (.76, 0, .39), .085, .062), ('c', (.765, 0, .39), (.785, 0, .387), .06, .058, .01), ('c', (.5, .09, .57), (.6, .15, .6), .035, .02, .02, 's'), ('c', (.28, .13, .36), (.29, .13, .05), .075, .042, .05, 's'), ('c', (-.36, .14, .38), (-.38, .14, .05), .09, .042, .06, 's'), ('c', (-.56, 0, .55), (-.62, .03, .6), .015, .012, .02), ('c', (-.62, .03, .6), (-.62, -.02, .56), .012, .008, .01)]
    B['Cochon'] = bete('Cochon', f, os_quadru(-.36, .28, .58, .55, (.5, 0, .5), (.79, 0, .39), .13, .36, .2, .01, ((-.56, 0, .55), (-.63, 0, .6))), col_co, .021, .07, 2400, coll)
    # ---------------- mouton
    def col_mo(c, n):
        y = oeil_noir(c, [(.62, .07, .72)], .015)
        if y: return y
        if c.x > .5 and not (c.x < .56 and c.z > .74) or c.z < .3: return (.13, .11, .1)
        k = .84+.14*noise.noise(c*22); return (k, k*.96, k*.88)
    r = random.Random(4); laine = [('e', (r.uniform(-.38, .36), r.uniform(-.17, .17), r.uniform(.42, .72)), (.12, .11, .11), .05) for _ in range(34)]
    f = [('e', (0, 0, .56), (.46, .235, .25))]+laine+[('e', (.4, 0, .7), (.15, .13, .15)), ('e', (.58, 0, .73), (.12, .078, .09), .03), ('c', (.64, 0, .69), (.72, 0, .64), .062, .048, .03), ('c', (.53, .07, .76), (.52, .17, .73), .022, .016, .02, 's'), ('c', (.26, .12, .4), (.27, .12, .04), .05, .03, .03, 's'), ('c', (-.28, .12, .42), (-.29, .12, .04), .055, .03, .03, 's'), ('e', (-.48, 0, .62), (.05, .05, .09), .04)]
    B['Mouton'] = bete('Mouton', f, os_quadru(-.28, .26, .66, .66, (.45, 0, .74), (.74, 0, .64), .12, .42, .22, .01), col_mo, .021, .06, 3000, coll)
    # ---------------- chèvre
    def col_cv(c, n):
        y = oeil_noir(c, [(.68, .062, .88)], .014)
        if y: return y
        if c.z > .98 and c.x < .66: return (.35, .3, .24)
        return (.12, .1, .09) if c.z < .06 or (n.z > .8 and c.x < .4) else (.72, .62, .5) if noise.noise(c*4) > -.1 else (.4, .27, .17)
    f = [('e', (0, 0, .58), (.42, .16, .19)), ('e', (-.3, 0, .6), (.18, .15, .18)), ('e', (.28, 0, .6), (.18, .14, .19)), ('c', (.36, 0, .66), (.56, 0, .86), .1, .065), ('e', (.63, 0, .88), (.11, .062, .072), .03), ('c', (.68, 0, .85), (.8, 0, .78), .05, .038, .03), ('c', (.74, 0, .76), (.73, 0, .64), .022, .006, .015), ('c', (.58, .05, .92), (.53, .14, .9), .02, .014, .02, 's'), ('c', (.58, .03, .94), (.48, .06, 1.08), .02, .014, .015, 's'), ('c', (.48, .06, 1.08), (.38, .09, 1.08), .014, .005, .01, 's'), ('c', (.27, .09, .5), (.28, .09, .04), .055, .024, .04, 's'), ('c', (-.32, .09, .52), (-.31, .09, .3), .075, .035, .04, 's'), ('c', (-.31, .09, .3), (-.32, .09, .04), .033, .024, .02, 's'), ('c', (-.44, 0, .68), (-.5, 0, .76), .025, .012, .02)]
    B['Chevre'] = bete('Chevre', f, os_quadru(-.32, .27, .68, .68, (.56, 0, .87), (.82, 0, .78), .09, .5, .28, .01, ((-.44, 0, .68), (-.51, 0, .77))), col_cv, .018, .05, 2800, coll)
    # ---------------- chien de Tim
    def col_ci(c, n):
        y = oeil_noir(c, [(.45, .05, .6)], .013) or oeil_noir(c, [(.585, 0, .55)], .022)
        if y: return y
        return (.86, .82, .75) if (c.z < .12 or n.z < -.5 or c.x > .5 or (c.x > .2 and n.x > .55)) else (.16, .13, .12)
    f = [('e', (0, 0, .37), (.29, .115, .125)), ('e', (.2, 0, .38), (.14, .11, .145)), ('e', (-.22, 0, .38), (.13, .11, .12)), ('c', (.27, 0, .44), (.38, 0, .56), .078, .062), ('e', (.42, 0, .58), (.085, .068, .07), .02), ('c', (.46, 0, .555), (.57, 0, .54), .042, .03, .025), ('c', (.38, .045, .63), (.36, .075, .7), .024, .012, .015, 's'), ('c', (.36, .075, .7), (.39, .09, .67), .012, .01, .01, 's'), ('c', (.2, .07, .32), (.21, .07, .03), .045, .022, .03, 's'), ('c', (.21, .07, .025), (.245, .07, .02), .024, .022, .01, 's'), ('c', (-.24, .07, .35), (-.22, .07, .19), .065, .032, .03, 's'), ('c', (-.22, .07, .19), (-.27, .07, .12), .028, .022, .02, 's'), ('c', (-.27, .07, .12), (-.24, .07, .025), .022, .022, .02, 's'), ('c', (-.33, 0, .44), (-.48, 0, .58), .028, .035, .02), ('c', (-.48, 0, .58), (-.52, 0, .68), .034, .012, .02)]
    B['Chien'] = bete('Chien', f, os_quadru(-.24, .2, .43, .43, (.37, 0, .56), (.6, 0, .54), .07, .32, .17, .01, ((-.33, 0, .44), (-.52, 0, .68))), col_ci, .014, .035, 2600, coll)
    # ---------------- chat debout
    def col_ca(ra, rb):
        def f(c, n):
            y = oeil_noir(c, [(.245, .026, .295)], .0085, (.1, .3, .08))
            return y or (rb if math.sin(c.x*75+c.z*12) > .35 and c.z > .12 else ra)
        return f
    f = [('e', (0, 0, .185), (.15, .056, .064)), ('e', (.1, 0, .19), (.07, .053, .065)), ('e', (-.11, 0, .19), (.072, .058, .065)), ('c', (.14, 0, .215), (.19, 0, .27), .04, .036), ('e', (.215, 0, .285), (.045, .043, .04), .012), ('e', (.252, 0, .272), (.02, .023, .018), .01), ('c', (.2, .026, .315), (.198, .031, .345), .013, .004, .008, 's'), ('c', (.1, .034, .15), (.105, .034, .018), .021, .0125, .015, 's'), ('c', (-.12, .036, .165), (-.11, .036, .09), .033, .016, .018, 's'), ('c', (-.11, .036, .09), (-.125, .036, .018), .015, .0125, .012, 's'), ('c', (-.17, 0, .22), (-.26, 0, .28), .016, .015, .015), ('c', (-.26, 0, .28), (-.29, 0, .4), .015, .012, .012)]
    oc = os_quadru(-.12, .1, .215, .215, (.185, 0, .27), (.27, 0, .275), .035, .16, .085, .005, ((-.17, 0, .22), (-.29, 0, .4)))
    B['Chat roux'] = bete('Chat roux', f, oc, col_ca((.7, .36, .12), (.5, .2, .06)), .0075, .02, 2200, coll); B['Chat gris'] = bete('Chat gris', f, oc, col_ca((.34, .34, .36), (.2, .2, .22)), .0075, .02, 2200, coll)
    # ---------------- lapin
    f = [('e', (-.02, 0, .13), (.13, .078, .095)), ('e', (-.08, 0, .13), (.085, .083, .095)), ('e', (.1, 0, .17), (.06, .046, .05), .03), ('e', (.145, 0, .16), (.03, .03, .026), .015), ('c', (.075, .02, .21), (.035, .032, .31), .016, .012, .012, 's'), ('c', (.05, .035, .08), (.08, .035, .012), .022, .014, .015, 's'), ('c', (-.09, .055, .07), (.0, .06, .014), .035, .016, .015, 's'), ('e', (-.165, 0, .15), (.026, .026, .026), .01)]
    B['Lapin'] = bete('Lapin', f, os_quadru(-.09, .05, .17, .17, (.07, 0, .18), (.17, 0, .16), .045, .1, .05, .005), lambda c, n: oeil_noir(c, [(.12, .04, .178)], .008) or ((.85, .82, .77) if n.z < -.4 or c.x < -.16 else (.42, .32, .22)), .009, .025, 1600, coll)
    # ---------------- volailles
    def os_ois(cx, cz, tx, tz, q): return [('corps', (-.1, 0, cz), (cx, 0, cz), None), ('cou', (cx, 0, cz), (tx, 0, tz), 'corps'), ('tete', (tx, 0, tz), (tx+.06, 0, tz), 'cou'), ('queue', (-.1, 0, cz), q, 'corps'), ('aile_g', (.03, .07, cz+.02), (-.12, .09, cz), 'corps'), ('aile_d', (.03, -.07, cz+.02), (-.12, -.09, cz), 'corps'), ('patte_g', (0, .035, cz-.08), (.01, .035, .01), 'corps'), ('patte_d', (0, -.035, cz-.08), (.01, -.035, .01), 'corps')]
    def poule(nom, corps, camail, queue, k=1, coq=False, crete=.018):
        f = [('e', (0, 0, .21), (.135, .088, .1)), ('e', (.06, 0, .23), (.085, .075, .09)), ('c', (.09, 0, .27), (.13, 0, .375), .05, .03), ('e', (.142, 0, .395), (.034, .026, .03), .012), ('c', (.17, 0, .392), (.198, 0, .383), .012, .003, .006), ('e', (.14, 0, .43), (.03, .007, crete), .006), ('e', (.168, 0, .358), (.008, .008, .02), .005), ('e', (-.02, .078, .225), (.1, .022, .06), .02, 's'), ('c', (0, .036, .13), (.0, .036, .075), .03, .012, .02, 's'), ('c', (.0, .036, .075), (.005, .036, .015), .009, .008, .006, 's'), ('c', (-.03, .036, .01), (.05, .036, .01), .006, .005, .006, 's'), ('c', (.0, .036, .01), (.04, .06, .01), .005, .004, .005, 's')]
        f += [('c', (-.1, 0, .25), (-.2, y, .36), .035, .014, .03) for y in (-.03, 0, .03)] if not coq else [('c', (-.1, 0, .26), (-.2, y, .42), .035, .02, .03) for y in (-.03, 0, .03)]+[('c', (-.2, y, .42), (-.3, y*1.6, .38), .02, .016, .02) for y in (-.03, 0, .03)]+[('c', (-.3, y*1.6, .38), (-.34, y*1.8, .27), .016, .006, .015) for y in (-.03, 0, .03)]
        if k != 1: f = [tuple(v if isinstance(v, str) else tuple(u*k for u in v) if isinstance(v, tuple) else v*k for v in g)+(() if any(isinstance(v, float) for v in g[2:]) or g[0] == 'e' else ()) for g in f]
        def c_(c, n):
            c = c/k; y = oeil_noir(c, [(.155, .024, .402)], .0075)
            if y: return y
            if c.x > .183: return (.85, .55, .12)
            if (c.z > .415 or (c.x > .158 and c.z < .378 and c.z > .33)): return (.75, .07, .05)
            if c.z < .11: return (.85, .6, .2)
            if c.x < -.13: return queue
            return camail if c.z > .27 and c.x > .05 else tuple(v*(1+.25*noise.noise(c*34)) for v in corps)
        o = [(n_, tuple(v*k for v in a), tuple(v*k for v in b), p) for n_, a, b, p in os_ois(.09, .24, .135, .39, (-.2, 0, .36))]; return bete(nom, f, o, c_, .0085*k, .03*k, 2000, coll)
    B['Poule rousse'] = poule('Poule rousse', (.48, .22, .09), (.6, .32, .12), (.2, .1, .05)); B['Poule blanche'] = poule('Poule blanche', (.86, .84, .8), (.9, .88, .85), (.8, .78, .74)); B['Poule noire'] = poule('Poule noire', (.07, .07, .08), (.12, .1, .09), (.04, .05, .06)); B['Coq'] = poule('Coq', (.32, .12, .05), (.75, .42, .08), (.03, .11, .1), 1.22, True, .03); B['Poussin'] = poule('Poussin', (.92, .76, .22), (.95, .8, .28), (.9, .72, .2), .38, False, .004)
    def palmi(nom, corps, tete, bec, cou=1.0):
        zt = .3+.26*cou; f = [('e', (0, 0, .2), (.2, .105, .1)), ('e', (.1, 0, .21), (.11, .095, .1)), ('c', (.16, 0, .25), (.21, 0, zt-.03), .055, .03), ('e', (.23, 0, zt), (.045, .032, .034), .015), ('c', (.265, 0, zt-.006), (.325, 0, zt-.02), .018, .014, .01), ('e', (-.03, .092, .22), (.15, .024, .065), .02, 's'), ('c', (-.17, 0, .22), (-.28, 0, .27), .05, .018, .04), ('c', (.0, .05, .11), (.01, .05, .02), .02, .011, .015, 's'), ('e', (.045, .05, .012), (.055, .038, .009), .01, 's')]
        return bete(nom, f, os_ois(.16, .23, .21, zt, (-.28, 0, .27)), lambda c, n: oeil_noir(c, [(.245, .028, zt+.008)], .0085) or (bec if c.x > .272 or c.z < .075 else tete if c.z > .36 else tuple(v*(1+.18*noise.noise(c*24)) for v in corps)), .011, .035, 1900, coll)
    B['Oie'] = palmi('Oie', (.86, .85, .82), (.9, .89, .86), (.88, .48, .1), 1.05); B['Canard'] = palmi('Canard', (.5, .42, .33), (.04, .24, .13), (.82, .65, .12), .32); B['Cane'] = palmi('Cane', (.42, .3, .19), (.4, .29, .19), (.7, .45, .15), .3)
    return B
def pose_mange(ao, nom):
    """la tête descend vers le sol"""
    P = ao.pose.bones; ois = 'corps' in P
    for b in P: b.rotation_mode = 'XYZ'
    def tourne(b, a):           # a > 0 : vers le bas, autour de l'axe gauche-droite du monde
        ax = (P[b].bone.matrix_local.to_3x3().inverted() @ Vector((0, 1, 0))).normalized(); P[b].rotation_mode = 'AXIS_ANGLE'; P[b].rotation_axis_angle = (a, *ax)
    if ois: tourne('corps', .55 if 'O' != nom[0] else .3); tourne('cou', .9); tourne('tete', .55)
    else: tourne('cou', {'Vache':1.05, 'Cheva':1.45, 'Mouto':.85, 'Chevr':1.35, 'Cocho':.5}.get(nom[:5], 1.0)); tourne('tete', .25)
    return tourne
def poser(coll, ou):
    """les bêtes du village : des copies légères (debout ou en train de manger). ou = [(nom, x, y, z, cap, mange)]"""
    tmp = bpy.data.collections.new('tmp'); bpy.context.scene.collection.children.link(tmp); B = animaux(tmp); V = {}
    for n, (ao, o) in B.items():
        for m in (0, 1):
            if m: pose_mange(ao, n)
            bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = n+(' qui mange' if m else ''); V[n, m] = me
    for ao, o in B.values(): bpy.data.objects.remove(o); bpy.data.objects.remove(ao)
    bpy.data.collections.remove(tmp)
    for n, x, y, z, a, m in ou: q = bpy.data.objects.new(n, V[n, int(m)]); q.location = (x, y, z); q.rotation_euler.z = a; coll.objects.link(q)
def animer(ao, nom):
    """trois petites animations en boucle, 24 images par seconde : repos, marche, mange"""
    P = ao.pose.bones; ois = 'corps' in P; Y = {b.name:(b.bone.matrix_local.to_3x3().inverted() @ Vector((0, 1, 0))).normalized() for b in P}; Z = {b.name:(b.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, 1))).normalized() for b in P}
    for b in P: b.rotation_mode = 'QUATERNION'
    from mathutils import Quaternion
    def cle(b, f, a=0, l=0): P[b].rotation_quaternion = Quaternion(Y[b], a) @ Quaternion(Z[b], l); P[b].keyframe_insert('rotation_quaternion', frame=f)
    def action(n): ao.animation_data_create(); ac = bpy.data.actions.new(nom+' - '+n); ac.use_fake_user = True; ao.animation_data.action = ac; [setattr(b, 'rotation_quaternion', (1, 0, 0, 0)) for b in P]
    S = math.sin; q = [b.name for b in P if b.name.startswith('queue')]
    action('repos')
    for f in range(0, 97, 8): t = f/96*math.tau; [cle(b, f, .03*S(t*2), 0) for b in (('corps',) if ois else ('cou',))]; cle('tete' if not ois else 'cou', f, .06*S(t), .16*S(t)); [cle(b, f, 0, .3*S(t*3)) for b in q]
    action('marche'); per = 16 if ois else 28
    for k in range(9):
        f = k/8*per; t = k/8*math.tau
        if ois: [cle('patte_'+c, f, .55*S(t+p)) for c, p in (('g', 0), ('d', math.pi))]; cle('cou', f, .16*S(t*2)); cle('corps', f, .03*S(t*2), 0)
        else:
            for c, p in (('g', 0), ('d', math.pi)): cle('avant_haut_'+c, f, .42*S(t+p)); cle('avant_bas_'+c, f, .5*max(0, S(t+p-1.4))); cle('arriere_haut_'+c, f, .4*S(t+p+math.pi*.75)); cle('arriere_bas_'+c, f, -.45*max(0, S(t+p+math.pi*.75-1.4)))
            cle('cou', f, .05*S(t*2)); [cle(b, f, 0, .25*S(t)) for b in q]
    action('mange'); a = 1.0 if ois else {'Vache':1.05, 'Cheva':1.45, 'Mouto':.85, 'Chevr':1.35, 'Cocho':.5}.get(nom[:5], 1.0)
    for k in range(9):
        f = k*12; h = 1 if 0 < k < 8 else 0; p = .12*(k % 2)*h; cle('cou', f, a*h-p, 0); cle('tete', f, .25*h+p)
        if ois: cle('corps', f, .5*h)
    ao.animation_data.action = bpy.data.actions[nom+' - repos']
