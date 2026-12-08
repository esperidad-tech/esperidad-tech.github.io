# (v21, R 8 déc. 14 h 38 : « la cage de cristal qui […] passe devant le corbeau. Quand le corbeau il est devant la cage, elle est censée être derrière […] sur
# toutes les vidéos où le corbeau il passe devant le cristal, tu fais un petit découpage, juste un petit rotoscopage avec les bords en fondu ») —
# pour les vidéos où le corbeau se pose DEVANT le cristal (plus près de nous : y > 8,5), un détourage image par image, seulement autour du cristal :
# le corbeau (plus sombre que la peinture) et son feu (bien plus clair), sans les simples lueurs ; bouché, élargi, bords fondus, lissé dans le temps.
# Il est rangé SOUS l'image dans la même vidéo (une bande de BH lignes : la même colonne que l'image), pour rester calé à l'image près ; le jeu redessine
# la vidéo par-dessus le cristal à travers ce détourage (monde.js : DEVANT).
#   python3 v19/devant.py [nom ...]
import cv2, numpy as np, subprocess, json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(ICI, '..', 'site'); VERIF = os.path.join(ICI, 'verif'); sys.path.insert(0, ICI); import sol
CTF = os.path.join(ICI, 'videos.json'); CT = json.load(open(CTF))
X0, X1, Y0, Y1 = 776, 1120, 48, 352; BH = Y1 - Y0   # la boîte du cristal (dans l'image 1920 × 824), et la bande du détourage
W, H = 1920, 824
def fenetre():
    w = np.ones((BH, X1 - X0), np.float32); f = 18
    for i in range(f): k = (i + 0.5) / f; w[i, :] *= k; w[-1 - i, :] *= k; w[:, i] *= k; w[:, -1 - i] *= k
    return w
FEN = fenetre()
noms = sys.argv[1:] or [n for n in json.load(open(os.path.join(ICI, 'gardees.json'))) if CT['piques'][n]['y'] > 8.5]
CT.setdefault('devant', {})
for nom in noms:
    src = os.path.join(SITE, f'corbeau-{nom}.mp4')
    if CT['devant'].get(nom): src = os.path.join(ICI, 'avant-devant', f'corbeau-{nom}.mp4')   # (déjà fait : on repart de la vidéo d'avant)
    cap = cv2.VideoCapture(src); FR = []
    while True:
        ok, f = cap.read()
        if not ok: break
        FR.append(f[:H])
    ref = cv2.imread(os.path.join(SITE, f'corbeau-{nom}-ref.jpg')).astype(np.float32)[Y0:Y1, X0:X1]
    lr = cv2.cvtColor(ref.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    mattes, avant = [], None
    for f in FR:
        r = f[Y0:Y1, X0:X1].astype(np.float32); lf = cv2.cvtColor(f[Y0:Y1, X0:X1], cv2.COLOR_BGR2GRAY).astype(np.float32)
        sombre = cv2.GaussianBlur(lr - lf, (0, 0), 1.5); fort = cv2.GaussianBlur(np.abs(r - ref).max(axis=2), (0, 0), 1.5)
        a = np.maximum(np.clip((sombre - 22) / 25, 0, 1), np.clip((fort - 95) / 40, 0, 1))
        a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        a = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        a = cv2.GaussianBlur(a, (0, 0), 3.5) * FEN
        if avant is not None: a = 0.7 * a + 0.3 * avant
        avant = a; mattes.append(a)
    aire = [float((m > 0.5).mean()) for m in mattes]; mx = max(aire)
    print(nom, 'part de la boîte devant le cristal : max', round(mx, 3), flush=True)
    if mx < 0.01: CT['devant'][nom] = 0; continue
    os.makedirs(os.path.join(ICI, 'avant-devant'), exist_ok=True)
    gard = os.path.join(ICI, 'avant-devant', f'corbeau-{nom}.mp4')
    if not os.path.exists(gard): os.replace(src, gard)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H + BH}', '-r', '24', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(SITE, f'corbeau-{nom}.mp4')], stdin=subprocess.PIPE)
    for f, a in zip(FR, mattes):
        bande = np.zeros((BH, W, 3), np.uint8); bande[:, X0:X1] = (np.clip(a, 0, 1) * 255).astype(np.uint8)[:, :, None]
        p.stdin.write(np.vstack([f, bande]).tobytes())
    p.stdin.close(); p.wait()
    CT['devant'][nom] = 1
    # la vérification : l'image où le détourage est le plus grand
    k = int(np.argmax(aire)); v = FR[k].copy(); zone = v[Y0:Y1, X0:X1].astype(np.float32); m = mattes[k][:, :, None]
    v[Y0:Y1, X0:X1] = (zone * (0.35 + 0.65 * m) + np.array([0, 0, 255]) * (1 - m) * 0.25).astype(np.uint8)
    cv2.rectangle(v, (X0, Y0), (X1, Y1), (0, 255, 255), 1); cv2.imwrite(os.path.join(VERIF, f'devant-{nom}.jpg'), cv2.resize(v[:400, 600:1300], (700, 400)))
CT['devantBoite'] = [X0, X1, Y0, Y1, H, BH]
json.dump(CT, open(CTF, 'w'), indent=1)
