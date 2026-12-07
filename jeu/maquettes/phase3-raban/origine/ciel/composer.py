# Le ciel ajouté au-dessus de la peinture : on garde la peinture d'origine pixel pour pixel, on ne prend au résultat
# de Nano Banana que la bande du haut (883 px), recalée sur la peinture (SIFT sur la partie commune), avec un fondu de 50 px.
import sys, cv2, numpy as np
res = cv2.imread(sys.argv[1]); P = cv2.imread('/home/claude/salle-phase3.jpg'); W, H = P.shape[1], P.shape[0]; BAND = 883
R = cv2.resize(res, (W, H + BAND), interpolation=cv2.INTER_LANCZOS4)
# recalage : la partie peinture du résultat contre la peinture
a = cv2.resize(R[BAND:BAND + 900], None, fx=0.5, fy=0.5); b = cv2.resize(P[:900], None, fx=0.5, fy=0.5)
s = cv2.SIFT_create(4000); k1, d1 = s.detectAndCompute(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), None); k2, d2 = s.detectAndCompute(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
m = [x for x, y in cv2.BFMatcher().knnMatch(d1, d2, k=2) if x.distance < 0.7 * y.distance]
src = np.float32([k1[x.queryIdx].pt for x in m]) * 2; dst = np.float32([k2[x.trainIdx].pt for x in m]) * 2
A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3)
print('appariements', len(m), int(inl.sum()), 'décalage', A[:, 2].round(1), 'échelle', round(float(np.hypot(A[0, 0], A[1, 0])), 4))
A2 = A.copy(); A2[1, 2] += BAND - A[1, 0] * 0 ; # la même transformation, exprimée dans l'image entière (y décalé de BAND)
M = np.array([[A[0, 0], A[0, 1], A[0, 2] - A[0, 1] * BAND], [A[1, 0], A[1, 1], A[1, 2] - A[1, 1] * BAND + BAND]])
Rw = cv2.warpAffine(R, M, (W, H + BAND), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
out = np.zeros((H + BAND, W, 3), np.uint8); out[BAND:] = P; out[:BAND] = Rw[:BAND]
F = 50; k = np.linspace(0, 1, F)[:, None, None]
out[BAND:BAND + F] = (Rw[BAND:BAND + F] * (1 - k) + P[:F] * k).astype(np.uint8)
cv2.imwrite(sys.argv[2], out, [cv2.IMWRITE_JPEG_QUALITY, 92]); print('ok', out.shape)
