# LES PLANCHES DES GOLEMS DU COMBAT DU SAGE DANS LE TEMPLE (version 30, 5-6 décembre)
# Romain (5 déc., 23 h 33) : « tu utilises les mêmes modèles que la discussion qui fait en ce moment le combat de l'alchimiste ».
# Ce sont les golems FILMÉS par Higgsfield pour le combat du Barde (combat-barde/src/films-data.js + images/golems/*-face.webp),
# que le combat de l'Alchimiste reprend aussi (combat-alchimiste/outils/golems/planches.py : la même méthode, recopiée ici).
# Ici ils sont repris tels quels, seulement ramenés à la taille de ce combat-ci (les golems du Sage sont petits : des planches
# bien plus légères en mémoire), avec leurs trois films : la marche, l'attaque, la mort.
# Sortie : temple/images/golems/s-<type>.webp (une planche par type) et v30/films-sage.js (SFILMS : les mesures).
#   SFILMS[type] = { img, haut, sens, coup: { film: n° de l'image du coup }, films: { nom: [[sx, sy, w, h, ox, oy], …] } }
#   (ox, oy : le coin de l'image par rapport au point posé au sol, en points de la planche ; haut : la hauteur du golem debout)
# usage : python3 v30/planches.py     (depuis combat-sage/ ; relancé par build30_part.py : les planches du Barde changent souvent)
import os, json, cv2, numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.normpath(os.path.join(ICI, '..'))
BARDE = os.path.normpath(os.path.join(RAC, '..', 'combat-barde'))
SORTIE = os.path.join(RAC, 'temple', 'images', 'golems'); os.makedirs(SORTIE, exist_ok=True)

# la hauteur de chaque golem dans le jeu (unités du jeu, à la profondeur des amis : GOLEM[t].H, v30/golems.js) ; la planche : NET fois
# plus (netteté sur un téléphone et une tablette, avec de la marge pour ceux du premier plan)
H_JEU = dict(cogneur=74, coureur=46, brute=58, costaud=96, lanceur=70, dalle=68)
NET = 2.1

# type d'ici → (golem du Barde, {suffixe du film: vue}, sens de l'image)
REPRIS = dict(
    cogneur=('faucheur', {'': 'face'}, 1),
    coureur=('rodeur', {'': 'face'}, 1),
    brute=('belier', {'': 'face'}, 1),
    costaud=('colosse', {'': 'face'}, 1),
    lanceur=('mortier', {'': 'face'}, 1),
    dalle=('porte-dalle', {'': 'face', '-sans': 'sans'}, -1),
)
FILMS_GARDES = ('marche', 'attaque', 'mort')


def premul_resize(im, w, h):
    # réduire une image avec transparence sans frange sombre : couleurs multipliées par l'opacité, réduites, puis divisées
    f = im.astype(np.float32); a = f[..., 3:4] / 255.0; f[..., :3] *= a
    f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA if w < im.shape[1] else cv2.INTER_LINEAR)
    a = np.maximum(f[..., 3:4] / 255.0, 1e-4); f[..., :3] = np.where(f[..., 3:4] > 0.5, f[..., :3] / a, 0)
    return f.clip(0, 255).astype(np.uint8)


def ranger(imgs, large=1024):
    # rangement en étagères ; imgs : [(clé, image BGRA)] → planche, {clé: [x, y, w, h]}
    ordre = sorted(imgs, key=lambda t: -t[1].shape[0]); X = Y = hr = 0; pos = {}
    for cle, im in ordre:
        h, w = im.shape[:2]
        if X + w + 2 > large: X = 0; Y += hr + 2; hr = 0
        pos[cle] = [X, Y, w, h]; X += w + 2; hr = max(hr, h)
    H = Y + hr; atl = np.zeros((H, large, 4), np.uint8)
    for cle, im in ordre: x, y, w, h = pos[cle]; atl[y:y + h, x:x + w] = im
    used = max(p[0] + p[2] for p in pos.values()); return atl[:, :used], pos


def ecrire(type_, haut, sens, films, coup):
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
    f = os.path.join(SORTIE, f's-{type_}.webp')
    Image.fromarray(cv2.cvtColor(atl, cv2.COLOR_BGRA2RGBA)).save(f, 'WEBP', quality=86, method=6)
    d = dict(img=f's-{type_}.webp', haut=round(haut, 1), sens=sens, coup=coup,
             films={nom: [None if m is None else pos[m[0]] + [m[1], m[2]] for m in L] for nom, L in meta.items()})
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
            k = haut / FB[nom]['face']['haut']      # (la vue « sans » garde l'échelle de la vue de face : c'est le même golem)
            for film in FILMS_GARDES:
                if film not in V['films']: continue
                L = []
                for r in V['films'][film]:
                    if r is None: L.append(None); continue
                    sx, sy, w, h, ox, oy = r; im = atl[sy:sy + h, sx:sx + w]
                    L.append((premul_resize(im, max(1, round(w * k)), max(1, round(h * k))), ox * k, oy * k))
                films[film + suf] = L
                if film in V.get('coup', {}): coup[film + suf] = V['coup'][film]
        out[type_] = ecrire(type_, haut, sens, films, coup)
    return out


if __name__ == '__main__':
    print('golems repris du combat du Barde :'); G = repris()
    js = ("// (fabriqué par v30/planches.py : les images des golems filmés de ce combat ; ne pas modifier à la main)\n"
          "const SFILMS = " + json.dumps(G, separators=(',', ':')) + ";\n")
    open(os.path.join(ICI, 'films-sage.js'), 'w', encoding='utf8').write(js)
    tot = sum(os.path.getsize(os.path.join(SORTIE, d['img'])) for d in G.values())
    print(f'{len(G)} golems, {tot // 1024} Ko de planches, films-sage.js {len(js) // 1024} Ko')
