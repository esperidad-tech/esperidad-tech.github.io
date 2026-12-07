import sys, numpy as np
from PIL import Image
src, nom, outdir = sys.argv[1:4]
im = Image.open(src).convert('RGB'); W, H = im.size
tiers = {'droite': (0, W//3), 'face': (W//3, 2*W//3), 'dos': (2*W//3, W)}
y0, y1 = 30, H - 10
S = y1 - y0
for v, (x0, x1) in tiers.items():
    c = im.crop((x0, y0, x1, y1)); a = np.asarray(c).astype(np.float32)
    bg = np.median(np.concatenate([a[:, :8].reshape(-1,3), a[:, -8:].reshape(-1,3)]), 0)
    can = Image.new('RGB', (S, S), tuple(int(t) for t in bg))
    can.paste(c, ((S - (x1-x0))//2, 0))
    can = can.resize((1024, 1024), Image.LANCZOS)
    can.save(f'{outdir}/{nom}-{v}.png')
    if v == 'droite': can.transpose(Image.FLIP_LEFT_RIGHT).save(f'{outdir}/{nom}-gauche.png')
