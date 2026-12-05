# apercu.py <golem (porte_dalle…)> <film> [images] [azimut] : une planche d'images d'un film, sans passer par le navigateur
import sys, importlib, numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
M = importlib.import_module(sys.argv[1]); G = M.G; cn = sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 8; az = float(sys.argv[4]) if len(sys.argv) > 4 else 60; el = 14
PAL = np.array([[.75,.73,.8],[.95,.6,.45],[.55,.75,.95],[.95,.8,.4],[.5,.9,.7],[.9,.5,.8],[.6,.6,.95],[.95,.95,.5],[.5,.95,.95],[.95,.5,.5],[.6,.9,.4],[.8,.7,.5],[.7,.5,.9],[.4,.7,.6],[.9,.7,.7],[.6,.8,.8]])
f, T = M.FILMS[cn]; im = f(); n = len(im); boucle = cn in ('marche', 'charge', 'repos'); sel = [int(i * (n - 1) / N) for i in range(N)] if boucle else [int(round(i * (n - 1) / (N - 1))) for i in range(N)]
cols = min(N, 4); rows = (N + cols - 1) // cols; fig, axs = plt.subplots(rows, cols, figsize=(cols * 3.3, rows * 2.9), dpi=100); axs = np.atleast_1d(axs).ravel()
H = G.P[:, 1].max(); a = np.radians(az); e = np.radians(el)
for ax, i in zip(axs, sel):
    r, B = im[i]; V = G.sommets(r, B)
    c = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])   # (la caméra est du côté de c, elle regarde le golem)
    dh = np.array([np.sin(a), 0, np.cos(a)]); xs = V @ np.array([-np.cos(a), 0, np.sin(a)]); ys = V[:, 1] * np.cos(e) - (V @ dh) * np.sin(e); dep = V @ c
    T3 = G.I; w3 = V[T3]; nrm = np.cross(w3[:, 1] - w3[:, 0], w3[:, 2] - w3[:, 0]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    lum = 0.4 + 0.6 * np.clip(nrm @ (c * 0.8 + np.array([0, 0.6, 0])), 0, 1); col = PAL[G.os[T3[:, 0]] % len(PAL)] * lum[:, None]; o = np.argsort(dep[T3].mean(1)); face = nrm @ c > 0
    ax.add_collection(PolyCollection(np.stack([xs, ys], 1)[T3][o][face[o]], facecolors=np.clip(col[o][face[o]], 0, 1), edgecolors='none', antialiaseds=False))
    ax.set_xlim(-H * 0.95, H * 0.95); ax.set_ylim(-H * 0.25, H * 1.45); ax.set_aspect('equal'); ax.axis('off'); ax.plot([-H, H], [0, 0], color='#666', lw=0.7, zorder=0)
    ax.text(-H * 0.9, H * 1.32, '%s %.2f s' % (cn, T * i / (n - 1)), fontsize=8)
for ax in axs[len(sel):]: ax.axis('off')
plt.subplots_adjust(0, 0, 1, 1, 0.02, 0.02); plt.savefig('%s/ap_%s.jpg' % (G.dos, cn), facecolor='#d9d6cf'); print('ok', cn)
