# zone_centre.py <dossier de l'essai> <dossier du montage> : la zone du CENTRE du coup de poing, tirée de la vidéo de Romain (il a dit, le 5 déc. :
# « ça touche uniquement la zone centrale. Donc tu peux faire les zones rouges et les zones vertes »).
# Rouge = le sol que la vidéo casse : là où courent les fissures de lumière (juste après le jaillissement) et là où il reste des fissures
# à la fin, le tout réuni en une seule tache (les trous entre deux fissures sont bouchés). Vert = le reste de la place.
# Chaque case du sol du jeu est regardée à l'endroit où elle tombe dans la peinture. Écrit zones.centre dans site/nuit/coup.json.
import cv2, numpy as np, json, base64, math, sys
R, M = sys.argv[1], sys.argv[2]
NJ = json.load(open(f'{R}/site/nuit/nuit.json')); g = NJ['grille']; nx, ny, pas, x0 = g['nx'], g['ny'], g['pas'], g.get('x0', 0)
f, cx, cy, phi, camH, xoff, dmax = NJ['f'], NJ['cx'], NJ['cy'], NJ['phi'], NJ['camH'], NJ['xoff'], NJ['dmax']
s_, c_ = math.sin(phi), math.cos(phi)
def proj(X, Y): D = dmax - Y; Zr = -camH; zc = D * c_ - Zr * s_; yu = D * s_ + Zr * c_; return cx + f * (X - xoff) / zc, cy - f * yu / zc
dec = lambda b: np.unpackbits(np.frombuffer(base64.b64decode(b), np.uint8))[:nx * ny].reshape(ny, nx)
libre = dec(g['libre'])
ref = cv2.imread(f'{M}/ref.png').astype(int); lire = lambda n: cv2.imread(f'{M}/img/f{n:03d}.png').astype(int)
# le sol de la place, dans la peinture (à la moitié de sa taille) : là où tombent les cases libres
sol = np.zeros((936, 2192), np.uint8)
for j in range(ny):
    for i in range(nx):
        if libre[j, i]:
            X, Y = x0 + i * pas, j * pas; cv2.fillConvexPoly(sol, (np.array([proj(X, Y), proj(X + pas, Y), proj(X + pas, Y + pas), proj(X, Y + pas)]) / 2).astype(np.int32), 255)
fin = np.abs(lire(95) - ref).max(2) > 12                                             # (les fissures qui restent à la fin)
vives = np.zeros((936, 2192), bool)
for n in (44, 46, 48): d = (lire(n) - ref); vives |= (d.max(2) > 70) & (d[..., 2] > d[..., 0] + 25)   # (les fissures de lumière dorée, juste après le jaillissement)
brut = ((fin | vives) & (sol > 0)).astype(np.uint8)
brut = cv2.morphologyEx(brut, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))               # (sans les étincelles isolées)
tache = cv2.morphologyEx(brut, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (121, 81)))
n, lab, st, _ = cv2.connectedComponentsWithStats(tache); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); tache = (lab == k).astype(np.uint8)
tache = cv2.morphologyEx(tache, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (151, 101)))   # (sans les bras : une fissure isolée qui file au loin ne fait pas une zone lisible)
n, lab, st, _ = cv2.connectedComponentsWithStats(tache); k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); tache = (lab == k).astype(np.uint8)
tache = cv2.dilate(tache, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 17)))       # (une petite marge : le bord d'une fissure brûle aussi)
tache = (cv2.GaussianBlur(tache.astype(np.float32), (0, 0), 16) > 0.5).astype(np.uint8)  # (un bord arrondi)
cs, _ = cv2.findContours(tache, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); lisse = np.zeros_like(tache); cv2.drawContours(lisse, [cv2.approxPolyDP(max(cs, key=cv2.contourArea), 6, True)], -1, 1, -1); tache = lisse
z = np.zeros((ny, nx), np.uint8)
for j in range(ny):
    for i in range(nx):
        u, v = proj(x0 + (i + 0.5) * pas, (j + 0.5) * pas); u = int(round(u / 2)); v = int(round(v / 2))
        if 0 <= u < 2192 and 0 <= v < 936 and tache[v, u]: z[j, i] = 1
J = json.load(open(f'{R}/site/nuit/coup.json')); yy, xx = np.where((z & libre) > 0); centre = [round(float(xx.mean() * pas + x0), 2), round(float(yy.mean() * pas), 2)]
# le point visé et la lumière : le PIED de la colonne (là où le sol s'ouvre en premier), ramené sur le sol du jeu — pas le milieu de la zone, qui est 6 m plus haut
def versSol(u, v): yt = (cy - v) / f; D = camH * (c_ + yt * s_) / (s_ - yt * c_); zc = D * c_ + camH * s_; return xoff + (u - cx) / f * zc, dmax - D
lueur = cv2.GaussianBlur(np.abs(lire(20) - ref).max(2).astype(np.float32), (0, 0), 14); vp, up = np.unravel_index(lueur.argmax(), lueur.shape); milieu = centre; centre = [round(float(a), 2) for a in versSol(up * 2, vp * 2)]
print('pied de la colonne : image', (int(up), int(vp)), '→ sol', centre, '(milieu de la zone :', milieu, ')')
print('centre : cases rouges', int(z.sum()), '(sur le sol libre', int((z & libre).sum()), 'sur', int(libre.sum()), 'cases libres) ; milieu', milieu)
for cote in ('gauche', 'droite'):
    a = dec(J['zones'][cote]['zone']) & libre; print('   %s : %d cases libres ; communes avec le centre : %d' % (cote, a.sum(), (a & z).sum()))
tous = (dec(J['zones']['gauche']['zone']) | dec(J['zones']['droite']['zone']) | z) & libre; print('   cases libres dans aucune des trois zones :', int(libre.sum() - tous.sum()))
# la couleur de la lumière : la colonne au plus fort
d = (lire(63) - ref).clip(0); m = d.max(2) > 120; c = d[m].mean(0)[::-1]; teinte = [round(float(x), 2) for x in c / c.max()]; print('   teinte (rouge, vert, bleu) :', teinte)
if '--ecrire' in sys.argv:
    J['zones']['centre'] = dict(video='coup-c', fissures=float(sys.argv[sys.argv.index('--temps') + 1]), explosion=float(sys.argv[sys.argv.index('--temps') + 2]), pic=float(sys.argv[sys.argv.index('--temps') + 3]), fin=float(sys.argv[sys.argv.index('--temps') + 4]),
                                fenetre=float(sys.argv[sys.argv.index('--temps') + 5]), centre=centre, teinte=teinte, zone=base64.b64encode(np.packbits(z.flatten()).tobytes()).decode())
    json.dump(J, open(f'{R}/site/nuit/coup.json', 'w')); print('   écrit dans coup.json')
# contrôle : sur l'image juste après le jaillissement, la zone en rouge, le bord des cases du jeu en blanc ; gauche (orange) et droite (bleu) pour comparer
img = cv2.imread(f'{M}/img/f046.png'); ov = img.copy(); ov[tache > 0] = (40, 40, 230); img = cv2.addWeighted(img, 0.68, ov, 0.32, 0)
def bord(Z, coul, ep):
    m = np.zeros(img.shape[:2], np.uint8)
    for j in range(ny):
        for i in range(nx):
            if Z[j, i]: X, Y = x0 + i * pas, j * pas; cv2.fillConvexPoly(m, (np.array([proj(X, Y), proj(X + pas, Y), proj(X + pas, Y + pas), proj(X, Y + pas)]) / 2).astype(np.int32), 1)
    c2, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(img, c2, -1, coul, ep)
bord(dec(J['zones']['gauche']['zone']) & libre, (60, 160, 255), 2); bord(dec(J['zones']['droite']['zone']) & libre, (255, 170, 60), 2); bord(z & libre, (255, 255, 255), 3)
cv2.imwrite('/tmp/zone/centre.jpg', cv2.resize(img[250:936], None, fx=0.62, fy=0.62), [cv2.IMWRITE_JPEG_QUALITY, 88])
