# Le cuirassé roulé en boule : une seule image (Higgsfield, fond vert), détourée, à la lumière de nuit ; le jeu la fait tourner.
# usage : boule.py <image verte> <planche .webp> <hauteur en points> → imprime les mesures à mettre dans FILMS
import sys, json, cv2, numpy as np
from scipy import ndimage as ndi
src, out, H = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = cv2.imread(src); f = im.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
bord = np.concatenate([im[:12].reshape(-1, 3), im[:, :12].reshape(-1, 3)]).astype(np.float32)
fond = float(np.median(bord[:, 1] - np.maximum(bord[:, 0], bord[:, 2])))
a = np.clip((fond * 0.62 - (g - np.maximum(r, b))) / (fond * 0.42), 0, 1)
m = ndi.binary_fill_holes(a > 0.5); l, n = ndi.label(m); t = np.bincount(l.ravel()); t[0] = 0; m = l == t.argmax()
a = np.where(ndi.distance_transform_edt(~m) > 3, 0, a)
g2 = np.minimum(g, np.maximum(r, b) * 1.02 + 2)
ys, xs = np.where(a > 0.05); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
rgb = np.dstack([b, g2, r])[y0:y1, x0:x1] / 255; al = a[y0:y1, x0:x1]
# la nuit (comme films.py : haut 0.9, bas 0.66, gamma 1.1, teinte bleutée)
h = rgb.shape[0]; tt = np.linspace(0, 1, h)[:, None, None]; lum = 0.9 * (1 - tt) + 0.66 * tt
rgb = (rgb ** 1.1 * lum * np.array([1.0, 0.92, 0.9])[None, None]).clip(0, 1)
k = H / h; w2, h2 = round(rgb.shape[1] * k), H
imo = cv2.resize(np.dstack([rgb * 255, al * 255]).astype(np.uint8), (w2, h2), interpolation=cv2.INTER_AREA)
cv2.imwrite(out, imo, [cv2.IMWRITE_WEBP_QUALITY, 86])
print(json.dumps({'r': [0, 0, w2, h2, -w2 / 2, -h2]}))
