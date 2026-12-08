# (v19) pour pointer à l'œil où le corbeau se pose : l'image du choc avec la grille du sol de la salle (tous les 2 m), et la place retenue
import cv2, numpy as np, json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import sol
SITE = os.path.join(ICI, '..', 'site'); CT = json.load(open(os.path.join(ICI, 'videos.json')))
def grille(nom, decal=(0.0, 0.25, 0.6), sortie=None):
    t = CT['piques'][nom]; cap = cv2.VideoCapture(os.path.join(SITE, f'corbeau-{nom}.mp4')); ims = []
    for d in decal:
        cap.set(cv2.CAP_PROP_POS_MSEC, (t['frappe'] + d) * 1000); ok, f = cap.read(); f = cv2.resize(f, (960, 412)); ims.append(f)
    for f in ims:
        for x in range(2, 23, 2):
            pts = np.array([sol.videoDeSol(x, y) for y in np.linspace(0.5, 18.5, 40)]) * [960, 412]; cv2.polylines(f, [pts.astype(np.int32)], False, (255, 255, 0) if x % 4 == 0 else (120, 120, 0), 1)
        for y in range(2, 19, 2):
            pts = np.array([sol.videoDeSol(x, y) for x in np.linspace(2, 22, 40)]) * [960, 412]; cv2.polylines(f, [pts.astype(np.int32)], False, (255, 0, 255) if y % 4 == 0 else (120, 0, 120), 1)
        for x in range(4, 21, 4):
            for y in range(4, 17, 4):
                a, b = sol.videoDeSol(x, y); cv2.putText(f, f'{x},{y}', (int(a * 960) + 2, int(b * 412) - 2), 0, 0.33, (255, 255, 255), 1)
        if 'x' in t:
            a, b = sol.videoDeSol(t['x'], t['y']); cv2.drawMarker(f, (int(a * 960), int(b * 412)), (0, 255, 0), cv2.MARKER_CROSS, 20, 2)
    out = np.vstack(ims); cv2.putText(out, nom, (8, 22), 0, 0.7, (0, 255, 255), 2)
    cv2.imwrite(sortie or os.path.join(ICI, 'verif', f'grille-{nom}.jpg'), out, [cv2.IMWRITE_JPEG_QUALITY, 80])
if __name__ == '__main__':
    for n in sys.argv[1:]: grille(n)
