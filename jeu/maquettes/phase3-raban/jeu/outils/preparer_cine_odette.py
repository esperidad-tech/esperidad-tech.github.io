# (8 déc., 22 h 35) Les images de la cinématique d'Odette (ecrans.js : cineOdette), légères, dans site/ :
#   cine-place.jpg / cine-place-flou.jpg : la place (la peinture fond.jpg), vue d'en bas, nette et floue ;
#   cine-odette.webp (de face, bras ouverts : elle lance sa rune), cine-gaspard / cine-melusine (de profil, vers la droite),
#   cine-tim / cine-victor (de profil, vers la gauche) : les villageois détourés (le gris du fond enlevé) ;
#   cine-raban.webp : Raban détouré (l'image des cinématiques de l'enquête 10).
#   python3 outils/preparer_cine_odette.py
import os, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ici, 'site'); VUES = os.path.join(ici, '..', 'origine', 'villageois', 'vues')
E10 = os.path.join(ici, '..', '..', '..', 'enquete10', 'site', 'cine')

def detourer(src, haut):
    im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.int32)
    # le fond gris n'est pas uniforme (plus clair en bas) : sa couleur ligne par ligne, prise sur les bords gauche et droit ; un écart de
    # 9 suffit (les cheveux blancs d'Odette, le tablier de Gaspard sont à 15-50 du fond : un seuil unique les mangeait)
    fond = np.median(np.concatenate([a[:, :40], a[:, -40:]], axis=1), axis=1)[:, None, :]
    fond = ndimage.uniform_filter1d(fond.astype(float), 25, axis=0)
    sur = np.sqrt(((a - fond) ** 2).sum(-1)) < 9   # (sûrement du fond)
    # puis le fond en entier, comme une surface douce (degré 3 en x et y) passée par ces points-là : il s'assombrit aussi vers les côtés
    H, W = sur.shape; yy, xx = np.mgrid[0:H, 0:W] / max(H, W)
    termes = [xx ** i * yy ** j for i in range(4) for j in range(4 - i)]
    A = np.stack([t[sur][::7] for t in termes], 1)
    fond = np.dstack([sum(c * t for c, t in zip(np.linalg.lstsq(A, a[..., k][sur][::7].astype(float), rcond=None)[0], termes)) for k in range(3)])
    proche = np.sqrt(((a - fond) ** 2).sum(-1)) < 10
    proche = ndimage.binary_opening(proche, iterations=1)
    lab, _ = ndimage.label(proche)
    bords = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    dehors = np.isin(lab, list(bords))
    perso = ndimage.binary_closing(~dehors, iterations=4); perso = ndimage.binary_fill_holes(perso)   # (les trous du tablier blanc)
    lp, n = ndimage.label(perso)
    if n > 1: perso = lp == (np.argmax(ndimage.sum(perso, lp, range(1, n + 1))) + 1)   # (le personnage seul : pas les taches du sol)
    ys = np.where(perso.any(1))[0]; y0, y1 = ys.min(), ys.max()
    clair = (a.min(-1) > 175) & (a.max(-1) - a.min(-1) < 18)   # (l'ombre claire sous les pieds : gris pâle)
    bas = np.zeros_like(perso); bas[int(y1 - 0.2 * (y1 - y0)):] = True
    perso &= ~(bas & clair)
    lp, n = ndimage.label(ndimage.binary_opening(perso, iterations=2))
    if n > 1: perso = lp == (np.argmax(ndimage.sum(perso, lp, range(1, n + 1))) + 1)
    alpha = perso.astype(np.uint8) * 255
    alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2)))
    rgba = np.dstack([a.astype(np.uint8), alpha])
    ys, xs = np.where(alpha > 8); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = Image.fromarray(rgba, 'RGBA').crop((max(0, x0 - 4), max(0, y0 - 4), x1 + 4, y1 + 4))
    return out.resize((round(out.width * haut / out.height), haut), Image.LANCZOS)

for nom, vue, h in [('odette', 'face', 560), ('gaspard', 'droite', 360), ('melusine', 'droite', 360), ('tim', 'gauche', 360), ('victor', 'gauche', 360)]:
    im = detourer(os.path.join(VUES, '%s-%s.png' % (nom, vue)), h)
    im.save(os.path.join(SITE, 'cine-%s.webp' % nom), 'WEBP', quality=82, method=6)
    print(nom, im.size, os.path.getsize(os.path.join(SITE, 'cine-%s.webp' % nom)))
f = Image.open(os.path.join(SITE, 'fond.jpg')).convert('RGB')
p = f.resize((1280, 720), Image.LANCZOS); p.save(os.path.join(SITE, 'cine-place.jpg'), quality=72)
p.resize((480, 270), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)).save(os.path.join(SITE, 'cine-place-flou.jpg'), quality=70)
Image.open(os.path.join(E10, 'raban.webp')).save(os.path.join(SITE, 'cine-raban.webp'), 'WEBP', quality=82, method=6)
for n in ('cine-place.jpg', 'cine-place-flou.jpg', 'cine-raban.webp'): print(n, os.path.getsize(os.path.join(SITE, n)))
