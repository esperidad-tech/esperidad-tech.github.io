# assembler_chute2.py : les images détourées de la chute → ce que le jeu affiche (Romain, 28 nov., 17 h 19 : « Ok, vas-y, fais-moi toutes ces modifs »)
#  - tomber.jpg : le cristal seul, juste avant l'impact (image 41 de sa vidéo), descendu de 24 px pour arriver pile où il se plante :
#    le jeu le fait tomber du haut de l'écran en quelques images, avec un grand flou de bougé ;
#  - impact.mp4/.webm : de l'impact (image 42) à l'image 84, une image sur deux (« les cailloux sont au ralenti » : deux fois plus vite) ;
#    la poussière s'éteint en rond autour du point d'impact ; les rochers encore en l'air s'effacent sur la fin (le cristal planté prend la suite) ;
#  - cristal-plante.jpg : le cristal planté nettoyé ;
#  - les cailloux et la poussière prennent la couleur du cratère (Romain : « les cailloux, il faut qu'ils soient de la couleur du cratère »).
import cv2, numpy as np, os, subprocess, json
D = '/tmp/hf/chuteK'; P = '/tmp/hf/planteK/f000.png'; OUT = '/tmp/hf/chuteJeu2'; os.makedirs(OUT + '/img', exist_ok=True)
W, H = 432, 768; CX, CY = 209, 640; IMPACT, FIN, DEB, FON = 42, 84, 66, 84; DESCEND = 24

# la couleur du cratère (comme le jeu l'affiche : sa teinte × 0,66/0,64/0,71) et celle des cailloux (× 0,9 dans le jeu)
cr = cv2.imread('/tmp/hf/cratere.png', cv2.IMREAD_UNCHANGED).astype(np.float32); m = cr[..., 3] > 216
cible = cr[..., :3][m] * (np.array([0xb4, 0xa3, 0xa8], np.float32) / 255) / 0.9

def lire(p):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32); return im[..., :3], im[..., 3] / 255
def caillouteux(c, a):
    mx = c.max(2); sat = (mx - c.min(2)) / np.maximum(mx, 1)
    return np.clip((0.3 - sat) / 0.12, 0, 1) * np.clip((175 - mx) / 40, 0, 1)
pc, pa = lire(P)
r = (caillouteux(pc, pa) > 0.9) & (pa > 0.9)
g = cible.std(0) / pc[r].std(0); o = cible.mean(0) - g * pc[r].mean(0)
print('cailloux → cratère : gain', g.round(3), 'décalage', o.round(1))
def teinter(c, a):
    w = caillouteux(c, a)[..., None]
    return c * (1 - w) + np.clip(c * g + o, 0, 255) * w

# le cristal planté, nettoyé (comme avant)
n, lab, st, cen = cv2.connectedComponentsWithStats((pa > 0.6).astype(np.uint8), 8)
grand = 1 + np.argmax(st[1:, 4]); bx, by, bw, bh = st[grand, :4]; sol = by + bh - 30
garde = np.zeros_like(pa, np.uint8)
for i in range(1, n):
    x, y, w, h, s = st[i]; cy = y + h / 2
    if i == grand or (cy > sol - 70 and abs(cen[i][0] - CX) < 170 and y > 560): garde[lab == i] = 1
garde = cv2.GaussianBlur(cv2.dilate(garde, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 2)
pa = pa * np.clip(garde, 0, 1)
# la petite perle claire et le caillou qui restent en l'air à gauche du tas (vus en gros plan : répétés sur six cristaux, ils sautent aux yeux)
for seuil in (0.8, 0.5, 0.25):
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats((pa > seuil).astype(np.uint8), 8)
    for i in range(1, n2):
        x, y, w, h, s_ = st2[i]
        if 55 <= x and x + w <= 130 and 570 <= y and y + h <= 616 and s_ < 900:
            pa = pa * (1 - cv2.GaussianBlur(cv2.dilate((lab2 == i).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 1.2).clip(0, 1))
perle = np.zeros_like(pa); cv2.ellipse(perle, (114, 596), (13, 13), 0, 0, 360, 1.0, -1)   # (la perle : collée au tas, retirée à la main)
pa = pa * (1 - cv2.GaussianBlur(perle, (0, 0), 1.5))
pc = teinter(pc, pa)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ry = np.where(yy < CY, 430.0, 140.0)
rr = np.sqrt(((xx - CX) / 200) ** 2 + ((yy - CY) / ry) ** 2)
rond = 1 - np.clip((rr - 0.3) / 0.7, 0, 1); rond = rond * rond * (3 - 2 * rond)
def emballer(c, a):
    return np.hstack([np.clip(c, 0, 255), np.repeat((a * 255)[..., None], 3, 2)]).round().astype(np.uint8)

# le cristal qui tombe : l'image 41, le cristal seul (sans son ombre au sol), descendu
c41, a41 = lire(f'{D}/f041.png')
n, lab, st, _ = cv2.connectedComponentsWithStats((a41 > 0.5).astype(np.uint8), 8)
k = 1 + np.argmax(st[1:, 4]); seul = cv2.dilate((lab == k).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
a41 = a41 * cv2.GaussianBlur(seul, (0, 0), 1.0); a41[630:] *= 0   # (son ombre au sol, plus bas : non)
M = np.float32([[1, 0, 0], [0, 1, DESCEND]])
c41 = cv2.warpAffine(c41, M, (W, H), borderMode=cv2.BORDER_REPLICATE); a41 = cv2.warpAffine(a41, M, (W, H))
ys = np.where(a41.max(1) > 0.5)[0]
cv2.imwrite(f'{OUT}/tomber.jpg', emballer(c41, a41), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('cristal qui tombe : du haut', ys.min(), 'au bas', ys.max(), '(après la descente)')

k_img = 0
for k in range(IMPACT, FIN + 1, 2):
    c, a = lire(f'{D}/f{k:03d}.png')
    n_, lab_, st_, _ = cv2.connectedComponentsWithStats((a > 0.85).astype(np.uint8), 8)
    obj = np.isin(lab_, np.where((st_[:, 4] >= 3) & (st_[:, 4] < 2500))[0]) & (lab_ > 0)
    obj = np.clip(cv2.GaussianBlur(cv2.dilate(obj.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5), 0, 1)
    a = a * np.maximum(rond, obj)
    c = teinter(c, a)
    if k >= DEB:
        w = np.clip((k - DEB) / (FON - DEB), 0, 1); w = w * w * (3 - 2 * w)
        c = c * (1 - w) + pc * w; a = a * (1 - w) + pa * w
    cv2.imwrite(f'{OUT}/img/f{k_img:03d}.png', emballer(c, a)); k_img += 1
cv2.imwrite(f'{OUT}/cristal-plante.jpg', emballer(pc, pa), [cv2.IMWRITE_JPEG_QUALITY, 92])
cv2.imwrite(f'{OUT}/cristal-plante.png', np.dstack([pc, pa * 255]).round().astype(np.uint8))
json.dump({'gain': g.tolist(), 'decalage': o.tolist()}, open(f'{OUT}/teinte-cailloux.json', 'w'))
for args in (['-c:v', 'libx264', '-profile:v', 'main', '-level', '4.0', '-pix_fmt', 'yuv420p', '-crf', '19', '-maxrate', '4M', '-bufsize', '8M', '-movflags', '+faststart', f'{OUT}/impact.mp4'],
             ['-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '30', '-pix_fmt', 'yuv420p', '-row-mt', '1', f'{OUT}/impact.webm']):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{OUT}/img/f%03d.png'] + args, check=True)
print('impact :', k_img, 'images =', round(k_img / 24, 3), 's')
