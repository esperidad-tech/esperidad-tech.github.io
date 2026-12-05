# remonte un golem découpé (rig.json) dans une pose : {nom: angle en degrés} ; sortie : image RGBA
import cv2, numpy as np, json, math
def charger(d):
    R = json.load(open(f'{d}/rig.json'))
    R['img'] = {m['nom']: cv2.imread(f'{d}/{m["nom"]}.png', cv2.IMREAD_UNCHANGED) for m in R['morceaux']}
    return R
def poser(R, angles, corps=(0, 0, 0), marge=150):
    W, H = R['W'] + 2 * marge, R['H'] + 2 * marge
    out = np.zeros((H, W, 4), np.float32)
    par = {m['nom']: m for m in R['morceaux']}
    cache = {}
    def T(nom):
        if nom in cache: return cache[nom]
        m = par[nom]
        if not m.get('parent'):
            a = math.radians(corps[2]); c, s = math.cos(a), math.sin(a); cx, cy = R['W'] / 2, R['H'] / 2
            M = np.array([[1, 0, marge + corps[0] + cx], [0, 1, marge + corps[1] + cy], [0, 0, 1]]) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]])
        else:
            P = T(m['parent']); px, py = m['pivot']
            a = math.radians(angles.get(nom, 0)); k = 1
            if m.get('vise'):   # le bras suit un point d'un autre morceau (la main reste sur le manche)
                bx, by = m['vise']['bout']; t = np.linalg.inv(P) @ T(m['vise']['cible']) @ np.array([bx, by, 1])
                a = math.atan2(t[1] - py, t[0] - px) - math.atan2(by - py, bx - px)
                k = math.hypot(t[0] - px, t[1] - py) / math.hypot(bx - px, by - py)
            c, s = math.cos(a) * k, math.sin(a) * k
            M = P @ np.array([[1, 0, px], [0, 1, py], [0, 0, 1]]) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1]])
        cache[nom] = M; return M
    for m in sorted(R['morceaux'], key=lambda m: m['z']):
        im = R['img'][m['nom']].astype(np.float32)
        M = T(m['nom']) @ np.array([[1, 0, m['x']], [0, 1, m['y']], [0, 0, 1]])
        w = cv2.warpAffine(im, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        a = w[..., 3:4] / 255
        out[..., :3] = out[..., :3] * (1 - a) + w[..., :3] * a
        out[..., 3:4] = out[..., 3:4] + w[..., 3:4] * (1 - out[..., 3:4] / 255)
    return out.clip(0, 255).astype(np.uint8)
def sur_gris(img, g=70):
    a = img[..., 3:4].astype(np.float32) / 255
    return (img[..., :3] * a + g * (1 - a)).astype(np.uint8)
