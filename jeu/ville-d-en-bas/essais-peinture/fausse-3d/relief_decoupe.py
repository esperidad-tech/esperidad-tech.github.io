# Prépare une vue en relief « découpée » à partir d'UNE image peinte (profondeur : Depth Anything V2 « small », Apache 2.0).
# Les objets proches sont DÉCOUPÉS au point près et bougent d'un bloc, sans s'étirer ; derrière eux, un fond prolongé (flou).
#   python3 relief_decoupe.py <image> <dossier de sortie> [--modele modele.onnx] [--profondeur brute.npy] [--fonds image_sans_objets_1 image_sans_objets_2 ...]
# Sorties : ville.jpg, fond.jpg (le lointain prolongé sous les objets proches), decoupe.png (blanc = bord d'un objet proche, découpé net),
#           noeuds.png (une couleur par coin de la grille NX x NY : rouge = profondeur de l'image, 0 = « bord, à ne pas dessiner ici » ;
#                       vert = profondeur des bords découpés ; bleu = profondeur du fond)
import sys, os, argparse, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import area_closing, area_opening
ap = argparse.ArgumentParser()
ap.add_argument('image'); ap.add_argument('sortie')
ap.add_argument('--modele', default=os.path.dirname(os.path.abspath(__file__)) + '/da2-small.onnx')
ap.add_argument('--profondeur', help='la profondeur brute déjà calculée (.npy), pour ne pas la recalculer')
ap.add_argument('--fonds', nargs='*', default=[], help="la MÊME image repeinte sans certains objets proches (même cadrage) : sert à mettre du net derrière eux")
arg = ap.parse_args(); src, out = arg.image, arg.sortie
NX, NY = 384, 216
SAUT = 0.06         # à partir de quel saut de profondeur on découpe
CONTOUR = 90       # force d'un contour dans la peinture (0 à ~1000) à partir de laquelle un saut de profondeur est pris pour un vrai bord
BORD = 9            # demi-largeur (en points) de la bande autour d'un bord où c'est la découpe qui décide
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert('RGB'); W, H = im.size; O = np.asarray(im).astype(np.float32)
_s = []
def profondeur(img):                                           # Depth Anything V2 « small » : blanc (1) = près
    import onnxruntime as ort
    if not _s: _s.append(ort.InferenceSession(arg.modele, providers=['CPUExecutionProvider']))
    w, h = round(W / 14) * 14, round(H / 14) * 14
    x = np.asarray(img.resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    z = _s[0].run(None, {_s[0].get_inputs()[0].name: x})[0].squeeze(); z = (z - z.min()) / (z.max() - z.min())
    return np.asarray(Image.fromarray((z * 65535).astype(np.uint16)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 65535
d = np.load(arg.profondeur) if arg.profondeur else profondeur(im)
mx = lambda a, k: cv2.dilate(a, np.ones((k, k), np.uint8)); mn = lambda a, k: cv2.erode(a, np.ones((k, k), np.uint8))

# 1. Des bords NETS, mais seulement aux VRAIS bords (là où la profondeur saute d'un coup ; une pente régulière n'est pas touchée) :
#    dans une bande étroite autour d'eux, chaque point prend la valeur de son côté.
d0 = cv2.GaussianBlur(d, (0, 0), 0.6).astype(np.float32)
r5, r13 = mx(d0, 5) - mn(d0, 5), mx(d0, 13) - mn(d0, 13)
# Un vrai bord d'objet se voit AUSSI dans la peinture (un contour, un changement de couleur). Un saut de profondeur au milieu d'un mur uni est une
# erreur du calcul : on ne le garde pas, sinon le mur est coupé en deux et un trait apparaît (Romain : « des petits traits blancs sur les murs »).
gris = cv2.GaussianBlur(cv2.cvtColor(O.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
contour = mx((np.hypot(cv2.Sobel(gris, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(gris, cv2.CV_32F, 0, 1, ksize=3)) > CONTOUR).astype(np.uint8), 9) > 0
zone = (mx(((r13 > SAUT) & (r5 > 0.55 * r13)).astype(np.uint8), 9) > 0) & contour
ds = d0.copy()
for _ in range(8):
    hi, lo = mx(ds, 3), mn(ds, 3); ds = np.where(zone, np.where(hi - ds < ds - lo, hi, lo), ds)
# 2. Les trous à l'intérieur d'un objet (taches « lointaines » enfermées dans un cristal) sont bouchés ; les miettes proches sont enlevées.
q = np.round(ds * 1023).astype(np.int32)
q = area_opening(area_closing(q, 2500), 120); ds = (q / 1023).astype(np.float32)
# 3. À l'intérieur d'un objet, la profondeur est lissée SANS traverser les bords (les sauts de plus de LIEN) : l'objet bouge d'un bloc au lieu d'onduler,
#    et les tout petits sauts deviennent des pentes douces.
LIEN = 0.8 * SAUT
wr = ((np.abs(ds[:, 1:] - ds[:, :-1]) < LIEN) | ~(contour[:, 1:] | contour[:, :-1])).astype(np.float32)      # un saut sans contour dans la peinture ne fait pas barrière
wd = ((np.abs(ds[1:, :] - ds[:-1, :]) < LIEN) | ~(contour[1:, :] | contour[:-1, :])).astype(np.float32)
c = np.ones_like(ds); c[:, :-1] += wr; c[:, 1:] += wr; c[:-1, :] += wd; c[1:, :] += wd
for _ in range(300):
    s = ds.copy(); s[:, :-1] += wr * ds[:, 1:]; s[:, 1:] += wr * ds[:, :-1]; s[:-1, :] += wd * ds[1:, :]; s[1:, :] += wd * ds[:-1, :]; ds = s / c
ds = np.clip(ds, 0, 1)
# 3 bis. Chaque objet qui DÉPASSE de ce qui l'entoure (cristal pendu, tour, pilier, petite maison : moins de GROS points de large) devient une
#    plaque rigide : sa profondeur est remplacée par un plan (une valeur, une pente). Il bouge alors d'un bloc, pointe comprise, même si le calcul
#    de la profondeur s'était trompé par endroits à l'intérieur. Là où l'objet tient à son socle, on passe en douceur de l'un à l'autre.
GROS = 151
dessus = ds - mx(mn(ds, GROS), GROS); poids = np.clip((dessus - 0.04) / 0.05, 0, 1).astype(np.float32)
etiq, n = ndi.label(poids > 0, structure=np.ones((3, 3)))
for k, sl in enumerate(ndi.find_objects(etiq), 1):
    m = etiq[sl] == k; aire = int(m.sum())
    if aire < 150: continue
    yy, xx = np.nonzero(m); v = ds[sl][m].astype(np.float64); w8 = poids[sl][m].astype(np.float64) + 1e-3
    if aire < 500: plan = np.full(aire, (v * w8).sum() / w8.sum())
    else:
        A = np.stack([xx - xx.mean(), yy - yy.mean(), np.ones(aire)], 1); sw = np.sqrt(w8)
        co = np.linalg.lstsq(A * sw[:, None], v * sw, rcond=None)[0]; plan = np.clip(A @ co, np.percentile(v, 3), np.percentile(v, 97))
    z = ds[sl]; z[m] = v + poids[sl][m] * (plan - v)
ds = np.clip(ds, 0, 1).astype(np.float32)

# 4. Les bords : pour chaque point, le bord le plus proche, et de quel côté il est (proche ou lointain).
J = (mx(ds, 3) - mn(ds, 3)) > SAUT
dist, (iy, ix) = ndi.distance_transform_edt(~J, return_indices=True)
lo, hi = mn(ds, 9)[iy, ix], mx(ds, 9)[iy, ix]; saut = hi - lo; vrai = saut > SAUT
pres = vrai & (ds > (lo + hi) / 2); loin = vrai & ~pres
N = pres & (dist < 32 + 90 * saut)                             # la bande d'objet proche derrière laquelle il faut un fond
N = ndi.binary_opening(N, iterations=1) | (N & (dist < 3))

# 5. La découpe au point près : le masque de l'objet proche, recalé sur les contours de la peinture (filtre guidé), dans une bande étroite.
g = cv2.ximgproc.guidedFilter(O / 255, N.astype(np.float32), 5, 4e-4)
a = np.clip((g - 0.42) / 0.16, 0, 1)
pas = ~ndi.binary_dilation(N, iterations=2)
#    L'objet proche lui-même est toujours PLEIN (sinon un objet fin, un poteau, reste à moitié transparent, on le voit en double quand ça bouge
#    et il « danse ») ; le filtre ne sert qu'à suivre le contour de la peinture sur un ou deux points à l'extérieur.
a = np.where(N, 1, np.where(pas, 0, a)).astype(np.float32)
decoupe = a * (dist <= BORD + 21)                              # seulement le bord de l'objet (30 points : plus large que tous les triangles « de bord » de la
                                                               # page, sinon un liseré de fond apparaît à l'intérieur de l'objet) ; son intérieur est dessiné par l'image

# 6. Les trois profondeurs.
#    vert : près du bord, côté lointain compris, la profondeur de l'objet proche : le bord découpé bouge avec l'objet, d'un bloc.
D5 = mx(np.where(N, ds, 0).astype(np.float32), 5)                # la profondeur de l'objet proche, prise sur lui-même, à 2 points près
dn, (ny, nx) = ndi.distance_transform_edt(~N, return_indices=True)
V = np.where(loin & (dn <= BORD + 8), D5[ny, nx], np.where(N & (dist <= 3), np.maximum(D5, ds), ds))   # un poteau fin garde SA profondeur sur toute sa largeur
#    bleu : le fond. Sous l'objet proche, la profondeur du lointain, prolongée.
Bf = np.where(N, np.minimum(lo, ds), ds); Bf = np.where(N, cv2.GaussianBlur(Bf, (0, 0), 2.5), Bf); Bf = np.minimum(Bf, ds)
#    rouge : l'image ; 0 dans la bande du bord (ces triangles-là ne sont pas dessinés par l'image : c'est la découpe et le fond qui s'en chargent).
bande = vrai & (dist <= BORD)

# 7. La couleur du fond : sous les objets proches, les couleurs du lointain prolongées (flous de plus en plus larges).
#    Le fond n'est inventé QUE là où l'objet proche le couvre entièrement (découpe pleine) : partout ailleurs il garde la peinture, pour qu'au repos
#    l'image soit exactement la peinture, sans liseré le long des découpes.
cache = N & (a > 0.995)
connu = ~ndi.binary_dilation(N | (a > 0.02), iterations=2) & ~pres     # on ne prolonge QUE le lointain : jamais les couleurs de l'objet proche lui-même
fond = O.copy(); fait = ~cache
for sg in (1.5, 3, 6, 12, 24, 48, 96):
    wgt = cv2.GaussianBlur(connu.astype(np.float32), (0, 0), sg); c = cv2.GaussianBlur(O * connu[..., None], (0, 0), sg)
    ok = (wgt > 0.03) & ~fait; fond[ok] = c[ok] / wgt[ok][:, None]; fait |= ok

# 7 bis. Si on a la même image REPEINTE SANS certains objets proches (--fonds), on met ce vrai décor, net, à la place du flou, partout où
#    l'image repeinte montre bien du lointain (sa profondeur à elle est nettement plus loin que l'objet, et proche de celle attendue derrière lui).
net = np.zeros((H, W), bool)
if arg.fonds:
    meilleur = np.full((H, W), 9.0, np.float32); choix = np.full((H, W), -1, np.int32); P = []
    zone = ndi.binary_dilation(cache, iterations=1)
    for k, f in enumerate(arg.fonds):
        pi = Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS); Pk = np.asarray(pi).astype(np.float32); P.append(Pk); dk = profondeur(pi)
        pareil = (cv2.GaussianBlur(np.abs(Pk - O).mean(2), (0, 0), 2) < 10) & ~zone       # là où rien n'a changé : sert à mettre les deux profondeurs à la même échelle
        ca, cb = np.polyfit(dk[pareil][::7], d[pareil][::7], 1); dk = cv2.GaussianBlur(ca * dk + cb, (0, 0), 1.5)
        ecart = np.abs(dk - lo)
        change = cv2.GaussianBlur(np.abs(Pk - O).mean(2), (0, 0), 3) > 12                 # l'objet a vraiment été enlevé ici (l'image n'est plus la même)
        bon = N & change & (dk < ds - np.maximum(0.5 * saut, 0.05)) & (ecart < 0.22)
        bon = ndi.binary_dilation(ndi.binary_opening(bon, iterations=2), iterations=5) & zone
        mieux = bon & (ecart < meilleur); meilleur[mieux] = ecart[mieux]; choix[mieux] = k
        print('fond repeint', os.path.basename(f), ': echelle %.2f %+.2f, utilisable sur %.1f %% de la zone cachee' % (ca, cb, 100 * bon.sum() / max(1, zone.sum())))
    for k, Pk in enumerate(P):
        m = ndi.binary_closing(choix == k, iterations=2); w8 = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2) * zone)[..., None]
        fond = fond * (1 - w8) + Pk * w8; net |= m
    print('zone cachee : %.1f %% en vrai decor net, le reste en flou' % (100 * (net & zone).sum() / max(1, zone.sum())))

# 8. Les coins de la grille (au plus proche, sans mélange : un bord reste un bord).
yy = np.clip(np.round(np.arange(NY + 1) * H / NY).astype(int), 0, H - 1); xx = np.clip(np.round(np.arange(NX + 1) * W / NX).astype(int), 0, W - 1)
pr = lambda A: A[np.ix_(yy, xx)]
# un coin est « dans la bande » si un point de la bande tombe dans son voisinage (une case)
bn = pr(mx(bande.astype(np.uint8), 2 * int(np.ceil(W / NX)) + 1)) > 0
R = np.where(bn, 0, np.clip(np.round(pr(ds) * 255), 1, 255)); G = np.clip(np.round(pr(V) * 255), 1, 255); B = np.clip(np.round(pr(Bf) * 255), 1, 255)
Image.fromarray(np.stack([R, G, B], 2).astype(np.uint8)).save(f'{out}/noeuds.png', optimize=True)
im.save(f'{out}/ville.jpg', quality=90)
Image.fromarray(np.clip(fond, 0, 255).astype(np.uint8)).save(f'{out}/fond.jpg', quality=85)
Image.fromarray((decoupe * 255).astype(np.uint8)).save(f'{out}/decoupe.png', optimize=True)
if os.environ.get('VOIR'):   # images de contrôle
    Image.fromarray((ds * 255).astype(np.uint8)).save(f'{out}/_profondeur-nette.png'); Image.fromarray((N * 255).astype(np.uint8)).save(f'{out}/_proche.png')
    Image.fromarray((a * 255).astype(np.uint8)).save(f'{out}/_masque.png'); Image.fromarray((Bf * 255).astype(np.uint8)).save(f'{out}/_fond-prof.png')
print('fond a inventer : %.1f %% | bande des bords : %.1f %% des coins' % (100 * cache.mean(), 100 * bn.mean()),
      '| poids :', {n: os.path.getsize(f'{out}/{n}') // 1024 for n in ('ville.jpg', 'fond.jpg', 'decoupe.png', 'noeuds.png')}, 'Ko')
