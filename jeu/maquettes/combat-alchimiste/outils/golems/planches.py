# LES PLANCHES DES GOLEMS DU COMBAT DE L'ALCHIMISTE (5 déc. au soir)
# Romain (22 h 43) : « vu qu'on a plus de crédit sur Higgsfield, c'est toi qui vas te retaper tous les golems… en version animée ».
#
# Deux sources, une seule sortie :
#   1. les golems DÉJÀ FILMÉS par Higgsfield pour le combat du Barde (combat-barde/src/films-data.js + images/golems/*-face.webp) :
#      repris tels quels, seulement ramenés à la taille de ce combat-ci (ici les golems sont petits : des planches 3 à 4 fois plus
#      légères en mémoire — les téléphones) ;
#   2. les golems ANIMÉS ICI à partir de leur image Higgsfield (outils/golems/anime.py → outils/golems/sortie/<nom>.npz).
# Sortie : images/golems/a-<type>.webp (une planche par type) et films-alchimiste.js (GFILMS : les mesures).
#   GFILMS[type] = { img, haut, sens, coup: { film: n° de l'image du coup }, films: { nom: [[sx, sy, w, h, ox, oy], …] } }
#   (ox, oy : le coin de l'image par rapport au point posé au sol, en points de la planche ; haut : la hauteur du golem debout)
# usage : python3 outils/golems/planches.py            (depuis combat-alchimiste/ ; relancé par construire-combat.py)
import os, sys, json, glob, cv2, numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.normpath(os.path.join(ICI, '..', '..'))
BARDE = os.path.normpath(os.path.join(RAC, '..', 'combat-barde'))
SORTIE = os.path.join(RAC, 'images', 'golems'); os.makedirs(SORTIE, exist_ok=True)

# la hauteur de chaque golem dans le jeu (points du jeu : TYPES[t].h, golems-alchimiste.js) ; la planche : 3 fois plus (netteté sur
# un téléphone à l'échelle 2, et de la marge pour une tablette)
H_JEU = dict(rapide=32, bouclier=45, lourd=58, cracheur=50, berserker=40, souffleur=45, chevalier=60, porteur=48, colosse=88,
             glouton=84, frileux=86, singe=80, sauteur=84)
NET = 2.7

# 1. repris du Barde : type d'ici → (golem du Barde, {suffixe du film: vue}, sens de l'image)
REPRIS = dict(
    rapide=('rodeur', {'': 'face'}, 1),
    bouclier=('porte-dalle', {'': 'face', '-sans': 'sans'}, -1),
    lourd=('colosse', {'': 'face'}, 1),
    cracheur=('mortier', {'': 'face'}, 1),
    berserker=('belier', {'': 'face'}, 1),
    chevalier=('cuirasse', {'': 'face', '=': 'boule'}, 1),     # ('=' : tous les films de cette vue, sous leur nom — sa boule)
)
FILMS_GARDES = ('marche', 'attaque')   # (la mort : ici, un golem détruit éclate ou s'envole ; pas de film)


def premul_resize(im, w, h):
    # réduire une image avec transparence sans frange sombre : couleurs multipliées par l'opacité, réduites, puis divisées
    f = im.astype(np.float32); a = f[..., 3:4] / 255.0; f[..., :3] *= a
    f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA if w < im.shape[1] else cv2.INTER_LINEAR)
    a = np.maximum(f[..., 3:4] / 255.0, 1e-4); f[..., :3] = np.where(f[..., 3:4] > 0.5, f[..., :3] / a, 0)
    return f.clip(0, 255).astype(np.uint8)


def ranger(imgs, large=None):
    # (large : 1024, ou 2048 quand il y a beaucoup d'images — jamais plus de 4096 de haut : la limite des vieux téléphones)
    if large is None: large = 1024 if sum(im.shape[0] * im.shape[1] for _, im in imgs) < 2.4e6 else 2048
    # rangement en étagères ; imgs : [(clé, image BGRA)] → planche, {clé: [x, y, w, h]}
    ordre = sorted(imgs, key=lambda t: -t[1].shape[0]); X = Y = hr = 0; pos = {}
    for cle, im in ordre:
        h, w = im.shape[:2]
        if X + w + 2 > large: X = 0; Y += hr + 2; hr = 0
        pos[cle] = [X, Y, w, h]; X += w + 2; hr = max(hr, h)
    H = Y + hr; atl = np.zeros((H, large, 4), np.uint8)
    for cle, im in ordre: x, y, w, h = pos[cle]; atl[y:y + h, x:x + w] = im
    used = max(p[0] + p[2] for p in pos.values()); return atl[:, :used], pos


def ecrire(type_, haut, sens, films, coup, extra=None):
    # films : {nom: [(image BGRA, ox, oy) ou None]} → la planche + les mesures
    imgs = []; meta = {}
    for nom, L in films.items():
        meta[nom] = []
        for j, t in enumerate(L):
            if t is None: meta[nom].append(None); continue
            im, ox, oy = t; a = im[..., 3]; ys, xs = np.where(a > 6)
            if len(xs) == 0: meta[nom].append(None); continue
            x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1    # recadrée sur ce qui est opaque
            cle = f'{nom}/{j}'; imgs.append((cle, im[y0:y1, x0:x1])); meta[nom].append((cle, round(ox + x0, 1), round(oy + y0, 1)))
    atl, pos = ranger(imgs)
    f = os.path.join(SORTIE, f'a-{type_}.webp')
    Image.fromarray(cv2.cvtColor(atl, cv2.COLOR_BGRA2RGBA)).save(f, 'WEBP', quality=86, method=6)
    d = dict(img=f'a-{type_}.webp', haut=round(haut, 1), sens=sens, coup=coup,
             films={nom: [None if m is None else pos[m[0]] + [m[1], m[2]] for m in L] for nom, L in meta.items()})
    if extra: d.update(extra)
    print(f'  {type_:10s} planche {atl.shape[1]} x {atl.shape[0]}  {os.path.getsize(f) // 1024} Ko  ' + ' '.join(f'{n}:{len(L)}' for n, L in meta.items()))
    return d


def repris():
    t = open(os.path.join(BARDE, 'src', 'films-data.js'), encoding='utf8').read()
    FB = json.loads(t[t.index('{'):t.rindex('}') + 1]); out = {}
    for type_, (nom, vues, sens) in REPRIS.items():
        haut = H_JEU[type_] * NET; films = {}; coup = {}
        for suf, vue in vues.items():
            V = FB[nom][vue]; atl = cv2.imread(os.path.join(BARDE, 'images', 'golems', f'{nom}-{vue}.webp'), cv2.IMREAD_UNCHANGED)
            assert atl is not None and atl.shape[2] == 4, (nom, vue)
            k = haut / V['haut']
            for film in (list(V['films']) if suf == '=' else FILMS_GARDES):
                if film not in V['films']: continue
                L = []
                for r in V['films'][film]:
                    if r is None: L.append(None); continue
                    sx, sy, w, h, ox, oy = r; im = atl[sy:sy + h, sx:sx + w]
                    L.append((premul_resize(im, max(1, round(w * k)), max(1, round(h * k))), ox * k, oy * k))
                nomf = film if suf == '=' else film + suf; films[nomf] = L
                if film in V.get('coup', {}): coup[nomf] = V['coup'][film]
        out[type_] = ecrire(type_, haut, sens, films, coup)
    return out


def animes():
    # 2. les golems animés ici (anime.py) : sortie/<type>.npz = { 'meta': json, '<film>/<j>': image BGRA à la taille de la planche }
    out = {}
    for f in sorted(glob.glob(os.path.join(ICI, 'sortie', '*.npz'))):
        z = np.load(f, allow_pickle=False); meta = json.loads(str(z['meta'])); type_ = meta['type']
        films = {nom: [(z[f'{nom}/{j}'], ox, oy) for j, (ox, oy) in enumerate(L)] for nom, L in meta['films'].items()}
        ex = dict(meta.get('extra') or {}); alias = ex.pop('alias', None)
        d = out[type_] = ecrire(type_, meta['haut'], meta.get('sens', 1), films, meta.get('coup', {}), ex)
        for a, b in (alias or {}).items():        # (un film qui en reprend un autre : le Sauteur « marche » en sautant)
            d['films'][a] = d['films'][b]
            if b in d['coup']: d['coup'][a] = d['coup'][b]
    return out


if __name__ == '__main__':
    print('repris du combat du Barde :'); G = repris()
    print('animés ici :'); G.update(animes())
    # (les images de travail — sortie/*.npz, 15 Mo — ne sont pas dans le dépôt : sans elles, on garde les planches déjà faites)
    anc = os.path.join(RAC, 'films-alchimiste.js')
    if os.path.exists(anc):
        t = open(anc, encoding='utf8').read(); V = json.loads(t[t.index('{'):t.rindex('}') + 1])
        for type_, d in V.items():
            if type_ not in G and os.path.exists(os.path.join(SORTIE, d['img'])): G[type_] = d; print(f'  {type_:10s} planche gardée telle quelle (pas de sortie/{type_}.npz : relancer golems_ici.py pour la refaire)')
    js = ("// (fabriqué par outils/golems/planches.py : les images des golems animés de ce combat ; ne pas modifier à la main)\n"
          "const GFILMS = " + json.dumps(G, separators=(',', ':')) + ";\n")
    open(os.path.join(RAC, 'films-alchimiste.js'), 'w', encoding='utf8').write(js)
    tot = sum(os.path.getsize(os.path.join(SORTIE, d['img'])) for d in G.values())
    print(f'{len(G)} golems, {tot // 1024} Ko de planches, films-alchimiste.js {len(js) // 1024} Ko')
