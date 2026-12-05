# glace.py : la place de nuit GLACÉE du deuxième tiers (la main glacée de Grosbec), prête pour le jeu → site/nuit/glace.jpg
# (Romain, 5 déc., 16 h 49 : « il faut générer une image de la salle glacée » ; 17 h 02 : « tu peux refaire la génération d'images sur Higgsfield »)
#
#   python3 glace.py            (depuis outils/salle-nuit/glace/ ; écrit aussi les contrôles dans captures/glace/)
#
# L'image : Higgsfield, Seedream 5.5, 4k, d'après la peinture du jeu (site/nuit/fond.jpg), travail e96f65cc (2,5 crédits) :
# origine/nuit/place-glacee-e96f65cc.jpg (4384 × 1872, la taille de la peinture).
# 1. LE CALAGE (sa règle : tout est calé au pixel sur la peinture). Mesuré d'abord, pavé par pavé (corrélation de phase) : l'image sort
#    déjà en place, à 0,1 pixel près. On ne la déforme donc pas (une déformation « fine » sur un sol qui a changé de matière ferait pire) ;
#    le script remesure et s'arrête si un jour l'écart dépasse 0,6 pixel.
# 2. HORS DU SOL DE LA PLACE : la peinture, au pixel près (le jeu ne montre l'image que là où le givre est passé, mais comme ça rien ne
#    peut « sauter » ailleurs).
# 3. LA BANDE DE DALLES AUTOUR (jusqu'au bord du sol où le héros marche) : Higgsfield n'a gelé que le grand rectangle du milieu. La bande
#    autour est gelée ici : les couleurs de la peinture passées par la même transformation que les dalles du milieu (mesurée canal par
#    canal), plus un peu de givre en grain. Sans ça, le héros serait ralenti sur des dalles qui n'ont pas l'air gelées.
import cv2, numpy as np, json, base64, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(ICI, '..', '..', '..')
J = json.load(open(os.path.join(R, 'site/nuit/nuit.json'))); g = J['grille']; W, H = J['image']
P = cv2.resize(cv2.imread(os.path.join(R, 'site/nuit/fond.jpg')), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
I = cv2.imread(os.path.join(R, 'origine/nuit/place-glacee-e96f65cc.jpg')).astype(np.float32)
assert I.shape[:2] == (H, W), I.shape

# --- 1. le calage, mesuré sur ce qui n'a pas changé (tout sauf le sol) et sur le sol (les joints des dalles sont restés) ---
gris = lambda im: cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
def detail(im):
    a = gris(im); a = a / (cv2.GaussianBlur(a, (0, 0), 12) + 8); a = a - cv2.GaussianBlur(a, (0, 0), 6); return cv2.GaussianBlur(a, (0, 0), 1.2)
dP, dI = detail(P), detail(I); han = cv2.createHanningWindow((256, 256), cv2.CV_32F); ec = []
for y in range(100, H - 256, 150):
    for x in range(100, W - 256, 250):
        (dx, dy), r = cv2.phaseCorrelate(dP[y:y + 256, x:x + 256], dI[y:y + 256, x:x + 256], han)
        if r > 0.8: ec.append(math.hypot(dx, dy))
ec = np.array(ec); print('calage : %d pavés sûrs ; écart médian %.2f px, 9 sur 10 sous %.2f px, le pire %.2f px' % (len(ec), np.median(ec), np.percentile(ec, 90), ec.max()))
if np.percentile(ec, 90) > 0.6: sys.exit('*** l\'image n\'est plus calée : il faut la recaler (outils/calage/caler_image.py) avant de continuer')

# --- le sol : chaque pixel de la peinture → son point du sol du jeu (le calcul de src/main.js, solImg) ---
phi = J['phi']; s, c = math.sin(phi), math.cos(phi)
uu, vv = np.meshgrid(np.arange(W, dtype=np.float32) + 0.5, np.arange(H, dtype=np.float32) + 0.5)
k = J['cy'] - vv; den = k * c - J['f'] * s; D = -J['camH'] * (J['f'] * c + k * s) / np.where(np.abs(den) < 1e-6, 1e-6, den); zc = D * c + J['camH'] * s
gx = (uu - J['cx']) * zc / J['f'] + J['xoff']; gy = J['dmax'] - D; ok = (den < 0) & (D > 0)
def dec(b):
    t = base64.b64decode(b); n = g['nx'] * g['ny']; return np.array([(t[i >> 3] >> (7 - (i & 7))) & 1 for i in range(n)], np.uint8).reshape(g['ny'], g['nx'])
lib = dec(g['libre'])
# (le sol où le héros marche, élargi de deux cases : le givre va jusqu'au pied des murets ; lissé : un bord doux)
lib2 = cv2.dilate(lib, np.ones((5, 5), np.uint8))
_inv = cv2.bitwise_not(lib2 * 255); _ff = _inv.copy(); cv2.floodFill(_ff, None, (0, 0), 0); lib2 = np.maximum(lib2, (_ff > 0).astype(np.uint8))   # (le pied des deux lanternes : un trou dans les cases — bouché, sinon une tache de nuit au milieu du givre)
ci = np.floor((gx - g['x0']) / g['pas']).astype(np.int32); cj = np.floor(gy / g['pas']).astype(np.int32)
dans = ok & (ci >= 0) & (cj >= 0) & (ci < g['nx']) & (cj < g['ny']); SOL = np.zeros((H, W), np.float32); SOL[dans] = lib2[cj[dans], ci[dans]]
# (le bord du givre : pas une ligne droite qui coupe les dalles — il s'effiloche, en suivant un bruit)
_r = np.random.default_rng(3); _b = cv2.resize(cv2.GaussianBlur(_r.random((H // 16, W // 16)).astype(np.float32), (0, 0), 2.5), (W, H), interpolation=cv2.INTER_CUBIC); _b = (_b - _b.mean()) / _b.std()
SOL = np.clip((cv2.GaussianBlur(SOL, (0, 0), 16) + 0.13 * _b - 0.42) / 0.22, 0, 1); SOL = SOL * SOL * (3 - 2 * SOL)
# (les deux lanternes : debout sur la place, leurs pixels « tombent » sur le sol derrière elles — elles restent celles de la peinture ;
#  dans le jeu, leur plaque les redessine de toute façon par-dessus)
PIL = np.zeros((H, W), np.float32)
for Q in J['piliers']:
    x0, y0, w, h = Q['rect']; m = cv2.imread(os.path.join(R, 'site/nuit/pilier-%s.png' % Q['nom']), cv2.IMREAD_UNCHANGED); m = m[..., 0] if m.ndim == 3 else m
    PIL[y0:y0 + h, x0:x0 + w] = np.maximum(PIL[y0:y0 + h, x0:x0 + w], cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255)
PIL = np.clip(cv2.GaussianBlur(PIL, (0, 0), 1.5) * 1.6, 0, 1)

# --- 2. là où Higgsfield a gelé le sol : ce qui diffère nettement de la peinture, trous bouchés (une dalle gelée sombre reste gelée) ---
d = np.abs(P - I).max(axis=2); d = cv2.GaussianBlur(d, (0, 0), 7)
M = np.clip((d - 22) / 40, 0, 1) * (SOL > 0.5)
M8 = (M > 0.5).astype(np.uint8); M8 = cv2.morphologyEx(M8, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (91, 91)))
n, lab, st, _ = cv2.connectedComponentsWithStats(M8); grand = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); M8 = (lab == grand).astype(np.uint8)   # (le grand rectangle gelé, d'un seul tenant)
inv = cv2.bitwise_not(M8 * 255); ff = inv.copy(); cv2.floodFill(ff, None, (0, 0), 0); M8 = np.maximum(M8, (ff > 0).astype(np.uint8))             # (ses trous bouchés)
M = cv2.GaussianBlur(M8.astype(np.float32), (0, 0), 9)
print('gelé par Higgsfield : %.1f %% du sol ; la bande autour : %.1f %%' % (100 * (M * (SOL > 0.5)).sum() / (SOL > 0.5).sum(), 100 * ((1 - M) * (SOL > 0.5)).sum() / (SOL > 0.5).sum()))

# --- 3. la bande autour : la peinture passée par la transformation « dalle → dalle gelée » mesurée au milieu (par canal, par niveau de clair) ---
coeur = cv2.erode(M8, np.ones((61, 61), np.uint8)) > 0
lumP = gris(P); B = P.copy(); niveaux = np.arange(0, 256, 8)
for ch in range(3):
    med = []
    for a in niveaux:
        m = coeur & (lumP >= a) & (lumP < a + 8); med.append(np.median(I[..., ch][m]) if m.sum() > 400 else np.nan)
    med = np.array(med); bon = ~np.isnan(med); courbe = np.interp(np.arange(256), niveaux[bon] + 4, med[bon]); courbe = cv2.GaussianBlur(courbe.reshape(-1, 1).astype(np.float32), (1, 0), 6, borderType=cv2.BORDER_REPLICATE).ravel()
    # (le détail de la dalle est gardé : la courbe donne la couleur d'ensemble, le grain de la peinture s'y rajoute)
    doux = cv2.GaussianBlur(lumP, (0, 0), 3); moy = float(courbe[40:140].mean())
    B[..., ch] = moy + (courbe[np.clip(doux, 0, 255).astype(np.uint8)] - moy) * 1.15 + 6 + (P[..., ch] - cv2.GaussianBlur(P[..., ch], (0, 0), 3)) * 1.3   # (un peu plus de contraste d'une dalle à l'autre : la glace du milieu en a beaucoup)
rng = np.random.default_rng(7)
grain = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 1.2); grain = (grain - grain.mean()) / grain.std()
plaques = cv2.GaussianBlur(rng.random((H // 8, W // 8)).astype(np.float32), (0, 0), 4); plaques = cv2.resize((plaques - plaques.min()) / (plaques.max() - plaques.min()), (W, H), interpolation=cv2.INTER_CUBIC)
givre = np.clip(grain * 8 + 14, 0, 52) * np.clip((plaques - 0.36) * 3.2, 0, 1)   # (des plaques de givre en grain fin)
B = B * np.array([1.0, 0.985, 0.96], np.float32) + givre[..., None] * np.array([1.0, 0.97, 0.9], np.float32)   # (un rien plus bleue, comme le milieu)

G = P * (1 - SOL[..., None]) + (I * M[..., None] + B * (1 - M[..., None])) * SOL[..., None]
G = G * (1 - PIL[..., None]) + P * PIL[..., None]
G = np.clip(G, 0, 255)

# --- sorties : l'image du jeu (aux trois quarts de la peinture : le givre a du détail fin), et les contrôles ---
sw, sh = 3288, 1404
cv2.imwrite(os.path.join(R, 'site/nuit/glace.jpg'), cv2.resize(G, (sw, sh), interpolation=cv2.INTER_AREA).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 84])
C = os.path.join(R, 'captures/glace'); os.makedirs(C, exist_ok=True)
cv2.imwrite(os.path.join(C, 'place-glacee-du-jeu.jpg'), cv2.resize(G, (1600, 683), interpolation=cv2.INTER_AREA).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 82])
# (le contrôle du calage : moitié peinture | moitié glace, en gros plan — les joints des dalles et les bords doivent se continuer)
rows = []
for (x, y) in ((2190, 300), (1000, 900), (3400, 900), (2190, 1100), (1500, 1500), (3000, 1550)):
    a, b = P[y - 110:y + 110, x - 200:x + 200], G[y - 110:y + 110, x - 200:x + 200]; m = a.copy(); m[:, 200:] = b[:, 200:]; m[:, 199:201] = (0, 255, 255)
    rows.append(np.hstack([a, b, m]))
cv2.imwrite(os.path.join(C, 'calage-controle.jpg'), np.vstack(rows).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 85])
hors = (SOL < 0.001); print('hors du sol : écart moyen avec la peinture %.3f niveau (0 = la peinture même)' % float(np.abs(G - P)[hors].mean()))
print('site/nuit/glace.jpg : %d × %d, %d ko' % (sw, sh, os.path.getsize(os.path.join(R, 'site/nuit/glace.jpg')) // 1024))
