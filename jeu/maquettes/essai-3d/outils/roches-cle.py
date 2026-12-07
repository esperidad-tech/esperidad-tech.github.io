# détoure un rocher sur fond vert : alpha doux d'après la distance au vert, vert retiré des bords (despill)
import sys, numpy as np
from PIL import Image
def detourer(im):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    vert = g - np.maximum(r, b)                      # (combien c'est plus vert que le reste)
    al = 1 - np.clip((vert - 0.12) / 0.25, 0, 1)     # (0,12 → opaque ; 0,37 → transparent)
    g2 = np.minimum(g, np.maximum(r, b) * 1.05)      # (despill : plus de vert que le reste, retiré)
    out = np.dstack([r, g2, b, al])
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGBA')
if __name__ == '__main__':
    for f in sys.argv[1:]:
        o = detourer(Image.open(f)); bb = o.getbbox(); o = o.crop(bb); o.save(f.replace('.png', '-cle.png').replace('/r', '/cle/r')); print(f, bb)
