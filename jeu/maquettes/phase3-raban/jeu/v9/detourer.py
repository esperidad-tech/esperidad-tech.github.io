# (v11, R 8 déc. 9 h 08 : « t'as enlevé le fond, et du coup tout est à moitié transparent, c'est moche… fais juste des détourages et pas des
# incrustations en luminance ») — le cristal et le cadre du prisonnier DÉTOURÉS : opaques, leurs vraies couleurs, un bord net.
#  - le cristal fermé : une image faite sur fond vert uni (origine/videos/v11/cristal-vert.png) → site/cristal-tenu.png (avec transparence) ;
#  - le cristal qui jaillit (il finit sur cette image) et celui qui éclate (il part de cette image) : vidéos Seedance sur fond vert
#    (origine/videos/v11/cristal-forme.mp4, cristal-casse.mp4) → site/cristal-forme.mp4, cristal-casse.mp4 : chaque image = la couleur en haut,
#    la transparence (en gris) en bas, lues ensemble par src/monde.js ;
#  - le cadre du prisonnier : une image faite directement sur fond transparent (origine/videos/v11/cadre-transparent.png) → site/cristal-cadre.png.
# Le détourage : « combien c'est vert » (le vert moins le plus fort du rouge et du bleu) comparé au vert du fond ; le vert qui déborde sur les
# bords est retiré (le vert ramené au niveau du rouge ou du bleu), et la couleur du bord est rendue pleine (divisée par sa transparence).
import cv2, numpy as np, subprocess, json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(ICI, '..', '..', 'origine', 'videos', 'v11'); SITE = os.path.join(ICI, '..', 'site')
def detourer(im, gfond=None):
    f = im.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]; gp = g - np.maximum(r, b)
    if gfond is None:   # le vert du fond : la médiane du tour de l'image
        bord = np.concatenate([gp[:8].ravel(), gp[-8:].ravel(), gp[:, :8].ravel(), gp[:, -8:].ravel()]); gfond = float(np.median(bord))
    # (un bord net : dès que le vert dépasse nettement le rouge et le bleu, c'est le fond ; la lueur verdâtre autour du cristal part avec lui)
    a = 1.0 - np.clip((gp - 10.0) / 40.0, 0, 1); a = a * a * (3 - 2 * a); a[a < 0.04] = 0
    g2 = np.minimum(g, np.maximum(r, b))   # (plus de vert qui déborde)
    k = np.maximum(a, 0.08); r2 = np.clip(r / k, 0, 255) * (a > 0); b2 = np.clip(b / k, 0, 255) * (a > 0); g2 = np.clip(g2 / k, 0, 255) * (a > 0)
    return np.dstack([b2, g2, r2]).astype(np.uint8), (a * 255).astype(np.uint8), gfond
def boite(a):
    ys, xs = np.where(a > 128); H, W = a.shape
    return (xs.min() / W, ys.min() / H, (xs.max() + 1) / W, (ys.max() + 1) / H)
CT = json.load(open(os.path.join(ICI, 'videos.json')))
# 1. le cristal fermé
im = cv2.imread(os.path.join(O, 'cristal-vert.png')); c, a, gf = detourer(im); B = boite(a)
haut = 2.5 / (B[3] - B[1])   # (le cristal fait 2,5 m de haut : le héros y tient debout, et on le voit de loin)
rgba = np.dstack([c, a]); rgba = cv2.resize(rgba, (1024, 1024), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(SITE, 'cristal-tenu.png'), rgba, [cv2.IMWRITE_PNG_COMPRESSION, 9])
CT['cristal'] = {'image': {'taille': round(haut, 3), 'y': round((B[3] - 0.5) * haut + 0.02, 3), 'boite': [round(v, 3) for v in B], 'vertFond': round(gf, 1)}}
print('cristal fermé', CT['cristal']['image'])
# 2. le cadre
im = cv2.imread(os.path.join(O, 'cadre-transparent.png'), cv2.IMREAD_UNCHANGED); im = cv2.resize(im, (1344, 576), interpolation=cv2.INTER_AREA)
cv2.imwrite(os.path.join(SITE, 'cristal-cadre.png'), im, [cv2.IMWRITE_PNG_COMPRESSION, 9])
# 3. les vidéos (si elles sont là)
def video(nom, dossier=None, taille=(720, 720)):
    src = os.path.join(dossier or O, nom + '.mp4')
    if not os.path.exists(src): return None
    cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 24; SW, SH = taille; images = []; cov = []
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{SW}x{2 * SH}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'slow',
                          '-crf', '22', '-g', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(SITE, nom + '.mp4')], stdin=subprocess.PIPE)
    gfv = None
    while True:
        ok, f = cap.read()
        if not ok: break
        f = cv2.resize(f, (SW, SH), interpolation=cv2.INTER_AREA); c, a, g = detourer(f, None)
        gfv = g if gfv is None else gfv
        cov.append(float((a > 128).mean()))
        p.stdin.write(np.vstack([c, cv2.cvtColor(a, cv2.COLOR_GRAY2BGR)]).tobytes())
    p.stdin.close(); p.wait()
    return np.array(cov), fps
r = video('cristal-forme')
if r is not None:
    cov, fps = r; fin = cov[-1]; ferme = int(np.argmax(cov >= 0.93 * fin)); debut = int(np.argmax(cov > 0.003))
    CT['cristal']['forme'] = {'debut': round(debut / fps, 3), 'ferme': round(ferme / fps, 3), 'duree': round(len(cov) / fps, 3)}
    print('forme', CT['cristal']['forme'], [round(x, 3) for x in cov[::6]])
r = video('cristal-casse')
if r is not None:
    cov, fps = r; c0 = cov[0]
    # l'éclat : le premier instant où la part du cristal change franchement (il se brise) ; la fin : quand il ne reste presque plus rien
    ec = int(np.argmax(np.abs(cov - c0) > 0.15 * c0)); fin = int(np.argmax((np.arange(len(cov)) > ec) & (cov < 0.01)))
    CT['cristal']['casse'] = {'eclat': round(ec / fps, 3), 'vide': round((fin or len(cov)) / fps, 3), 'duree': round(len(cov) / fps, 3)}
    print('casse', CT['cristal']['casse'], [round(x, 3) for x in cov[::6]])
# (v12, R 8 déc. 9 h 43 : « une vidéo avec un cristal qui apparaît […] que tout l'écran soit à l'intérieur d'un cristal ») les cristaux qui poussent sur les
# bords de l'écran du prisonnier (Seedance sur fond vert, 21:9, il finit sur le cadre : origine/videos/v12/cristal-ecran.mp4) → site/cristal-ecran.mp4
r = video('cristal-ecran', os.path.join(ICI, '..', '..', 'origine', 'videos', 'v12'), (1280, 548))
if r is not None:
    cov, fps = r; CT['ecran'] = {'debut': round(int(np.argmax(cov > 0.002)) / fps, 3), 'duree': round(len(cov) / fps, 3)}
    print('écran', CT['ecran'], [round(x, 3) for x in cov[::6]])
json.dump(CT, open(os.path.join(ICI, 'videos.json'), 'w'), indent=1)
