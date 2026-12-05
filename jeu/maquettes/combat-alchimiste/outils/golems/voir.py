# Contrôle : les images d'un golem animé ici, un film par ligne (6 images par film), sur gris. usage : voir.py <type> <sortie.jpg> [films…]
import sys, os, json, numpy as np, cv2
ICI = os.path.dirname(os.path.abspath(__file__)); t = sys.argv[1]; z = np.load(os.path.join(ICI, 'sortie', t + '.npz')); meta = json.loads(str(z['meta']))
films = sys.argv[3:] or list(meta['films']); N = 6; H = int(meta['haut'] * 1.5); Wc = int(meta['haut'] * 1.9); rows = []
for nom in films:
    L = meta['films'][nom]; n = len(L); sel = [round(i * (n - 1) / (N - 1)) for i in range(N)] if n > N else list(range(n)); row = []
    for j in sel:
        c = z[f'{nom}/{j}']; ox, oy = L[j]; v = np.full((H, Wc, 3), (62, 54, 50), np.uint8); cv2.line(v, (0, H - 12), (Wc, H - 12), (95, 85, 80), 1)
        X, Y = int(Wc / 2 + ox), int(H - 12 + oy); x0, y0 = max(0, X), max(0, Y); x1, y1 = min(Wc, X + c.shape[1]), min(H, Y + c.shape[0])
        if x1 > x0 and y1 > y0:
            s = c[y0 - Y:y1 - Y, x0 - X:x1 - X]; al = s[..., 3:4] / 255.0; v[y0:y1, x0:x1] = (s[..., :3] * al + v[y0:y1, x0:x1] * (1 - al)).astype(np.uint8)
        cv2.putText(v, f'{nom} {j}', (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 255, 255), 1); row.append(v)
    while len(row) < N: row.append(np.zeros((H, Wc, 3), np.uint8))
    rows.append(np.hstack(row))
o = np.vstack(rows); k = min(1.0, 1900 / o.shape[1], 1900 / o.shape[0]); o = cv2.resize(o, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
cv2.imwrite(sys.argv[2], o, [cv2.IMWRITE_JPEG_QUALITY, 86]); print(o.shape)
