# Les trois vidéos de la grosse zone (Seedance 2.5, faites sur la peinture, une par endroit sûr ; 7 déc. 15 h 20) → le jeu :
#  la vidéo (mp4, 2206 × 946, même cadrage au pixel que zoneB : écart mesuré < 1 px, donc le même recalage `zoneB-calage.json`),
#  sa première image en petit (le jeu ne montre de la vidéo que ce qui en diffère), et ses temps : l'éruption, le plus fort.
import cv2, numpy as np, subprocess, json, os
ICI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(ICI, 'brut'); OUT = os.path.join(ICI, 'site'); os.makedirs(OUT, exist_ok=True)
T = {}
for n in ['lanterne', 'statue', 'fontaine']:
    src = os.path.join(B, f'zone-{n}.mp4'); cap = cv2.VideoCapture(src); FR = []
    while True:
        ok, f = cap.read()
        if not ok: break
        FR.append(f)
    ref = cv2.GaussianBlur(FR[0], (0, 0), 2).astype(np.int16); cov = []
    for f in FR:
        d = np.abs(cv2.GaussianBlur(f, (0, 0), 2).astype(np.int16) - ref).max(axis=2); cov.append(float((d > 30).mean()))
    cov = np.array(cov); mx = cov.max(); e = int(np.argmax(cov > 0.04)); fo = int(np.argmax(cov > 0.75 * mx))
    T[n] = {'eruption': round(e / 24, 2), 'fort': round(fo / 24, 2), 'duree': round(len(FR) / 24, 3), 'couverture': [round(c, 2) for c in cov[::6]]}
    print(n, T[n]['eruption'], T[n]['fort'], round(mx, 2))
    cv2.imwrite(os.path.join(OUT, f'zone-{n}-ref.jpg'), cv2.resize(FR[0], (1103, 473), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(OUT, f'zone-{n}.mp4')], check=True)
json.dump(T, open(os.path.join(OUT, 'zones.json'), 'w'), indent=1)
print({f: os.path.getsize(os.path.join(OUT, f)) for f in sorted(os.listdir(OUT))})
