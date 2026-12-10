# Calcule la carte de profondeur d'une image peinte, à partir de l'image elle-même (modèle Depth Anything V2 « small », licence Apache 2.0).
# python3 profondeur.py <image> <sortie.png> [modele.onnx]
# Sortie : blanc = près, noir = loin (comme les cartes de la maquette), même taille que l'image.
import sys, numpy as np, onnxruntime as ort
from PIL import Image
from scipy import ndimage as ndi
src, out = sys.argv[1], sys.argv[2]; modele = sys.argv[3] if len(sys.argv) > 3 else 'da2-small.onnx'
im = Image.open(src).convert('RGB'); W, H = im.size
w, h = round(W / 14) * 14, round(H / 14) * 14
x = np.asarray(im.resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
s = ort.InferenceSession(modele, providers=['CPUExecutionProvider'])
d = s.run(None, {s.get_inputs()[0].name: x})[0].squeeze()
print('entree', s.get_inputs()[0].name, x.shape, '-> sortie', d.shape, 'de', float(d.min()), 'a', float(d.max()))
d = (d - d.min()) / (d.max() - d.min())                       # 1 = près, 0 = loin
d = np.asarray(Image.fromarray((d * 65535).astype(np.uint16)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 65535
d = ndi.grey_dilation(d, size=(5, 5))                         # les bords des objets proches emportent leur liseré avec eux
d = ndi.gaussian_filter(d, 0.7)
Image.fromarray((np.clip(d, 0, 1) * 255).astype(np.uint8)).save(out); print('ecrit', out, (W, H))
