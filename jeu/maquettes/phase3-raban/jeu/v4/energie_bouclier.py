# L'impact sur le bouclier invisible (Seedance, job 4a4ca661) → une vidéo « énergie seule » sur fond noir : on ne garde que le liquide
# rouge (rouge bien plus que vert et bleu ; le verre gris de la vidéo disparaît), repeint en énergie rouge lumineuse (le rouge de Raban).
# Fait ici, image par image, plutôt que dans le jeu : on voit exactement ce qui en sort.
import cv2, numpy as np, subprocess, os
ICI = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(ICI, 'brut', 'bouclier-b.mp4'); tmp = '/tmp/_eb'; os.makedirs(tmp, exist_ok=True)
for f in os.listdir(tmp): os.remove(os.path.join(tmp, f))
cap = cv2.VideoCapture(src); k = 0
def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
while True:
    ok, f = cap.read()
    if not ok: break
    c = f[..., ::-1].astype(np.float32) / 255
    d = c[..., 0] - np.maximum(c[..., 1], c[..., 2]); m = lisse(0.06, 0.2, d)
    L = np.clip(c[..., 0] * 2.0, 0, 1.2)   # (le liquide est sombre dans la vidéo : on l'allume)
    out = np.zeros_like(c)
    out[..., 0] = np.clip(L * 1.5, 0, 1); out[..., 1] = np.clip((L - 0.55) * 1.4, 0, 1) * 0.55 + L * 0.06; out[..., 2] = np.clip((L - 0.6) * 1.4, 0, 1) * 0.4 + L * 0.04
    out *= m[..., None]
    glow = cv2.GaussianBlur(out, (0, 0), 7) * 1.3   # un halo d'énergie autour du liquide
    out = np.clip(out + glow * np.array([1.0, 0.15, 0.1], np.float32), 0, 1)
    cv2.imwrite(f'{tmp}/{k:04d}.png', (out[..., ::-1] * 255).astype(np.uint8)); k += 1
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-start_number', '6', '-i', f'{tmp}/%04d.png', '-an', '-vf', 'setpts=PTS/1.5,fps=24,scale=512:512',
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(ICI, '..', 'site', 'impact-bouclier.mp4')], check=True)
print(k, 'images')
