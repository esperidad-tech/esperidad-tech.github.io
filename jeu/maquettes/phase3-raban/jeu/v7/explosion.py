# (v7, R 7 déc. 22 h 28 : « l'effet qui explose sur le héros qui n'a pas mis son bouclier est vraiment très très moche, il faut le refaire »)
# La nouvelle explosion : Seedance 2.5 (job 695a8870, 1:1, 1080p, 5 s ; v7/explo/e2.mp4) : une boule de feu rouge-orangé avec son anneau de choc
# et des braises. On saute le grand flash blanc (0,33–0,67 s : un carré blanc), on garde 0,83 → 4,5 s, accéléré 1,75 fois (≈ 2,1 s) ; le feu
# remplit tout le cadre au bout d'1,5 s : on l'arrondit (bord doux) et on le pose au milieu d'un cadre noir 1,6 fois plus grand, pour qu'il
# ne soit jamais coupé. Sortie : site/explosion.mp4 (720 × 720, une image clé par seconde).
import cv2, numpy as np, subprocess, os, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); TMP = '/tmp/explo-img'; shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
cap = cv2.VideoCapture(os.path.join(ICI, 'explo', 'e2.mp4')); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
N = 720; c = int(N / 1.6); yy, xx = np.mgrid[0:c, 0:c]; d = np.hypot(xx - c / 2, yy - c / 2) / c
masque = (1 - np.clip((d - 0.36) / 0.14, 0, 1)) ** 2; masque = masque[..., None]
debut, fin, vit = int(0.83 * 24), int(4.5 * 24), 1.75
k = 0; t = float(debut)
while t <= fin:
    f = cv2.resize(F[int(t)], (c, c), interpolation=cv2.INTER_AREA).astype(np.float32) * masque
    # les premières images : la fin du flash blanc
    pass   # (la sortie du flash, blanche, garde toute sa force : c'est l'éclair de l'impact)
    out = np.zeros((N, N, 3), np.float32); o = (N - c) // 2; out[o:o + c, o:o + c] = f
    cv2.imwrite(os.path.join(TMP, f'{k:04d}.png'), np.clip(out, 0, 255).astype(np.uint8)); k += 1; t += vit
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', os.path.join(TMP, '%04d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-g', '24',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(ICI, '..', 'site', 'explosion.mp4')], check=True)
print(k, 'images', round(k / 24, 2), 's', os.path.getsize(os.path.join(ICI, '..', 'site', 'explosion.mp4')))
