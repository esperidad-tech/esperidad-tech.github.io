"""Chaque maison dans son fichier, entière et meublée, déjà à sa place dans le village (on l'importe dans Unreal à la position 0, 0, 0).
Tous les meubles sont des objets séparés, avec leur nom et leur pied comme origine : on peut les bouger, les cacher, les remplacer.
python3 maisons.py taverne forge ...   (sans rien : toutes) ; il faut avoir lancé build.py avant (sortie/lieux.json)"""
import sys, json, os, subprocess, math, time, re
os.chdir('/home/claude/village3d'); sys.path.insert(0, '/home/claude/village3d'); LI = {b['id']:b for b in json.load(open('sortie/lieux.json'))}; os.makedirs('sortie/maisons', exist_ok=True)
if len(sys.argv) != 2 or sys.argv[1] not in LI:
    for q in [a for a in sys.argv[1:]] or list(LI): r = subprocess.run([sys.executable, '-u', __file__, q], capture_output=True, text=True); print('\n'.join(l for l in (r.stdout+r.stderr).splitlines() if 'Deprec' not in l and not l.startswith(('Fra', ' Time', '  C.', '  w', 'Info'))) or q+' ?', flush=True)
    sys.exit()
import bpy, bmesh; from mathutils import Matrix, Vector
import batiments, interieurs, salles; from formes import Forme
t0 = time.time(); q = sys.argv[1]; b = dict(LI[q]); [b.pop(k, None) for k in ('wi', 'di', 'H', 'etage', 'cc', 'O', 'U', 'parts')]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'
nom = b['nom'].replace('’', "'"); co = {k:bpy.data.collections.new(n) for k, n in dict(murs='01 Murs', toit='02 Toit', por='03 Portes', gros='04 Sols plafonds enduits', meu='05 Meubles et objets', lum='06 Lumieres').items()}; [sc.collection.children.link(c) for c in co.values()]
F = batiments.FAIRE.get(q, batiments.ordinaire)(b); import assise, salir; assise.asseoir(F, b); salir.maison(F, b); F.nom = nom+' - murs'; L, PI = interieurs.meubler(b, F.I); I = F.I; W = Matrix.Translation((b['x'], b['y'], b['h'])) @ Matrix.Rotation(math.radians(b['a']), 4, 'Z')
o = F.objet(co['murs']); o.matrix_world = W
if getattr(F, 'G', None) and F.G.v: F.G.nom = nom+' - toit'; F.G.T = Matrix.Identity(4); g = F.G.objet(co['toit']); g.matrix_world = W
if hasattr(F, 'esc'): o['escalier'] = [c for v in F.esc for c in v]; o['etage'] = list(F.pal)
for k, (M, l, h, mt, sens) in enumerate(getattr(F, 'portes', [])): d = salir.objet(Forme.battant('%s - porte %d' % (nom, k+1), l, h, mt, sens, True)).objet(co['por']); d.matrix_world = W @ M
for i, (p, e, c) in enumerate(L): l_ = bpy.data.objects.new('Lumiere %02d' % (i+1), bpy.data.lights.new('Lumiere', 'POINT')); co['lum'].objects.link(l_); l_.data.energy = e*2.2; l_.data.color = c; l_.data.shadow_soft_size = .12; l_.location = W @ Vector(p)
# ---- le dedans, découpé objet par objet
prop = [None]*len(I.f); T_ = sorted(I.objs, key=lambda t: t[3]-t[4]); K = []
for k, v0, v1, f0, f1 in T_: K.append(k); prop[f0:f1] = [len(K)-1]*(f1-f0)      # les plus petits en dernier : ils gagnent
lots = {}
for i, w in enumerate(prop): lots.setdefault(w, []).append(i)
# un petit objet posé sur un meuble reste un objet à lui ; les structures (#sol, #enduit...) du même nom sont réunies
gr = {}
for w, fs in lots.items(): k = '#reste' if w is None else K[w]; gr.setdefault(k if k[0] == '#' else (k, w), []).extend(fs)
n = 0; tot = 0; compte = {}
for k, fs in gr.items():
    gros = isinstance(k, str); titre = k[1:] if gros else re.sub(r'<lambda>', 'objet', k[0]).replace('_u', '').replace('_', ' '); compte[titre] = compte.get(titre, 0)+1; S = Forme('%s - %s%s' % (nom, titre, '' if gros else ' %02d' % compte[titre])); S.mats = list(I.mats); m = {}; S.f = []
    for i in fs:
        f = I.f[i]
        for j in f[0]:
            if j not in m: m[j] = len(m)
        S.f.append((tuple(m[j] for j in f[0]),)+(f[1], [f[2][list(f[0]).index(j)] for j in f[0]] if False else f[2])+tuple(f[3:4])+((f[4],) if len(f) > 4 else ()))
    vs = [None]*len(m)
    for j, z in m.items(): vs[z] = I.v[j]
    c = Vector((0, 0, 0)) if gros else Vector(((min(v.x for v in vs)+max(v.x for v in vs))/2, (min(v.y for v in vs)+max(v.y for v in vs))/2, min(v.z for v in vs))); S.v = [v-c for v in vs]; salir.dedans(S, b, c.z, gros); ob = S.objet(co['gros' if gros else 'meu']); ob.matrix_world = W @ Matrix.Translation(c); n += 1
    us = {p.material_index for p in ob.data.polygons}
    for z in sorted(range(len(ob.data.materials)), reverse=True):
        if z not in us: ob.data.materials.pop(index=z)
# ---- un héros de 1,70 m entre par la porte et monte l'escalier
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pb = []
def ray(a, d, l): r = sc.ray_cast(dg, W @ a, (W.to_3x3() @ d).normalized(), distance=l); return (r[4].name.split(' - ')[-1], ((W.inverted() @ r[1])-a).length) if r[0] else None
[setattr(x, 'hide_viewport', True) for x in co['por'].objects]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
for P_ in PI[:1]:
    for x, y in P_.cibles[:1]:
        for k in range(0, 9):
            v = Vector((x, y-.9+.12*k, .0)); v = P_.TI @ v if hasattr(P_, 'TI') else v; h = ray(v+Vector((0, 0, .5)), Vector((0, 0, 1)), 1.3); pb += ['entrée, tête : '+h[0]] if h else []
            for z in (.5, 1.0, 1.5):
                for a in range(8): t = ray(v+Vector((0, 0, z)), Vector((math.cos(a*math.pi/4), math.sin(a*math.pi/4), 0)), .3); pb += ['entrée : '+t[0]] if t else []
if 'escalier' in o:
    e = [Vector(o['escalier'][i:i+3]) for i in (0, 3, 6, 9)]; d = e[2]-e[1]; LG = math.hypot(d.x, d.y); u = Vector((d.x/LG, d.y/LG, 0))
    for k in range(int(LG/.12)+1):
        v = e[1]+d*(k*.12/LG); r = ray(v+Vector((0, 0, .5)), Vector((0, 0, -1)), 1.5)
        if not r: pb.append('escalier : trou'); continue
        z = v.z+.5-r[1]; h = ray(Vector((v.x, v.y, z+.3)), Vector((0, 0, 1)), 1.5); pb += ['escalier, tête : '+h[0]] if h else []
        for s in (-1, 1): t = ray(Vector((v.x, v.y, z+1.1)), Vector((-u.y*s, u.x*s, 0)), .32); pb += ['escalier, épaule : '+t[0]] if t else []
[setattr(x, 'hide_viewport', False) for x in co['por'].objects]; tot = sum(sum(len(p.vertices)-2 for p in x.data.polygons) for x in bpy.data.objects if x.type == 'MESH')
f = 'sortie/maisons/%s.blend' % nom.replace("'", ' ').replace('’', ' '); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f), compress=True)
print('%-28s %4d objets %8d triangles %6.1f Mo %3d s | conflits %d | %s' % (nom, n, tot, os.path.getsize(f)/1e6, time.time()-t0, len(salles.CONFLITS), sorted(set(pb))[:6] or 'on entre et on monte'))
[print('   !', *c) for c in salles.CONFLITS[:8]]
