"""Une maison vue de la rue, seule : python3 dehors_essai.py taverne [vue...]   vues : a (face, de trois quarts), d, g, v, h ; ou nom@x,y,z,cap,pente,focale"""
import sys, json, subprocess, math, os, time; sys.path.insert(0, '/home/claude/village3d'); os.chdir('/home/claude/village3d'); t0 = time.time()
import bpy; from mathutils import Matrix, Vector
import batiments, facades; from formes import Forme
E = os.environ.get
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; qui = sys.argv[1]
J = {q['id']:q for q in json.load(open('sortie/lieux.json'))}; b = dict(J[qui]); [b.pop(k, None) for k in ('wi', 'di', 'H', 'etage', 'cc', 'O', 'U', 'parts', 'top', 'rise')]
F = batiments.FAIRE[qui](b); import salir; salir.maison(F, b); co = sc.collection; g = -b['bas']; F.objet(co); G = getattr(F, 'G', None); G and G.v and G.objet(co)
nt = lambda X: sum(len(f[0])-2 for f in X.f); print(qui, 'murs', nt(F), 'toit', nt(G) if G else 0, 'portes', len(getattr(F, 'portes', [])), round(time.time()-t0, 1), 's', flush=True)
for k, (M, l, h, mt, sens) in enumerate(getattr(F, 'portes', [])): q = salir.objet(Forme.battant('porte %d' % k, l, h, mt, sens, True)).objet(co); q.matrix_world = M
try:
    import autour; n = autour.seul(b, co, g) if E('NU') is None else 0; print('autour', n, round(time.time()-t0, 1), flush=True)
except ImportError as e: print('sans autour', e)
S = Forme('sol'); S.bloc((0, 0, g-.1), (60, 60, .2), 'Terre battue', .001); S.objet(co)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .68, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); co.objects.link(s); s.data.energy = 4.2; s.data.angle = .03; s.data.color = (1, .88, .7); s.rotation_euler = Vector((.62, .68, -.62)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); co.objects.link(c); sc.camera = c; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = int(E('S', 10)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; r.use_persistent_data = True; r.resolution_x, r.resolution_y = [int(q) for q in E('T', '880x620').split('x')]; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .25; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
W, D = b['w'], b['d']; H = 3.0 if qui not in ('eglise',) else 9; L = max(W, 7); A = dict(a=((-L*.55, -D/2-L*.98, g+2.0), (0, -D/2+1.0, g+(b['top']+b['rise'])*.46+.3 if 'top' in b else g+3)), d=((W/2+L*.95, -D/2-L*.5, g+1.75), (W/2-1.5, 0, g+H)), g=((-W/2-L*.95, -D/2-L*.5, g+1.75), (-W/2+1.5, 0, g+H)), v=((L*.6, D/2+L*1.05, g+1.75), (0, D/2-1.2, g+H)), h=((-L*1.1, -D/2-L*1.2, g+11), (0, 0, g+3)), p=((-1.5, -D/2-4.2, g+1.65), (.3, -D/2, g+1.9)), q=((2.2, -D/2-4.2, g+1.65), (.3, -D/2, g+1.9)))
for v in sys.argv[2:] or ['a']:
    if '@' in v: n, q = v.split('@'); x, y, z, cap, pen, foc = map(float, q.split(',')); c.data.lens = foc; c.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(cap), 4, 'Z') @ Matrix.Rotation(math.radians(90+pen), 4, 'X')
    else: n = v; o, k = A[v]; c.data.lens = 27 if v in 'pq' else 22 if L > 9 else 24; c.location = o; c.rotation_euler = (Vector(k)-Vector(o)).to_track_quat('-Z', 'Y').to_euler()
    r.filepath = 'sortie/dehors/%s %s.jpg' % (qui, n); bpy.ops.render.render(write_still=True); print(n, round(time.time()-t0), 's', flush=True)
