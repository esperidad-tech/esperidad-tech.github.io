# retirer_tas.py : la peinture de la salle du Pisteur SANS le tas de pierres sombres du haut (derrière le pan de mur de gauche).
# (5 décembre au soir, Romain, à la voix : « il y a des tas de débris qui sont un peu en trop ; celui qui est en haut, il faudrait l'enlever ».)
# Pas de crédits Higgsfield ce soir-là : la retouche est faite ici, à la main. Sous le tas, on repeint le dallage :
#   - trois morceaux de sol, chacun rempli avec les couleurs du sol qui l'entoure (jamais avec celles du mur) : la dalle rose (au-dessus du
#     joint, à gauche), la dalle bleue (au-dessus, à droite), le sol sous le joint ;
#   - les deux joints qui passaient sous le tas, prolongés : le joint debout (x = 1998) et le joint couché (y = 739) ;
#   - le même grain que le reste de la peinture.
# Entrée : origine/salle-pisteur/nuit2-droite.png (jamais modifiée). Sortie : origine/salle-pisteur/nuit2-droite-sans-tas.png (generer.py la lit).
import cv2, numpy as np
ORI = '../../origine/salle-pisteur/'
N = cv2.imread(ORI + 'nuit2-droite.png'); H, W = N.shape[:2]
tas = cv2.imread(ORI + 'detourages/gravats_pan_g.png', 0) > 127
pan = cv2.imread(ORI + 'detourages/pan_g.png', 0) > 127
X0, Y0, X1, Y1 = 1780, 620, 2120, 900                           # (la zone de travail)
JX, JY = 1998.0, 739.5                                           # (les joints : debout, couché)
tapis = np.zeros((H, W), bool); tapis[726:, 2052:] = True        # (le tapis rouge et sa bordure : pas du sol)
M = cv2.dilate(tas.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0
M &= ~pan & ~tapis                                               # (ce qu'on repeint : le tas, un peu plus large — son ombre au sol —, jamais le mur)
sol = ~M & ~pan & ~tapis                                         # (le sol connu)
sol &= ~(cv2.dilate(pan.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)   # (pas le liseré sombre au pied du mur)
yy, xx = np.mgrid[0:H, 0:W]
ombre_comptoir = yy < 684 + (xx - 2012) * 0.37                   # (au-dessus de cette ligne, à droite du joint : l'ombre du comptoir, plus sombre — pas une couleur à recopier)
zones = [(xx < JX - 2) & (yy < JY - 2), (xx > JX + 2) & (yy < JY - 2) & ~ombre_comptoir, (yy > JY + 2)]
img = N.astype(np.float32); out = img.copy()
s = np.s_[Y0:Y1, X0:X1]
def remplir(connu, cible):
    """chaque point de la cible : la moyenne du sol connu autour de lui, de plus en plus loin tant qu'il n'y en a pas (du fin vers le large)"""
    res = np.zeros(img[s].shape, np.float32); poids = np.zeros(img[s].shape[:2], np.float32)
    k = connu[s].astype(np.float32)
    for sig in (3, 6, 12, 24, 48):
        w = cv2.GaussianBlur(k, (0, 0), sig); c = cv2.GaussianBlur(img[s] * k[..., None], (0, 0), sig)
        a = np.clip(w * 4, 0, 1) * (1 - np.clip(poids, 0, 1))    # (là où il y a assez de sol connu à cette distance, et rien de plus fin)
        res += a[..., None] * c / np.maximum(w, 1e-6)[..., None]; poids += a
    return res / np.maximum(poids, 1e-6)[..., None]
for z in zones:
    cible = M & z
    if not cible[s].any(): continue
    f = remplir(sol & z, cible); sub = out[s]; sub[cible[s]] = f[cible[s]]
# la bande des joints (2 px de chaque côté) : la moyenne de ses deux bords, puis le trait
bande = M & ~(zones[0] | zones[1] | zones[2])
fl = cv2.GaussianBlur(out[s], (0, 0), 2.0); sub = out[s]; sub[bande[s]] = fl[bande[s]]
# le grain de la peinture (mesuré sur la dalle rose : ce qui reste quand on retire le flou)
ref = img[640:700, 1840:1980]; grain = float((ref - cv2.GaussianBlur(ref, (0, 0), 2.0)).std())
rng = np.random.default_rng(7); g = cv2.GaussianBlur(rng.normal(0, 1, (Y1 - Y0, X1 - X0)).astype(np.float32), (0, 0), 1.0); g *= 0.5 * grain / g.std()
g2 = cv2.GaussianBlur(rng.normal(0, 1, (Y1 - Y0, X1 - X0)).astype(np.float32), (0, 0), 14); g += 1.6 * g2 / g2.std()   # (et de très légères nuances, comme le marbre)
sub = out[s]; sub[M[s]] += g[M[s]][:, None]
# les joints : un trait sombre de 2 px et, à côté, un fin trait clair (comme les vrais joints de la peinture)
trait = np.zeros((H, W), np.float32); clair = np.zeros((H, W), np.float32)
cv2.line(trait, (int(JX), 690), (int(JX), int(JY)), 1.0, 1); cv2.line(clair, (int(JX) - 2, 690), (int(JX) - 2, int(JY)), 1.0, 1)
cv2.line(trait, (1880, int(JY)), (2052, int(JY) + 3), 1.0, 1); cv2.line(clair, (1880, int(JY) - 2), (int(JX), int(JY) - 2), 1.0, 1)
trait = cv2.GaussianBlur(trait, (0, 0), 0.9) * M; clair = cv2.GaussianBlur(clair, (0, 0), 0.9) * M
out = out * (1 - 0.16 * trait[..., None]) + 5 * clair[..., None]
# le bord de la retouche : fondu sur 3 px (seulement côté sol)
bord = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 1.5); bord = np.where(pan | tapis, M.astype(np.float32), bord)
res = img * (1 - bord[..., None]) + out * bord[..., None]
res = np.where(pan[..., None] | tapis[..., None], img, res)
cv2.imwrite(ORI + 'nuit2-droite-sans-tas.png', np.clip(res, 0, 255).astype(np.uint8))
# aperçu : avant / après, agrandi
a, b = N[640:880, 1800:2080], np.clip(res, 0, 255).astype(np.uint8)[640:880, 1800:2080]
cv2.imwrite('/tmp/perf/tas_avant_apres.png', np.hstack([cv2.resize(a, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC), cv2.resize(b, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)]))
c0 = (1500, 520, 2500, 1020); cv2.imwrite('/tmp/perf/tas_large.png', np.clip(res, 0, 255).astype(np.uint8)[c0[1]:c0[3], c0[0]:c0[2]])
print('grain', round(grain, 2), '; points repeints', int(M.sum()))
