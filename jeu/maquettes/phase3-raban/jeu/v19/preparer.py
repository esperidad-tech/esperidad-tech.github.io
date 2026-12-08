# (v19, R 8 déc. 13 h 05 : « les vidéos […] elles sont bien, mais le corbeau, il est pas pile poil au-dessus de la fontaine […] tes vidéos, elles sont
# valables, tu peux les mettre telles quelles. Tu les cales pile poil. Tu n'as pas besoin de faire d'effet dessus ») — toutes les vidéos du corbeau :
# chaque image recalée sur la peinture (comme v9/preparer_v12.py), la vidéo entière (8 s), sa première image comme référence ; puis LÀ OÙ IL SE POSE,
# mesuré dans la vidéo (le plus fort éclat de lumière au sol juste après le choc), en mètres dans la salle : c'est le centre des dégâts (regles.js).
#   python3 v19/preparer.py [nom ...]      (les noms : SOURCES ci-dessous ; sans nom : toutes)
import cv2, numpy as np, subprocess, json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import sol
O = os.path.join(ICI, '..', '..', 'origine', 'videos'); SITE = os.path.join(ICI, '..', 'site'); VERIF = os.path.join(ICI, 'verif'); os.makedirs(VERIF, exist_ok=True)
SOURCES = json.load(open(os.path.join(ICI, 'sources.json')))   # nom → fichier dans origine/videos
quels = sys.argv[1:] or list(SOURCES)
def grad(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    m = np.sqrt(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) ** 2)
    return cv2.GaussianBlur(m / (m.mean() + 1e-6), (0, 0), 1.2)
ref = cv2.resize(cv2.imread(os.path.join(SITE, 'zone-lanterne-m-ref.jpg')), (2206, 946), interpolation=cv2.INTER_CUBIC)
s = 0.5; refp = cv2.resize(ref, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); Gref = grad(refp)
CTF = os.path.join(ICI, 'videos.json'); CT = json.load(open(CTF)) if os.path.exists(CTF) else {}
# le sol de la salle, vu dans la vidéo (1103 × 473) : là où peut tomber le corbeau
w5, h5 = 1103, 473; SOLV = np.zeros((h5, w5), np.uint8)
for j in range(h5):
    for i in range(w5):
        g = sol.solDeVideo((i + 0.5) / w5, (j + 0.5) / h5)
        if g and 2.5 < g[0] < 21.5 and 0.5 < g[1] < 18.5: SOLV[j, i] = 1
def lum(im): return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
for nom in quels:
    src = os.path.join(O, SOURCES[nom]); cap = cv2.VideoCapture(src); FR = []
    while True:
        ok, f = cap.read()
        if not ok: break
        FR.append(f)
    H, W = FR[0].shape[:2]; Wp = np.eye(2, 3, dtype=np.float32); cales = []
    for f in FR:
        fp = cv2.resize(f, (refp.shape[1], refp.shape[0]), interpolation=cv2.INTER_AREA)
        al = cv2.warpAffine(fp, Wp, (refp.shape[1], refp.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        calme = (np.abs(cv2.GaussianBlur(al, (0, 0), 2).astype(np.int16) - cv2.GaussianBlur(refp, (0, 0), 2).astype(np.int16)).max(axis=2) < 28).astype(np.uint8)
        try:
            _, Wn = cv2.findTransformECC(Gref, grad(fp), Wp.copy(), cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-6), calme, 5)
            if np.abs(Wn[:, :2] - Wp[:, :2]).max() < 0.02 and np.abs(Wn[:, 2] - Wp[:, 2]).max() < 5: Wp = Wn
        except cv2.error: pass
        Wf = Wp.copy(); Wf[:, 2] /= s; Wf[0, 2] *= W / ref.shape[1]; Wf[1, 2] *= H / ref.shape[0]
        cales.append(cv2.warpAffine(f, Wf, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE))
    # le choc : le saut de « ce qui a changé »
    r0 = cv2.GaussianBlur(cv2.resize(cales[0], (w5, h5)), (0, 0), 1.5).astype(np.int16)
    petites = [cv2.resize(f, (w5, h5)) for f in cales]
    cov = np.array([float((np.abs(cv2.GaussianBlur(f, (0, 0), 1.5).astype(np.int16) - r0).max(axis=2) > 30).mean()) for f in petites])
    saut = np.array([cov[i] - cov[max(0, i - 3)] for i in range(len(cov))]); fr = int(np.argmax(saut))
    while fr > 0 and cov[fr - 1] < cov[fr] and saut[fr - 1] > 0.3 * saut[fr]: fr -= 1
    # là où il se pose : l'éclat de lumière au sol, juste après le choc (somme sur 6 images), dans la salle
    l0 = lum(petites[0]); acc = np.zeros((h5, w5), np.float32)
    for k in range(fr, min(len(petites), fr + 7)): acc += np.clip(lum(petites[k]) - l0, 0, None)
    acc = cv2.GaussianBlur(acc, (0, 0), 9) * SOLV
    j, i = np.unravel_index(np.argmax(acc), acc.shape); m = acc >= 0.85 * acc[j, i]
    ys, xs = np.nonzero(m); wts = acc[m]; a, b = (float((xs * wts).sum() / wts.sum()) + 0.5) / w5, (float((ys * wts).sum() / wts.sum()) + 0.5) / h5
    if nom in CT.get('poses', {}): a, b = sol.videoDeSol(*CT['poses'][nom])   # (une place corrigée à la main, si la mesure se trompe)
    gx, gy = sol.solDeVideo(a, b)
    duree = len(cales) / 24
    CT.setdefault('piques', {})[nom] = {'frappe': round(fr / 24, 3), 'duree': round(duree, 3), 'coupe': 0.0, 'x': round(gx, 2), 'y': round(gy, 2)}
    print(nom, CT['piques'][nom], flush=True)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=1920:824:flags=lanczos',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(SITE, f'corbeau-{nom}.mp4')], stdin=subprocess.PIPE)
    for g in cales: p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait()
    cv2.imwrite(os.path.join(SITE, f'corbeau-{nom}-ref.jpg'), cv2.resize(cales[0], (1920, 824), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # la vérification : l'image du choc (+ 0,25 s), avec la place mesurée et les ronds des dégâts
    v = cv2.resize(cales[min(len(cales) - 1, fr + 6)], (960, 412)); cx, cy = int(a * 960), int(b * 412)
    for r, c in [(3.0, (0, 0, 255)), (5.5, (0, 140, 255)), (8.0, (0, 255, 255)), (10.5, (255, 255, 255))]:
        pts = np.array([[sol.videoDeSol(gx + r * np.cos(t), gy + r * np.sin(t))] for t in np.linspace(0, 2 * np.pi, 72)]) * [960, 412]
        cv2.polylines(v, [pts.astype(np.int32)], True, c, 1)
    cv2.drawMarker(v, (cx, cy), (0, 255, 0), cv2.MARKER_CROSS, 24, 2); cv2.putText(v, f'{nom} ({gx:.1f}, {gy:.1f})', (8, 24), 0, 0.7, (0, 255, 0), 2)
    cv2.imwrite(os.path.join(VERIF, f'{nom}.jpg'), v)
json.dump(CT, open(CTF, 'w'), indent=1)
