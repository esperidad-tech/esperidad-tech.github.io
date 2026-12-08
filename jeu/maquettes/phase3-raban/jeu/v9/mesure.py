# (v10) d'abord : est-ce que la caméra bouge dans les vidéos du piqué ? (calage de chaque image sur la première)
import cv2, numpy as np, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(ICI, '..', '..', 'origine', 'videos', 'v10'); SITE = os.path.join(ICI, '..', 'site')
def grad(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    m = np.sqrt(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) ** 2)
    return cv2.GaussianBlur(m / (m.mean() + 1e-6), (0, 0), 1.5)
ref = cv2.resize(cv2.imread(os.path.join(SITE, 'zone-lanterne-m-ref.jpg')), (2206, 946), interpolation=cv2.INTER_CUBIC)
for n in range(4):
    cap = cv2.VideoCapture(os.path.join(O, f'corbeau-{n}.mp4')); FR = []
    while True:
        ok, f = cap.read()
        if not ok: break
        FR.append(f)
    s = 0.5; G = lambda im: grad(cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))
    W = np.eye(2, 3, dtype=np.float32)
    try: _, W = cv2.findTransformECC(G(ref), G(FR[0]), W, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-6), None, 5)
    except cv2.error as e: print('ECC ref ratée', e)
    pts = np.array([[0, 0, 1], [1103, 473, 1], [551, 236, 1]], np.float32); dep0 = np.abs((pts @ W.T) - pts[:, :2]).max() / s
    G0 = G(FR[0]); r0 = cv2.GaussianBlur(FR[0], (0, 0), 2).astype(np.int16); deps = []; cov = []
    for i, f in enumerate(FR):
        d = np.abs(cv2.GaussianBlur(f, (0, 0), 2).astype(np.int16) - r0).max(axis=2); cov.append(float((d > 30).mean()))
        if i % 4 == 0:
            Wi = np.eye(2, 3, dtype=np.float32)
            try: _, Wi = cv2.findTransformECC(G0, G(f), Wi, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), None, 5); deps.append(round(float(np.abs((pts @ Wi.T) - pts[:, :2]).max() / s), 1))
            except cv2.error: deps.append(-1)
    print(f'corbeau-{n}', len(FR), 'calage sur la peinture', round(float(dep0), 2), 'px')
    print('  décalage (px, toutes les 4 images):', deps)
    print('  couverture (toutes les 6 images):', [round(c, 2) for c in cov[::6]])
