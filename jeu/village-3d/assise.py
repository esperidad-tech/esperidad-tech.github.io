"""Rien ne flotte (Romain, 24 décembre : « les cailloux qui bordent le piquet, ils sont en dehors du sol »).
build.py relève le vrai sol autour de chaque maison (sortie/sols.json) ; ici, tout ce qui est posé dehors contre une maison descend ou monte jusqu'à ce sol."""
import json, os, math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
_S = {}
def combler(z, nx, ny):
    """sous les maisons, le terrain est percé : on prend le sol le plus proche"""
    from scipy.ndimage import distance_transform_edt
    a = np.array(z, float).reshape(ny, nx); t = np.isnan(a)
    if t.any() and not t.all(): i = distance_transform_edt(t, return_distances=False, return_indices=True); a = a[tuple(i)]
    return [round(float(q), 3) for q in a.ravel()]
def relever(P, h, monde, pas=.35, marge=4.5):
    o = {}
    for b in P['lieux']:
        nx, ny = int((b['w']+2*marge)/pas)+2, int((b['d']+2*marge)/pas)+2; x0, y0 = -b['w']/2-marge, -b['d']/2-marge
        o[b['id']] = dict(x0=round(x0, 3), y0=round(y0, 3), pas=pas, nx=nx, ny=ny, z=combler([h(*monde(b, x0+i*pas, y0+j*pas))-b['h'] for j in range(ny) for i in range(nx)], nx, ny))
    json.dump(o, open('sortie/sols.json', 'w')); _S.clear()
def sol(b, x, y):
    """la hauteur du vrai sol, dans le repère de la maison"""
    if not _S and os.path.exists('sortie/sols.json'): _S.update(json.load(open('sortie/sols.json')))
    g = _S.get(b['id'])
    if not g: return -b.get('bas', .3)
    u, v = (x-g['x0'])/g['pas'], (y-g['y0'])/g['pas']; u = max(0, min(g['nx']-1.001, u)); v = max(0, min(g['ny']-1.001, v)); i, j = int(u), int(v); u -= i; v -= j; z = lambda a, c: g['z'][c*g['nx']+a]
    return (z(i, j)*(1-u)+z(i+1, j)*u)*(1-v)+(z(i, j+1)*(1-u)+z(i+1, j+1)*u)*v
def asseoir(F, b, dire=False):
    if b['id'] in ('moulin', 'halle', 'scierie', 'bois', 'citerne', 'pisteur') or not F.v: return 0
    V = np.array([tuple(v) for v in F.v], float); n = len(V); a = np.concatenate([np.array(f[0][:-1]) for f in F.f]); c = np.concatenate([np.array(f[0][1:]) for f in F.f]); k, lab = connected_components(coo_matrix((np.ones(len(a), bool), (a, c)), (n, n)), directed=False)
    mi, ma = np.full((k, 3), 1e9), np.full((k, 3), -1e9); np.minimum.at(mi, lab, V); np.maximum.at(ma, lab, V); ce = (mi+ma)/2; w, d = b['w']/2, b['d']/2
    ax, ay = np.maximum(np.abs(mi[:, 0]), np.abs(ma[:, 0])), 0
    hors = (mi[:, 0] > w-.02) | (ma[:, 0] < -w+.02) | (mi[:, 1] > d-.02) | (ma[:, 1] < -d+.02); idx = [i for i in np.where(hors)[0] if mi[i, 2] < 1.6]
    # les morceaux qui se touchent font une seule chose
    pa = {i:i for i in idx}
    def r(i):
        while pa[i] != i: pa[i] = pa[pa[i]]; i = pa[i]
        return i
    idx.sort(key=lambda i: mi[i, 0]); act = []
    for i in idx:
        act = [j for j in act if ma[j, 0] > mi[i, 0]-.015]
        for j in act:
            if mi[i, 1] < ma[j, 1]+.015 and mi[j, 1] < ma[i, 1]+.015 and mi[i, 2] < ma[j, 2]+.02 and mi[j, 2] < ma[i, 2]+.02: pa[r(i)] = r(j)
        act.append(i)
    gr = {}; [gr.setdefault(r(i), []).append(i) for i in idx]; m = 0; dz = np.zeros(k)
    for g in gr.values():
        lo, hi = mi[g].min(0), ma[g].max(0); saillie = max(lo[0]-w, -w-hi[0], lo[1]-d, -d-hi[1]); ampl = max(abs((lo[0]+hi[0])/2)-w, abs((lo[1]+hi[1])/2)-d)
        if ampl < .13 or hi[2]-lo[2] < .03 or hi[2] > 2.6 or max(hi[0]-lo[0], hi[1]-lo[1]) > 3.4: continue
        bas = [i for i in g if mi[i, 2] < lo[2]+.06]; e = min(mi[i, 2]-max(sol(b, x, y) for x, y in ((ce[i, 0], ce[i, 1]),)) for i in bas); e2 = max(mi[i, 2]-sol(b, ce[i, 0], ce[i, 1]) for i in bas); H = hi[2]-lo[2]
        if e2 > .5 or (e2 < .03 and e > -max(.12, .22*H)): continue
        if e > 0 or e2 > .03: q = -e2-.015
        else: q = -e-.05
        if abs(q) > .9: continue
        dz[g] = q; m += 1
        if dire: print('   ', np.round((lo+hi)/2, 1).tolist(), np.round(hi-lo, 2).tolist(), 'bouge de', round(q, 2))
    if m:
        for i in np.where(dz[lab] != 0)[0]: F.v[i].z += dz[lab[i]]
    return m
