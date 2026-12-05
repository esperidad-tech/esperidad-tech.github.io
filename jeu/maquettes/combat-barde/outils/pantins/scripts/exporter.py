# Exporte les pantins découpés (rigs) pour le jeu : une planche WebP par pantin (tous ses morceaux) + leurs mesures en JS.
# usage : exporter.py S DEST_IMAGES DEST_JS
import sys, json, cv2, numpy as np, os
from PIL import Image
S, DI, DJ = sys.argv[1], sys.argv[2], sys.argv[3]
R0 = f'{S}/barde2d/rigs'
os.makedirs(f'{DI}/golems', exist_ok=True)
# taille voulue en hauteur du golem dans la planche (px) : assez pour un grand écran (finesse 2), pas plus
PANTINS = {
  'rodeur':   dict(haut=450, sens=1),
  'faucheur': dict(haut=780, sens=0),
  'porte-dalle': dict(haut=630, sens=0, extra={'dalle': 'porte-dalle/dalle.png'}),
  'porte-dalle-nu': dict(haut=630, sens=0),
  'mortier':  dict(haut=700, sens=-1),
  'belier':   dict(haut=570, sens=1),
  'cuirasse': dict(haut=720, sens=1, extra={'boule': 'cuirasse/boule.png'}),
  'colosse':  dict(haut=1000, sens=0),
}
def charger(nom):
    R = json.load(open(f'{R0}/{nom}/rig.json'))
    ims = {m['nom']: cv2.imread(f'{R0}/{nom}/{m["nom"]}.png', cv2.IMREAD_UNCHANGED) for m in R['morceaux']}
    return R, ims
def boite_totale(R, ims):
    x0 = y0 = 1e9; x1 = y1 = -1e9
    for m in R['morceaux']:
        h, w = ims[m['nom']].shape[:2]; x0 = min(x0, m['x']); y0 = min(y0, m['y']); x1 = max(x1, m['x'] + w); y1 = max(y1, m['y'] + h)
    return x0, y0, x1, y1
def pied(R, ims, x0, y0, x1, y1):
    # le point posé au sol : le bas du golem (les 3 % du bas), au milieu de ce qui touche le sol
    W, H = R['W'], R['H']; A = np.zeros((H + 400, W + 400), np.float32)
    for m in R['morceaux']:
        im = ims[m['nom']]; h, w = im.shape[:2]; A[m['y']:m['y'] + h, m['x']:m['x'] + w] = np.maximum(A[m['y']:m['y'] + h, m['x']:m['x'] + w], im[..., 3] / 255)
    ys, xs = np.where(A > 0.5); yb = ys.max(); bas = xs[ys > yb - (yb - ys.min()) * 0.06]
    return float((bas.min() + bas.max()) / 2), float(yb)
def emballer(images, pad=2, largeur=2048):
    # rangement en étagères ; images : [(clé, rgba)]
    images = sorted(images, key=lambda t: -t[1].shape[0]); x = y = hrow = 0; pos = {}
    for k, im in images:
        h, w = im.shape[:2]
        if x + w + pad > largeur: x = 0; y += hrow + pad; hrow = 0
        pos[k] = (x, y, w, h); x += w + pad; hrow = max(hrow, h)
    H = y + hrow; atlas = np.zeros((H, largeur, 4), np.uint8)
    for k, im in images:
        X, Y, w, h = pos[k]; atlas[Y:Y + h, X:X + w] = im
    used = max(p[0] + p[2] for p in pos.values()); return atlas[:, :used], pos
def ecrire_webp(atlas, f, q=86):
    Image.fromarray(cv2.cvtColor(atlas, cv2.COLOR_BGRA2RGBA)).save(f, 'WEBP', quality=q, method=6)
out = {}
for nom, P in PANTINS.items():
    R, ims = charger(nom); x0, y0, x1, y1 = boite_totale(R, ims); px, py = pied(R, ims, x0, y0, x1, y1)
    hg = py - y0; k = P['haut'] / hg
    imgs = []
    for m in R['morceaux']:
        im = ims[m['nom']]; h, w = im.shape[:2]
        imgs.append((m['nom'], cv2.resize(im, (max(1, round(w * k)), max(1, round(h * k))), interpolation=cv2.INTER_AREA)))
    for cle, f in (P.get('extra') or {}).items():
        im = cv2.imread(f'{R0}/{f}', cv2.IMREAD_UNCHANGED)
        kk = k if cle == 'boule' else 260 / im.shape[1]
        imgs.append((cle, cv2.resize(im, (round(im.shape[1] * kk), round(im.shape[0] * kk)), interpolation=cv2.INTER_AREA)))
    atlas, pos = emballer(imgs)
    ecrire_webp(atlas, f'{DI}/golems/{nom}.webp')
    # tout en coordonnées « planche » : (point de l'image d'origine - pied) * k
    T = lambda X, Y: [round((X - px) * k, 2), round((Y - py) * k, 2)]
    morceaux = []
    for m in R['morceaux']:
        e = {'nom': m['nom'], 'r': pos[m['nom']], 'o': T(m['x'], m['y']), 'z': m['z']}
        if m.get('parent'): e['parent'] = m['parent']; e['pivot'] = T(*m['pivot'])
        if m.get('vise'): e['vise'] = {'cible': m['vise']['cible'], 'bout': T(*m['vise']['bout'])}
        morceaux.append(e)
    extra = {}
    for cle in (P.get('extra') or {}):
        X, Y, w, h = pos[cle]; extra[cle] = {'r': pos[cle]}
    out[nom] = {'haut': P['haut'], 'sens': P['sens'], 'morceaux': morceaux, **extra}
    print(nom, 'planche', atlas.shape[1], 'x', atlas.shape[0], round(os.path.getsize(f'{DI}/golems/{nom}.webp') / 1024), 'Ko', 'échelle', round(k, 3))
# Grosbec : le corps (sans bras) + la tête + les bras
Rc, ic = charger('grosbec-corps'); Rb, ib = charger('grosbec-bras')
k = 0.5; imgs = []
for R, ims, pre in ((Rc, ic, ''), (Rb, ib, 'b_')):
    for m in R['morceaux']:
        im = ims[m['nom']]; h, w = im.shape[:2]; imgs.append((pre + m['nom'], cv2.resize(im, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)))
atlas, pos = emballer(imgs); ecrire_webp(atlas, f'{DI}/grosbec.webp', 88)
px, py = 448, 1168   # ses pieds (milieu, bas des bottes) dans l'image 896 x 1200
T = lambda X, Y: [round((X - px) * k, 2), round((Y - py) * k, 2)]
gm = {}
for R, pre in ((Rc, ''), (Rb, 'b_')):
    for m in R['morceaux']:
        e = {'r': pos[pre + m['nom']], 'o': T(m['x'], m['y']), 'z': m['z']}
        if m.get('pivot'): e['pivot'] = T(*m['pivot'])
        gm[pre + m['nom']] = e
gros = {'k': k, 'haut': round((1168 - 30) * k), 'morceaux': gm,
        'points': {'epauleG': T(285, 345), 'epauleD': T(611, 345), 'coudeG': T(184, 478), 'coudeD': T(712, 478), 'mainG': T(150, 700), 'mainD': T(755, 700),
                   'tete': T(450, 215), 'yeuxG': T(411, 192), 'yeuxD': T(488, 192), 'lanG': T(237, 170), 'lanD': T(660, 170), 'coeur': T(450, 385), 'cou': T(450, 300)}}
print('grosbec planche', atlas.shape[1], 'x', atlas.shape[0], round(os.path.getsize(f'{DI}/grosbec.webp') / 1024), 'Ko')
js = '// (fabriqué par exporter.py : les mesures des pantins découpés ; ne pas modifier à la main)\nconst PANTINS = ' + json.dumps({'golems': out, 'grosbec': gros}, separators=(',', ':')) + ';\n'
open(DJ, 'w').write(js); print('données', len(js) // 1024, 'Ko')
