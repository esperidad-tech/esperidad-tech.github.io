# Pour chaque pas k-1 -> k : le zoom (échelle a et décalage b) qui fait passer au mieux la vue k-1 sur la vue k,
# calculé dans la maquette (où chaque pixel de la vue k se trouvait dans la vue k-1). La page l'utilise pour la transition.
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_sv import *
os.chdir(HERE); C = cameras('blocs'); st = {s['i']: s for s in C['stations']}; W, H = C['largeur'], C['hauteur']; foc = C['focale']
res = []
for k in range(1, len(st)):
    _, pk = lire_exr(f'blocs/vue_{k:02d}.exr'); _, pp = lire_exr(f'blocs/vue_{k - 1:02d}.exr')
    mu, mv, vis, z = cartes_report(pk, pp, st[k - 1], foc)
    # tous les pixels de la vue k qui sont DEVANT la caméra k-1 (même cachés : on veut le mouvement de la scène, pas la peinture)
    u, v, zz = projeter(st[k - 1], W, H, foc, pk)
    gy, gx = np.mgrid[0:H, 0:W]; ok = (zz > 0.5) & np.isfinite(u) & np.isfinite(v)
    # poids : le loin compte plus (c'est ce que l'œil suit), le centre aussi
    d = np.linalg.norm(pk - np.array(st[k]['oeil']), axis=2)
    wgt = (np.clip(d, 2, 60) / 60) * np.exp(-(((gx - W / 2) / (0.5 * W)) ** 2 + ((gy - H / 2) / (0.5 * H)) ** 2))
    sel = ok & (wgt > 0.02); P = np.stack([gx[sel], gy[sel]], 1).astype(np.float64); Q = np.stack([u[sel], v[sel]], 1); w = wgt[sel]
    # q = a * p + b  (a : échelle ; b : décalage) — moindres carrés pondérés, puis on écarte les 20 % les plus mal suivis
    for it in range(3):
        A = np.zeros((2 * len(P), 3)); A[0::2, 0] = P[:, 0]; A[0::2, 1] = 1; A[1::2, 0] = P[:, 1]; A[1::2, 2] = 1
        y = Q.reshape(-1); ww = np.repeat(np.sqrt(w), 2)
        sol, *_ = np.linalg.lstsq(A * ww[:, None], y * ww, rcond=None); a, bx, by = sol
        r = np.linalg.norm(Q - (a * P + [bx, by]), axis=1)
        keep = r <= np.percentile(r, 80); P, Q, w = P[keep], Q[keep], w[keep]
    # point de la vue k-1 vers lequel on « plonge » : l'œil de la vue k, vu depuis k-1 (là où l'on va)
    uo, vo, zo = projeter(st[k - 1], W, H, foc, np.array([st[k]['oeil']]) - np.array([0, 0, 1.6]))
    res.append({'de': k - 1, 'vers': k, 'a': round(float(a), 5), 'bx': round(float(bx / W), 5), 'by': round(float(by / H), 5),
                'zoom': round(float(1 / a), 3), 'erreur_px': round(float(np.median(r)), 1),
                'pas_suivant': [round(float(uo[0] / W), 3), round(float(vo[0] / H), 3)]})
    print(res[-1])
json.dump(res, open('transitions.json', 'w'), indent=1)
