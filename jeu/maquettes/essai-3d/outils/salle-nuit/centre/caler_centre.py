# caler_centre.py <dossier d'images A> <dossier d'images B> <dossier de sortie>
#
# LA ZONE DU CENTRE DU COUP DE POING (Romain, 5 déc., 13 h 06 : « recaler cette vidéo par rapport à l'image. Pour que ça rentre pile poil
# au pixel près. Quitte à redimensionner un petit peu la vidéo. »)
#
# Ses deux vidéos :
#   A (1920 × 1080, large comme une télé) : la place calme, une étincelle au sol, les fissures qui s'ouvrent, la colonne de lumière qui jaillit ;
#   B (2206 × 946, large comme la peinture) : la colonne au plus fort, toute la place éclairée, puis elle retombe, les braises s'éteignent.
# A ne montre pas les bords gauche et droit de la peinture et n'a pas tout à fait la même forme (refaite par Higgsfield) : il faut la
# redresser (perspective), puis la déformer finement, point par point, pour que chaque pierre tombe sur la peinture. B est presque en place.
#
# Pour chaque vidéo :
#  1. son image calme (A : la première ; B : la dernière) est posée sur la peinture : points communs, puis déformation fine et lisse ;
#  2. chaque image est recalée sur son image calme (elles bougent d'un ou deux points : la « respiration » de la génération) ;
#  3. les couleurs sont ramenées à celles de la peinture (une courbe par canal, là où rien ne change) ;
#  4. là où A n'a pas d'image (les bords), on met la peinture, éclairée comme le dit B au même moment (voir monter_centre.py).
# Sorties : <sortie>/A/fNNN.png, <sortie>/B/fNNN.png (2192 × 936, calées), valide-A.png (là où A a de l'image), fiches de contrôle.
import cv2, numpy as np, sys, os, json, glob
DA, DB, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
W, H = 2192, 936
# (la peinture DU JEU, site/nuit/fond.jpg : l'image b5e242e6 dont se servait caler.py porte un petit personnage au milieu de la place —
#  sans importance pour les zones de gauche et de droite, gênant pour celle du centre)
FOND = os.environ.get('FOND', '/tmp/essai3d/site/nuit/fond.jpg')
P = cv2.resize(cv2.imread(FOND), (W, H), interpolation=cv2.INTER_AREA)
gris = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
def detail(im):   # (les contours, pas les teintes : pour comparer des images éclairées autrement)
    g = gris(im); g = g - cv2.GaussianBlur(g, (0, 0), 6); return cv2.GaussianBlur(g, (0, 0), 1.2)
n8 = lambda d: cv2.normalize(d, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
sift = cv2.SIFT_create(9000)
kp_P, d_P = sift.detectAndCompute(cv2.cvtColor(P, cv2.COLOR_BGR2GRAY), None)

def poser(ref, nom, perspective, sigma, borne, masque_flux=None):
    """L'image calme d'une vidéo sur la peinture. Renvoie (X, Y) : pour chaque point de la peinture, où lire dans l'image calme ; et là où elle a de l'image."""
    k, d = sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None)
    m = cv2.BFMatcher().knnMatch(d, d_P, k=2); bons = [a for a, b in m if a.distance < 0.75 * b.distance]
    src = np.float32([k[a.queryIdx].pt for a in bons]); dst = np.float32([kp_P[a.trainIdx].pt for a in bons])
    if perspective: M, inl = cv2.findHomography(src, dst, cv2.RANSAC, 3.0)
    else: A, inl = cv2.estimateAffine2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3.0); M = np.vstack([A, [0, 0, 1]])
    Mi = np.linalg.inv(M); h, w = ref.shape[:2]
    def lire(xx, yy):   # (peinture → image calme)
        z = Mi[2, 0] * xx + Mi[2, 1] * yy + Mi[2, 2]; return ((Mi[0, 0] * xx + Mi[0, 1] * yy + Mi[0, 2]) / z).astype(np.float32), ((Mi[1, 0] * xx + Mi[1, 1] * yy + Mi[1, 2]) / z).astype(np.float32)
    X0, Y0 = lire(gx, gy); pose = cv2.remap(ref, X0, Y0, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    dedans = ((X0 > 2) & (X0 < w - 3) & (Y0 > 2) & (Y0 < h - 3))
    # la déformation fine : le flux entre les contours de la peinture et ceux de l'image posée, en deux passes (large puis fine), lissé
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = np.zeros((H, W, 2), np.float32)
    for s, b in ((sigma * 2.2, borne), (sigma, borne * 0.5), (sigma * 0.5, borne * 0.2)):   # (trois passes : large, moyenne, fine)
        cur = cv2.remap(ref, *lire(gx + fl[..., 0], gy + fl[..., 1]), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        f = dis.calc(n8(detail(P)), n8(detail(cur)), None)          # peinture(x) ≈ posée(x + f(x))
        poids = dedans.astype(np.float32) if masque_flux is None else dedans.astype(np.float32) * masque_flux
        f = np.clip(f, -b, b) * poids[..., None]
        den = cv2.GaussianBlur(poids, (0, 0), s) + 1e-3; f = np.dstack([cv2.GaussianBlur(f[..., i], (0, 0), s) / den for i in range(2)])   # (lissé : la forme générale ; là où on ne sait pas, la valeur des voisins)
        fl += f
    X, Y = lire(gx + fl[..., 0], gy + fl[..., 1])
    print(f'{nom} : {len(bons)} points communs, {int(inl.sum())} gardés ; déformation fine jusqu\'à {np.abs(fl).max():.1f} points')
    return X, Y, ((X > 2) & (X < w - 3) & (Y > 2) & (Y < h - 3)), pose

def derives(fichiers, i_ref, masque):
    """Chaque image recalée sur l'image calme : un petit glissement (échelle, rotation, décalage), suivi d'image en image et adouci dans le temps."""
    ref = cv2.imread(fichiers[i_ref]); kr, dr = sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), masque); L = []
    for f in fichiers:
        im = cv2.imread(f); k, d = sift.detectAndCompute(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), masque); A = None
        if d is not None and len(k) > 40:
            m = cv2.BFMatcher().knnMatch(d, dr, k=2); bons = [a for a, b in m if a.distance < 0.7 * b.distance]
            if len(bons) > 30:
                src = np.float32([kr[a.trainIdx].pt for a in bons]); dst = np.float32([k[a.queryIdx].pt for a in bons])   # (image calme → cette image)
                A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=1.5)
        L.append(A if A is not None else np.float32([[1, 0, 0], [0, 1, 0]]))
    L = np.array(L, np.float64); n = len(L); S = L.copy()
    for i in range(n): a, b = max(0, i - 2), min(n, i + 3); S[i] = L[a:b].mean(0)   # (adouci sur cinq images : le recalage ne doit pas trembler lui-même)
    return S

def courbes(pose_cal, valide):
    lut = np.zeros((3, 256), np.uint8)
    for c in range(3):
        a, b = pose_cal[..., c][valide], P[..., c][valide]; qs = np.linspace(0.2, 99.8, 120); xa, xb = np.percentile(a, qs), np.percentile(b, qs)
        xa, idx = np.unique(xa, return_index=True); xb = xb[idx]; lut[c] = np.clip(np.interp(np.arange(256), xa, xb), 0, 255).astype(np.uint8)
    return lut

def traiter(dossier, nom, i_ref, perspective, sigma, borne, change, masque_peinture=None):
    """change : fonction (h, w) → masque 0/255 des endroits où l'image calme n'est PAS comme la peinture ou bouge (à ne pas regarder)."""
    fichiers = sorted(glob.glob(dossier + '/f*.png')); ref = cv2.imread(fichiers[i_ref]); h, w = ref.shape[:2]
    X, Y, valide, pose = poser(ref, nom, perspective, sigma, borne, masque_peinture)
    calme = cv2.remap(ref, X, Y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    pas_touche = cv2.remap(change(h, w), X, Y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=255) < 128
    lut = courbes(calme, valide & pas_touche); corr = lambda im: np.dstack([cv2.LUT(im[..., c], lut[c]) for c in range(3)])
    md = np.full((h, w), 255, np.uint8); md[int(h * 0.30):, int(w * 0.30):int(w * 0.70)] = 0   # (pour suivre le glissement : tout sauf le milieu de la place, où tout change)
    D = derives(fichiers, i_ref, md); os.makedirs(f'{OUT}/{nom}', exist_ok=True)
    for i, f in enumerate(fichiers):
        A = D[i]; mx = (A[0, 0] * X + A[0, 1] * Y + A[0, 2]).astype(np.float32); my = (A[1, 0] * X + A[1, 1] * Y + A[1, 2]).astype(np.float32)
        cv2.imwrite(f'{OUT}/{nom}/f{i + 1:03d}.png', corr(cv2.remap(cv2.imread(f), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)))
    cal = corr(calme); mes = lambda a, m: float(np.abs(detail(a) - detail(P))[m].mean())
    brut = cv2.resize(ref, (W, H), interpolation=cv2.INTER_AREA); m = valide & pas_touche
    print(f'{nom} : écart des contours avec la peinture — brute {mes(brut, m):.2f}, posée {mes(pose, m):.2f}, calée {mes(cal, m):.2f} ; écart des couleurs : posée {np.abs(pose.astype(int) - P)[m].mean():.1f}, calée {np.abs(cal.astype(int) - P)[m].mean():.1f}')
    print(f'{nom} : glissement d\'une image à l\'autre, au plus {np.abs(D[:, :, 2]).max():.2f} points ; A couvre' if nom == 'A' else f'{nom} : glissement au plus {np.abs(D[:, :, 2]).max():.2f} points', f'{valide.mean() * 100:.1f} % de la peinture')
    cv2.imwrite(f'{OUT}/valide-{nom}.png', valide.astype(np.uint8) * 255); cv2.imwrite(f'{OUT}/calme-{nom}.png', cal)
    # fiche : huit gros plans — peinture | vidéo calée | différence ×4
    pts = [(330, 250), (1096, 200), (1860, 250), (330, 520), (1096, 480), (1860, 520), (600, 800), (1600, 800)]; rows = []
    for (x, y) in pts:
        a, b = P[y - 90:y + 90, x - 140:x + 140], cal[y - 90:y + 90, x - 140:x + 140]; d = np.clip(np.abs(a.astype(int) - b.astype(int)) * 4, 0, 255).astype(np.uint8); rows.append(np.hstack([a, b, d]))
    cv2.imwrite(f'{OUT}/controle-{nom}.jpg', np.vstack([np.hstack(rows[:4]), np.hstack(rows[4:])]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return cal, valide

os.makedirs(OUT, exist_ok=True); cv2.imwrite(f'{OUT}/peinture.png', P)
def change_A(h, w): m = np.zeros((h, w), np.uint8); return m                                  # (la première image de A : rien n'a encore bougé)
def change_B(h, w): m = np.zeros((h, w), np.uint8); cv2.ellipse(m, (int(w * 0.5), int(h * 0.86)), (int(w * 0.13), int(h * 0.17)), 0, 0, 360, 255, -1); return m   # (la dernière de B : le trou de braises, en bas au milieu)
quoi = sys.argv[4] if len(sys.argv) > 4 else 'AB'
if 'A' in quoi: traiter(DA, 'A', 0, True, 16, 26, change_A)
if 'B' in quoi:
    mb = np.ones((H, W), np.float32); cv2.ellipse(mb, (1096, 805), (300, 170), 0, 0, 360, 0, -1)   # (dans la peinture : le trou de braises ne doit pas tirer la déformation)
    traiter(DB, 'B', 105, False, 18, 12, change_B, mb)
