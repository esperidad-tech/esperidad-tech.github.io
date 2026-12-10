# Fabrique les calques de la fausse 3D à partir de la peinture entière et des 7 MASQUES noir et blanc de Romain
# (faits par Nano Banana chez Google : voûte, arbre, cristaux, piliers, premier plan, ville du milieu, temple).
# La couleur vient toujours de la peinture d'origine ; les masques disent quel point va dans quel calque.
# Les images découpées sur fond gris du premier envoi servent seulement à montrer ce qu'il y a DERRIÈRE (les pieds des piliers, par exemple).
# python3 faire_calques2.py . ..      (depuis ce dossier `origine/` : écrit les calques dans `fausse-3d-calques/`)
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
O = np.asarray(Image.open(f'{SRC}/../../essai2-peint-ville-eclairee.png').convert('RGB')).astype(np.float32); H, W = O.shape[:2]   # la peinture entière = l'essai 2
XX = np.tile(np.arange(W), (H, 1)); YY = np.tile(np.arange(H)[:, None], (1, W))
def masque(n): return np.asarray(Image.open(f'{SRC}/masques/{n}.jpg').convert('L')).astype(np.float32)
voute, arbre, cristaux, piliers, temple = (masque(n) > 128 for n in ('1-voute', '2-arbre', '3-cristaux', '4-piliers', '7-temple'))
m5 = masque('5-devant'); m5 = ndi.median_filter(m5, 5); tout_devant = (m5 > 150) & (m5 < 238); devant = m5 >= 238      # le gris clair = les feuillages tout devant
tout_devant = ndi.binary_opening(tout_devant, iterations=2)                                                         # (sans le liseré gris des bords du blanc)
devant |= (m5 > 150) & ~tout_devant
milieu = masque('6-milieu') > 128

ORDRE = ['voute', 'loin', 'piliers', 'cristaux', 'milieu', 'devant', 'tout_devant']                                # du plus loin au plus près
FORCE = dict(voute=0.2, loin=0.55, piliers=1.0, cristaux=1.3, milieu=1.6, devant=2.6, tout_devant=3.0)            # glissement, en % de la largeur
M = dict(voute=voute, loin=temple.copy(), piliers=piliers, cristaux=np.zeros((H, W), bool), milieu=milieu.copy(), devant=devant | arbre, tout_devant=tout_devant)
# un point = un seul calque : le plus proche gagne
pris = np.zeros((H, W), bool)
for k in ORDRE[::-1]: M[k] &= ~pris; pris |= M[k]
# les cristaux : ceux du plafond ont leur calque ; les autres (posés dans la ville, flammes des balustrades) suivent ce qui les entoure
lab, n = ndi.label(cristaux)
for i in range(1, n + 1):
    c = lab == i; ys = np.where(c)[0]
    if c.sum() < 12: continue
    tour = ndi.binary_dilation(c, iterations=7) & ~c
    voix = {k: int((M[k] & tour).sum()) for k in ORDRE if k != 'cristaux'}
    hote = max(voix, key=voix.get)
    if ys.min() < 215 and hote in ('voute', 'loin', 'piliers'): hote = 'cristaux'                                    # il pend de la voûte
    for k in ORDRE: M[k] &= ~c
    M[hote] |= c
# ce qui n'est dans aucun masque : en haut = la ville au loin ; en bas = les arbres et l'eau du milieu ; sur la terrasse de droite = devant
reste = ~np.any(np.stack([M[k] for k in ORDRE]), axis=0)
M['devant'] |= reste & (XX > 1080) & (YY >= 345) & (YY < 460)
M['loin'] |= reste & (YY < 345) & ~M['devant']
M['milieu'] |= reste & ~M['loin'] & ~M['devant']
assert np.all(sum(M[k].astype(int) for k in ORDRE) == 1)

# ce que Google avait peint derrière, dans les images découpées du premier envoi (là où son image n'est ni l'original ni le gris de remplissage)
def derriere(nom):
    Li = np.asarray(Image.open(f'{SRC}/{nom}.png').convert('RGB')).astype(np.float32)
    db = ndi.uniform_filter(np.abs(Li - O).mean(axis=2), 5); lum = Li.mean(axis=2); sat = Li.max(axis=2) - Li.min(axis=2)
    sd = np.sqrt(np.maximum(ndi.uniform_filter(lum ** 2, 7) - ndi.uniform_filter(lum, 7) ** 2, 0))
    gris = ndi.binary_opening((sat < 16) & (lum > 112) & (lum < 165) & (sd < 4.5))
    return Li, (db >= 20) & ~ndi.binary_dilation(gris, iterations=7)
G = {'piliers': derriere('4-piliers-cristaux'), 'milieu': derriere('2-ville-milieu')}

def boucher(rgb, connu, rayon):
    """prolonge les couleurs connues dans les trous (flous de plus en plus larges), jusqu'à `rayon` points"""
    out = rgb.copy(); fait = connu.copy()
    for s in (2, 4, 8, 16, 32):
        w = ndi.gaussian_filter(connu.astype(np.float32), s); c = np.stack([ndi.gaussian_filter(rgb[..., i] * connu, s) for i in range(3)], axis=2)
        ok = (w > 0.02) & ~fait
        out[ok] = c[ok] / w[ok][:, None]; fait |= ok
    return out, fait & ndi.binary_dilation(connu, iterations=rayon)

info = {}
for i, k in enumerate(ORDRE):
    cache_par = np.zeros((H, W), bool)
    for j in ORDRE[i + 1:]: cache_par |= M[j]                                               # ce qui cache ce calque quand rien ne bouge
    rgb = O.copy(); connu = M[k].copy(); nb = 0
    if k in G:
        Li, comp = G[k]; ext = ndi.binary_opening(comp & cache_par, iterations=2)
        if k == 'piliers': ext &= (YY > 240) & ((np.abs(XX - 200) < 130) | (np.abs(XX - 1070) < 90))      # seulement les pieds des piliers
        rgb[ext] = Li[ext]; connu |= ext; nb = float(ext.mean()) * 100
    plein, dispo = boucher(rgb, connu, 80)
    sous = dispo & cache_par & ~connu                                                      # le prolongement flou, seulement sous ce qui est devant
    rgb[sous] = plein[sous]
    bord = np.clip(ndi.gaussian_filter(M[k].astype(np.float32), 0.7) * 1.8 - 0.4, 0, 1)     # un bord doux là où le calque s'arrête pour de bon
    alpha = np.where((connu & ~M[k]) | sous, 1.0, bord)
    if k == 'voute': alpha = np.maximum(alpha, (dispo | connu).astype(np.float32))
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA').save(f'{OUT}/{k}.webp', quality=90, method=6)
    info[k] = dict(part=round(float(M[k].mean()) * 100, 1), peint_derriere=round(nb, 1), ko=os.path.getsize(f'{OUT}/{k}.webp') // 1024)
print(json.dumps(info, ensure_ascii=False))

# contrôles : sans bouger, on doit retrouver la peinture ; en décalant, il ne doit pas y avoir de trou
comp = Image.fromarray(O.astype(np.uint8)).convert('RGBA')
for k in ORDRE: comp = Image.alpha_composite(comp, Image.open(f'{OUT}/{k}.webp').convert('RGBA'))
print('calques empiles sans bouger, ecart moyen avec la peinture :', round(float(np.abs(np.asarray(comp.convert('RGB')).astype(np.float32) - O).mean()), 2))
def glisse(dx):
    c = Image.new('RGBA', (W, H), (255, 0, 255, 255))
    for k in ORDRE:
        im = Image.open(f'{OUT}/{k}.webp').convert('RGBA'); t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); t.paste(im, (int(round(dx * FORCE[k] / 3.0)), 0)); c = Image.alpha_composite(c, t)
    return c.convert('RGB')
for dx in (-40, 40):
    g = glisse(dx); a = np.asarray(g); trou = (a[..., 0] > 240) & (a[..., 1] < 20) & (a[..., 2] > 240)
    print('decalage', dx, ': points sans rien derriere (hors bords) : %.2f %%' % (100 * trou[:, 45:-45].mean())); g.save(f'{OUT}/_glisse{dx}.jpg', quality=88)
COL = dict(voute=(40, 70, 150), loin=(60, 200, 220), piliers=(170, 90, 220), cristaux=(250, 80, 160), milieu=(70, 190, 100), devant=(240, 150, 50), tout_devant=(250, 230, 60))
v = np.zeros((H, W, 3), np.float32)
for k in ORDRE: v[M[k]] = COL[k]
Image.fromarray((0.55 * v + 0.45 * O).astype(np.uint8)).save(f'{OUT}/partage.jpg', quality=85)
json.dump(dict(ordre=ORDRE, force=FORCE), open(f'{OUT}/_calques.json', 'w'))
