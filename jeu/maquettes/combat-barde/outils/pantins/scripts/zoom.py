# zoom sur une zone de l'image validée, grille fine (coordonnées de l'image)
import sys, cv2, numpy as np
src, dst, x0, y0, x1, y1 = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); pas = int(sys.argv[7]) if len(sys.argv) > 7 else 20
im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
if im.shape[2] == 4: a = im[..., 3:4] / 255.0; im = (im[..., :3] * a + np.array([70, 120, 70]) * (1 - a)).astype(np.uint8)
c = im[y0:y1, x0:x1]; z = min(1000 / c.shape[1], 1000 / c.shape[0]); v = cv2.resize(c, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
for x in range((x0 // pas + 1) * pas, x1, pas):
    X = int((x - x0) * z); cv2.line(v, (X, 0), (X, v.shape[0]), (0, 255, 255) if x % (pas * 5) == 0 else (0, 140, 140), 1)
    if x % (pas * 2) == 0: cv2.putText(v, str(x), (X + 2, 12), 0, 0.38, (0, 255, 255), 1)
for y in range((y0 // pas + 1) * pas, y1, pas):
    Y = int((y - y0) * z); cv2.line(v, (0, Y), (v.shape[1], Y), (0, 255, 255) if y % (pas * 5) == 0 else (0, 140, 140), 1)
    if y % (pas * 2) == 0: cv2.putText(v, str(y), (2, Y + 12), 0, 0.38, (0, 255, 255), 1)
cv2.imwrite(dst, v, [cv2.IMWRITE_JPEG_QUALITY, 90])
