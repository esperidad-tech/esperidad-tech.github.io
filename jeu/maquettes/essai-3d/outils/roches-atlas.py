# roches-atlas.py <video> <sortie.png> <info.json> [images] [fondu] : l'écrasement d'un rocher (vidéo Seedance sur fond vert) → une planche d'images détourées
# (le jeu la joue image par image sur un panneau tourné vers la caméra ; voir main.js, ROC)
import sys, json, cv2, numpy as np
from PIL import Image
V, OUT, INFO = sys.argv[1:4]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 20; FONDU = int(sys.argv[5]) if len(sys.argv) > 5 else 7   # (combien d'images on garde après le choc ; les dernières s'effacent)
cap = cv2.VideoCapture(V); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f[..., ::-1].astype(np.float32) / 255)
def alpha(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; v = g - np.maximum(r, b)
    return 1 - np.clip((v - 0.06) / 0.30, 0, 1)
A = [alpha(f) for f in F]
# le rocher seul (avant le choc) : sa largeur ; le choc : la première image où ce qui n'est pas vert devient bien plus large
def boite(al):
    ys, xs = np.where(al > 0.5)
    return (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
b0 = boite(A[2]); w0 = b0[2] - b0[0]; choc = None
for k in range(3, len(A)):
    b = boite(A[k])
    if b and (b[2] - b[0]) > 1.6 * w0: choc = k; break
cx, cy = (b0[0] + b0[2]) / 2, None
yb = [boite(A[k])[3] for k in range(max(0, choc - 3), choc)]; cy = max(yb)   # (le bas du rocher juste avant le choc : le sol)
ks = list(range(choc - 1, min(len(F), choc - 1 + N)))
# la zone : tout ce qui bouge pendant ces images
U = np.zeros_like(A[0])
for k in ks: U = np.maximum(U, A[k])
ys, xs = np.where(U > 0.15); x0, x1 = np.percentile(xs, 1), np.percentile(xs, 99); y0, y1 = np.percentile(ys, 1), np.percentile(ys, 99)
demi = max(cx - x0, x1 - cx); haut, bas = cy - y0, y1 - cy
X0, X1 = int(max(0, cx - demi)), int(min(F[0].shape[1], cx + demi)); Y0, Y1 = int(max(0, cy - haut)), int(min(F[0].shape[0], cy + bas))
W, H = 256, int(round(256 * (Y1 - Y0) / (X1 - X0) / 4)) * 4
info_u, info_v = (cx - X0) / (X1 - X0), (cy - Y0) / (Y1 - Y0)
cols = 5; rows = (len(ks) + cols - 1) // cols
planche = np.zeros((rows * H, cols * W, 4), np.float32)
for i, k in enumerate(ks):
    f, al = F[k], A[k]
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    g2 = np.minimum(g, np.maximum(r, b) * 1.02)                       # (le vert qui déborde : retiré)
    rgb = np.dstack([r, g2, b])
    v = (r + g2 + b) / 3; rgb = np.dstack([v * 1.04, v, v * 0.94])   # (en gris un peu chaud : la pierre et la poussière ; pas de reste de vert ni de franges roses)
    fin = 1.0 if i < len(ks) - FONDU else max(0.0, (len(ks) - 1 - i) / FONDU)   # (les dernières images : tout s'efface — « ils disparaissent instantanément »)
    img = np.dstack([rgb, al * fin])[Y0:Y1, X0:X1]
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:H, 0:W]; du = (xx / W - info_u) / max(info_u, 1 - info_u); dv = (yy / H - info_v) / max(info_v, 1 - info_v)
    img[..., 3] *= 1 - np.clip((np.hypot(du, dv) - 0.88) / 0.14, 0, 1) ** 1.5   # (un fondu tout au bord : un gravillon ne s'arrête jamais sur un trait droit — 7 déc. au soir, plus de poussière : seulement le dernier bord)
    rr, cc = divmod(i, cols); planche[rr * H:(rr + 1) * H, cc * W:(cc + 1) * W] = img
Image.fromarray((np.clip(planche, 0, 1) * 255).astype(np.uint8), 'RGBA').save(OUT, optimize=True)
info = {'n': len(ks), 'cols': cols, 'rows': rows, 'w': W, 'h': H, 'fps': 24, 'u': (cx - X0) / (X1 - X0), 'v': (cy - Y0) / (Y1 - Y0), 'largeurRoc': w0 / (X1 - X0)}
json.dump(info, open(INFO, 'w')); print(V, 'choc à l\'image', choc, 'zone', (X0, Y0, X1, Y1), info)
