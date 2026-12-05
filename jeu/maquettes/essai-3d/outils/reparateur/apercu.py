# apercu.py <sortie.jpg> <mouvement:images[:vue]> … : une planche des mouvements du réparateur, calculée ici (sans navigateur) — les pièces en
# couleurs (une couleur par os), un trait rouge au sol tous les 0,1 pour voir si un pied glisse. vue : c = de côté (il regarde à droite), f = de trois quarts face
import numpy as np, cv2, sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import mouvements as M
D = M.D; Pd = np.load(D + '/P.npy')[np.load(D + '/src.npy')] * [-1, 1, -1] + [0, M.SOL, 0]; I = np.load(D + '/I2.npy'); J0 = np.load(D + '/J0.npy').astype(int); col = np.load(D + '/col.npy')
F = dict(repos=lambda u: M.pose(), marche=M.marche, rayon=M.rayon, attend=M.attend, mort=M.mort)
def peau(Cw, W):
    Jw = {0: Cw}
    for i in range(1, len(M.nom)): p = M.ix[M.par[i]]; Jw[i] = Jw[p] + W[p].apply(M.J[i] - M.J[p])
    Q = np.empty_like(Pd)
    for b in range(len(M.nom)): m = J0 == b; Q[m] = W[b].apply(Pd[m] - M.J[b]) + Jw[b]
    return Q
def image(Q, vue, avance=0.0, S=300, L=330, H=330):
    if vue == 'f': a = np.radians(-40); Q = Q @ np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]).T; hx, prof = Q[:, 0], Q[:, 2]
    else: hx, prof = Q[:, 2], -Q[:, 0]
    img = np.full((H, L, 3), (46, 40, 36), np.uint8); sol = H - 22; T = Q[I]
    X = L / 2 + hx[I] * S; Y = sol - Q[:, 1][I] * S; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; lum = np.clip(np.abs(n @ np.array([0.3, 0.6, 0.74])) * 0.75 + 0.25, 0, 1)
    cv2.line(img, (0, sol), (L, sol), (90, 90, 90), 1)
    for k in range(-12, 13):
        x = int(L / 2 + (k * 0.1 - avance % 0.1) * S)
        if vue == 'c': cv2.line(img, (x, sol), (x, sol + 7), (60, 60, 255), 1)
    for t in np.argsort(prof[I].mean(1)): cv2.fillConvexPoly(img, np.stack([X[t], Y[t]], 1).astype(np.int32), tuple(int(v) for v in col[I[t]].mean(0) * lum[t]))
    return img
if __name__ == '__main__':
    out = []
    for spec in sys.argv[2:]:
        p = spec.split(':'); nomc, n, vue = p[0], int(p[1]), (p[2] if len(p) > 2 else 'c'); ligne = []
        for k in range(n):
            u = k / n if nomc in ('marche', 'rayon', 'attend') else k / max(1, n - 1); Cw, loc, W = F[nomc](u); im = image(peau(Cw, W), vue, avance=(M.PAS * u if nomc == 'marche' else 0))
            cv2.putText(im, '%s %.2f' % (nomc, u), (6, 16), 0, 0.45, (255, 255, 255), 1); ligne.append(im)
        out.append(np.hstack(ligne))
    w = max(o.shape[1] for o in out); cv2.imwrite(sys.argv[1], np.vstack([cv2.copyMakeBorder(o, 0, 0, 0, w - o.shape[1], 0) for o in out]), [cv2.IMWRITE_JPEG_QUALITY, 80]); print('écrit', sys.argv[1])
