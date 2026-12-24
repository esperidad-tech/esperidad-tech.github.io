"""Prépare tout pour Unreal : un .glb par modèle, les images, la place de chaque chose (scene.json, semis/*.f32).
python3 exporter_unreal.py            -> tout (village, 37 maisons, nature, images)
python3 exporter_unreal.py village | nature | images | assemble | maison "Taverne"
Repère Unreal : x = x Blender × 100, y = -y Blender × 100, z = z Blender × 100 (centimètres)."""
import sys, os, json, glob, re, math, subprocess, unicodedata, shutil
OUT = '/home/claude/vrai/'; P = os.environ.get('PAQUET', '/home/claude/paquet-unreal/Brumeval Unreal')+'/donnees/'; M_ = P+'modeles/'
def net(s): s = unicodedata.normalize('NFKD', s.replace('œ', 'oe')).encode('ascii', 'ignore').decode(); return re.sub(r'_+', '_', re.sub(r'[^A-Za-z0-9]', '_', s)).strip('_')
VERRE = {'Vitre', 'Papier huile', 'Verre', 'Eau', 'Liquide', 'Eau vraie', 'Vitrail clair', 'Vitrail vert', 'Vitrail rouge', 'Vitrail bleu', 'Vitrail or', 'Vitrail peint', 'Eau claire', 'Jet'}; INVISIBLE = {'Rayon'}
if len(sys.argv) < 2:
    maisons = sorted(os.path.basename(f)[:-6] for f in glob.glob(OUT+'maisons/*.blend'))
    for a in [['village']]+[['maison', m] for m in maisons]+[['images'], ['mire'], ['nature'], ['vitraux'], ['assemble']]: r = subprocess.run([sys.executable, __file__, *a], capture_output=True, text=True); print(' '.join(a), ':', (r.stdout.strip().splitlines() or ['?'])[-1][:300] if r.returncode == 0 else r.stderr[-900:], flush=True)
    sys.exit()
import numpy as np; quoi = sys.argv[1]; os.makedirs(P+'morceaux', exist_ok=True); os.makedirs(P+'semis', exist_ok=True); os.makedirs(P+'textures', exist_ok=True)
def place(W):          # la matrice Blender -> [x, y, z, qx, qy, qz, qw, sx, sy, sz] Unreal
    t, q, s = W.decompose(); return [round(v, 5) for v in (t.x*100, -t.y*100, t.z*100, -q.x, q.y, -q.z, q.w, s.x, s.y, s.z)]
def coder(t):          # les couleurs vont de 0 à 2 : on range la racine de la moitié (8 bits suffisent alors)
    t = list(t); c = t[3].copy(); c[:, :3] = np.sqrt(np.clip(c[:, :3]/2, 0, 1)); t[3] = c; return tuple(t)
def trier(t, garde):          # séparer le verre et l'eau du reste
    ids = [i for i, n in enumerate(t[6]) if garde(n)]; k = np.isin(t[5], ids)
    if not k.any(): return None
    tl, tm = t[4][k], t[5][k]; u, inv = np.unique(tl, return_inverse=True); return tuple(a[u] for a in t[:4])+(inv.reshape(-1, 3).astype(np.int32), tm, t[6])
if quoi in ('village', 'maison', 'nature'):
    import bpy; from mathutils import Matrix, Vector, Euler; import glb
def sort(dossier, nom, t, L, masque=False, **k):
    """écrit un modèle (et sa partie en verre à part) et l'ajoute à la liste"""
    r = []
    for suf, f in (('', lambda n: n not in VERRE and n not in INVISIBLE), ('__verre', lambda n: n in VERRE)):
        q = trier(t, f)
        if q is None: continue
        os.makedirs(M_+dossier, exist_ok=True); n = net(nom)+suf; i = 2
        while any(x['nom'] == dossier+'/'+n for x in L): n = net(nom)+'_%d' % i+suf; i += 1
        nt, nv, mats = glb.ecrire(M_+'%s/%s.glb' % (dossier, n), q if masque else coder(q), n); mn, mx = q[0].min(0), q[0].max(0)
        L.append({'nom':dossier+'/'+n, 'matieres':mats, 'triangles':nt, 'points':nv, 'verre':bool(suf), 'boite':[round(float(v)*100, 1) for v in (mn[0], -mx[1], mn[2], mx[0], -mn[1], mx[2])], **k}); r.append(dossier+'/'+n)
    return r
def range_semis(Z, nom, dec=8):          # {sorte: points} -> semis par modèle
    noms = json.load(open(OUT+'dims.json')); S = {}
    for k_ in Z.files:
        k = k_.replace('_', ' '); p = Z[k_]
        if not len(p): continue
        if p.shape[1] > 8: p = p[p[:, 8] < .5]          # ce qui pousse sur une maison vient avec la maison
        cx, cy, cz = (np.cos(p[:, 3+i]/2) for i in range(3)); sx, sy, sz = (np.sin(p[:, 3+i]/2) for i in range(3)); w = cx*cy*cz+sx*sy*sz; x = sx*cy*cz-cx*sy*sz; y = cx*sy*cz+sx*cy*sz; z = cx*cy*sz-sx*sy*cz
        u = np.stack([p[:, 0]*100, -p[:, 1]*100, p[:, 2]*100, -x, y, -z, w, p[:, 6]], 1).astype('<f4')
        for i in np.unique(p[:, 7].astype(int)): S[net(noms[k][i % len(noms[k])][0][2:])] = u[p[:, 7].astype(int) == i]
    np.savez(P+'morceaux/semis '+nom+'.npz', **S); return sum(map(len, S.values()))
if quoi == 'village':
    bpy.ops.wm.open_mainfile(filepath=OUT+'Village vrai.blend'); D = bpy.data; L, Q, vu = [], [], {}
    for c, d in (('01 Terrain', 'terrain'), ('02e Pied des murs', 'terrain'), ('03 Pont et marches', 'pierre'), ('03b Paves', 'pierre'), ('04 Decor', 'decor'), ('04b Potager', 'potager'), ('09 Animaux', 'animaux')):
        for o in D.collections[c].objects:
            if o.type != 'MESH' or not len(o.data.polygons): continue
            sol = any(s and s.name == 'Sol vrai' for s in o.data.materials)
            if o.data not in vu:
                t = glb.tableau(o.data, None, 'Masque' if sol and 'Masque' in o.data.attributes and len([s for s in o.data.materials if s]) == 1 else 'Col', [s for s in o.data.materials])
                if t is None: continue
                if 'potager' in o.data: t = t[:6]+([('Terre du potager' if n == 'Sol vrai' else n) for n in t[6]],)
                vu[o.data] = sort(d, re.sub(r'\.\d+$', '', o.data.name), t, L, masque=sol and 'potager' not in o.data)
            for n in vu[o.data]: Q.append({'modele':n, 'acteur':net(o.name), 'dossier':'Village/'+d, 't':place(o.matrix_world)})
    ns = range_semis(np.load(OUT+'semis.npz'), 'village')
    cam = [{'nom':net(o.name), 'titre':o.name, 't':place(o.matrix_world), 'focale':round(o.data.lens, 2)} for o in D.objects if o.type == 'CAMERA' and not o.name.startswith(('Dedans', 'Crypte'))]
    # une caméra Blender regarde vers -z ; une caméra Unreal vers +x : on donne l'œil et le point visé
    for c in cam: o = D.objects[c['titre']]; e = o.matrix_world.translation; v = e+(o.matrix_world.to_3x3() @ Vector((0, 0, -10))); c['oeil'] = [round(e.x*100, 1), round(-e.y*100, 1), round(e.z*100, 1)]; c['vise'] = [round(v.x*100, 1), round(-v.y*100, 1), round(v.z*100, 1)]
    json.dump({'modeles':L, 'places':Q, 'cameras':cam}, open(P+'morceaux/village.json', 'w')); print(len(L), 'modeles', len(Q), 'places', ns, 'plantes et cailloux', sum(m['triangles'] for m in L)/1e6, 'M triangles')
elif quoi == 'maison':
    nom = sys.argv[2]; bpy.ops.wm.open_mainfile(filepath=OUT+'maisons/'+nom+'.blend'); D = bpy.data; L, Q = [], []; ids = net(nom); lots = {}
    LI = next(b for b in json.load(open('/home/claude/village3d/sortie/lieux.json')) if net(b['nom'].replace('’', ' ')) == ids); O = Vector((LI['x'], LI['y'], LI['h'])); T0 = Matrix.Translation(-O); et = LI['h']+LI.get('H', 2.8)
    for c in D.collections:
        k = c.name[:2]
        for o in c.objects:
            if o.type != 'MESH' or not len(o.data.polygons): continue
            if k == '03': lots['porte '+str(len(lots))] = [o]; continue
            z = o.matrix_world.translation.z; lots.setdefault({'01':'murs', '02':'toit', '04':'sols et plafonds'}.get(k, 'meubles en haut' if z > et else 'meubles en bas'), []).append(o)
    import portes; TM = portes.murs_bvh(lots['murs']) if 'murs' in lots else None
    for k, objs in lots.items():
        if k.startswith('porte'):
            o = objs[0]; t = glb.tableau(o.data, None); T = o.matrix_world; ouv = place(T); w_, _ = portes.fermee(o, TM, math.radians(LI['a'])); T = w_ if w_ else T
        else: t = glb.joindre([glb.tableau(o.data, T0 @ o.matrix_world) for o in objs]); T = Matrix.Translation(O)
        if t is None: continue
        for n in sort('maisons/'+ids, k, t, L): Q.append({'modele':n, 'acteur':ids+'_'+net(k)+('_verre' if n.endswith('__verre') else ''), 'dossier':'Maisons/'+ids, 't':place(T), **({'porte':1, 'ouverte':ouv} if k.startswith('porte') else {})})
    ns = range_semis(np.load(OUT+'semis_maisons/'+nom+'.npz'), 'maison '+ids); json.dump({'modeles':L, 'places':Q, 'cameras':[]}, open(P+'morceaux/maison %s.json' % ids, 'w')); print(len(L), 'modeles', ns, 'plantes', round(sum(m['triangles'] for m in L)/1e6, 2), 'M triangles', round(sum(os.path.getsize(M_+m['nom']+'.glb') for m in L)/1e6), 'Mo')
elif quoi == 'nature':
    import cv2; bpy.ops.wm.open_mainfile(filepath=OUT+'Nature.blend'); D = bpy.data; bpy.context.view_layer.update(); L = []; MT = {}
    ut = set()
    for f in glob.glob(P+'morceaux/semis *.npz'): ut |= set(np.load(f).files)
    def amont(s):          # remonter jusqu'à l'image
        t = None; vus = set(); pile = [(s, None)]
        while pile:
            s, t = pile.pop(0)
            for l in s.links:
                n = l.from_node
                if n in vus: continue
                vus.add(n)
                if n.type == 'TEX_IMAGE' and n.image: return n.image, t, l.from_socket.name
                q = t
                if n.type == 'HUE_SAT' and not n.inputs['Hue'].is_linked: q = [round(n.inputs[i].default_value, 3) for i in ('Hue', 'Saturation', 'Value')]
                pile += [(i, q) for i in n.inputs if i.is_linked]
        return None, None, None
    def lire(i, coul=False):
        import tempfile; d = i.packed_file.data; q = np.frombuffer(d, np.uint8)
        if i.file_format == 'OPEN_EXR':
            import OpenEXR; f = tempfile.mktemp('.exr'); open(f, 'wb').write(d)
            with OpenEXR.File(f) as e: c = e.parts[0].channels; a = next((v.pixels for v in c.values() if v.pixels.ndim == 3), None); a = a if a is not None else next(iter(c.values())).pixels
            os.remove(f); a = (np.clip(np.asarray(a, np.float32), 0, 1)*255).round().astype(np.uint8); return a[..., 2::-1] if a.ndim == 3 else a
        a = cv2.imdecode(q, cv2.IMREAD_UNCHANGED); a = (a/257).round().astype(np.uint8) if a.dtype == np.uint16 else a; return a
    def teinter(a, t):          # même calcul que le nœud Teinte/Saturation de Blender, en linéaire
        import colorsys; x = a[..., 2::-1].astype(np.float32)/255; x = np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4).astype(np.float32); h = cv2.cvtColor(x, cv2.COLOR_RGB2HSV); h[..., 0] = (h[..., 0]+(t[0]-.5)*360) % 360; h[..., 1] = np.clip(h[..., 1]*t[1], 0, 1); h[..., 2] = np.clip(h[..., 2]*t[2], 0, 1); x = cv2.cvtColor(h, cv2.COLOR_HSV2RGB); x = np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-9)**(1/2.4)-.055); return (np.clip(x, 0, 1)*255).round().astype(np.uint8)[..., ::-1]
    faits = {}
    def matiere(m):
        if m.name in MT: return
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None); e = {'genre':'nature', 'rugosite':.8}; MT[m.name] = e; d = t = a = n = None; k = net(m.name)
        if m.name == 'Feuille ronde': MT[m.name] = {'genre':'feuille', 'rugosite':.55}; return          # la couleur est dans les points
        if m.name == 'Aiguilles rondes': e['points'] = True
        if b: d, t, _ = amont(b.inputs['Base Color']); a, _, sa = amont(b.inputs['Alpha']); n, _, _ = amont(b.inputs['Normal'])
        if not a:          # l'alpha passe parfois par un mélange avec un fond transparent
            for x in m.node_tree.nodes:
                if x.type == 'TEX_IMAGE' and x.image and 'alpha' in x.image.name.lower(): a = x.image
        if not d:          # certaines plantes sont montées autrement : on se fie au nom des images
            I = [x.image for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image]; q = lambda *w: next((i for i in I if any(z in i.name.lower() for z in w)), None); d = q('diff', 'col'); n = n or q('nor'); a = a or q('alpha'); t = list(m['teinte']) if 'teinte' in m else None
        if d:
            c = lire(d)[..., :3] if lire(d).ndim == 3 else np.stack([lire(d)]*3, -1); c = teinter(c, t) if t else c
            if a: al = lire(a); al = al[..., 3] if al.ndim == 3 and al.shape[2] == 4 and a is d else al[..., 0] if al.ndim == 3 else al; al = al if al.shape == c.shape[:2] else cv2.resize(al, c.shape[1::-1]); c = np.dstack([c, al]); e['masque'] = True
            cv2.imwrite(P+'textures/N_%s_C.png' % k, c); e['couleur'] = 'N_%s_C.png' % k
            if 'periwinkle' in m.name: e['masque'] = True          # des feuilles pleines, mais fines : deux faces
        if n:
            f = 'N_%s_N.png' % net(n.name.rsplit('.', 1)[0]); e['normale'] = f
            if f not in faits: x = lire(n)[..., :3].copy(); x[..., 1] = 255-x[..., 1]; cv2.imwrite(P+'textures/'+f, x); faits[f] = 1          # Unreal lit le vert dans l'autre sens
    for c in D.collections:
        if not c.name.startswith('N '): continue
        for o in c.objects:
            n = net(o.name[2:])
            if ut and n not in ut: continue
            ms = [s.material for s in o.material_slots]; [matiere(m) for m in ms if m]; rond = str(o.get('source', '')).startswith('arbres/'); t = glb.tableau(o.data, None, 'Col' if rond else 'rien', ms); t = t if rond else t[:3]+(np.ones_like(t[3])*.5,)+t[4:]; sort('nature', o.name[2:], t, L, masque=not rond, sorte=c.name[2:], hauteur=round(max(v[2] for v in o.bound_box)*100, 1))
    json.dump({'modeles':L, 'places':[], 'cameras':[], 'matieres':MT}, open(P+'morceaux/nature.json', 'w')); print(len(L), 'modeles', len(MT), 'matieres', round(sum(m['triangles'] for m in L)/1e6, 2), 'M triangles', [k for k, v in MT.items() if 'couleur' not in v][:6])
elif quoi == 'vitraux':          # l'image de chaque vitrail vue du soleil : dans Unreal, une décalcomanie la projette au sol (une matière transparente n'y colore pas le soleil)
    import bpy, subprocess; from mathutils import Matrix, Vector; sys.path.insert(0, '/home/claude/village3d'); bpy.ops.wm.open_mainfile(filepath=OUT+'maisons/Église et clocher.blend'); D = bpy.data; sc = bpy.context.scene; SUN = Vector((-.80, .42, -.45)).normalized(); LI = next(b for b in json.load(open('/home/claude/village3d/sortie/lieux.json')) if b['id'] == 'eglise'); M = Matrix.Translation((LI['x'], LI['y'], LI['h'])) @ Matrix.Rotation(math.radians(LI['a']), 4, 'Z'); G = {}
    for o in [o for o in D.objects if o.type == 'MESH' and any(m and m.name == 'Vitrail peint' for m in o.data.materials)]:
        i_ = [i for i, m in enumerate(o.data.materials) if m and m.name == 'Vitrail peint']; W = o.matrix_world; N_ = W.to_3x3()
        for f in o.data.polygons:
            if f.material_index in i_ and f.area > 1e-5:
                c = W @ f.center; l = M.inverted() @ c
                if l.x > 4: G.setdefault(round(l.y/3.1), []).append(([W @ o.data.vertices[k].co for k in f.vertices], tuple(o.data.color_attributes['Col'].data[f.loop_start].color)[:3]))
    X = SUN.cross(Vector((0, 0, 1))).normalized(); Y = X.cross(SUN).normalized(); import cv2; L_ = []; lum = lambda v: int(round(255*(12.92*v if v <= .0031308 else 1.055*v**(1/2.4)-.055)))
    for k, F in sorted(G.items()):
        P2 = [([(q.dot(X), q.dot(Y)) for q in V], c) for V, c in F]; x0, x1 = min(p[0] for V, _ in P2 for p in V), max(p[0] for V, _ in P2 for p in V); y0, y1 = min(p[1] for V, _ in P2 for p in V), max(p[1] for V, _ in P2 for p in V); H_ = 1024; E_ = H_/(y1-y0); B_ = int((x1-x0)*E_); im = np.zeros((H_, B_, 4), np.uint8)
        for V, c in P2: cv2.fillPoly(im, [np.array([[(p[0]-x0)*E_, (y1-p[1])*E_] for p in V], np.int32)], (lum(min(1, c[2])), lum(min(1, c[1])), lum(min(1, c[0])), 255), cv2.LINE_AA)
        cv2.imwrite(P+'textures/VITRAIL_%d.png' % (k+3), im); c = sum((q for V, _ in F for q in V), Vector())/sum(len(V) for V, _ in F); L_.append({'image':'VITRAIL_%d.png' % (k+3), 'centre':[round(c.x*100, 1), round(-c.y*100, 1), round(c.z*100, 1)], 'direction':[round(SUN.x, 4), round(-SUN.y, 4), round(SUN.z, 4)], 'largeur':round((x1-x0)*100, 1), 'hauteur':round((y1-y0)*100, 1)})
    json.dump(L_, open(P+'morceaux/vitraux.liste', 'w')); print(len(L_), 'vitraux au soleil', [(v['largeur'], v['hauteur']) for v in L_][:2])
elif quoi == 'mire':
    import glb; C = [(x, y, z) for x in (0, 1) for y in (0, 2) for z in (0, 3)]; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; T3 = np.array([t for a, b, c, d in F for t in ((a, b, c), (a, c, d))]); co = np.array(C, np.float32)[T3.ravel()]; n = np.repeat(np.cross(co[1::3]-co[::3], co[2::3]-co[::3]), 3, 0); n = n/np.linalg.norm(n, axis=1, keepdims=True); glb.ecrire(P+'mire.glb', (co, n.astype(np.float32), co[:, :2].copy(), np.ones((len(co), 4), np.float32)*.5, np.arange(len(co)).reshape(-1, 3), np.zeros(len(T3), int), ['Mat']), 'mire'); print('mire')
elif quoi == 'images':
    import cv2; T = '/home/claude/nature/tex/'
    def im(k, q): return next(cv2.imread(T+'%s/%s_%s.%s' % (k, k, q, e), cv2.IMREAD_UNCHANGED) for e in ('jpg', 'png') if os.path.exists(T+'%s/%s_%s.%s' % (k, k, q, e)))
    def hsv(a, h, s, v): x = a.astype(np.float32)/255; x = np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4).astype(np.float32); q = cv2.cvtColor(x[..., ::-1], cv2.COLOR_RGB2HSV); q[..., 0] = (q[..., 0]+(h-.5)*360) % 360; q[..., 1] = np.clip(q[..., 1]*s, 0, 1); q[..., 2] = np.clip(q[..., 2]*v, 0, 1); x = cv2.cvtColor(q, cv2.COLOR_HSV2RGB)[..., ::-1]; x = np.where(x <= .0031308, x*12.92, 1.055*np.maximum(x, 1e-9)**(1/2.4)-.055); return (np.clip(x, 0, 1)*255).round().astype(np.uint8)
    for nom, k, t in (('herbe', 'leafy_grass', (.56, .95, .82)), ('foret', 'forest_leaves_02', (.5, 1, .9)), ('terre', 'stony_dirt_path', (.495, 1, 1.6)), ('berge', 'ganges_river_pebbles', (.5, 1, 1)), ('potager', 'farm_soil', (.5, 1, .85)), ('pierre1', 'rock_boulder_dry', (.49, .8, 1.12)), ('pierre2', 'worn_rock_natural_01', (.49, .8, 1.12))):
        c = hsv(im(k, 'diff')[..., :3], *t); h = im(k, 'disp'); h = h[..., 0] if h.ndim == 3 else h; h = (h/257).astype(np.uint8) if h.dtype == np.uint16 else h; h = cv2.normalize(h, None, 0, 255, cv2.NORM_MINMAX); n = im(k, 'nor_gl')[..., :3]; r = im(k, 'rough'); r = r[..., 0] if r.ndim == 3 else r; cv2.imwrite(P+'textures/SOL_%s_CH.png' % nom, np.dstack([c, h])); cv2.imwrite(P+'textures/SOL_%s_NR.png' % nom, np.dstack([n, r]))
    g = np.random.default_rng(12); N = 512
    def br(a, p): f = np.fft.fftfreq(N)*N; q = np.hypot(*np.meshgrid(f, f)); w = 1/(1+(q/a)**2)**p; w[0, 0] = 0; z = np.fft.ifft2(np.fft.fft2(g.standard_normal((N, N)))*w).real; z = (z-z.mean())/z.std(); return np.clip(.5+z*.17, 0, 1)
    cv2.imwrite(P+'textures/BRUIT.png', (np.dstack([br(4, 1.4), br(7, 1.4), br(16, 1.3), br(40, 1.3)])*255).round().astype(np.uint8))
    for f in glob.glob('/home/claude/village3d/textures/*.png'): n = os.path.basename(f)[:-4]; shutil.copy(f, P+'textures/M_%s.png' % net(n))
    print(len(os.listdir(P+'textures')), 'images', round(sum(os.path.getsize(P+'textures/'+f) for f in os.listdir(P+'textures'))/1e6), 'Mo')
elif quoi == 'assemble':
    J = {'modeles':[], 'places':[], 'cameras':[], 'matieres':{}}; S = {}
    for f in sorted(glob.glob(P+'morceaux/*.json')):
        j = json.load(open(f)); [J[k].extend(j[k]) for k in ('modeles', 'places', 'cameras')]; J['matieres'].update(j.get('matieres', {}))
    for f in glob.glob(P+'morceaux/semis *.npz'):
        z = np.load(f); [S.setdefault(k, []).append(z[k]) for k in z.files]
    J['vitraux'] = json.load(open(P+'morceaux/vitraux.liste')) if os.path.exists(P+'morceaux/vitraux.liste') else []
    [os.remove(f) for f in glob.glob(P+'semis/*')]; J['semis'] = []; H = {m['nom'].split('/')[-1]:m for m in J['modeles'] if m['nom'].startswith('nature/')}
    for k, v in sorted(S.items()):
        v = np.concatenate(v); m = H.get(k)
        if not m: print('sans modele', k); continue
        v.astype('<f4').tofile(P+'semis/%s.f32' % k); so = m['sorte']; loin = {'Gravier':3500, 'Herbe joint':4000, 'Mousse':3500, 'Caillou':8000, 'Ecorces':5000}.get(so, 9000 if so.startswith(('Pre', 'Tapis', 'P ')) else 14000 if m['hauteur'] < 150 else 0); J['semis'].append({'modele':m['nom'], 'fichier':'semis/%s.f32' % k, 'nombre':len(v), 'disparait_cm':loin, 'sorte':so})
    # les points de vue dans les maisons
    LI = {b['id']:b for b in json.load(open('/home/claude/village3d/sortie/lieux.json'))}
    for q, vs in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/vues_dedans.json')).items():
        for v, (x, y, z, cap, pen, foc) in vs.items():
            b = LI[q]; a = math.radians(b['a']); W = lambda x, y, z: (b['x']+x*math.cos(a)-y*math.sin(a), b['y']+x*math.sin(a)+y*math.cos(a), b['h']+z); c, p = math.radians(cap), math.radians(pen); e = W(x, y, z); t = W(x-math.sin(c)*math.cos(p)*10, y+math.cos(c)*math.cos(p)*10, z+math.sin(p)*10); J['cameras'].append({'nom':'Dedans_%s_%s' % (q, v), 'titre':'Dedans %s %s' % (net(b['nom']).replace('_', ' '), v), 'focale':foc, 'oeil':[round(e[0]*100, 1), round(-e[1]*100, 1), round(e[2]*100, 1)], 'vise':[round(t[0]*100, 1), round(-t[1]*100, 1), round(t[2]*100, 1)]})
    import matieres_unreal as MU; J['matieres'].update(MU.simples()); man = {n for m in J['modeles'] for n in m['matieres']}-set(J['matieres']); json.dump(J, open(P+'scene.json', 'w'), ensure_ascii=False)
    print(len(J['modeles']), 'modeles', len(J['places']), 'places', sum(s['nombre'] for s in J['semis']), 'plantes', 'matieres manquantes', man, round(sum(m['triangles'] for m in J['modeles'])/1e6, 1), 'M triangles')
