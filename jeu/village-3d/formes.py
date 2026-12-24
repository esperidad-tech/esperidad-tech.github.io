"""Les outils de base : matériaux, blocs taillés, poutres, toits de chaume et de tuiles, fenêtres, portes.
Repère de chaque bâtiment : x = le long de la façade, -y = devant, z = en haut, en mètres."""
import bpy, bmesh, math, random
import numpy as np
import peinture, rustique as RU
from peinture import lin
from mathutils import Vector, Matrix, Euler, noise
from contextlib import contextmanager

# peu de matériaux, exprès : un village rustique, pas riche
COULEURS = {'Pelage':'#ffffff', 'Vitrail peint':'#ffffff', 'Eau claire':'#7fb8b4', 'Pierre':'#a69b88', 'Torchis':'#d8c6a0', 'Bois':'#6d4b30', 'Bois clair':'#9d7449', 'Chaume':'#a48a5c', 'Tuile':'#9c5b45', 'Terre battue':'#b0946c',
 'Herbe':'#7f8b52', 'Terre':'#7d5d3f', 'Berge':'#a08a63', 'Eau':'#5f8785', 'Jet':'#c4d4d0', 'Vitre':'#6c746f', 'Feuillage':'#657d42', 'Sapin':'#45654a', 'Automne':'#b0833f', 'Metal':'#4a4a4c',
 'Volet bleu':'#5b7d8c', 'Volet vert':'#6f8058', 'Volet rouge':'#8c5a49', 'Tissu':'#cdb893', 'Ble':'#c9ab5c', 'Lavande':'#857aa0', 'Lumiere':'#ffc865', 'Braise':'#ff7a2a', 'Creux':'#1c1a18', 'Vitrail clair':'#c6c8a6', 'Vitrail rouge':'#8f4a3c', 'Vitrail bleu':'#6f8794', 'Vitrail or':'#c7a45c', 'Vitrail vert':'#7c8759', 'Vitrail violet':'#85756c', 'Roche':'#7b746b', 'Os':'#d9ceb2', 'Rouille':'#80502f', 'Toile':'#d9dcdf', 'Mousse luisante':'#7ff0c0', 'Cristal':'#9fd4f5', 'Rune':'#6fe3f5', 'Eau sombre':'#1f3f3a', 'Givre':'#dff2fb'}
LUIT = {'Vitrail peint':.12, 'Vitrail clair':.32, 'Vitrail rouge':.3, 'Vitrail bleu':.3, 'Vitrail or':.35, 'Vitrail vert':.28, 'Vitrail violet':.28, 'Mousse luisante':1.6, 'Cristal':.7, 'Rune':3, 'Givre':.25}
def matiere(n):
    if n in peinture.SURF: return peinture.matiere(n)
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
    c = (*lin(COULEURS[n]), 1); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
    ent = [i for i in x.inputs if i.type == 'RGBA']; ent[0].default_value = c; t.links.new(a.outputs['Color'], ent[1]); t.links.new(next(o for o in x.outputs if o.type == 'RGBA'), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = {'Eau':.12, 'Jet':.2, 'Vitre':.25, 'Metal':.5}.get(n, .92); m.diffuse_color = c
    if n in LUIT: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = LUIT[n]
    if n in ('Lumiere', 'Braise'): b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = 3
    m.use_backface_culling = n not in ('Ble', 'Tissu')
    if n == 'Vitre': b.inputs['Alpha'].default_value = .5
    return m

ICO = {}
def ico(n):
    if n not in ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); bm.verts.ensure_lookup_table(); ICO[n] = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return ICO[n]

FAIT_MAIN = {'Bois', 'Bois clair', 'Volet bleu', 'Volet rouge', 'Volet vert'}
def arrondir(me, angle=56):
    """les bords arrondis sans une facette de plus : au bord d'un bloc, la lumière tourne doucement d'une face à l'autre, et les grandes faces restent bien plates (chaque face compte selon sa surface)"""
    nf, nl = len(me.polygons), len(me.loops); lis = np.zeros(nf, bool); me.polygons.foreach_get('use_smooth', lis)
    if not lis.any(): return
    N = np.zeros(nf*3, np.float32); me.polygons.foreach_get('normal', N); N = N.reshape(-1, 3); A = np.zeros(nf, np.float32); me.polygons.foreach_get('area', A); L = np.zeros(nl, np.int32); me.loops.foreach_get('vertex_index', L); T = np.zeros(nf, np.int32); me.polygons.foreach_get('loop_total', T)
    F = np.repeat(np.arange(nf), T); o = np.argsort(L, kind='stable'); g = L[o]; deb = np.r_[0, np.flatnonzero(np.diff(g))+1]; nb = np.diff(np.r_[deb, nl]); R = N[F].copy(); co = math.cos(math.radians(angle))
    for k in np.unique(nb):
        if k < 2: continue
        q = o[deb[nb == k][:, None]+np.arange(k)]; f = F[q]; n = N[f]; ok = (np.einsum('aic,ajc->aij', n, n) > co) & lis[f][:, None, :]; R[q] = np.where(lis[f][..., None], np.einsum('aij,aj,ajc->aic', ok, A[f], n), n)
    R /= np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-9); me.polygons.foreach_set('use_smooth', np.ones(nf, bool)); me.normals_split_custom_set(R.tolist())
class Forme:
    terre = False        # vrai dans les maisons ramenées au rustique : chaque couleur passe par rustique.couleur
    main = True          # taillé à la main (irrégulier) ; seulement avec peint
    peint = False        # True : les pièces composées à la main, avec les veines du bois dans le bon sens
    net = False          # True : des pièces nettes (métal, objets minuscules)
    sale = None          # les salissures (salir.py)
    sty = None           # la recette d'une façade (facades.py)
    def recolore(s, mat, h):
        import facades as FA
        S = s.sty; return {'Bois':FA.BOIS[S['bois']], 'Bois clair':FA.BOIS['clair' if S['bois'] in ('miel', 'gris') else 'chene' if S['bois'] in ('noir', 'fume') else 'miel'], 'Pierre':FA.PIERRES[S['pierre']][0], 'Torchis':FA.ENDUIT[S['enduit']]}.get(mat, h)
    def __init__(s, nom, graine=None):
        s.nom = nom; s.v = []; s.f = []; s.r = random.Random(graine or nom); s.T = Matrix.Identity(4); s.mats = []; s.objs = []; s.dedansobj = False
    @contextmanager
    def dans(s, M):
        a = s.T; s.T = a @ M; yield s; s.T = a
    @contextmanager
    def obj(s, nom):
        if s.dedansobj and s.dedansobj[0] != '#': yield; return
        av = s.dedansobj; s.dedansobj = nom; a, b = len(s.v), len(s.f); yield; s.dedansobj = av
        if len(s.f) > b: s.objs.append((nom, a, len(s.v), b, len(s.f)))
    def ton(s, a=.88, b=1.08): return s.r.uniform(a, b)
    def j(s, e): return s.r.uniform(-e, e)
    def uv_bloc(s, loc, fs, dim):
        """les veines vont dans le sens de la longueur, et chaque morceau a son propre dessin"""
        L = max(range(3), key=lambda i: dim[i]); u0, v0 = s.r2.random(), s.r2.random(); o = []
        for f in fs:
            p = [loc[i] for i in f]; mi = [min(q[k] for q in p) for k in range(3)]; ma = [max(q[k] for q in p) for k in range(3)]; n = min(range(3), key=lambda k: (ma[k]-mi[k], -dim[k])); ax = [k for k in range(3) if k != n]
            if L in ax: v = L; u = ax[0] if ax[1] == L else ax[1]
            else: u, v = ax
            o.append([(q[u]+u0+n*.31, q[v]+v0) for q in p])
        return o
    r2 = random.Random(11)
    def taille(s, M, l, e, L, mat, b, ton, haut=(1, 1), main=1.0):
        """un morceau de bois, de pierre ou de fer taillé à la main : l'axe est z, la section l x e ondule et les bouts sont arrondis"""
        o = Vector((s.r2.random()*90, s.r2.random()*90, s.r2.random()*90)); k = {'Bois peint':1, 'Pierre peinte':1.5, 'Metal peint':.35}.get(mat, .4)*main; leger = s.sty is not None or s.nom.startswith('Dehors'); n = max(1, min(6, round(L/.42))) if leger else max(2, min(11, round(L/(.09 if mat == 'Pierre peinte' else .16))+1)); b = max(.0015, min(b, .46*min(l, e)))
        al, ae = min(.026, .06*l)*k, min(.026, .06*e)*k; fl = min(.03, .012*L, .1*l)*k; fe = min(.03, .012*L, .1*e)*k; mince = .35; al, fl = (al*mince, fl*mince) if l < .4*e else (al, fl); ae, fe = (ae*mince, fe*mince) if e < .4*l else (ae, fe); pa, pe = s.r2.choice((-1, 1)), s.r2.choice((-1, 1)); nz = lambda z, q: noise.noise(o+Vector((q*7.3, q*3.1, z*3.2)))*1.6
        bb = min(b, L*.2); Z = [(-L/2, 1), (-L/2+bb, 0)]+[(-L/2+bb+(L-2*bb)*i/n, 0) for i in range(1, n)]+[(L/2-bb, 0), (L/2, 1)]; vs, lo = [], []; c = b*.42; m = 8 if leger else 12
        for z, bout in Z:
            t = (z+L/2)/L; hx, hy = l/2*(1+(haut[0]-1)*t), e/2*(1+(haut[1]-1)*t); hx = max(b, hx+al*nz(z, 1)); hy = max(b, hy+ae*nz(z, 2)); cx, cy = fl*(math.sin(math.pi*t)*pa+.6*nz(z*.7, 3)), fe*(math.sin(math.pi*t)*pe*.7+.6*nz(z*.7, 4)); q = b*.75 if bout else 0
            P = [(-hx+b, -hy), (hx-b, -hy), (hx-c, -hy+c), (hx, -hy+b), (hx, hy-b), (hx-c, hy-c), (hx-b, hy), (-hx+b, hy), (-hx+c, hy-c), (-hx, hy-b), (-hx, -hy+b), (-hx+c, -hy+c)]
            if leger: P = [q_ for i_, q_ in enumerate(P) if i_ % 3 != 2]
            for j, (x, y) in enumerate(P): x, y = (x-math.copysign(min(q, abs(x)), x), y-math.copysign(min(q, abs(y)), y)) if q else (x, y); g = nz(z*1.7+j*.9, 5)*min(al, ae)*.35; v = Vector((x+cx+g, y+cy+g, z)); lo.append(v); vs.append(M @ v)
        N = len(Z); f = [[i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j] for i in range(N-1) for j in range(m)]+[list(range(m))[::-1], [(N-1)*m+j for j in range(m)]]; s.ajoute(vs, f, mat, ton, True, s.uv_bloc(lo, f, (l, e, L)))
    def ajoute(s, vs, fs, mat, ton=None, lisse=False, uv=None):
        mat, ton = s.trad(mat, ton)
        if s.peint and uv is None:
            uv = []
            for f in fs:
                p = [vs[i] for i in f]; a, b, c = Vector(p[0]), Vector(p[len(p)//3]), Vector(p[2*len(p)//3]); n = (b-a).cross(c-a); k = max(range(3), key=lambda i: abs(n[i])); uv.append([((q[1], q[2]), (q[0], q[2]), (q[0], q[1]))[k] for q in p])
        if s.terre and ton is not None and mat in RU.FAM: ton = [[RU.couleur(mat, c) for c in q] if isinstance(q, list) else RU.couleur(mat, q) if isinstance(q, tuple) else q for q in ton] if isinstance(ton, list) else RU.couleur(mat, ton) if isinstance(ton, tuple) else ton
        if mat not in s.mats: s.mats.append(mat)
        k = len(s.v); m = s.mats.index(mat); s.v += [s.T @ Vector(p) for p in vs]; t = s.ton() if ton is None else ton
        for i, f in enumerate(fs): s.f.append(([k+a for a in f], m, t[i] if isinstance(t, list) else t, lisse, uv[i] if uv else None))
    # les anciennes matières plates deviennent des matières peintes quand la pièce est « peinte »
    TRAD = {'Bois':('Bois peint', '#6b3f26'), 'Bois clair':('Bois peint', '#95603a'), 'Pierre':('Pierre peinte', '#ab9c84'), 'Torchis':('Enduit', '#e6d4ae'), 'Metal':('Metal peint', '#8b8783'), 'Tissu':('Tissu peint', '#dccaa6'), 'Terre battue':('Pierre peinte', '#a58a66'), 'Tuile':('Pierre peinte', '#a9573a'), 'Feuillage':('Mat', '#6f9440'), 'Ble':('Osier', '#c99a4e'), 'Lavande':('Mat', '#8a6fc0'), 'Terre':('Mat', '#6b4b34'),
     'Volet bleu':('Tissu peint', '#46657a'), 'Volet vert':('Tissu peint', '#5f7450'), 'Volet rouge':('Tissu peint', '#94402f'), 'Automne':('Tissu peint', '#c07f30'), 'Chaume':('Osier', '#b08a4c')}
    def trad(s, mat, ton):
        if not s.peint or mat not in s.TRAD: return mat, ton
        m, h = s.TRAD[mat]; h = s.recolore(mat, h) if s.sty else h; c = lin(h); f = lambda t: tuple(min(1, a*b) for a, b in zip(c, t if isinstance(t, tuple) else (t,)*3)); ton = s.ton() if ton is None else ton; return m, [f(t) for t in ton] if isinstance(ton, list) else f(ton)
    def bloc(s, c, t, mat, b=.035, rot=None, haut=(1, 1), ton=None, dos=True, main=1.0):
        mat, ton = s.trad(mat, ton)
        if s.peint and s.main and b > .0012 and dos and mat in ('Bois peint', 'Pierre peinte', 'Metal peint') and min(t) > .006 and max(t) > .045:
            k = max(range(3), key=lambda i: t[i]); M = Matrix.Translation(c) @ (Euler(rot).to_matrix().to_4x4() if rot else Matrix.Identity(4)); i, j = [q for q in range(3) if q != k]; sg = 1 if (i, j, k) in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1
            A = Matrix.Identity(4); A.col[0] = [float(q == i) for q in range(3)]+[0]; A.col[1] = [float(q == j)*sg for q in range(3)]+[0]; A.col[2] = [float(q == k) for q in range(3)]+[0]
            if k == 2 or haut == (1, 1): return s.taille(M @ A, t[i], t[j], t[k], mat, max(b, .16*min(t)), ton, (haut[i], haut[j]) if k == 2 else (1, 1), main)
        hx, hy, hz = t[0]/2, t[1]/2, t[2]/2; m_ = min(hx, hy, hz); main = mat in FAIT_MAIN and not s.net
        if main and m_ > .021 and b > .0015: b = max(b, min(.03, m_*.42))
        b = min(b, hx*.8, hy*.8, hz*.8); M = Matrix.Translation(c); us = min(.011, m_*.13) if main and b > .0015 else 0
        if rot: M = M @ Euler(rot).to_matrix().to_4x4()
        if b <= .009: Q = [Vector((x*hx*(haut[0] if z > 0 else 1)+s.us(us), y*hy*(haut[1] if z > 0 else 1)+s.us(us), z*hz)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; fq = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]; s.ajoute([M @ q for q in Q], fq, mat, ton, uv=s.uv_bloc(Q, fq, t) if s.peint else None); return
        vs, I, lo = [], {}, []
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    q = haut if z > 0 else (1, 1)
                    for a, p in enumerate(((hx, hy-b, hz-b), (hx-b, hy, hz-b), (hx-b, hy-b, hz))): I[x, y, z, a] = len(vs); lo.append(Vector((x*p[0]*q[0]-s.us1(us)*x, y*p[1]*q[1]-s.us1(us)*y*dos, z*p[2]-s.us1(us)*z))); vs.append(M @ lo[-1])
        S = (-1, 1); f = []
        for e in S:
            f += [[I[e,-1,-1,0], I[e,1,-1,0], I[e,1,1,0], I[e,-1,1,0]], [I[-1,e,-1,1], I[1,e,-1,1], I[1,e,1,1], I[-1,e,1,1]], [I[-1,-1,e,2], I[1,-1,e,2], I[1,1,e,2], I[-1,1,e,2]]]
            for g in S: f += [[I[e,g,-1,0], I[e,g,1,0], I[e,g,1,1], I[e,g,-1,1]], [I[e,-1,g,0], I[e,1,g,0], I[e,1,g,2], I[e,-1,g,2]], [I[-1,e,g,1], I[1,e,g,1], I[1,e,g,2], I[-1,e,g,2]]]
            for g in S:
                for h in S: f.append([I[e,g,h,0], I[e,g,h,1], I[e,g,h,2]])
        if not dos: cach = {i for (x, y, z, a), i in I.items() if y > 0}; f = [q for q in f if not all(i in cach for i in q)]
        s.ajoute(vs, f, mat, ton, True, s.uv_bloc(lo, f, t) if s.peint else None)
    def us(s, u): return s.r.uniform(-u, u) if u else 0
    def us1(s, u): return s.r.uniform(0, u) if u else 0
    def poutre(s, p, q, l=.24, e=.2, mat='Bois', b=.03, ton=None, haut=(1, 1), dos=True):
        mat, ton = s.trad(mat, ton)
        p, q = Vector(p), Vector(q); d = q-p; z = d.normalized(); u = Vector((0, 1, 0)) if abs(z.y) < .9 else Vector((1, 0, 0)); x = u.cross(z).normalized(); y = z.cross(x)
        M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = (p+q)/2
        if s.peint and s.main and dos and mat in ('Bois peint', 'Pierre peinte', 'Metal peint'): return s.taille(M, l, e, d.length, mat, max(b, .16*min(l, e)), ton, haut, 1.6 if min(l, e) > .1 and d.length > 1.4 else 1)
        if mat in FAIT_MAIN and not s.net and haut == (1, 1) and d.length > 1.1 and min(l, e) > .085:       # une vraie poutre taillée à la main : jamais droite, jamais régulière
            n = 3 if d.length < 2.6 else 4 if d.length < 4.6 else 5; L = d.length; lo = []; am = min(.036, L*.011)*s.r.choice((-1, 1)); k2 = s.r.uniform(-.4, .4); lat = 0 if not dos else 0 if abs(z.z) > .7 else (0 if abs(x.z) <= abs(y.z) else 1); vs = []; b = min(max(b, .2*min(l, e)), .3*min(l, e)); pr = [(-l/2+b, -e/2), (l/2-b, -e/2), (l/2, -e/2+b), (l/2, e/2-b), (l/2-b, e/2), (-l/2+b, e/2), (-l/2, e/2-b), (-l/2, -e/2+b)]
            for i in range(n):
                t = i/(n-1); o = am*math.sin(math.pi*t)*(1+k2*math.cos(math.pi*t))+(s.us(.007) if 0 < i < n-1 else 0); g = 1-s.us1(.075) if 0 < i < n-1 else 1
                for a, c in pr: v = [a*g-s.us1(.006)*(a > 0)+s.us1(.006)*(a < 0), c*(g if lat else 1), -L/2+L*t]; v[lat] += o; lo.append(v); vs.append(M @ Vector(v))
            f = [[i*8+j, i*8+(j+1) % 8, i*8+8+(j+1) % 8, i*8+8+j] for i in range(n-1) for j in range(8) if dos or j not in (4,)]+[list(range(8))[::-1], [(n-1)*8+j for j in range(8)]]; s.ajoute(vs, f, mat, ton, True, s.uv_bloc(lo, f, (l, e, L)) if s.peint else None); return
        with s.dans(M): s.bloc((0, 0, 0), (l, e, d.length), mat, b, ton=ton, haut=haut, dos=dos)
    def tour(s, prof, n, mat, c=(0, 0, 0), lisse=None, ton=None, dx=0, ang=0, etoile=0, anneau=False, irr=None):
        """un profil (rayon, hauteur) qui tourne ; dx = il penche"""
        mat, ton = s.trad(mat, ton)
        if anneau: prof = list(prof)+[prof[0]]
        vs, f = [], []; H = prof[-1][1] or 1; R = max(r for r, _ in prof)
        if lisse is None:        # tout ce qui est rond est lisse, et les pots sont assez ronds pour qu'on ne voie pas les facettes
            lisse = n >= 7 and not etoile and not isinstance(ton, list)
            if lisse and .09 < R < .9: n = max(n, min(n+4, 14))
        irr = irr if irr is not None else {'Bois peint':.055, 'Pierre peinte':.06, 'Email':.022, 'Metal peint':.016, 'Verre':.014, 'Cire':.06, 'Osier':.05, 'Cuir':.05, 'Tissu peint':.09, 'Mat':.05}.get(mat, 0) if s.peint and s.main else 0; o_ = Vector((s.r2.random()*90, s.r2.random()*90, s.r2.random()*90)) if irr else None
        for r, z in prof:
            for i in range(n):
                a = ang+i/n*math.tau; k = 1-(etoile if i % 2 else 0)
                if irr: k *= 1+irr*(noise.noise(o_+Vector((math.cos(a)*.8, math.sin(a)*.8, z*3.5)))*1.5+noise.noise(o_+Vector((math.cos(a)*1.9, math.sin(a)*1.9, z*14+5))))
                vs.append((c[0]+math.cos(a)*r*k+dx*z/H, c[1]+math.sin(a)*r*k, c[2]+z))
        for j in range(len(prof)-1):
            for i in range(n): f.append([j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i])
        f += [] if anneau else [list(range(n))[::-1], [(len(prof)-1)*n+i for i in range(n)]]; uv = None
        if s.peint:
            ac = [0]; [ac.append(ac[-1]+math.dist(prof[j], prof[j+1])) for j in range(len(prof)-1)]; pu = math.tau*max(R, .02)/n; u0, v0 = s.r2.random(), s.r2.random(); uv = [[(u0+i*pu, v0+ac[j]), (u0+(i+1)*pu, v0+ac[j]), (u0+(i+1)*pu, v0+ac[j+1]), (u0+i*pu, v0+ac[j+1])] for j in range(len(prof)-1) for i in range(n)]
            uv += [] if anneau else [[(vs[q][0], vs[q][1]) for q in h] for h in f[-2:]]
        s.ajoute(vs, f, mat, ton, lisse, uv)
    def rond(s, p, q, r0, r1=None, n=8, mat='Bois', ton=None, lisse=None):
        p, q = Vector(p), Vector(q); d = q-p; M = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = p
        with s.dans(M): s.tour([(r0, 0), (r1 if r1 is not None else r0, d.length)], n, mat, ton=ton, lisse=lisse)
    def boule(s, c, r, mat, n=2, bruit=.0, ton=None, lisse=True):
        r = (r, r, r) if isinstance(r, (int, float)) else r; V, F = ico(n); o = Vector((s.r.random()*50, s.r.random()*50, 0))
        s.ajoute([Vector((p.x*r[0], p.y*r[1], p.z*r[2]))*(1+bruit*noise.noise(p*1.7+o)*2)+Vector(c) for p in V], F, mat, ton, lisse)
    @contextmanager
    def gauchi(s, amp=.012, f=3.0):
        a = len(s.v); m = s.main; s.main = False; yield; s.main = m; o = Vector((s.r2.random()*90, s.r2.random()*90, 0))
        for i in range(a, len(s.v)): p = s.v[i]; s.v[i] = p+Vector((noise.noise(p*f+o), noise.noise(p*f+o+Vector((30, 0, 0))), .4*noise.noise(p*f+o+Vector((0, 30, 0)))))*amp*2
    def tube(s, pts, r, mat='Metal peint', ton=None, n=8, souple=0, ferme=False, sect=None, bouts=True, plat=None):
        """une corde, une anse, une branche : un tuyau qui suit des points. souple = points ajoutés entre deux ; sect = un profil (a, b) ; plat = direction du profil b"""
        P = [Vector(p) for p in pts]; m = len(P); Rr = list(r) if isinstance(r, (list, tuple)) else [r]*m
        if souple:
            Q, q2 = [], []; g = lambda i: P[i % m] if ferme else P[max(0, min(m-1, i))] 
            for i in range(m if ferme else m-1):
                a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
                for k in range(souple+1): t = k/(souple+1); Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); q2.append(Rr[i]*(1-t)+Rr[(i+1) % m]*t)
            if not ferme: Q.append(P[-1]); q2.append(Rr[-1])
            P, Rr, m = Q, q2, len(Q)
        if s.peint and s.main and mat in ('Bois peint', 'Metal peint', 'Osier', 'Tissu peint', 'Cire', 'Cuir'): o_ = Vector((s.r2.random()*90, s.r2.random()*90, 0)); am = {'Bois peint':.14, 'Metal peint':.07}.get(mat, .1)*(.3 if sect else 1); Rr = [q*(1+am*2*noise.noise(o_+Vector((0, 0, i*.55)))) for i, q in enumerate(Rr)]
        S = sect or [(math.cos(k/n*math.tau), math.sin(k/n*math.tau)) for k in range(n)]; n = len(S); vs = []; N0 = None; ac = [0]
        for i in range(m):
            d = (P[(i+1) % m]-P[i-1] if ferme else P[min(m-1, i+1)]-P[max(0, i-1)]).normalized()
            if plat is not None: B = Vector(plat); N0 = (B-d*B.dot(d)); N0 = N0.normalized() if N0.length > 1e-4 else d.orthogonal().normalized()
            elif N0 is None: N0 = (Vector((0, 0, 1))-d*d.z); N0 = N0.normalized() if N0.length > .05 else d.orthogonal().normalized()
            else: N0 = (N0-d*N0.dot(d)).normalized()
            U = N0.cross(d); vs += [P[i]+(U*a+N0*b)*Rr[i] for a, b in S]
            if i: ac.append(ac[-1]+(P[i]-P[i-1]).length)
        ac.append(ac[-1]+(P[0]-P[-1]).length); f = [[i*n+j, i*n+(j+1) % n, ((i+1) % m)*n+(j+1) % n, ((i+1) % m)*n+j] for i in range(m if ferme else m-1) for j in range(n)]; pu = math.tau*max(Rr)/n; uv = [[(j*pu, ac[i]), ((j+1)*pu, ac[i]), ((j+1)*pu, ac[i+1]), (j*pu, ac[i+1])] for i in range(m if ferme else m-1) for j in range(n)]
        if not ferme and bouts: f += [list(range(n))[::-1], [(m-1)*n+j for j in range(n)]]; uv += [[(a*Rr[0], b*Rr[0]) for a, b in S]]*2
        s.ajoute(vs, f, mat, ton, True, uv)
    def nappe(s, g, nu, nv, mat, ton=None, lisse=True, tu=1, tv=1):
        """une étoffe, une feuille de papier : une surface g(u, v), u et v de 0 à 1 ; ton peut dépendre de (u, v)"""
        vs = [Vector(g(i/nu, j/nv)) for j in range(nv+1) for i in range(nu+1)]; f = [[j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i] for j in range(nv) for i in range(nu)]
        t = [ton((i+.5)/nu, (j+.5)/nv) for j in range(nv) for i in range(nu)] if callable(ton) else ton; uv = [[(i/nu*tu, j/nv*tv), ((i+1)/nu*tu, j/nv*tv), ((i+1)/nu*tu, (j+1)/nv*tv), (i/nu*tu, (j+1)/nv*tv)] for j in range(nv) for i in range(nu)]; s.ajoute(vs, f, mat, t, lisse, uv)
    def objet(s, coll, loc=(0, 0, 0), rz=0):
        me = bpy.data.meshes.new(s.nom); me.from_pydata([tuple(v) for v in s.v], [], [f[0] for f in s.f])
        for m in s.mats: me.materials.append(matiere(m))
        for p, f in zip(me.polygons, s.f): p.material_index = f[1]; p.use_smooth = f[3]
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        arrondir(me)
        ca = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); uv = me.uv_layers.new(name='UV')
        for p, f in zip(me.polygons, s.f):
            t = f[2]; t = (t, t, t) if isinstance(t, (int, float)) else t; pm = s.mats[f[1]]; tv = dict(zip(f[0], t)) if isinstance(t, list) else None        # une couleur par coin : des dégradés doux
            if pm in peinture.SURF:
                tu = peinture.SURF[pm][4]; w = f[4] if len(f) > 4 and f[4] else [(0, 0)]*p.loop_total; k = dict(zip(f[0], w))
                for l in p.loop_indices: t = tv[me.loops[l].vertex_index] if tv else t; ca.data[l].color = (min(1, t[0]), min(1, t[1]), min(1, t[2]), 1); q = k[me.loops[l].vertex_index]; uv.data[l].uv = (q[0]/tu[0], q[1]/tu[1])
                continue
            n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
            for l in p.loop_indices:
                ca.data[l].color = (min(1, t[0]*.85), min(1, t[1]*.85), min(1, t[2]*.85), 1); q = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = ((q.y, q.z), (q.x, q.z), (q.x, q.y))[a]
        if getattr(s, 'sale', None): import salir; salir.appliquer(s, me, ca)
        o = bpy.data.objects.new(s.nom, me); o.location = loc; o.rotation_euler.z = rz; coll.objects.link(o); return o

    # ---------- murs ----------
    def paroi(s, L, z0, z1, mat, trous=(), ep=.3, ton=1, x0=None, x1=None):
        """un mur avec une vraie épaisseur et de vrais trous ; on est placé sur la façade, le dehors est en -y"""
        a, b = (-L/2 if x0 is None else x0), (L/2 if x1 is None else x1); T = [(max(a, x-l/2), min(b, x+l/2), z, z+h) for x, z, l, h in trous if z < z1 and z+h > z0]
        xs = sorted({a, b} | {t[0] for t in T} | {t[1] for t in T})
        for p, q in zip(xs, xs[1:]):
            if q-p < .01: continue
            m = (p+q)/2; z = z0
            for u, v in sorted((t[2], t[3]) for t in T if t[0] < m < t[1])+[(z1, z1)]:
                if u-z > .01: s.bloc(((p+q)/2, ep/2, (z+u)/2), (q-p, ep, u-z), mat, .001, ton=ton)
                z = max(z, v)
    def pignon(s, L, z1, pente, mat, ep=.3, ton=1, trous=()):
        if trous:            # un pignon percé : des tranches verticales, coupées en biais sous le toit ; trous = [(x, z, largeur, hauteur)]
            T = [(x-l/2, x+l/2, z, z+h) for x, z, l, h in trous]; xs = sorted({-L/2, 0, L/2} | {t[0] for t in T} | {t[1] for t in T}); H = lambda x: z1+pente*(1-abs(x)/(L/2))
            for p, q in zip(xs, xs[1:]):
                m = (p+q)/2; z = z1
                for u, v in sorted((max(z1, t[2]), t[3]) for t in T if t[0] < m < t[1])+[(None, None)]:
                    a, b = (H(p), H(q)) if u is None else (u, u)
                    if max(a, b)-z > .01: P = [(p, z), (q, z), (q, max(z, b)), (p, max(z, a))]; P = [k for i, k in enumerate(P) if k != P[i-1]]; n = len(P); s.ajoute([(x, y, w) for y in (0, ep) for x, w in P], [list(range(n)), [2*n-1-i for i in range(n)]]+[[i, n+i, n+(i+1) % n, (i+1) % n] for i in range(n)], mat, ton)
                    z = max(z, v or z)
            return
        s.ajoute([(x, y, z) for y in (0, ep) for x, z in ((-L/2, z1), (L/2, z1), (0, z1+pente))], [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]], mat, ton)
    def murs(s, w, d, z0, z1, mat, trous, pente=0, ep=.3, ton=1, faces='avgd'):
        for c in faces:
            with s.dans(s.face(c, w, d)):
                s.paroi(w if c in 'av' else d-2*ep, z0, z1, mat, trous.get(c, ()), ep, ton)
                if c in 'gd' and pente: s.pignon(d, z1, pente, mat, ep, ton, trous.get(c+'H', ()))
    def pierres(s, w, d, z0, z1, y0=0, cotes='avgd', plein=.55, gros=.5, trous={}):
        """des pierres qui dépassent un peu : assez pour lire « mur de pierre »"""
        for c in cotes:
            L = w if c in 'av' else d; z = z0
            while z < z1-.12:
                h = min(s.r.uniform(.24, .4)*gros/.5, z1-z); x = -L/2+.05
                while x < L/2-.15:
                    l = min(s.r.uniform(.3, .72)*gros/.5, L/2-x); coin = x < -L/2+.1 or x+l > L/2-.05
                    if (coin or s.r.random() < plein) and not any(x < t[0]+t[2]/2+.16 and x+l > t[0]-t[2]/2-.16 and z < t[1]+t[3]+.12 and z+h > t[1]-.12 for t in trous.get(c, ())):
                        with s.dans(s.face(c, w, d, y0)): s.bloc((x+l/2, -.01, z+h/2), (l*.93, .2+s.j(.05), h*.9), 'Pierre', .05, (0, s.j(.03), s.j(.03)), ton=s.ton(.8, 1.15), dos=False)
                    x += l
                z += h
    def pierres_pignon(s, L, z1, pente, plein=.82, trous=()):
        z = z1-.2
        while z < z1+pente-.7:
            l = L*(1-(z-z1+.35)/pente)-.3; x = -l/2
            while x < l/2-.35:
                w = s.r.uniform(.35, .7)
                if s.r.random() < plein and x+w < l/2 and not any(t[0]-t[2]/2-.14 < x+w and x < t[0]+t[2]/2+.14 and t[1]-.4 < z < t[1]+t[3]+.12 for t in trous): s.bloc((x+w/2, -.01, z+.16), (w*.93, .2, .29), 'Pierre', .05, (0, s.j(.04), 0), ton=s.ton(.8, 1.15), dos=False)
                x += w
            z += .35
    def patine(s, L, z0, z1, trous=(), n=None):
        n = n or int(L*(z1-z0)*.55); dep = 0; mis = []
        for n_ in range(n):
            x, z, a, b = s.r.uniform(-L/2+.4, L/2-.4), s.r.uniform(z0+.25, z1-.3), s.r.uniform(.14, .42), s.r.uniform(.1, .28)
            if any(abs(x-t[0]) < t[2]/2+a+.2 and t[1]-b-.2 < z < t[1]+t[3]+b+.2 for t in trous): continue
            if z+b*1.2 > z1-.14 or z-b*1.2 < z0+.14 or any(abs(x-u) < (a+c)*1.2 and abs(z-v) < (b+d)*1.2 for u, v, c, d in mis): continue
            mis.append((x, z, a, b)); k = s.r.randint(7, 9); p = [(x+math.cos(i/k*math.tau)*a*s.r.uniform(.75, 1.15), z+math.sin(i/k*math.tau)*b*s.r.uniform(.75, 1.15)) for i in range(k)]; g = s.r.uniform(.9, 1.07); e = .008+.0013*(n_ % 22)+dep
            s.ajoute([(u, -e, v) for u, v in p]+[(x+(u-x)*1.05, .004, z+(v-z)*1.05) for u, v in p], [list(range(k))]+[[i, i+k, (i+1) % k+k, (i+1) % k] for i in range(k)], 'Torchis', (g, g*.985, g*.96))
            if s.r.random() < .16: [s.bloc((x+s.j(a*.5), -.012-.005*k_, z+s.j(b*.5)), (s.r.uniform(.14, .26), .05, s.r.uniform(.09, .15)), 'Pierre', .02, (0, s.j(.1), 0), ton=s.ton(.8, 1.1), dos=False) for k_ in range(3)]
    @staticmethod
    def face(c, w, d, y0=0):
        """on se place sur une façade : x vers la droite quand on la regarde, -y vers soi"""
        return {'a':Matrix.Translation((0, y0-d/2, 0)), 'v':Matrix.Translation((0, y0+d/2, 0)) @ Matrix.Rotation(math.pi, 4, 'Z'), 'g':Matrix.Translation((-w/2, y0, 0)) @ Matrix.Rotation(-math.pi/2, 4, 'Z'), 'd':Matrix.Translation((w/2, y0, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z')}[c]
    def colombage(s, L, z0, z1, trous=(), pignon=0, croix=True):
        e = .17; o = -.03; g = lambda x: all(abs(x-t[0]) > t[2]/2+(.3 if t[1] < 0 else .22) for t in trous)
        def traverse(z, l):
            x = -L/2+.02
            for t in sorted(t for t in trous if t[1] < z+l/2 and t[1]+t[3] > z-l/2)+[(L/2-.02, 0, 0, 0)]:
                m = 0 if not t[2] else .19 if t[1] < 0 else .11
                if t[0]-t[2]/2-m-x > .12: s.poutre((x, o, z), (t[0]-t[2]/2-m, o, z), l, e, b=s.r.uniform(.021, .034), dos=False)
                x = t[0]+t[2]/2+m
        traverse(z0+.1, .22)
        if z1-z0 > .5: traverse(z1-.1, .22)
        n = max(1, round(L/1.55)); xs = [-L/2+i*L/n for i in range(n+1)]
        for i, x in enumerate(xs):
            bord = i in (0, n); x = max(-L/2+.1, min(L/2-.1, x))
            if bord or g(x): s.poutre((x+s.j(.03), o-.01, z0-s.r.uniform(.015, .03)), (x+s.j(.03), o-.01, z1), .25 if bord else .19, e+.02, b=s.r.uniform(.02, .032), dos=False)
        if croix:
            for i in (0, n-1):
                a, b = xs[i]+.15, xs[i+1]-.15; m = (a+b)/2
                if all(t[0]+t[2]/2+.1 < a or t[0]-t[2]/2-.1 > b for t in trous) and b-a > .6: s.poutre((a if i == 0 else b, o+.01, z0+.2), (b if i == 0 else a, o+.01, z1-.2), .17, e-.03, dos=False)
        if pignon:
            k = .42; s.poutre((-L/2*(1-k)*.97, o, z1+pignon*k), (L/2*(1-k)*.97, o, z1+pignon*k), .18, e, dos=False); s.poutre((0, o-.01, z1), (0, o-.01, z1+pignon*.93), .2, e, dos=False)
            for x in (-1, 1): s.poutre((x*L*.27, o+.01, z1+.05), (x*L*.1, o+.01, z1+pignon*.42), .15, e-.03, dos=False)
    def fenetre(s, x, z, l=.85, h=1, volets='Volet bleu', lum=False, perce=True, ep=.3, place=(True, True)):
        s.bloc((x, .1 if perce else 0, z+h/2), (l+.03, .05, h+.03), 'Lumiere' if lum else 'Vitre', .001, ton=s.ton(.8, 1.1)); B = 'Bois'
        for q in (-1, 1): s.bloc((x+q*(l/2+.03), -.05, z+h/2), (.13, .18, h+.16), B); s.bloc((x, -.05, z+h/2+q*(h/2+.04)), (l+.24, .19, .13), B)
        if perce:
            for q in (-1, 1): s.bloc((x+q*(l/2+.04), ep+.02, z+h/2), (.12, .08, h+.2), B, .01); s.bloc((x, ep+.03, z+h/2+q*(h/2+.044)), (l+.3, .11 if q > 0 else .22, .1), B, .01)
        y = .1 if perce else -.03; s.bloc((x, y, z+h/2), (.07, .1, h+.05), B, .01); s.bloc((x, y, z+h*.55), (l+.05, .086, .07), B, .01); s.bloc((x, -.12, z-.09), (l+.36, .3, .1), B)
        if volets:
            for q in (-1, 1):
                if not place[q > 0]: continue
                a = s.r.choice([.03, .03, .22, .4]); w = l*.5; hv = h-.02
                with s.obj('volet'), s.dans(Matrix.Translation((x+q*(l/2+.13), -.205, z+h/2+.015)) @ Matrix.Rotation(-q*a, 4, 'Z')):
                    c_ = w*s.r.uniform(.42, .58)
                    for i, (u0, u1) in enumerate(((0, c_), (c_, w))): hv2 = hv-s.us1(.03); s.bloc((q*(u0+u1)/2, s.us(.003), s.us(.006)), (u1-u0-.014, .045, hv2), volets, .014, ton=s.ton(.8, 1.12))
                    for k in (-.3, .3): s.bloc((q*w/2, -.036, k*h), (w*.92, .026, .1), volets, .006, ton=.75)
    def porte(s, x, z=.02, l=1.15, h=2.2, mat='Bois clair', bas=0, ep=.3, ouverte=99, marches=True, sens=1):
        for q in (-1, 1): s.bloc((x+q*(l/2+.075), ep/2-.03, z+h/2+.02), (.18, ep+.16, h+.08), 'Bois')
        s.bloc((x, ep/2-.06, z+h+.12), (l+.6, ep+.2, .24), 'Bois', rot=(0, s.j(.015), 0)); s.bloc((x, ep/2-.03, z-.066), (l+.1, ep+.15, .12), 'Pierre', .03)
        if not hasattr(s, 'portes'): s.portes = []
        s.portes.append((s.T @ Matrix.Translation((x-sens*l/2, ep*.55, z)) @ Matrix.Rotation(math.radians(ouverte)*sens, 4, 'Z'), l, h, mat, sens))
        if marches:
            n = max(1, min(8, math.ceil((bas+.02)/.19)))
            for i in range(n): s.bloc((x+s.j(.02), -.33-.3*i, z-.09-.19*i-.6), (l+.5+.08*i, .46, 1.2), 'Pierre', .05, (0, 0, s.j(.02)), ton=s.ton(.85, 1.1))
    @staticmethod
    def battant(nom, l, h, mat, sens, peint=False):
        """le pivot est sur les gonds : dans Unreal, il suffit de le faire tourner"""
        F = Forme(nom); F.peint = peint; F.terre = peint; l -= .04; h -= .03; n = 4
        xs = [0]+[l*(i+F.r.uniform(-.16, .16))/n for i in range(1, n)]+[l]
        for i in range(n): hh = h-F.r.uniform(0, .022); F.bloc((sens*(xs[i]+xs[i+1])/2, F.us(.006), hh/2+.012), (xs[i+1]-xs[i]-.013, .085, hh), mat, .02, ton=F.ton(.7, 1.05))
        for y in (-1, 1):
            for k in (.2, .8): F.bloc((sens*l*.44, y*.055, h*k), (l*.84, .03, .09), 'Metal', .008)
            F.boule((sens*l*.88, y*.09, h*.47), .05, 'Metal', 1)
        F.poutre((sens*.1, -.055, h*.24), (sens*l*.88, -.055, h*.76), .11, .03, mat, .01, ton=.7); return F
    # ---------- toits ----------
    def chaume(s, x0, x1, d, zm, rise, y0=0, o=.55, ep=.42, creux=.18, nb=5, faite=True):
        vieux = (s.r.uniform(.86, 1.06), s.r.uniform(.9, 1.04), s.r.uniform(.8, 1.05))
        dy = d/2; k = rise/dy; ey, ez = dy+o, zm-o*k; L = math.hypot(ey, rise+o*k); ty, tz = -ey/L, (rise+o*k)/L; ny, nz = tz, -ty
        n = max(3, round((x1-x0)/.55)); R = []; xm, hl = (x0+x1)/2, (x1-x0)/2
        for i in range(n+1):
            x = x0+(x1-x0)*i/n; sag = -creux*(1-((x-xm)/hl)**2); ring = []
            for c in (-1, 1):
                P = lambda q, h: (x, y0+c*(ey+ty*L*q+ny*h), ez+tz*L*q+nz*h+sag*(.35+.65*q))
                l = [P(0, .02), P(-.035+s.j(.012), ep*.35), P(-.03+s.j(.015), ep*.85)]
                for b in range(nb): l += [P(b/nb-(.028+s.j(.018) if b else -.01), ep*(1.0 if b else .98)+.09+s.j(.025)), P((b+.93)/nb, ep*.98)]
                ring.append(l)
            top = (x, y0, zm+rise+ep*1.32+sag); R.append(ring[0]+[top]+ring[1][::-1]+[(x, y0, zm+rise+sag-.03)])
        m = len(R[0]); vs = [p for r in R for p in r]; f, t = [], []
        for i in range(n):
            for j in range(m): f.append([i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j]); q = s.ton(.84, 1.1); t.append((q*vieux[0], q*vieux[1]*s.r.uniform(.97, 1.01), q*vieux[2]*s.r.uniform(.9, 1.02)))
        f += [list(range(m)), [n*m+j for j in range(m)][::-1]]; t += [.72, .72]; s.ajoute(vs, f, 'Chaume', t)
        if faite:
            z = zm+rise+ep*1.32; nf = max(2, round((x1-x0)/1.1))
            for i in range(nf):
                x = x0+(x1-x0)*(i+.5)/nf; sg = -creux*(1-((x-xm)/hl)**2)
                for c in (-1, 1): s.poutre((x+s.j(.05), y0+c*.5, z-.5+sg), (x+s.j(.05), y0-c*.16, z+.24+sg), .09, .09, 'Bois', .015)
    def ecailles(s, x0, x1, d, zm, rise, mat='Tuile', y0=0, o=.45, tx=.46, ty=.5, ep=.12, creux=.1, cotes=(-1, 1)):
        """tuiles ou bardeaux, gros exprès"""
        dy = d/2; k = rise/dy; ey, ez = dy+o, zm-o*k; L = math.hypot(ey, rise+o*k); a = math.atan2(rise+o*k, ey); xm, hl = (x0+x1)/2, (x1-x0)/2
        sag = lambda x: -creux*(1-((x-xm)/hl)**2)
        for c in cotes:
            vs = []
            for x in (x0+.04, xm, x1-.04): sg = sag(x); vs += [(x, y0+c*(ey-.05), ez+.02+sg*.4), (x, y0, zm+rise+.02+sg), (x, y0, zm+rise+ep+sg), (x, y0+c*(ey-.05), ez+ep+sg*.4)]
            s.ajoute(vs, [[0, 1, 2, 3], [11, 10, 9, 8]]+[[4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j] for i in (0, 1) for j in range(4)], 'Bois', .7)
            nx, nr = max(2, round((x1-x0)/tx)), max(2, round(L/ty)); wx, wy = (x1-x0)/nx, L/nr
            for r in range(nr):
                for i in range(nx+(r % 2)):
                    x = x0+(i+.5-(.5 if r % 2 else 0))*wx; l = wx*.95
                    if r % 2 and i in (0, nx): l *= .5; x += wx*.25*(1 if i == 0 else -1)
                    q = (r+.42)*wy; M = Matrix.Translation((x, y0+c*(ey-math.cos(a)*q), ez+math.sin(a)*q+ep+.05+sag(x)*(.4+.6*q/L))) @ Matrix.Rotation(c*(-a+.09)*-1*-1, 4, 'X') @ Matrix.Rotation(s.j(.035), 4, 'Z')
                    s.plaque(M, l, wy*1.16+s.j(.03), .075, mat, s.ton(.76, 1.15))
        if len(cotes) == 2:
            n = max(2, round((x1-x0)/.55))
            for i in range(n): x = x0+(x1-x0)*(i+.5)/n; s.bloc((x, y0, zm+rise+ep+.1+sag(x)), ((x1-x0)/n*1.06, .42, .2), mat, .08, (0, s.j(.03), 0), haut=(1, .45), ton=s.ton(.75, 1.05))
    def plaque(s, M, l, w, e, mat, ton):
        s.ajoute([M @ Vector((x*l/2, y*w/2, z*e/2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], mat, ton)
    def cone(s, c, r, h, mat, n0=None, ty=.5, dx=0, r1=.02, creux=None):
        """toit rond ou à pans, couvert de tuiles"""
        if creux is None: s.tour([(r*.97, 0), (r1*.9, h*.97)], 16, 'Bois', c, ton=.7, dx=dx*.97)
        else:       # un toit creux : on voit la charpente du dedans
            for i in range(32):
                a0, a1 = i/32*math.tau, (i+1)/32*math.tau; q = lambda a_, r_, z_, d_: (c[0]+math.cos(a_)*r_+d_, c[1]+math.sin(a_)*r_, c[2]+z_)
                s.ajoute([q(a0, r*.97, 0, 0), q(a1, r*.97, 0, 0), q(a1, r1*.9, h*.97, dx*.97), q(a0, r1*.9, h*.97, dx*.97), q(a0, creux, 0, 0), q(a1, creux, 0, 0)], [[0, 1, 2, 3], [4, 5, 1, 0]], 'Bois', .7)
        L = math.hypot(r-r1, h); nr = max(2, round(L/ty)); a = math.atan2(h, r-r1)
        for k in range(nr):
            q = (k+.42)/nr; rr = r+(r1-r)*q; n = n0 or max(5, round(math.tau*(r+(r1-r)*k/nr)/.5)); w = math.tau*(r+(r1-r)*max(0, (k-.05)/nr))/n
            for i in range(n):
                t = (i+(k % 2)*.5)/n*math.tau; M = Matrix.Translation((c[0]+dx*q, c[1], c[2])) @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Translation((0, -rr-.05, h*q+.05)) @ Matrix.Rotation(a-.08, 4, 'X')
                s.plaque(M, w*1.02, L/nr*1.18, .08, mat, s.ton(.76, 1.15))
        s.boule((c[0]+dx, c[1], c[2]+h+.08), .16+r1, 'Metal', 1)
    def cheminee(s, x, y, z0, z1, l=.85, e=.75):
        s.bloc((x, y, (z0+z1)/2), (l, e, z1-z0), 'Pierre', .05, haut=(.86, .86), ton=.92); z = z0+.1
        while z < z1-.15:
            h = s.r.uniform(.2, .32)
            for q in (-1, 1):
                if s.r.random() < .7: s.bloc((x+q*l*.24, y-e*.47*(1-.13*(z-z0)/(z1-z0)), z+h/2), (l*.42, .12, h*.88), 'Pierre', .035, ton=s.ton(.78, 1.15))
                if s.r.random() < .7: s.bloc((x+q*l*.47*(1-.13*(z-z0)/(z1-z0)), y+s.j(.1), z+h/2), (.12, e*.5, h*.88), 'Pierre', .035, ton=s.ton(.78, 1.15))
            z += h
        s.bloc((x, y, z1+.06), (l*1.08, e*1.08, .16), 'Pierre', .04, ton=.85); s.bloc((x, y, z1+.2), (l*.5, e*.5, .16), 'Terre', .02, ton=.5)
def _marque(nom):
    g = getattr(Forme, nom)
    def h(s, *a, **k):
        if s.dedansobj: return g(s, *a, **k)
        with s.obj('#'+nom): return g(s, *a, **k)
    setattr(Forme, nom, h)
for _n in ('patine', 'paroi', 'pignon', 'pierres', 'pierres_pignon', 'colombage', 'fenetre', 'porte', 'chaume', 'ecailles', 'cone', 'cheminee'): _marque(_n)
