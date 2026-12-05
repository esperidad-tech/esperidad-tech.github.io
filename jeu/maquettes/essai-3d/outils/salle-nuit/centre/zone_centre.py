# zone_centre.py <dossier de l'essai> <dossier du montage> [--ecrire --temps fissures explosion pic fin fenetre] [--image sortie.jpg]
#
# LA ZONE DU CENTRE DU COUP DE POING, tirée de la vidéo de Romain. Écrit zones.centre dans site/nuit/coup.json.
#
# Deuxième version (5 déc., 14 h 33). La première suivait les fissures de lumière et montait jusqu'aux marches. Romain, à la voix :
#   « je pense que tu l'as un peu trop écartée […] le milieu, mais devant, plus proche de Grosbec, j'ai l'impression qu'il est un peu épargné » ;
#   « les fissures, c'est pas ça qui fait voler le personnage. Je pense que c'est vraiment plus les éruptions. […] tu prends les éruptions,
#     tu élargis un petit peu et ça donnerait cette zone-là. […] fais en sorte que ça soit juste la zone un peu à l'arrière qui soit touchée ».
# (« à l'arrière » = du côté de la caméra, loin de Grosbec : là où l'on court se mettre à l'abri de ses flammes.)
#
# Donc : la zone = LES ÉRUPTIONS, un peu élargies. Une éruption = la grande colonne, ou un des jets de lumière qui sortent du sol autour d'elle.
# Leurs PIEDS (l'endroit où ils sortent du sol) sont relevés sur les images du montage (2192 × 936) : la petite flamme du début (images 46 à 52),
# vérifiée sur le jet une fois monté (image 64). La colonne de lumière monte tout droit : dans l'image elle passe « au-dessus » du fond de la
# place, mais elle n'y touche pas le sol — c'était l'erreur de la première version.
# Chaque pied est ramené sur le sol du jeu ; on trace un rond autour (RAYON_JET, RAYON_COLONNE), et la zone est l'enveloppe de tous ces ronds
# (une seule tache, sans trou : entre les jets, on est touché aussi).
import cv2, numpy as np, json, base64, math, sys
R, M = sys.argv[1], sys.argv[2]
PIEDS = dict(colonne=(1089, 798),
             g1=(946, 624), g2=(881, 710), g3=(922, 779), g4=(1022, 672), g5=(1036, 640),      # (à gauche de la colonne)
             d1=(1227, 638), d2=(1344, 737), d3=(1397, 714), d4=(1214, 770))                   # (à droite)
RAYON_JET, RAYON_COLONNE = 1.0, 2.8   # (en mètres : « tu élargis un petit peu » ; 2,8 m autour de la colonne : toutes les dalles qu'elle soulève, jusqu'au bord de la place)
NJ = json.load(open(f'{R}/site/nuit/nuit.json')); g = NJ['grille']; nx, ny, pas, x0 = g['nx'], g['ny'], g['pas'], g.get('x0', 0)
f, cx, cy, phi, camH, xoff, dmax = NJ['f'], NJ['cx'], NJ['cy'], NJ['phi'], NJ['camH'], NJ['xoff'], NJ['dmax']
s_, c_ = math.sin(phi), math.cos(phi)
def proj(X, Y): D = dmax - Y; Zr = -camH; zc = D * c_ - Zr * s_; yu = D * s_ + Zr * c_; return cx + f * (X - xoff) / zc, cy - f * yu / zc   # (sol → peinture 4384 × 1872)
def versSol(u, v): yt = (cy - v) / f; D = camH * (c_ + yt * s_) / (s_ - yt * c_); zc = D * c_ + camH * s_; return xoff + (u - cx) / f * zc, dmax - D   # (peinture → sol)
dec = lambda b: np.unpackbits(np.frombuffer(base64.b64decode(b), np.uint8))[:nx * ny].reshape(ny, nx)
libre = dec(g['libre'])
ref = cv2.imread(f'{M}/ref.png').astype(int); lire = lambda n: cv2.imread(f'{M}/img/f{n:03d}.png').astype(int)
# les pieds sur le sol du jeu, les ronds, leur enveloppe
sol = {k: versSol(u * 2, v * 2) for k, (u, v) in PIEDS.items()}; pts = []
for k, (X, Y) in sol.items():
    r = RAYON_COLONNE if k == 'colonne' else RAYON_JET; print('%-8s image (%4d, %3d) → sol X %5.2f, Y %5.2f, rond de %.1f m' % (k, *PIEDS[k], X, Y, r))
    pts += [(X + r * math.cos(a), Y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
env = cv2.convexHull(np.array(pts, np.float32))
z = np.zeros((ny, nx), np.uint8)
for j in range(ny):
    for i in range(nx):
        if cv2.pointPolygonTest(env, (x0 + (i + 0.5) * pas, (j + 0.5) * pas), False) >= 0: z[j, i] = 1
J = json.load(open(f'{R}/site/nuit/coup.json')); avant = dec(J['zones']['centre']['zone']) & libre if 'centre' in J['zones'] else None
zl = z & libre; yy, xx = np.where(zl > 0); Xs = x0 + xx * pas; Ys = yy * pas; centre = [round(float(a), 2) for a in sol['colonne']]
print('zone du centre : %d cases du sol libre (sur %d) ; X de %.1f à %.1f ; Y de %.1f à %.1f (0 = au pied des marches de Grosbec, %.1f = le bord du côté de la caméra)' % (zl.sum(), libre.sum(), Xs.min(), Xs.max() + pas, Ys.min(), Ys.max() + pas, np.where(libre.any(1))[0].max() * pas + pas))
if avant is not None: print('   la zone d\'avant : %d cases ; gardées : %d' % (avant.sum(), (avant & zl).sum()))
for cote in ('gauche', 'droite'):
    a = dec(J['zones'][cote]['zone']) & libre; print('   %s : %d cases libres ; communes avec le centre : %d' % (cote, a.sum(), (a & zl).sum()))
tous = (dec(J['zones']['gauche']['zone']) | dec(J['zones']['droite']['zone']) | z) & libre; print('   cases libres dans aucune des trois zones :', int(libre.sum() - tous.sum()))
# la couleur de la lumière : la colonne au plus fort
d = (lire(63) - ref).clip(0); m = d.max(2) > 120; c = d[m].mean(0)[::-1]; teinte = [round(float(x), 2) for x in c / c.max()]; print('   teinte (rouge, vert, bleu) :', teinte, '; pied de la colonne (le point visé, la lumière) :', centre)
if '--ecrire' in sys.argv:
    T = [float(sys.argv[sys.argv.index('--temps') + k]) for k in range(1, 6)]
    J['zones']['centre'] = dict(video='coup-c', fissures=T[0], explosion=T[1], pic=T[2], fin=T[3], fenetre=T[4], centre=centre, teinte=teinte, zone=base64.b64encode(np.packbits(z.flatten()).tobytes()).decode())
    json.dump(J, open(f'{R}/site/nuit/coup.json', 'w')); print('   écrit dans coup.json')
# contrôle : sur l'image où les jets sont montés, la zone en rouge (bord blanc), les pieds en vert, la zone d'avant en gris, gauche en orange, droite en bleu
img = cv2.imread(f'{M}/img/f064.png')
def masque(Z):
    m = np.zeros(img.shape[:2], np.uint8)
    for j in range(ny):
        for i in range(nx):
            if Z[j, i]: X, Y = x0 + i * pas, j * pas; cv2.fillConvexPoly(m, (np.array([proj(X, Y), proj(X + pas, Y), proj(X + pas, Y + pas), proj(X, Y + pas)]) / 2).astype(np.int32), 1)
    return m
def bord(Z, coul, ep): c2, _ = cv2.findContours(masque(Z), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(img, c2, -1, coul, ep)
ov = img.copy(); ov[masque(zl) > 0] = (40, 40, 230); img = cv2.addWeighted(img, 0.7, ov, 0.3, 0)
if avant is not None and (avant != zl).any(): bord(avant, (190, 190, 190), 1)
bord(dec(J['zones']['gauche']['zone']) & libre, (60, 160, 255), 2); bord(dec(J['zones']['droite']['zone']) & libre, (255, 170, 60), 2); bord(zl, (255, 255, 255), 3)
for k, (u, v) in PIEDS.items(): cv2.circle(img, (u, v), 9 if k == 'colonne' else 6, (60, 255, 60), 2)
sortie = sys.argv[sys.argv.index('--image') + 1] if '--image' in sys.argv else '/tmp/zone/centre.jpg'
cv2.imwrite(sortie, cv2.resize(img[250:936], None, fx=0.62, fy=0.62), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('   image de contrôle :', sortie)
