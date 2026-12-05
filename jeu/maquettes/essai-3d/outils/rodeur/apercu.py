# aperçu rapide d'un mouvement : une planche d'images vues de côté (sans passer par le navigateur)
# python3 apercu.py <mouvement> [nombre d'images] [avance totale, en mesures du modèle] [hauteur du saut]
import sys, numpy as np, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import mouvements as m
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from scipy.spatial.transform import Rotation as Rr
Pd = np.load(m.DOS + '/Pd.npy').astype(float); OSV = np.load(m.DOS + '/J0.npy').astype(int); I = np.load(m.DOS + '/I.npy').astype(int)
TEINTE = np.ones((len(m.nom), 3)) * [0.72, 0.70, 0.78]
for k, n in enumerate(m.nom):
    if n.startswith('Av'): TEINTE[k] = [0.95, 0.62, 0.45] if n[2] == 'D' else [0.55, 0.75, 0.95]
    if n.startswith('Ar'): TEINTE[k] = [0.95, 0.80, 0.40] if n[2] == 'D' else [0.50, 0.90, 0.70]
    if n in ('Tete', 'Machoire'): TEINTE[k] = [0.9, 0.9, 0.95]
    if n.startswith('Queue'): TEINTE[k] = [0.8, 0.6, 0.85]
def sommets(r, B):
    Rw = [None] * len(m.nom); Pw = [None] * len(m.nom); V = np.zeros_like(Pd)
    for k, n in enumerate(m.nom):
        p = m.par[k]
        if p < 0: Rw[k] = r[n]; Pw[k] = B
        else: Rw[k] = Rw[p] * r[n]; Pw[k] = Pw[p] + Rw[p].apply(m.Jd[k] - m.Jd[p])
        s = OSV == k; V[s] = Rw[k].apply(Pd[s] - m.Jd[k]) + Pw[k]
    return V
def dessiner(ax, V, az=75, el=10, dz=0.0, dy=0.0, cadre=(-0.75, 0.75, -0.08, 0.72)):
    V = V + [0, dy, dz]; a = np.radians(az); e = np.radians(el)
    # caméra : tourne autour de y (az : 90 = plein profil, la tête à droite), un peu au-dessus
    xs = V[:, 2] * np.sin(a) - V[:, 0] * np.cos(a); prof = V[:, 2] * np.cos(a) + V[:, 0] * np.sin(a); ys = V[:, 1] * np.cos(e) - prof * np.sin(e); zs = prof * np.cos(e) + V[:, 1] * np.sin(e)
    T = I; p2 = np.stack([xs, ys], 1)[T]; d = zs[T].mean(1); ordre = np.argsort(-d)
    v3 = np.stack([xs, ys, zs], 1)[T]; nrm = np.cross(v3[:, 1] - v3[:, 0], v3[:, 2] - v3[:, 0]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    lum = 0.45 + 0.6 * np.clip(np.abs(nrm @ np.array([-0.3, 0.6, -0.74])), 0, 1); col = TEINTE[OSV[T[:, 0]]] * lum[:, None]
    face = nrm[:, 2] < 0
    ax.add_collection(PolyCollection(p2[ordre][face[ordre]], facecolors=np.clip(col[ordre][face[ordre]], 0, 1), edgecolors='none', antialiaseds=False))
    ax.set_xlim(cadre[0], cadre[1]); ax.set_ylim(cadre[2], cadre[3]); ax.set_aspect('equal'); ax.axis('off')
    ax.plot([cadre[0], cadre[1]], [0, 0], color='#555', lw=0.8, zorder=0)
if __name__ == '__main__':
    cn = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 8; av = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0; haut = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    az = float(sys.argv[5]) if len(sys.argv) > 5 else 80
    f, T = m.CLIPS[cn]; im = f(); n = len(im); sel = [int(round(i * (n - 1) / (N - 1))) for i in range(N)] if cn not in ('course', 'marche') else [int(i * (n - 1) / N) for i in range(N)]
    cols = min(N, 4); rows = (N + cols - 1) // cols; fig, axs = plt.subplots(rows, cols, figsize=(cols * 3.4, rows * 2.0), dpi=int(sys.argv[6]) if len(sys.argv) > 6 else 110); axs = np.atleast_1d(axs).ravel()
    for a_, i in zip(axs, sel):
        k = i / (n - 1); r, B = im[i]; V = sommets(r, B)
        if cn in ('course', 'marche'):   # (des repères au sol qui reculent : les pattes posées doivent les suivre)
            S = m.S_COURSE if cn == 'course' else m.S_MARCHE
            for j in range(-8, 9): a_.plot([(j * 0.2 - S * k) % 1.6 - 0.8] * 2, [-0.03, 0], color='#c33', lw=1)
        dessiner(a_, V, az=az, dz=0.0, dy=haut * np.sin(np.pi * k))
        if av:
            for j in range(-12, 13): x = j * 0.2 - av * k; a_.plot([x, x], [-0.03, 0], color='#c33', lw=1)
        a_.text(-0.72, 0.62, '%.2f s' % (T * k), fontsize=8, color='k')
    for a_ in axs[len(sel):]: a_.axis('off')
    plt.subplots_adjust(0, 0, 1, 1, 0.02, 0.02); plt.savefig('/tmp/rod/ap/%s.jpg' % cn, facecolor='#d9d6cf'); print('ok', cn)
