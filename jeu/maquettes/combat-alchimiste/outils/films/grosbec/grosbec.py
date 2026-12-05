# GROSBEC FILMÉ, REFAIT (6 déc., 0 h 20) — Romain : « dès qu'il fait un truc, il recule, et après, hop, il se retéléporte en gros » ;
# « sa qualité est bizarre, elle est floue, une couleur bizarre, ses mouvements sont comme ralentis bizarrement ».
# Les causes : (1) chaque vidéo a son cadrage (dans « attente », il est plus gros, les pieds hors de l'image) et films.py calait
# chaque film sur la hauteur de sa première image → sa taille sautait ; (2) ses images avaient été trop réduites (170 points de haut
# pour 300 à l'écran) ; (3) le calage des couleurs le faisait virer au violet ; (4) trop peu d'images, fondues l'une dans l'autre.
# Ici, à la place de films.py pour lui seul :
#   - chaque vidéo est comparée à l'image de départ (vue-face.png, la même pour toutes) par le haut du corps : la bonne échelle, les
#     bons pieds, quel que soit le cadrage ;
#   - 270 points de haut ; les couleurs de la vidéo, sans calage (seulement la lumière de nuit, celle des golems) ;
#   - les images sont choisies là où ça bouge (pas de temps mort), une douzaine par seconde de jeu, nettes, sans fondu ;
#   - une planche par geste (images/golems/gb-<geste>.webp) : le téléphone n'ouvre que celle qui joue.
# L'attente n'est plus la vidéo (pieds coupés) : Grosbec y est animé à partir de son image de départ (outils/golems/golems_ici.py,
# grosbec() → la planche a-grosbec.webp, comme les golems animés ici).
# Sortie : sortie/grosbec-gestes.json (lu par construire-combat.py) et images/golems/gb-*.webp.
# usage : python3 grosbec.py      (depuis ce dossier)
import json, cv2, numpy as np, sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', '..', 'golems'))
from anime import detourer, nuit
from planches import premul_resize, ranger, SORTIE
from PIL import Image
HAUT = 270.0
GESTES = dict(appel=20, salve=28, colere=24, cri=24, garde=18, touche=14, defaite=18)   # le nombre d'images de chaque geste

def profil(a):
    ys, xs = np.where(a > 128); y0 = ys.min(); L = []
    for y in range(y0, ys.max() + 1):
        r = np.where(a[y] > 128)[0]; L.append((r.min(), r.max()) if len(r) else (0, 0))
    return y0, np.array(L, np.float32)

ref = cv2.imread(os.path.join(ICI, 'vue-face.png')); _, a_ref = detourer(ref); y0r, Pr = profil(a_ref); Hr = len(Pr)
cxr = (Pr[:int(Hr * 0.3), 0] + Pr[:int(Hr * 0.3), 1]).mean() / 2
ysr, xsr = np.where(a_ref > 128); basr = xsr[ysr > ysr.max() - Hr * 0.05]; pxr = (basr.min() + basr.max()) / 2
print('image de départ : sommet', y0r, 'pieds', ysr.max(), 'milieu des pieds', pxr)
DBG = os.path.join(ICI, 'sortie', 'controle'); os.makedirs(DBG, exist_ok=True); donnees = {}
for nom, n in GESTES.items():
    cap = cv2.VideoCapture(os.path.join(ICI, nom + '.mp4')); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    hh, ww = fr[0].shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    rampe = np.clip(np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, hh - 1 - yy)) / (0.02 * ww), 0, 1)   # ce qui touche le bord s'efface
    # le cadrage de cette vidéo : sa première image contre l'image de départ
    _, a0 = detourer(fr[0]); y0, P = profil(a0); best = None
    for s in np.arange(0.70, 1.30, 0.002):
        m = int(Hr * 0.55); yv = (np.arange(m) * s).astype(int); ok2 = yv < len(P)
        if ok2.sum() < m * 0.9: continue
        e = np.median(np.abs((Pr[:m, 1] - Pr[:m, 0])[ok2] * s - (P[yv[ok2], 1] - P[yv[ok2], 0]))) / s
        if best is None or e < best[0]: best = (e, s)
    s = best[1]; m = max(20, min(len(P), int(Hr * 0.3 * s))); cx = (P[:m, 0] + P[:m, 1]).mean() / 2
    PX, PY = cx + (pxr - cxr) * s, y0 + (Hr - 1) * s; k = HAUT / ((Hr - 1) * s)
    # les images gardées : réparties selon le mouvement (là où il bouge beaucoup, plus d'images ; pas de temps mort)
    g = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (104, 139)).astype(np.float32) for f in fr]
    d = np.array([np.abs(g[i + 1] - g[i]).mean() for i in range(len(g) - 1)]); d = d + 0.3 * d.mean(); C = np.concatenate([[0], np.cumsum(d)])
    idx = sorted(set(int(np.argmin(np.abs(C - t))) for t in np.linspace(0, C[-1], n)))
    imgs = []; meta = []
    for j, i in enumerate(idx):
        c, a = detourer(fr[i]); a = (a * rampe).astype(np.uint8)
        # les lueurs (lanternes, poings rouges) bavent sur le vert : là où c'est à moitié transparent, on retire le vert qui reste
        # et on adoucit le halo (sinon : un liseré jaune-vert autour des lumières)
        f = c.astype(np.float32); al = a.astype(np.float32) / 255; mi = al < 0.9
        f[..., 1] = np.where(mi, np.minimum(f[..., 1], (f[..., 2] + f[..., 0]) / 2 + 12), f[..., 1]); c = f.astype(np.uint8)
        a = (np.where(mi, al ** 1.7, al) * 255).astype(np.uint8); ys, xs = np.where(a > 8)
        x0, y0b, x1, y1 = max(0, xs.min() - 2), max(0, ys.min() - 2), xs.max() + 3, ys.max() + 3
        cc = nuit(c[y0b:y1, x0:x1], a[y0b:y1, x0:x1], y0=y0 - y0b, y1=PY - y0b)
        im = premul_resize(np.dstack([cc, a[y0b:y1, x0:x1]]), max(1, round((x1 - x0) * k)), max(1, round((y1 - y0b) * k)))
        imgs.append((str(j), im)); meta.append((str(j), round((x0 - PX) * k, 1), round((y0b - PY) * k, 1)))
    atl, pos = ranger(imgs, 2048 if sum(i.shape[0] * i.shape[1] for _, i in imgs) > 1.9e6 else 1024)
    f = os.path.join(SORTIE, f'gb-{nom}.webp'); Image.fromarray(cv2.cvtColor(atl, cv2.COLOR_BGRA2RGBA)).save(f, 'WEBP', quality=88, method=6)
    donnees[nom] = [pos[c] + [ox, oy] for c, ox, oy in meta]
    print(f'{nom:8s} échelle de la vidéo {s:.3f}  {len(idx)} images (de {idx[0]} à {idx[-1]})  planche {atl.shape[1]} x {atl.shape[0]}  {os.path.getsize(f) // 1024} Ko')
    row = [cv2.resize((im[..., :3] * (im[..., 3:4] / 255.0) + np.array([60, 50, 45]) * (1 - im[..., 3:4] / 255.0)).astype(np.uint8), (150, int(150 * im.shape[0] / im.shape[1]))) for _, im in imgs[::max(1, len(imgs) // 8)][:8]]
    hm = max(r.shape[0] for r in row); cv2.imwrite(os.path.join(DBG, f'v2-{nom}.jpg'), np.hstack([np.pad(r, ((hm - r.shape[0], 0), (0, 0), (0, 0)), constant_values=50) for r in row]))
json.dump(dict(haut=HAUT, films=donnees), open(os.path.join(ICI, 'sortie', 'grosbec-gestes.json'), 'w'), separators=(',', ':'))
print('ok')
