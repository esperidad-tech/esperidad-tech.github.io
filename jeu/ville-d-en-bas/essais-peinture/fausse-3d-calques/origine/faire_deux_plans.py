# Fausse 3D en DEUX PLANS seulement (10 décembre, 17 h 40), après le refus de la version à sept calques par Romain
# (« les cristaux bougent alors qu'ils sont pas censés bouger », « la colline bouge ») :
#   - le fond = l'image retouchée par Nano Banana chez Google, où le grand bâtiment de droite est enlevé et le décor peint derrière ;
#   - devant = le grand bâtiment de droite et sa tour à lanterne, découpés dans la peinture d'origine avec le masque de Romain.
# Tout le reste (voûte, cristaux, piliers, temple, colline, terrasse de gauche) est dans le fond et ne bouge pas l'un par rapport à l'autre.
# python3 faire_deux_plans.py <peinture entière> <masque du premier plan> <image retouchée> <dossier de sortie>
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
PEINT, MASQ, RET, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
O = np.asarray(Image.open(PEINT).convert('RGB')).astype(np.float32); H, W = O.shape[:2]
I = Image.open(RET).convert('RGB'); assert I.size == (W, H)
m = np.asarray(Image.open(MASQ).convert('L')).astype(np.float32) > 128
XX = np.tile(np.arange(W), (H, 1))
droite = m & (XX > 690)                                   # à gauche, Google n'a rien enlevé (75 % des points sont restés pareils) : la terrasse de gauche reste dans le fond
lab, n = ndi.label(droite); tailles = ndi.sum(droite, lab, np.arange(1, n + 1)); droite = lab == (1 + int(np.argmax(tailles)))
droite = ndi.binary_fill_holes(droite); droite = ndi.binary_erosion(droite, iterations=1)
alpha = np.clip(ndi.gaussian_filter(droite.astype(np.float32), 0.8) * 1.8 - 0.4, 0, 1)
Image.fromarray(np.dstack([O, alpha * 255]).astype(np.uint8), 'RGBA').save(f'{OUT}/devant.webp', quality=92, method=6)
I.save(f'{OUT}/fond.jpg', quality=90)
d = ndi.uniform_filter(np.abs(np.asarray(I).astype(np.float32) - O).mean(axis=2), 5)
print('le plan de devant : %.1f %% de l image' % (100 * droite.mean()))
print('derriere lui, part vraiment repeinte par Google : %.1f %%' % (100 * (d[droite] > 12).mean()))
print('ailleurs, part des points que Google a changes alors qu il ne devait pas : %.1f %%' % (100 * (d[~m] > 20).mean()))
print(os.path.getsize(f'{OUT}/devant.webp') // 1024, 'Ko et', os.path.getsize(f'{OUT}/fond.jpg') // 1024, 'Ko')
