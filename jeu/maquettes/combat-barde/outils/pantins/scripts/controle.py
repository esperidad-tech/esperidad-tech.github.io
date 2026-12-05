import sys, cv2, numpy as np, json
sys.path.insert(0, sys.argv[3]); from pose import charger, poser, sur_gris
S, nom = sys.argv[1], sys.argv[2]
R = charger(f'{S}/barde2d/rigs/{nom}')
poses = json.loads(sys.argv[4]) if len(sys.argv) > 4 else [{}]
O = cv2.imread(f'{S}/barde2d/detoure/{nom}.png', cv2.IMREAD_UNCHANGED)
m = 150; o = np.zeros((O.shape[0] + 2 * m, O.shape[1] + 2 * m, 4), np.uint8); o[m:-m, m:-m] = O
ims = [sur_gris(o)] + [sur_gris(poser(R, p)) for p in poses]
r = poser(R, {}); d = np.abs(r.astype(int) - o.astype(int))[..., :3].max(2)
print('écart au repos : moyen', round(float(d[o[..., 3] > 128].mean()), 2), 'pixels > 40 :', int((d > 40).sum()))
c = R['img']['corps']; cc = np.zeros_like(o); x, y = [q for q in R['morceaux'] if q['nom'] == 'corps'][0]['x'], [q for q in R['morceaux'] if q['nom'] == 'corps'][0]['y']; cc[m + y:m + y + c.shape[0], m + x:m + x + c.shape[1]] = c; ims.append(sur_gris(cc))
rows = [np.hstack(ims[i:i + 2]) if i + 1 < len(ims) else np.hstack([ims[i], np.zeros_like(ims[i])]) for i in range(0, len(ims), 2)]
g = np.vstack(rows); g = cv2.resize(g, (g.shape[1] // 2, g.shape[0] // 2), interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{S}/barde2d/rigs/{nom}-controle.jpg', g, [cv2.IMWRITE_JPEG_QUALITY, 85])
