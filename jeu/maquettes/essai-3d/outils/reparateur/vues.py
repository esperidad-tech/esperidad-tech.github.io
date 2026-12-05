# vues.py [couleurs.npy] [dossier] : vues droites du réparateur (triangles remplis, ombrés), grille tous les 0,05 (trait fort tous les 0,1),
# éventuellement coloriées par os. Repère de Tripo pour ce modèle : y en haut ; on regarde lequel de x ou z est l'avant sur ces vues.
import numpy as np, cv2, sys
D = sys.argv[2] if len(sys.argv) > 2 else '/tmp/rep'
P = np.load(D + '/P.npy'); I = np.load(D + '/I.npy'); col = np.load(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != '-' else None
S = 1000
def vue(nom, ah, av, sh, sv, prof, garde=None, h=(-0.56, 0.56), v=(-0.5, 0.5)):
    W = int((h[1] - h[0]) * S); H = int((v[1] - v[0]) * S); img = np.full((H, W, 3), (40, 34, 30), np.uint8)
    tri = I if garde is None else I[garde[I].all(1)]; Q = P[tri]
    hx = (Q[:, :, ah] * sh - h[0]) * S; vy = (v[1] - Q[:, :, av] * sv) * S; d = Q[:, :, prof[0]] * prof[1]
    n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    lum = np.clip(np.abs(n @ np.array([0.3, 0.6, 0.74])) * 0.8 + 0.2, 0, 1)
    for t in np.argsort(d.mean(1)):
        c = (np.array([200, 200, 210]) * lum[t]) if col is None else col[tri[t]].mean(0) * (0.5 + 0.5 * lum[t])
        cv2.fillConvexPoly(img, np.stack([hx[t], vy[t]], 1).astype(np.int32), tuple(int(x) for x in c))
    for k in range(int(round(h[0] * 20)), int(round(h[1] * 20)) + 1):
        x = int((k / 20 - h[0]) * S); cv2.line(img, (x, 0), (x, H), (90, 160, 140) if k % 2 == 0 else (60, 90, 80), 1)
        if k % 2 == 0: cv2.putText(img, '%.1f' % (k / 20 * sh), (x + 2, 12), 0, 0.4, (120, 220, 200), 1)
    for k in range(int(round(v[0] * 20)), int(round(v[1] * 20)) + 1):
        y = int((v[1] - k / 20) * S); cv2.line(img, (0, y), (W, y), (90, 160, 140) if k % 2 == 0 else (60, 90, 80), 1)
        if k % 2 == 0: cv2.putText(img, '%.1f' % (k / 20 * sv), (2, y - 2), 0, 0.4, (120, 220, 200), 1)
    cv2.putText(img, nom, (10, H - 10), 0, 0.6, (255, 255, 0), 1); return img
suf = '' if col is None else '_os'
cv2.imwrite(D + '/v_cote_zpos%s.jpg' % suf, vue('cote vu de +z (horizontal = x, vertical = y)', 0, 1, 1, 1, (2, 1)))
cv2.imwrite(D + '/v_cote_zneg%s.jpg' % suf, vue('cote vu de -z (horizontal = -x, vertical = y)', 0, 1, -1, 1, (2, -1)))
cv2.imwrite(D + '/v_dessus%s.jpg' % suf, vue('dessus (horizontal = x, vertical = -z : +z en bas)', 0, 2, 1, -1, (1, 1)))
cv2.imwrite(D + '/v_dessous%s.jpg' % suf, vue('dessous, sans le haut (y < 0)', 0, 2, 1, -1, (1, -1), garde=P[:, 1] < 0.0))
cv2.imwrite(D + '/v_face%s.jpg' % suf, vue('vu de +x (horizontal = -z, vertical = y)', 2, 1, -1, 1, (0, 1)))
cv2.imwrite(D + '/v_dos%s.jpg' % suf, vue('vu de -x (horizontal = z, vertical = y)', 2, 1, 1, 1, (0, -1)))
print('ok')
