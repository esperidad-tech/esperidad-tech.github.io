# Pose une image de référence (par exemple le décor des combats) sur une vue en blocs de la maquette, pour voir ce qui ne se superpose pas.
# python3 superpose.py <image de référence> <vue en blocs> <sortie sans extension>
# Écrit <sortie>_moitie.jpg (les deux images mélangées) et <sortie>_traits.jpg (les contours de l'image de référence, en rouge, sur les blocs).
import sys, numpy as np, cv2
ref, blocs, sortie = sys.argv[1], sys.argv[2], sys.argv[3]
T = cv2.imread(ref); B = cv2.imread(blocs); h, w = B.shape[:2]; T = cv2.resize(T, (w, h), interpolation=cv2.INTER_AREA)
Tc = cv2.convertScaleAbs(T, alpha=2.2, beta=6)                      # le décor des combats est une image de nuit : on l'éclaircit
g = cv2.createCLAHE(3.0, (8, 8)).apply(cv2.cvtColor(Tc, cv2.COLOR_BGR2GRAY)); ed = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 1.2), 50, 130)
cv2.imwrite(sortie + '_moitie.jpg', cv2.addWeighted(Tc, .55, B, .45, 0), [cv2.IMWRITE_JPEG_QUALITY, 88])
traits = B.copy(); traits[ed > 0] = (0, 0, 255); cv2.imwrite(sortie + '_traits.jpg', traits, [cv2.IMWRITE_JPEG_QUALITY, 88])
