# Outils de l'essai « Street View » : lire les rendus EXR de Blender, projeter un point du monde dans une vue,
# reporter la peinture d'une vue sur la vue suivante (avec la position 3D de chaque pixel, prise dans la maquette).
import json, os, numpy as np, cv2, OpenEXR
HERE = os.path.dirname(os.path.abspath(__file__))
def lire_exr(chemin):
    f = OpenEXR.File(chemin); out = {}
    for p in f.parts:
        for k, c in p.channels.items(): out[k] = np.asarray(c.pixels)
    rgb = out['ViewLayer.Combined'][..., :3].astype(np.float32)
    pos = np.dstack([out['ViewLayer.Position.' + a] for a in 'XYZ']).astype(np.float32)
    return rgb, pos
def vers_srgb(lin):
    lin = np.clip(lin, 0, 1); s = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return (s * 255 + 0.5).astype(np.uint8)
def cameras(dossier):
    return json.load(open(os.path.join(dossier, 'cameras.json')))
def projeter(cam, W, H, foc, pts):
    """pts (..., 3) dans le monde -> u, v en pixels (image W x H) et la profondeur le long de l'axe (positive devant)."""
    M = np.array(cam['matrice'], dtype=np.float64); R = M[:3, :3]; t = M[:3, 3]
    pc = (pts.reshape(-1, 3).astype(np.float64) - t) @ R          # coordonnées dans la caméra (x droite, y haut, -z devant)
    z = -pc[:, 2]; f = foc / 36.0 * W
    with np.errstate(divide='ignore', invalid='ignore'):
        u = W / 2 + f * pc[:, 0] / z - 0.5; v = H / 2 - f * pc[:, 1] / z - 0.5
    sh = pts.shape[:-1]; return u.reshape(sh), v.reshape(sh), z.reshape(sh)
def reporter(peint_prec, pos_k, pos_prec, cam_prec, foc, tol_rel=0.03, tol_abs=0.15):
    """La peinture de la vue précédente, vue depuis la vue k. Rend (image, trous) à la taille de pos_k."""
    H, W = pos_k.shape[:2]
    u, v, z = projeter(cam_prec, W, H, foc, pos_k)
    _, _, zp = projeter(cam_prec, W, H, foc, pos_prec)              # profondeur de chaque pixel de la vue précédente
    dedans = (z > 0.05) & (u >= -0.5) & (u <= W - 0.5) & (v >= -0.5) & (v <= H - 0.5)
    mu, mv = np.clip(u, 0, W - 1).astype(np.float32), np.clip(v, 0, H - 1).astype(np.float32)
    zp_min = cv2.erode(zp.astype(np.float32), np.ones((3, 3), np.uint8))   # (un peu de marge aux bords des objets)
    zvu = cv2.remap(zp_min, mu, mv, cv2.INTER_NEAREST)
    visible = dedans & (z <= zvu * (1 + tol_rel) + tol_abs)
    Hp, Wp = peint_prec.shape[:2]; sx, sy = Wp / W, Hp / H
    img = cv2.remap(peint_prec, (mu + 0.5) * sx - 0.5, (mv + 0.5) * sy - 0.5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return img, ~visible, (u, v, z)

def cartes_report(pos_k, pos_prec, cam_prec, foc, tol_rel=0.03, tol_abs=0.15):
    """Pour chaque pixel de la vue k : où le trouver dans la vue précédente (u, v en pixels de la vue précédente, même taille de rendu),
    et s'il y était visible. Les deux rendus ont la même taille et la même focale."""
    H, W = pos_k.shape[:2]
    u, v, z = projeter(cam_prec, W, H, foc, pos_k)
    _, _, zp = projeter(cam_prec, W, H, foc, pos_prec)
    dedans = (z > 0.05) & (u >= -0.5) & (u <= W - 0.5) & (v >= -0.5) & (v <= H - 0.5)
    mu, mv = np.clip(u, 0, W - 1).astype(np.float32), np.clip(v, 0, H - 1).astype(np.float32)
    zp_min = cv2.erode(zp.astype(np.float32), np.ones((3, 3), np.uint8))
    zvu = cv2.remap(zp_min, mu, mv, cv2.INTER_NEAREST)
    visible = dedans & (z <= zvu * (1 + tol_rel) + tol_abs)
    return mu, mv, visible, z
def reporter_grand(peint_prec, mu, mv, visible, taille, marge=2):
    """Applique les cartes (calculées à la taille du rendu) à une peinture plus grande ; rend l'image et le masque des trous à `taille` (L, H)."""
    Wo, Ho = taille; H, W = mu.shape; Hp, Wp = peint_prec.shape[:2]
    gu = cv2.resize((mu + 0.5) * (Wp / W) - 0.5, (Wo, Ho), interpolation=cv2.INTER_LINEAR)
    gv = cv2.resize((mv + 0.5) * (Hp / H) - 0.5, (Wo, Ho), interpolation=cv2.INTER_LINEAR)
    img = cv2.remap(peint_prec, gu, gv, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    trous = cv2.resize((~visible).astype(np.uint8) * 255, (Wo, Ho), interpolation=cv2.INTER_NEAREST)
    if marge: trous = cv2.dilate(trous, np.ones((2 * marge + 1, 2 * marge + 1), np.uint8))
    return img, trous > 0
def grossissement(mu, mv, visible):
    """De combien chaque endroit a été agrandi (1 = pareil ; 3 = trois fois plus grand qu'avant, donc flou)."""
    gx = np.gradient(mu, axis=1); gy = np.gradient(mv, axis=0)
    with np.errstate(divide='ignore', invalid='ignore'):
        g = 1.0 / np.sqrt(np.abs(gx * gy))
    g[~visible] = 0; return np.nan_to_num(g, nan=0, posinf=0)
def caler(img, ref, echelle=0.5, iters=200):
    """Recale `img` sur `ref` (même taille) par une petite transformation affine (ECC sur les contours). Rend (image recalée, matrice)."""
    def bords(a):
        g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY) if a.ndim == 3 else a
        g = cv2.resize(g, None, fx=echelle, fy=echelle, interpolation=cv2.INTER_AREA).astype(np.float32)
        gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
        m = cv2.GaussianBlur(np.sqrt(gx * gx + gy * gy), (0, 0), 1.5); return m / (m.mean() + 1e-6)
    A, B = bords(ref), bords(img); w = np.eye(2, 3, dtype=np.float32)
    try:
        _, w = cv2.findTransformECC(A, B, w, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, iters, 1e-6), None, 5)
    except cv2.error as e:
        print('ECC : pas de convergence', e); return img, np.eye(2, 3, dtype=np.float32)
    w[:, 2] /= echelle
    out = cv2.warpAffine(img, w, (ref.shape[1], ref.shape[0]), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    return out, w
