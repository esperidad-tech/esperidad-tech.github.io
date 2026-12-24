"""Les matières peintes des pièces composées à la main : un dessin discret (veines du bois, grain de la pierre, tresse de l'osier) multiplié par la couleur de chaque morceau.
Peu de matières, beaucoup de couleurs : la couleur est dans la couche « Col », donc un seul bois sert à tous les bois."""
import bpy, os, math
import numpy as np
DOS = '/home/claude/village3d/textures/'; N = 512
def lin(h):
    h = h.lstrip('#'); o = []
    for i in (0, 2, 4): c = int(h[i:i+2], 16)/255; o.append(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)
    return tuple(o)
#          dessin, rugosité, métal, relief, taille d'une répétition (m)
SURF = {'Bois peint':('bois', .52, 0, .55, (.62, 1.7)), 'Pierre peinte':('pierre', .85, 0, .8, (1.1, 1.1)), 'Enduit':('enduit', .93, 0, .5, (1.9, 1.9)), 'Cuir':('cuir', .55, 0, .5, (.5, .5)), 'Tissu peint':('tissu', .95, 0, .35, (.22, .22)),
 'Osier':('osier', .72, 0, 1.0, (.22, .22)), 'Metal peint':('metal', .42, .7, .4, (.45, .45)), 'Papier':('papier', .9, 0, .15, (.7, .7)), 'Paille':('paille', .92, 0, .9, (.8, 1.5)), 'Mat':(None, .85, 0, 0, (1, 1)), 'Email':(None, .2, 0, 0, (1, 1)), 'Cire':(None, .45, 0, 0, (1, 1)), 'Verre':(None, .06, 0, 0, (1, 1)), 'Feu':(None, 1, 0, 0, (1, 1)), 'Liquide':(None, .05, 0, 0, (1, 1)), 'Miroir':(None, .03, 1, 0, (1, 1))}
DEUX_FACES = {'Tissu peint', 'Mat', 'Papier', 'Cuir'}
def bruit(g, ax, ay, p=1.0):
    """un bruit qui se répète sans couture ; ax, ay = combien de détails dans chaque sens"""
    fx = np.fft.fftfreq(N)[None, :]*N; fy = np.fft.fftfreq(N)[:, None]*N; q = np.sqrt((fx/ax)**2+(fy/ay)**2); a = 1/(1+q**2)**(p+.5); a[0, 0] = 0
    z = np.fft.ifft2(np.fft.fft2(g.standard_normal((N, N)))*a).real; return z/z.std()
def dessins():
    os.makedirs(DOS, exist_ok=True); g = np.random.default_rng(5); y, x = np.mgrid[0:N, 0:N]/N; D = {}; sm = lambda a, b, v: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
    # le bois : de longues veines qui ondulent, quelques nœuds, un trait plus sombre entre les cernes
    w = bruit(g, 2.2, .9, 1.2)*.05; no = np.zeros((N, N)); d = np.zeros((N, N))
    for cx, cy, r in ((.23, .31, .05), (.71, .78, .038), (.86, .2, .026)):
        dx = (x-cx+.5) % 1-.5; dy = (y-cy+.5) % 1-.5; q = np.sqrt((dx/r)**2+(dy/(r*2.6))**2); d += np.sign(dx)*.034*np.exp(-q*.75)*(r/.04); no = np.maximum(no, 1-sm(.45, 1.0, q))
    v = (x+w+d)*13; c = np.abs((v % 1)-.5)*2; h = .62+.3*sm(0, .55, c)+.05*bruit(g, 90, 2.0, .7)+.05*bruit(g, 5, 1.6, 1.2)-.3*no; h -= .16*(1-sm(.0, .12, c)); D['bois'] = h
    # la pierre : des nuages, des petits creux, des éclats clairs
    n = bruit(g, 7, 7, .9); m = bruit(g, 45, 45, .8); D['pierre'] = .84+.085*n+.045*m-.16*sm(1.7, 2.6, m)+.08*sm(1.5, 2.6, bruit(g, 18, 18, .8))
    n = bruit(g, 4, 4, 1.1); D['enduit'] = .92+.035*n+.018*bruit(g, 50, 50, .6)-.07*sm(1.55, 2.4, bruit(g, 9, 9, 1))+.03*bruit(g, 24, 5, .9)
    n = np.abs(bruit(g, 26, 26, 1.2)); D['cuir'] = .72+.2*sm(0, .5, n)+.085*bruit(g, 4, 4, 1.1)+.03*bruit(g, 90, 90, .5)
    a, b = np.sin(x*math.tau*32), np.sin(y*math.tau*32); D['tissu'] = .9+.07*np.maximum(a*(b > 0), b*(a > 0))+.03*bruit(g, 8, 8, 1)+.02*bruit(g, 100, 100, .4)
    # l'osier : dessus, dessous
    ni, nj = 6, 12; i = np.floor(x*ni); j = np.floor(y*nj); u = (x*ni) % 1; t = (y*nj) % 1; pair = (i+j) % 2; br = np.sin(t*math.pi)**.6*(.5+.5*np.sin((u if 1 else 0)*math.pi)**.55); h = np.where(pair > 0, .32+.78*br, .16+.42*np.sin(t*math.pi)**.6*(np.abs(u-.5)*2)); st = np.exp(-((u-.5)/.13)**2)*(pair == 0); D['osier'] = np.maximum(h, .85*st*(1-.25*np.abs(u-.5)*8))+.05*bruit(g, 40, 80, .7)
    D['metal'] = .84+.085*bruit(g, 9, 9, .9)+.045*bruit(g, 60, 60, .6)-.13*sm(1.6, 2.5, bruit(g, 14, 14, 1))
    D['papier'] = .93+.045*bruit(g, 3, 3, 1.2)+.02*bruit(g, 60, 60, .5)-.07*sm(1.7, 2.5, bruit(g, 6, 6, 1.1))
    # la paille, le foin, le chaume : des brins couchés dans le même sens, par paquets
    g2 = np.random.default_rng(23); D['paille'] = .7+.13*bruit(g2, 95, 2.6, .55)+.09*bruit(g2, 34, 3.2, .8)+.05*bruit(g2, 7, 4, 1.1)-.12*sm(1.2, 2.3, bruit(g2, 60, 2.2, .7))
    for k, h in D.items():
        h = np.clip(h, .05, 1.0); h = 1-(1-h)*{'bois':.62, 'pierre':.6, 'enduit':.6, 'osier':.95, 'paille':.8, 'tissu':.6}.get(k, .7)   # un dessin léger : un rendu de dessin animé, pas une photo
        rgb = np.stack([h**.82, h, h**1.22], -1) if k in ('bois', 'cuir', 'osier', 'paille') else np.stack([h**.95, h, h**1.06], -1)
        gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*2.6; gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*2.6; nn = np.stack([-gx, -gy, np.ones_like(h)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
        for nom, im in ((k, rgb), (k+' relief', nn*.5+.5)):
            I = bpy.data.images.new(nom, N, N, alpha=False); I.colorspace_settings.name = 'Non-Color'; px = np.ones((N, N, 4), np.float32); px[..., :3] = np.clip(im, 0, 1); I.pixels.foreach_set(px.ravel()); I.filepath_raw = DOS+nom+'.png'; I.file_format = 'PNG'; I.save(); bpy.data.images.remove(I)
SURF.setdefault('Luit bleu', (None, 1, 0, 0, (1, 1))); SURF.setdefault('Rayon', (None, 1, 0, 0, (1, 1)))      # ce qui luit (la couleur vient de la pièce)
def image(n):
    if not os.path.exists(DOS+n+'.png'): dessins()
    i = bpy.data.images.load(DOS+n+'.png', check_existing=True); i.colorspace_settings.name = 'Non-Color'
    if not i.packed_file: i.pack()
    return i
def matiere(n):
    m = bpy.data.materials.get(n)
    if m: return m
    d, ru, me, re, _ = SURF[n]; m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); v = t.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; s = v.outputs['Color']
    if d:
        i = t.nodes.new('ShaderNodeTexImage'); i.image = image(d); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; e = [q for q in x.inputs if q.type == 'RGBA']; t.links.new(i.outputs['Color'], e[0]); t.links.new(s, e[1]); s = next(o for o in x.outputs if o.type == 'RGBA')
        r = t.nodes.new('ShaderNodeTexImage'); r.image = image(d+' relief'); nm = t.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = re; t.links.new(r.outputs['Color'], nm.inputs['Color']); t.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    t.links.new(s, b.inputs['Base Color']); b.inputs['Roughness'].default_value = ru; b.inputs['Metallic'].default_value = me; m.use_backface_culling = n not in DEUX_FACES
    if n == 'Feu': [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; t.links.new(s, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .62
    if n == 'Luit bleu': b.inputs['Base Color'].default_value = (0, 0, 0, 1); [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; t.links.new(s, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.4
    if n == 'Rayon': [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; t.links.new(s, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .5; b.inputs['Alpha'].default_value = .02; m.use_backface_culling = False
    if n == 'Cire': b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.03, .012, .005)
    if n == 'Verre': b.inputs['Alpha'].default_value = .2; b.inputs['Specular IOR Level'].default_value = .9
    m.diffuse_color = (.5, .4, .3, 1); return m
