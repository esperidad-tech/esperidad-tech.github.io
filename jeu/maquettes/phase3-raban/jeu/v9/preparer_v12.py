# (v12, R 8 déc. 9 h 43 : « les zones […] très très moches […] il faut les refaire […] des zones rondes […] un énorme corbeau qui se pose dans
# la zone et qui défonce tout, avec un magnifique effet ») — les quatre piqués refaits : le corbeau géant qui se pose, une onde de choc ronde
# (Seedance 2.5, 21:9, 1080p, 8 s, faits sur la peinture : origine/videos/v12/corbeau-<n>.mp4).
# La caméra de Seedance bouge parfois un peu au moment de l'impact (un petit zoom, une secousse) : chaque image est recalée sur la peinture
# (ECC sur les contours, en ne regardant que ce qui n'a pas changé), sinon le jeu montrerait toute la salle « qui a changé ».
# Puis : 1920 × 824, la toute première image comme référence (on ne montre que ce qui change), leurs temps ; (v15) en entier (avant : coupées 1,2 s avant la frappe).
import cv2, numpy as np, subprocess, json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(ICI, '..', '..', 'origine', 'videos', 'v12'); SITE = os.path.join(ICI, '..', 'site')
NOMS = ['lanterne', 'statue', 'fontaine', 'arbre']
quels = [int(a) for a in sys.argv[1:]] or [0, 1, 2, 3]
def grad(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    m = np.sqrt(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) ** 2)
    return cv2.GaussianBlur(m / (m.mean() + 1e-6), (0, 0), 1.2)
ref = cv2.resize(cv2.imread(os.path.join(SITE, 'zone-lanterne-m-ref.jpg')), (2206, 946), interpolation=cv2.INTER_CUBIC)
s = 0.5; refp = cv2.resize(ref, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); Gref = grad(refp)
CT = json.load(open(os.path.join(ICI, 'videos.json')))
for n in quels:
    nom = NOMS[n]; src = os.path.join(O, f'corbeau-{n}.mp4'); cap = cv2.VideoCapture(src); FR = []
    while True:
        ok, f = cap.read()
        if not ok: break
        FR.append(f)
    H, W = FR[0].shape[:2]; Wp = np.eye(2, 3, dtype=np.float32); cales = []; deps = []
    for i, f in enumerate(FR):
        fp = cv2.resize(f, (refp.shape[1], refp.shape[0]), interpolation=cv2.INTER_AREA)
        # ce qui n'a pas changé (après le calage d'avant) : c'est là-dessus qu'on cale
        al = cv2.warpAffine(fp, Wp, (refp.shape[1], refp.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        calme = (np.abs(cv2.GaussianBlur(al, (0, 0), 2).astype(np.int16) - cv2.GaussianBlur(refp, (0, 0), 2).astype(np.int16)).max(axis=2) < 28).astype(np.uint8)
        try:
            _, Wn = cv2.findTransformECC(Gref, grad(fp), Wp.copy(), cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-6), calme, 5)
            if np.abs(Wn[:, :2] - Wp[:, :2]).max() < 0.02 and np.abs(Wn[:, 2] - Wp[:, 2]).max() < 5: Wp = Wn   # (une secousse de quelques pixels, pas un saut absurde)
        except cv2.error: pass
        pts = np.array([[0, 0, 1], [refp.shape[1], refp.shape[0], 1]], np.float32); deps.append(float(np.abs(pts @ Wp.T - pts[:, :2]).max() / s))
        Wf = Wp.copy(); Wf[:, 2] /= s   # (à la taille de la vidéo)
        g = cv2.warpAffine(f, Wf, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        cales.append(g)
    print(nom, 'décalages (px) :', [round(d, 1) for d in deps[::8]])
    # les temps : la part de l'image qui change
    r0 = cv2.GaussianBlur(cv2.resize(ref, (1103, 473)), (0, 0), 1.5).astype(np.int16)
    cov = np.array([float((np.abs(cv2.GaussianBlur(cv2.resize(f, (1103, 473)), (0, 0), 1.5).astype(np.int16) - r0).max(axis=2) > 30).mean()) for f in cales])
    saut = np.array([cov[i] - cov[max(0, i - 3)] for i in range(len(cov))]); fr = int(np.argmax(saut))
    while fr > 0 and cov[fr - 1] < cov[fr] and saut[fr - 1] > 0.3 * saut[fr]: fr -= 1
    mx = cov.max(); fin = fr + int(np.argmax(cov[fr:] < 0.06 * mx)); duree = min(len(cales) / 24, fin / 24 + 0.35)
    # (v15, R 8 déc. 11 h 53 : « j'aimerais bien que la vidéo des piqués de corbeaux, elle soit pas coupée […] qu'on voie la vidéo en entier »)
    # plus de coupe : toute la vidéo, de la première image (le corbeau arrive du ciel) à la dernière (8 s)
    d0 = 0.0; duree = len(cales) / 24
    CT['piques'][nom] = {'frappe': round(fr / 24 - d0, 3), 'duree': round(duree - d0, 3), 'coupe': round(d0, 3)}
    print(nom, CT['piques'][nom], 'couverture', [round(c, 2) for c in cov[::12]])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=1920:824:flags=lanczos',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(SITE, f'corbeau-{nom}.mp4')], stdin=subprocess.PIPE)
    for g in cales: p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()
    cv2.imwrite(os.path.join(SITE, f'corbeau-{nom}-ref.jpg'), cv2.resize(cales[0], (1920, 824), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump(CT, open(os.path.join(ICI, 'videos.json'), 'w'), indent=1)
