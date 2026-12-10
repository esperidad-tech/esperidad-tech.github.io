# Prépare une vue en relief à partir d'UNE image peinte : la carte de profondeur (calculée sur l'image, Depth Anything V2 « small », Apache 2.0)
# et une couche de FOND (ce qu'on voit derrière le bord des objets proches : les couleurs du lointain prolongées, sans les objets proches).
# python3 relief_couches.py <image> <dossier de sortie> [modele.onnx]
# Sorties : ville.jpg, profondeur.png (blanc = près), fond.jpg, profondeur-fond.png
import sys, os, numpy as np, onnxruntime as ort
from PIL import Image
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]; modele = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.abspath(__file__)) + '/da2-small.onnx'
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert('RGB'); W, H = im.size; O = np.asarray(im).astype(np.float32)
w, h = round(W / 14) * 14, round(H / 14) * 14
x = np.asarray(im.resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
s = ort.InferenceSession(modele, providers=['CPUExecutionProvider'])
d = s.run(None, {s.get_inputs()[0].name: x})[0].squeeze(); d = (d - d.min()) / (d.max() - d.min())
d = np.asarray(Image.fromarray((d * 65535).astype(np.uint16)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 65535
# 1. la profondeur du premier plan : chaque objet proche est un peu élargi, pour que la coupure tombe juste à côté de lui, dans le fond
D = ndi.gaussian_filter(ndi.grey_dilation(d, size=(9, 9)), 0.6)
# 2. le fond : seulement autour des vraies COUPURES de profondeur (le bord d'un objet proche devant du lointain).
#    Pour chaque point à moins de R points d'une coupure, on regarde la coupure la plus proche : s'il est de son côté proche, le fond y est caché.
R = 36
d0 = ndi.gaussian_filter(d, 0.6)                              # les vrais contours (sans l'élargissement) : c'est sur eux qu'on décide ce qui est caché
ecart = ndi.grey_dilation(d0, size=(5, 5)) - ndi.grey_erosion(d0, size=(5, 5)); J = ecart > 0.12
dist, (iy, ix) = ndi.distance_transform_edt(~J, return_indices=True)
lo = ndi.grey_erosion(d0, size=(9, 9))[iy, ix]; hi = ndi.grey_dilation(d0, size=(9, 9))[iy, ix]
masque = (dist < R) & (d0 > (lo + hi) / 2) & ((hi - lo) > 0.12)
masque = ndi.binary_closing(masque, iterations=2)
Db = np.where(masque, np.minimum(lo, d0), d0); Db = np.where(masque, ndi.gaussian_filter(Db, 2.5), Db); Db = np.minimum(Db, D)
# 3. la couleur du fond : les couleurs du lointain prolongées sous les objets proches (flous de plus en plus larges)
connu = ~ndi.binary_dilation(masque, iterations=2); fond = O.copy(); fait = connu.copy()
for sg in (2, 4, 8, 16, 32, 64):
    wgt = ndi.gaussian_filter(connu.astype(np.float32), sg); c = np.stack([ndi.gaussian_filter(O[..., i] * connu, sg) for i in range(3)], axis=2)
    ok = (wgt > 0.02) & ~fait; fond[ok] = c[ok] / wgt[ok][:, None]; fait |= ok
im.save(f'{out}/ville.jpg', quality=90)
Image.fromarray((np.clip(D, 0, 1) * 255).astype(np.uint8)).save(f'{out}/profondeur.png')
Image.fromarray(np.clip(fond, 0, 255).astype(np.uint8)).save(f'{out}/fond.jpg', quality=85)
Image.fromarray((np.clip(Db, 0, 1) * 255).astype(np.uint8)).save(f'{out}/profondeur-fond.png')
print('fond a inventer : %.1f %% de l image' % (100 * masque.mean()), '| poids :', {n: os.path.getsize(f'{out}/{n}') // 1024 for n in ('ville.jpg', 'profondeur.png', 'fond.jpg', 'profondeur-fond.png')}, 'Ko')
