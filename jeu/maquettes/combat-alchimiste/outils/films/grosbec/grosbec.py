# GROSBEC FILMÉ, REFAIT (6 déc.) — Romain, 0 h 17 : « dès qu'il fait un truc, il recule, et après, hop, il se retéléporte en gros » ;
# « sa qualité est bizarre, floue, une couleur bizarre, ses mouvements comme ralentis ». Puis, 9 h 33 : « encore des soucis avec
# Grosbec qui est pas de très bonne qualité. J'aime bien les animations qu'il fait… quand il fait ses animations, il se déplace ».
# Ce que fait cet outil (à la place de films.py, pour Grosbec seul) :
#   1. LE CADRAGE : chaque vidéo est comparée à l'image de départ (vue-face.png, la même pour toutes) par le haut du corps : la bonne
#      échelle, les bons pieds, quel que soit le cadrage de la vidéo.
#   2. IL RESTE À SA PLACE : dans ses vidéos, Grosbec bouge vraiment (il s'accroupit pour sa garde, il se penche vers nous pour crier,
#      il recule quand il est touché) et la vidéo lui coupe parfois les pieds, ou finit un peu plus près qu'elle n'a commencé.
#      Selon le geste (ANCRE) : « fixe » (ses pieds ne bougent pas dans la vidéo : appel, colère, défaite) ; « pieds » (à chaque image,
#      le bas de son corps est reposé sur le sol, et il est un peu réduit quand la vidéo le grossit : cri, garde, touché) ; « fin »
#      (la salve : après le coup de pied, la vidéo est recalée sur sa dernière image).
#   3. LA QUALITÉ : 360 points de haut (autant que le jeu en affiche sur un téléphone), un peu d'accentuation (la vidéo est plus douce
#      que l'image), les couleurs de la vidéo, la lumière de Grosbec (LUMIERE), les halos verts retirés, WebP 92.
#   4. LES IMAGES : choisies là où ça bouge, 14 à 28 par geste, nettes, sans fondu ; une planche par geste (gb-<geste>.webp).
# L'attente : animée à partir de l'image de départ (outils/golems/golems_ici.py, grosbec() → a-grosbec.webp), mêmes mesures.
# Sortie : sortie/grosbec-gestes.json (lu par construire-combat.py) et images/golems/gb-*.webp.
# usage : python3 grosbec.py      (depuis ce dossier)
import json, cv2, numpy as np, sys, os
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', '..', 'golems'))
from anime import detourer, nuit
from planches import premul_resize, ranger, SORTIE
from PIL import Image
HAUT = 360.0
LUMIERE = dict(haut=0.97, bas=0.8, gamma=1.05, teinte=[0.93, 0.95, 1.0])   # (la même dans golems_ici.py)
GESTES = dict(appel=20, salve=28, colere=24, cri=24, garde=18, touche=14, defaite=18)   # le nombre d'images de chaque geste
ANCRE = dict(appel='fixe', colere='fixe', defaite='fixe', salve='fin', cri='pieds', garde='pieds', touche='pieds')
REDUIT = dict(cri=0.08, garde=0.06)      # de combien le réduire quand la vidéo le grossit jusqu'à lui couper les pieds

def profil(a):
    ys, xs = np.where(a > 128); y0 = ys.min(); L = []
    for y in range(y0, ys.max() + 1):
        r = np.where(a[y] > 128)[0]; L.append((r.min(), r.max()) if len(r) else (0, 0))
    return y0, np.array(L, np.float32)

ref = cv2.imread(os.path.join(ICI, 'vue-face.png')); _, a_ref = detourer(ref); y0r, Pr = profil(a_ref); Hr = len(Pr)
cxr = (Pr[:int(Hr * 0.3), 0] + Pr[:int(Hr * 0.3), 1]).mean() / 2
ysr, xsr = np.where(a_ref > 128); basr = xsr[ysr > ysr.max() - Hr * 0.05]; pxr = (basr.min() + basr.max()) / 2

def cadrage(a):
    # une image debout, de face, contre l'image de départ → (échelle, x du milieu des pieds, y des pieds)
    y0, P = profil(a); best = None
    for s in np.arange(0.70, 1.30, 0.002):
        m = int(Hr * 0.55); yv = (np.arange(m) * s).astype(int); ok2 = yv < len(P)
        if ok2.sum() < m * 0.9: continue
        e = np.median(np.abs((Pr[:m, 1] - Pr[:m, 0])[ok2] * s - (P[yv[ok2], 1] - P[yv[ok2], 0]))) / s
        if best is None or e < best[0]: best = (e, s)
    s = best[1]; m = max(20, min(len(P), int(Hr * 0.3 * s))); cx = (P[:m, 0] + P[:m, 1]).mean() / 2
    return s, cx + (pxr - cxr) * s, y0 + (Hr - 1) * s, best[0]

DBG = os.path.join(ICI, 'sortie', 'controle'); os.makedirs(DBG, exist_ok=True); donnees = {}
for nom, n in GESTES.items():
    cap = cv2.VideoCapture(os.path.join(ICI, nom + '.mp4')); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    N = len(fr); hh, ww = fr[0].shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]; mode = ANCRE[nom]
    # ce qui touche le bord de la vidéo s'efface en douceur… sauf en bas quand on repose ses pieds sur le sol (une coupe nette, au sol)
    bas = np.full_like(xx, 1e9, dtype=np.float32) if mode == 'pieds' else (hh - 1 - yy)
    rampe = np.clip(np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, bas)) / (0.02 * ww), 0, 1)
    cles = [detourer(f) for f in fr]                                       # (couleurs, opacité) de chaque image
    s0, PX0, PY0, e0 = cadrage(cles[0][1]); S = np.full(N, s0); PXs = np.full(N, PX0); PYs = np.full(N, PY0); note = ''
    yb = np.array([np.where(a.max(1) > 128)[0].max() for _, a in cles], np.float32)       # le bas du corps, image par image
    if mode == 'fin':
        # après le coup de pied (la poussière arrive : le bas touche le bord), on se cale sur la dernière image
        s1, PX1, PY1, e1 = cadrage(cles[-1][1]); i_s = int(np.argmax(yb >= hh - 4)) if (yb >= hh - 4).any() else N
        S[i_s:] = s1; PXs[i_s:] = PX1; PYs[i_s:] = PY1; note = f'recalé sur la fin à partir de l\'image {i_s} (échelle {s1:.3f})'
    elif mode == 'pieds':
        coupe = ndi.gaussian_filter1d((yb >= hh - 4).astype(np.float32), 3)                # 1 quand la vidéo lui coupe les pieds
        ybl = ndi.gaussian_filter1d(ndi.median_filter(yb, 5), 1.5)
        PYs = ybl + (PY0 - yb[0])                                                           # le bas du corps reste sur le sol
        S = s0 / (1 - REDUIT.get(nom, 0) * coupe); note = f'pieds reposés au sol (de {PYs.min():.0f} à {PYs.max():.0f}), réduit jusqu\'à {REDUIT.get(nom, 0) * coupe.max() * 100:.0f} %'
    # les images gardées : réparties selon le mouvement
    g = [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (104, 139)).astype(np.float32) for f in fr]
    d = np.array([np.abs(g[i + 1] - g[i]).mean() for i in range(N - 1)]); d = d + 0.3 * d.mean(); C = np.concatenate([[0], np.cumsum(d)])
    idx = sorted(set(int(np.argmin(np.abs(C - t))) for t in np.linspace(0, C[-1], n)))
    imgs = []; meta = []
    for j, i in enumerate(idx):
        c, a = cles[i]; a = (a * rampe).astype(np.uint8); k = HAUT / ((Hr - 1) * S[i])
        # les lueurs (lanternes, poings rouges) bavent sur le fond vert : un halo jaune-vert autour des lumières. Là où l'image
        # d'origine tire encore sur le vert (vert presque aussi fort que le rouge ou le bleu), ce n'est pas le corps de Grosbec
        # (son or et ses lanternes sont nettement plus rouges que verts) : on y ramène le vert sous le rouge (une lueur orangée)
        # et on rend le halo plus léger.
        o = fr[i].astype(np.float32); vert = o[..., 1] - np.maximum(o[..., 0], o[..., 2])
        # 0 : le corps ; 1 : ça tire sur le vert (et c'est vraiment teinté : un gris sombre, où les trois couleurs se valent, n'en est pas)
        halo = np.clip((vert + 24) / 20, 0, 1) * np.clip((o[..., 1] - np.minimum(o[..., 0], o[..., 2]) - 25) / 30, 0, 1)
        f = c.astype(np.float32); al = a.astype(np.float32) / 255
        f[..., 1] = f[..., 1] * (1 - halo) + np.minimum(f[..., 1], 0.42 * f[..., 2] + 0.15 * f[..., 0]) * halo; c = f.clip(0, 255).astype(np.uint8)
        a = (al * (1 - 0.55 * halo) * 255).astype(np.uint8); ys, xs = np.where(a > 8)
        x0, y0b, x1, y1 = max(0, xs.min() - 2), max(0, ys.min() - 2), min(ww, xs.max() + 3), min(hh, ys.max() + 3)
        top = PYs[i] - (Hr - 1) * S[i]
        cc = nuit(c[y0b:y1, x0:x1], a[y0b:y1, x0:x1], LUMIERE, y0=top - y0b, y1=PYs[i] - y0b)
        im = premul_resize(np.dstack([cc, a[y0b:y1, x0:x1]]), max(1, round((x1 - x0) * k)), max(1, round((y1 - y0b) * k)))
        # un peu d'accentuation (la vidéo est plus douce que l'image de départ)
        fl = cv2.GaussianBlur(im[..., :3], (0, 0), 1.0); im[..., :3] = cv2.addWeighted(im[..., :3], 1.45, fl, -0.45, 0)
        imgs.append((str(j), im)); meta.append((str(j), round((x0 - PXs[i]) * k, 1), round((y0b - PYs[i]) * k, 1)))
    atl, pos = ranger(imgs, 2048 if sum(i.shape[0] * i.shape[1] for _, i in imgs) > 1.9e6 else 1024)
    f = os.path.join(SORTIE, f'gb-{nom}.webp'); Image.fromarray(cv2.cvtColor(atl, cv2.COLOR_BGRA2RGBA)).save(f, 'WEBP', quality=92, method=6)
    donnees[nom] = [pos[c] + [ox, oy] for c, ox, oy in meta]
    print(f'{nom:8s} {mode:6s} échelle {s0:.3f}  {len(idx)} images  planche {atl.shape[1]} x {atl.shape[0]}  {os.path.getsize(f) // 1024} Ko  {note}')
json.dump(dict(haut=HAUT, films=donnees), open(os.path.join(ICI, 'sortie', 'grosbec-gestes.json'), 'w'), separators=(',', ':'))
print('ok')
