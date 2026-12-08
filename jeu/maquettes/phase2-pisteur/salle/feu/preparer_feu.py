# La nappe de feu de la phase 2 du Pisteur (Romain, 6 décembre, 17 h 56 : « beaucoup plus jolie, comme la phase 2 de l'autre côté ;
# à la limite, génère sur Higgsfield ») : une vidéo Seedance 2.5 faite d'après la peinture du temple (job b13cbde7, 8 s, 1080p, 21:9) :
# le feu jaillit sous la grande porte, la nappe couvre tout le sol, brûle, puis s'éteint.
#  1. le recalage : la caméra de la vidéo ne bouge pas (mesuré : le même décalage à toutes les images) ; une seule transformation
#     (ECC sur les contours, qui ne changent pas quand le feu éclaire) la pose au pixel sur la peinture ;
#  2. la vidéo du jeu : toute la peinture, à moitié de taille (2192 × 936), mp4 + webm ; sa première image (feu-ref.jpg) : le jeu ne
#     montre de la vidéo que ce qui en diffère ;
#  3. les règles (feu.json) : pour chaque case du sol (un quart de pas), quand le feu y arrive et quand il s'y éteint ; la courbe de sa
#     lumière (pour éclairer les personnages).
import os, sys, json, subprocess, numpy as np, cv2
ICI = os.path.dirname(os.path.abspath(__file__)); SALLE = os.path.dirname(ICI); sys.path.insert(0, SALLE)
from temple import W, H, pix, SALLE as S
SRC = os.path.join(ICI, 'higgsfield-feu-b13cbde7.mp4'); OUT = os.path.join(SALLE, 'site', 'feu'); os.makedirs(OUT, exist_ok=True)
cap = cv2.VideoCapture(SRC); FR = []
while True:
    ok, f = cap.read()
    if not ok: break
    FR.append(f)
fps = 24.0; h, w = FR[0].shape[:2]
pt = cv2.imread(os.path.join(SALLE, 'peinture', 'placee.png'))[:, 8:4376]; ref = cv2.resize(pt, (w, h), interpolation=cv2.INTER_AREA)
def grad(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    m = np.sqrt(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) ** 2)
    return cv2.GaussianBlur(m / (m.mean() + 1e-6), (0, 0), 1.5)
G0 = grad(ref); Ws = []
for k in (0, 24, 168, len(FR) - 1):
    Wk = np.eye(2, 3, dtype=np.float32)
    _, Wk = cv2.findTransformECC(G0, grad(FR[k]), Wk, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-6), None, 5); Ws.append(Wk)
Wm = np.median(np.array(Ws), axis=0); print('recalage (vidéo -> peinture)', np.round(Wm, 5).tolist())
# (le morceau de peinture envoyé : x de 8 à 4376 ; la vidéo du jeu : toute la peinture à moitié de taille)
OW, OH = W // 2, H // 2; sx = 4368 / w
A = np.array([[sx * 0.5, 0, 4.0], [0, (1872 / h) * 0.5, 0], [0, 0, 1]], np.float64)   # (vidéo recalée -> moitié de la peinture)
Wv = np.vstack([Wm, [0, 0, 1]]).astype(np.float64)                                        # (vidéo recalée -> vidéo brute)
M = (A @ np.linalg.inv(Wv))[:2]                                                            # (vidéo brute -> moitié de la peinture)
def poser(f): return cv2.warpAffine(f, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
OUTF = [poser(f) for f in FR]
cv2.imwrite(os.path.join(OUT, 'feu-ref.jpg'), OUTF[0], [cv2.IMWRITE_JPEG_QUALITY, 92])
REFAIRE = not os.path.exists(os.path.join(OUT, 'feu.mp4')) or '--videos' in sys.argv   # (les vidéos ne changent pas : on ne les refait qu'à la demande)
def ecrire(nom, args):
    if not REFAIRE: return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (OW, OH), '-r', '24', '-i', '-'] + args + [os.path.join(OUT, nom)], stdin=subprocess.PIPE)
    for f in OUTF: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
ecrire('feu.mp4', ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an'])
ecrire('feu.webm', ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '36', '-deadline', 'realtime', '-cpu-used', '8', '-row-mt', '1', '-pix_fmt', 'yuv420p', '-an'])
# ---------- les règles : quand le feu arrive, quand il s'éteint, case par case ----------
R0 = cv2.GaussianBlur(OUTF[0], (0, 0), 3).astype(np.int16)
PAS = 0.25; xs = np.arange(S['x0'] + PAS / 2, S['x1'], PAS); ys = np.arange(S['y0'] + PAS / 2, S['y1'], PAS)
U = np.zeros((len(ys), len(xs)), np.int32); V = np.zeros_like(U)
for j, y in enumerate(ys):
    for i, x in enumerate(xs):
        u, v = pix(x, y, 0.0); U[j, i] = int(np.clip(u * 0.5, 0, OW - 1)); V[j, i] = int(np.clip(v * 0.5, 0, OH - 1))
dans = (V > 0) & (V < OH - 1)
# (8 déc., 12 h 57, Romain : « calcule image par image la zone de la flamme : elle n'arrive pas au même endroit partout, vu qu'elle est un peu
#  en arc de cercle ; il faut que ce soit vraiment précis ». Avant, on prenait tout ce qui changeait par rapport à la première image : la
#  LUEUR de la lave, qui rosit le marbre devant elle, comptait déjà comme du feu — on brûlait jusqu'à 2 ou 3 pas devant la lave qu'on voit.
#  Mesuré sur la vidéo : le marbre, même éclairé par la lueur, reste sombre (clarté 65 à 145 sur 255) ; la lave, elle, est éclatante
#  (clarté 240 à 255, orange). Maintenant, image par image : une case est en feu quand la LAVE est sous ses pieds — clarté de plus de
#  190, et 40 de plus qu'au départ (les reflets clairs du marbre ne comptent pas) —, au moins 3 images de suite (1/8 s).)
CH = np.zeros((len(FR), len(ys), len(xs)), bool); LUM = []
Vref = cv2.GaussianBlur(OUTF[0], (0, 0), 1.5).max(axis=2).astype(np.int16)
for k, f in enumerate(OUTF):
    fb = cv2.GaussianBlur(f, (0, 0), 1.5); Vk = fb.max(axis=2).astype(np.int16)
    lave = (Vk > 190) & (Vk - Vref > 40); CH[k] = lave[V, U] & dans
    d = np.abs(cv2.GaussianBlur(f, (0, 0), 3).astype(np.int16) - R0).max(axis=2)   # (la lumière : tout ce que le feu change, lueur comprise)
    LUM.append(round(float((d > 40)[V, U][dans].mean()), 3))
ARR = np.full(CH.shape[1:], -1.0); FIN = np.full(CH.shape[1:], -1.0)
for j in range(CH.shape[1]):
    for i in range(CH.shape[2]):
        s_ = CH[:, j, i].astype(np.int32); dur = np.convolve(s_, np.ones(3, int), 'valid') == 3   # (au moins 3 images de suite)
        if dur.any():
            k0 = int(np.argmax(dur)); k1 = len(dur) - 1 - int(np.argmax(dur[::-1])) + 2
            ARR[j, i] = round(k0 / fps, 3); FIN[j, i] = round(k1 / fps, 3)
pris = ARR >= 0
print('cases du sol prises par le feu : %.0f %%' % (100 * pris[dans].mean()), '; arrivée : %.2f à %.2f s' % (ARR[pris].min(), ARR[pris].max()), '; fin : %.2f à %.2f s' % (FIN[pris].min(), FIN[pris].max()))
# ---------- le temps du jeu (Romain, 8 déc., 11 h 27 : « la vague, tu peux mettre directement la vidéo telle quelle ; tu la laisses jusqu'au bout ;
# pas besoin de faire d'effet ou de quoi que ce soit ; tu mets les zones de protection derrière les piliers, comme tu as fait ») ----------
# s : le temps du feu, depuis qu'il part du palier ; la vidéo : T0 + s, à sa vitesse, jusqu'à sa dernière image. Chaque case brûle de l'arrivée
# de la lave à son départ, tels qu'on les voit dans la vidéo. (Le ralenti et le rideau du matin sont enlevés.)
T0, S1, K = 1.0, 99.0, 1.0
ARS = np.where(pris, ARR - T0, -1.0)
FS = np.where(pris, np.maximum(FIN - T0, ARS + 0.4), -1.0)
DUREE = round(len(FR) / fps - T0 - 0.05, 2)
LS = [round(float(LUM[min(len(LUM) - 1, int(round((T0 + s_) * fps)))]), 3) for s_ in np.arange(0, DUREE + 0.05, 0.05)]
print('le feu, en temps du jeu : arrivée %.2f à %.2f s, fin %.2f à %.2f s, durée %.2f s' % (ARS[pris].min(), ARS[pris].max(), FS[pris].min(), FS[pris].max(), DUREE))
J = {'source': 'higgsfield seedance_2_5 b13cbde7-403a-49c3-ba5e-9d10729bf5e3', 'fps': fps, 'images': len(FR), 'video': round(len(FR) / fps, 3),
     'T0': T0, 'S1': S1, 'K': K, 'duree': DUREE, 'ow': OW, 'oh': OH,
     'pas': PAS, 'x0': S['x0'], 'y0': S['y0'], 'nx': len(xs), 'ny': len(ys), 'arr': ARS.flatten().round(3).tolist(), 'fin': FS.flatten().round(3).tolist(),
     'dl': 0.05, 'lumiere': LS}
json.dump(J, open(os.path.join(OUT, 'feu.json'), 'w'), separators=(',', ':'))
print('lumière', LS[::10]); print({f: os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)})
