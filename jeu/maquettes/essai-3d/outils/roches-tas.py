# roches-tas.py <vidéo> <sortie.png> <info.json> : un rocher posé qui se fend et s'effondre sur place (vidéo Seedance sur fond vert) → une planche
# d'images détourées. Romain, 7 déc., 18 h 47 : « juste générer une vidéo d'un caillou qui se fend et se casse et tombe en petits cailloux, mais
# sans le faire tomber de n'importe où […] et après tu as juste à faire tomber un caillou du ciel […] tu fais un peu trembler l'écran ».
# La première image de la planche = le rocher entier, posé (le jeu y passe au moment où son rocher qui tombe touche le sol) ; la dernière = le tas,
# que le jeu laisse un moment puis efface. On garde la couleur (le vert qui déborde retiré), sans fondu dans la planche.
import sys, json, cv2, numpy as np
from PIL import Image
V, OUT, INFO = sys.argv[1:4]; NMAX = int(sys.argv[4]) if len(sys.argv) > 4 else 40
cap = cv2.VideoCapture(V); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f[..., ::-1].astype(np.float32) / 255)
def alpha(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; v = g - np.maximum(r, b)
    return 1 - np.clip((v - 0.06) / 0.30, 0, 1)
A = [alpha(f) for f in F]
def boite(al, s=0.5):
    ys, xs = np.where(al > s)
    return (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
b0 = boite(A[0]); w0 = b0[2] - b0[0]; cx, cy = (b0[0] + b0[2]) / 2, b0[3]
# le début : la première image qui change nettement par rapport à la première (moins deux) ; la fin : quand plus rien ne bouge (six images calmes)
d0 = [float(np.abs(A[k] - A[0]).mean()) for k in range(len(A))]
debut = next((k for k in range(1, len(A)) if d0[k] > 0.004), 1); debut = max(0, debut - 2)
calme = 0; fin = len(A) - 1
for k in range(debut + 4, len(A)):
    calme = calme + 1 if float(np.abs(A[k] - A[k - 1]).mean()) < 0.0006 else 0
    if calme >= 6: fin = k - 5; break
ks = [0] + list(range(max(1, debut + 1), min(fin + 1, debut + NMAX)))   # (la première : le rocher entier, toujours)
U = np.zeros_like(A[0])
for k in ks: U = np.maximum(U, A[k])
ys, xs = np.where(U > 0.03); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()   # (7 déc., 19 h 36, Romain : « le bas des cailloux est coupé, ça fait une ligne » — avant, on coupait au centile : l'ombre et quelques cailloux dépassaient)
m = 0.15 * w0; demi = max(cx - x0, x1 - cx) + m; haut, bas = cy - y0 + m, y1 - cy + m
X0, X1 = int(max(0, cx - demi)), int(min(F[0].shape[1], cx + demi)); Y0, Y1 = int(max(0, cy - haut)), int(min(F[0].shape[0], cy + bas))
W, H = 256, int(round(256 * (Y1 - Y0) / (X1 - X0) / 4)) * 4
cols = 6; rows = (len(ks) + cols - 1) // cols
planche = np.zeros((rows * H, cols * W, 4), np.float32)
for i, k in enumerate(ks):
    f, al = F[k], A[k]
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    g2 = np.minimum(g, np.maximum(r, b) * 1.02)
    img = np.dstack([r, g2, b, al])[Y0:Y1, X0:X1]
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:H, 0:W]; bord = np.minimum(np.minimum(xx, W - 1 - xx) / (0.06 * W), np.minimum(yy, H - 1 - yy) / (0.06 * H))
    img[..., 3] *= np.clip(bord, 0, 1) ** 1.5   # (rien ne s'arrête sur un trait droit, et rien ne déborde sur l'image voisine de la planche)
    rr, cc = divmod(i, cols); planche[rr * H:(rr + 1) * H, cc * W:(cc + 1) * W] = img
Image.fromarray((np.clip(planche, 0, 1) * 255).astype(np.uint8), 'RGBA').save(OUT, optimize=True)
info = {'n': len(ks), 'cols': cols, 'rows': rows, 'w': W, 'h': H, 'fps': 24, 'u': float((cx - X0) / (X1 - X0)), 'v': float((cy - Y0) / (Y1 - Y0)), 'largeurRoc': float(w0 / (X1 - X0))}
json.dump(info, open(INFO, 'w')); print(V, 'début', debut, 'fin', fin, 'images', len(ks), 'zone', (X0, Y0, X1, Y1), info)
