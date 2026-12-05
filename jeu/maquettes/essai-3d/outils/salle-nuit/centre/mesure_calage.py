# mesure_calage.py <image calée> [masque valide] : de combien de points l'image calée est-elle encore décalée de la peinture du jeu, carreau par carreau ?
# (la peinture du jeu = site/nuit/fond.jpg : sans le petit personnage qui est sur l'image b5e242e6)
import cv2, numpy as np, sys
W, H = 2192, 936
P = cv2.resize(cv2.imread('/tmp/essai3d/site/nuit/fond.jpg'), (W, H), interpolation=cv2.INTER_AREA); C = cv2.imread(sys.argv[1])
V = cv2.imread(sys.argv[2], 0) if len(sys.argv) > 2 else np.full((H, W), 255, np.uint8)
def detail(im): g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); g = g - cv2.GaussianBlur(g, (0, 0), 6); return cv2.GaussianBlur(g, (0, 0), 1.0)
dp, dc = detail(P), detail(C); T = 96; han = cv2.createHanningWindow((T, T), cv2.CV_32F); R = []
carte = np.zeros((H // T, W // T), np.float32)
for j in range(H // T):
    for i in range(W // T):
        y, x = j * T, i * T
        if V[y:y + T, x:x + T].min() < 128: carte[j, i] = np.nan; continue
        a, b = dp[y:y + T, x:x + T], dc[y:y + T, x:x + T]
        if a.std() < 1.2: carte[j, i] = np.nan; continue   # (rien à comparer : ciel, sol uni)
        (dx, dy), rep = cv2.phaseCorrelate(a, b, han); d = float(np.hypot(dx, dy)); carte[j, i] = d if rep > 0.08 else np.nan
        if rep > 0.08: R.append((d, x + T // 2, y + T // 2, dx, dy, rep))
d = np.array([r[0] for r in R]); print('%d carreaux comparés : décalage médian %.2f point, 9 sur 10 sous %.2f, le pire %.2f' % (len(d), np.median(d), np.percentile(d, 90), d.max()))
for r in sorted(R, reverse=True)[:6]: print('   le pire : %.2f point en (%d, %d) [dx %.2f dy %.2f, sûr à %.2f]' % r)
np.set_printoptions(linewidth=250, precision=1, suppress=True); print(carte)
