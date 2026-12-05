# Les éléments du décor (Higgsfield, fond vert) → images détourées pour le jeu, avec la lumière de nuit du temple.
# usage : python3 outils/decor_props.py   (lit origine/decor/*.png, écrit images/decor/*.webp et images/decor/decor.json)
import json, os, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.join(ICI, '..')
NUIT = dict(haut=0.86, bas=0.62, gamma=1.1, teinte=(0.9, 0.92, 1.0))
def detourer(im):
    f = im.astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    vert = g - np.maximum(r, b)
    bord = np.concatenate([vert[:10].ravel(), vert[:, :10].ravel(), vert[:, -10:].ravel()]); fond = float(np.median(bord))
    a = np.clip((fond * 0.6 - vert) / (fond * 0.4), 0, 1)
    m = a > 0.5; l, n = ndi.label(m); t = np.bincount(l.ravel()); t[0] = 0
    if n: m = np.isin(l, np.where(t > max(300, t.max() * 0.02))[0])
    m = ndi.binary_fill_holes(m); a = np.where(ndi.distance_transform_edt(~m) > 2, 0, a)
    g2 = np.minimum(g, np.maximum(r, b) * 1.02 + 2)
    return np.dstack([r, g2, b]).clip(0, 255), a
def nuit(rgb, a):
    h = rgb.shape[0]; ys = np.where(a.max(1) > 0.1)[0]; y0, y1 = ys.min(), ys.max()
    t = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    lum = NUIT['haut'] * (1 - t) + NUIT['bas'] * t
    return ((rgb / 255) ** NUIT['gamma'] * lum * np.array(NUIT['teinte'])[None, None, :]).clip(0, 1) * 255
meta = {}
for nom in ['fontaine', 'charrette', 'tonneau']:
    im = np.array(Image.open(os.path.join(RAC, 'origine', 'decor', nom + '.png')).convert('RGB'))
    rgb, a = detourer(im); rgb = nuit(rgb, a)
    ys, xs = np.where(a > 0.05); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    out = np.dstack([rgb, a * 255])[y0:y1, x0:x1].astype(np.uint8)
    k = 360 / max(out.shape[:2]); out = cv2.resize(out, (round(out.shape[1] * k), round(out.shape[0] * k)), interpolation=cv2.INTER_AREA)
    Image.fromarray(out, 'RGBA').save(os.path.join(RAC, 'images', 'decor', nom + '.webp'), 'WEBP', quality=86, method=6)
    m = {'w': out.shape[1], 'h': out.shape[0]}
    if nom == 'fontaine':   # l'eau du bassin : les pixels bleus du haut (pour poser la boue, l'électricité par-dessus)
        f = im.astype(np.float32)[y0:y1, x0:x1]; bleu = (f[..., 2] > f[..., 0] + 25) & (f[..., 2] > 120) & (a[y0:y1, x0:x1] > 0.5)
        by, bx = np.where(bleu); m['eau'] = [round(float(bx.mean()) * k, 1), round(float(by.mean()) * k, 1), round(float(bx.max() - bx.min()) * k / 2, 1), round(float(by.max() - by.min()) * k / 2, 1)]
    meta[nom] = m; print(nom, m)
json.dump(meta, open(os.path.join(RAC, 'images', 'decor', 'decor.json'), 'w'))
