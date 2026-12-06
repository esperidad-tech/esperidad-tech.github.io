# La peinture Higgsfield (6 décembre, 17 h) : la placer sur l'image de la caméra, puis trouver dans la peinture le contour exact de
# chaque objet de temple.OBJETS, en partant de son contour dans le rendu de Blender (temple-masques.exr) : GrabCut dans une bande
# autour de ce contour (sûr dedans = loin du bord, sûr dehors = loin du bord). Sortie : peinture/placee.png, peinture/masques.npz.
import os, sys, numpy as np, cv2, OpenEXR
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from temple import *
from scipy.ndimage import distance_transform_edt as edt, binary_fill_holes
SRC = os.path.join(ICI, 'peinture', 'higgsfield-seedream-f934135b.png')
# (la référence envoyée à Higgsfield : le rendu sans 8 px de chaque côté, 4368 × 1872 ; Seedream rend 4384 × 1872 : on le remet à 4368)
v = cv2.resize(cv2.imread(SRC), (4368, 1872), interpolation=cv2.INTER_AREA)
pt = np.zeros((H, W, 3), np.uint8); pt[:, 8:4376] = v; pt[:, :8] = v[:, :1]; pt[:, 4376:] = v[:, -1:]
# (les deux portes des gardes : Seedream en avait fait des panneaux au-dessus d'un soubassement de marbre ; repeintes jusqu'au sol par
#  Nano Banana 2.1 (retouche avec masque, job fe671e1b) sur le morceau x 1300-3150, y 0-640 ; recalées (SIFT + homographie hors du masque)
#  et recollées seulement dans le masque élargi de 6 px, bords adoucis)
PX0, PY0, PX1, PY1 = 1300, 0, 3150, 640
mq = cv2.imread(os.path.join(ICI, 'peinture', 'portes-masque.png'), 0)
neuf = cv2.resize(cv2.imread(os.path.join(ICI, 'peinture', 'higgsfield-portes-fe671e1b.png')), (PX1 - PX0, PY1 - PY0), interpolation=cv2.INTER_AREA)
avant = pt[PY0:PY1, PX0:PX1].copy(); hors = (mq == 0).astype(np.uint8)
sift = cv2.SIFT_create(6000)
k0, d0 = sift.detectAndCompute(cv2.cvtColor(avant, cv2.COLOR_BGR2GRAY), hors); k1, d1 = sift.detectAndCompute(cv2.cvtColor(neuf, cv2.COLOR_BGR2GRAY), hors)
bons = [a for a, b in cv2.BFMatcher().knnMatch(d1, d0, k=2) if a.distance < 0.7 * b.distance]
Hm, _ = cv2.findHomography(np.float32([k1[a.queryIdx].pt for a in bons]), np.float32([k0[a.trainIdx].pt for a in bons]), cv2.RANSAC, 3.0)
neuf = cv2.warpPerspective(neuf, Hm, (PX1 - PX0, PY1 - PY0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
al = cv2.GaussianBlur(cv2.dilate(mq, np.ones((13, 13), np.uint8)).astype(np.float32) / 255, (0, 0), 3)[..., None]
pt[PY0:PY1, PX0:PX1] = (neuf * al + avant * (1 - al)).astype(np.uint8)
cv2.imwrite(os.path.join(ICI, 'peinture', 'placee.png'), pt)
def lire(n):
    P = {}
    for p in OpenEXR.File(os.path.join(ICI, 'rendu', 'temple-%s.exr' % n)).parts:
        for k, c in p.channels.items(): P[k] = c.pixels
    return P['ViewLayer.Depth.Z'].astype(np.float32), np.round(P['ViewLayer.Object Index.X']).astype(np.int32)
Z, I = lire('masques')
REGLES = {   # (par sorte d'objet : la largeur de la bande où GrabCut décide, dedans / dehors, en pixels)
    'pilier': (6, 14), 'statue': (6, 16), 'pan': (6, 14), 'banc': (4, 10), 'vasque': (4, 12), 'brasero': (3, 12), 'console': (5, 16),
    'lanterne': (3, 12), 'balustrade': (4, 10), 'cristal': (8, 22), 'elyra': (6, 22)}
MASQ = {}
for i, o in enumerate(OBJETS):
    k = 100 + i; M = I == k
    if not M.any(): continue
    rin, rout = REGLES[o['k']]
    ys, xs = np.nonzero(M); m = rout + 30
    x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + m + 1), max(0, ys.min() - m), min(H, ys.max() + m + 1)
    Mc = M[y0:y1, x0:x1]
    din = edt(Mc); dout = edt(~Mc)
    g = np.full(Mc.shape, cv2.GC_BGD, np.uint8)
    g[(dout > 0) & (dout <= rout)] = cv2.GC_PR_BGD
    g[Mc] = cv2.GC_PR_FGD
    g[din > rin] = cv2.GC_FGD
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(pt[y0:y1, x0:x1].copy(), g, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
    R = (g == cv2.GC_FGD) | (g == cv2.GC_PR_FGD)
    # (garder ce qui touche le cœur sûr ; boucher les trous ; lisser d'un pixel)
    n, lab = cv2.connectedComponents(R.astype(np.uint8))
    coeur = set(np.unique(lab[din > rin])) - {0}
    if coeur: R = np.isin(lab, list(coeur))
    R = binary_fill_holes(R)
    R = cv2.morphologyEx(R.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
    if o['k'] == 'pilier':
        # (une colonne est droite : sur le fût, les deux bords sont deux verticales ; on prend la médiane des bords trouvés par GrabCut,
        #  rangée par rangée, et on la garde là où GrabCut s'en écarte de plus de 3 px ; le chapiteau et la base restent comme trouvés)
        rows = np.nonzero(R.any(1))[0]
        if len(rows) > 40:
            r0, r1 = rows[0], rows[-1]; hh = r1 - r0
            fut = np.arange(r0 + int(hh * 0.16), r1 - int(hh * 0.12))
            L = np.array([np.nonzero(R[r])[0][0] if R[r].any() else -1 for r in fut]); Rr = np.array([np.nonzero(R[r])[0][-1] if R[r].any() else -1 for r in fut])
            ok = (L >= 0) & (Rr >= 0)
            if ok.sum() > 20:
                lm, rm = np.median(L[ok]), np.median(Rr[ok])
                # (les bords de la peinture : là où la couleur change le plus, à 4 px près de la médiane)
                g = cv2.Sobel(cv2.cvtColor(pt[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32), cv2.CV_32F, 1, 0, ksize=3)
                gs = np.abs(g[fut]).sum(0)
                def meilleur(c):
                    c = int(round(c)); lo, hi = max(0, c - 4), min(len(gs) - 1, c + 4); return lo + int(np.argmax(gs[lo:hi + 1]))
                lx, rx = meilleur(lm), meilleur(rm)
                vis = (Mc | R)
                for k_, r in enumerate(fut):
                    if not ok[k_]: continue
                    if abs(L[k_] - lx) > 3 or abs(Rr[k_] - rx) > 3 or True:
                        seg = np.zeros(R.shape[1], bool); seg[lx:rx + 1] = True
                        R[r] = seg & (vis[r] | R[r] | (np.arange(R.shape[1]) >= lx) & (np.arange(R.shape[1]) <= rx))
    full = np.zeros((H, W), bool); full[y0:y1, x0:x1] = R
    MASQ[o['nom']] = full
    print('%-14s rendu %7d  peinture %7d  ajoutés %6d  retirés %6d' % (o['nom'], M.sum(), full.sum(), (full & ~M).sum(), (M & ~full).sum()))
np.savez_compressed(os.path.join(ICI, 'peinture', 'masques.npz'), **MASQ)
