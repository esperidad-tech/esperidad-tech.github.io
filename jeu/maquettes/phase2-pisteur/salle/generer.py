# Le temple de la phase 2 du Pisteur -> les fichiers du jeu (salle/site/), dans LE MÊME FORMAT que la salle de la phase 1
# (essai-3d/outils/salle-pisteur/generer.py) : le moteur de l'essai en vraie 3D les lit sans rien changer.
#   fond.jpg   : l'image (le rendu de Blender, couleurs telles qu'on les voit), 4096 px de large ;
#   prof.png   : rouge + vert = la profondeur de ce qui est dessiné (16 bits, de D0 à D1) ; bleu = le sol (le jeu le calcule) ;
#   sol.png    : rouge = il marche ; vert = il saute par-dessus ; bleu = la hauteur de ce qu'il saute (vingtièmes de pas) ;
#   anim.png   : rouge = les flammes des braseros (redessinées par-dessus le Pisteur) ;
#   portes.png : les battants des deux portes des gardes (elles s'ouvrent sur le noir du couloir) ;
#   salle.json : la caméra, les cases, les formes (pour l'ombre du Pisteur), les lumières, les lueurs, les portes, le départ ;
#   monde.json + champs.png : la salle pour les règles du combat (obstacles, murs, routes, postes, portes).
# Tout vient de temple.py et du rendu (rendu/temple-final.exr et .png, modele.py final).
import os, sys, json, base64
import numpy as np, cv2, OpenEXR
from scipy.ndimage import distance_transform_edt as edt
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from temple import *
MODE = sys.argv[1] if len(sys.argv) > 1 else 'final'
OUT = os.path.join(ICI, 'site'); os.makedirs(OUT, exist_ok=True)
I_SOL, I_MUR, I_PORTE, I_FLAMME, I_CRISTAL, I_RABAN, I_ELYRA, I_OBJET, I_DEHORS = 1, 2, 3, 4, 5, 6, 7, 8, 9

# ---------- le rendu ----------
P = {}
for p in OpenEXR.File(os.path.join(ICI, 'rendu', 'temple-%s.exr' % MODE)).parts:
    for k, c in p.channels.items(): P[k] = c.pixels
Z = P['ViewLayer.Depth.Z'].astype(np.float32); IDX = np.round(P['ViewLayer.Object Index.X']).astype(np.int32)
img = cv2.imread(os.path.join(ICI, 'rendu', 'temple-%s.png' % MODE))
h0, w0 = Z.shape
if (w0, h0) != (W, H):   # (un rendu plus petit, pour les essais : on le met à la taille de l'image)
    Z = cv2.resize(Z, (W, H), interpolation=cv2.INTER_NEAREST); IDX = cv2.resize(IDX.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST).astype(np.int32)
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
TW = 4096; TEX = TW / W; TH = round(H * TEX)
cv2.imwrite(os.path.join(OUT, 'fond.jpg'), cv2.resize(img, (TW, TH), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])

# ---------- la profondeur (prof.png) ----------
SOLV = IDX == I_SOL
DM = np.where(SOLV | (IDX == I_DEHORS) | (Z > D1 - 0.5) | (Z <= 0), np.inf, Z + BIAIS).astype(np.float32)
pr = cv2.erode(np.where(np.isfinite(DM), DM, 1e9).astype(np.float32), np.ones((2, 2), np.uint8)); pr[pr > 1e8] = np.inf
pr = cv2.resize(pr, (TW, TH), interpolation=cv2.INTER_NEAREST); sv = cv2.resize(SOLV.astype(np.uint8), (TW, TH), interpolation=cv2.INTER_NEAREST)
fin = np.isfinite(pr); v = np.zeros(pr.shape, np.uint32); v[fin] = np.clip(np.round((pr[fin] - D0) / (D1 - D0) * 65534) + 1, 1, 65535)
prof = np.zeros((TH, TW, 3), np.uint8); prof[..., 2] = v >> 8; prof[..., 1] = v & 255; prof[..., 0] = sv * 255
cv2.imwrite(os.path.join(OUT, 'prof.png'), prof, [cv2.IMWRITE_PNG_COMPRESSION, 9])

# ---------- les cases au sol (au pixel près) : sol.png ----------
S = SALLE
def dans_forme(f, x, y, m=0.0):
    if f[0] == 'rond': _, cx_, cy_, r = f; return np.hypot(x - cx_, y - cy_) < r + m
    _, x0, x1, y0, y1 = f; return (x > x0 - m) & (x < x1 + m) & (y > y0 - m) & (y < y1 + m)
vv, uu = np.mgrid[0:H, 0:W].astype(np.float32)
with np.errstate(divide='ignore', invalid='ignore'): Ds = np.where(vv > CY + 1, CH * F / (vv - CY), np.inf)
xs, ys = (uu - CX) * Ds / F + XOFF, DMAX - Ds
SALLEM_P = (xs > S['x0']) & (xs < S['x1']) & (ys > S['y0']) & (ys < S['y1'])
MARCHE = SALLEM_P.copy(); SAUTE = np.zeros((H, W), bool); HT = np.zeros((H, W), np.uint8)
for o in OBJETS:
    m = dans_forme(o['forme'], xs, ys) & SALLEM_P
    MARCHE &= ~m
    if o['saute']: SAUTE |= m; HT[m] = min(255, round(o['h'] * 20))
SOLPNG = np.zeros((H, W, 3), np.uint8); SOLPNG[..., 2] = MARCHE * 255; SOLPNG[..., 1] = SAUTE * 255; SOLPNG[..., 0] = HT
cv2.imwrite(os.path.join(OUT, 'sol.png'), SOLPNG, [cv2.IMWRITE_PNG_COMPRESSION, 9])

# ---------- les flammes (anim.png) ----------
AW = 2048; AH = round(H * AW / W)
fl = cv2.resize((IDX == I_FLAMME).astype(np.uint8) * 255, (AW, AH), interpolation=cv2.INTER_AREA)
fl = cv2.dilate(fl, np.ones((3, 3), np.uint8))
anim = np.zeros((AH, AW, 3), np.uint8); anim[..., 2] = cv2.GaussianBlur(fl, (0, 0), 1.2)
cv2.imwrite(os.path.join(OUT, 'anim.png'), anim)
FL = []
for o in FLAMMES:
    _, x, y, r = o['forme']; u, vf = pix(x, y, 1.55); D = DMAX - y
    FL.append(dict(nom=o['nom'], u=round(u, 1), v=round(vf, 1), r=round(0.42 * F / D, 1), x=x, y=round(y - 0.1, 3), z=1.55))

# ---------- les portes des gardes ----------
PM = (IDX == I_PORTE).astype(np.uint8) * 255
ys_, xs_ = np.nonzero(PM); PR = (int(xs_.min()) - 40, max(0, int(ys_.min()) - 40), int(xs_.max()) + 40, int(ys_.max()) + 20)
pw, ph = (PR[2] - PR[0]) // 2, (PR[3] - PR[1]) // 2
cv2.imwrite(os.path.join(OUT, 'portes.png'), cv2.resize(PM[PR[1]:PR[3], PR[0]:PR[2]], (pw, ph), interpolation=cv2.INTER_AREA))
PORTES_J = []
for p in PORTES:
    u0, _ = pix(p['x'] - p['larg'] / 2, 0); u1, _ = pix(p['x'] + p['larg'] / 2, 0)
    m = PM[:, int(u0):int(u1) + 1] > 128; yy, xx = np.nonzero(m)
    PORTES_J.append(dict(x=p['x'], y=0.36, u=float(int(u0) + xx.mean()), v=float(yy.max()), haut=p['haut'], larg=p['larg']))
print('portes', PORTES_J, 'rect', PR)

# ---------- les lumières (pour les personnages en 3D : les mêmes que dans Blender, à peu près) ----------
C, E = CRISTAL, ELYRA
LUM = [dict(x=C['x'], y=C['y'] + 0.2, z=5.2, coul=0x9a70ff, I=1, dist=14, ombre=True, nom='cristal', type='cristal'),
       dict(x=E['x'] + 0.2, y=E['y'] + 0.3, z=2.4, coul=0xffc060, I=1, dist=12, ombre=True, nom='elyra', type='cristal')]
for o in FLAMMES:
    _, x, y, r = o['forme']; LUM.append(dict(x=x, y=y, z=1.9, coul=0xff9a40, I=1, dist=9, ombre=True, nom='torche_' + o['nom'], type='feu'))
for (x, y) in [(S['x0'] + 1.4, 0.7), (9.9, 0.7), (21.9, 0.7), (S['x1'] - 1.4, 0.7), (S['x0'] + 0.7, 9.0), (S['x0'] + 0.7, 19.0), (S['x1'] - 0.7, 9.0), (S['x1'] - 0.7, 19.0)]:
    LUM.append(dict(x=x, y=y, z=3.5, coul=0xffc080, I=0.8, dist=7, ombre=False, nom='mur_applique', type='applique'))
LUM.append(dict(x=GROSBEC['x'], y=1.2, z=2.5, coul=0xff6a28, I=1, dist=9, ombre=False, nom='porte_feu', type='feu'))
LUM.append(dict(x=LANTERNES['or_'][0] + 0.4, y=LANTERNES['or_'][1], z=2.2, coul=0xffc050, I=0.8, dist=5, ombre=False, nom='lanterne_or', type='lanterne'))
LUM.append(dict(x=LANTERNES['rouge'][0] - 0.4, y=LANTERNES['rouge'][1], z=2.2, coul=0xff3a20, I=0.8, dist=5, ombre=False, nom='lanterne_rouge', type='lanterne'))
LUM.append(dict(x=CONSOLE['ici'][0], y=CONSOLE['ici'][1], z=1.6, coul=0x60e0ff, I=0.8, dist=5, ombre=False, nom='console', type='console'))

# ---------- les lueurs qui respirent (6) ----------
def lueur(x, y, z, coul, rayon):
    u, v_ = pix(x, y, z); return dict(u=round(u, 1), v=round(v_, 1), r=round(rayon * F / (DMAX - y), 1), coul=coul, x=x, y=y, z=z, larg=rayon)
CR = [lueur(C['x'], C['y'], 3.0, 0x9a6bff, 1.6), lueur(E['x'], E['y'], 1.6, 0xffc860, 0.9), lueur(LANTERNES['or_'][0], LANTERNES['or_'][1], 2.2, 0xffc060, 0.55),
      lueur(LANTERNES['rouge'][0], LANTERNES['rouge'][1], 2.2, 0xff3020, 0.55), lueur(-0.8, 9.3, 1.1, 0x60e8ff, 0.6), lueur(C['x'], C['y'], 5.4, 0xb090ff, 0.8)]

# ---------- les cases (0,2 pas) pour le reste du moteur ----------
PAS, X0G, NX, NY = 0.2, -2.0, 180, 108
lib = np.zeros((NY, NX), np.uint8); mur = np.zeros((NY, NX), np.uint8); hau = np.zeros((NY, NX), np.uint8)
gx, gy = np.meshgrid(X0G + (np.arange(NX) + 0.5) * PAS, (np.arange(NY) + 0.5) * PAS)
dedans = (gx > S['x0']) & (gx < S['x1']) & (gy > S['y0']) & (gy < S['y1']); lib[dedans] = 1
for o in OBJETS:
    m = dans_forme(o['forme'], gx, gy) & dedans
    if o['saute']: mur[m] = 1; hau[m] = min(255, round(o['h'] * 20))
    else: lib[m] = 0
bits = lambda a: base64.b64encode(np.packbits(a.flatten())).decode()

# ---------- les formes (ce qui reçoit l'ombre du Pisteur) ----------
FORMES = []
for o in OBJETS:
    f = o['forme']
    if f[0] == 'rond': FORMES.append(dict(nom=o['nom'], boites=[], rond=[f[1], f[2], f[3]], h=o['h'], muret=o['saute']))
    else: FORMES.append(dict(nom=o['nom'], boites=[[f[1], f[2], f[3], f[4]]], rond=None, h=o['h'], muret=o['saute']))
TOUR = [[S['x0'], S['y0']], [S['x1'], S['y0']], [S['x1'], S['y1']], [S['x0'], S['y1']]]

J = {'image': [W, H], 'tex': TEX, 'f': F, 'cx': CX, 'cy': CY, 'phi': 0.0, 'camH': CH, 'xoff': XOFF, 'dmax': DMAX,
     'prof': {'d0': D0, 'd1': D1},
     'grille': {'pas': PAS, 'x0': X0G, 'nx': NX, 'ny': NY, 'libre': bits(lib), 'muret': bits(mur), 'haut': base64.b64encode(hau.tobytes()).decode()},
     'salle': {'x0': S['x0'], 'x1': S['x1'], 'y0': S['y0'], 'y1': S['y1'], 'coins': {'y1': S['y1'], 'g': S['x0'], 'd': S['x1']},
               'escalier': {'x0': -90.0, 'x1': -89.0, 'haut': 90.0, 'bas': 91.0, 'marches': 1, 'fond': 0.0, 'y_max': 91.0}},
     'formes': FORMES, 'contreMur': {}, 'murBas': {'y0': 90.0, 'y1': 90.5, 'x': []}, 'solTour': TOUR,
     'lumieres': LUM, 'flammes': FL, 'cristaux': CR, 'eaux': [],
     'portes': PORTES_J, 'portesRect': list(PR),
     'mannequin': {'x': -90.0, 'y': -90.0}, 'depart': {'x': NICHE['depart'][0], 'y': NICHE['depart'][1]},
     'ambiance': 'temple-provisoire',
     'temple': {'grosbec': GROSBEC, 'aura': AURA_R, 'cristal': CRISTAL, 'elyra': ELYRA, 'console': CONSOLE, 'lanternes': LANTERNES, 'niche': NICHE}}
json.dump(J, open(os.path.join(OUT, 'salle.json'), 'w'), separators=(',', ':'), default=float)

# ---------- le monde du COMBAT (les règles) : X = x + 2 ; champs.png au vingtième de pas ----------
DXL, CP, CX0, CY0 = 2.0, 0.05, 0.0, -1.0
CNX, CNY = int(38 / CP), int(24 / CP)
gx, gy = np.meshgrid(CX0 + (np.arange(CNX) + 0.5) * CP - DXL, CY0 + (np.arange(CNY) + 0.5) * CP)
SALLEM = (gx > S['x0']) & (gx < S['x1']) & (gy > S['y0']) & (gy < S['y1'])
LAB = np.zeros((CNY, CNX), np.int32); OBSJ = []
for o in OBJETS:
    m = dans_forme(o['forme'], gx, gy) & SALLEM
    if not m.any(): continue
    i = len(OBSJ); LAB[m] = i + 1; ys2, xs2 = np.nonzero(m)
    X = CX0 + (xs2 + 0.5) * CP; Y = CY0 + (ys2 + 0.5) * CP
    q = {'i': i, 'nom': o['nom'], 'k': o['k'], 'x': round(float(X.mean()), 3), 'y': round(float(Y.mean()), 3),
         'w': round(float(X.max() - X.min() + CP), 3), 'd': round(float(Y.max() - Y.min() + CP), 3), 'h': o['h'], 'haut': int(not o['saute']), 'champ': 1}
    if o['forme'][0] == 'rond': q['c'] = 1; q['r'] = o['forme'][3]
    OBSJ.append(q)
dmur = edt(SALLEM) * CP
dobs, (iy_, ix_) = edt(LAB == 0, return_indices=True); dobs = dobs * CP; idobs = LAB[iy_, ix_]
CH_ = np.zeros((CNY, CNX, 3), np.uint8)
CH_[..., 2] = np.clip(np.round(dmur * 100), 0, 255); CH_[..., 1] = np.clip(np.round(dobs * 100), 0, 255); CH_[..., 0] = np.where(dobs < 2.55, idobs, 0)
cv2.imwrite(os.path.join(OUT, 'champs.png'), CH_)
def libreJ(X, Y, m=0.5):
    ii = int((X - CX0) / CP); jj = int((Y - CY0) / CP)
    return 0 <= ii < CNX and 0 <= jj < CNY and dmur[jj, ii] >= m and dobs[jj, ii] >= m and not (np.hypot(X - DXL - GROSBEC['x'], Y - GROSBEC['y']) < AURA_R + 0.6)
def porter(x, y):   # (un point de la salle -> le jeu, posé sur la case libre la plus proche, hors de l'aura)
    X, Y = x + DXL, y
    if libreJ(X, Y): return [round(X, 2), round(Y, 2)]
    for r in np.arange(0.2, 4, 0.2):
        for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            if libreJ(X + r * np.cos(a), Y + r * np.sin(a)): return [round(X + r * np.cos(a), 2), round(Y + r * np.sin(a), 2)]
    return [round(X, 2), round(Y, 2)]
# les rondes des gardes (en x, y de la salle) : autour du cristal, sur les côtés, en bas
ROUTES = {'A': [(4.6, 7.2), (10.2, 8.6), (9.8, 13.6), (4.4, 14.8), (3.4, 9.6)],
          'B': [(27.2, 7.2), (21.6, 8.6), (22.0, 13.6), (27.4, 14.8), (28.4, 9.6)],
          'C': [(12.4, 6.9), (19.4, 6.9), (21.4, 10.6), (19.8, 13.9), (12.0, 13.9), (10.6, 10.6)],
          'D': [(9.0, 14.2), (14.6, 17.4), (10.4, 20.9), (6.0, 21.4), (5.6, 17.8)],
          'E': [(22.8, 14.2), (17.2, 17.4), (21.6, 20.9), (26.2, 21.2), (26.2, 17.8)],
          'F': [(12.4, 6.9), (19.4, 6.9), (23.0, 9.0), (21.0, 14.0), (15.9, 14.6), (10.8, 14.0), (8.8, 9.0)]}
RONDES = [(4.6, 7.2), (27.2, 7.2), (4.4, 18.4), (27.4, 17.6), (15.9, 7.0), (15.9, 14.8), (10.4, 10.6), (21.4, 10.6), (9.0, 19.0), (22.8, 19.0), (3.4, 10.4), (28.4, 10.4), (21.8, 21.0), (12.4, 6.9)]
POSTES = [(13.4, 6.6), (18.4, 6.6), (15.9, 15.2), (9.0, 8.2), (22.8, 8.2), (4.0, 7.8)]
MONDE = {'dx': DXL, 'pas': CP, 'x0': CX0, 'y0': CY0, 'nx': CNX, 'ny': CNY, 'RW': 37.8, 'RD': 22.6, 'Y0': 0.25,
         'obs': OBSJ, 'portes': [[round(p['x'] + DXL, 2), round(p['y'], 2)] for p in PORTES_J],
         'routes': {k: [porter(*q) for q in v] for k, v in ROUTES.items()}, 'rondes': [porter(*q) for q in RONDES],
         'postes': {f'{a},{b}': porter(a, b) for a, b in POSTES}}
json.dump(MONDE, open(os.path.join(OUT, 'monde.json'), 'w'), separators=(',', ':'))
print('combat :', len(OBSJ), 'obstacles ; portes', MONDE['portes'])

# ---------- un aperçu : ce qui se marche (vert), se saute (bleu), ni l'un ni l'autre (rouge) ----------
V = img.astype(np.float32).copy()
V[MARCHE] = V[MARCHE] * 0.6 + np.array([80, 220, 80]) * 0.4
V[SAUTE] = V[SAUTE] * 0.55 + np.array([255, 200, 60]) * 0.45
ns = SALLEM_P & ~MARCHE & ~SAUTE; V[ns] = V[ns] * 0.55 + np.array([60, 60, 255]) * 0.45
cv2.imwrite(os.path.join(ICI, 'rendu', 'apercu-cases.jpg'), cv2.resize(V.astype(np.uint8), (2192, 936)), [cv2.IMWRITE_JPEG_QUALITY, 80])
print('ok :', len(OBJETS), 'objets ;', len(LUM), 'lumières')
