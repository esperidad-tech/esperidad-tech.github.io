# preparer_cine.py — les images des petites cinématiques 2D de l'enquête 10 (src/cine/), tirées des images des combats.
#   python3 jeu/enquete10/preparer_cine.py
import os
from collections import deque
from PIL import Image, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
MAQ = os.path.join(os.path.dirname(ICI), 'maquettes')
OUT = os.path.join(ICI, 'src', 'cine')
os.makedirs(OUT, exist_ok=True)


def fond(src, dst, larg):
    im = Image.open(os.path.join(MAQ, src)).convert('RGB')
    im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, dst), quality=72)


# les fonds (1280 de large depuis le 8 déc., 18 h 47 : des cinématiques légères) : la place de nuit (phase 2 des trois de devant), la salle soufflée de Raban (phase 3)
fond('essai-3d/site/nuit/fond.jpg', 'fond-nuit.jpg', 1280)
fond('phase3-raban/jeu/site/fond.jpg', 'fond-raban.jpg', 1280)

# Grosbec dans son armure : la première case de sa planche (5 × 4 cases) du combat du Sage
# (la planche d'AVANT la version 34 du Sage — 8 déc., 17 h 38, il a pris celle de l'Alchimiste, rangée autrement : lue dans git)
import io, subprocess
pl = Image.open(io.BytesIO(subprocess.run(['git', 'show', '538dfd2~1:jeu/maquettes/combat-sage/temple/images/a-grosbec.webp'],
                                          cwd=ICI, capture_output=True, check=True).stdout)).convert('RGBA')
cw, ch = pl.width / 5, pl.height / 4
case = pl.crop((0, 0, round(cw), round(ch)))
case = case.crop(case.getbbox())
case = case.resize((case.width * 2, case.height * 2), Image.LANCZOS)
case.save(os.path.join(OUT, 'armure.webp'), quality=88)

# Raban (l'image validée le 7 déc., sur fond clair) : on enlève le fond clair qui touche les bords
im = Image.open(os.path.join(MAQ, 'phase3-raban/origine/raban3d/raban-face.png')).convert('RGB')
W, H = im.size
px = im.load()
fond_clair = lambda c: min(c) > 196 and max(c) - min(c) < 26
vu = bytearray(W * H)
q = deque((x, y) for x in range(W) for y in (0, H - 1)) ; q.extend((x, y) for y in range(H) for x in (0, W - 1))
while q:
    x, y = q.popleft()
    if x < 0 or y < 0 or x >= W or y >= H or vu[y * W + x]: continue
    if not fond_clair(px[x, y]): continue
    vu[y * W + x] = 1
    q.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
alpha = Image.frombytes('L', (W, H), bytes(0 if v else 255 for v in vu)).filter(ImageFilter.GaussianBlur(1.2))
r = im.convert('RGBA'); r.putalpha(alpha)
r = r.crop(r.getbbox())
r.thumbnail((700, 900), Image.LANCZOS)
r.save(os.path.join(OUT, 'raban.webp'), quality=88)
for f in sorted(os.listdir(OUT)):
    print(f, Image.open(os.path.join(OUT, f)).size, os.path.getsize(os.path.join(OUT, f)) // 1024, 'Ko')
