# roches-pied.py : la place du tas au sol, d'après la dernière image de chaque planche (site/nuit/roches/eclat-k.png) → roches.json, « pied » :
# [x0, x1, y1] en fractions de l'image (gauche et droite des pierres, le bas des pierres). Sert à poser l'ombre douce sous le tas
# (7 déc., 20 h 03, Romain : « je pense qu'il faudrait que tu crées une ombre pour l'incruster mieux dans le décor »). À lancer depuis essai-3d/.
import json, numpy as np
from PIL import Image
F = 'site/nuit/roches/roches.json'; J = json.load(open(F))
for k, R in enumerate(J['roches']):
    im = np.asarray(Image.open(f'site/nuit/roches/eclat-{k}.png').convert('RGBA')).astype(np.float32) / 255
    i = R['n'] - 1; r, c = divmod(i, R['cols']); a = im[r * R['h']:(r + 1) * R['h'], c * R['w']:(c + 1) * R['w'], 3]
    cx = np.cumsum(a.sum(0)); cx /= cx[-1]; cy = np.cumsum(a.sum(1)); cy /= cy[-1]   # (la masse des pierres : les petits cailloux épars ne comptent pas)
    x0, x1, y1 = np.searchsorted(cx, 0.04), np.searchsorted(cx, 0.96), np.searchsorted(cy, 0.97)
    R['pied'] = [round(float(x0) / R['w'], 3), round(float(x1 + 1) / R['w'], 3), round(float(y1 + 1) / R['h'], 3)]
    print(k, R['pied'], 'u', round(R['u'], 3), 'v', round(R['v'], 3))
json.dump(J, open(F, 'w'))
