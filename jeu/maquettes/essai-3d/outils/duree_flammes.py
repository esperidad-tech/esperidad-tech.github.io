# duree_flammes.py : combien de temps l anneau de flammes de la vague reste sur chaque endroit (7 dec., 20 h : Romain se prenait le feu bien
# apres le passage de la vague). Lit site/nuit/vague.mp4 et site/nuit/arrivee.png ; a lancer depuis essai-3d/.
import cv2, numpy as np
cap = cv2.VideoCapture('site/nuit/vague.mp4'); W4, H4 = 1096, 468; y0, y1 = 62, 468
A = cv2.imread('site/nuit/arrivee.png', 0).astype(np.float32)[y0:y1]
dens = []; k = 0
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.resize(f, (W4, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32)
    B, G, R = g[..., 0], g[..., 1], g[..., 2]
    fl = ((R > 200) & (G > 110) & (R - B > 110)).astype(np.float32)
    dens.append(cv2.blur(fl, (15, 15))); k += 1
D = np.stack(dens)  # (N, h, w)
N = len(dens)
m = A < 254
# pour chaque point : temps (s) après l'arrivée où la densité de flammes retombe sous 0.35 pour de bon
ys, xs = np.where(m); sel = np.random.default_rng(1).choice(len(ys), 4000, replace=False)
res = []
for i in sel:
    y, x = ys[i], xs[i]; a = int(round(A[y, x])); d = D[:, y, x]
    after = d[a:]
    above = np.where(after >= 0.35)[0]
    last = above.max() if len(above) else 0
    res.append((a / 24, last / 24, a + last >= N - 1))
res = np.array(res)
print('images', N)
for lo, hi in [(1, 2), (2, 3), (3, 4), (4, 5)]:
    s = res[(res[:, 0] >= lo) & (res[:, 0] < hi)]
    if len(s): print(f'arrivée {lo}-{hi}s : n={len(s)} durée flammes médiane {np.median(s[:,1]):.2f}s p25 {np.percentile(s[:,1],25):.2f} p75 {np.percentile(s[:,1],75):.2f} ; encore en flammes à la fin : {s[:,2].mean():.2f}')
# courbe moyenne de densité selon le temps depuis l'arrivée
for dt in [0, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3]:
    v = []
    for i in sel[:1500]:
        y, x = ys[i], xs[i]; a = int(round(A[y, x])); j = a + int(dt * 24)
        if j < N: v.append(D[j, y, x])
    print(f'+{dt}s : densité moyenne {np.mean(v):.2f} (n={len(v)})')
