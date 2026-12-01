# rotoscopie.py : le bord des flammes de la vague, image par image (Romain, 28 nov. : « une rotoscopie de la vague de flammes qui arrive,
# pas la lueur rouge, vraiment la vague de flammes »). D'après sa vidéo calée au pixel (site/nuit/vague.mp4 : la peinture de la ligne 250 à
# 1870, à moitié de taille). Pour chaque point de la place : l'image où l'anneau de flammes (très clair, jaune-orange) l'atteint ; la lueur
# rouge et les fissures rouges qui le précèdent ne comptent pas. Les trous (points que l'anneau ne couvre jamais en plein : derrière une
# lanterne, au bord) prennent le temps de leurs voisins. Carte : 1/4 de la peinture (1096 × 468), en images de la vidéo ; 255 = jamais.
# Sortie : site/nuit/arrivee.png (remplace la carte du 28 à 2 h : elle comptait aussi la lave rouge, donc la lueur) + des images de contrôle.
import cv2, numpy as np, sys
V = sys.argv[1]; OUT = sys.argv[2]; CTRL = sys.argv[3]
cap = cv2.VideoCapture(V); W4, H4 = 1096, 468; y0, y1 = int(round(250 / 4)), int(round(1870 / 4))   # (lignes de la vidéo dans la carte)
T = np.full((H4, W4), 255, np.float32); images = []
k = 0
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.resize(f, (W4, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32)
    B, G, R = g[..., 0], g[..., 1], g[..., 2]
    flamme = (R > 200) & (G > 110) & (R - B > 110)
    if k < 26: flamme[:] = False   # (le début : la boule de feu à la porte du temple, pas la place)
    flamme = cv2.morphologyEx(flamme.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    zone = T[y0:y1]; neuf = flamme & (zone == 255); zone[neuf] = k
    images.append(f); k += 1
N = k
# les trous : le temps du voisin le plus proche (dans la zone que le feu a atteinte autour)
brule = (T < 255).astype(np.uint8)
ferme = cv2.morphologyEx(brule, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
trous = (ferme > 0) & (brule == 0)
if trous.any():
    _, lab = cv2.distanceTransformWithLabels((brule == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(brule > 0); val = np.zeros(lab.max() + 1, np.float32); val[lab[ys, xs]] = T[ys, xs]
    T[trous] = val[lab[trous]]
# un bord propre et régulier (le temps ne recule jamais d'un point à son voisin plus loin du temple : léger lissage)
Tb = T.copy(); m = T < 255
lisse = cv2.GaussianBlur(np.where(m, T, 0), (0, 0), 1.5) / np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5), 1e-3)
T = np.where(m, np.minimum(lisse, 254), 255)
cv2.imwrite(OUT, np.round(T).astype(np.uint8))
print(N, 'images ; brûle :', round(float(m.mean()), 3), '; premières', np.unique(np.round(T))[:5], 'dernière', np.round(T[m]).max())
# contrôle : sur 8 images, le bord rotoscopé (vert) posé sur la vidéo
sel = list(range(30, N, max(1, (N - 30) // 8)))[:8]; vues = []
for i in sel:
    f = cv2.resize(images[i], (W4, y1 - y0))
    bord = ((T[y0:y1] <= i) & (T[y0:y1] < 255)).astype(np.uint8)
    cnt, _ = cv2.findContours(bord, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(f, cnt, -1, (60, 255, 60), 1); cv2.putText(f, str(i), (8, 24), 0, 0.8, (255, 255, 255), 2)
    vues.append(f)
cv2.imwrite(CTRL, np.vstack([np.hstack(vues[j:j + 2]) for j in range(0, len(vues), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
