# monter_centre.py <dossier calé> <dossier de sortie>
#
# LE MONTAGE DE LA ZONE DU CENTRE (Romain, 5 déc., 13 h 06 : « il faut monter les deux vidéos et faire des accélérés au bon moment […]
# que la vidéo dure à peu près autant que les autres […] que le montage soit fluide et joli, qu'il n'y ait pas de bugs bizarres. […]
# Tout le travail, c'est avec les accélérés. »)
#
# Les deux vidéos, calées par caler_centre.py (106 images chacune, 25 par seconde) :
#   A : calme (1–17), l'étincelle (18–21), les fissures qui s'ouvrent (22–51), la colonne qui jaillit (52–59), la colonne qui tient (60–106) ;
#   B : la colonne enfle, toute la place s'éclaire (1–10), le plus fort (10–16), elle retombe (16–46), les braises s'éteignent (46–100), calme.
#
# 1. LA MÊME IMAGE DE DÉPART POUR TOUT : le jeu ne montre de la vidéo que ce qui diffère de sa première image (ailleurs, la peinture). La
#    première image = l'image calme de A ; là où A n'a pas d'image (les bords, 12 %), la peinture. B, refaite par Higgsfield à partir de la
#    fin de A, n'a pas tout à fait le même grain : on lui rend celui de l'image de départ (sauf dans le trou qu'elle laisse au sol).
#    Là où rien ne change, chaque image redevient exactement l'image de départ : plus de fourmillement.
# 2. LE RACCORD A → B : la dernière image de A et la première de B montrent le même instant, mais pas au point près (colonne un peu moins
#    vive dans B, étincelles ailleurs, fissures décalées d'un à deux points). B est donc glissée d'un rien sur A autour des fissures, et le
#    passage se fait en fondu sur quatre images QUI BOUGENT (les quatre dernières de A sur les quatre premières de B), pas sur une image figée.
# 3. LES ACCÉLÉRÉS : une courbe douce (la vitesse ne saute jamais) : vitesse normale pour l'étincelle, les fissures et le jaillissement
#    (ce que le joueur doit lire) ; très vite sur la colonne qui tient ; presque normale quand elle enfle et au plus fort ; vite quand
#    elle retombe ; très vite sur les braises. Dans un accéléré, chaque image du montage est la moyenne des images qu'elle recouvre
#    (comme un vrai flou de bougé, calculé en lumière réelle) : rien ne saccade. À vitesse normale : l'image d'origine, nette.
import cv2, numpy as np, sys, os, json
from scipy.interpolate import PchipInterpolator
from scipy import ndimage as nd
CAL, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT + '/img', exist_ok=True)
W, H = 2192, 936
lire = lambda n, i: cv2.imread(f'{CAL}/{n}/f{i:03d}.png')
P = cv2.imread(f'{CAL}/peinture.png'); VA = cv2.imread(f'{CAL}/valide-A.png', 0) > 128
def detail(im): g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); g = g - cv2.GaussianBlur(g, (0, 0), 6); return cv2.GaussianBlur(g, (0, 0), 1.2)
n8 = lambda d: cv2.normalize(d, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
doux = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))

# ---------- 1. l'image de départ ----------
plume = doux(nd.distance_transform_edt(VA).astype(np.float32), 6, 54)[..., None]     # (1 bien à l'intérieur de A, 0 au bord et dehors)
A1 = lire('A', 1).astype(np.float32); REF = plume * A1 + (1 - plume) * P.astype(np.float32)
def calmer(im):   # (là où rien ne change : exactement l'image de départ)
    d = cv2.GaussianBlur(np.abs(im - REF).max(axis=2), (0, 0), 2.5); return REF + doux(d, 4, 12)[..., None] * (im - REF)
def image_A(i): return calmer(plume * lire('A', i).astype(np.float32) + (1 - plume) * REF)
# B : glissée sur A autour des fissures (là où son calage était aveugle : son image calme y porte le trou de braises)
A106, B1 = lire('A', 106), lire('B', 1)
zone = np.zeros((H, W), np.float32); cv2.ellipse(zone, (1096, 760), (560, 330), 0, 0, 360, 1, -1); zone = cv2.GaussianBlur(zone, (0, 0), 60) * VA
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = dis.calc(n8(detail(A106)), n8(detail(B1)), None)   # A(x) ≈ B(x + fl)
fl = np.clip(fl, -4, 4) * zone[..., None]; fl = np.dstack([cv2.GaussianBlur(fl[..., k], (0, 0), 28) for k in range(2)])
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); MX, MY = gx + fl[..., 0], gy + fl[..., 1]
glisser = lambda im: cv2.remap(im, MX, MY, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
Bcalme = glisser(lire('B', 106)).astype(np.float32)
trou = cv2.GaussianBlur(np.abs(Bcalme - REF).max(axis=2), (0, 0), 5) > 16; trou[:420] = False; trou[:, :650] = False; trou[:, 1550:] = False
trou = cv2.GaussianBlur(cv2.dilate(trou.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(np.float32), (0, 0), 14)[..., None]   # (le trou de braises et ses fissures, avec une marge)
GRAIN = (REF - Bcalme) * (1 - trou)
def image_B0(j): return glisser(lire('B', j)).astype(np.float32) + GRAIN
# (au raccord, la colonne de B est un peu moins vive que celle de A : on rend à ses premières images la lumière de la fin de A — en gros,
#  sans les détails —, de moins en moins sur dix images, pendant qu'elle enfle : la lumière ne baisse jamais avant de monter)
LUM = cv2.GaussianBlur((plume * lire('A', 106).astype(np.float32) + (1 - plume) * REF) - image_B0(1), (0, 0), 24) * plume
def image_B(j): return calmer(image_B0(j) + (LUM * (1 - (j - 1) / 10.0) ** 1.5 if j <= 10 else 0))
print('glissement de B sur A autour des fissures : jusqu\'à %.1f point ; le trou laissé par B couvre %.1f %% de l\'image' % (np.abs(fl).max(), trou.mean() * 100))

# ---------- 2. la suite des images (le raccord en fondu sur quatre images qui bougent) ----------
NA, NF = 102, 4   # (A 1…102, puis A 103…106 fondues sur B 1…4, puis B 5…106)
def virtuelle(v):
    if v < NA: return image_A(v + 1)
    if v < NA + NF: k = v - NA; w = (k + 1) / (NF + 1); return (1 - w) * image_A(NA + 1 + k) + w * image_B(1 + k)
    return image_B(v - NA + 1)
NV = NA + 106
cache = {}
def lin(v):   # (en lumière réelle, pour les moyennes)
    if v not in cache:
        if len(cache) > 14: cache.pop(min(cache))
        cache[v] = (np.clip(virtuelle(v), 0, 255) / 255.0) ** 2.2
    return cache[v]

# ---------- 3. la courbe du temps ----------
# (image du montage → image de la suite ; pente 1 = vitesse d'origine)
# (image du montage, image de la suite, vitesse en ce point) ; vitesse 1 = celle d'origine. Entre deux points de vitesse 1 dont l'écart est
# le même des deux côtés, on suit les images d'origine une à une, nettes ; ailleurs la vitesse monte et redescend en douceur, jamais sous 1
# (sous 1, il faudrait inventer des images ou en répéter : c'est ce qui saccade).
CLES = [(0, 13, 1), (47, 60, 1),          # calme (4 images), l'étincelle, les fissures qui s'ouvrent, la colonne qui jaillit : vitesse d'origine
        (54, 102, 1),                     # la colonne qui tient : un accéléré vif (×6 en moyenne, ×8,5 au milieu)
        (70, 118, 1),                     # elle enfle, toute la place s'éclaire, le plus fort : vitesse d'origine
        (82, 148, 3.3),                   # elle retombe : de ×1 à ×3,3
        (93, 202, 2.2), (95, 207, 1)]     # les braises s'éteignent : ×5 ; puis le calme
N = CLES[-1][0] + 1
from scipy.interpolate import CubicHermiteSpline
courbe = CubicHermiteSpline([c[0] for c in CLES], [c[1] for c in CLES], [c[2] for c in CLES])
v = np.array([float(courbe(n)) for n in range(N)] + [float(CLES[-1][1]) + 1.0])
vit = np.diff(v); print('vitesses (images d\'origine par image du montage) :', np.round(vit, 2).tolist()); assert vit.min() > 0.99, 'la vitesse passe sous 1'
infos = []
for n in range(N):
    a, b = v[n], v[n + 1]
    if b - a <= 1.3: k = int(round(a)); im = lin(min(k, NV - 1)); src = [k]
    else:   # (un accéléré : la moyenne des images recouvertes, chacune pour la part de temps qu'elle occupe)
        acc = 0; tot = 0; src = []
        for k in range(int(np.floor(a)), int(np.ceil(b))):
            p = min(b, k + 1) - max(a, k)
            if p > 1e-3 and k < NV: acc = acc + lin(k) * p; tot += p; src.append(k)
        im = acc / tot
    cv2.imwrite(f'{OUT}/img/f{n:03d}.png', np.clip(im ** (1 / 2.2) * 255 + 0.5, 0, 255).astype(np.uint8)); infos.append(dict(n=n, t=round(n / 24, 3), de=round(a, 2), a=round(b, 2), images=src))
cv2.imwrite(f'{OUT}/ref.png', np.clip(REF + 0.5, 0, 255).astype(np.uint8))
json.dump(dict(cles=CLES, images=infos), open(f'{OUT}/montage.json', 'w'))
print(N, 'images au montage =', round(N / 24, 2), 's')
