# membre.py : vues serrées d'un membre (sommets dans une boîte), deux projections, grille 0,05 chiffrée — pour poser ses articulations
import numpy as np, cv2, sys, json
P = np.load('/tmp/rep/P.npy'); I = np.load('/tmp/rep/I.npy'); S = 900
def panneau(nom, boite, ah, av):
    (x0, x1), (y0, y1), (z0, z1) = boite; lo = np.array([x0, y0, z0]); hi = np.array([x1, y1, z1]); g = ((P >= lo) & (P <= hi)).all(1); tri = I[g[I].all(1)]; Q = P[tri]
    h0, h1 = lo[ah], hi[ah]; v0, v1 = lo[av], hi[av]; W = int((h1 - h0) * S); H = int((v1 - v0) * S); img = np.full((H, W, 3), (40, 34, 30), np.uint8)
    pr = 3 - ah - av; n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; lum = np.clip(np.abs(n @ np.array([0.3, 0.6, 0.74])) * 0.8 + 0.2, 0, 1)
    for t in np.argsort(Q[:, :, pr].mean(1)):
        cv2.fillConvexPoly(img, np.stack([(Q[t, :, ah] - h0) * S, (v1 - Q[t, :, av]) * S], 1).astype(np.int32), tuple(int(x) for x in np.array([200, 200, 210]) * lum[t]))
    for k in range(int(np.ceil(h0 * 20)), int(np.floor(h1 * 20)) + 1):
        x = int((k / 20 - h0) * S); cv2.line(img, (x, 0), (x, H), (90, 160, 140), 1); cv2.putText(img, '%.2f' % (k / 20), (x + 2, 11), 0, 0.33, (120, 255, 220), 1)
    for k in range(int(np.ceil(v0 * 20)), int(np.floor(v1 * 20)) + 1):
        y = int((v1 - k / 20) * S); cv2.line(img, (0, y), (W, y), (90, 160, 140), 1); cv2.putText(img, '%.2f' % (k / 20), (2, y - 2), 0, 0.33, (120, 255, 220), 1)
    cv2.putText(img, '%s : %s / %s' % (nom, 'xyz'[ah], 'xyz'[av]), (4, H - 6), 0, 0.42, (0, 255, 255), 1); return img
def planche(sortie, membres):
    L = []
    for nom, boite in membres:
        a = panneau(nom, boite, 0, 1); b = panneau(nom, boite, 2, 1); h = max(a.shape[0], b.shape[0]); a = cv2.copyMakeBorder(a, 0, h - a.shape[0], 0, 6, 0); b = cv2.copyMakeBorder(b, 0, h - b.shape[0], 0, 14, 0); L.append(np.hstack([a, b]))
    h = max(l.shape[0] for l in L); cv2.imwrite(sortie, np.hstack([cv2.copyMakeBorder(l, 0, h - l.shape[0], 0, 0, 0) for l in L]), [cv2.IMWRITE_JPEG_QUALITY, 78])
if __name__ == '__main__':
    planche('/tmp/rep/m_pattes.jpg', [('G', ((-0.36, -0.02), (-0.47, 0.03), (-0.06, 0.25))), ('AvD', ((0.02, 0.27), (-0.47, 0.03), (-0.33, 0.14))), ('ArD', ((0.05, 0.40), (-0.47, 0.03), (0.14, 0.52)))])
