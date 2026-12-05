# Une image de départ « avec de la marge » pour les vidéos (Romain, 5 déc., 16 h 46 : « quand ils donnent des coups… on voit le bord
# des écrans ») : le golem détouré, réduit, reposé sur un vert uni, assez de place au-dessus (armes levées) et autour (gravats).
# usage : marge.py <image verte> <sortie> [hauteur du golem en part du cadre = 0.55] [pieds à = 0.84] [largeur / hauteur du cadre = 1]
import sys, cv2, numpy as np
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]
H = float(sys.argv[3]) if len(sys.argv) > 3 else 0.55
P = float(sys.argv[4]) if len(sys.argv) > 4 else 0.84
RA = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
im = cv2.imread(src); f = im.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
bord = np.concatenate([im[:12].reshape(-1, 3), im[:, :12].reshape(-1, 3), im[:, -12:].reshape(-1, 3)]).astype(np.float32)
fond = float(np.median(bord[:, 1] - np.maximum(bord[:, 0], bord[:, 2])))
vert = g - np.maximum(r, b); a = np.clip((fond * 0.62 - vert) / (fond * 0.42), 0, 1)
m = a > 0.5; l, n = ndi.label(m); t = np.bincount(l.ravel()); t[0] = 0
m = np.isin(l, np.where(t > max(400, t.max() * 0.01))[0]); m = ndi.binary_fill_holes(m)
a = np.where(ndi.distance_transform_edt(~m) > 3, 0, a)
g2 = np.minimum(g, np.maximum(r, b) * 1.02 + 2); rgb = np.dstack([b, g2, r])
ys, xs = np.where(a > 0.5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
S = im.shape[0]; k = H * S / (y1 - y0)
c = cv2.resize(rgb[y0:y1 + 1, x0:x1 + 1], None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
ca = cv2.resize(a[y0:y1 + 1, x0:x1 + 1], None, fx=k, fy=k, interpolation=cv2.INTER_AREA)[..., None]
vert_uni = np.median(im[np.r_[0:12]].reshape(-1, 3), axis=0).astype(np.float32)
SW = int(round(S * RA)); toile = np.ones((S, SW, 3), np.float32) * vert_uni
h, w = ca.shape[:2]; X = int(S / 2 - (S / 2 - x0) * k - 0) if False else int((SW - w) / 2); Y = int(P * S - h)
toile[Y:Y + h, X:X + w] = c * ca + toile[Y:Y + h, X:X + w] * (1 - ca)
cv2.imwrite(out, toile.clip(0, 255).astype(np.uint8))
print(out, 'golem', round(H * 100), '% du cadre, pieds à', round(P * 100), '%, largeur', round(w / S * 100), '%')
