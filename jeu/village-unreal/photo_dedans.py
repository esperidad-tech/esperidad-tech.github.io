"""Une photo DANS une maison, éclairée seulement par ses fenêtres (calculée par Blender, PAS par Unreal). python3 photo_dedans.py L H finesse taverne@a sage@b ..."""
import sys, os, math, json, subprocess
OUT = '/home/claude/vrai/'; a = sys.argv[1:]; W, H, S = map(int, a[:3])
if len(a) > 4:
    for n in a[3:]: r = subprocess.run([sys.executable, __file__, *a[:3], n], capture_output=True, text=True); print(((r.stdout.strip().splitlines() or ['?'])[-1]), '' if r.returncode == 0 else r.stderr[-400:], flush=True)
    sys.exit()
import bpy, time, numpy as np; from mathutils import Vector, Matrix; t0 = time.time(); q, v = a[3].split('@'); L = next(b for b in json.load(open('/home/claude/village3d/sortie/lieux.json')) if b['id'] == q); nom = L['nom'].replace('’', "'").replace("'", ' ')
p = list(map(float, v.split(','))) if ',' in v else json.load(open(os.path.dirname(os.path.abspath(__file__))+'/vues_dedans.json'))[q][v]
bpy.ops.wm.open_mainfile(filepath=OUT+'maisons/'+nom+'.blend'); D = bpy.data; sc = bpy.context.scene; r = sc.render; M = Matrix.Translation((L['x'], L['y'], L['h'])) @ Matrix.Rotation(math.radians(L['a']), 4, 'Z')
c = D.objects.new('c', D.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = p[5]; c.data.clip_start = .03; c.matrix_world = M @ Matrix.Translation(p[:3]) @ Matrix.Rotation(math.radians(p[3]), 4, 'Z') @ Matrix.Rotation(math.radians(90+p[4]), 4, 'X')
import portes; P_ = [o_ for k in D.collections if k.name.startswith('03') for o_ in k.objects]
if P_ and not os.environ.get('OUVERTES'):          # les portes fermées : la lumière n'entre que par les fenêtres
    T_ = portes.murs_bvh([o_ for k in D.collections if k.name.startswith('01') for o_ in k.objects if o_.type == 'MESH'])
    for o_ in P_: w_, e_ = portes.fermee(o_, T_, math.radians(L['a'])); o_.matrix_world = w_ if w_ else o_.matrix_world
with D.libraries.load(OUT+'Nature.blend') as (x, y): Z = np.load(OUT+'semis_maisons/'+nom+'.npz'); y.collections = [k for k in x.collections if k[2:].replace(' ', '_') in Z.files]
import instances; [instances.grappe(sc, k_.replace('_', ' '), Z[k_]) for k_ in Z.files]
import photo_reglages as PR; SUN = Vector(eval(os.environ.get('SOLEIL', '(-.80, .42, -.37)'))).normalized()
s = D.objects.new('Soleil', D.lights.new('Soleil', 'SUN')); s.data.energy = 64*PR.SOLEIL*float(os.environ.get('FORCE', 1.0)); s.data.angle = .012; s.data.color = PR.COULEUR; s.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(s)
w = D.worlds.new('matin'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'MULTIPLE_SCATTERING'; sk.sun_disc = False; sk.sun_elevation = math.asin(-SUN.z); sk.sun_rotation = math.atan2(-SUN.x, -SUN.y); bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 64*PR.CIEL*3.2; o = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(sk.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])
me = D.meshes.new('sol dehors'); e = 60; z = -.35; me.from_pydata([(-e, -e, z), (e, -e, z), (e, e, z), (-e, e, z)], [], [(0, 1, 2, 3)]); g = D.objects.new('sol dehors', me); g.matrix_world = M; sc.collection.objects.link(g); m = D.materials.new('dehors'); m.use_nodes = True; next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.26, .24, .15, 1); me.materials.append(m)
r.engine = 'CYCLES'; cy = sc.cycles; cy.samples = S; cy.use_denoising = True; cy.max_bounces = 7; cy.diffuse_bounces = 5; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.volume_bounces = 0; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 30; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.adaptive_min_samples = 24; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_light_tree = False; cy.debug_use_compact_bvh = True; cy.use_auto_tile = False
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; # des « portails » aux fenêtres : ils disent à Blender d'où vient la lumière du ciel (moins de grain)
import vert as _v; po = 0
for o_ in [o_ for k in D.collections if k.name.startswith('01') for o_ in k.objects if o_.type == 'MESH']:
    ids = {i for i, s in enumerate(o_.data.materials) if s and (s.name == 'Vitre' or s.name.startswith('Vitrail'))}; B = {}
    for f in o_.data.polygons:
        if f.material_index in ids and f.area > 1e-4: ce = o_.matrix_world @ f.center; n_ = (o_.matrix_world.to_3x3() @ f.normal).normalized(); B.setdefault(tuple(round(v_/1.5) for v_ in ce), []).append((ce, n_, f, o_))
    for G in B.values():
        n_ = max(G, key=lambda t: t[2].area)[1]; n_ = Vector((n_.x, n_.y, 0)).normalized()
        if n_.length < .5: continue
        t_ = Vector((-n_.y, n_.x, 0)); V_ = [o_.matrix_world @ o_.data.vertices[i].co for g_ in G for i in g_[2].vertices]; a_ = [v_.dot(t_) for v_ in V_]; z_ = [v_.z for v_ in V_]; cc = M.translation+Vector((0, 0, 1.2)); mi_ = sum(V_, Vector())/len(V_); n_ = n_ if (cc-mi_).dot(n_) > 0 else -n_; l_ = D.lights.new('portail', 'AREA'); l_.shape = 'RECTANGLE'; l_.size, l_.size_y = max(a_)-min(a_)+.04, max(z_)-min(z_)+.04; l_.cycles.is_portal = True; ol = D.objects.new('portail', l_); sc.collection.objects.link(ol); c0 = t_*((max(a_)+min(a_))/2)+n_*mi_.dot(n_); ol.location = Vector((c0.x, c0.y, (max(z_)+min(z_))/2))-n_*.03; ol.rotation_euler = n_.to_track_quat('-Z', 'Y').to_euler(); po += 1
s_ = r.image_settings; s_.media_type = 'MULTI_LAYER_IMAGE'; s_.file_format = 'OPEN_EXR_MULTILAYER'; s_.color_depth = '16'; os.makedirs(OUT+'photos', exist_ok=True); f_ = OUT+'photos/dedans %s %s' % (q, v if ',' not in v else 'x'); r.filepath = f_+'.exr'; t1 = time.time(); bpy.ops.render.render(write_still=True); t2 = time.time()
# deuxième passage, tout petit : seulement les rayons du soleil dans l'air un peu poussiéreux
B = [M.inverted() @ (o_.matrix_world @ Vector(k)) for o_ in D.objects if o_.type == 'MESH' and 'mur' in o_.name for k in o_.bound_box]; mn = [min(k[i] for k in B)+.05 for i in range(3)]; mx = [max(k[i] for k in B)-.05 for i in range(3)]; vx = [(x_, y_, z_) for x_ in (mn[0], mx[0]) for y_ in (mn[1], mx[1]) for z_ in (max(mn[2], -.1), min(mx[2], 9))]; mv = D.meshes.new('air'); mv.from_pydata(vx, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); ov = D.objects.new('air', mv); ov.matrix_world = M; sc.collection.objects.link(ov); mm = D.materials.new('air'); mm.use_nodes = True; n = mm.node_tree; n.nodes.clear(); vs = n.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value = float(os.environ.get('POUSSIERE', .02)); vs.inputs['Anisotropy'].default_value = .55; oo = n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(vs.outputs[0], oo.inputs['Volume']); mv.materials.append(mm)
for m_ in D.materials:
    if m_ == mm or m_.name in ('Vitre',) or m_.name.startswith('Vitrail') or not m_.node_tree: continue
    nn = m_.node_tree; al = next((l.from_socket for n_ in nn.nodes if n_.type == 'BSDF_PRINCIPLED' for l in n_.inputs['Alpha'].links), None); ou = [n_ for n_ in nn.nodes if n_.type == 'OUTPUT_MATERIAL']
    if not ou: continue
    df = nn.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (0, 0, 0, 1); [nn.links.remove(l) for l in list(ou[0].inputs['Surface'].links)]; nn.links.new(df.outputs[0], ou[0].inputs['Surface'])
for l_ in list(D.objects):
    if l_.name.startswith('portail'): D.objects.remove(l_)
bg.inputs[1].default_value = 0; r.resolution_x, r.resolution_y = W//2, H//2; cy.samples = 40; cy.max_bounces = 1; cy.use_adaptive_sampling = False; r.filepath = f_+' rayons.exr'; bpy.ops.render.render(write_still=True); t3 = time.time()
import brume, oeil; ch = brume.lire(f_+'.exr'); prend = lambda ch: next(np.asarray(x_[..., :3], np.float32) for k_, x_ in ch.items() if 'Combined' in k_); C = prend(ch); import cv2; V2 = prend(brume.lire(f_+' rayons.exr')); V2 = cv2.resize(cv2.GaussianBlur(V2, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_CUBIC); np.savez_compressed(f_+'.npz', C=C.astype(np.float16), V=V2.astype(np.float16)); C = C/64+np.maximum(V2, 0)/64; ex = oeil.faire(C, f_+'.jpg', float(os.environ.get('CLE', .055)), float(os.environ.get('FORCE_OEIL', .72)), sc); print(nom, v, 'ok portails', po, 'ouverture', ex, 'preparation %ds rendu %ds' % (t1-t0, t2-t1), 'rayons %ds' % (t3-t2))
