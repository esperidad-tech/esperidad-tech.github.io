# Découpe d'un golem à partir de SON image validée, par des « coupes » (traits) et des « graines » (un point dans chaque morceau).
# Chaque morceau = la partie de l'image reliée à sa graine sans traverser de coupe. Ce qui reste (petits bouts) va au morceau le plus
# proche. Le parent garde une copie de la boule d'articulation de l'enfant (pas de trou quand l'enfant tourne) ; le corps est bouché
# (couleurs voisines) sous les morceaux qui le recouvrent.
# usage : rig2.py S nom [vue]   (vue : seulement l'image des étiquettes, pour régler les coupes)
import sys, cv2, numpy as np, json, os
from scipy import ndimage as ndi
S, nom = sys.argv[1], sys.argv[2]; vue = len(sys.argv) > 3
R = json.load(open(f'{S}/barde2d/rigs/{nom}.json'))
O = cv2.imread(f'{S}/barde2d/{R["image"]}', cv2.IMREAD_UNCHANGED)
H, W = O.shape[:2]; A = O[..., 3].astype(np.float32) / 255
# les miettes autour (cailloux, éclats au sol) : on ne garde que le golem (le grand morceau et ce qui est gros)
_l, _n = ndi.label(A > 0.35); _t = np.bincount(_l.ravel()); _t[0] = 0
_garde = np.isin(_l, np.where(_t > max(_t.max() * 0.02, 400))[0])
_d, (_iy, _ix) = ndi.distance_transform_edt(_l == 0, return_indices=True)
_ok = _garde[_iy, _ix] & (_d < 6)
A = A * _ok
for poly in R.get('effacer', []):   # ce qu'on enlève de l'image (une corde qui ne suivrait pas le bras)
    _m = np.zeros((H, W), np.uint8); cv2.fillPoly(_m, [np.array(poly, np.int32)], 1); A = A * (1 - cv2.GaussianBlur(_m.astype(np.float32), (0, 0), 1))
O = O.copy(); O[..., 3] = (A * 255).astype(np.uint8)
parts = [dict(nom='corps', graine=R['corps'].get('graine'), graines=R['corps'].get('graines'), z=R['corps'].get('z', 0), parent=None, pivot=None)] + R['morceaux']
idx = {p['nom']: i + 1 for i, p in enumerate(parts)}
mur = np.zeros((H, W), np.uint8)
def allonger(c, e):   # prolonge les deux bouts d'une coupe de e px (les bords des membres sont flous)
    c = np.array(c, np.float32)
    for i, j in ((0, 1), (-1, -2)):
        d = c[i] - c[j]; c[i] = c[i] + d / (np.linalg.norm(d) + 1e-6) * e
    return c.round().astype(np.int32)
for c in R['coupes']:
    if isinstance(c, dict): pts, e = c['p'], c.get('e', 14)
    else: pts, e = c, 14
    cv2.polylines(mur, [allonger(pts, e)], False, 1, 2)
plein = (A > 0.35) & (mur == 0)
lab, n = ndi.label(plein)            # 4-voisins
L = np.zeros((H, W), np.int32); soucis = []
def graines(p): return p.get('graines') or [p['graine']]
for p in parts:
    for gx, gy in graines(p):
        l = lab[gy, gx]
        if l == 0: soucis.append(f"graine hors image : {p['nom']} {gx},{gy}"); continue
        if L[gy, gx] not in (0, idx[p['nom']]): soucis.append(f"{p['nom']} : même zone que {parts[L[gy, gx] - 1]['nom']}")
        L[lab == l] = idx[p['nom']]
for p in parts:   # une graine écrasée par une autre : le signaler
    for gx, gy in graines(p):
        if L[gy, gx] != idx[p['nom']]: soucis.append(f"{p['nom']} : sa zone est prise par {parts[L[gy, gx] - 1]['nom']}")
# le reste (bouts sans graine, traits de coupe, bords doux) : au morceau le plus proche
d, (iy, ix) = ndi.distance_transform_edt(L == 0, return_indices=True)
L2 = L[iy, ix]; L2[A < 0.01] = 0
couleurs = np.random.RandomState(3).randint(60, 255, (len(parts) + 1, 3)); couleurs[0] = 0
def montrer(fic):
    v = (O[..., :3].astype(np.float32) * 0.45 + couleurs[L2] * 0.55 * (L2[..., None] > 0)).astype(np.uint8)
    v[mur > 0] = (255, 255, 255)
    z = 2; v = cv2.resize(v, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
    for p in parts:
      for g in graines(p):
        cv2.circle(v, tuple(int(c * z) for c in g), 5, (0, 0, 0), -1)
        cv2.putText(v, p['nom'], (int(g[0] * z) + 6, int(g[1] * z)), 0, 0.5, (255, 255, 255), 2)
        cv2.putText(v, p['nom'], (int(g[0] * z) + 6, int(g[1] * z)), 0, 0.5, (0, 0, 0), 1)
        if p['pivot']: cv2.drawMarker(v, tuple(int(c * z) for c in p['pivot']), (0, 255, 255), cv2.MARKER_CROSS, 16, 2)
    cv2.imwrite(fic, v, [cv2.IMWRITE_JPEG_QUALITY, 88])
d0 = f'{S}/barde2d/rigs/{nom}'; os.makedirs(d0, exist_ok=True)
montrer(f'{S}/barde2d/rigs/{nom}-etiquettes.jpg')
for s in soucis: print('!', s)
if vue: sys.exit()
img = O[..., :3].copy()
par = {p['nom']: p for p in parts}
out = {'W': W, 'H': H, 'morceaux': []}
masques = {p['nom']: (L2 == idx[p['nom']]).astype(np.float32) for p in parts}
# boule de l'enfant recopiée dans le parent
ajout = {p['nom']: np.zeros((H, W), np.float32) for p in parts}
zde = {p['nom']: p['z'] for p in parts}
for p in parts[1:]:
    if p['z'] < zde[p['parent']] or p.get('boule', 13) == 0: continue
    r = p.get('boule', 13); disque = np.zeros((H, W), np.uint8); cv2.circle(disque, tuple(p['pivot']), r, 1, -1)
    ajout[p['parent']] = np.maximum(ajout[p['parent']], masques[p['nom']] * disque)
# le corps bouché sous les morceaux qui le touchent (bande de 'bouche' px autour du corps)
bb = R.get('bouche', 22)
corps = masques['corps']
pres = cv2.dilate((corps > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * bb + 1, 2 * bb + 1)))
sous = (pres > 0) & (corps < 0.5) & (A > 0.35) & np.isin(L2, [idx[p['nom']] for p in parts[1:] if p['parent'] == 'corps'])
fond_corps = cv2.inpaint(img, (sous | (corps < 0.5)).astype(np.uint8) & pres, 9, cv2.INPAINT_TELEA)
ajout['corps'] = np.maximum(ajout['corps'], cv2.GaussianBlur(sous.astype(np.float32), (0, 0), 2) * sous)
for p in parts:
    m = np.maximum(masques[p['nom']], ajout[p['nom']])
    a = A * m if p['nom'] != 'corps' else np.maximum(A * masques['corps'], ajout['corps'] * (A > 0.35))
    src = fond_corps if p['nom'] == 'corps' else img
    if p['nom'] == 'corps': src = np.where(masques['corps'][..., None] > 0.5, img, fond_corps)
    ys, xs = np.where(a > 0.02)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cv2.imwrite(f'{d0}/{p["nom"]}.png', np.dstack([src[y0:y1, x0:x1], (a[y0:y1, x0:x1] * 255).astype(np.uint8)]))
    e = {'nom': p['nom'], 'x': int(x0), 'y': int(y0), 'z': p['z']}
    if p['parent']: e.update(parent=p['parent'], pivot=p['pivot'])
    for k in ('vise', 'role'):
        if k in p: e[k] = p[k]
    out['morceaux'].append(e)
json.dump(out, open(f'{d0}/rig.json', 'w'), indent=1)
print(nom, len(parts), 'morceaux')
