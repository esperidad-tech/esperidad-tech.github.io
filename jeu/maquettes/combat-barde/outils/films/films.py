# Des vidéos Higgsfield (fond vert uni) aux images du jeu : détourage du vert, la boucle de marche, l'attaque, la mort ;
# une planche WebP par vue + les mesures (JSON).
# usage : films.py <reglages.json> <dossier de sortie>
import sys, json, cv2, numpy as np, os
from PIL import Image
from scipy import ndimage as ndi
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
DBG = OUT + '/controle'; os.makedirs(DBG, exist_ok=True)

def lire(f):
    cap = cv2.VideoCapture(f); fr = []
    while True:
        ok, im = cap.read()
        if not ok: break
        fr.append(im)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    return fr, fps

def detourer(im, fond, doux=0):
    # doux : la poussière (mort) — au lieu de couper net à 3 points de ce qui est opaque, elle s'efface sur « doux » points
    # le vert : g - max(r, b) ; le fond en a beaucoup, le golem (crème, or, rouge, bronze) pas du tout
    f = im.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    vert = g - np.maximum(r, b)
    a = np.clip((fond * 0.62 - vert) / (fond * 0.42), 0, 1); a_vu = a.copy()
    # nettoyer : les petites taches vertes ou opaques isolées
    m = a > 0.5
    l, n = ndi.label(m); t = np.bincount(l.ravel()); t[0] = 0
    if n: m = np.isin(l, np.where(t > max(400, t.max() * 0.01))[0])
    m = ndi.binary_fill_holes(m)
    d = ndi.distance_transform_edt(~m)
    a = a * np.clip(1 - (d - 3) / doux, 0, 1) if doux else np.where(d > 3, 0, a)
    # le halo (Romain, 5 déc. : autour des lueurs, de la poussière) : là où il est à moitié transparent, la couleur vue est un mélange
    # du golem et du vert ; on retire la part du vert (la couleur du fond : la médiane des bords de l'image)
    bord = np.concatenate([f[:10].reshape(-1, 3), f[-10:].reshape(-1, 3), f[:, :10].reshape(-1, 3), f[:, -10:].reshape(-1, 3)])
    fondc = np.median(bord, axis=0); aa = a_vu[..., None]   # (la part du vert : celle qu'on voit, pas celle qu'on efface ensuite)
    pur = np.where(aa > 0.04, (f - (1 - aa) * fondc) / np.maximum(aa, 0.04), f)
    pur = np.where(aa < 0.98, pur, f).clip(0, 255); b, g, r = pur[..., 0], pur[..., 1], pur[..., 2]
    # le vert qui a bavé sur les bords : g ramené à max(r, b)
    g2 = np.minimum(g, np.maximum(r, b) * 1.02 + 2)
    if doux:   # la poussière (5 déc. au soir) : là où elle est légère, sa couleur se trompait (violette ou verte) ;
        # on la ramène vers un gris chaud, d'autant plus qu'elle est transparente
        w = np.clip((0.98 - a_vu) / 0.6, 0, 1)
        v = (r + b) / 2
        b, g2, r = b * (1 - w) + v * 0.9 * w, g2 * (1 - w) + v * 0.97 * w, r * (1 - w) + v * 1.06 * w
    out = np.dstack([b, g2, r]).clip(0, 255).astype(np.uint8)
    return out, (a * 255).astype(np.uint8)

def nuit(rgb, a, k):
    # la lumière du temple, la nuit : plus sombre, un peu bleutée ; le dessus (la lune) un peu plus clair que le dessous
    f = rgb.astype(np.float32) / 255
    h = f.shape[0]; ys = np.where(a.max(1) > 20)[0]
    y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, h)
    t = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    lum = k['haut'] * (1 - t) + k['bas'] * t
    f = f ** k['gamma'] * lum * np.array(k['teinte'])[None, None, ::-1]
    return (f.clip(0, 1) * 255).astype(np.uint8)

def boucle(fr, alph):
    # la période de la marche : l'écart entre une image et celle P plus loin, en moyenne, le plus petit
    small = [cv2.resize(np.dstack([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), a]), (96, 96), interpolation=cv2.INTER_AREA).astype(np.float32) for f, a in zip(fr, alph)]
    n = len(small); best = None
    for P in range(10, min(60, n // 2)):
        e = np.mean([np.abs(small[i] - small[i + P]).mean() for i in range(4, n - P - 4)])
        if best is None or e < best[0]: best = (e, P)
    P = best[1]
    # le meilleur départ : celui dont l'image P plus loin lui ressemble le plus
    i0 = min(range(4, n - P - 1), key=lambda i: np.abs(small[i] - small[i + P]).mean())
    return i0, P

def stats(rgbs, alphs):
    # les couleurs du golem (en Lab) : moyenne et écart, sur ce qui est opaque
    px = np.concatenate([cv2.cvtColor(c, cv2.COLOR_BGR2LAB).reshape(-1, 3)[a.reshape(-1) > 200] for c, a in zip(rgbs, alphs)]).astype(np.float32)
    return px.mean(0), px.std(0) + 1e-3
def caler(rgb, st, ref):
    # les couleurs d'une vidéo ramenées à celles de l'image peinte (les vidéos dérivent un peu vers le gris bleu)
    lab = cv2.cvtColor(rgb, cv2.COLOR_BGR2LAB).astype(np.float32)
    lab = (lab - st[0]) / st[1] * ref[1] + ref[0]
    return cv2.cvtColor(lab.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

vues = {}
for vue, V in R['vues'].items():
    REF = None
    if V.get('ref'):
        im = cv2.imread(V['ref']); bord = np.concatenate([im[:12].reshape(-1, 3), im[:, :12].reshape(-1, 3)]).astype(np.float32)
        fd = float(np.median(bord[:, 1] - np.maximum(bord[:, 0], bord[:, 2]))); c, a = detourer(im, fd); REF = stats([c], [a])
    anims = {}
    for nom, A in V['films'].items():
        fr, fps = lire(A['video'])
        fond = None
        if fond is None:
            bord = np.concatenate([fr[0][:12].reshape(-1, 3), fr[0][:, :12].reshape(-1, 3), fr[0][:, -12:].reshape(-1, 3)]).astype(np.float32)
            fond = float(np.median(bord[:, 1] - np.maximum(bord[:, 0], bord[:, 2])))
        res = [detourer(f, fond, A.get('doux', 0)) for f in fr]
        rgb = [r[0] for r in res]; alph = [r[1] for r in res]
        # le bord de la vidéo (Romain, 16 h 46 : « on voit le bord des écrans ») : ce qui le touche s'efface en douceur
        hh, ww = alph[0].shape; bd = A.get('bord', 0.02) * ww
        yy, xx = np.mgrid[0:hh, 0:ww]; rampe = np.clip(np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, hh - 1 - yy)) / max(1, bd), 0, 1)
        alph = [(a * rampe).astype(np.uint8) for a in alph]
        # chaque vidéo calée sur SA première image (toutes partent de la même image de départ, mais pas forcément au même cadrage :
        # les vidéos « avec de la marge » de 16 h 50 montrent le golem plus petit) : les pieds et la hauteur
        a0 = alph[0]; ys, xs = np.where(a0 > 128); yb = ys.max(); bas = xs[ys > yb - (yb - ys.min()) * 0.05]
        cal = dict(px=(bas.min() + bas.max()) / 2, py=yb, haut=yb - ys.min())
        if A['type'] == 'boucle':   # (de : ne chercher la boucle qu'après cette image — les vidéos où il se tourne d'abord vers nous)
            d0 = A.get('de', 0); i0, P = boucle(rgb[d0:], alph[d0:]); i0 += d0; idx = [i0 + round(j * P / A['n']) for j in range(A['n'])]
            print(vue, nom, 'boucle', i0, P, 'images', len(fr), 'fond', round(fond))
        else:
            k0, k1 = A.get('de', 0), A.get('a', len(fr) - 1)
            # sauf : des images à sauter (le mortier : l'éclair du tir couvre toute la vidéo ; le jeu fait son propre éclair)
            s0, s1 = A.get('sauf', [-1, -2]); ok = [i for i in range(k0, k1 + 1) if not s0 <= i <= s1]
            idx = [ok[round(j * (len(ok) - 1) / (A['n'] - 1))] for j in range(A['n'])]
            print(vue, nom, 'film', k0, k1, 'images', len(fr), 'fond', round(fond))
        coup = None
        if A['type'] == 'attaque':   # l'image du coup : celle où il est le plus loin de sa pose de départ
            def boite(a):
                ys, xs = np.where(a > 128); return np.array([xs.min(), ys.min(), xs.max(), ys.max()]) if len(xs) else np.zeros(4)
            b0 = boite(alph[idx[0]]); coup = int(np.argmax([np.abs(boite(alph[i]) - b0).sum() for i in idx]))
            print('   le coup : image', coup, 'sur', len(idx))
        sr, sa = [rgb[i] for i in idx], [alph[i] for i in idx]
        # (les couleurs mesurées sur la 1ʳᵉ image seulement — le golem entier : sur une mort pleine de poussière grise, l'écart des
        #  couleurs est tout petit, et le diviser rendait la poussière verte ou violette ; même réglage pour toutes les images)
        if REF is not None: st = stats(sr[:1], sa[:1]); st = (st[0], np.clip(st[1], REF[1] / 1.4, REF[1] / 0.7)); sr = [caler(c, st, REF) for c in sr]
        anims[nom] = dict(rgb=sr, a=sa, idx=idx, fps=fps, total=len(fr), coup=coup, cal=cal)
    # le point posé au sol : le bas du golem sur la 1ʳᵉ image de la marche (c'est l'image de départ de toutes les vidéos)
    a0 = anims[V['repos']]['a'][0]; ys, xs = np.where(a0 > 128); yb = ys.max(); bas = xs[ys > yb - (yb - ys.min()) * 0.05]
    px, py = (bas.min() + bas.max()) / 2, yb; haut = yb - ys.min()
    k = V['haut'] / haut
    vues[vue] = dict(anims=anims, px=px, py=py, k=k, haut=haut)

# les planches : une par vue ; chaque image recadrée sur ce qui est opaque, à l'échelle k, avec la lumière de nuit
donnees = {}
for vue, Vd in vues.items():
    imgs = []; meta = {}
    for nom, A in Vd['anims'].items():
        meta[nom] = []; C = A['cal']; k = R['vues'][vue]['haut'] / C['haut']; PX, PY = C['px'], C['py']
        for j, (rgb, a) in enumerate(zip(A['rgb'], A['a'])):
            ys, xs = np.where(a > 8)
            if len(xs) == 0: meta[nom].append(None); continue
            x0, y0, x1, y1 = max(0, xs.min() - 2), max(0, ys.min() - 2), xs.max() + 3, ys.max() + 3
            c = nuit(rgb[y0:y1, x0:x1], a[y0:y1, x0:x1], R['nuit'])
            im = np.dstack([c, a[y0:y1, x0:x1]])
            w, h = max(1, round((x1 - x0) * k)), max(1, round((y1 - y0) * k))
            im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
            cle = f'{nom}{j}'; imgs.append((cle, im))
            meta[nom].append([cle, round((x0 - PX) * k, 1), round((y0 - PY) * k, 1)])
    # rangement en étagères (largeur 2048)
    imgs.sort(key=lambda t: -t[1].shape[0]); X = Y = hr = 0; pos = {}
    for cle, im in imgs:
        h, w = im.shape[:2]
        if X + w + 2 > 2048: X = 0; Y += hr + 2; hr = 0
        pos[cle] = [X, Y, w, h]; X += w + 2; hr = max(hr, h)
    H = Y + hr; atl = np.zeros((H, 2048, 4), np.uint8)
    for cle, im in imgs: x, y, w, h = pos[cle]; atl[y:y + h, x:x + w] = im
    used = max(p[0] + p[2] for p in pos.values()); atl = atl[:, :used]
    f = f'{OUT}/{R["nom"]}-{vue}.webp'
    Image.fromarray(cv2.cvtColor(atl, cv2.COLOR_BGRA2RGBA)).save(f, 'WEBP', quality=84, method=6)
    donnees[vue] = {'haut': R['vues'][vue]['haut'], 'films': {nom: [None if m is None else pos[m[0]] + m[1:] for m in L] for nom, L in meta.items()},
                    'coup': {nom: A['coup'] for nom, A in Vd['anims'].items() if A['coup'] is not None}}
    print(vue, 'planche', atl.shape[1], 'x', atl.shape[0], round(os.path.getsize(f) / 1024), 'Ko', 'échelle', round(k, 3))
    # contrôle : quelques images sur gris
    for nom, A in Vd['anims'].items():
        n = len(A['rgb']); sel = list(range(0, n, max(1, n // 8)))[:8]
        row = []
        for j in sel:
            a = A['a'][j][..., None] / 255.0; c = nuit(A['rgb'][j], A['a'][j], R['nuit']).astype(np.float32)
            v = (c * a + np.array([60, 50, 45]) * (1 - a)).astype(np.uint8); row.append(cv2.resize(v, (240, int(240 * v.shape[0] / v.shape[1]))))
        cv2.imwrite(f'{DBG}/{vue}-{nom}.jpg', np.hstack(row), [cv2.IMWRITE_JPEG_QUALITY, 82])
json.dump(donnees, open(f'{OUT}/{R["nom"]}.json', 'w'), separators=(',', ':'))
print('ok')
