# Les trois nouvelles grosses zones (Seedance 2.5, 7 déc. 19 h 10, « bien rouges, encore plus folles ») → le jeu :
#  vidéo 1920 × 823 (plus légère à décoder que la 4K réduite de la v4 : le jeu doit tenir 30 images par seconde), une image clé par seconde,
#  sa première image en petit, son calage contrôlé sur zoneB (écart < 1 px attendu), ses temps (l'éruption, le sol couvert).
import cv2, numpy as np, subprocess, json, os
ICI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(ICI, 'brut'); SITE = os.path.join(ICI, '..', 'site')
def grad(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    m = np.sqrt(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) ** 2)
    return cv2.GaussianBlur(m / (m.mean() + 1e-6), (0, 0), 1.5)
c0 = cv2.VideoCapture(os.path.join(ICI, '..', 'videos', 'zoneB.mp4')); ok, old = c0.read(); G0 = grad(old)
T = {}
for n in ['lanterne', 'statue', 'fontaine']:
    src = os.path.join(B, f'zone-{n}.mp4'); cap = cv2.VideoCapture(src); FR = []
    while True:
        ok, f = cap.read()
        if not ok: break
        FR.append(f)
    W = np.eye(2, 3, dtype=np.float32); _, W = cv2.findTransformECC(G0, grad(cv2.resize(FR[0], (2206, 946))), W, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-6), None, 5)
    pts = np.array([[0, 0, 1], [2205, 945, 1], [1103, 473, 1]], np.float32); dep = np.abs((pts @ W.T) - pts[:, :2]).max()
    ref = cv2.GaussianBlur(FR[0], (0, 0), 2).astype(np.int16); cov = []
    for f in FR:
        d = np.abs(cv2.GaussianBlur(f, (0, 0), 2).astype(np.int16) - ref).max(axis=2); cov.append(float((d > 30).mean()))
    cov = np.array(cov); mx = cov.max(); e = int(np.argmax(cov > 0.04)); fo = int(np.argmax(cov > 0.7 * mx)); fin = len(cov) - 1 - int(np.argmax(cov[::-1] > 0.1 * mx))
    T[n] = {'eruption': round(e / 24, 2), 'frappe': round(fo / 24, 2), 'fin': round(fin / 24, 2), 'duree': round(len(FR) / 24, 3), 'calage_px': round(float(dep), 2), 'couverture': [round(c, 2) for c in cov[::6]]}
    print(n, {k: v for k, v in T[n].items() if k != 'couverture'}, 'max', round(mx, 2))
    out = os.path.join(SITE, f'zone-{n}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf', 'scale=1920:824:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', 'select=eq(n\\,0)', '-vframes', '1', '-q:v', '2', os.path.join(SITE, f'zone-{n}-ref.jpg')], check=True)
json.dump(T, open(os.path.join(ICI, 'zones.json'), 'w'), indent=1)
print({f: os.path.getsize(os.path.join(SITE, f)) for f in sorted(os.listdir(SITE)) if f.startswith('zone-')})
