"""Des arbres façon dessin animé (Romain, 24 décembre : « les arbres, ça nous sort du côté Pixar »).
Troncs et sapins : pack « Stylized Nature MegaKit » de Quaternius (licence CC0 : libre, même pour un jeu vendu). Les feuillages ronds sont faits ici : de vraies feuilles, une par une, posées sur des boules qui se chevauchent.
faire(sc) ajoute les collections « N Arbre », « N Arbre dore », « N Sapin … », « N Buisson rond »."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, noise
P = '/home/claude/nature/pack/glTF/'; D = bpy.data; tau = math.tau
def lin(h): return tuple(((c/255)/12.92 if c/255 <= .04045 else ((c/255+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16) for i in (1, 3, 5)))
def charge(n):
    av = set(D.objects); bpy.ops.import_scene.gltf(filepath=P+n+'.gltf'); O = [o for o in D.objects if o not in av]; M = [o for o in O if o.type == 'MESH'][0]; m = M.data.copy(); m.transform(M.matrix_world); [D.objects.remove(o) for o in O]; return m
def matiere(nom):
    m = D.materials.get(nom)
    if m: return m
    m = D.materials.new(nom); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); o = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'); l = t.links.new
    if nom == 'Feuille ronde':          # la couleur est dans les points ; la lumière passe un peu à travers
        v = N('ShaderNodeVertexColor'); v.layer_name = 'Col'; b.inputs['Roughness'].default_value = .55; b.inputs['Specular IOR Level'].default_value = .3; l(v.outputs[0], b.inputs['Base Color']); tr = N('ShaderNodeBsdfTranslucent'); h = N('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = .485; h.inputs['Value'].default_value = 1.7; l(v.outputs[0], h.inputs['Color']); l(h.outputs[0], tr.inputs[0]); x = N('ShaderNodeMixShader'); x.inputs[0].default_value = .38; l(b.outputs[0], x.inputs[1]); l(tr.outputs[0], x.inputs[2]); l(x.outputs[0], o.inputs[0])
    else:
        im = D.images.load(P+{'Ecorce ronde':'Bark_NormalTree.png', 'Aiguilles rondes':'Leaf_Pine_C.png'}[nom], check_existing=True); i = N('ShaderNodeTexImage'); i.image = im; h = N('ShaderNodeHueSaturation'); l(i.outputs[0], h.inputs['Color'])
        if nom == 'Ecorce ronde': h.inputs['Hue'].default_value, h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = .52, .55, 1.0; l(h.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; n = N('ShaderNodeTexImage'); n.image = D.images.load(P+'Bark_NormalTree_Normal.png', check_existing=True); n.image.colorspace_settings.name = 'Non-Color'; nm = N('ShaderNodeNormalMap'); l(n.outputs[0], nm.inputs['Color']); l(nm.outputs[0], b.inputs['Normal'])
        else:
            h.inputs['Hue'].default_value, h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = .49, .82, 1.2; v = N('ShaderNodeVertexColor'); v.layer_name = 'Col'; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; e = [q for q in mx.inputs if q.type == 'RGBA']; l(h.outputs[0], e[0]); l(v.outputs[0], e[1]); c = next(q for q in mx.outputs if q.type == 'RGBA'); l(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6; tr = N('ShaderNodeBsdfTranslucent'); h2 = N('ShaderNodeHueSaturation'); h2.inputs['Value'].default_value = 1.6; l(c, h2.inputs['Color']); l(h2.outputs[0], tr.inputs[0]); x = N('ShaderNodeMixShader'); x.inputs[0].default_value = .3; l(b.outputs[0], x.inputs[1]); l(tr.outputs[0], x.inputs[2]); tp = N('ShaderNodeBsdfTransparent'); y = N('ShaderNodeMixShader'); l(i.outputs[1], y.inputs[0]); l(tp.outputs[0], y.inputs[1]); l(x.outputs[0], y.inputs[2]); l(y.outputs[0], o.inputs[0])
    return m
VERTS = dict(ete=('#58813a', '#7a9f4b', '#3d6534'), clair=('#6f9443', '#93b05c', '#51793a'), or_=('#cb8a38', '#dba94e', '#a9632c'), sombre=('#48753d', '#648a4e', '#355a35'))
class Mail:
    def __init__(s): s.v, s.f, s.m, s.c, s.u = [], [], [], [], []
    def ajoute(s, v, f, m, c, uv=None): k = len(s.v); s.v += v; s.f += [tuple(k+i for i in q) for q in f]; s.m += [m]*len(f); s.c += c; s.u += uv or [(0, 0)]*len(v)
    def objet(s, nom, mats):
        m = D.meshes.new(nom); m.from_pydata(s.v, [], s.f); [m.materials.append(matiere(q)) for q in mats]; m.polygons.foreach_set('material_index', s.m); m.shade_smooth(); a = m.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.array(s.c, np.float32), np.ones(len(s.c))].ravel()); lv = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', lv); uv = m.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array(s.u, np.float32)[lv].ravel()); return D.objects.new(nom, m)
def feuillage(M, r, boules, pal, dens=26, taille=.2, mat=0, fleurs=None):
    """des boules de feuilles : (centre, rayon). Un cœur sombre, puis des feuilles en couches, tournées vers dehors, la pointe qui retombe"""
    base, haut, bas = (lin(q) for q in VERTS[pal]); zs = [c.z+R for c, R in boules]; zb = [c.z-R for c, R in boules]; z0, z1 = min(zb), max(zs)
    for c, R in boules:
        import bmesh
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=R*.8); b.verts.ensure_lookup_table(); o = r.uniform(0, 50); V = [tuple(c+v.co*(1+.14*noise.noise(v.co*2.2/R+Vector((o, 0, 0))))) for v in b.verts]; M.ajoute(V, [[v.index for v in f.verts] for f in b.faces], mat, [tuple(q*.42 for q in bas)]*len(V)); b.free()
        for couche, (q0, q1, dn) in enumerate(((.84, .93, .8), (.95, 1.07, 1.0))):
            n = int(4*math.pi*R*R*dens*dn)
            for i in range(n):
                u = 1-2*(i+.5)/n; a = i*2.39996+r.uniform(-.4, .4); w = math.sqrt(max(0, 1-u*u)); N = Vector((math.cos(a)*w, math.sin(a)*w, u)); g = 1+.13*noise.noise(N*1.9+Vector((o, 0, 0))); p = c+N*R*g*r.uniform(q0, q1)
                if any((p-c2).length < R2*.86 for c2, R2 in boules if c2 is not c): continue
                N = (N+Vector((r.uniform(-.35, .35), r.uniform(-.35, .35), .25))).normalized(); T = N.cross(Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), 1))); T = T.normalized() if T.length > .05 else Vector((1, 0, 0)); d = (N.cross(T)*(-1 if r.random() < .82 else 1)+N*.55).normalized(); T = d.cross(N).normalized(); N = T.cross(d).normalized(); L = taille*r.uniform(.75, 1.3); W = L*r.uniform(.3, .4)
                h = (p.z-z0)/max(.1, z1-z0); k = min(1, max(0, .18+.62*h+.35*(N.z*.5)+r.uniform(-.22, .22))); col = tuple((x+(y-x)*k)*r.uniform(.86, 1.14) for x, y in zip(bas, haut)) if k > .5 else tuple((x+(y-x)*k*1.3)*r.uniform(.86, 1.14) for x, y in zip(bas, base)); col = tuple(q*(.72 if couche == 0 else 1) for q in col)
                w1, w2 = T*W*.86, T*W*.8; m1, m2 = p+d*L*.22-N*L*.03, p+d*L*.62-N*L*.03; pts = [p-d*L*.12, p+d*L*.18+w1+N*L*.07, p+d*L*.6+w2+N*L*.07, p+d*L*1.02-N*L*.17, p+d*L*.6-w2+N*L*.07, p+d*L*.18-w1+N*L*.07, m1, m2]; M.ajoute([tuple(q) for q in pts], [(0, 1, 6), (0, 6, 5), (1, 2, 7, 6), (6, 7, 4, 5), (2, 3, 7), (7, 3, 4)], mat, [tuple(q*k_ for q in col) for k_ in (.82, .97, 1.02, 1.08, 1.02, .97, .9, .96)])          # une feuille ovale, pliée le long de sa nervure
        if fleurs:
            for i in range(int(14*R*R*8)):
                a, u = r.uniform(0, tau), r.uniform(-.2, 1); w = math.sqrt(1-u*u); N = Vector((math.cos(a)*w, math.sin(a)*w, u)); p = c+N*R*1.08; T = N.cross(Vector((.3, .1, 1))).normalized(); B = N.cross(T); e = r.uniform(.05, .08); f = lin(r.choice(fleurs)); V = [tuple(p+N*.03)]+[tuple(p+(T*math.cos(j/10*tau)+B*math.sin(j/10*tau))*e*(1 if j % 2 == 0 else .55)+N*(.02 if j % 2 else .035)) for j in range(10)]; M.ajoute(V, [(0, j+1, (j+1) % 10+1) for j in range(10)], mat, [lin('#f3d05a')]+[f]*10)
def tronc(M, me, mat, part=0):
    """le tronc du pack : seulement les faces d'écorce"""
    uv = me.uv_layers[0].data; V = {}; vs, us, fs = [], [], []
    for p in me.polygons:
        if p.material_index != part: continue
        f = []
        for l in p.loop_indices:
            i = me.loops[l].vertex_index; u = tuple(round(q, 4) for q in uv[l].uv); k = (i, u)
            if k not in V: V[k] = len(vs); vs.append(tuple(me.vertices[i].co)); us.append(u)
            f.append(V[k])
        fs.append(f)
    M.ajoute(vs, fs, mat, [(1, 1, 1)]*len(vs), us)
def groupes(me, part=1, k=6):          # où le pack mettait ses feuilles
    from scipy.cluster.vq import kmeans2
    ids = {v for p in me.polygons if p.material_index == part for v in p.vertices}; X = np.array([me.vertices[i].co[:] for i in ids]); c, lab = kmeans2(X, k, seed=4, minit='++'); return [(Vector(c[i]), float(np.percentile(np.linalg.norm(X[lab == i]-c[i], axis=1), 80))) for i in range(k) if (lab == i).sum() > 8]
def feuillu(n, graine, pal, large=1.0):
    r = random.Random(graine); me = charge('CommonTree_%d' % n); M = Mail(); tronc(M, me, 1); G = groupes(me); ce = sum((c for c, _ in G), Vector())/len(G); top = max(c.z+R for c, R in G); B = [(ce+(c-ce)*Vector((1.12, 1.12, 1.0)) if False else Vector((ce.x+(c.x-ce.x)*1.2*large, ce.y+(c.y-ce.y)*1.2*large, c.z)), R*1.1*large) for c, R in G]
    R0 = max(R for _, R in B); B.append((ce+Vector((0, 0, .12*R0)), R0*1.12)); m = 5+graine % 3          # un cœur, puis une couronne : l'arbre devient rond et plein
    for i in range(m): a = i/m*tau+r.uniform(-.3, .3); q = R0*r.uniform(.9, 1.2)*large; B.append((ce+Vector((math.cos(a)*q, math.sin(a)*q, R0*r.uniform(-.55, .15))), R0*r.uniform(.55, .78)))
    B.append((ce+Vector((r.uniform(-.3, .3), r.uniform(-.3, .3), R0*.95)), R0*.72)); feuillage(M, r, B, pal, 24, .24); return M.objet('a', ['Feuille ronde', 'Ecorce ronde'])
def sapin(n, graine):
    """le sapin du pack, deux fois plus fourni : une deuxième série de branches, tournée et un peu plus basse"""
    r = random.Random(graine); me = charge('Pine_%d' % n); M = Mail(); tronc(M, me, 1); uv = me.uv_layers[0].data; F = [p for p in me.polygons if p.material_index == 1]; zs = [me.vertices[v].co.z for p in F for v in p.vertices]; z0, z1 = min(zs), max(zs); T_ = [me.vertices[v].co for p in F for v in p.vertices if me.vertices[v].co.z > z1-.12*(z1-z0)]; ax = sum((Vector((q.x, q.y, 0)) for q in T_), Vector())/len(T_)
    for tour, (a, dz, k, to) in enumerate(((0, 0, 1, 1.12), (.62, -.16, .95, .8), (1.3, .1, .82, .95))):
        R = Matrix.Rotation(a, 4, 'Z'); V = {}; vs, us, cs, fs = [], [], [], []
        for p in F:
            f = []
            for l in p.loop_indices:
                i = me.loops[l].vertex_index; u = tuple(round(q, 4) for q in uv[l].uv); c = (i, u)
                if c not in V:
                    q = R @ (me.vertices[i].co-ax); q = Vector((q.x*k+ax.x, q.y*k+ax.y, q.z+dz)); V[c] = len(vs); vs.append(tuple(q)); us.append(u); h = (q.z-z0)/(z1-z0); d = math.hypot(q.x-ax.x, q.y-ax.y); g = to*(.62+.38*min(1, d/1.2))*(.86+.3*h); cs.append((g*1.03, g, g*.86))
                f.append(V[c])
            fs.append(f)
        M.ajoute(vs, fs, 0, cs, us)
    return M.objet('s', ['Aiguilles rondes', 'Ecorce ronde'])
def buisson(graine, pal, fleurs=None):
    r = random.Random(graine); M = Mail(); n = 4+graine % 3; feuillage(M, r, [(Vector((math.cos(i/n*tau)*.34, math.sin(i/n*tau)*.34, .32+r.uniform(-.05, .1))), r.uniform(.3, .42)) for i in range(n)]+[(Vector((0, 0, .55)), .42)], pal, 200, .088, 0, fleurs); return M.objet('b', ['Feuille ronde'])
def faire(sc):
    L = {'Arbre':[feuillu(1, 1, 'ete'), feuillu(2, 2, 'clair'), feuillu(5, 3, 'sombre'), feuillu(3, 4, 'ete', .9)], 'Arbre dore':[feuillu(1, 7, 'or_'), feuillu(5, 9, 'or_')], 'Sapin grand':[sapin(4, 1), sapin(2, 2)], 'Sapin moyen':[sapin(1, 3), sapin(3, 4), sapin(5, 5)], 'Buisson rond':[buisson(1, 'ete'), buisson(2, 'clair'), buisson(3, 'sombre'), buisson(4, 'ete', ('#e86a8a', '#f2a7bd')), buisson(5, 'clair', ('#fff4e0', '#f7d9ec'))]}
    for k, O in L.items():
        c = D.collections.get('N '+k) or D.collections.new('N '+k)
        if c.name not in sc.collection.children: sc.collection.children.link(c)
        for i, o in enumerate(O): o.name = 'N %s %02d' % (k, i+1); o['source'] = 'arbres/'+k; c.objects.link(o)
        print('%-20s %d modeles' % (k, len(O)), [round(o.dimensions.z, 1) for o in O], [len(o.data.polygons) for o in O])
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; faire(sc); bpy.context.view_layer.update(); x = 0
    for k in ('Arbre', 'Arbre dore', 'Sapin grand', 'Sapin moyen', 'Buisson rond'):
        for o in D.collections['N '+k].objects: o.location.x = x+o.dimensions.x/2; x += o.dimensions.x+.3
    c = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = x+.5; c.location = (x/2, -60, 6.6); c.rotation_euler = (math.radians(88), 0, 0); c.data.clip_end = 300; s = D.objects.new('s', D.lights.new('s', 'SUN')); s.data.energy = 6; s.data.color = (1, .82, .58); s.rotation_euler = Vector((-.7, .5, -.55)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(s); w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; q = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); q.inputs[0].default_value = (.45, .65, 1, 1); q.inputs[1].default_value = .9
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x = 1800; sc.render.resolution_y = int(1800*12.5/(x+.5)); sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = '/tmp/ar2.jpg'; bpy.ops.render.render(write_still=True)
