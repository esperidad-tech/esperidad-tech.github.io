# vues.py <dossier> [couleurs.npy] : profil (vu de +x, l'avant à gauche… non : z vers la droite), face (vu de +z), dessus — avec une grille tous les 0,1
import sys, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
dos = sys.argv[1]; P = np.load(dos + '/P.npy'); I = np.load(dos + '/I.npy'); lab = np.load(sys.argv[2]) if len(sys.argv) > 2 else None
PAL = np.array([[.75,.73,.8],[.95,.6,.45],[.55,.75,.95],[.95,.8,.4],[.5,.9,.7],[.9,.5,.8],[.6,.6,.95],[.95,.95,.5],[.5,.95,.95],[.95,.5,.5],[.6,.9,.4],[.8,.7,.5],[.7,.5,.9],[.4,.7,.6],[.9,.7,.7],[.6,.8,.8],[.85,.85,.85],[.7,.9,.9],[.9,.9,.7],[.5,.6,.8]])
def vue(ax, a, b, prof, signe, titre):
    # a, b : les axes à l'écran (indices), prof : l'axe de profondeur ; signe : +1 = on regarde depuis le + de cet axe
    T = I; p2 = np.stack([P[:, a], P[:, b]], 1)[T]; d = P[:, prof][T].mean(1) * signe; o = np.argsort(d)
    v3 = P[T]; n = np.cross(v3[:, 1] - v3[:, 0], v3[:, 2] - v3[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    lum = 0.45 + 0.55 * np.clip(n[:, prof] * signe, 0, 1); col = (PAL[lab[T[:, 0]] % len(PAL)] if lab is not None else np.array([.78, .76, .82])) * lum[:, None]; vis = n[:, prof] * signe > 0
    ax.add_collection(PolyCollection(p2[o][vis[o]], facecolors=np.clip(col[o][vis[o]], 0, 1), edgecolors='none', antialiaseds=False))
    lo = np.floor(P.min(0) * 10) / 10; hi = np.ceil(P.max(0) * 10) / 10; ax.set_xlim(lo[a] - .02, hi[a] + .02); ax.set_ylim(lo[b] - .02, hi[b] + .02); ax.set_aspect('equal')
    ax.set_xticks(np.arange(lo[a], hi[a] + .01, .1)); ax.set_yticks(np.arange(lo[b], hi[b] + .01, .1)); ax.grid(True, color='#333', lw=0.4, alpha=0.6); ax.tick_params(labelsize=6); ax.set_title(titre, fontsize=8)
fig, axs = plt.subplots(1, 3, figsize=(15, 6), dpi=110)
vue(axs[0], 2, 1, 0, 1, 'profil (vu de +x) : z →, y ↑'); vue(axs[1], 0, 1, 2, 1, 'face (vu de +z) : x →, y ↑'); vue(axs[2], 0, 2, 1, 1, 'dessus : x →, z ↑')
plt.tight_layout(); plt.savefig(dos + '/vues.jpg', facecolor='#d9d6cf'); print('ok')
