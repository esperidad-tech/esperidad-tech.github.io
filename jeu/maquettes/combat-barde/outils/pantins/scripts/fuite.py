# où deux graines restent reliées : le chemin le plus court entre elles (pour placer la coupe)
import sys, cv2, numpy as np, json
from collections import deque
S, nom, a, b = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
R = json.load(open(f'{S}/barde2d/rigs/{nom}.json'))
sys.argv = [sys.argv[0], S, nom]
O = cv2.imread(f'{S}/barde2d/{R["image"]}', cv2.IMREAD_UNCHANGED); A = O[..., 3] / 255; H, W = A.shape
def allonger(c, e):
    c = np.array(c, np.float32)
    for i, j in ((0, 1), (-1, -2)):
        d = c[i] - c[j]; c[i] = c[i] + d / (np.linalg.norm(d) + 1e-6) * e
    return c.round().astype(np.int32)
mur = np.zeros((H, W), np.uint8)
for c in R['coupes']:
    pts, e = (c['p'], c.get('e', 14)) if isinstance(c, dict) else (c, 14)
    cv2.polylines(mur, [allonger(pts, e)], False, 1, 2)
plein = (A > 0.35) & (mur == 0)
g = {m['nom']: (m.get('graine') or m['graines'][0]) for m in R['morceaux']}; g['corps'] = R['corps'].get('graine') or R['corps']['graines'][0]
A0, B0 = tuple(g[a]), tuple(g[b])
prev = {}; q = deque([A0]); prev[A0] = None
while q:
    x, y = q.popleft()
    if (x, y) == B0: break
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        X, Y = x + dx, y + dy
        if 0 <= X < W and 0 <= Y < H and plein[Y, X] and (X, Y) not in prev: prev[(X, Y)] = (x, y); q.append((X, Y))
p = []; c = B0
while c is not None and c in prev: p.append(c); c = prev[c]
print(a, '→', b, ':', [tuple(map(int, t)) for t in p[::-1][::8]])
