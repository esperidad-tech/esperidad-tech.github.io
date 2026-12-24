"""LES SALISSURES (Romain, 24 décembre, 17 h 14 : « je veux un petit peu enlever cet aspect neuf »).
Tout se joue dans la couleur des points, donc c'est pareil dans Unreal :
- le bas des murs, sali par la pluie qui rebondit ; des coulures sous les fenêtres et sous les poutres ; les pierres sous le toit, humides et verdies ;
- le bois : foncé partout, brun presque vert au pied, plus sec et plus clair en montant ;
- les volets : l'eau s'arrête en bas, le bas est plus sale que le haut.
maison(F, b) ou objet(F) avant F.objet(...) ; c'est Forme.objet qui appelle appliquer()."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
_G = np.random.default_rng(5).random((48, 48, 48)).astype(np.float32)
def bruit(P, s=1.0, g=0, o=2):
    """un bruit doux entre 0 et 1"""
    P = np.asarray(P, np.float64); r = np.zeros(len(P)); a = 1; t = 0
    for k in range(o):
        q = P*s*2**k+np.array([7.3, 3.1, 11.7])*(g+1)+k*5.2; i = np.floor(q).astype(int); f = q-i; f = f*f*(3-2*f); j = i % 48; j1 = (j+1) % 48; c = lambda x, y, z: _G[x, y, z]; X0, Y0, Z0 = j.T; X1, Y1, Z1 = j1.T; fx, fy, fz = f.T
        v = (((c(X0, Y0, Z0)*(1-fx)+c(X1, Y0, Z0)*fx)*(1-fy)+(c(X0, Y1, Z0)*(1-fx)+c(X1, Y1, Z0)*fx)*fy)*(1-fz)+((c(X0, Y0, Z1)*(1-fx)+c(X1, Y0, Z1)*fx)*(1-fy)+(c(X0, Y1, Z1)*(1-fx)+c(X1, Y1, Z1)*fx)*fy)*fz); r += a*v; t += a; a *= .5
    return r/t
def doux(x, a, b): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
BOIS = {'Bois peint', 'Bois', 'Bois clair', 'Volet bleu', 'Volet vert', 'Volet rouge', 'Osier'}; PIERRE = {'Pierre peinte', 'Pierre'}; ENDUIT = {'Enduit', 'Torchis'}; TOIT = {'Paille', 'Chaume', 'Tuile'}
def maison(F, b):
    G = getattr(F, 'G', None); d = dict(mode='maison', b=b); F.sale = d
    try: d['bvh'] = BVHTree.FromPolygons(F.v, [tuple(f[0]) for f in F.f])
    except Exception: d['bvh'] = None
    d['bvg'] = BVHTree.FromPolygons(G.v, [tuple(f[0]) for f in G.f]) if G is not None and G.v else None
    if G is not None: G.sale = dict(mode='toit', b=b)
    if getattr(F, 'I', None) is not None: F.I.sale = dict(mode='dedans', b=b)
def objet(F): F.sale = dict(mode='objet'); return F
def dedans(F, b, dz=0, gros=False): F.sale = dict(mode='dedans', b=b, dz=dz, gros=gros); return F
def sol_vec(b, x, y):
    import assise
    assise.sol(b, 0, 0); g = assise._S.get(b['id'])
    if not g: return np.full(len(x), -b.get('bas', .3))
    z = np.array(g['z']).reshape(g['ny'], g['nx']); u = np.clip((x-g['x0'])/g['pas'], 0, g['nx']-1.001); v = np.clip((y-g['y0'])/g['pas'], 0, g['ny']-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j
    return (z[j, i]*(1-u)+z[j, i+1]*u)*(1-v)+(z[j+1, i]*(1-u)+z[j+1, i+1]*u)*v
SEC, HUM, VERT, SUIE = np.array([.33, .28, .20]), np.array([.32, .29, .22]), np.array([.36, .44, .22]), np.array([.30, .27, .24])
def appliquer(s, me, ca):
    S = s.sale; m = S['mode']; n = len(me.vertices); nl = len(me.loops); V = np.empty(n*3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); N = np.empty(n*3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    lv = np.empty(nl, int); me.loops.foreach_get('vertex_index', lv); nf = len(me.polygons); mi = np.empty(nf, int); me.polygons.foreach_get('material_index', mi); lt = np.empty(nf, int); me.polygons.foreach_get('loop_total', lt); ml = np.repeat(mi, lt); noms = s.mats; est = lambda E: np.isin(ml, [i for i, q in enumerate(noms) if q in E]); vm = np.zeros(n, int); vm[lv] = ml; vest = lambda E: np.isin(vm, [i for i, q in enumerate(noms) if q in E])
    K = np.ones((n, 3)); x, y, z = V.T; graine = (sum(map(ord, s.nom)) % 97); P = V+np.array([graine*.37, graine*.61, 0]); mix = lambda K, c, f: K*(1+(c-1)*np.clip(f, 0, 1)[:, None])
    n1, n2, n3 = bruit(P, 1.3, 1), bruit(P, 4.5, 2), bruit(P*np.array([9, 9, .55]), 1, 3)          # taches larges, taches fines, coulures (fines en travers, longues en hauteur)
    if m in ('maison', 'objet'):
        h = z-(sol_vec(S['b'], x, y) if m == 'maison' else 0); pierre, end, bois = vest(PIERRE), vest(ENDUIT), vest(BOIS)
        # la pluie qui rebondit
        hb = .34+.62*n1; sb = np.clip(1-np.maximum(h, 0)/hb, 0, 1)**.85*(1-.72*np.clip(N[:, 2], 0, 1)); K[pierre] = mix(K, HUM, sb*(.74+.6*n2))[pierre]; K[end] = mix(mix(K, SEC, sb*(.72+.7*n2)), SEC, doux(n1, .5, .78)*.32+doux(n3, .55, .8)*.16)[end]; mo = np.clip(1-np.maximum(h, 0)/.42, 0, 1)*(1-.5*np.clip(N[:, 2], 0, 1))*doux(n1*.6+n2*.4, .42, .62); K[pierre | end] = mix(K, VERT, mo*.6)[pierre | end]
        if S.get('humide'):          # la fontaine, le puits : des coulures vertes et des bords usés par l'eau
            cote = 1-.75*np.clip(N[:, 2], 0, 1); e_ = np.clip(doux(n3, .42, .68)*.75+doux(n1, .45, .75)*.55, 0, 1)*cote; K[pierre] = mix(mix(K, HUM, np.clip(.3*n2+.45*doux(n1, .4, .7), 0, 1)*.6), VERT, e_*.8)[pierre]
        # le bois : foncé, verdi au pied, sec en haut
        t = np.clip(h/2.3, 0, 1); k = .36+.2*t**.7+.1*(n3-.5)+.07*(n2-.5); pied = np.clip(1-np.maximum(h, 0)/(.3+.35*n1), 0, 1); B_ = np.stack([k*(1-.22*pied), k*(1-.06*pied), k*(1-.3*pied)], 1); clair = vest({'Bois clair'}); B_[clair] *= 1.12; K[bois] = B_[bois]
        if m == 'maison':
            b = S['b']; w, d = b['w']/2, b['d']/2; q = np.flatnonzero((pierre | end | bois) & (h > -.3)); ax, ay = np.abs(x)-w, np.abs(y)-d; vx = ax > ay; O = np.zeros((n, 3)); O[vx, 0] = np.sign(x[vx]); O[~vx, 1] = np.sign(y[~vx]); hn = N.copy(); hn[:, 2] = 0; rond = b['id'] in ('alchimiste', 'sage', 'citerne'); O = hn/np.maximum(1e-6, np.linalg.norm(hn, axis=1, keepdims=True)) if rond else O
            df, dg = np.full(n, 9.), np.full(n, 9.); up = Vector((0, 0, 1)); D = V+O*.075+np.array([0, 0, .03])
            for A, e, L in ((S.get('bvh'), df, 1.6), (S.get('bvg'), dg, 1.2)):
                if A is None: continue
                for i in q:
                    r = A.ray_cast(Vector(D[i]), up, L)
                    if r[0] is not None: e[i] = r[3]
            coul = .22+1.25*doux(n3, .4, .6); su = np.clip(1-df/1.5, 0, 1)**1.05*coul; colle = np.clip(1-df/.13, 0, 1)
            K[end] = mix(mix(K, SEC, su*.95), HUM, colle*.6)[end]; K[pierre] = mix(K, HUM, np.clip(1-df/.75, 0, 1)*(.5+.8*n2))[pierre]; K[bois] = mix(K, SEC, np.clip(1-df/.4, 0, 1)*.4)[bois]
            sr = np.clip(1-dg/1.0, 0, 1)*(.5+.8*n1); K[pierre] = mix(mix(K, HUM, sr), VERT, sr*doux(n2, .5, .7)*.6)[pierre]; K[end] = mix(K, SEC, sr*.6)[end]; K[bois] = mix(K, SEC, sr*.3)[bois]
            for nom, v0, v1, *_ in s.objs:          # les volets : l'eau descend et s'arrête en bas
                if nom.startswith('volet'):
                    zz = z[v0:v1]; lo, hi = zz.min(), zz.max(); u_ = np.clip((zz-lo)/max(.2, hi-lo), 0, 1); f = (1-u_)**1.35*(.75+.9*n3[v0:v1]); c = bois[v0:v1]; Kv = np.tile((.5+.13*(n2[v0:v1]-.5))[:, None], (1, 3)); Kv = mix(mix(Kv, np.array([.27, .24, .165]), f), VERT, np.clip(1-u_*4, 0, 1)*n1[v0:v1]*.8); K[v0:v1][c] = Kv[c]
            haut = (z > b.get('top', 9)+.55*b.get('rise', 1)) & (pierre | vest({'Tuile'}))          # les cheminées : la suie
            if haut.any(): zm = z[haut].max(); K = np.where((haut & (z > zm-.8))[:, None], mix(K, SUIE, (z-(zm-.8))/.8*.85), K)
    elif m == 'toit':
        b = S['b']; lo = np.percentile(z, 1); e = np.clip(1-(z-lo)/.55, 0, 1); K = mix(K, SEC, e*(.35+.5*n1)); pa = vest({'Paille', 'Chaume'}); K[pa] = mix(K, HUM, (doux(n3, .45, .75)*.35+doux(n1, .55, .75)*.35))[pa]; tu = vest({'Tuile'} | PIERRE); K[tu] = mix(K, HUM, doux(n1, .5, .75)*.5+n2*.18)[tu]; bo = vest(BOIS); k = .5+.16*(n2-.5)+.2*(n1-.5); K[bo] = (K*k[:, None])[bo]
    else:          # dedans : le bois foncé aussi, le bas des murs passé par les balais
        b = S.get('b') or {}; zz = z+S.get('dz', 0); fl = [0]+([b['H']] if b.get('etage') and 'H' in b else [4.76, 10.3] if b.get('id') == 'eglise' else []); h = np.min([np.where(zz-f > -.06, zz-f, 9) for f in fl], 0); bo = vest(BOIS); K[bo] *= (.64+.14*(n2-.5))[bo][:, None]
        if S.get('gros', True): c = vest(PIERRE | ENDUIT | {'Mat'}); f = np.clip(1-h/(.2+.35*n1), 0, 1)*(.35+.6*n2); K[c] = mix(K, SEC, f)[c]
    A = np.empty(nl*4, np.float32); ca.data.foreach_get('color', A); A = A.reshape(-1, 4); A[:, :3] = np.clip(A[:, :3]*K[lv], 0, 1); ca.data.foreach_set('color', A.ravel())
