# Maquette en blocs du quartier de la ville d'en bas (Brumeval) — construite dans Blender (module bpy)
# Tout ce qui doit rester pareil d'une vue à l'autre est DANS la maquette : bâtiments, dômes, colonnades, balustrades,
# allées, escaliers, ponts, piliers de la voûte, cristaux géants, massifs. Les couleurs sont un code (voir LISEZ-MOI.md).
import os, sys, json, math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))

random.seed(7)
D = json.load(open(HERE + '/plan.json'))
D['streams'] = [S for S in D['streams'] if not any(x < 250 and y > 510 for x, y in S)]      # les deux ruisseaux du sud-ouest : sous la pente douce (voir plus bas)
# Romain, 11 décembre, 0 h 50, sur le ruisseau qui sort de la place de l'Étoile : « il faut le modéliser, tu le fais bien aller jusqu'au canal principal […] qu'il
# suive l'escalier peut-être. Et à la limite il passe vraiment sous l'escalier et ça fait un petit pont, ça peut être sympa » ; puis : « ça va être ta mission. Tous
# les cours d'eau, tu les fais mieux passer et tu fais passer avec des petits ponts […] tu fais vraiment en sorte qu'ils soient bien tracés ». Les quatre ruisseaux
# (de l'amphithéâtre, de l'observatoire, de la place de l'Étoile, du parc) vont déjà jusqu'au canal. Ici : leur tracé est arrondi (plus de coudes secs), celui du parc
# passe au nord du moulin (il traversait son mur) ; plus bas (RUISSEAUX CREUSÉS), leur lit est creusé : sous un chemin, il passe 1,3 m plus bas — la dalle fait le pont.
def arrondi(P, tours=2):
    P = [list(map(float, q)) for q in P]
    for _ in range(tours):
        Q = [P[0]]
        for a_, b_ in zip(P[:-1], P[1:]): Q += [[a_[0] * 0.75 + b_[0] * 0.25, a_[1] * 0.75 + b_[1] * 0.25], [a_[0] * 0.25 + b_[0] * 0.75, a_[1] * 0.25 + b_[1] * 0.75]]
        P = Q + [P[-1]]
    return P
ET_R = 11.5; ET_A = math.radians(117.0); ET_SORTIE = [530 + 43.0 * math.cos(ET_A), 360 + 43.0 * math.sin(ET_A)]      # le bassin de l'Étoile, la rigole, l'endroit où l'eau quitte la place
for S in D['streams']:
    if list(S[0]) == [86, 300]:
        S[-1] = [329, 348]; S.insert(-1, [290, 342])
        S[0] = [100, 284]          # Romain, 11 décembre, 2 h : « l'eau qui vient du lac, qu'on voie bien la liaison jusqu'au ruisseau » : il part du bord du bassin du parc
    if list(S[0]) == [146, 214]: S[0] = [151, 243]       # il part de la grande fontaine derrière la scène de l'amphithéâtre (« LA FONTAINE DE LA SCÈNE »)
    if list(S[0]) == [514, 204]: S[:] = [[446, 220], [420, 216], [386, 212]]      # il part du bassin miroir au pied de l'observatoire (il partait de dessous son parvis)
    if list(S[0]) == [522, 374]: S[0] = list(ET_SORTIE)                  # Romain, 0 h 49 : l'eau « passe un peu au milieu de nulle part » : elle part du bassin
D['streams'] = [arrondi(S) for S in D['streams']]
G = D['grid']; X0, Y0, ST, NX, NY = G['x0'], G['y0'], G['step'], G['nx'], G['ny']
Hh = np.array(G['h'], dtype=np.float64).reshape(NY, NX)   # hauteurs en unités du plan
SX = 0.2      # 1 unité du plan = 0,2 m
SZ = 0.25     # 1 unité de hauteur = 0,25 m
CX, CY = 340.0, 350.0

def wx(x): return (x - CX) * SX
def wy(y): return -(y - CY) * SX

# ---------- LE RECUL DU PALAIS — Romain, 12 décembre, 15 h 14 (après ses essais de peinture) : « la paroi est toujours trop haute. Moi, je veux vraiment un
# truc naturel… La pierre, elle est jamais naturellement droite comme ça » ; « tu recules énormément le palais. Tu pousses tout, ça va créer une sorte d'énorme
# crevasse à combler… on repousse aussi la grotte qui est à sa droite… le palais d'Elyra, la grotte qui est à droite et aussi tout ce qui est à gauche, tu le
# gardes, c'est juste que tu le repousses. Et après tu combles. Mais je veux vraiment que ça soit une pente naturelle de montagne » ; 17 h 03, sur le plan
# proposé (25 m, la caméra de l'image des combats reculée avec) : « ok, vas-y, fais-moi ça ».
# Comment : toute la maquette est encore calculée comme avant, sur le plan d'avant (plan.json, et tout ce qui suit) ; puis, juste avant les caméras des arrêts,
# tout ce qui est au sud de la falaise est poussé de RECUL unités vers le sud (« LE RECUL, APPLIQUÉ », plus bas). Entre la ligne du pied de la falaise (N) et
# celle de son haut (S), le décalage va de 0 à RECUL : ce qui est là (le terrain, l'eau, les chemins) est étiré ; un bâtiment, une colonne, un arbre y glisse
# d'un bloc. La bande (sur toute la largeur de la caverne, pour que la caverne, la voûte et la ville au loin reculent ensemble) suit les falaises : le flanc
# nord de la colline de la grotte, la falaise du grand escalier, le dessous de la terrasse est, puis à travers le plateau de l'est (entre ses maisons).
# Au milieu (le grand escalier d'avant, enlevé), la montagne et sa montée sont faites après le recul (« LA MONTÉE DANS LA MONTAGNE »).
# Les coordonnées écrites dans chemins.json, et celles des vues (render_trajet.py…) sont celles d'APRÈS le recul ; plan.json et entrees.json restent dans le plan d'avant.
RECUL_PALAIS = True
RECUL = 100.0 if RECUL_PALAIS else 0.0                               # 20 m (un nombre pair : les rangées du terrain retombent pile sur les anciennes)
# Romain, 18 h 28 : « peut-être qu'il faut le reculer juste de 20 mètres » (25 m : « un peu trop reculé ») ; 18 h 32 – 18 h 35 : baisser le palais (« il y avait
# aussi une solution de baisser la hauteur du palais »), pour une pente pas trop raide, « pour qu'on puisse justement faire ces terrasses » ; « ouais » à 6 m.
# Tout ce qui recule descend aussi, dans la même proportion : BAISSE m au sud de la bande, 0 au nord (dans la bande, la pente s'adoucit d'autant).
BAISSE = 6.0 if RECUL_PALAIS else 0.0
KZ = BAISSE / RECUL if RECUL else 0.0                                 # (m de descente par unité de recul)
RECUL_BANDE = [(-260.0, 537.0, 558.0), (100.0, 537.0, 558.0), (118.0, 520.0, 548.0), (150.0, 510.0, 540.0), (185.0, 500.0, 517.0), (255.0, 497.0, 512.0),
               (282.0, 492.0, 506.0), (300.0, 468.0, 506.0), (398.0, 468.0, 506.0), (405.0, 486.0, 506.0), (412.0, 487.0, 508.0), (430.0, 510.0, 530.0),
               (436.0, 518.0, 534.0), (445.0, 523.0, 537.0), (453.0, 524.0, 539.0), (463.0, 524.0, 539.5), (470.0, 524.0, 556.0), (490.0, 572.0, 610.0),
               (1060.0, 572.0, 610.0)]
# (Romain, 21 h 47 : « répare tous les bugs autour de la maison ronde… il y a des trucs qui ont été élargis… remets-les normalement » : la bande passe
# maintenant juste au sud de la maison ronde, de son coin arrondi et de ses balustrades, qui ne s'étirent plus ; et le coin nord-est de la terrasse est du
# temple est tout entier au sud de la bande : son dessus ne penche plus)
# (x, N, S) : au nord de N rien ne bouge (le marché, la maison ronde et sa terrasse, l'école…) ; au sud de S tout recule de RECUL (le parvis, ses balustrades,
# la terrasse est, l'escalier de l'est, la grotte, le hangar…) ; vérifié sur les emprises : rien d'un seul tenant n'est à cheval
_RB_X, _RB_N, _RB_S = (np.array([q[i] for q in RECUL_BANDE]) for i in range(3))
def recul_dy(x, y):
    """de combien (unités du plan, vers le sud) le point (x, y) du plan d'avant recule"""
    x = np.asarray(x, dtype=float); y = np.asarray(y, dtype=float)
    n_ = np.interp(x, _RB_X, _RB_N); s_ = np.interp(x, _RB_X, _RB_S)
    return RECUL * np.clip((y - n_) / (s_ - n_), 0.0, 1.0)
def recul_pt(x, y): return float(x), float(y + recul_dy(x, y))
# LES CHEMINS QUI TRAVERSENT LA BANDE (12 décembre, soir) : avec la baisse, un chemin dessiné dans le plan d'avant puis étiré et baissé penchait (ses paliers et
# ses marches se tordaient, à l'ouest vers g3, à l'est vers s6 et p4). Maintenant chaque chemin est dessiné dans le plan d'APRÈS (sa vraie longueur, ses vraies
# hauteurs), puis chaque point de ses marches et de ses paliers est ramené dans le plan d'avant, relevé de ce que le recul lui fera descendre : le recul le remet
# exactement en place, droit et plat. Loin de la bande, ça ne change rien.
def recul_inv(x, yn):
    """l'inverse de recul_pt : le y du plan d'avant du point (x, yn) du plan d'après"""
    x = np.asarray(x, dtype=float); yn = np.asarray(yn, dtype=float)
    n_ = np.interp(x, _RB_X, _RB_N); s_ = np.interp(x, _RB_X, _RB_S)
    return np.where(yn <= n_, yn, np.where(yn >= s_ + RECUL, yn - RECUL, n_ + (yn - n_) * (s_ - n_) / (s_ - n_ + RECUL)))
def recul_coudes(P, pas=6.0):
    """la ligne P (plan d'avant) avec, en plus, les points où elle entre et sort de la bande, et des points tous les `pas` unités dedans (une ligne droite de la
    bande se courbe un peu dans le plan d'après) ; rend (la ligne, les indices des points ajoutés : ce ne sont pas des tournants)"""
    Q = [tuple(map(float, P[0]))]; faux = set()
    for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
        L = math.hypot(bx - ax, by - ay); n = max(2, int(L / 0.5)); t = np.linspace(0.0, 1.0, n + 1)
        x_ = ax + (bx - ax) * t; y_ = ay + (by - ay) * t; d_ = recul_dy(x_, y_)
        dans = (d_ > 1e-6) & (d_ < RECUL - 1e-6); ajout = []; dernier = -1e9
        for k in range(1, n):
            bord = dans[k] != dans[k - 1]
            if bord or (dans[k] and (t[k] - dernier) * L >= pas and (t[k] - 0.0) * L >= 1.0 and (1.0 - t[k]) * L >= 1.0):
                ajout.append(t[k]); dernier = t[k]
        for tk in ajout:
            if tk * L < 0.75 or (1 - tk) * L < 0.75: continue
            Q.append((ax + (bx - ax) * tk, ay + (by - ay) * tk)); faux.add(len(Q) - 1)
        Q.append((float(bx), float(by)))
    return Q, faux

# ---------- outils de distance ----------
def dist_poly(P, X, Y):
    m = np.full(np.shape(X), 1e9)
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        dx, dy = c - a, d - b
        t = np.clip(((X - a) * dx + (Y - b) * dy) / (dx * dx + dy * dy), 0, 1)
        m = np.minimum(m, np.hypot(a + t * dx - X, b + t * dy - Y))
    return m
def dist1(P, x, y): return float(dist_poly(P, np.array([x], dtype=float), np.array([y], dtype=float))[0])

xs = X0 + np.arange(NX) * ST; ys = Y0 + np.arange(NY) * ST
GX, GY = np.meshgrid(xs, ys)
Z = Hh * SZ                                   # mètres

CANAL_IN = D['canal']
CANAL_LONG = D['canal'] + [[140, 800], [120, 960]]
CANAL = [[452, 40]] + CANAL_LONG
dc = dist_poly(CANAL_LONG, GX, GY)
# canal creusé, quais droits
bed = -1.3
Z = np.where(dc < 11, bed, np.where(dc < 13.5, np.minimum(Z, bed + (dc - 11) / 2.5 * (np.maximum(Z, 0.6) - bed)), np.maximum(Z, 0.6 * np.clip((dc - 11) / 6, 0, 1))))
# ruisseaux : petit lit
STREAM_D = np.full(GX.shape, 1e9)
for S in D['streams']:
    ds = dist_poly(S, GX, GY); STREAM_D = np.minimum(STREAM_D, ds)
    Z = np.where(ds < 3.5, Z - 0.35 * (1 - ds / 3.5), Z)
def stream_d(x, y): return min(dist1(S, x, y) for S in D['streams'])

def hz(x, y):
    fi = min(max((x - X0) / ST, 0), NX - 1.001); fj = min(max((y - Y0) / ST, 0), NY - 1.001)
    i, j = int(fi), int(fj); u, v = fi - i, fj - j
    return Z[j, i] * (1 - u) * (1 - v) + Z[j, i + 1] * u * (1 - v) + Z[j + 1, i] * (1 - u) * v + Z[j + 1, i + 1] * u * v
hz_raw = hz

def flatten_rect(x0, y0, x1, y1, level=None, mode='mid', margin=3):
    global Z
    m = (GX >= x0) & (GX <= x1) & (GY >= y0) & (GY <= y1)
    if level is None:
        vals = Z[m]; level = {'mid': float(np.median(vals)), 'max': float(vals.max()), 'min': float(vals.min())}[mode]
    d = np.maximum(np.maximum(x0 - GX, GX - x1), np.maximum(y0 - GY, GY - y1))
    w = np.clip(1 - d / margin, 0, 1)
    Z = Z * (1 - w) + level * w
    return level

def flatten_disc(cx, cy, r, level=None, margin=3):
    global Z
    d = np.hypot(GX - cx, GY - cy)
    if level is None: level = hz(cx, cy)
    w = np.clip(1 - (d - r) / margin, 0, 1)
    Z = Z * (1 - w) + level * w
    return level

LV = {}
LV['belv'] = flatten_rect(277, 29, 393, 80, mode='max')
# Romain, 10 décembre, 23 h 41 : « l'observatoire est plus grand que la montagne […] tu peux réduire un peu l'observatoire pour qu'il rentre bien sur la montagne ».
# Son parvis fait 9 m de rayon (il en faisait 12) ; la tour, les colonnes et le dôme sont réduits d'autant (OBS_K).
# Romain, 11 décembre, 1 h 51 : « l'observatoire est encore un peu trop large […] il dépasse encore un peu trop de la montagne. Donc réduis-le encore un peu » :
# 7,4 m de rayon (OBS_R 37).
OBS_R = 37.0; OBS_K = OBS_R / 60.0
LV['obs'] = flatten_disc(509, 184, OBS_R)
# L'OBSERVATOIRE SUR SON SOCLE À ARCADES — Romain, 11 décembre, 14 h 30 : « sous l'observatoire, dans la montagne, au lieu d'avoir une montagne aussi haute, on
# pourrait y avoir aussi une rangée de balustrades… comme ça [les arcades de son image de référence]. Ça pourrait être joli ». La butte sous le parvis est
# abaissée de OBS_SOCLE m tout autour ; le parvis est porté par un socle rond, deux rangées d'arcades l'une sur l'autre (« L'OBSERVATOIRE : LE SOCLE »).
OBS_ARCADES = True; OBS_SOCLE = 5.6
if OBS_ARCADES:
    r_o_ = np.hypot(GX - 509, GY - 184); z_ob_ = LV['obs'] - OBS_SOCLE
    w_o_ = np.clip((OBS_R + 18.0 - r_o_) / 10.0, 0, 1) * (r_o_ > OBS_R - 1.0)
    Z = np.where(w_o_ > 0, np.minimum(Z, Z * (1 - w_o_) + (z_ob_ - 0.1) * w_o_), Z)
LV['amph'] = flatten_disc(140, 194, 64, level=hz(140, 230))
LV['marche'] = flatten_rect(332, 396, 400, 468, level=max(hz(366, 432), 1.2))
LV['etoile'] = flatten_disc(530, 360, 43)
LV['cour'] = flatten_rect(295, 527, 395, 583, mode='mid')            # le niveau du parvis (calculé sur l'ancienne cour : il ne change pas)
LV['temple'] = flatten_rect(285, 654, 405, 726, level=LV['cour'] + 1.4)   # les terrasses du temple (le socle est posé dessus)
flatten_rect(250, 518, 285, 648, level=LV['cour'] + 2.8)             # la terrasse ouest, au-dessus du canal
flatten_rect(405, 540, 462, 705, level=LV['cour'] + 2.8)             # la terrasse est (elle s'arrête au cratère)
flatten_rect(285, 507, 405, 651, level=LV['cour'])                   # en dernier : le parvis des combats, 24 m x 25 m (calé sur l'image des combats), et les massifs au pied du temple
flatten_rect(261, 545, 285, 571, level=LV['cour'] - 0.4, margin=1); flatten_rect(405, 545, 429, 571, level=LV['cour'] - 0.4, margin=1)      # sous les deux grands escaliers de côté
LV['hangar'] = flatten_rect(552, 30, 654, 88, mode='mid')
# Romain, 11 décembre, 2 h 55 : « les thermes, le bâtiment, il vole » (il était dessiné à la hauteur d'un autre calcul : zt était réutilisé plus bas) ; « un escalier
# qui parte du côté gauche de la scène pour aller vers les thermes, parce que les thermes, ils ont pas vraiment de chemin propre à eux » : les thermes sont posés
# sur le plateau de l'amphithéâtre (13 m), et leur porte est reliée au côté gauche de la scène (« Allee de Thermes », plus bas).
LV['thermes'] = flatten_rect(30, 150, 70, 228, level=LV['amph'], margin=4)
# LA FONTAINE DE LA SCÈNE — Romain, 2 h : « derrière la scène, une grosse fontaine ; la fontaine, elle part d'un côté sous l'escalier comme tu as fait et de l'autre
# elle peut se déverser dans le lac, avec des petites cascades ». Un grand bassin rond (4,4 m de large) derrière la scène, une vasque à deux étages au milieu ;
# à l'est part le ruisseau (il passe sous l'escalier de la sortie de la Lyre) ; au sud-ouest, quatre petits bassins en cascade descendent jusqu'au lac du parc.
FONT_C = (140.0, 240.0); FONT_R = 11.0
LV['fontaine'] = flatten_disc(FONT_C[0], FONT_C[1], FONT_R + 2.0, level=LV['amph'])
FONT_CASC = [(131.0, 248.0), (117.0, 263.0)]          # du bord du bassin au bord du lac
# LE BASSIN MIROIR — Romain, 2 h 04 : « la rivière qui part de l'observatoire, faudrait trouver un endroit où il y a une petite zone d'eau » ; d'accord (« ouais, ok »)
# pour un bassin miroir au pied de l'observatoire, où se reflètent les cristaux de la voûte : 4,4 m sur 2,8 m, d'où part le ruisseau.
MIROIR = (447.0, 214.0, 469.0, 228.0)
LV['miroir'] = flatten_rect(*MIROIR, level=7.2, margin=3)
# Romain, 11 décembre, 0 h 43 : « la serre est pas bien placée. Tu peux enlever la maison qui est à côté de la serre et tu mets la serre bien sur toute la zone. »
# Elle était traversée par un chemin (g2–t) et un autre lui coupait un coin (c–t) : elle glisse de 2,7 m vers l'ouest, s'agrandit vers le nord sur la place
# de la maison (12,6 m × 10,8 m au lieu de 12,6 × 8,4), et le chemin g2–t est enlevé (on passe par le grand laboratoire : g2–lb–t).
SERRE = (148.0, 425.0, 211.0, 479.0)
LV['serre'] = flatten_rect(SERRE[0] - 0.5, SERRE[1], SERRE[2] + 0.5, SERRE[3], mode='mid')
# LE PETIT MARCHÉ DE LA SERRE — Romain, 11 décembre, 1 h 54 : le marché « peut-être même qu'il aille jusqu'à la serre » ; « tu agrandis vraiment la zone du
# marché ». Au bout du pont du marché, devant la porte est de la serre : une petite place pavée (7,2 m × 10,8 m) avec des étals ; la route c–t la traverse.
PSERRE = (212.0, 426.0, 248.0, 480.0)
LV['pserre'] = flatten_rect(*PSERRE, level=LV['serre'] + 0.30)
# ---------- LA PENTE DOUCE À DROITE DU TEMPLE ET LA GROTTE DU CANAL — Romain, 10 décembre, 23 h 51 – 23 h 53, à la voix : « quand on est de face au palais
# d'Elyra, le côté droit, j'aimerais bien que la montagne descende doucement, qu'elle soit pas abrupte comme les autres faces […] et que l'eau qui passe soit
# sous la colline et que ça fasse une sorte de grotte » ; « ça va éliminer pas mal d'immeubles, mais c'est pas grave, tu les enlèves » ; « on écrème un petit
# peu et après on remettra ». Face au temple, la droite = l'ouest du plan = le côté du canal. ----------
# PENTE_K = la crête (le bord ouest de la terrasse ouest, puis le mur ouest du temple). À l'ouest, le sol descend à 27° (PENTE_G) : il faut 44 m pour perdre
# 23 m, donc la pente couvre tout le quartier sud-ouest, jusqu'au bord. Au nord (ligne PENTE_YN), la colline reste une falaise (70°) : la serre, le grand
# laboratoire et l'arrêt des serres ne bougent pas. Le canal entre sous la colline par une grotte (GROTTE), dans cette falaise, et ne ressort plus dans le quartier.
PENTE_K = [(250, 520), (250, 648), (285, 652), (285, 705)]; PENTE_YN = 510.0; PENTE_G = 0.51; GROTTE = (237.7, 520.0)
pz = (GY > PENTE_YN) & (((GX < 250) & (GY <= 650)) | ((GX < 285) & (GY > 650)))
ph = np.minimum(LV['cour'] + 2.8 - PENTE_G * dist_poly(PENTE_K, GX, GY) * SX, np.maximum(Z, 0.8) + 2.75 * SX * (GY - PENTE_YN))
Z = np.where(pz & ((dc >= 14.5) | (GY >= GROTTE[1])), np.maximum(Z, np.maximum(ph, 0.8)), Z)      # le canal reste à ciel ouvert jusqu'à la grotte, entre deux berges qui montent
flatten_disc(86, 620, 30); flatten_rect(139, 581, 173, 604, mode='mid')                           # un replat pour le pilier sud-ouest et pour le lavoir
# le canal à ciel ouvert s'arrête à la grotte : tout ce qui suit (ponts, berges, parcelles, eau) ne connaît plus que lui
D['canal'] = D['canal'][:7] + [list(GROTTE)]; CANAL_IN = D['canal']; CANAL_LONG = D['canal']; dc = dist_poly(CANAL_LONG, GX, GY)
# LA GRANDE GROTTE — Romain, 11 décembre, 0 h 51 : « la grotte, je veux qu'on puisse voir l'intérieur et que ça soit beaucoup plus grand. Que ça soit une immense
# grotte, qu'elle soit très haute, et que dedans il y ait des stalagmites » ; un chemin dedans ? « non ». Sa forme (GR_C, GR_R : une ellipse de 12 m sur 13,6 m sous
# la colline ; plus l'entaille de l'entrée), et la ligne du canal qui y entre et va jusqu'au fond. Construite juste avant le terrain (« LA GRANDE GROTTE », plus bas).
GR_C = (218.0, 552.0); GR_R = (30.0, 34.0); GR_EP = 1.2
GR_LIGNE = [(258, 490), list(GROTTE), (228, 540), (218, 562), (210, 578)]
def gr_front(x): return 540.0 - 14.0 * ((np.asarray(x, dtype=float) - 222.0) / 28.0) ** 2      # le bord de la voûte côté entrée : un arc (haut au milieu)
# Romain, 11 décembre, vers 2 h : « augmente la profondeur de la grotte, qu'on voie que la grotte, elle se prolonge beaucoup plus loin. Et comme ça, ça finira
# en fondu au noir » ; « on voit que ça s'arrête tout de suite devant l'entrée ». Au fond de la grande salle, un boyau continue sous la colline, dans l'axe
# de l'arrivée du canal puis en s'écartant un peu (GR_TUNNEL, 16 m de plus) : de plus en plus étroit (6,4 m → 3,2 m) et de plus en plus bas (14 m → 5 m sous
# plafond), le canal dedans jusqu'au bout ; sa roche devient de plus en plus sombre, jusqu'au noir (le fondu au noir).
GR_TUNNEL = [(210, 578), (200, 600), (192, 625), (186, 650)]
GR_LIGNE = GR_LIGNE + [list(q) for q in GR_TUNNEL[1:]]
def gr_tunnel(X, Y):
    """(distance au boyau, t de 0 à l'entrée du boyau à 1 au fond) pour chaque point"""
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float); dm = np.full(X.shape, 1e9); sm = np.zeros(X.shape); acc = 0.0
    for (a, b), (c, e) in zip(GR_TUNNEL[:-1], GR_TUNNEL[1:]):
        vx, vy = c - a, e - b; L = math.hypot(vx, vy); t = np.clip(((X - a) * vx + (Y - b) * vy) / (L * L), 0, 1); d = np.hypot(X - a - t * vx, Y - b - t * vy)
        m = d < dm; dm[m] = d[m]; sm[m] = acc + t[m] * L; acc += L
    return dm, sm / acc
def gr_dans(X, Y, boyau=True):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    m = (((X - GR_C[0]) / GR_R[0]) ** 2 + ((Y - GR_C[1]) / GR_R[1]) ** 2 < 1.0) | ((np.abs(X - 224.0) < 24.0) & (Y > 505.0) & (Y < 545.0))
    if boyau: d, t = gr_tunnel(X, Y); m = m | (d < 16.0 - 8.0 * t)
    return m & (X < 248.5)

# LE CRATÈRE ENLEVÉ, LA MAISON RONDE AUX ARCADES, LES BALCONS DU MARCHÉ — Romain, 11 décembre, 14 h 30 et 14 h 34 (avec une capture) : « on va enlever cette
# histoire de cratère, on trouvera autre chose dans l'histoire… mettre une jolie maison très originale là… et en dessous de la maison, il y a toutes des
# arcades jolies, avec des jardins » ; « sous le cratère… un côté un petit peu arrondi… des arcades en arrondi, en épousant bien la zone » ; « tu peux les faire
# aussi continuer sous la petite maison… et après tu peux en mettre une autre rangée. Tu enlèves les arcades du marché… et à la place tu incrustes dans le sol
# des jolies petites arcades, de sorte que ça fasse un balcon… sur l'arcade un espace où on peut marcher avec des fleurs… tu peux enlever la barrière au bord
# de la route… qu'on puisse accéder au balcon qui donne sur le marché. Et tu fais ça des deux côtés de l'escalier ».
CRATERE_ENLEVE = True; MAISON_RONDE = True; MR_C = (452.0, 492.0); MR_SECT = (206.0, 334.0)      # le milieu, et le côté arrondi (angles du plan, y vers le bas)
BALCONS_MARCHE = True; ARCADES_MAISON101 = True
# cratère
# Romain, 23 h 43 : « le cratère, faut que ça soit plus clair que c'est un cratère » : sa forme est posée plus bas, à la fin du bloc des entrées (une cuvette
# bien ronde à fond plat, un bourrelet tout autour, un fond brûlé) ; ici, seulement un premier creux pour que les chemins l'évitent.
CRAT = (456.0, 500.0); dcr = np.hypot(GX - CRAT[0], GY - CRAT[1])
if not CRATERE_ENLEVE: Z = np.where(dcr < 22, Z - 4.0 * np.clip(1 - (dcr / 22) ** 2, 0, 1), Z)
# bassin du parc
dpo = np.hypot((GX - 108) / 24, (GY - 272) / 12)
pond_level = hz(108, 272)
Z = np.where(dpo < 1.15, np.minimum(Z, pond_level - 0.5 * np.clip(1.15 - dpo, 0, 1) * 2), Z)
# LE GRAND BASSIN DU PARC — Romain, 11 décembre, 13 h 11 : « dans la partie jardin, là où il y a la grande mare, je trouve que c'est très pauvre ce qu'on a
# fait là. J'aimerais bien qu'on mette des décos dignes des plus grands jardins. Tu mets un peu tout ce qu'on peut trouver dans des jardins luxueux » ; « voilà,
# fais ça ». La mare devient un grand bassin en ellipse (8,8 m sur 5,6 m), creusé ici ; ses décors sont posés plus bas (« LE GRAND BASSIN DU PARC : LES DÉCORS »).
BASSIN_LUXE = True
BP_C, BP_A, BP_B = (108.0, 272.0), 22.0, 14.0
if BASSIN_LUXE:
    ebp_ = np.hypot((GX - BP_C[0]) / BP_A, (GY - BP_C[1]) / BP_B)
    Z = np.where(ebp_ < 1.04, np.minimum(Z, pond_level - 0.7), Z)
    # autour, comme dans les grands jardins, le sol est mis à plat (« les gens modifient leur terrain pour poser de jolis parterres ») : une esplanade de
    # 1,8 m tout autour de l'eau, 15 cm sous la margelle ; au-delà, le terrain rejoint l'ancien sur 1,6 m
    eout_ = np.hypot((GX - BP_C[0]) / (BP_A + 9.0), (GY - BP_C[1]) / (BP_B + 9.0)); ebord_ = np.hypot((GX - BP_C[0]) / (BP_A + 17.0), (GY - BP_C[1]) / (BP_B + 17.0))
    tb_ = np.clip((1.0 - ebord_) / (1.0 - (BP_A + 9.0) / (BP_A + 17.0)), 0.0, 1.0)
    Z = np.where((ebp_ >= 1.04) & (eout_ < 1.0), pond_level + 0.15, np.where((eout_ >= 1.0) & (ebord_ < 1.0), Z + (pond_level + 0.15 - Z) * tb_, Z))
# LE JARDIN DES THERMES — Romain, 11 décembre, 13 h 36 – 13 h 37 : « sur la partie en dessous… c'est pareil, il manque encore plein de trucs. C'est vide et c'est
# pas très joli » ; « la partie qui est en dessous des thermes ». Un grand jardin à la française, à plat (5,8 m), entre le mur des thermes (au nord), la terrasse
# du bassin du parc (à l'est) et le chemin du parc (au sud) ; ses décors plus bas (« LE JARDIN DES THERMES : LES DÉCORS »).
JARDIN_THERMES = True
JT_X0, JT_X1, JT_Y0, JT_Y1, JT_Z, JT_AXE = 22.0, 74.0, 232.0, 298.0, 5.8, 50.0
if JARDIN_THERMES:
    Z = np.where((GX >= JT_X0 - 1) & (GX <= JT_X1 + 1) & (GY >= JT_Y0 - 1) & (GY <= JT_Y1 + 1), JT_Z, Z)
# LA POINTE DES DEUX RUISSEAUX — Romain, 13 h 05 : le chemin tout droit du kiosque vers le moulin « sert à rien » : « on peut mettre quelque chose entre les
# 2 rivières, au bout du chemin, que ça mène à quelque chose… un petit truc joli » ; d'accord (13 h 06) pour une petite pointe en terrasse avec une fontaine et
# une statue, des parterres et un banc, d'où on regarde les deux ruisseaux rejoindre le canal (« LA POINTE DES DEUX RUISSEAUX », plus bas).
POINTE = True
# L'HORLOGE DES DEUX ROUES À EAU — Romain, 11 décembre, 14 h 30 : « pour le clocher avec les moulins, on a eu une petite incompréhension. Moi je voulais le faire
# derrière, là où il y a le bâtiment avec le moulin à eau… une sorte de petite zone un peu vide, une colline un peu vide… entre deux petites rivières… un bâtiment
# un peu original avec une grosse horloge et de chaque côté 2 moulins à eau. Pas des moulins à vent. Mais ce que t'as fait là, tu peux le laisser, c'est joli » ;
# (à la voix) « entre les 2 rivières… le petit chemin fait une sorte de U et derrière le U… une grande colline toute verte… vraiment rien dessus ». Le bâtiment
# suit le ruisseau du sud, sur la colline entre les deux ruisseaux (à l'ouest de la boucle du jardin) : HE_O = son milieu, HE_TH = l'angle du ruisseau.
HORLOGE_EAU = True
HE_O, HE_TH = (211.2, 329.3), math.atan2(9.0, 76.0)                  # (l'ancienne place, le long du ruisseau du sud : plus utilisée)
# REFAITE — Romain, 11 décembre, 17 h 52 – 17 h 53, à la voix, puis 18 h 03 avec son image de référence (une tour à grosse horloge dorée et engrenages sur un
# étage à colonnes, deux grandes roues à eau de chaque côté, un escalier jusqu'à la porte) : « le clocher… pas du tout dans le bon style » ; « les moulins à eau,
# il y en ait un sur la rivière de droite et un autre sur la rivière de gauche. Là, tu as mis les 2 moulins à eau sur la même rivière… le bâtiment tout en
# largeur… là où il y a la porte » ; « le moulin… quasiment collé au bâtiment qui est juste à côté de lui, un petit peu au-dessus » ; « une entrée, avec un
# nouvel escalier qui mène à la porte ». Donc : le bâtiment en travers de la colline, du ruisseau du nord à celui du sud (axe nord-sud, x = 230) ; la roue du nord
# contre la maison à dôme (la maison 046), celle du sud dans l'autre ruisseau ; la porte à l'est, en haut d'un grand escalier qui descend jusqu'au bout de la
# boucle de l'allée du jardin.
HE_X0, HE_X1, HE_Y0, HE_Y1, HE_ZB = 220.0, 240.0, 304.0, 332.0, 5.0      # le corps de l'horloge (unités du plan) et le sol de la porte (m)
HE_ESC = (246.0, 313.0, 323.0, 11)                                     # l'escalier : son haut (x), ses bords (y), le nombre de marches
# LE GRAND BASSIN D'ELYRA — Romain, 11 décembre, 13 h 46 : « rapprocher un petit peu la paroi de la montagne et faire sortir une cascade de là, qui ensuite… tout
# l'espace à droite, au lieu de la colline, un grand espace d'eau bien délimité avec des rebords… elle passe sous l'escalier et ensuite elle tombe en cascade là
# où il y a la grotte ouverte avec les stalactites » ; 14 h 30 : « là où tu vas faire le grand lac, à la droite du palais… une sorte de balustrade comme ça,
# tout arcadé comme sur l'image ». Sur la colline au-dessus de la grande grotte, au sud du long escalier : le bassin (LAC_P, l'eau à LAC_Z), une paroi de
# roche au sud d'où sort la cascade, un canal qui passe sous l'escalier et tombe devant la grotte.
LAC_ELYRA = True
# Romain, 11 décembre, 17 h 44 – 17 h 45, à la voix : « je voulais qu'il soit relié à une cascade qui sortait de la falaise… tu rapproches la falaise, quitte à
# enlever certains bâtiments… tu fais attention à ne pas toucher aux piliers et au temple, mais sur le côté, tu fais venir les falaises proches… et l'eau tombe
# directement dans un grand bassin… je veux qu'il soit beaucoup plus grand » ; « un petit bout de falaise… qui sort de nulle part, c'était pas ça que je voulais,
# c'était la grande falaise qui est derrière le temple… tu la fais venir jusqu'au bassin » ; « tu peux la faire tomber d'assez haut et elle vient glisser le long
# de la falaise jusqu'au bassin… il est censé passer sous l'escalier… via une sorte de petit pont… et l'eau tombe par-dessus la grotte, pas par en dessous ».
# Donc : la paroi de la caverne (CAVE) avance, depuis derrière le temple, jusqu'au bord sud du bassin ; le bassin va du long escalier à la falaise et jusqu'à
# x = 150 ; l'eau passe sous l'escalier (LAC_PONT : un petit pont en arche, de s = 2 à 14 le long de l'escalier s2 → g4), suit un canal taillé dans le dessus
# de la colline (LAC_CANAL) et tombe en rideau par-dessus le bord de la voûte de la grotte. (L'image des combats change sur son bord droit : accepté, 17 h 49.)
LAC_Z, LAC_X = 17.8, 232.0
LAC_U = (-108.0 / math.hypot(108.0, 67.0), 67.0 / math.hypot(108.0, 67.0)); LAC_N = (LAC_U[1], -LAC_U[0])      # le long de l'escalier s2 → g4, et vers le bassin
def lac_pt(s_, o_): return (226.0 + LAC_U[0] * s_ + LAC_N[0] * o_, 588.0 + LAC_U[1] * s_ + LAC_N[1] * o_)
LAC_PONT = (2.0, 14.0, 5.2)                                          # le petit pont : de s = 2 à 14, ses deux faces à 5,2 unités de l'axe de l'escalier
LAC_OB = 11.0                                                        # le bord nord du bassin : à 11 unités de l'axe de l'escalier
_xw_ = 150.0; _sw_ = (lac_pt(0, LAC_OB)[0] - _xw_) / -LAC_U[0]
LAC_P = [(240.0, 588.0), lac_pt(LAC_PONT[0], LAC_OB), lac_pt(LAC_PONT[0], LAC_PONT[2] + 0.2), lac_pt(LAC_PONT[1], LAC_PONT[2] + 0.2), lac_pt(LAC_PONT[1], LAC_OB),
         lac_pt(_sw_, LAC_OB), (_xw_, 705.0), (240.0, 670.0)]
LAC_FALAISE = [(244.0, 668.0), (150.0, 702.0)]                       # le pied de la falaise, au sud du bassin
LAC_CANAL = [lac_pt(8.0, -LAC_PONT[2]), lac_pt(8.0, -11.0), (215.5, 570.0), (219.5, 558.0), (224.0, 548.0), (226.5, 540.0)]     # du pont jusqu'au bord de la voûte de la grotte
def in_poly(P, X, Y):
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float); ins = np.zeros(X.shape, bool); n_ = len(P)
    for i_ in range(n_):
        x1_, y1_ = P[i_]; x2_, y2_ = P[(i_ + 1) % n_]
        ins ^= ((y1_ > Y) != (y2_ > Y)) & (X < (x2_ - x1_) * (Y - y1_) / (y2_ - y1_ + 1e-12) + x1_)
    return ins
if LAC_ELYRA:
    m_l_ = in_poly(LAC_P, GX, GY); d_l_ = dist_poly(LAC_P + [LAC_P[0]], GX, GY)
    Z = np.where(m_l_, LAC_Z - 1.1, Z)
    Z = np.where(~m_l_ & (d_l_ < 3.5), np.minimum(Z, LAC_Z + 0.5), Z)                         # le bord (plus bas dehors : le mur du bassin le tient)
    Z = np.where((GX >= 240) & (GX <= 247.5) & (GY >= 583) & (GY <= 666), LAC_Z + 0.5, Z)     # sous la galerie de l'est
    # (le passage sous le pont et le canal du nord : creusés après les chemins, juste avant la grotte — « LE CANAL DU BASSIN », plus bas)
# LE HANGAR DES GOLEMS SOUS LE PALAIS (« LE HANGAR DES GOLEMS SOUS LE PALAIS », plus bas) : la porte (HG_*), et la grotte sous le parvis (GROTTE_G)
HANGAR_SOUS_PALAIS = True
GROTTE_C, GROTTE_A, GROTTE_B = (345.0, 618.0), 76.0, 98.0          # 11 décembre, 14 h 20 (« la salle est toute petite… il me faut vraiment le triple ») : tout le dessous du parvis et
GROTTE_CUTS = [(265.0, 517.0, 403.0, 719.0), (403.0, 545.0, 427.0, 701.0)]   # du temple ; le plan de la salle (un rectangle aux coins arrondis) et ce qui est creusé : partout où le dessus
GROTTE_SOL, GROTTE_H, GROTTE_TOIT = 2.2, 18.0, 20.5                  # est à plus de 21 m (le parvis, le socle du temple, les terrasses) ; le sol au niveau du marché, 18 m sous la voûte
def dans_grotte(x, y):                                               # sous la salle (avec sa marge : la paroi est irrégulière) — et pas au bord, où l'on voit la terre et les buissons
    return any(C[0] <= x <= C[2] and C[1] <= y <= C[3] for C in GROTTE_CUTS) and ((x - GROTTE_C[0]) / (GROTTE_A * 1.12)) ** 4 + ((y - GROTTE_C[1]) / (GROTTE_B * 1.12)) ** 4 < 1.0

# ---------- LA MONTAGNE DERRIÈRE LE BELVÉDÈRE — Romain, 10 décembre, vers 23 h 50, à la voix : « le belvédère, je voudrais qu'il soit un peu intégré dans
# une montagne. Tout ce qui est derrière le belvédère, tu m'as fait une continuité de ville : tu peux enlever tous les bâtiments et faire en sorte que c'est
# la roche qui est là. Et là, on va mettre une cascade. » ; « c'est la paroi nue de la roche » (pas des jardins : la seule roche nue de la ville). ----------
# MONT_PIED = le pied de la paroi, d'ouest en est : il passe juste derrière le belvédère, avance en éperon jusqu'au bassin de la chute (la cascade tombe de
# cet éperon), puis repart derrière le hangar. Au nord de cette ligne, le sol monte à 70° jusqu'à la voûte (48 m plus haut).
# Romain, 11 décembre, 0 h 54 : « le belvédère, qu'il soit collé à la roche, tu l'as pas fait coller par derrière » : le pied de la paroi passe maintenant 1,5 unité
# DANS la terrasse du belvédère (y = 30,5), et la roche part du niveau du belvédère (MONT_BASE), au lieu de partir du sol plus bas qu'il y avait derrière.
MONT_PIED = [(40, -60), (150, -10), (200, 18), (262, 27), (276, 30.5), (394, 30.5), (400, 27), (428, 60), (436, 68), (458, 68), (468, 56), (476, 27), (520, 10), (600, -20), (700, -50)]
def mont_dedans(X, Y):
    """vrai pour les points dans la montagne (au nord de MONT_PIED)"""
    P = MONT_PIED + [(700, -400), (40, -400)]; X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float); ins = np.zeros(X.shape, bool)
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if b == d: continue
        ins ^= ((b > Y) != (d > Y)) & (X < a + (Y - b) * (c - a) / (d - b))
    return ins
MONT_D = np.where(mont_dedans(GX, GY), dist_poly(MONT_PIED, GX, GY), 0.0)          # à combien d'unités on est entré dans la montagne
BELV_Z = LV['belv'] + 0.3
d_belv = np.hypot(np.maximum(np.maximum(277 - GX, GX - 393), 0), np.maximum(np.maximum(29 - GY, GY - 80), 0))
MONT_BASE = np.maximum(Z, BELV_Z - 0.55 * d_belv)
Z = np.where(MONT_D > 0, np.minimum(MONT_BASE + np.minimum(0.55 * MONT_D, 48.0) * (1 + 0.05 * np.sin(GX * 0.05 + GY * 0.04) + 0.03 * np.sin(GX * 0.11 - GY * 0.08)), 66.0), Z)
def mont_d(x, y): return float(MONT_D[min(max(int(round((y - Y0) / ST)), 0), NY - 1), min(max(int(round((x - X0) / ST)), 0), NX - 1)])

# ---------- LA CAVERNE SE REFERME AUTOUR DE LA VILLE — Romain, 11 décembre, 2 h 58 – 3 h 07, à la voix : derrière le temple, « il y a plus trop de ville, c'est la
# grotte, la fin de la grotte » ; « une sorte d'arche de roche naturelle, une arche qui fait bien la symétrie avec le temple, qui passe derrière » ; « tout l'arrière du
# temple, il faut prolonger le caillou pour que ce soit la fin de la grotte », « dans les parois de la grotte », « parce qu'il y a tous les bâtiments qu'on peut pas
# visiter, le fouillis de bâtiments » ; « derrière le temple, tu mets 2 grands piliers de roche et tu fais venir le dôme sur ces piliers de roche, et après derrière ça
# vient se terminer, la grotte se referme ; et après tu englobes la totalité de la ville dans cette roche ». Donc : plus de « ville au loin » ; tout autour de la ville,
# la paroi de la caverne (roche nue, comme la montagne du belvédère) monte jusqu'à la voûte ; derrière le temple, une alcôve où se dressent deux grands piliers de
# roche, symétriques par rapport au temple, sur lesquels la voûte descend en arche (« L'ARCHE DU FOND », plus bas) ; puis l'alcôve se referme.
# Romain, 3 h 17 : « j'aurais préféré que tu laisses les bâtiments qui étaient à droite et à gauche du temple, toute la forêt de bâtiments » : la ville au loin revient ;
# la roche ne ferme que derrière le temple (un massif qui avance jusqu'à lui, avec l'alcôve des deux piliers) et tout au bout, au-delà de la ville au loin.
# Puis : « repousse un petit peu les roches sur le côté droit et gauche, histoire qu'on revoie les bâtiments » : la paroi passe une vingtaine de mètres au-delà
# de la ville, derrière une bande de ville au loin ; elle n'avance jusqu'au temple que derrière lui.
CAVE = [(-110, -200), (790, -200), (790, 830), (495, 830), (495, 762), (438, 752), (428, 812), (262, 812), (252, 752), (205, 762), (205, 830), (-110, 830)]
if LAC_ELYRA:          # 11 décembre, 17 h 44 : la grande falaise de derrière le temple avance, sur le côté ouest, jusqu'au bassin (le temple et les piliers ne bougent pas)
    CAVE = CAVE[:8] + [(257, 752), (251, 704), LAC_FALAISE[0], LAC_FALAISE[1], (137, 714), (142, 770), (165, 830), (-110, 830)]
def cave_dedans(X, Y):
    """vrai pour les points dans la caverne (à l'intérieur de CAVE) ; au nord, c'est la montagne du belvédère qui ferme"""
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float); ins = np.zeros(X.shape, bool)
    for (a, b), (c, d) in zip(CAVE, CAVE[1:] + CAVE[:1]):
        if b == d: continue
        ins ^= ((b > Y) != (d > Y)) & (X < a + (Y - b) * (c - a) / (d - b))
    return ins
CAVE_D = np.where(cave_dedans(GX, GY), 0.0, dist_poly(CAVE + CAVE[:1], GX, GY))       # à combien d'unités on est entré dans la paroi
CAVE_K = 0.55 + (0.35 * np.clip((745.0 - GY) / 25.0, 0, 1) * np.clip((262.0 - GX) / 8.0, 0, 1) if LAC_ELYRA else 0.0)     # la falaise du bassin : plus raide
Z = np.where(CAVE_D > 0, np.minimum(Z + np.minimum(CAVE_K * CAVE_D, 60.0) * (1 + 0.05 * np.sin(GX * 0.05 + GY * 0.04) + 0.03 * np.sin(GX * 0.11 - GY * 0.08)), 68.0), Z)
ARCHE_P = [(290.0, 772.0), (400.0, 772.0)]          # les deux grands piliers de roche derrière le temple (le temple est centré sur x = 345)

# ---------- arrêts et niveaux des places ----------
SP = D['stops']
def off_stream(x, y):
    for S in D['streams']:
        for it in range(10):
            d0 = dist1(S, x, y)
            if d0 >= 8: break
            gx = dist1(S, x + 1, y) - dist1(S, x - 1, y); gy = dist1(S, x, y + 1) - dist1(S, x, y - 1)
            L = math.hypot(gx, gy)
            if L < 1e-6: gx, gy, L = 0.6, -0.8, 1.0
            x += gx / L * 1.5; y += gy / L * 1.5
    return x, y
SPX = {}
for key, (x, y) in SP.items():
    if key == 'mk': x += 8
    SPX[key] = off_stream(x, y)
STOPS = np.array(list(SPX.values()), dtype=float)

zb = LV['belv']; zo = LV['obs']; za = LV['amph']; zm = LV['marche']; ze = LV['etoile']; zcour = LV['cour']
# ce que voit la caméra de l'image des combats (la même que plus bas, « Camera de l image des combats ») : pour ne rien poser qui s'y verrait
from mathutils import Euler
CAMC_LOC = Vector((wx(345.0), wy(651 - 17 * 1.2 - 42.76 / 0.2), zcour + 0.15 + 12.2))
CAMC_RT = Euler((math.pi / 2 - math.radians(15.6), 0, math.pi), 'XYZ').to_matrix().transposed()
CAMC_P = np.load(HERE + '/vue_combats_profondeur.npz')['P'] if os.path.exists(HERE + '/vue_combats_profondeur.npz') else None      # (profondeur_combat.py)
def vu_combat(x, y, z, marge=0.1):
    """vrai si le point (x, y du plan, z en mètres) se verrait sur l'image des combats : dans son cadre (avec une marge) et pas caché derrière ce qui est déjà
    sur l'image (la carte de profondeur, à 1 m près, sur 5 x 5 pixels autour) ; dans la marge, hors du cadre : vu, par prudence"""
    p_ = CAMC_RT @ (Vector((wx(x), wy(y), z)) - CAMC_LOC)
    if p_.z > -0.5: return False
    k_ = 28.8 / 36.0; u_, v_ = k_ * p_.x / -p_.z, k_ * p_.y / -p_.z
    if abs(u_) > 0.5 + marge or abs(v_) > 0.28125 + marge: return False
    if CAMC_P is None or abs(u_) > 0.5 or abs(v_) > 0.28125: return True
    NH_, NW_ = CAMC_P.shape; i_ = int((u_ + 0.5) * NW_); j_ = int((0.28125 - v_) / 0.5625 * NH_)
    win_ = CAMC_P[max(0, j_ - 2):j_ + 3, max(0, i_ - 2):i_ + 3]
    return bool((win_ >= p_.length - 1.0).any())
zt2 = zcour + 2.55       # le dessus du socle du temple = zt2 + 0.6 = le parvis + 3 m (17 marches : Romain, 10 décembre, « il est plus en hauteur »)
zh = LV['hangar']; zt = LV['thermes']; zs = LV['serre']
zp = max(hz(338, 262), hz(378, 262), 1.2) + 0.1          # la place du pont
PONT_ROND = (358.0, 262.0, 21.0)       # Romain, 11 décembre, 9 h 07 : la place du pont, ronde (pas plus grande que l'ancien losange vers l'ouest : sinon le
#                                        chemin de l'ouest raccourcit et son escalier devient trop raide)
PLAT = [('r', (277, 29, 393, 80), zb + 0.3), ('r', (332, 396, 400, 468), zm + 0.15), ('r', (285, 507, 405, 630), zcour + 0.15), ('r', (285, 633, 334, 651), zcour + 0.15), ('r', (356, 633, 405, 651), zcour + 0.15), ('r', (319, 651, 371, 726), zt2 + 0.6),
        ('r', (285, 651, 319, 703), zcour + 1.55), ('r', (371, 651, 405, 703), zcour + 1.55), ('r', (250, 518, 261, 648), zcour + 2.95), ('r', (261, 518, 285, 545), zcour + 2.95), ('r', (261, 571, 285, 648), zcour + 2.95),
        ('r', (429, 540, 462, 705), zcour + 2.95), ('r', (405, 540, 429, 545), zcour + 2.95), ('r', (405, 571, 429, 705), zcour + 2.95),      # les deux encoches des escaliers de côté restent libres
        ('d', (530, 360, 42), ze + 0.12), ('d', (509, 184, OBS_R), zo + 0.3), ('r', (108, 198, 172, 220), za + 1.0), ('d', PONT_ROND, zp),
        ('r', PSERRE, LV['pserre'] + 0.15)]
def plat_top(x, y):
    top = None
    for kind, p, t in PLAT:
        if kind == 'r' and p[0] <= x <= p[2] and p[1] <= y <= p[3]: top = t if top is None else max(top, t)
        if kind == 'd' and math.hypot(x - p[0], y - p[1]) <= p[2]: top = t if top is None else max(top, t)
        if kind == 'l' and abs(x - p[0]) + abs(y - p[1]) <= p[2]: top = t if top is None else max(top, t)
    return top
def stand(x, y):
    t = plat_top(x, y); z = hz(x, y)
    return z if t is None else max(z, t)

# ---------- LE GRAND ESCALIER DU TEMPLE : le premier trajet refait avec les neuf règles de Romain (10 décembre au soir) ----------
# Romain, 21 h 32 : « les 2 » = le go pour refaire UN trajet avec les règles, puis le juger dans Blender. Le trajet : la montée du Grand marché
# (2,2 m) au parvis du temple (21,3 m). Les règles (LISEZ-MOI.md) : (1) un escalier ne dépasse jamais 35° (ici 28°, marches de 16 cm sur 30 cm) ;
# (2) trop haut pour une ligne droite → des lacets avec paliers ; (3) un palier au plus tous les 3 m de montée (ici tous les 2,72 m : 17 marches)
# et à chaque tournant ; (4) entre deux arrêts, on monte OU on descend ; (5) des volées droites, dans l'axe de là où elles mènent ;
# (6) un arrêt toujours sur un palier plat qu'on reconnaît ; (7) mesure_chemins.py vérifie ; (8, 9) chaque bâtiment a une entrée qu'on peut atteindre.
# Le dessin : trois rampes l'une au-dessus de l'autre contre le mur nord du parvis (il n'y a que 7,8 m entre le marché et le mur) :
#   rampe 1 (y 471-483) : du pied (l'esplanade au sud du marché) vers l'ouest, 2 volées → le palier du canal (7,65 m) ;
#   rampe 2 (y 483-495) : vers l'est, 3 volées → le palier du cratère (15,82 m) ;
#   rampe 3 (y 495-507) : vers l'ouest, 2 volées → le haut du grand escalier, sur le parvis, dans l'axe du temple (x 345).
# Et la fin de la voie sacrée, qui coupait toute la pente en biais : elle finit maintenant par une volée droite qui descend dans le marché par l'est.
# Le plan 2D (plan/plan.html) n'est PAS changé : ces lignes l'emportent sur lui dans ce coin (arrêts, chemins, fin de la voie sacrée).
GRAND_ESCALIER = True
if GRAND_ESCALIER:
    GE_H0 = LV['marche'] + 0.15; GE_HP = LV['cour'] + 0.15            # le sol du marché, le sol du parvis
    GE_N = 17                                                          # marches par volée (17 x 16 cm = 2,72 m : un palier avant 3 m)
    GE_R = (GE_HP - GE_H0) / (7 * GE_N)                                # la hauteur d'une marche (16,0 cm) ; 7 volées
    GE_T = 1.5                                                         # le giron (30 cm, en unités du plan)
    GE_F = GE_N * GE_R; GL = [GE_H0 + k * GE_F for k in range(8)]      # les niveaux des paliers ; GL[7] = le parvis
    R1, R2, R3 = (471, 483), (483, 495), (495, 507)
    # ('palier', x0, y0, x1, y1, z, nom) ; ('volee', x0, y0, x1, y1, z_bas, z_haut, sens = le côté vers lequel elle monte) ; ('jardin', …, z)
    GE = [('palier', 332, 468, 409, 471, GL[0], 'Esplanade du marche (sous la colonnade)'),
          ('palier', 362, R1[0], 409, R1[1], GL[0], 'Esplanade du marche (pied du grand escalier)'),
          ('volee', 338, R1[0], 362, R1[1], GL[0], GL[1], 'o'), ('palier', 328, R1[0], 338, R1[1], GL[1], 'Palier 1'),
          ('volee', 304, R1[0], 328, R1[1], GL[1], GL[2], 'o'),
          ('palier', 292, R1[0], 304, R2[1], GL[2], 'Palier du canal'),
          ('volee', 304, R2[0], 328, R2[1], GL[2], GL[3], 'e'), ('palier', 328, R2[0], 344.5, R2[1], GL[3], 'Palier 3'),
          ('volee', 344.5, R2[0], 368.5, R2[1], GL[3], GL[4], 'e'), ('palier', 368.5, R2[0], 385, R2[1], GL[4], 'Palier 4'),
          ('volee', 385, R2[0], 409, R2[1], GL[4], GL[5], 'e'),
          ('palier', 409, R2[0], 427, R3[1], GL[5], 'Palier du cratere'),
          ('volee', 385, R3[0], 409, R3[1], GL[5], GL[6], 'o'), ('palier', 375, R3[0], 385, R3[1], GL[6], 'Palier 6'),
          ('volee', 351, R3[0], 375, R3[1], GL[6], GL[7], 'o'),
          ('palier', 339, R3[0], 351, R3[1], GL[7], 'Haut du grand escalier'),
          ('jardin', 285, R3[0], 339, R3[1], GE_HP - 0.9),
          # la fin de la voie sacrée : un seuil dans la colonnade est du marché, une volée droite, le palier du bas de la voie sacrée
          ('palier', 400, 433, 403, 447, GL[0], 'Seuil est du marche'),
          ('volee', 403, 433, 427, 447, GL[0], GL[1], 'e'),
          ('palier', 427, 433, 441, 447, GL[1], 'Bas de la voie sacree')]
    # L'ESCALIER DE L'EST (10 décembre, 22 h 30, « refaire absolument tous les escaliers de la ville avec cette règle ») : de la terrasse est du
    # temple (24,07 m) au quartier du temple (11,4 m), 12,7 m à descendre contre le mur est de la terrasse : deux rampes en lacets, 5 volées de
    # 17 marches de 14,9 cm (26°). Il remplace s4-s6 et s5-s6, qui tombaient du mur.
    EL = [LV['cour'] + 2.95 - k * (LV['cour'] + 2.95 - 11.4) / 5 for k in range(6)]
    GE += [('palier', 462, 586, 475, 598, EL[0], "Haut de l escalier de l est"),
           ('volee', 463, 598, 475, 622, EL[1], EL[0], 'n'), ('palier', 463, 622, 475, 632, EL[1], 'Palier est 1'),
           ('volee', 463, 632, 475, 656, EL[2], EL[1], 'n'), ('palier', 463, 656, 475, 666, EL[2], 'Palier est 2'),
           ('volee', 463, 666, 475, 690, EL[3], EL[2], 'n'),
           ('palier', 463, 690, 487, 702, EL[3], "Tournant de l escalier de l est"),
           ('volee', 475, 666, 487, 690, EL[4], EL[3], 's'), ('palier', 475, 656, 487, 666, EL[4], 'Palier est 4'),
           ('volee', 475, 632, 487, 656, EL[5], EL[4], 's'),
           ('palier', 475, 612, 487, 632, EL[5], "Pied de l escalier de l est")]
    GE_ZONE = [(285, 466, 430, 507), (398, 430, 443, 449), (461, 584, 490, 704)]            # là où rien d'autre ne se pose (maisons, arbres, massifs, gravats)
    if RECUL_PALAIS:      # (le grand escalier en lacets contre la falaise est enlevé : la falaise devient la montagne, sa montée est faite après le recul)
        GE = [e for e in GE if not (e[1] >= 284 and e[3] <= 428 and e[2] >= 466 and e[4] <= 508)]
    if MAISON_RONDE:                                                   # le sol de la terrasse de la maison ronde (« L'ÉTAGE DE LA MAISON RONDE », plus bas)
        # Romain, 11 décembre, 17 h 50, à la voix : « le bâtiment qui est au-dessus du marché, et qui est un peu devant la tour ronde… au pied de ce bâtiment-là, je
        # voulais que tu mettes des alcôves… il y a une sorte de descente escarpée, je voudrais que tu l'enlèves et que tu mettes des alcôves… qu'elles aillent jusqu'au
        # deuxième étage des alcôves du mur, avec le grand escalier. La tour ronde, tu peux la garder, mais comme il y aura des alcôves en bas, il faut que tu crées un
        # étage, et la tour ronde tu peux la poser sur cet étage. » Donc : plus de gradins ni de pente ; une terrasse au niveau du haut du 2e rang d'alcôves du grand
        # escalier (GL[2] = 7,65 m), des alcôves sur ses faces qui donnent sur le marché, et la maison ronde posée dessus.
        MR_Z = GL[2] + 0.35; MR_HC = (MR_C[0] + 1.0, MR_C[1] + 3.0); MR_XO = 442.4
        # Romain, vers 18 h, à la voix (avec la question de la pente) : « les arcades doivent partir du bâtiment au-dessus des 3 arbres… il y a déjà les 3 fenêtres
        # dessinées, mais elles sont cachées par le terrain… tu les prolonges un petit peu plus sur la gauche… et tu la fais prolonger pour qu'elle rejoigne les
        # arcades du deuxième étage du grand mur… il faut faire un petit arc de cercle… à peu près au même niveau… au-dessus, une surface plane, et tu poses le
        # grand bâtiment rond… tu le décales un petit peu… fais gaffe aux bugs de terrain… que les abords soient propres… la règle des jardins autour du bâtiment »
        MR_ARC = (424.0, 483.0, 15.0)                                   # le coin arrondi : le milieu et le rayon (il part du bout du grand mur, en (409, 483))
        def mr_terrasse(X, Y):
            X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
            return (((X >= MR_XO) & (X <= 476.0) & (Y >= 432.0) & (Y <= 482.0)) | ((X >= 430.0) & (X <= MR_XO) & (Y >= 468.0) & (Y <= 500.0))
                    | ((X >= 409.0) & (X <= 430.0) & (Y >= 468.0) & (Y <= 483.0) & ~((X < MR_ARC[0]) & (Y < MR_ARC[1]) & (np.hypot(X - MR_ARC[0], Y - MR_ARC[1]) > MR_ARC[2])))
                    # (et le talus raide entre le balcon sud et le palier du cratère ; son coin arrondi : le quart de cercle qui rejoint le grand mur)
                    | (np.hypot(X - MR_HC[0], Y - MR_HC[1]) <= 26.0))
        Z = np.where(mr_terrasse(GX, GY), MR_Z - 0.05, Z)
    if BALCONS_MARCHE:                                                 # sous les balcons du marché : la galerie au niveau du marché, le reste juste sous le balcon
        for (bx0_, by0_, bx1_, by1_) in ((400.0, 397.0, 427.0, 432.0), (400.0, 448.0, 441.0, 467.0)):
            m_ = (GX >= bx0_) & (GX <= bx1_) & (GY >= by0_) & (GY <= by1_); Z = np.where(m_, np.where(GX < 410.0, GL[0] - 0.05, GL[1] - 0.35), Z)
    def in_ge_zone(x, y, m=0.0): return any(x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m for (x0, y0, x1, y1) in GE_ZONE)
    def ge_find(x, y):
        for e in GE:
            if e[1] <= x < e[3] and e[2] <= y < e[4]: return e
        return None
    def ge_dist_haut(e, x, y):
        """dans une volée : la distance (unités du plan) depuis son bord du haut"""
        x0, y0, x1, y1, s = e[1], e[2], e[3], e[4], e[7]
        return {'o': x - x0, 'e': x1 - x, 'n': y - y0, 's': y1 - y}[s]
    def ge_sol(x, y):
        """le dessus de ce qu'on marche (la marche, le palier, le jardin) ; None hors du grand escalier"""
        e = ge_find(x, y)
        if e is None: return None
        if e[0] != 'volee': return e[5]
        d = min(max(ge_dist_haut(e, x, y), 0), (GE_N - 1) * GE_T - 1e-6)      # 16 girons ; la marche i (1 à 16) est à i hauteurs sous le palier du haut
        return e[6] - (e[6] - e[5]) / GE_N * (int(d // GE_T) + 1)
    def ge_appui(x, y):
        """le terrain sous le grand escalier (caché dessous) : une rampe sous les volées, juste sous les paliers"""
        e = ge_find(x, y)
        if e is None: return None
        if e[0] == 'jardin': return e[5]
        if e[0] == 'palier': return e[5] - 0.3
        d = min(max(ge_dist_haut(e, x, y), 0), (GE_N - 1) * GE_T)
        return e[6] - (e[6] - e[5]) * d / ((GE_N - 1) * GE_T) - 0.35
    for e in GE:
        if e[0] == 'palier': PLAT.append(('r', (e[1], e[2], e[3] - 1e-6, e[4] - 1e-6), e[5]))
    # les arrêts du trajet : chacun sur un palier
    for key, (x, y) in (('m4', (368, 477)), ('gW', (298, 483)), ('k', (418, 495)), ('gA', (345, 501)), ('v2', (434, 440)),
                        ('sE', (469, 592)), ('sT', (475, 696)), ('s6', (481, 622))):
        SP[key] = [x, y]; SPX[key] = (float(x), float(y))
    if RECUL_PALAIS:      # le pied, au bout du marché ; le haut, au bord du parvis ; les deux paliers du milieu n'existent qu'après le recul (dans la montagne)
        for key, (x, y) in (('m4', (370, 461)), ('gA', (345, 515))): SP[key] = [x, y]; SPX[key] = (float(x), float(y))
        for key in ('gW', 'k'): SP.pop(key, None); SPX.pop(key, None)
    STOPS = np.array(list(SPX.values()), dtype=float)
    # les chemins : ceux qui escaladaient la pente n'importe comment sont enlevés, le grand escalier les remplace
    GE_ENLEVES = {('m4', 'k'), ('k', 'y1'), ('m4', 's3'), ('v2', 'k'), ('s4', 'k'), ('s4', 's6'), ('s5', 's6')}
    D['edges'] = [e for e in D['edges'] if tuple(e) not in GE_ENLEVES and tuple(e[::-1]) not in GE_ENLEVES]
    # la ligne qu'on suit en marchant d'un arrêt à l'autre (le long des rampes)
    GE_CHEMINS = {('mk', 'v2'): [(374, 434), (434, 440)],
                  ('sE', 'sT'): [(469, 592), (469, 690), (475, 696)],
                  ('sT', 's6'): [(475, 696), (481, 690), (481, 622)],
                  ('m4', 'gW'): [(368, 477), (304, 477), (298, 483)],
                  ('gW', 'k'): [(298, 483), (304, 489), (409, 489), (418, 495)],
                  ('k', 'gA'): [(418, 495), (409, 501), (345, 501)]}
    if RECUL_PALAIS:
        for key in (('m4', 'gW'), ('gW', 'k'), ('k', 'gA')): GE_CHEMINS.pop(key)
    D['edges'] = [e for e in D['edges'] if tuple(e) not in GE_CHEMINS and tuple(e[::-1]) not in GE_CHEMINS] + [list(k) for k in GE_CHEMINS] + [['gA', 'y1']]
    # la voie sacrée n'est plus un chemin à part : ce sont les chemins b1-b2-b4-v-v2 (plus larges), refaits avec les règles comme les autres
else:
    GE = []; GE_CHEMINS = {}
    def in_ge_zone(x, y, m=0.0): return False
    def ge_sol(x, y): return None

# ---------- TOUS LES CHEMINS DE LA VILLE REFAITS AVEC LES RÈGLES (Romain, 10 décembre, 22 h 19 : « refaire absolument tous les escaliers de la
# ville avec cette règle-là. Et tu modifies, tu bouges les trucs au fur et à mesure que tu as besoin ») ----------
# Avant : chaque chemin suivait le terrain en ligne droite, quelle que soit la pente. Maintenant chaque chemin est DESSINÉ, et le terrain le suit :
#   - sous 8° : une allée en pente douce, sans marches ; au-dessus : des volées droites de 17 marches au plus (16 cm sur 30 cm, 28°), séparées par des paliers ;
#   - entre deux arrêts, on monte OU on descend ; un palier plat à chaque arrêt et à chaque tournant ; un pont plat au-dessus du canal ;
#   - quand deux arrêts libres (pas sur une place) sont trop hauts l'un par rapport à l'autre pour la longueur du chemin, leurs hauteurs se rapprochent
#     (le sol est taillé ou remblayé autour) ; quand ça ne suffit pas : un détour (REG_LIGNES), des lacets (le grand escalier, l'escalier de l'est) ou le chemin est enlevé.
REG_ENLEVES = {('b1', 'n1'),      # du belvédère (16,6 m) au quartier nord-ouest (3 m) en 19 m : une falaise ; le belvédère se rejoint par la voie sacrée
               ('s2', 's3'),      # il passait à travers le coin de la terrasse ouest du temple
               ('p1', 'a2'),      # il passait par-dessus le mur du fond de l'amphithéâtre ; pas la place de passer entre ce mur et les thermes
               ('g2', 't'),       # il traversait la serre ; on passe par le grand laboratoire (g2–lb–t)
               ('e', 'v2'),       # de la place de l'Étoile (13 m) au bas de la voie sacrée (4,9 m) : trop court ; on passe par v
               # Romain, 11 décembre, 1 h 52 – 1 h 56 : « un pont qui passe devant la serre […] il passe au-dessus de l'eau de façon bizarre et il sert à rien.
               # Peut-être enlève-le tout simplement » (c–s3, et l'arrêt s3 au bout) ; « le pont, il partirait du milieu du marché et il irait tout droit
               # jusqu'à la serre » ; « les 4 côtés du marché, il y a un escalier qui part » : c–t passe maintenant par l'arrêt sr (au bout du pont, devant la
               # serre) ; c–v est enlevé (voir plus bas) et l'arrêt mN, sur son ancienne ligne, au-dessus du marché, est le haut de l'escalier nord du marché
               ('c', 's3'), ('c', 't'), ('v', 'c'),
               # Romain, 1 h 50 : « au niveau de la cascade à côté du belvédère, je t'avais dit de me faire un petit chemin qui passe à l'intérieur de la roche » :
               # w1–ne1 passe par l'arrêt pR, à l'entrée du passage
               ('w1', 'ne1'),
               # Romain, 2 h 01 : « l'escalier qui mène à la scène, c'est un peu bizarre… enlever cet escalier-là » ; « mieux que l'escalier vienne sur le côté de la
               # scène… la jonction entre la scène et le bâtiment là, tu mets un escalier, qui rejoint l'autre escalier qui monte depuis en bas » ; 2 h 54 : « sur le côté
               # droit, vers la maison voisine ». a2–a (du milieu de la scène, par derrière) est enlevé ; n4–a2 passe par un arrêt aS, entre la scène et la maison
               # voisine, d'où un escalier descend vers a (la sortie de la Lyre). Le derrière de la scène est libre pour la fontaine.
               ('a2', 'a'), ('n4', 'a2'),
               # Romain, 3 h 20 : « derrière le moulin, tu m'enlèves les escaliers un peu en triangle qui servent à rien, qui passent sur la petite rivière qui vient de la
               # fontaine ; tu laisses que les petits chemins annexes qui se baladent dans les jardins » : m2–a et ab–m2 enlevés (a–ab reste, il ne passe pas la rivière)
               ('m2', 'a'), ('ab', 'm2')}
REG_AJOUTES = [['s1', 's2'],      # de la terrasse ouest, on descend maintenant la pente douce à pied
               ['s2', 'g4'],      # le pied de la cascade se rejoint par un pont sur le canal, depuis la rive sud-ouest
               ['s4', 'sE'], ['s5', 'sE'],      # sur la terrasse est : vers le haut de l'escalier de l'est
               ['c', 'sr'], ['sr', 't'], ['mk', 'sr'],          # le pont droit du marché à la serre
               ['mN', 'v'], ['mk', 'mN'],                        # l'escalier nord du marché, jusqu'à la voie sacrée
               # (c–mN, l'ancien c–v, n'est pas remis : Romain, 1 h 56 : « à côté du moulin, il y a un escalier qui sert un peu à rien, derrière le moulin.
               # Il passe au-dessus de l'eau de façon bizarre […] enlève-le tout simplement » — c'était lui, en biais sur le canal ; on passe le canal par le
               # pont du marché)
               ['w1', 'pR'], ['pR', 'ne1'], ['pR', 'b1'],       # le passage dans la roche, de la cascade au belvédère
               ['n4', 'aS'], ['aS', 'a2'], ['aS', 'a']]         # l'escalier du côté droit de la scène
for key, (x, y) in (('s1', (255.5, 558)),       # en haut de l'escalier de la terrasse ouest, dans son axe (il était au milieu de la terrasse : le chemin traversait le mur)
                    ('e', (498, 372)),          # SUR la place de l'Étoile (il était au pied, 6 m plus bas : deux chemins passaient par-dessus la place)
                    ('a', (206, 250)),          # à 3 m du ruisseau (il était dans son lit)
                    ('a2', (139, 213)),         # au milieu de la scène de l'amphithéâtre (il était au bord, sous le linteau)
                    ('p3', (118, 598)), ('p4', (571, 599)),      # Romain, 11 décembre, 0 h 45 : deux grands piliers de la voûte étaient sur un chemin (le pilier
                    # est, entre l'observatoire et la place de l'Étoile, et celui à droite du temple) : les arrêts « au pied du pilier » s'en écartent un peu, et deux chemins font le tour du socle (REG_LIGNES)
                    ('sr', (242.8, 452)),       # au bout du pont du marché, sur la route de la serre (sur la ligne c–t), dans l'axe de la porte est de la serre
                    ('mN', (384, 353.87)),      # sur la ligne c–v, au-dessus du marché, à 2,9 m du ruisseau
                    ('pR', (467, 104.8)),       # sur la ligne w1–ne1, à l'entrée du passage dans la roche
                    ('aS', (206, 208))):        # à côté de la scène, à droite, entre elle et la maison voisine (l'ancien coude du chemin n4–a2)
    SP[key] = [x, y]; SPX[key] = (float(x), float(y))
for key in ('s3',):                             # l'arrêt au bout du pont qui ne menait à rien (Romain, 1 h 56)
    SP.pop(key, None); SPX.pop(key, None)
STOPS = np.array(list(SPX.values()), dtype=float)
D['edges'] = [e for e in D['edges'] if tuple(e) not in REG_ENLEVES and tuple(e[::-1]) not in REG_ENLEVES and e[0] in SPX and e[1] in SPX] + REG_AJOUTES
REG_LIGNES = {('e2', 'e'): [(592, 290), (545, 322), (498, 372)],                       # il frôlait le bassin de l'Étoile, agrandi : il entre sur la place un peu plus au nord
              ('o2', 'e2'): [(592, 215), (574, 262), (592, 290)],                       # il fait le tour du socle du pilier est (il était coupé par lui)
              ('p3', 'g4'): [(118, 598), (126, 626), (118, 655)],                       # il fait le tour du socle du pilier sud-ouest
              ('o', 'o2'): [(458, 240), (480, 256), (560, 250), (592, 215)],          # par le sud du bastion de l'observatoire (il passait par-dessus : 13 m de bosse)
              # (a2–a : enlevé)                       # il suivait le lit du ruisseau : il le longe puis le traverse
              # (n4–a2 : coupé en n4–aS et aS–a2)                      # il arrive sur la scène par le côté, sans mordre sur les gradins
              ('s4', 'sE'): [(440, 566), (442, 590), (469, 592)],
              ('s5', 'sE'): [(448, 676), (454, 662), (454, 598), (462, 592), (469, 592)],
              ('mk', 'sr'): [(374, 434), (372, 452), (242.8, 452)],       # du milieu du marché, tout droit vers l'ouest : il passe le canal et arrive devant la serre
              ('mk', 'mN'): [(374, 434), (384, 353.87)],                  # vers le nord, tout droit, entre la halle et le four à pain
              # le passage dans la roche : il entre dans la paroi à l'est de la cascade, passe derrière elle (à 4 m derrière le haut de la chute) et
              # débouche au coin nord-est du belvédère ; une fente à ciel ouvert de 1,2 m de large, taillée à pic (carve(roche=True))
              ('pR', 'b1'): [(467, 104.8), (467, 2), (404, 2), (390, 30), (335, 62)]}
ROCHE = {frozenset(('pR', 'b1'))}
REG_LARGES = {frozenset(k): 14.0 for k in (('b1', 'b2'), ('b2', 'b4'), ('b4', 'v'), ('v', 'v2'))}      # la voie sacrée : 2,8 m de large
REG_LARGES[frozenset(('mk', 'sr'))] = 12.0; REG_LARGES[frozenset(('pR', 'b1'))] = 6.0                       # le pont du marché : 2,4 m ; le passage dans la roche : 1,2 m
REG_R, REG_T, REG_N, REG_PAL, REG_STOP, REG_PONT = 0.16, 1.5, 17, 7.5, 6.0, 1.35
REG_RMAX, REG_VOL = 0.18, 2.9      # quand la place manque : des marches jusqu'à 18 cm (31°), jamais plus de 2,9 m de montée par volée      # marche 16 cm, giron 30 cm, 17 marches par volée, palier 1,5 m au moins, palier d'arrêt 1,2 m de rayon
ESC_A_PART = [(332, 628, 358, 692), (259, 543, 287, 573), (403, 542, 431, 574)]      # l'escalier du temple, celui de la terrasse ouest, celui de la terrasse est : construits à part (image des combats)

def resample(P, step=1.5):
    pts = []
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        L = math.hypot(c - a, d - b); n = max(1, int(round(L / step)))
        for k in range(n): pts.append((a + (c - a) * k / n, b + (d - b) * k / n))
    pts.append((P[-1][0], P[-1][1])); return np.array(pts, dtype=float)

def carve(path, coeur=False, roche=False):
    """le sol suit le chemin ; à côté, un talus d'autant plus large que le chemin est loin du sol d'origine (jamais un mur) ; coeur : seulement sous le chemin ;
    roche : dans la montagne, seulement sous le chemin (une fente à pic), dehors comme d'habitude"""
    global Z
    pts, h, half = path['pts'], path['h'], path['w'] / 2
    i0 = max(0, int((pts[:, 0].min() - 36 - X0) / ST)); i1 = min(NX - 1, int((pts[:, 0].max() + 36 - X0) / ST) + 1)
    j0 = max(0, int((pts[:, 1].min() - 36 - Y0) / ST)); j1 = min(NY - 1, int((pts[:, 1].max() + 36 - Y0) / ST) + 1)
    gx = GX[j0:j1 + 1, i0:i1 + 1]; gy = GY[j0:j1 + 1, i0:i1 + 1]
    dmin = np.full(gx.shape, 1e9); hh = np.zeros(gx.shape)
    for k in range(len(pts)):
        d = np.hypot(gx - pts[k, 0], gy - pts[k, 1]); m = d < dmin; dmin[m] = d[m]; hh[m] = h[k]
    cur = Z[j0:j1 + 1, i0:i1 + 1]
    if coeur: w = (dmin <= half + 0.5).astype(float)
    else: w = np.clip(1 - (dmin - (half + 0.5)) / np.clip(5.0 + 5.0 * np.abs(cur - (hh - 0.25)), 5.0, 30.0), 0, 1)
    w = w * (dc[j0:j1 + 1, i0:i1 + 1] > 13.5)
    if not coeur: w = w * (STREAM_D[j0:j1 + 1, i0:i1 + 1] > 3.5)        # sous le chemin, le lit du ruisseau suit le chemin (sinon il reste une crête en travers)
    if roche: w = np.where(MONT_D[j0:j1 + 1, i0:i1 + 1] > 0, (dmin <= half + 0.5).astype(float), w)
    Z[j0:j1 + 1, i0:i1 + 1] = cur * (1 - w) + (hh - 0.25) * w

def ge_poser_terrain():
    """le terrain sous les escaliers en lacets : une rampe sous les volées, juste sous les paliers, le jardin du haut.
    Posé AVANT les chemins (pour que leurs hauteurs partent des paliers, même là où le palier est creusé dans la colline) et APRÈS (ils taillent le sol)."""
    for e in GE:
        for j in range(max(0, int((e[2] - Y0) / ST)), min(NY, int((e[4] - Y0) / ST) + 2)):
            for i in range(max(0, int((e[1] - X0) / ST)), min(NX, int((e[3] - X0) / ST) + 2)):
                a = ge_appui(X0 + i * ST, Y0 + j * ST)
                if a is not None: Z[j, i] = a
if GRAND_ESCALIER: ge_poser_terrain()

def reg_capacite(Du):
    """la plus grande montée qu'on peut dessiner dans un bout libre de Du unités, avec les règles"""
    best = 0.0
    for v in range(1, 14):
        n = int((Du - (v - 1) * REG_PAL - 2.0) / REG_T) + v
        if n >= v: best = max(best, min(REG_VOL * v, REG_RMAX * n))
    return best
def reg_lieu(x, y):
    if any(x0 <= x <= x1 and y0 <= y <= y1 for (x0, y0, x1, y1) in ESC_A_PART): return 'ext', None
    t = plat_top(x, y)
    if t is not None: return 'place', t
    if dist1(CANAL_LONG, x, y) < 15.5: return 'pont', None
    return 'libre', None
def reg_troncons(P, a0=6.0, a1=6.0, faux=(), inv=False):
    """le chemin découpé en morceaux : place (niveau fixe), ext (escalier construit à part), pont, arret0 / arret1 (palier d'arrêt), tournant, libre ;
    inv : P est dans le plan d'après (on regarde ce qu'il y a dans le plan d'avant ; le niveau d'une place, baissé d'autant) ; faux : des points qui ne sont
    pas des tournants"""
    S = [0.0]
    for (a, b), (c, d) in zip(P[:-1], P[1:]): S.append(S[-1] + math.hypot(c - a, d - b))
    L = S[-1]; n = max(2, int(L / 0.5)); lab = []
    for k in range(n + 1):
        s_ = L * k / n; i = max(j for j in range(len(S) - 1) if S[j] <= s_ + 1e-9); t = (s_ - S[i]) / max(S[i + 1] - S[i], 1e-9)
        x, y = P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t
        if inv:
            yo_ = float(recul_inv(x, y)); q, lv = reg_lieu(x, yo_)
            if lv is not None: lv = lv - KZ * float(recul_dy(x, yo_))
        else: q, lv = reg_lieu(x, y)
        if q == 'libre':
            if s_ <= a0: q = 'arret0'
            elif s_ >= L - a1: q = 'arret1'
            else:
                for j in range(1, len(S) - 1):
                    if j not in faux and abs(s_ - S[j]) <= REG_STOP: q = 'tournant%d' % j
        lab.append((s_, q, lv))
    runs = []
    for s_, q, lv in lab:
        if runs and runs[-1][0] == q and (lv is None or abs(lv - runs[-1][3]) < 0.02): runs[-1][2] = s_
        else:
            if runs: runs[-1][2] = (runs[-1][2] + s_) / 2
            runs.append([q, (runs[-1][2] if runs else 0.0), s_, lv])
    runs[-1][2] = L
    return S, runs
def reg_dessin(Du, za, zb, nom):
    """un bout libre de Du unités, de za à zb : un plat, une allée en pente douce, ou des volées et des paliers"""
    H = zb - za; Dm = Du * SX
    if abs(H) < 0.03 or Du < 0.5: return [('plat', 0.0, Du, za, za)]
    if abs(H) / Dm <= 0.14: return [('rampe', 0.0, Du, za, zb)]
    # le nombre de marches : 16 cm si ça tient, sinon moins de marches, plus hautes (18 cm au plus) ; le nombre de volées : le plus petit qui garde chaque volée sous 2,9 m
    n0 = max(1, int(round(abs(H) / REG_R))); nmin = max(1, math.ceil(abs(H) / REG_RMAX - 1e-6)); choix = None
    for n in range(n0, nmin - 1, -1):
        v = max(1, math.ceil(abs(H) / REG_VOL - 1e-6), math.ceil(n / REG_N))
        if (n - v) * REG_T + (v - 1) * REG_PAL + 1.0 <= Du: choix = (n, v); break
    T = REG_T
    if choix is None:                                       # ça ne tient pas : on serre les girons (et on le dit)
        n = nmin; v = max(1, math.ceil(abs(H) / REG_VOL - 1e-6)); T = max(0.6, (Du - (v - 1) * REG_PAL - 1.0) / max(1, n - v))
        REG_SERRES.append((nom, round(math.degrees(math.atan(abs(H) / n / (T * SX))))))
    else: n, v = choix
    ns = [n // v + (1 if k < n % v else 0) for k in range(v)]; run = sum((q - 1) * T for q in ns); plat = Du - run
    g = plat / (v + 1)
    if g >= REG_PAL: bouts, pal = g, g
    else: pal = REG_PAL; bouts = max(0.0, (plat - (v - 1) * pal) / 2)
    r = H / n; out = []; s_ = 0.0; z = za
    out.append(('plat', 0.0, bouts, z, z)); s_ = bouts
    for k, q in enumerate(ns):
        out.append(('volee', s_, s_ + (q - 1) * T, z, z + q * r, q)); s_ += (q - 1) * T; z += q * r
        if k < v - 1: out.append(('plat', s_, s_ + pal, z, z)); s_ += pal
    out.append(('plat', s_, Du, z, z))
    return out
REG_SERRES = []
def reg_profil(nom, P, zA, zB, W, a0, a1):
    """le chemin de P (plan d'avant), de la hauteur zA à zB (plan d'avant) ; avec le recul : dessiné dans le plan d'après, puis ramené (voir recul_coudes)"""
    if not RECUL_PALAIS: return reg_profil_(nom, P, zA, zB, W, a0, a1)
    Pk, faux = recul_coudes(P); Pn = [recul_pt(*q) for q in Pk]
    p = reg_profil_(nom, Pn, zA - KZ * float(recul_dy(*Pk[0])), zB - KZ * float(recul_dy(*Pk[-1])), W, a0, a1, faux=faux, inv=True)
    posn = p['pos']
    def pos(s_):
        x, yn, ang, i = posn(s_); yo = float(recul_inv(x, yn)); x2, y2 = x + math.cos(ang) * 0.5, yn + math.sin(ang) * 0.5
        return x, yo, math.atan2(float(recul_inv(x2, y2)) - yo, x2 - x), i
    pts = p['pts'].copy(); pts[:, 1] = recul_inv(pts[:, 0], pts[:, 1])
    p.update(Pn=p['P'], P=[list(q) for q in Pk], posn=posn, pos=pos, pts=pts, hn=p['h'], h=p['h'] + KZ * recul_dy(pts[:, 0], pts[:, 1]), faux=faux)
    return p
def vers_avant_w(vs):
    """des sommets (coordonnées du monde) du plan d'après, ramenés dans le plan d'avant et relevés de ce que le recul leur fera descendre"""
    out = []
    for (X_, Y_, Z_) in vs:
        x = X_ / SX + CX; yo = float(recul_inv(x, CY - Y_ / SX)); out.append((X_, wy(yo), Z_ + KZ * float(recul_dy(x, yo))))
    return out
def reg_profil_(nom, P, zA, zB, W, a0, a1, faux=(), inv=False):
    S, runs = reg_troncons(P, a0, a1, faux, inv)
    if runs[0][0] in ('libre', 'ext'): runs.insert(0, ['arret0', 0.0, 0.0, None])
    if runs[-1][0] in ('libre', 'ext'): runs.append(['arret1', S[-1], S[-1], None])
    # les niveaux connus : places, paliers d'arrêt ; les autres (tournants, pont) sont répartis selon la longueur des bouts libres
    niv = [r[3] if r[0] == 'place' else (zA if r[0] == 'arret0' else (zB if r[0] == 'arret1' else None)) for r in runs]
    if niv[0] is None: niv[0] = zA
    if niv[-1] is None: niv[-1] = zB
    for tour in range(4):
        con = [i for i, v in enumerate(niv) if v is not None]; redo = False; nv = list(niv)
        for i0, i1 in zip(con[:-1], con[1:]):
            poids = [(runs[j][2] - runs[j][1]) if runs[j][0] in ('libre', 'ext') else 0.0 for j in range(i0 + 1, i1)]; tot = sum(poids) or 1.0; acc = 0.0
            for j in range(i0 + 1, i1):
                if runs[j][0] in ('libre', 'ext'): acc += poids[j - i0 - 1]; continue
                nv[j] = niv[i0] + (niv[i1] - niv[i0]) * acc / tot
                if runs[j][0] == 'pont' and nv[j] < REG_PONT: niv[j] = REG_PONT; redo = True
        if not redo: niv = nv; break
    pieces = []; z = niv[0]
    for i, (q, s0, s1, lv) in enumerate(runs):
        if q == 'place': pieces.append(('place', s0, s1, niv[i], niv[i])); z = niv[i]
        elif q == 'libre' or q == 'ext':
            zn = next(niv[j] for j in range(i + 1, len(runs)) if niv[j] is not None)
            # jusqu'au prochain niveau connu : s'il y a plusieurs bouts libres d'ici là, celui-ci prend sa part
            j1 = next(j for j in range(i + 1, len(runs)) if niv[j] is not None)
            if q == 'ext': pieces.append(('ext', s0, s1, z, zn)); z = zn
            else:
                for pc in reg_dessin(s1 - s0, z, zn, nom): pieces.append((pc[0], s0 + pc[1], s0 + pc[2]) + tuple(pc[3:]))
                z = zn
        else: pieces.append(('pont' if q == 'pont' else 'plat', s0, s1, niv[i], niv[i])); z = niv[i]
    def haut(s_):
        for pc in pieces:
            if pc[1] - 1e-6 <= s_ <= pc[2] + 1e-6:
                if pc[0] in ('rampe', 'ext', 'volee'): return pc[3] + (pc[4] - pc[3]) * (s_ - pc[1]) / max(pc[2] - pc[1], 1e-6)
                return pc[3]
        return pieces[-1][4]
    def pos(s_):
        i = max(j for j in range(len(S) - 1) if S[j] <= s_ + 1e-6); t = (s_ - S[i]) / max(S[i + 1] - S[i], 1e-9)
        return P[i][0] + (P[i + 1][0] - P[i][0]) * t, P[i][1] + (P[i + 1][1] - P[i][1]) * t, math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]), i
    L = S[-1]; n = max(2, int(round(L / 1.5))); ss = [L * k / n for k in range(n + 1)]
    return dict(name=nom, P=[list(q) for q in P], S=S, pieces=pieces, pos=pos, pts=np.array([pos(q)[:2] for q in ss]), h=np.array([haut(q) for q in ss]),
                onc=np.zeros(n + 1, bool), fixed=np.ones(n + 1, bool), w=W, custom=True, regle=True)

def reg_ligne(a, b):
    if (a, b) in REG_LIGNES: return [tuple(q) for q in REG_LIGNES[(a, b)]]
    if (b, a) in REG_LIGNES: return [tuple(q) for q in REG_LIGNES[(b, a)]][::-1]
    return [SPX[a], SPX[b]]
REG_EDGES = [(a, b) for a, b in D['edges'] if (a, b) not in GE_CHEMINS]
# un chemin qui passe sur un autre arrêt fait double emploi avec les deux chemins qui s'y arrêtent : il est enlevé
for a, b in list(REG_EDGES):
    for k in SPX:
        if k not in (a, b) and dist1(reg_ligne(a, b), *SPX[k]) < 9.0:
            liens = {frozenset(e) for e in D['edges']}
            if frozenset((a, k)) in liens and frozenset((k, b)) in liens:
                REG_EDGES.remove((a, b)); D['edges'] = [e for e in D['edges'] if tuple(e) != (a, b)]; print('chemin enleve (il passait sur l arret', k, ') :', a, b); break
            else: print('ATTENTION : le chemin', a, b, 'passe sur l arret', k)
# à un arrêt, deux chemins qui partent presque dans la même direction restent de plain-pied tant qu'ils se touchent : le palier d'arrêt s'allonge
def reg_dir(a, b):
    P = reg_ligne(a, b) if (a, b) not in GE_CHEMINS and (b, a) not in GE_CHEMINS else [tuple(q) for q in (GE_CHEMINS.get((a, b)) or GE_CHEMINS[(b, a)][::-1])]
    d = (P[1][0] - P[0][0], P[1][1] - P[0][1]); L = math.hypot(*d); return d[0] / L, d[1] / L, L
REG_ARR = {}
for a, b in REG_EDGES:
    for (u, v) in ((a, b), (b, a)):
        dx, dy, L = reg_dir(u, v); w1 = REG_LARGES.get(frozenset((u, v)), 9.0); lon = REG_STOP
        for e in D['edges']:
            if u in e and set(e) != {u, v}:
                o = e[1] if e[0] == u else e[0]; ex, ey, _ = reg_dir(u, o); cs = dx * ex + dy * ey
                if cs > 0.17:
                    sn = max(math.sqrt(max(0.0, 1 - cs * cs)), 0.14); lon = max(lon, min(((w1 + REG_LARGES.get(frozenset((u, o)), 9.0)) / 2 + 1.5) / sn, 40.0, L * 0.45))
        REG_ARR[(u, v)] = lon
# 1. les hauteurs des arrêts : sur une place, celle de la place ; ailleurs, celle du terrain, puis rapprochées jusqu'à ce que chaque chemin tienne dans les règles
ZS = {}; LIBRE = {}
for k, (x, y) in SPX.items():
    t = plat_top(x, y); LIBRE[k] = t is None; ZS[k] = hz(x, y) if t is None else t
REG_CAP = {}
for a, b in REG_EDGES:
    if RECUL_PALAIS:                                                   # (dans le plan d'après : sa vraie longueur)
        Pk_, faux_ = recul_coudes(reg_ligne(a, b)); S_, runs = reg_troncons([recul_pt(*q) for q in Pk_], REG_ARR[(a, b)], REG_ARR[(b, a)], faux_, True)
    else: S_, runs = reg_troncons(reg_ligne(a, b), REG_ARR[(a, b)], REG_ARR[(b, a)])
    interieur = any(r[0] == 'place' for r in runs[1:-1]) or any(r[0] == 'ext' for r in runs)
    REG_CAP[(a, b)] = (sum(reg_capacite(r[2] - r[1]) for r in runs if r[0] == 'libre'), any(r[0] == 'pont' for r in runs), interieur)
    if REG_CAP[(a, b)][1]:
        for k in (a, b):
            if LIBRE[k]: ZS[k] = max(ZS[k], REG_PONT + 0.05)
ZS0 = dict(ZS)
ZS_TENUS = {'w1'}         # au pied de la cascade : il garde la hauteur du bassin (c'est le passage dans la roche, pR, qui s'ajuste)
ZOFF = {k: KZ * float(recul_dy(*SPX[k])) for k in SPX}           # (avec le recul : ce que chaque arrêt descendra ; on compare les hauteurs d'après)
for tour in range(4000):
    pire = 0.0
    for (a, b), (cap, pont, interieur) in REG_CAP.items():
        if interieur: continue
        ex = abs((ZS[a] - ZOFF[a]) - (ZS[b] - ZOFF[b])) - cap * 0.97
        if ex <= 0: continue
        pire = max(pire, ex); sg = 1 if ZS[a] - ZOFF[a] > ZS[b] - ZOFF[b] else -1; la = LIBRE[a] and a not in ZS_TENUS; lb_ = LIBRE[b] and b not in ZS_TENUS
        if la and lb_: ZS[a] -= sg * ex / 2; ZS[b] += sg * ex / 2
        elif la: ZS[a] -= sg * ex
        elif lb_: ZS[b] += sg * ex
    if pire < 0.01: break
print('hauteurs des arrets ajustees (', tour, 'tours ) :', {k: (round(ZS0[k], 1), round(ZS[k], 1)) for k in ZS if abs(ZS[k] - ZS0[k]) > 0.3})
print('chemins qui ne tiennent pas entre deux places :', [(a, b, round(abs(ZS[a] - ZOFF[a] - ZS[b] + ZOFF[b]), 1), round(c[0], 1)) for (a, b), c in REG_CAP.items() if not c[2] and abs(ZS[a] - ZOFF[a] - ZS[b] + ZOFF[b]) > c[0] + 0.05])
# 2. un palier plat taillé à chaque arrêt libre (avec le recul : relevé de ce qu'il descendra, pour être plat après)
DGRID_ = recul_dy(GX, GY) * KZ if RECUL_PALAIS else 0.0
for k, (x, y) in SPX.items():
    if LIBRE[k]:
        d = np.hypot(GX - x, GY - y); cible = ZS[k] - 0.25 + (DGRID_ - ZOFF[k] if RECUL_PALAIS else 0.0)
        w = np.clip(1 - (d - (REG_STOP + 1.5)) / np.clip(5.0 + 5.0 * np.abs(Z - cible), 5.0, 30.0), 0, 1) * (dc > 13.5)
        Z = Z * (1 - w) + cible * w
# 3. chaque chemin est dessiné, puis le sol est taillé le long
PATHS = []
for a, b in REG_EDGES:
    p = reg_profil(f'Allee {a}-{b}', reg_ligne(a, b), ZS[a], ZS[b], REG_LARGES.get(frozenset((a, b)), 9.0), REG_ARR[(a, b)], REG_ARR[(b, a)])
    if frozenset((a, b)) in ROCHE: p['roche'] = True
    carve(p, roche=p.get('roche', False)); PATHS.append(p)
for p in PATHS: carve(p, coeur=True)
for kind, q, t in PLAT:                                   # le sol ne dépasse jamais d'une place
    if kind == 'r': m = (GX >= q[0]) & (GX <= q[2]) & (GY >= q[1]) & (GY <= q[3])
    elif kind == 'd': m = np.hypot(GX - q[0], GY - q[1]) <= q[2]
    else: m = np.abs(GX - q[0]) + np.abs(GY - q[1]) <= q[2]
    Z = np.where(m, np.minimum(Z, t - 0.1), Z)
Z = np.where(np.hypot(GX - PONT_ROND[0], GY - PONT_ROND[1]) <= PONT_ROND[2] + 0.5, np.minimum(Z, zp - 0.1), Z)
print('chemins trop serres (girons raccourcis) :', REG_SERRES)
for (s1, s2), P in GE_CHEMINS.items():
    pts = resample(P, 1.0); h = np.array([ge_sol(x, y) if ge_sol(x, y) is not None else stand(x, y) for x, y in pts])
    PATHS.append(dict(name=f'Grand escalier {s1}-{s2}', P=[list(p) for p in P], pts=pts, h=h, onc=np.zeros(len(pts), bool), fixed=np.ones(len(pts), bool), w=12.0, custom=True))
PTS = np.concatenate([p['pts'] for p in PATHS])      # tous les points des chemins : rien ne doit s'y poser
if GRAND_ESCALIER: ge_poser_terrain()

# ---------- LES ENTRÉES : une porte à chaque bâtiment, et un petit chemin (une venelle) de la porte jusqu'à un chemin de la ville ----------
# Romain, 10 décembre, 22 h 51 : « tu vas faire en sorte que chaque bâtiment ait une entrée avec un chemin pour y aller depuis un escalier » (ses règles 8 et 9).
# Pour chaque maison et chaque grand bâtiment : on essaie ses quatre côtés ; la venelle part de la porte (un petit palier), va tout droit jusqu'à un endroit PLAT
# d'un chemin (un palier, un arrêt, une allée en pente douce — jamais au milieu d'une volée de marches), sans traverser une autre maison, une place, le canal
# ni un autre chemin. Elle suit les mêmes règles que les autres chemins (reg_profil) : marches de 16 cm, paliers, 35° au plus. La porte est posée à la hauteur
# du sol devant la maison, un peu plus haut ou plus bas s'il le faut pour que la venelle tienne dans les règles. Une maison qu'on ne peut pas relier est retirée.
ENTREES = True
def ground_minmax(cx, cy, w, d, rot=0.0):
    c, s = math.cos(rot), math.sin(rot); hs = []
    for (u, v) in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5), (0, 0), (0, -.5), (0, .5), (-.5, 0), (.5, 0)):
        hs.append(hz(cx + u * w * c - v * d * s, cy + u * w * s + v * d * c))
    return min(hs), max(hs)
# ruelles libres : aucun bloc sur un arrêt ou sur une allée
def clear_lot(x, y, a, hw=14.0, hd=11.0, margin=6.0):
    c, s = math.cos(a), math.sin(a)
    for it in range(20):
        dx = PTS[:, 0] - x; dy = PTS[:, 1] - y
        u = dx * c + dy * s; v = -dx * s + dy * c
        inside = (np.abs(u) < hw + margin) & (np.abs(v) < hd + margin)
        if not inside.any():
            if dist1(CANAL_IN, x, y) < 25: return None
            return x, y
        k = int(np.argmin(np.where(inside, dx * dx + dy * dy, 1e9)))
        ex, ey = -dx[k], -dy[k]; L = math.hypot(ex, ey)
        if L < 0.5: ex, ey, L = -s, c, 1.0
        x += ex / L * 2.0; y += ey / L * 2.0
    return None
moved = dropped = n_rec = n_pente = 0; LOTS = []
TEMPLE_REC = [(285, 507, 120, 219), (250, 518, 35, 130), (405, 540, 57, 165)]      # le parvis et le temple, la terrasse ouest, la terrasse est : leurs murs sont hauts
for (x, y, a, kind, t, v) in D['lots']:
    q = clear_lot(x, y, a)
    if q is None: dropped += 1; continue
    # une maison poussée ne doit pas finir à cheval sur une place ou une terrasse (elle deviendrait une tour posée sur le mur)
    c_, s_ = math.cos(a), math.sin(a); coins = [(q[0] + u * c_ - w_ * s_, q[1] + u * s_ + w_ * c_) for (u, w_) in ((-14, -11), (14, -11), (14, 11), (-14, 11), (0, 0), (0, -11), (0, 11), (-14, 0), (14, 0))]
    if any(rx - 3 < px < rx + rw + 3 and ry - 3 < py < ry + rh + 3 for (px, py) in coins for (rx, ry, rw, rh) in TEMPLE_REC): dropped += 1; n_rec += 1; continue
    if any(in_ge_zone(px, py, 3.0) for (px, py) in coins): dropped += 1; n_rec += 1; continue      # rien à cheval sur le grand escalier
    lo_, hi_ = ground_minmax(q[0], q[1], 28, 22, a)
    if hi_ - lo_ > 13.0: dropped += 1; n_pente += 1; continue
    if abs(q[0] - x) + abs(q[1] - y) > 0.1: moved += 1
    LOTS.append((q[0], q[1], a, kind, t, v))
print('maisons deplacees', moved, 'retirees', dropped, '(dont sur les murs du temple', n_rec, ', a cheval sur un mur', n_pente, ') gardees', len(LOTS))
# Romain, 11 décembre, 0 h 43 : les « carrés verts avec une sorte de tuyau et du bleu » (les jardins : une dalle verte, une vasque, de l'eau), il ne savait pas
# ce que c'était ; à la question « on les enlève ? » : « Oui, on va les enlever. » Les jardins, potagers et vergers du plan ne sont plus construits
# (ils restent dans plan.json) ; ce sera la peinture qui mettra les jardins.
JARDINS = False
if not JARDINS: LOTS = [L_ if L_[3] == 'maison' else L_[:3] + ('retire',) + L_[4:] for L_ in LOTS]
LOTS = [L_[:3] + ('retire',) + L_[4:] if math.hypot(L_[0] - 167, L_[1] - 420) < 26 else L_ for L_ in LOTS]      # la maison à côté de la serre (Romain, 0 h 43 : « tu peux enlever la maison qui est à côté de la serre »)

# les grands bâtiments à colonnade : (nom, x0, y0, x1, y1, côté de la colonnade voulu par le plan ou None)
BATS = [('Auberge', 272, 211, 328, 247, None), ('Forge', 367, 91, 409, 122, None), ('Fonderie', 261, 130, 311, 162, None), ('Moulin', 282, 353, 316, 379, 'o'),
        ('Ecole des apprentis', 578, 522, 620, 550, None), ('Maison du conseil', 459, 293, 505, 324, 's'), ('Atelier des golems', 584, 97, 651, 131, 's'),
        ('Arsenal', 494, 452, 567, 478, 's'), ('Grand laboratoire', 31, 447, 99, 513, 'e'), ('Serre',) + SERRE + (None,)]
COTES = {'n': (0, -1), 's': (0, 1), 'o': (-1, 0), 'e': (1, 0)}
def portes_bat(x0, y0, x1, y1, side, colonnes=True):
    """les portes possibles sur une façade : au milieu, au tiers, aux deux tiers — toujours entre deux colonnes ; rend [(x, y, prime)]"""
    L = (x1 - x0) if side in 'ns' else (y1 - y0); n = max(4, int(L / 8)); out = []
    creux = [2 + (L - 4) * (k + 0.5) / (n - 1) for k in range(n - 1)] if colonnes else [L * f for f in (0.5, 0.3, 0.7)]
    for f, prime in ((0.5, 0.0), (0.3, 6.0), (0.7, 6.0)):
        t = min(creux, key=lambda c: abs(c - L * f))
        if any(abs(t - o[0]) < 0.1 for o in out): continue
        out.append((t, prime))
    return [((x0 + t, y0 if side == 'n' else y1, pr) if side in 'ns' else (x0 if side == 'o' else x1, y0 + t, pr)) for t, pr in out]
# la carte de ce qui est occupé : 0 = libre ; -1 = on ne passe pas ; 1 + k = la parcelle k ; 1000 + i = le grand bâtiment i ; 2000 + i = un bâtiment à part
LW_, LH_ = 721, 781
LGX, LGY = np.meshgrid(np.arange(LW_, dtype=float), np.arange(LH_, dtype=float)); LAB = np.zeros((LH_, LW_), dtype=np.int32)
def lab_rect(x0, y0, x1, y1, v, m=0.0): LAB[(LGX >= x0 - m) & (LGX <= x1 + m) & (LGY >= y0 - m) & (LGY <= y1 + m)] = v
def lab_disc(cx, cy, r, v): LAB[np.hypot(LGX - cx, LGY - cy) <= r] = v
LAB[(LGX < 28) | (LGX > 652) | (LGY < 32) | (LGY > 668)] = -1
LAB[dist_poly(CANAL_LONG, LGX, LGY) < 15.5] = -1
LAB_BORD = LAB == -1
for kind, q, t in PLAT:
    if kind == 'r': lab_rect(*q, -1, 1.0)
    elif kind == 'd': lab_disc(q[0], q[1], q[2] + 1.0, -1)
    else: LAB[np.abs(LGX - q[0]) + np.abs(LGY - q[1]) <= q[2] + 1.0] = -1
lab_disc(PONT_ROND[0], PONT_ROND[1], PONT_ROND[2] + 1.0, -1)
for (rx, ry, rw, rh) in TEMPLE_REC: lab_rect(rx, ry, rx + rw, ry + rh, -1, 2.0)
for z_ in (GE_ZONE if GRAND_ESCALIER else []): lab_rect(*z_, -1, 3.0)
for z_ in ESC_A_PART: lab_rect(*z_, -1, 1.0)
LAB[(np.hypot(LGX - 140, LGY - 196) <= 64.5) & (LGY <= 199)] = -1; lab_rect(106, 196, 174, 225, -1)                 # l'amphithéâtre : les gradins, la scène
for (cx_, cy_, r_) in ((530, 360, 43), (430, 298, 10.5), (456, 500, 33), (440, 84, 14), (321, 145, 9), (320, 366, 4)): lab_disc(cx_, cy_, r_, -1)
LAB[np.hypot((LGX - 108) / 26, (LGY - 272) / 14) < 1] = -1                                                           # le bassin du parc
for (px, py, lit) in D['pillars']: lab_disc(px, py, 27, -1)
LAB_COUR = ((103.0, 449.0, 112.5, 473.6), (103.0, 486.4, 112.5, 511.0))       # la cour du grand laboratoire, devant sa façade : ses deux ailes (le chemin passe entre)
for r_ in LAB_COUR: lab_rect(*r_, -1)
for (px, py) in ((592, 142), (604, 146), (636, 141), (645, 146)): lab_disc(px, py, 3.6, -1)
lab_rect(505, 484, 565, 498, -1); lab_rect(304, 426, 333, 433, -1)                 # la baliste, le ponton
for i_, b_ in enumerate(BATS): lab_rect(b_[1], b_[2], b_[3], b_[4], 1000 + i_, 1.0)
lab_disc(FONT_C[0], FONT_C[1], FONT_R + 2.0, -1); lab_rect(MIROIR[0] - 1, MIROIR[1] - 1, MIROIR[2] + 1, MIROIR[3] + 1, -1)      # la fontaine de la scène, le bassin miroir
lab_rect(554, 32, 652, 86, 2000); lab_rect(30, 150, 70, 228, 2001); lab_disc(615, 351, 25, 2002)                    # le hangar, les thermes, la tour des guetteurs
lab_disc(509, 184, OBS_R + 1, 2003); lab_disc(172, 298, 11.5, 2004); lab_rect(128, 568.5, 186, 616.5, 2005); lab_disc(588, 368, 7, 2006)      # l'observatoire, le kiosque, le lavoir, l'entrée du dédale
LAB[gr_dans(LGX, LGY, boyau=False)] = -1           # la grande grotte (et le dessus de la colline qui la couvre) : rien de posé (au-dessus du boyau, si : la roche y est épaisse)
LAB[mont_dedans(LGX, LGY)] = -1                     # la montagne derrière le belvédère : rien dessus
LAB[~cave_dedans(LGX, LGY)] = -1                    # la paroi de la caverne, tout autour : rien dessus
for (px_, py_) in ARCHE_P: lab_disc(px_, py_, 20, -1)
LAB_PLACE = (LAB != 0) & ~LAB_BORD                 # tout ce qui est construit ou réservé (places, grands bâtiments, tour, piliers...) : aucune parcelle à cheval dessus
def lot_masque(L_, m=0.5):
    x, y, a = L_[:3]; c, s = math.cos(a), math.sin(a); u = (LGX - x) * c + (LGY - y) * s; w_ = -(LGX - x) * s + (LGY - y) * c
    return (np.abs(u) <= 14 + m) & (np.abs(w_) <= 11 + m)
# LES MAISONS RANGÉES — Romain, 10 décembre, 23 h 37 – 23 h 40, en regardant la maquette : « les maisons, c'est un peu chaotique » ; PAS de rangées (« j'aime
# bien le côté où chaque maison est bien intégrée dans le décor, un décor un peu de montagne ») ; « certaines maisons se rentrent l'une dans l'autre » ;
# « des fois elles sont proches d'une autre, mais sans être collées, ça laisse un petit espace, c'est un peu étrange » ; « quitte à avoir deux maisons très
# proches, autant les mettre collées, qu'elles fassent vraiment un tout » ; « des maisons un peu de travers, on sait pas pourquoi […] on peut les mettre un
# peu plus droites par rapport à l'allée » ; « des maisons très hautes, on sait pas pourquoi ». Donc, sans changer où sont les maisons :
#   1. chaque maison se met droite par rapport à l'allée la plus proche (son grand côté le long de l'allée) ;
#   2. deux maisons qui se touchent ou presque : la seconde vient se COLLER à la première (même sens, mur contre mur ; trois maisons au plus par bloc) ;
#      sinon il y a un vrai passage d'au moins 2 m entre deux maisons (ECART_MAISONS) ; une maison qui ne trouve pas de place est retirée ;
#   3. chaque maison est posée sur une petite terrasse taillée dans la pente, à la hauteur de sa porte (plus bas, dans le bloc des entrées) : on ne voit plus
#      un mur de 15 m du côté bas de la pente.
ECART_MAISONS = 10.0
def lot_fen(L_, m):
    """le masque d'une parcelle (gonflée de m) dans une petite fenêtre de la carte : (tranches, masque)"""
    x, y, a = L_[:3]; i0, i1 = max(0, int(x) - 26), min(LW_, int(x) + 27); j0, j1 = max(0, int(y) - 26), min(LH_, int(y) + 27)
    c, s = math.cos(a), math.sin(a); gx, gy = LGX[j0:j1, i0:i1] - x, LGY[j0:j1, i0:i1] - y
    return (slice(j0, j1), slice(i0, i1)), (np.abs(gx * c + gy * s) <= 14 + m) & (np.abs(-gx * s + gy * c) <= 11 + m)
CHEM = np.zeros((LH_, LW_), bool)
for p in PATHS: CHEM |= dist_poly([tuple(q) for q in p['P']], LGX, LGY) < p['w'] / 2 + 1.5
for S_ in D['streams']: CHEM |= dist_poly(S_, LGX, LGY) < 6.0          # ni maison ni terrasse sur un ruisseau
FIXE = LAB_PLACE | LAB_BORD | CHEM
def allee_proche(x, y):
    """(distance, angle) du bout de chemin le plus proche"""
    best = (1e9, 0.0)
    for p in PATHS:
        for (a_, b_), (c_, d_) in zip(p['P'][:-1], p['P'][1:]):
            dx, dy = c_ - a_, d_ - b_; t = min(1.0, max(0.0, ((x - a_) * dx + (y - b_) * dy) / max(dx * dx + dy * dy, 1e-9))); d = math.hypot(a_ + t * dx - x, b_ + t * dy - y)
            if d < best[0]: best = (d, math.atan2(dy, dx))
    return best
def ecart_rect(A, B):
    """l'espace entre deux rectangles (x, y, angle, demi-longueur, demi-largeur) ; négatif s'ils se rentrent dedans — par les axes des deux rectangles"""
    best = -1e9
    for (moi, autre) in ((A, B), (B, A)):
        for (ex, ey, demi) in ((math.cos(moi[2]), math.sin(moi[2]), moi[3]), (-math.sin(moi[2]), math.cos(moi[2]), moi[4])):
            ca, sa = math.cos(autre[2]), math.sin(autre[2]); r = autre[3] * abs(ca * ex + sa * ey) + autre[4] * abs(-sa * ex + ca * ey)
            best = max(best, abs((autre[0] - moi[0]) * ex + (autre[1] - moi[1]) * ey) - demi - r)
    return best
def ecart_lots(A, B): return ecart_rect(tuple(A[:3]) + (14.0, 11.0), tuple(B[:3]) + (14.0, 11.0))
# LA RUE DE LA TOUR — Romain, 11 décembre, 0 h 46 – 0 h 47 : « devant l'entrée de la tour, il y a une sorte d'allée avec des bâtiments » ; « est-ce qu'il n'y a pas
# moyen de faire plein de bâtiments là qui soient tous attachés ensemble ? » ; « ça ferait une vraie rue qui mène à la tour » ; « faut la mettre en valeur ».
# Le chemin e3–e4 (du pied de la tour, au sud, vers l'arsenal et l'école) devient une rue : de chaque côté, des maisons collées les unes aux autres, façade et
# porte sur la rue, à 1 m du bord. Les maisons qui étaient là laissent la place. La tour a aussi une porte de ce côté (au bout de la rue).
RUE = {}; RUE_BLOC = None
p_rue = next(p_ for p_ in PATHS if p_['name'] in ('Allee e3-e4', 'Allee e4-e3')); rue_inv = p_rue['name'] == 'Allee e4-e3'
(rx0, ry0), (rx1, ry1) = (p_rue['P'][-1], p_rue['P'][0]) if rue_inv else (p_rue['P'][0], p_rue['P'][-1])
RL = math.hypot(rx1 - rx0, ry1 - ry0); rux, ruy = (rx1 - rx0) / RL, (ry1 - ry0) / RL; rnx, rny = -ruy, rux; a_rue = math.atan2(ruy, rux); RUE_OFF = 4.5 + 5.0 + 11.0
def rue_piece(s_):
    sp_ = RL - s_ if rue_inv else s_
    for pc in p_rue['pieces']:
        if pc[1] - 1e-6 <= sp_ <= pc[2] + 1e-6: return pc[0]
    return None
for sg, cote in ((1, 1), (-1, 0)):                       # côté +n : la rue est du côté -w de la maison (son côté 1) ; côté -n : son côté 0
    s_, dernier = 14.0, -99.0
    while s_ <= RL - 14.0:
        L_ = (rx0 + rux * s_ + sg * rnx * RUE_OFF, ry0 + ruy * s_ + sg * rny * RUE_OFF, a_rue, 'maison', 'rue', 0)
        sl_, m_ = lot_fen(L_, 0.5); lo_, hi_ = ground_minmax(L_[0], L_[1], 28, 22, a_rue)
        if s_ - dernier >= 28.0 - 1e-6 and (m_ & FIXE[sl_]).sum() < 3 and hi_ - lo_ <= 13.0 and rue_piece(s_) in ('plat', 'rampe'):
            LOTS.append(L_); k_ = len(LOTS) - 1; RUE[k_] = cote; dernier = s_
            if RUE_BLOC is None: RUE_BLOC = k_
            s_ += 28.0
        else: s_ += 2.0
SEP = sorted((k_ for k_, L_ in enumerate(LOTS) if L_[3] == 'maison' and k_ not in RUE), key=lambda k_: allee_proche(LOTS[k_][0], LOTS[k_][1])[0])
POSEES = list(RUE); BLOC = {k_: RUE_BLOC for k_ in RUE}; COLLE_BAT = {}; n_droit = n_colle = n_pousse = n_serre = 0
print('la rue de la tour :', len(RUE), 'maisons collees,', sum(1 for v_ in RUE.values() if v_ == 1), 'd un cote,', sum(1 for v_ in RUE.values() if v_ == 0), 'de l autre')
def sep_libre(L_, bloc=None, marge=0.5):
    sl, m = lot_fen(L_, marge)
    if (m & FIXE[sl]).sum() >= 3: return False
    return all(ecart_lots(L_, LOTS[i_]) >= (-0.3 if (bloc is not None and BLOC[i_] == bloc) else ECART_MAISONS) for i_ in POSEES)
for k_ in SEP:
    x, y, a = LOTS[k_][:3]; d_, ang = allee_proche(x, y)
    if d_ < 80.0:
        da = (ang - a + math.pi / 2) % math.pi - math.pi / 2
        if abs(da) > 0.03: n_droit += 1
        a = a + da
    L0 = (x, y, a) + LOTS[k_][3:]; pose = None
    # Romain, 11 décembre, 0 h 48 : un petit bâtiment à dôme à côté d'un grand bâtiment à deux dômes, près de la place de l'Étoile : « je voudrais qu'il soit
    # collé, pour que ce soit plus joli ». Donc : une maison à moins de 3 m d'un grand bâtiment vient se coller contre son mur (du côté où elle est).
    for (nomb, bx0, by0, bx1, by1, pref_) in BATS:
        if nomb == 'Serre' or pose is not None: continue
        if ecart_rect((x, y, a, 14.0, 11.0), ((bx0 + bx1) / 2, (by0 + by1) / 2, 0.0, (bx1 - bx0) / 2, (by1 - by0) / 2)) < 15.0:
            cxx = min(max(x, bx0 + 14), bx1 - 14) if bx1 - bx0 >= 28 else (bx0 + bx1) / 2; cyy = min(max(y, by0 + 14), by1 - 14) if by1 - by0 >= 28 else (by0 + by1) / 2
            for Lc in sorted(((cxx, by0 - 11.0, 0.0), (cxx, by1 + 11.0, 0.0), (bx0 - 11.0, cyy, math.pi / 2), (bx1 + 11.0, cyy, math.pi / 2)), key=lambda q: math.hypot(q[0] - x, q[1] - y))[:2]:
                if nomb == 'Grand laboratoire' and Lc[0] > bx1: continue        # (pas devant sa façade, ni sur sa cour)
                Lc = Lc + LOTS[k_][3:]
                if sep_libre(Lc, marge=-1.7): pose = (Lc, k_); COLLE_BAT[k_] = nomb; n_colle += 1; break
    if pose is not None: pass
    elif sep_libre(L0): pose = (L0, k_)
    else:
        genes = [i_ for i_ in POSEES if ecart_lots(L0, LOTS[i_]) < ECART_MAISONS]; essais = []
        for i_ in genes:                                # se coller à la maison qui gêne, du côté où l'on est déjà
            if sum(1 for q in BLOC.values() if q == BLOC[i_]) >= 3: continue
            xi, yi, ai = LOTS[i_][:3]; ci, si = math.cos(ai), math.sin(ai)
            for (du, dw) in ((28.0, 0.0), (-28.0, 0.0), (0.0, 22.0), (0.0, -22.0)):
                Lc = (xi + du * ci - dw * si, yi + du * si + dw * ci, ai) + LOTS[k_][3:]
                if math.hypot(Lc[0] - x, Lc[1] - y) < 36.0 and sep_libre(Lc, BLOC[i_]): essais.append((math.hypot(Lc[0] - x, Lc[1] - y), Lc, BLOC[i_]))
        if essais: _, Lc, b_ = min(essais, key=lambda e: e[0]); pose = (Lc, b_); n_colle += 1
        else:                                           # sinon s'écarter, petit à petit, de ce qui gêne
            L1 = L0
            for pas in range(45):
                gx_ = gy_ = 0.0
                for i_ in POSEES:
                    if ecart_lots(L1, LOTS[i_]) < ECART_MAISONS: d = math.hypot(L1[0] - LOTS[i_][0], L1[1] - LOTS[i_][1]) or 1.0; gx_ += (L1[0] - LOTS[i_][0]) / d; gy_ += (L1[1] - LOTS[i_][1]) / d
                sl, m = lot_fen(L1, 1.0); g = m & FIXE[sl]
                if g.sum() >= 3: jj, ii = np.nonzero(g); d = math.hypot(L1[0] - (sl[1].start + ii.mean()), L1[1] - (sl[0].start + jj.mean())) or 1.0; gx_ += (L1[0] - (sl[1].start + ii.mean())) / d; gy_ += (L1[1] - (sl[0].start + jj.mean())) / d
                d = math.hypot(gx_, gy_)
                if d < 1e-6: break
                L1 = (L1[0] + gx_ / d * 2.0, L1[1] + gy_ / d * 2.0) + L1[2:]
                if sep_libre(L1): pose = (L1, k_); n_pousse += 1; break
            if pose is None:                            # dernier essai : se coller à une maison déjà posée, pas trop loin
                for i_ in sorted(POSEES, key=lambda i_: math.hypot(LOTS[i_][0] - x, LOTS[i_][1] - y))[:5]:
                    if math.hypot(LOTS[i_][0] - x, LOTS[i_][1] - y) > 75.0 or sum(1 for q in BLOC.values() if q == BLOC[i_]) >= 3: continue
                    xi, yi, ai = LOTS[i_][:3]; ci, si = math.cos(ai), math.sin(ai)
                    for (du, dw) in ((28.0, 0.0), (-28.0, 0.0), (0.0, 22.0), (0.0, -22.0)):
                        Lc = (xi + du * ci - dw * si, yi + du * si + dw * ci, ai) + LOTS[k_][3:]
                        if sep_libre(Lc, BLOC[i_]): essais.append((math.hypot(Lc[0] - x, Lc[1] - y), Lc, BLOC[i_]))
                if essais: _, Lc, b_ = min(essais, key=lambda e: e[0]); pose = (Lc, b_); n_colle += 1
    if pose is not None:
        lo_, hi_ = ground_minmax(pose[0][0], pose[0][1], 28, 22, pose[0][2])
        if hi_ - lo_ > 13.0: pose = None
    if pose is None: LOTS[k_] = LOTS[k_][:3] + ('retire',) + LOTS[k_][4:]; n_serre += 1; continue
    LOTS[k_] = pose[0]; BLOC[k_] = pose[1]; POSEES.append(k_)
print('maisons rangees :', n_droit, 'remises droites par rapport a leur allee ;', n_colle, 'collees a une voisine ;', n_pousse, 'ecartees ;', n_serre, 'retirees faute de place ; il en reste', len(POSEES),
      '; blocs de 2 ou 3 maisons :', sum(1 for b_ in set(BLOC.values()) if sum(1 for q in BLOC.values() if q == b_) > 1))
# Romain, 11 décembre, 3 h 20 et 3 h 43 : « entre la serre et le moulin, il y a 2 bâtiments… une route droite qui part des serres jusqu'au moulin » ; « tu peux
# enlever une des deux maisons » : la maison la plus à l'est des deux (celle qui est sur la ligne) est enlevée ; la route est l'« Allee de Moulin », plus bas
for k_, L_ in enumerate(LOTS):
    if L_[3] == 'maison' and math.hypot(L_[0] - 262.8, L_[1] - 404.3) < 3.0: LOTS[k_] = L_[:3] + ('retire',) + L_[4:]
n_place = n_dessous = 0; MAIS = np.zeros((LH_, LW_), bool)
for k_, L_ in enumerate(LOTS):
    if L_[3] == 'retire': continue
    if k_ in COLLE_BAT: MAIS |= lot_masque(L_, 2.0); continue          # collée exprès contre un grand bâtiment
    if (lot_masque(L_, 0.0) & LAB_PLACE).sum() > (12 if L_[3] == 'maison' else 110) or (lot_masque(L_, 0.0) & (LAB >= 1000)).sum() > (12 if L_[3] == 'maison' else 60): LOTS[k_] = L_[:3] + ('retire',) + L_[4:]; n_place += 1      # à cheval sur une place, un grand bâtiment, la tour, un pilier
    elif L_[3] == 'maison': MAIS |= lot_masque(L_, 2.0)
for k_, L_ in enumerate(LOTS):
    if L_[3] not in ('maison', 'retire') and (lot_masque(L_, 0.0) & MAIS).sum() > 12: LOTS[k_] = L_[:3] + ('retire',) + L_[4:]; n_dessous += 1      # un jardin pris sous une maison
for k_, L_ in enumerate(LOTS):
    if L_[3] != 'retire' and L_[3] != 'maison': LAB[lot_masque(L_)] = 1 + k_
for k_, L_ in enumerate(LOTS):
    if L_[3] == 'maison': LAB[lot_masque(L_)] = 1 + k_
print('parcelles retirees : a cheval sur une place', n_place, '; jardins pris sous une maison', n_dessous)
def lab_en(X, Y):
    i = np.clip(np.rint(X).astype(int), 0, LW_ - 1); j = np.clip(np.rint(Y).astype(int), 0, LH_ - 1); return LAB[j, i]

# les endroits où une venelle peut rejoindre un chemin : les morceaux plats (paliers, arrêts) et les allées en pente douce
ENT_C = []            # x, y, z, tx, ty, bout (1 = au bout d'un chemin, à un arrêt : on arrive comme on veut), ky (avec le recul : combien la bande étire y, là)
def recul_long(P):
    """la longueur de la ligne P (plan d'avant) dans le plan d'après"""
    Q = resample(P, 1.0); Qn = Q.copy(); Qn[:, 1] += recul_dy(Q[:, 0], Q[:, 1]); return float(np.hypot(np.diff(Qn[:, 0]), np.diff(Qn[:, 1])).sum())
def recul_ky(x, y):
    if not RECUL_PALAIS or not (1e-6 < float(recul_dy(x, y)) < RECUL - 1e-6): return 1.0
    n_ = float(np.interp(x, _RB_X, _RB_N)); s_ = float(np.interp(x, _RB_X, _RB_S)); return (s_ - n_ + RECUL) / (s_ - n_)
def ent_candidats(p, depuis=0.0):
    L = p['S'][-1]
    for pc in p['pieces']:
        q, s0, s1 = pc[0], max(pc[1], depuis), pc[2]
        if q not in ('plat', 'rampe') or s1 - s0 < 0.5: continue
        a_ = s0 if s0 < 0.01 else s0 + 3.6; b_ = s1 if s1 > L - 0.01 else s1 - 3.6
        if b_ < a_:
            if s1 - s0 < 6.4: continue
            a_ = b_ = (s0 + s1) / 2
        m = max(1, int((b_ - a_) / 2.0))
        for k in range(m + 1):
            s_ = a_ + (b_ - a_) * k / m; x, y, ang, _ = p['pos'](min(max(s_, 1e-3), L - 1e-3))
            if LAB[int(round(y)), int(round(x))] == -1: continue
            z = pc[3] + (pc[4] - pc[3]) * (s_ - pc[1]) / max(pc[2] - pc[1], 1e-6) if q == 'rampe' else pc[3]
            if 'posn' in p: z += KZ * float(recul_dy(x, y))                # (la hauteur du plan d'après, relevée : on est dans le plan d'avant)
            ENT_C.append((x, y, z, math.cos(ang), math.sin(ang), 1.0 if (s_ < 0.01 or s_ > L - 0.01) else 0.0, recul_ky(x, y)))
for p in PATHS:
    if p.get('regle'): ent_candidats(p)
ENT_PTS = [PTS]; VENELLES = []; ENT_STOP = 3.5; ENT_POURQUOI = {}
def ent_cherche(nom, cotes, own, a, W, zlo, zhi, zfix=None, cosmin=0.2, devmax=1.3, cutmax=3.0, ecrase=None, chez_soi=1.0, cotemax=0.82):
    """cotes : liste de (x, y, nx, ny, prime) ; rend (coût, côté, P, hauteur de la porte, hauteur au bout, a0, a1) ou None"""
    lib = np.zeros(4000, bool); lib[0] = True
    for k_, L_ in enumerate(LOTS):
        if ecrase == 'tout' or (ecrase == 'jardins' and L_[3] != 'maison'): lib[1 + k_] = True
    C = np.array(ENT_C); allp = np.concatenate(ENT_PTS); allp_n = allp.copy(); best = None; pq = ENT_POURQUOI.setdefault(nom, dict(loin=0, sens=0, cote=0, haut=0, sol=0, occupe=0, chemin=0, taille=0, ruisseau=0, bon=0))
    if RECUL_PALAIS: allp_n[:, 1] += recul_dy(allp[:, 0], allp[:, 1])
    for ic, (x0, y0, nx, ny, prime) in enumerate(cotes):
        x1, y1 = x0 + nx * a, y0 + ny * a; g = hz(x0 + nx * 2.5, y0 + ny * 2.5); essais = []
        dd = np.hypot(C[:, 0] - x0, C[:, 1] - y0); d1 = np.hypot(C[:, 0] - x1, C[:, 1] - y1)
        for k in np.where(d1 < 130)[0]:
            jx, jy, jz, tx, ty, bout, ky = C[k]
            if dd[k] < 2.0: continue
            cosd = ((jx - x0) * nx + (jy - y0) * ny) / dd[k]; cos1 = ((jx - x1) * nx + (jy - y1) * ny) / max(d1[k], 1e-6); A1 = 6.0 if bout else W / 2 + 4.0
            if dd[k] < a + 9.0 or cos1 > 0.97:
                if cosd < 0.8: pq['sens'] += 1; continue
                P = [(x0, y0), (jx, jy)]; L = dd[k]; a0 = min(5.0, L / 2); a1 = min(A1, L / 2); Lf = L - a0 - a1; ux, uy = (jx - x0) / L, (jy - y0) / L
            else:
                if cos1 < cosmin or d1[k] < 11.0: pq['sens'] += 1; continue
                P = [(x0, y0), (x1, y1), (jx, jy)]; L = a + d1[k]; a0 = max(min(a, 3.0), a - ENT_STOP + 0.3); a1 = A1; Lf = d1[k] - ENT_STOP - a1; ux, uy = (jx - x1) / d1[k], (jy - y1) / d1[k]
            if not bout and abs(ux * tx + uy * ty * ky * ky) / max(math.hypot(ux, uy * ky) * math.hypot(tx, ty * ky), 1e-9) > cotemax: pq['cote'] += 1; continue          # on arrive de côté sur le chemin, pas en le longeant (dans le plan d'après : ky)
            if RECUL_PALAIS:                                                # (la place et la montée : celles du plan d'après)
                o0_ = KZ * float(recul_dy(x0, y0)); o1_ = KZ * float(recul_dy(jx, jy)); Lf_n = Lf + recul_long(P) - L; jze = jz - o1_ + o0_
            else: o0_ = o1_ = 0.0; Lf_n = Lf; jze = jz
            cap = reg_capacite(Lf_n) * 0.94 if Lf_n > 2.0 else 0.0
            if zfix is not None:
                zd = zfix
                if abs(zd - jze) > max(cap, 0.03) + 0.02: pq['haut'] += 1; continue
                if cap == 0.0: jz = zd + o1_ - o0_
            else:
                zd = min(max(g + 0.25, jze - cap), jze + cap); zd = min(max(zd, zlo), zhi)
                if abs(zd - jze) > cap + 0.02: pq['haut'] += 1; continue
                if abs(zd - 0.25 - g) > devmax: pq['sol'] += 1; continue
            essais.append((L + 30.0 * abs(zd - 0.25 - g) + prime, P, zd, jz, a0, a1, Lf, bout))
        essais.sort(key=lambda e: e[0]); vus = 0
        for (cout, P, zd, jz, a0, a1, Lf, bout) in essais:
            if best is not None and cout >= best[0]: break
            pts = resample(P, 1.5); S_ = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])))]); L = S_[-1]
            tx_ = np.gradient(pts[:, 0]); ty_ = np.gradient(pts[:, 1]); tn = np.hypot(tx_, ty_) + 1e-9; px_, py_ = -ty_ / tn, tx_ / tn; ok = True
            for off in (-(W / 2 + 0.6), 0.0, W / 2 + 0.6):
                v = lab_en(pts[:, 0] + px_ * off, pts[:, 1] + py_ * off); v = np.where(S_ > L - 5.0, 0, v)      # le bout est sur le chemin qu'on rejoint
                if (~lib[v] & ~((v == own) & (S_ <= a + chez_soi))).any(): ok = False; break
                if ecrase and (v != 0).any() and off == 0.0: cout += 25.0
            if not ok:
                pq['occupe'] += 1
                if os.environ.get('ENT_DEBUG') and os.environ['ENT_DEBUG'] in nom: bad = ~lib[v] & ~((v == own) & (S_ <= a + chez_soi)); print('  occupe', [(round(q[0]), round(q[1])) for q in P], 'z', round(zd, 1), round(jz, 1), 'par', sorted(set(v[bad].tolist())), 'a', [round(float(q), 1) for q in S_[bad][:3]])
                continue
            if RECUL_PALAIS:                                                # (les distances : dans le plan d'après, où la bande est étirée)
                pn_ = pts.copy(); pn_[:, 1] += recul_dy(pts[:, 0], pts[:, 1]); jn_ = recul_pt(*P[-1])
            else: pn_, jn_ = pts, P[-1]
            m = (S_ > a + chez_soi) & (np.hypot(pn_[:, 0] - jn_[0], pn_[:, 1] - jn_[1]) > (9.0 if bout else 11.5))
            if m.any():
                dm = np.min(np.hypot(pn_[m, 0][:, None] - allp_n[:, 0][None, :], pn_[m, 1][:, None] - allp_n[:, 1][None, :]), axis=1)
                if dm.min() < W / 2 + (3.0 if bout else 5.5):          # à un arrêt, deux chemins peuvent partir en éventail ; ailleurs, on ne longe pas un autre chemin
                    pq['chemin'] += 1
                    if os.environ.get('ENT_DEBUG') and os.environ['ENT_DEBUG'] in nom: print('  chemin', [(round(q[0]), round(q[1])) for q in P], round(float(dm.min()), 1), 'a', [round(float(q), 1) for q in S_[m][dm < W / 2 + 5.5][:3]])
                    continue
            f0 = L - a1 - Lf; hl = np.where(S_ <= f0, zd, np.where(S_ >= L - a1, jz, zd + (jz - zd) * (S_ - f0) / max(Lf, 1e-6)))
            sol_ = np.array([hz(x, y) for x, y in pts]); cut = float(np.abs(hl - 0.25 - sol_)[S_ < L - 5.0].max()) if (S_ < L - 5.0).any() else 0.0
            if cut > cutmax:
                pq['taille'] += 1
                if os.environ.get('ENT_DEBUG') and os.environ['ENT_DEBUG'] in nom: print('  taille', [(round(q[0]), round(q[1])) for q in P], round(cut, 1))
                continue
            ruis = int((np.array([stream_d(x, y) for x, y in pts]) < 4.0).sum())
            if ruis > 7: pq['ruisseau'] += 1; continue
            c2 = cout + 10.0 * cut + 3.0 * ruis; vus += 1; pq['bon'] += 1
            if best is None or c2 < best[0]: best = (c2, ic, P, zd, jz, a0, a1)
            if vus >= 10: break
    return best
ENT_ECRASES = []
def ent_pose(nom, r, W, own=0):
    c2, ic, P, zd, jz, a0, a1 = r
    global REG_STOP
    pts = resample(P, 1.5); tx_ = np.gradient(pts[:, 0]); ty_ = np.gradient(pts[:, 1]); tn = np.hypot(tx_, ty_) + 1e-9
    for off in (-(W / 2 + 0.6), 0.0, W / 2 + 0.6):                          # les parcelles que le chemin traverse sont retirées (un jardin, ou une maison devant un grand bâtiment)
        for v in set(lab_en(pts[:, 0] - ty_ / tn * off, pts[:, 1] + tx_ / tn * off).tolist()):
            if 1 <= v < 1000 and v != own and LOTS[v - 1][3] != 'retire':
                ENT_ECRASES.append((nom, v - 1, LOTS[v - 1][3])); LOTS[v - 1] = LOTS[v - 1][:3] + ('retire',) + LOTS[v - 1][4:]; LAB[LAB == v] = 0
    garde = REG_STOP; REG_STOP = ENT_STOP; sp = reg_profil(nom, P, zd, jz, W, a0, a1); REG_STOP = garde
    sp['venelle'] = True; carve(sp); VENELLES.append(sp); ENT_PTS.append(sp['pts']); ent_candidats(sp, depuis=9.5)
    return sp
ENT_LOT = {}; ENT_BAT = {}; ENT_SPEC = {}; ENT_SANS = []; TERRASSES = []
def terrasse(x, y, a, hw, hd, z, dur=False):
    """une terrasse taillée dans la pente pour un bâtiment (rectangle tourné de a, demi-côtés hw et hd), à la hauteur z de sa porte ; autour, un talus ;
    dur : seulement le dessous du bâtiment et 1 unité autour (refait à la fin, après les chemins voisins)"""
    global Z
    i0 = max(0, int((x - hw - hd - 40 - X0) / ST)); i1 = min(NX - 1, int((x + hw + hd + 40 - X0) / ST) + 1); j0 = max(0, int((y - hw - hd - 40 - Y0) / ST)); j1 = min(NY - 1, int((y + hw + hd + 40 - Y0) / ST) + 1)
    c, s = math.cos(a), math.sin(a); gx, gy = GX[j0:j1 + 1, i0:i1 + 1] - x, GY[j0:j1 + 1, i0:i1 + 1] - y
    d = np.hypot(np.maximum(np.abs(gx * c + gy * s) - hw, 0), np.maximum(np.abs(-gx * s + gy * c) - hd, 0)); cur = Z[j0:j1 + 1, i0:i1 + 1]; cible = z - 0.25
    w = (d <= 1.0).astype(float) if dur else np.clip(1 - (d - 2.0) / np.clip(5.0 + 5.0 * np.abs(cur - cible), 5.0, 30.0), 0, 1)
    w = w * (dc[j0:j1 + 1, i0:i1 + 1] > 13.5); Z[j0:j1 + 1, i0:i1 + 1] = cur * (1 - w) + cible * w
LOT_COTES = ((0, 11, 0, 1), (0, -11, 0, -1), (14, 0, 1, 0), (-14, 0, -1, 0))
def ent_rue(k):
    """une maison de la rue de la tour : sa porte au milieu de sa façade côté rue, un palier de 1 m jusqu'au bord de la rue, à la hauteur de la rue"""
    x, y, a = LOTS[k][:3]; c, s = math.cos(a), math.sin(a); u_, w_, nu, nw = LOT_COTES[RUE[k]]
    dx_, dy_ = x + u_ * c - w_ * s, y + u_ * s + w_ * c; nx_, ny_ = nu * c - nw * s, nu * s + nw * c; ex_, ey_ = dx_ + nx_ * 5.5, dy_ + ny_ * 5.5
    zr = float(p_rue['h'][int(np.argmin(np.hypot(p_rue['pts'][:, 0] - ex_, p_rue['pts'][:, 1] - ey_)))])
    ent_pose(f'Venelle maison {k:03d}', (0.0, RUE[k], [(dx_, dy_), (ex_, ey_)], zr, zr, 2.0, 2.0), 6.0, 1 + k)
    ENT_LOT[k] = (RUE[k], zr); TERRASSES.append((x, y, a, 14.0, 11.0, zr)); terrasse(*TERRASSES[-1]); return True
def ent_maison(k, ecrase=None):
    x, y, a = LOTS[k][:3]; c, s = math.cos(a), math.sin(a); lo, hi = ground_minmax(x, y, 28, 22, a)
    cotes = [(x + u * c - w_ * s, y + u * s + w_ * c, nu * c - nw * s, nu * s + nw * c, 0.0) for (u, w_, nu, nw) in LOT_COTES]
    r = ent_cherche(f'Venelle maison {k:03d}', cotes, 1 + k, 4.0, 6.0, lo - 0.2, hi + 1.0, ecrase=ecrase)
    if r is None: return False
    ent_pose(f'Venelle maison {k:03d}', r, 6.0, 1 + k); ENT_LOT[k] = (r[1], r[3]); TERRASSES.append((x, y, a, 14.0, 11.0, r[3])); terrasse(*TERRASSES[-1]); return True
ENT_ZTW = hz(615, 351)
ENT_ZK = hz(172, 298); ENT_ZL = hz(156, 592)
# Romain, 11 décembre, 0 h 52 – 0 h 53 : « à la droite du palais d'Elyra, une sorte d'abri qui est dans les airs » (le lavoir : il flottait de 2 à 5 m au-dessus de
# la pente douce) ; « l'enlève pas, fais en sorte de l'adapter un petit peu et comme ça, on mettra des jardins autour ». Il est posé sur une terrasse taillée dans la
# pente, plus grande que lui (11,6 m sur 9,6 m) : la place des jardins ; il descend un peu (jusqu'à 3 m) pour que son chemin rejoigne les autres (plus bas : LAVOIR).
# les bâtiments à part : (nom, les portes possibles (x, y, nx, ny, prime), sa marque sur la carte, longueur du palier de porte, largeur du chemin, hauteur de la porte)
SPEC = [('Atelier des golems : la grande horloge', [(556, 59, -1, 0, 0.0)], 2000, 6.0, 9.0, zh + 0.1), ('Thermes', [(70, 159.1, 1, 0, 0.0)], 2001, 6.0, 6.0, zt + 0.3), 
        ('Observatoire', [(509 + OBS_R * math.cos(t_), 184 + OBS_R * math.sin(t_), math.cos(t_), math.sin(t_), 0.0) for t_ in [math.radians(9 + 18 * k_) for k_ in range(20)]], 2003, 6.5, 9.0, zo + 0.3),
        ('Kiosque', [(172 + 10 * math.cos(t_), 298 + 10 * math.sin(t_), math.cos(t_), math.sin(t_), 0.0) for t_ in [k_ * math.pi / 4 for k_ in range(8)]], 2004, 3.0, 6.0, ENT_ZK + 0.5),
        ('Lavoir', [(156, 581, 0, -1, 0.0), (156, 604, 0, 1, 0.0), (139, 592.5, -1, 0, 0.0), (173, 592.5, 1, 0, 0.0)], 2005, 12.0, 6.0, None)]      # l'entrée du dédale (un trou dans le sol, au pied de la tour) n'est pas un bâtiment : pas de porte
if ENTREES:
    todo = [(float(np.hypot(PTS[:, 0] - L_[0], PTS[:, 1] - L_[1]).min()) - (80.0 if (k in COLLE_BAT or k in RUE) else 0.0), 0, k) for k, L_ in enumerate(LOTS) if L_[3] == 'maison']      # collées exprès (Romain) : servies d'abord
    todo += [(float(np.hypot(PTS[:, 0] - (b_[1] + b_[3]) / 2, PTS[:, 1] - (b_[2] + b_[4]) / 2).min()) - 60.0, 1, i_) for i_, b_ in enumerate(BATS)]
    todo += [(-100.0, 2, i_) for i_ in range(len(SPEC))]
    # Romain, 11 décembre, 0 h 46 : « la place de l'Étoile : la tour est un peu en dehors, je suis pas fan. J'aimerais bien que la tour ait un accès direct à la
    # place de l'Étoile. » La porte de la tour passe du côté de la place (à l'ouest), au niveau de la place, et une allée plate de 5 m les relie.
    ENT_TOUR = (599.2, 351.0, -1.0, 0.0, ze + 0.12)
    ent_pose('Allee de Tour des guetteurs', (0.0, 0, [(599.2, 351.0), (566.0, 354.5)], ENT_TOUR[4], ENT_TOUR[4], 5.0, 3.0), 14.0, 2002); ENT_SPEC['Tour des guetteurs'] = ENT_TOUR
    # et une porte au sud, au bout de la rue de la tour : un perron de 11 marches descend du socle jusqu'à l'arrêt e3, où commence la rue
    ent_pose('Allee de Tour des guetteurs, porte sud', (0.0, 0, [(615.0, 367.0), (615.0, 394.0)], ze + 0.12, ZS['e3'], 3.0, 3.0), 6.0, 2002); ENT_SPEC['Tour des guetteurs, porte sud'] = (615, 367, 0, 1, ze + 0.12)      # une grande allée (2,8 m, comme la voie sacrée) : 0 h 46, « reliée par des grands chemins […] le bâtiment principal de la place de l'Étoile »
    for _, quoi, k in sorted(todo):
        if quoi == 0:
            if LOTS[k][3] != 'maison': continue
            if k in RUE: ent_rue(k); continue
            if not ent_maison(k): ENT_SANS.append(k)
        elif quoi == 1:
            nom, x0, y0, x1, y1, pref = BATS[k]; lo, hi = ground_minmax((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0); serre = nom == 'Serre'
            if nom == 'Moulin':                # Romain, 3 h 43 : « la porte du moulin… tournée vers la serre, l'entrée est côté serre » : porte au sud-ouest, route droite jusqu'à l'arrêt c
                zd_ = max(hz(292.0, 376.0), 3.0); P_ = [(292.0, y1), SPX['c']]
                ent_pose('Allee de Moulin', (0.0, 0, P_, zd_, ZS['c'], 3.0, 3.0), 9.0, 1000 + k); ENT_BAT[nom] = ('s', 292.0, y1, zd_)
                TERRASSES.append(((x0 + x1) / 2, (y0 + y1) / 2, 0.0, (x1 - x0) / 2, (y1 - y0) / 2, zd_)); terrasse(*TERRASSES[-1])
                continue
            if serre and 'sr' in SPX:          # la porte est de la serre, au bout du pont du marché, dans son axe : le marché, le pont, l'arrêt sr et la porte sont sur une ligne
                ent_pose('Allee de Serre', (0.0, 0, [(x1, SPX['sr'][1]), SPX['sr']], LV['pserre'] + 0.15, ZS['sr'], 3.0, 3.0), 9.0, 1000 + k); ENT_BAT[nom] = ('e', x1, SPX['sr'][1], LV['pserre'] + 0.15)
                continue
            cotes = [(px, py) + COTES[sd] + (pr + (0.0 if pref in (None, sd) else 40.0), sd) for sd in 'nsoe' for (px, py, pr) in portes_bat(x0, y0, x1, y1, sd, not serre)]
            if nom == 'Grand laboratoire': cotes = [c_ for c_ in cotes if c_[5] == 'e'][:1]      # sa porte au milieu de sa façade est, sous l'arche du milieu
            r = ent_cherche('Allee de ' + nom, [c_[:5] for c_ in cotes], 1000 + k, 5.0 if serre else (16.0 if nom == 'Grand laboratoire' else 9.0), 9.0, lo - 0.2, hi + 1.2, zfix=(zs + 0.25) if serre else None, devmax=2.0)
            if r is None: print('PAS D ENTREE POUR', nom, ENT_POURQUOI['Allee de ' + nom]); continue
            ent_pose('Allee de ' + nom, r, 9.0, 1000 + k); ENT_BAT[nom] = (cotes[r[1]][5], cotes[r[1]][0], cotes[r[1]][1], r[3])
            if not serre: TERRASSES.append(((x0 + x1) / 2, (y0 + y1) / 2, 0.0, (x1 - x0) / 2, (y1 - y0) / 2, r[3])); terrasse(*TERRASSES[-1])
        else:
            nom, cotes, own, a_, W_, zf = SPEC[k]
            if nom == 'Thermes':           # la porte des thermes, côté est, reliée au côté gauche de la scène de l'amphithéâtre (Romain, 2 h 54)
                ent_pose('Allee de Thermes', (0.0, 0, [(70.0, 210.0), (109.0, 210.0)], LV['thermes'] + 0.3, za + 1.0, 3.0, 3.0), 6.0, own); ENT_SPEC[nom] = (70.0, 210.0, 1, 0, LV['thermes'] + 0.3)
                continue
            if nom == 'Lavoir': g_ = ENT_ZL; r = ent_cherche('Allee de ' + nom, cotes, own, a_, W_, g_ - 3.0, g_ + 0.3, cosmin=-0.3, ecrase='tout', chez_soi=25.0, cotemax=0.92, devmax=3.0)      # LAVOIR
            elif zf is None: g_ = hz(cotes[0][0], cotes[0][1]); r = ent_cherche('Allee de ' + nom, cotes, own, a_, W_, g_ - 0.1, g_ + 0.6, cosmin=-0.3, ecrase='tout', chez_soi=4.0, cotemax=0.92)
            else: r = ent_cherche('Allee de ' + nom, cotes, own, a_, W_, zf, zf, zfix=zf, cosmin=-0.3, cutmax=6.0, ecrase='tout', chez_soi=4.0, cotemax=0.92)
            if r is None: print('PAS D ENTREE POUR', nom, ENT_POURQUOI['Allee de ' + nom]); continue
            ent_pose('Allee de ' + nom, r, W_, own); ENT_SPEC[nom] = cotes[r[1]][:4] + (r[3],)
            if nom == 'Lavoir': ENT_ZL = r[3] - 0.25; TERRASSES.append((157.0, 592.5, 0.0, 29.0, 24.0, r[3])); terrasse(*TERRASSES[-1]); print('lavoir : pose a', round(ENT_ZL, 2), 'm (la pente :', round(g_, 2), ')')
    # deuxième tour : une maison qui n'a rien trouvé peut maintenant rejoindre la venelle d'une voisine
    for k in list(ENT_SANS):
        if LOTS[k][3] != 'maison': ENT_SANS.remove(k)
        elif ent_maison(k, ecrase='jardins'): ENT_SANS.remove(k)
    for k in ENT_SANS:                                   # pas d'entrée possible : la maison est retirée
        print('  sans entree', k, [round(v) for v in LOTS[k][:2]], ENT_POURQUOI[f'Venelle maison {k:03d}'])
        LOTS[k] = LOTS[k][:3] + ('retire',) + LOTS[k][4:]; LAB[LAB == 1 + k] = 0
    print('entrees : maisons reliees', len(ENT_LOT), '; maisons retirees (pas de chemin possible)', len(ENT_SANS), [(k, round(LOTS[k][0]), round(LOTS[k][1])) for k in ENT_SANS], '; grands batiments', sorted(ENT_BAT), sorted(ENT_SPEC))
    print('parcelles retirees parce qu un chemin d entree passe dessus :', ENT_ECRASES)
    print('venelles :', len(VENELLES), '; longueur moyenne', round(float(np.mean([v_['S'][-1] for v_ in VENELLES])) * SX, 1), 'm ; la plus longue', round(max(v_['S'][-1] for v_ in VENELLES) * SX, 1), 'm')
    # le sol sous les venelles, puis de nouveau sous les chemins et les paliers d'arrêt (ils passent avant)
    # le cratère : une cuvette ronde de 4,4 m de rayon et 6 m de creux, à fond plat, et un bourrelet de 1,4 m tout autour ; là où il n'y a ni escalier ni place
    dcr = np.hypot(GX - CRAT[0], GY - CRAT[1]) + (1e6 if CRATERE_ENLEVE else 0.0); libre_ = np.array([[not in_ge_zone(GX[j_, i_], GY[j_, i_], 2.0) and plat_top(GX[j_, i_], GY[j_, i_]) is None if dcr[j_, i_] < 34 else False for i_ in range(NX)] for j_ in range(NY)])
    CRAT_Z = float(np.median(Z[(dcr > 30) & (dcr < 36) & libre_])) if libre_.any() else 0.0
    forme = np.where(dcr < 8, -6.0, np.where(dcr < 22, -6.0 * (1 - ((dcr - 8) / 14) ** 2), 1.4 * np.clip(1 - np.abs(dcr - 26) / 5.0, 0, 1)))
    fond_ = np.clip((33 - dcr) / 4.0, 0, 1)                      # au bord, on rejoint le sol d'autour en douceur
    Z = np.where(libre_ & (dcr < 33), Z * (1 - fond_) + (CRAT_Z + forme) * fond_, Z)
    for t_ in TERRASSES: terrasse(*t_, dur=True)
    for sp in VENELLES: carve(sp, coeur=True)
    for p in PATHS:
        if p.get('regle'): carve(p, coeur=True)
    for k, (x, y) in SPX.items():
        if LIBRE[k]: Z = np.where((np.hypot(GX - x, GY - y) <= REG_STOP + 1.5) & (dc > 13.5), ZS[k] - 0.25 + (DGRID_ - ZOFF[k] if RECUL_PALAIS else 0.0), Z)
    for kind, q, t in PLAT:
        if kind == 'r': m = (GX >= q[0]) & (GX <= q[2]) & (GY >= q[1]) & (GY <= q[3])
        elif kind == 'd': m = np.hypot(GX - q[0], GY - q[1]) <= q[2]
        else: m = np.abs(GX - q[0]) + np.abs(GY - q[1]) <= q[2]
        Z = np.where(m, np.minimum(Z, t - 0.1), Z)
    Z = np.where(np.hypot(GX - PONT_ROND[0], GY - PONT_ROND[1]) <= PONT_ROND[2] + 0.5, np.minimum(Z, zp - 0.1), Z)
    PATHS += VENELLES; PTS = np.concatenate([p['pts'] for p in PATHS])
    # RUISSEAUX CREUSÉS : le lit de chaque ruisseau descend toujours (jamais ne remonte), 35 cm sous le sol ; sous un chemin, 1,3 m sous le chemin (un petit pont)
    ALLH = np.concatenate([p['h'] for p in PATHS])
    for S_ in D['streams']:
        pts_ = resample(S_, 1.0); lit = []; z_ = None
        for (x_, y_) in pts_:
            zt = hz(x_, y_) - 0.35; dp = np.hypot(PTS[:, 0] - x_, PTS[:, 1] - y_); i_ = int(dp.argmin())
            if dp[i_] < 8.0: zt = min(zt, ALLH[i_] - 1.3)
            if plat_top(x_, y_) is not None: zt = hz(x_, y_)
            z_ = zt if z_ is None else min(z_, zt); lit.append(max(z_, -0.6))
        i0 = max(0, int((pts_[:, 0].min() - 8 - X0) / ST)); i1 = min(NX - 1, int((pts_[:, 0].max() + 8 - X0) / ST) + 1); j0 = max(0, int((pts_[:, 1].min() - 8 - Y0) / ST)); j1 = min(NY - 1, int((pts_[:, 1].max() + 8 - Y0) / ST) + 1)
        gx = GX[j0:j1 + 1, i0:i1 + 1]; gy = GY[j0:j1 + 1, i0:i1 + 1]; dmin = np.full(gx.shape, 1e9); hb = np.zeros(gx.shape)
        for k_ in range(len(pts_)):
            d_ = np.hypot(gx - pts_[k_, 0], gy - pts_[k_, 1]); m_ = d_ < dmin; dmin[m_] = d_[m_]; hb[m_] = lit[k_]
        cur = Z[j0:j1 + 1, i0:i1 + 1]; w_ = np.clip(1 - (dmin - 2.8) / 2.6, 0, 1) * (dc[j0:j1 + 1, i0:i1 + 1] > 12.0)
        for jj in range(gx.shape[0]):
            for ii in range(gx.shape[1]):
                if w_[jj, ii] > 0 and (plat_top(gx[jj, ii], gy[jj, ii]) is not None or in_ge_zone(gx[jj, ii], gy[jj, ii], 1.0)): w_[jj, ii] = 0.0
        Z[j0:j1 + 1, i0:i1 + 1] = cur * (1 - w_) + np.minimum(cur, hb) * w_
    if GRAND_ESCALIER: ge_poser_terrain()
    json.dump(dict(lots=[[float(v) if not isinstance(v, str) else v for v in L_[:4]] for L_ in LOTS], bats=[list(b_[:5]) for b_ in BATS], portes={str(k): list(v) for k, v in ENT_LOT.items()},
                   ven=[dict(nom=v_['name'], P=v_['P'], pieces=[list(pc[:5]) for pc in v_['pieces']]) for v_ in VENELLES],
                   chemins=[dict(P=p['P'], pieces=[list(pc[:5]) for pc in p.get('pieces', [])]) for p in PATHS if not p.get('venelle')], cand=[list(map(float, c_)) for c_ in ENT_C]), open(HERE + '/entrees.json', 'w'))
print('niveaux : observatoire', round(zo, 2), 'hangar', round(zh, 2), 'thermes', round(zt, 2), 'tour', round(ENT_ZTW, 2), 'serre', round(zs, 2))
if os.environ.get('DUMP_JARDIN'):          # pour dessiner hors de Blender (allées du jardin, étals) : DUMP_JARDIN=<fichier> python3 build.py s'arrête ici
    np.savez(os.environ['DUMP_JARDIN'], Z=Z, LAB=LAB, STREAM_D=STREAM_D, dc=dc, MONT_D=MONT_D)
    json.dump(dict(paths=[dict(name=p['name'], P=[list(map(float, q)) for q in p['P']], w=float(p['w']), pts=p['pts'].tolist(), h=p['h'].tolist(), pieces=[list(pc[:5]) for pc in p.get('pieces', [])]) for p in PATHS],
                   lots=[[float(v) if not isinstance(v, str) else v for v in L_[:4]] for L_ in LOTS], bats=[list(b_[:5]) for b_ in BATS], streams=D['streams'], grid=[X0, Y0, ST, NX, NY],
                   zs={k: float(v) for k, v in ZS.items()}, spx={k: list(v) for k, v in SPX.items()}), open(os.environ['DUMP_JARDIN'] + '.json', 'w'))
    sys.exit(0)


# ---------- LES ALLÉES DU JARDIN — Romain, 11 décembre, 1 h 56 : « derrière le moulin, toute cette zone-là, enfin du moulin jusqu'à l'amphithéâtre, tout ça,
# c'est les jardins. Donc là, si tu peux faire des petits chemins secondaires, pas avec des escaliers, mais plus pour qu'on voit que c'est des chemins un
# petit peu qui se promènent dans le jardin. » Trois allées de gravier (1 m de large), sans une marche (12 % au plus), qui partent des chemins et y reviennent :
#   - du parc de la Lyre (arrêt pk) vers l'est, sur la grande terrasse puis le long du ruisseau, jusqu'au chemin a–m2 ;
#   - une boucle autour du parterre bas, depuis l'arrêt m2 (au nord du moulin, de l'autre côté du ruisseau) ;
#   - au sud du ruisseau : du chemin pk–wl2 jusqu'à la venelle de la maison voisine du moulin.
# Ce ne sont pas des chemins du trajet (pas d'arrêt) : c'est le jardin. Le sol est taillé sous chacune (pente douce, un petit talus de chaque côté).
def h_chemin(x, y, nom=None):
    best = (1e9, 0.0)
    for p_ in PATHS:
        if nom and p_['name'] != nom: continue
        d_ = np.hypot(p_['pts'][:, 0] - x, p_['pts'][:, 1] - y); i_ = int(d_.argmin())
        if d_[i_] < best[0]: best = (float(d_[i_]), float(p_['h'][i_]))
    return best[1]
def jardin_profil(pts, g, za, zb):
    t = np.array([hz(*q) for q in pts]); n = len(t); ds = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])) * SX
    k = 15; h = np.convolve(np.pad(t, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), mode='valid'); h[0] = za
    if zb is not None: h[-1] = zb
    lim = g * ds
    for it in range(200):                     # aller-retours : chaque point reste à moins de 12 % de son voisin, les deux bouts tenus
        h0_ = h.copy()
        for i in range(1, n if zb is None else n - 1): h[i] = min(max(h[i], h[i - 1] - lim[i - 1]), h[i - 1] + lim[i - 1])
        for i in range(n - 2, 0, -1): h[i] = min(max(h[i], h[i + 1] - lim[i]), h[i + 1] + lim[i])
        if np.abs(h - h0_).max() < 1e-5: break
    return t, h
JARDIN_VIAS = [('Allee du jardin : du parc de la Lyre au chemin du moulin', [(151, 307), (166, 316), (181, 318), (194, 314)], 'pk', None),
               ('Allee du jardin : la boucle du parterre bas', ([(291, 328), (276, 331), (268, 330), (264.5, 324), (267, 318), (281, 322), (289, 321)] if HORLOGE_EAU else      # (son bout : au pied
                                                               [(291, 328), (276, 331), (258, 332), (243, 330), (238, 323), (249, 318), (265, 320), (281, 322), (289, 321)]), 'm2', 'm2'),   # de l'escalier de l'horloge)
               ('Allee du jardin : au sud du ruisseau, jusqu au moulin', [(136, 338), (150, 346), (160, 358), (176, 362), (196, 352), (216, 350), (234, 356), (248, 366), (255, 380), (266.5, 386.5)], 'Allee pk-wl2', 'Venelle maison')]
JARDIN_ALLEES = []
if ENTREES:
    PD_ = np.full(GX.shape, 1e9)
    for p_ in PATHS:
        if p_['pts'][:, 0].min() > 330 or p_['pts'][:, 1].min() > 420 or p_['pts'][:, 1].max() < 270: continue
        PD_ = np.minimum(PD_, dist_poly([tuple(q) for q in p_['P']], GX, GY) - p_['w'] / 2)
    for nom, vias, da, db in JARDIN_VIAS:
        P = arrondi(vias, 3); pts = resample(P, 1.0)
        ends = []
        for (x_, y_), q_ in ((pts[0], da), (pts[-1], db)):
            if q_ is None: ends.append(None)                       # un bout d'allée dans le jardin, pas sur un chemin : sa hauteur suit l'allée
            elif q_ in ZS: ends.append(ZS[q_] - 0.18)
            else: ends.append(h_chemin(x_, y_, next((p_['name'] for p_ in PATHS if p_['name'].startswith(q_) and np.hypot(p_['pts'][:, 0] - x_, p_['pts'][:, 1] - y_).min() < 9), None)) - 0.18)
        t_, h_ = jardin_profil(pts, 0.12, ends[0], ends[1])
        i0 = max(0, int((pts[:, 0].min() - 20 - X0) / ST)); i1 = min(NX - 1, int((pts[:, 0].max() + 20 - X0) / ST) + 1)
        j0 = max(0, int((pts[:, 1].min() - 20 - Y0) / ST)); j1 = min(NY - 1, int((pts[:, 1].max() + 20 - Y0) / ST) + 1)
        gx = GX[j0:j1 + 1, i0:i1 + 1]; gy = GY[j0:j1 + 1, i0:i1 + 1]; dmin = np.full(gx.shape, 1e9); hh = np.zeros(gx.shape)
        for k_ in range(len(pts)):
            d_ = np.hypot(gx - pts[k_, 0], gy - pts[k_, 1]); m_ = d_ < dmin; dmin[m_] = d_[m_]; hh[m_] = h_[k_]
        cur = Z[j0:j1 + 1, i0:i1 + 1]; cible = hh - 0.04
        w_ = np.where(dmin <= 3.5, 1.0, np.clip(1 - (dmin - 3.5) / np.clip(3.0 + 4.0 * np.abs(cur - cible), 3.0, 14.0), 0, 1))
        w_ = w_ * (PD_[j0:j1 + 1, i0:i1 + 1] > 0.8) * (STREAM_D[j0:j1 + 1, i0:i1 + 1] > 3.0)
        Z[j0:j1 + 1, i0:i1 + 1] = cur * (1 - w_) + cible * w_
        JARDIN_ALLEES.append(dict(nom=nom, P=pts, h=h_))
        k_c = int(np.argmax(t_ - h_)); print('   (la plus forte taille en', [round(float(v)) for v in pts[k_c]], ')')
        print(nom, ':', round(len(pts) * SX, 1), 'm ; de', round(h_[0], 2), 'a', round(h_[-1], 2), 'm ; pente max', round(float(np.max(np.abs(np.diff(h_)) / (np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])) * SX + 1e-9))), 3),
              '; taille', round(float((t_ - h_).max()), 2), 'm, remblai', round(float((h_ - t_).max()), 2), 'm')

# les petites cascades de la fontaine de la scène jusqu'au lac : le sol est taillé en quatre marches sous les quatre bassins
CASC = []
(cx0, cy0), (cx1, cy1) = FONT_CASC; z_haut = LV['fontaine'] + 0.45; z_bas = pond_level - 0.25
for k_ in range(4):
    t_ = (k_ + 0.5) / 4.0; bx, by = cx0 + (cx1 - cx0) * t_, cy0 + (cy1 - cy0) * t_; bz = z_haut - (z_haut - z_bas) * (k_ + 1) / 4.0
    CASC.append((bx, by, bz))
    m_ = np.hypot(GX - bx, GY - by) < 4.2
    Z = np.where(m_, np.minimum(Z, bz - 0.35), Z)
    m2_ = (np.hypot(GX - bx, GY - by) < 7.5) & ~m_
    Z = np.where(m2_, np.minimum(Z, bz + 0.6), Z)

# ---------- LES GRANDS PARTERRES — Romain, 11 décembre, 9 h 54 – 9 h 57 : « c'est pas des jardinières, c'est des grands parterres » ; « je veux que ce soit
# comme sur l'image de référence… tes petites jardinières, il faudrait les agrandir… plus grandes » ; « là, ça fait vraiment créneau de château, et en plus elles
# se touchent pas forcément… il y en a plein, c'est pas très joli » ; « je préfère que tu modifies le sol plutôt que tu adaptes les jardinières… les gens, ils
# modifient leur terrain pour poser des grands parterres, plutôt que de construire des bacs qui s'adaptent au terrain » ; « les petits murets, tu regardes
# l'image de référence… des fois, c'est juste des petits trottoirs ».
# Ici, avant les terrasses, on décide où vont les parterres, les bornes à cristal et les étals des routes, et on TAILLE LE SOL dessous ; ils sont dessinés plus
# bas (« LES JARDINS PARTOUT »). La règle :
#   1. le long de chaque chemin et de chaque escalier, des deux côtés, de borne en borne : un grand parterre collé au chemin (à 8 cm), d'un seul tenant entre
#      deux bornes (4,2 m) ; les parterres se suivent, la borne entre les deux ; 1,8 m de profondeur (1,2 m ou 0,8 m là où il n'y a pas la place) ;
#   2. le sol est taillé sous le parterre, au niveau du chemin : le parterre suit le chemin (à plat le long d'un palier, en pente régulière le long d'une
#      volée : jamais en marches) ; derrière, si le sol est plus bas, le bord descend jusqu'à lui en petit muret ; s'il est plus haut, un talus ;
#   3. rien sur un pont, une place, ni là où il faudrait creuser ou remblayer plus de 1,5 m ;
#   4. le bord : un petit trottoir de marbre (16 cm de large, 10 cm au-dessus du chemin), un petit pilier aux coins (pas là où il y a une borne) ;
#   5. contre les façades des maisons et des grands bâtiments (pas sous une colonnade, un portique) : un parterre de 1,2 m, à plat, à la hauteur de la maison,
#      bordé d'un petit muret (40 cm) avec un pilier aux coins ; il fait le tour de la maison, il s'arrête aux portes, aux chemins, aux voisins ;
#   6. un étal des routes de temps en temps, entre deux bornes, à la place d'un parterre (pas plus d'un tous les 10 m de chaque côté), là où le chemin ne
#      monte pas de plus de 80 cm sur 2 m ;
#   7. rien dans ce que voit l'image des combats, avec une bonne marge (x 200 à 470, y > 470).
GRANDS_PARTERRES = True
PRT_DS, PRT_DF = (9.0, 6.0, 4.0), 6.0     # profondeur d'un parterre le long d'un chemin (la plus grande qui tient), contre une façade (unités)
PARTERRES = []; BORNES_PREVUES = []; ETALS_PREVUS = []; MAISON_SGN = {}; BAT_COTE_PREVU = {}
JARDIN_REPERES = [("l'arbre de la Fonderie", 276, 101), ("l'arbre de l'Amphitheatre", 216, 181), ("l'arbre de l'Observatoire", 483, 130),
                  ("l'arbre du Parc", 113, 329), ("l'arbre du Moulin", 297, 293), ("l'arbre du Canal", 438, 319), ("l'arbre de l'Etoile", 494, 418),
                  ("l'arbre de la Serre", 170, 543)]
# le côté de la colonnade de chaque maison (comme au moment de la dessiner, plus bas, mais AVANT de tailler le sol : la maison la garde)
for k_, L_ in enumerate(LOTS):
    if L_[3] != 'maison': continue
    x, y, a = L_[0], L_[1], L_[2]; rr_ = random.Random(k_ * 97 + 13); rr_.choice([3.2, 3.6, 4.0, 4.6, 5.2]); vv_ = rr_.random()
    if 0.34 <= vv_ < 0.60: rr_.random()
    elif 0.60 <= vv_ < 0.80: rr_.choice([-1, 1]); rr_.choice([-1, 1])
    ent_ = ENT_LOT.get(k_); seule_ = sum(1 for q in BLOC.values() if q == BLOC.get(k_)) <= 1
    if not (rr_.random() < 0.62 and (seule_ or (ent_ and ent_[0] in (0, 1)))): MAISON_SGN[k_] = 0; continue
    c_, s_ = math.cos(a), math.sin(a); sg_ = 1 if hz(x - 15 * s_, y + 15 * c_) <= hz(x + 15 * s_, y - 15 * c_) else -1
    if ent_ and ent_[0] in (0, 1): sg_ = 1 if ent_[0] == 0 else -1
    MAISON_SGN[k_] = sg_
for bb_ in BATS:                                                          # le côté du portique de chaque grand bâtiment (comme building(), plus bas)
    nom_b, x0, y0, x1, y1 = bb_[:5]; e_ = ENT_BAT.get(nom_b)
    if e_: BAT_COTE_PREVU[nom_b] = e_[0]
    elif len(bb_) > 5 and bb_[5]: BAT_COTE_PREVU[nom_b] = bb_[5]
    else:
        mids_ = {'n': ((x0 + x1) / 2, y0 - 8), 's': ((x0 + x1) / 2, y1 + 8), 'o': (x0 - 8, (y0 + y1) / 2), 'e': (x1 + 8, (y0 + y1) / 2)}
        BAT_COTE_PREVU[nom_b] = min(mids_, key=lambda q: float(np.hypot(STOPS[:, 0] - mids_[q][0], STOPS[:, 1] - mids_[q][1]).min()))
if GRANDS_PARTERRES:
    from scipy import ndimage as ndi_
    PFW, PFH = 681, 701
    PFX, PFY = np.meshgrid(np.arange(PFW, dtype=float), np.arange(PFH, dtype=float))
    LABp = LAB[:PFH, :PFW]
    def pfen(P, m):
        P = np.asarray(P, float); x0 = max(0, int(P[:, 0].min() - m)); x1 = min(PFW, int(P[:, 0].max() + m) + 1)
        y0 = max(0, int(P[:, 1].min() - m)); y1 = min(PFH, int(P[:, 1].max() + m) + 1)
        return (slice(y0, y1), slice(x0, x1)) if x1 > x0 and y1 > y0 else None
    PCHEM = np.full(PFX.shape, 1e9)                                       # distance au bord du chemin le plus proche
    for p_ in PATHS:
        sl_ = pfen(p_['P'], p_['w'] / 2 + 30)
        if sl_: PCHEM[sl_] = np.minimum(PCHEM[sl_], dist_poly([tuple(q) for q in p_['P']], PFX[sl_], PFY[sl_]) - p_['w'] / 2)
    POCC = (LABp == -1) | ndi_.binary_dilation(LABp >= 1000, iterations=1) | (PCHEM < 0.3)
    for S_ in D['streams']:
        sl_ = pfen(S_, 6)
        if sl_: POCC[sl_] |= dist_poly(S_, PFX[sl_], PFY[sl_]) < 4.5
    for a_ in JARDIN_ALLEES:
        sl_ = pfen(a_['P'], 5)
        if sl_: POCC[sl_] |= dist_poly([tuple(q) for q in a_['P'][::2]], PFX[sl_], PFY[sl_]) < 3.2
    for (nom_, x, y) in JARDIN_REPERES: POCC |= np.hypot(PFX - x, PFY - y) < 6.5
    COLM_ = np.zeros(PFX.shape, bool)
    for k_, L_ in enumerate(LOTS):
        if L_[3] == 'retire': continue
        c_, s_ = math.cos(L_[2]), math.sin(L_[2]); u = (PFX - L_[0]) * c_ + (PFY - L_[1]) * s_; w_ = -(PFX - L_[0]) * s_ + (PFY - L_[1]) * c_
        POCC |= (np.abs(u) < 14.5) & (np.abs(w_) < 11.5)
        sg_ = MAISON_SGN.get(k_)
        if sg_: COLM_ |= (np.abs(u) < 13.5) & (w_ * sg_ > 10.5) & (w_ * sg_ < 14.9)          # sous la colonnade (jusqu'aux colonnes)
    for bb_ in BATS:
        x0, y0, x1, y1 = bb_[1:5]; m_ = {'n': (0, 7.5, 0, 0), 's': (0, 0, 0, 7.5), 'o': (7.5, 0, 0, 0), 'e': (0, 0, 7.5, 0)}.get(BAT_COTE_PREVU.get(bb_[0]), (0, 0, 0, 0))
        POCC |= (PFX > x0 - 0.5 - m_[0]) & (PFX < x1 + 0.5 + m_[2]) & (PFY > y0 - 0.5 - m_[1]) & (PFY < y1 + 0.5 + m_[3])
    ci_ = np.clip(np.round((PFX - X0) / ST).astype(int), 0, NX - 1); cj_ = np.clip(np.round((PFY - Y0) / ST).astype(int), 0, NY - 1)
    POCC |= (MONT_D[cj_, ci_] > 0) | (CAVE_D[cj_, ci_] > 0) | gr_dans(PFX, PFY) | (dc[cj_, ci_] < 14.5)
    POCC |= (PFX > 200) & (PFX < 470) & (PFY > 470)                      # ce que voit l image des combats, avec une bonne marge (les ombres) : on n y touche pas
    POCC |= (PFX < 4) | (PFY < 4) | (PFX > PFW - 5) | (PFY > PFH - 5)
    DECO_ZONE = np.zeros(PFX.shape, bool)                                 # le grand bassin du parc et la pointe des deux ruisseaux : réservés à leurs décors
    if BASSIN_LUXE: DECO_ZONE |= np.hypot((PFX - BP_C[0]) / (BP_A + 10.0), (PFY - BP_C[1]) / (BP_B + 10.0)) < 1.0
    if POINTE: DECO_ZONE |= (PFX > 300) & (PFX < 336) & (PFY > 316) & (PFY < 352)
    if LAC_ELYRA:
        DECO_ZONE |= in_poly(LAC_P, PFX, PFY) | (dist_poly(LAC_P + [LAC_P[0]], PFX, PFY) < 9.0) | (dist_poly(LAC_CANAL, PFX, PFY) < 11.0)
    if MAISON_RONDE:                                                     # (et, du côté arrondi, jusqu'au bas de la pente : plus les anciennes terrasses en arc)
        th_p_ = np.degrees(np.arctan2(PFY - MR_C[1], PFX - MR_C[0])) % 360.0; rr_p_ = np.hypot(PFX - MR_C[0], PFY - MR_C[1])
        DECO_ZONE |= (rr_p_ < 50.0) | ((th_p_ >= MR_SECT[0] - 4) & (th_p_ <= MR_SECT[1] + 4) & (rr_p_ < 74.0) & (PFX >= 428.0)) | mr_terrasse(PFX, PFY)
    if BALCONS_MARCHE: DECO_ZONE |= ((PFX > 398) & (PFX < 430) & (PFY > 394) & (PFY < 434)) | ((PFX > 398) & (PFX < 444) & (PFY > 446) & (PFY < 470))
    if ARCADES_MAISON101: DECO_ZONE |= (PFX > 432) & (PFX < 449) & (PFY > 377) & (PFY < 435)
    if HORLOGE_EAU:                                                      # l'horloge, ses roues, son perron et son escalier
        DECO_ZONE |= ((PFX > HE_X0 - 3) & (PFX < HE_X1 + 4) & (PFY > 289) & (PFY < 341)) | ((PFX > HE_X1) & (PFX < HE_ESC[0] + HE_ESC[3] * 1.5 + 3) & (PFY > HE_ESC[1] - 3) & (PFY < HE_ESC[2] + 3))
        DECO_ZONE |= ((PFX > 220) & (PFX < 240) & (((PFY > 281) & (PFY < 292)) | ((PFY > 337) & (PFY < 349))))
    DECO_ZONE |= dist_poly([(404.0, 321.0), (430.0, 298.0)], PFX, PFY) < 5.5           # le chemin de la citerne
    if JARDIN_THERMES: DECO_ZONE |= (PFX > JT_X0 - 4) & (PFX < JT_X1 + 6) & (PFY > JT_Y0 - 4) & (PFY < JT_Y1 + 12)
    POCC |= DECO_ZONE
    PNOLEV = POCC.copy()                                                  # là où on ne taille jamais le sol (même pas le talus)
    POCC |= COLM_                                                         # sous une colonnade : pas de parterre, mais le sol y est mis à plat (« porche »)
    PZONE = np.zeros(PFX.shape, bool)                                     # les parterres et leurs abords (pour les terrasses, le reste du jardin)
    ZPF = ndi_.map_coordinates(Z, [(PFY - Y0) / ST, (PFX - X0) / ST], order=1, mode='nearest')
    def pocc(x, y):
        i, j = int(round(x)), int(round(y))
        return True if not (0 <= i < PFW and 0 <= j < PFH) else bool(POCC[j, i])
    def zpf(x, y):
        i, j = min(max(int(round(x)), 0), PFW - 1), min(max(int(round(y)), 0), PFH - 1); return float(ZPF[j, i])
    def p_rect(cx, cy, ang, hw, hd):
        r = math.hypot(hw, hd) + 1; i0, i1, j0, j1 = max(0, int(cx - r)), min(PFW, int(cx + r) + 2), max(0, int(cy - r)), min(PFH, int(cy + r) + 2)
        c_, s_ = math.cos(ang), math.sin(ang); gx_, gy_ = PFX[j0:j1, i0:i1] - cx, PFY[j0:j1, i0:i1] - cy
        return (slice(j0, j1), slice(i0, i1)), (np.abs(gx_ * c_ + gy_ * s_) <= hw) & (np.abs(-gx_ * s_ + gy_ * c_) <= hd)
    def p_prendre(cx, cy, ang, hw, hd, zone=2.5):
        sl_, m_ = p_rect(cx, cy, ang, hw + 1.0, hd + 1.0); POCC[sl_] |= m_
        sl_, m_ = p_rect(cx, cy, ang, hw + zone, hd + zone); PZONE[sl_] |= m_
    # 1. les bornes, de chaque côté, tous les 5 m (comme avant), et les parterres de borne en borne
    PRT_R = dict(pont_place=0, pris=0, raide=0, court=0)
    for ip_, p_ in enumerate(PATHS):
        if not p_.get('regle') or p_.get('roche') or 'pieces' not in p_: continue
        pts, hh, W = p_['pts'], p_['h'], p_['w']
        S1 = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])))]); L1 = S1[-1]
        if L1 < 8: continue
        Lp = p_['S'][-1]
        sauf_b = [(pc[1], pc[2]) for pc in p_['pieces'] if pc[0] in ('pont', 'place')]
        evite_ = [(pc[1], pc[2]) for pc in p_['pieces'] if pc[0] in ('pont', 'place', 'ext')]
        coudes_ = sorted({pc[k] * L1 / Lp for pc in p_['pieces'] for k in (1, 2)})          # là où le chemin change de pente (bas et haut des volées)
        ss_ = np.arange(0.0, L1 + 1e-6, 1.0); bx = np.interp(ss_, S1, pts[:, 0]); by = np.interp(ss_, S1, pts[:, 1]); bh = np.interp(ss_, S1, hh)
        tx = np.gradient(bx); ty = np.gradient(by); tn = np.hypot(tx, ty) + 1e-9; tx = tx / tn; ty = ty / tn
        def hS(s): return float(np.interp(s, S1, hh))
        for cote in (-1, 1):
            # les bornes de ce côté
            bs_ = []
            for s0 in np.arange(12.5, L1 - 6.0, 25.0):
                if any(a0 - 2.0 <= s0 * Lp / L1 <= a1 + 2.0 for a0, a1 in sauf_b): continue
                i_ = int(round(s0)); x, y = bx[i_] - ty[i_] * (W / 2 + 2.4) * cote, by[i_] + tx[i_] * (W / 2 + 2.4) * cote
                if pocc(x, y) or any(pocc(x + dx_, y + dy_) for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1))): continue
                if any(math.hypot(x - q[0], y - q[1]) < 12.0 for q in BORNES_PREVUES): continue
                BORNES_PREVUES.append((x, y, ip_, s0, hS(s0), math.atan2(ty[i_], tx[i_]))); bs_.append(s0)
            # les cases libres le long du chemin : la plus grande profondeur libre (1,8 m, 1,2 m ou 0,8 m), le sol à moins de 1,5 m
            dep = np.zeros(len(ss_))
            for i in range(len(ss_)):
                s = ss_[i]
                if s < 6.0 or s > L1 - 6.0: continue
                if any(a0 - 1.2 <= s * Lp / L1 <= a1 + 1.2 for a0, a1 in evite_): PRT_R['pont_place'] += 1; continue
                if any(abs(s - q) < 1.8 for q in bs_): continue
                g_ = bh[i] - 0.12
                for D_ in PRT_DS:
                    pr_ = [(bx[i] - ty[i] * d_ * cote, by[i] + tx[i] * d_ * cote) for d_ in (W / 2 + 1.2, W / 2 + 0.4 + D_ / 2, W / 2 + D_ - 0.4)]          # (pas trop près du bord : la grille est à 1 unité)
                    if any(pocc(a, b) for a, b in pr_) or max(abs(zpf(a, b) - g_) for a, b in pr_) > 1.5: continue
                    dep[i] = D_; break
                if not dep[i]: PRT_R['pris'] += 1
            ok = dep >= PRT_DS[0]
            # les étals : de temps en temps, entre deux bornes, à la place d'un parterre, là où le chemin est presque plat ; un tous les 10 m au plus de chaque
            # côté, en quinconce (d'un côté les intervalles pairs, de l'autre les impairs)
            if not p_.get('venelle'):
                dernier_ = -1e9
                for kb_, (sa_, sb_) in enumerate(zip(bs_[:-1], bs_[1:])):
                    if sb_ - sa_ > 26.0: continue
                    sm_ = (sa_ + sb_) / 2; im_ = int(round(sm_))
                    if sm_ - dernier_ < 50.0 or not (dep[max(0, im_ - 6):im_ + 7] >= PRT_DS[1]).all() or abs(hS(sm_ + 5) - hS(sm_ - 5)) > 0.8: continue          # (le long d une volée : l étal est sur un petit palier, à la hauteur du milieu)
                    ang = math.atan2(ty[im_], tx[im_]); off = W / 2 + 3.6; x, y = bx[im_] - ty[im_] * off * cote, by[im_] + tx[im_] * off * cote
                    sl_, m_ = p_rect(x, y, ang, 4.4, 3.4)
                    if bool((POCC[sl_] & m_).any()): continue
                    g_ = hS(sm_) - 0.12; ETALS_PREVUS.append((x, y, ang, cote, g_)); PARTERRES.append(dict(sorte='etal', x=x, y=y, ang=ang, L=10.0, D=7.4, us=[-5.0, 5.0], gs=[g_, g_]))
                    p_prendre(x, y, ang, 5.0, 3.7); dep[max(0, int(sa_ + 1.8)):int(sb_ - 1.8) + 1] = 0; dernier_ = sm_
            # les parterres : chaque bout libre, coupé aux bornes, aux tournants (11°), à 26 unités au plus
            i = 0; n_ = len(dep)
            while i < n_:
                if not dep[i]: i += 1; continue
                j = i; D_ = dep[i]
                while j + 1 < n_ and dep[j + 1] == D_ and abs(math.atan2(ty[j + 1], tx[j + 1]) - math.atan2(ty[i], tx[i])) < 0.2 and ss_[j + 1] - ss_[i] <= 26.0: j += 1
                sa_, sb_ = ss_[i] - 0.4, ss_[j] + 0.4; L_ = sb_ - sa_
                if L_ >= 8.0:
                    vc_ = W / 2 + 0.4 + D_ / 2
                    xa, ya = np.interp(sa_, ss_, bx) - np.interp(sa_, ss_, ty) * vc_ * cote, np.interp(sa_, ss_, by) + np.interp(sa_, ss_, tx) * vc_ * cote
                    xb, yb = np.interp(sb_, ss_, bx) - np.interp(sb_, ss_, ty) * vc_ * cote, np.interp(sb_, ss_, by) + np.interp(sb_, ss_, tx) * vc_ * cote
                    ang = math.atan2(yb - ya, xb - xa); Lc_ = math.hypot(xb - xa, yb - ya)
                    borne_a = any(abs(ss_[i] - 1.8 - q) < 1.0 for q in bs_); borne_b = any(abs(ss_[j] + 1.8 - q) < 1.0 for q in bs_)
                    bps_ = [sa_] + [q for q in coudes_ if sa_ + 0.3 < q < sb_ - 0.3] + [sb_]          # le parterre suit le chemin : à plat le long d'un palier, en pente le long d'une volée
                    us_ = [(b_ - (sa_ + sb_) / 2) * Lc_ / L_ for b_ in bps_]; gs_ = [hS(b_) - 0.12 for b_ in bps_]
                    PARTERRES.append(dict(sorte='chemin', x=(xa + xb) / 2, y=(ya + yb) / 2, ang=ang, L=Lc_, D=D_, us=us_, gs=gs_,
                                          coul=ip_ * 2 + (cote > 0), borne=(borne_a, borne_b), cote=cote))
                    p_prendre((xa + xb) / 2, (ya + yb) / 2, ang, Lc_ / 2, D_ / 2)
                else: PRT_R['court'] += 1
                i = j + 1
    n_pch = sum(1 for q in PARTERRES if q['sorte'] == 'chemin')
    LG_ = {}
    for p_ in PATHS:
        if not p_.get('regle') or p_.get('roche') or 'pieces' not in p_: continue
        for pc in p_['pieces']: LG_[pc[0]] = LG_.get(pc[0], 0.0) + (pc[2] - pc[1])
    print('   longueur des chemins par sorte (unites) :', {k: int(v) for k, v in LG_.items()})
    # 2. contre les façades : un parterre à plat, à la hauteur de la maison, qui en fait le tour
    def facade(cx, cy, ang, L, off, g, coul, PRT_DF=PRT_DF):
        """une façade : la bande de PRT_DF devant elle (de -L/2 à L/2 le long, de off à off + PRT_DF devant), découpée là où c'est pris"""
        c_, s_ = math.cos(ang), math.sin(ang); nx_, ny_ = -s_, c_
        uu_ = np.arange(-L / 2 + 0.5, L / 2 - 0.49, 1.0); ok_ = np.zeros(len(uu_), bool)
        for i, u in enumerate(uu_):
            pr_ = [(cx + u * c_ + v * nx_, cy + u * s_ + v * ny_) for v in (off + 1.0, off + PRT_DF / 2, off + PRT_DF - 0.6)]
            if any(pocc(a, b) for a, b in pr_): continue
            if max(abs(zpf(a, b) - g) for a, b in pr_) > 1.5: continue
            ok_[i] = True
        i = 0
        while i < len(ok_):
            if not ok_[i]: i += 1; continue
            j = i
            while j + 1 < len(ok_) and ok_[j + 1]: j += 1
            if j - i + 1 >= 6:
                um_ = (uu_[i] + uu_[j]) / 2; Lr_ = uu_[j] - uu_[i] + 1.0; vm_ = off + PRT_DF / 2
                x, y = cx + um_ * c_ + vm_ * nx_, cy + um_ * s_ + vm_ * ny_
                PARTERRES.append(dict(sorte='facade', x=x, y=y, ang=ang, L=Lr_, D=PRT_DF, us=[-Lr_ / 2, Lr_ / 2], gs=[g, g], coul=coul)); p_prendre(x, y, ang, Lr_ / 2, PRT_DF / 2)
            i = j + 1
    TER_Z = {(round(t_[0], 1), round(t_[1], 1)): t_[5] for t_ in TERRASSES}
    for k_, L_ in enumerate(LOTS):
        if L_[3] != 'maison': continue
        x, y, a = L_[0], L_[1], L_[2]; zr_ = TER_Z.get((round(x, 1), round(y, 1)))
        if zr_ is None: continue
        g_ = zr_ - 0.25; sg_ = MAISON_SGN.get(k_, 0); c_, s_ = math.cos(a), math.sin(a)
        if sg_:                                                          # Romain, 11 décembre, 10 h 41 : devant les maisons derrière l'amphithéâtre, « le relief
            #   qui passe devant la maison… tu me répares et tu me mets des parterres à la place » : sous la colonnade, le sol est mis à plat à la hauteur de la
            #   maison (« porche ») ; devant les colonnes, des parterres (1,2 m, ou moins s'il n'y a pas la place), coupés par le chemin de la porte
            cx_, cy_ = x - sg_ * 14.0 * s_, y + sg_ * 14.0 * c_                # (de la façade à 1,2 m devant les colonnes)
            PARTERRES.append(dict(sorte='porche', x=cx_, y=cy_, ang=a, L=28.0, D=6.0, us=[-14.0, 14.0], gs=[g_, g_]))
            fx, fy = x - sg_ * 11.0 * s_, y + sg_ * 11.0 * c_
            for D_ in (6.0, 4.0, 3.0): facade(fx, fy, a if sg_ > 0 else a + math.pi, 28.0 + 2 * (0.3 + PRT_DF), 3.9, g_, 302 + k_, D_)
        for (wsg_, ) in ((1,), (-1,)):                                   # les deux grands côtés (le parterre fait le coin)
            if sg_ and wsg_ == sg_: continue
            fx, fy = x - wsg_ * 11.0 * s_, y + wsg_ * 11.0 * c_
            facade(fx, fy, a if wsg_ > 0 else a + math.pi, 28.0 + 2 * (0.3 + PRT_DF), 0.3, g_, 300 + k_)
        for usg_ in (1, -1):                                             # les deux petits côtés
            fx, fy = x + usg_ * 14.0 * c_, y + usg_ * 14.0 * s_
            facade(fx, fy, a + (-math.pi / 2 if usg_ > 0 else math.pi / 2), 22.0, 0.3, g_, 301 + k_)
    for ib_, bb_ in enumerate(BATS):
        nom_b, x0, y0, x1, y1 = bb_[:5]; e_ = ENT_BAT.get(nom_b)
        if nom_b == 'Serre' or not e_: continue
        g_ = e_[3] - 0.25; cote_ = BAT_COTE_PREVU.get(nom_b); ext_ = 2 * (0.3 + PRT_DF)
        for (cs_, fx, fy, ang_, L_) in (('n', (x0 + x1) / 2, y0, math.pi, x1 - x0 + ext_), ('s', (x0 + x1) / 2, y1, 0.0, x1 - x0 + ext_),
                                        ('o', x0, (y0 + y1) / 2, math.pi / 2, y1 - y0), ('e', x1, (y0 + y1) / 2, -math.pi / 2, y1 - y0)):
            if cs_ == cote_: continue
            facade(fx, fy, ang_, L_, 0.3, g_, 500 + ib_)
    n_pfa = sum(1 for q in PARTERRES if q['sorte'] == 'facade')
    # 3. le sol taillé sous chaque parterre (et chaque étal) : à son niveau sous lui et 30 cm autour, puis un talus jusqu'au sol d'avant
    gfi_ = np.clip(np.round(GX).astype(int), 0, PFW - 1); gfj_ = np.clip(np.round(GY).astype(int), 0, PFH - 1)
    NOLEV_G = np.where((GX >= 0) & (GX < PFW) & (GY >= 0) & (GY < PFH), PNOLEV[gfj_, gfi_], True)
    FIXE_G = np.zeros(GX.shape, bool)                                     # déjà mis au niveau d'un parterre : un autre ne le touche plus
    n_tail_ = 0
    for q in PARTERRES:
        L_, D_ = q['L'], q['D']; r_ = math.hypot(L_, D_) / 2 + 14
        i0, i1 = max(0, int((q['x'] - r_ - X0) / ST)), min(NX - 1, int((q['x'] + r_ - X0) / ST) + 1)
        j0, j1 = max(0, int((q['y'] - r_ - Y0) / ST)), min(NY - 1, int((q['y'] + r_ - Y0) / ST) + 1)
        gx_, gy_ = GX[j0:j1 + 1, i0:i1 + 1] - q['x'], GY[j0:j1 + 1, i0:i1 + 1] - q['y']; c_, s_ = math.cos(q['ang']), math.sin(q['ang'])
        u_ = gx_ * c_ + gy_ * s_; v_ = -gx_ * s_ + gy_ * c_
        cible = np.interp(u_, q['us'], q['gs'])
        d_ = np.hypot(np.maximum(np.abs(u_) - L_ / 2 - 1.5, 0), np.maximum(np.abs(v_) - D_ / 2 - 1.5, 0))
        cur = Z[j0:j1 + 1, i0:i1 + 1]; F_ = np.clip(3.0 + 3.0 * np.abs(cur - cible), 3.0, 10.0)
        w_ = np.clip(1 - d_ / F_, 0, 1) * ~NOLEV_G[j0:j1 + 1, i0:i1 + 1] * ~FIXE_G[j0:j1 + 1, i0:i1 + 1]
        if q['sorte'] in ('chemin', 'facade'):                            # derrière le parterre, si le sol est plus bas : on n'y touche pas, c'est un muret qui le tient
            vdos_ = v_ * (q['cote'] if q['sorte'] == 'chemin' else 1.0)
            w_ = np.where((vdos_ > D_ / 2 + 0.3) & (cur < cible - 0.05), 0.0, w_)
        Z[j0:j1 + 1, i0:i1 + 1] = cur * (1 - w_) + cible * w_
        FIXE_G[j0:j1 + 1, i0:i1 + 1] |= (np.abs(u_) <= L_ / 2 + 0.5) & (np.abs(v_) <= D_ / 2 + 0.5) & (w_ > 0.99); n_tail_ += int((w_ > 0.99).sum())
    if os.environ.get('DUMP_PARTERRES'): json.dump([{k: (v if not isinstance(v, (np.floating, np.integer)) else float(v)) for k, v in q.items()} for q in PARTERRES], open(os.environ['DUMP_PARTERRES'], 'w'), default=float)
    print('les grands parterres :', n_pch, 'le long des chemins,', n_pfa, 'contre les facades,', len(ETALS_PREVUS), 'etals,', len(BORNES_PREVUES), 'bornes ;',
          int(n_tail_ * (ST * SX) ** 2), 'm2 de sol mis a niveau ; refus (cases) :', PRT_R)

# ---------- LES TERRASSES — Romain, 11 décembre, à la voix (8 h 19 – 8 h 22) : « on va faire des trucs un peu plus ambitieux » : structurer toutes les zones vides
# en terrasses avec des petits murets, et y mettre « des petits ronds de toutes les couleurs pour dire qu'il y a des fleurs » ; « pour pas que tu mettes des
# terrasses n'importe comment, n'importe où, peut-être qu'il faut établir quelques règles » ; puis : « OK, vas-y, fais avec ces règles, on verra bien ». Les règles :
#   1. des terrasses à niveau, qui suivent la pente ;
#   2. environ 1 m de haut entre deux (TER_PAS), au moins 2 à 3 m de profondeur (TER_PROF : 2 m ; TER_SEG : 3,2 m le long du chemin, au plus) ;
#   3. des murets tous pareils, alignés sur le chemin (ou les maisons) ;
#   4. jamais en travers d'un chemin ou d'une porte (rien sur les chemins, les places, les maisons et leur devant, l'eau) ;
#   5. les fleurs en bandes, une couleur par terrasse (TER_COULEURS), pas au hasard ;
#   6. pas de terrasses sur les pentes trop raides : elles restent des jardins en espalier.
# Comment : chaque bout de terrain libre appartient au chemin le plus proche ; on le découpe en bandes parallèles à ce chemin (TER_PROF de profondeur : les
# murets sont donc parallèles au chemin), et chaque bande en tronçons le long du chemin (un nouveau tronçon chaque fois que le chemin a monté de TER_PAS, au plus
# TER_SEG de long : les murets en travers sont donc perpendiculaires au chemin). Chaque case est mise à niveau, à un nombre entier de TER_PAS (les terrasses
# voisines sont au même niveau, ou à 1 m l'une de l'autre). Une case où il faudrait creuser ou remblayer de plus de 1,3 m est trop raide : on n'y touche pas.
# Ici, le sol est taillé (Z) ; les murets et les fleurs sont posés plus bas, dans « LES JARDINS PARTOUT ». Pas de terrasses dans le jardin du moulin (ses allées,
# ses arbres) ni dans ce que voit l'image des combats.
TERRASSES_PARTOUT = True
TER_PAS, TER_PROF, TER_SEG = 1.0, 10.0, 16.0
JARDIN_ZONE = (95, 205, 302, 398)                 # le jardin du moulin, du moulin à l'amphithéâtre
if TERRASSES_PARTOUT:
    from scipy import ndimage as ndi_
    TFW, TFH = 681, 701
    TFX, TFY = np.meshgrid(np.arange(TFW, dtype=float), np.arange(TFH, dtype=float))
    LABf = LAB[:TFH, :TFW]
    TOCC = (LABf == -1) | ndi_.binary_dilation(LABf >= 1000, iterations=7)
    for L_ in LOTS:
        if L_[3] == 'retire': continue
        x, y, a = L_[0], L_[1], L_[2]; c, s_ = math.cos(a), math.sin(a); u = (TFX - x) * c + (TFY - y) * s_; w_ = -(TFX - x) * s_ + (TFY - y) * c
        TOCC |= (np.abs(u) < 16.0) & (np.abs(w_) < 16.0)
    def tfen(P, m):
        P = np.asarray(P, float); x0 = max(0, int(P[:, 0].min() - m)); x1 = min(TFW, int(P[:, 0].max() + m) + 1)
        y0 = max(0, int(P[:, 1].min() - m)); y1 = min(TFH, int(P[:, 1].max() + m) + 1)
        return (slice(y0, y1), slice(x0, x1)) if x1 > x0 and y1 > y0 else None
    for p_ in PATHS:
        sl_ = tfen(p_['P'], p_['w'] / 2 + 4)
        if sl_: TOCC[sl_] |= dist_poly([tuple(q) for q in p_['P']], TFX[sl_], TFY[sl_]) < p_['w'] / 2 + 4.8          # le chemin et ses jardinières
    for a_ in JARDIN_ALLEES:
        sl_ = tfen(a_['P'], 6)
        if sl_: TOCC[sl_] |= dist_poly([tuple(q) for q in a_['P'][::3]], TFX[sl_], TFY[sl_]) < 5.0
    for S_ in D['streams']:
        sl_ = tfen(S_, 7)
        if sl_: TOCC[sl_] |= dist_poly(S_, TFX[sl_], TFY[sl_]) < 6.0
    ci_ = np.clip(np.round((TFX - X0) / ST).astype(int), 0, NX - 1); cj_ = np.clip(np.round((TFY - Y0) / ST).astype(int), 0, NY - 1)
    TOCC |= (MONT_D[cj_, ci_] > 0) | (CAVE_D[cj_, ci_] > 0) | gr_dans(TFX, TFY)
    TOCC |= (TFX >= JARDIN_ZONE[0]) & (TFX <= JARDIN_ZONE[2]) & (TFY >= JARDIN_ZONE[1]) & (TFY <= JARDIN_ZONE[3])
    TOCC |= (TFX > 200) & (TFX < 470) & (TFY > 470)                      # l image des combats (avec une bonne marge : un bout de muret se voyait au fond, à droite)
    TOCC |= (TFX < 4) | (TFY < 4) | (TFX > TFW - 5) | (TFY > TFH - 5)
    if GRANDS_PARTERRES: PZONE |= DECO_ZONE                               # (rien d'autre sur les décors du bassin et de la pointe)
    if GRANDS_PARTERRES: TOCC |= PZONE[:TFH, :TFW]                      # les grands parterres et leurs abords
    ZF = ndi_.map_coordinates(Z, [(TFY - Y0) / ST, (TFX - X0) / ST], order=1, mode='nearest')
    # à quel chemin appartient chaque bout de terrain : le plus proche (les grands chemins et escaliers, pas les petits chemins d'entrée)
    TPATHS = [p_ for p_ in PATHS if p_.get('regle') and not p_.get('roche') and not p_.get('venelle') and 'pieces' in p_]
    TBD = np.full(TFX.shape, 1e9); TBS = np.zeros(TFX.shape); TBC = np.zeros(TFX.shape, np.int8); TBP = np.full(TFX.shape, -1, int)
    for ip_, p_ in enumerate(TPATHS):
        P_ = np.asarray(p_['P'], float); SP_ = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 1])))])
        sl_ = tfen(P_, p_['w'] / 2 + 70)
        if not sl_: continue
        X_, Y_ = TFX[sl_], TFY[sl_]; dm_ = np.full(X_.shape, 1e9); sm_ = np.zeros(X_.shape); cm_ = np.zeros(X_.shape, np.int8)
        for k_ in range(len(P_) - 1):
            ax, ay = P_[k_]; dx, dy = P_[k_ + 1] - P_[k_]; L2 = dx * dx + dy * dy + 1e-9
            t_ = np.clip(((X_ - ax) * dx + (Y_ - ay) * dy) / L2, 0, 1); d_ = np.hypot(ax + t_ * dx - X_, ay + t_ * dy - Y_)
            m_ = d_ < dm_; dm_[m_] = d_[m_]; sm_[m_] = (SP_[k_] + t_ * math.sqrt(L2))[m_]; cm_[m_] = np.where(dx * (Y_ - ay) - dy * (X_ - ax) >= 0, 1, -1)[m_]
        b_ = dm_ - p_['w'] / 2 < TBD[sl_]
        for A_, V_ in ((TBD, dm_ - p_['w'] / 2), (TBS, sm_), (TBC, cm_), (TBP, np.full(X_.shape, ip_))): sub_ = A_[sl_]; sub_[b_] = V_[b_]
    # les bandes (parallèles au chemin) et les tronçons (le long du chemin)
    TBAND = np.floor((TBD - 3.0) / TER_PROF).astype(int)
    TCUT = []                                                             # pour chaque chemin, où commence chaque tronçon
    for p_ in TPATHS:
        P_ = np.asarray(p_['P'], float); Lp_ = float(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 1])).sum())
        sp_ = np.linspace(0, Lp_, len(p_['h'])); lv_ = np.floor(np.asarray(p_['h']) / TER_PAS)
        cuts = [0.0]
        for k_ in range(1, len(sp_)):
            if lv_[k_] != lv_[k_ - 1] and sp_[k_] - cuts[-1] >= 8.0: cuts.append(float(sp_[k_]))
        plein = []
        for a0_, a1_ in zip(cuts, cuts[1:] + [Lp_]):
            n_ = max(1, int(math.ceil((a1_ - a0_) / TER_SEG))); plein += [a0_ + (a1_ - a0_) * q / n_ for q in range(n_)]
        TCUT.append(np.array(plein[1:]))
    TSEG = np.zeros(TFX.shape, int)
    for ip_ in range(len(TPATHS)):
        m_ = TBP == ip_
        if m_.any(): TSEG[m_] = np.searchsorted(TCUT[ip_], TBS[m_])
    TVAL = ~TOCC & (TBP >= 0) & (TBD >= 3.0) & (TBAND < 6)
    TKEY = np.where(TVAL, ((TBP * 2 + (TBC > 0)) * 8 + TBAND) * 1024 + TSEG, -1)
    cles_, inv_ = np.unique(TKEY[TVAL], return_inverse=True)
    TLAB = np.zeros(TFX.shape, int); TLAB[TVAL] = inv_ + 1
    idx_ = np.arange(1, len(cles_) + 1)
    med_ = np.asarray(ndi_.median(ZF, TLAB, idx_)); zmin_ = np.asarray(ndi_.minimum(ZF, TLAB, idx_)); zmax_ = np.asarray(ndi_.maximum(ZF, TLAB, idx_))
    aire_ = np.asarray(ndi_.sum(np.ones_like(ZF), TLAB, idx_))
    sol_ = np.round(med_ / TER_PAS) * TER_PAS
    bon_ = (aire_ >= 40) & (np.maximum(zmax_ - sol_, sol_ - zmin_) <= 2.4)        # Romain, 9 h 04 : « même quand il y a des pentes et des creux, des bosses, ils ont tout mis
    #                                                                                un peu droit » : on ne laisse que les vraies falaises (plus de 2,4 m à creuser ou remblayer)
    bon_l = np.concatenate([[False], bon_]); sol_l = np.concatenate([[np.nan], sol_])
    TOK = bon_l[TLAB]
    grp_, ng_ = ndi_.label(TOK, structure=np.ones((3, 3)))          # pas de terrasse isolée : un groupe de terrasses fait au moins 24 m² (sinon, des murets tout seuls)
    if ng_:
        ag_ = np.asarray(ndi_.sum(np.ones_like(ZF), grp_, np.arange(1, ng_ + 1))); okg_ = np.concatenate([[False], ag_ >= 600.0]); TOK = TOK & okg_[grp_]
    TFL = np.where(TOK, sol_l[TLAB], np.nan)
    TWF = np.clip((ndi_.distance_transform_edt(~TOCC) - 1.0) / 2.5, 0, 1) * TOK
    TWF = np.where(TOK, np.minimum(TWF, np.clip((ndi_.distance_transform_edt(TOK) - 0.5) / 2.0, 0, 1)), 0.0)     # au bord d'une case trop raide aussi : en pente douce
    # le sol (grille du terrain) : mis au niveau de sa terrasse
    gi_ = np.clip(np.round(GX).astype(int), 0, TFW - 1); gj_ = np.clip(np.round(GY).astype(int), 0, TFH - 1)
    dedans_ = (GX >= 0) & (GX < TFW) & (GY >= 0) & (GY < TFH)
    wg_ = np.where(dedans_, TWF[gj_, gi_], 0.0); fg_ = np.where(dedans_, np.nan_to_num(TFL[gj_, gi_]), 0.0)
    Z = Z + wg_ * (fg_ - Z)
    for sp in VENELLES: carve(sp, coeur=True)                            # (une terrasse de jardin ne remonte jamais par-dessus un petit chemin d'entrée)
    _a = SX * SX
    cf_ = np.maximum(zmax_ - sol_, sol_ - zmin_); print('   cases refusees : petites', int((aire_ < 40).sum()), '; trop raides', int(((aire_ >= 40) & (cf_ > 2.4)).sum()), '; ecart (quantiles) :', [round(float(v), 2) for v in np.quantile(cf_[aire_ >= 40], [0.25, 0.5, 0.75, 0.9])], '; aire refusee raide', int(aire_[(aire_ >= 40) & (cf_ > 2.4)].sum() * SX * SX), 'm2')
    bb_ = (cles_ // 1024) % 8; print('   par bande (acceptees/total) :', [(int((bon_ & (bb_ == q)).sum()), int((bb_ == q).sum())) for q in range(6)])
    print('les terrasses :', int(bon_.sum()), 'cases sur', len(cles_), ';', int((TWF > 0.95).sum() * _a), 'm2 taillés sur', int((~TOCC).sum() * _a), 'm2 libres')

# ---------- scène ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'

def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c); return c
C_TER = coll('01 Terrain'); C_EAU = coll('02 Eau'); C_MAI = coll('03 Maisons'); C_BAT = coll('04 Grands batiments')
C_VEG = coll('05 Vegetation'); C_LOIN = coll('06 Ville au loin'); C_VOUTE = coll('07 Voute de la caverne'); C_CAM = coll('08 Arrets (cameras)'); C_DIV = coll('09 Divers')
C_CHE = coll('10 Allees, escaliers, ponts'); C_DEC = coll('11 Colonnes, balustrades, domes'); C_JAR = coll('12 Massifs et lanternes')

def mat(name, col, emit=0.0, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*col, 1); return m
M = dict(
    paroi=mat('roche nue (la montagne derriere le belvedere)', (0.40, 0.37, 0.34)), paroi_sombre=mat('roche du fond de la grotte (dans l ombre)', (0.13, 0.12, 0.11)), roche=mat('sol : rocher gris', (0.47, 0.46, 0.45)), mur=mat('mur de terrasse (marbre)', (0.80, 0.78, 0.72)), espalier=mat('pente et mur : rocher gris fonce', (0.35, 0.34, 0.33)),
    maison=mat('muret', (0.78, 0.74, 0.66)), propre=mat('maison (marbre)', (0.85, 0.80, 0.68)),
    bat=mat('grand batiment', (0.80, 0.73, 0.58)), toit=mat('toit, corniche', (0.68, 0.63, 0.54)), eau=mat('eau', (0.16, 0.42, 0.62), rough=0.25), miroir=mat('eau du bassin miroir (lisse : la voute s y reflete)', (0.10, 0.20, 0.30), rough=0.02),
    voie=mat('allee, escalier (dalles)', (0.74, 0.69, 0.58)), pave=mat('place pavee', (0.64, 0.60, 0.52)), gravier=mat('allee du jardin (gravier)', (0.70, 0.64, 0.50)), temple=mat('marbre blanc (colonnes, balustrades)', (0.95, 0.93, 0.88)),
    dome=mat('dome', (0.14, 0.24, 0.50)), gold=mat('dorure', (0.95, 0.72, 0.20)), massif=mat('massif fleuri', (0.86, 0.42, 0.62)),
    v0=mat('arbre', (0.16, 0.42, 0.20)), v1=mat('arbre (2)', (0.16, 0.42, 0.20)), v2=mat('arbre (3)', (0.16, 0.42, 0.20)), vert=mat('buisson, haie', (0.20, 0.50, 0.22)),
    cx1=mat('cristal geant turquoise', (0.10, 0.85, 1.0), emit=0.9), cx2=mat('cristal geant violet', (0.55, 0.25, 1.0), emit=0.9), cx3=mat('cristal geant ambre', (1.0, 0.62, 0.15), emit=0.9),
    lant=mat('lanterne de cristal', (1.0, 0.80, 0.35), emit=1.6), marbre=mat('pilier de la voute', (0.86, 0.84, 0.78)),
    tronc=mat('tronc', (0.30, 0.24, 0.18)), verre=mat('serre', (0.55, 0.78, 0.74), rough=0.2), bois=mat('bois', (0.48, 0.38, 0.26)),
    automate=mat('laiton', (0.72, 0.56, 0.26)), golemE=mat('golem d Elyra', (0.62, 0.60, 0.54)), cristal=mat('cristal Elyra', (1, 1, 1), emit=4),
    raban=mat('cristal Raban', (0.85, 0.15, 0.2), emit=3), pilier=mat('pierre sombre', (0.30, 0.31, 0.37)), allume=mat('pilier allume', (1.0, 0.9, 0.6), emit=3),
    loin=mat('ville au loin', (0.62, 0.59, 0.52)), voute=mat('voute', (0.18, 0.17, 0.16)), feu=mat('feu', (1.0, 0.5, 0.15), emit=3),
    porte=mat('porte de cristal du temple', (0.72, 0.84, 1.0), emit=1.3), porteb=mat('porte (bois sombre, cadre de marbre)', (0.26, 0.15, 0.08)),
    etal1=mat('etal rouge', (0.60, 0.28, 0.25)), etal2=mat('etal bleu', (0.25, 0.42, 0.55)), etal3=mat('etal ocre', (0.62, 0.52, 0.22)), noir=mat('trou', (0.02, 0.02, 0.02)),
)
# LES JARDINS PARTOUT (11 décembre, 3 h 19) : une couleur fixe par sorte de plante, pour que le peintre la retrouve d'une vue à l'autre
M.update(fleur=mat('fleurs (bordures des chemins, jardinieres des toits) : lavande', (0.60, 0.46, 0.80)), massif_or=mat('massif fleuri (jaune d or)', (0.90, 0.70, 0.22)),
         haie=mat('haie basse taillee (vert sombre)', (0.06, 0.24, 0.11)), buisson=mat('buisson (vert tendre)', (0.34, 0.60, 0.22)),
         petit_arbre=mat('petit arbre (vert moyen)', (0.18, 0.46, 0.16)), arbre_rep=mat('grand arbre repere (vert bleute)', (0.09, 0.34, 0.30)),
         rangee=mat('rangees des pentes (cultures en espalier) : vert olive', (0.42, 0.48, 0.14)), muret=mat('muret des terrasses (pierre claire)', (0.80, 0.77, 0.70)))
# les fleurs des terrasses : une couleur par terrasse, dans cet ordre (Romain : « des petits ronds de toutes les couleurs »)
TER_COULEURS = [('rouge', (0.86, 0.16, 0.14)), ('jaune', (0.96, 0.84, 0.18)), ('bleu', (0.22, 0.42, 0.92)), ('blanc', (0.95, 0.95, 0.92)),
                ('orange', (0.96, 0.50, 0.10)), ('rose', (0.96, 0.46, 0.66)), ('violet', (0.56, 0.28, 0.82))]
for nom_c, col_c in TER_COULEURS: M['ter_' + nom_c] = mat('fleurs des terrasses : ' + nom_c, col_c)

def add_mesh(name, verts, faces, material, collection, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); collection.objects.link(ob); me.materials.append(material)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

def box_geo(cx, cy, w, d, z0, z1, rot=0.0):
    c, s = math.cos(rot), math.sin(rot); vs = []
    for z in (z0, z1):
        for (u, v) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            vs.append((wx(cx + u * c - v * s), wy(cy + u * s + v * c), z))
    return vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
def cyl_geo(cx, cy, r, z0, z1, n=20, r_top=None):
    r_top = r if r_top is None else r_top; vs = []; fs = []
    for (rr, z) in ((r, z0), (r_top, z1)):
        for k in range(n):
            a = 2 * math.pi * k / n; vs.append((wx(cx + math.cos(a) * rr), wy(cy + math.sin(a) * rr), z))
    for k in range(n):
        k2 = (k + 1) % n; fs.append((k, n + k, n + k2, k2))
    fs.append(tuple(range(n))); fs.append(tuple(range(2 * n - 1, n - 1, -1)))
    return vs, fs

def box(name, cx, cy, w, d, z0, z1, rot=0.0, material=None, collection=None):
    """cx,cy,w,d en unités du plan ; z en mètres ; rot = angle du plan (radians, sens écran)"""
    vs, fs = box_geo(cx, cy, w, d, z0, z1, rot); return add_mesh(name, vs, fs, material or M['bat'], collection or C_BAT)
def rect(name, x0, y0, x1, y1, z0, z1, material=None, collection=None):
    return box(name, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z0, z1, 0, material, collection)
def cyl(name, cx, cy, r, z0, z1, n=20, material=None, collection=None, r_top=None):
    vs, fs = cyl_geo(cx, cy, r, z0, z1, n, r_top); return add_mesh(name, vs, fs, material or M['bat'], collection or C_BAT)

_T = (1 + 5 ** 0.5) / 2
ICO_V = [(-1, _T, 0), (1, _T, 0), (-1, -_T, 0), (1, -_T, 0), (0, -1, _T), (0, 1, _T), (0, -1, -_T), (0, 1, -_T), (_T, 0, -1), (_T, 0, 1), (-_T, 0, -1), (-_T, 0, 1)]
_L = (1 + _T * _T) ** 0.5; ICO_V = [(a / _L, b / _L, c / _L) for a, b, c in ICO_V]
ICO_F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]

class Batch:
    """Beaucoup de petites formes réunies en un seul objet (une couleur = un objet)."""
    ALL = []
    def __init__(s, name, material, collection, smooth=False):
        s.name, s.mat, s.col, s.smooth = name, material, collection, smooth; s.v = []; s.f = []; Batch.ALL.append(s)
    def _add(s, vs, fs):
        n = len(s.v); s.v.extend(vs); s.f.extend([tuple(i + n for i in f) for f in fs])
    def box(s, cx, cy, w, d, z0, z1, rot=0.0): s._add(*box_geo(cx, cy, w, d, z0, z1, rot))
    def rect(s, x0, y0, x1, y1, z0, z1): s._add(*box_geo((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z0, z1, 0))
    def pente(s, cx, cy, w, d, z0a, z1a, z0b, z1b, rot=0.0):
        """une boîte dont le dessous et le dessus montent en ligne droite d'un bout (u = -w/2 : z0a, z1a) à l'autre (u = +w/2 : z0b, z1b)"""
        c, sn = math.cos(rot), math.sin(rot); vs = []
        for (za, zb) in ((z0a, z0b), (z1a, z1b)):
            for (u, v) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
                vs.append((wx(cx + u * c - v * sn), wy(cy + u * sn + v * c), za if u < 0 else zb))
        s._add(vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    def cyl(s, cx, cy, r, z0, z1, n=8, r_top=None): s._add(*cyl_geo(cx, cy, r, z0, z1, n, r_top))
    def dome(s, cx, cy, r, z, n=12, m=5, squash=1.0):
        """demi-sphère posée à la hauteur z ; r en unités du plan"""
        vs = []; fs = []; R = r * SX
        for j in range(m):
            ph = (math.pi / 2) * j / m; rr = r * math.cos(ph); zz = z + R * math.sin(ph) * squash
            for k in range(n):
                a = 2 * math.pi * k / n; vs.append((wx(cx + math.cos(a) * rr), wy(cy + math.sin(a) * rr), zz))
        vs.append((wx(cx), wy(cy), z + R * squash)); top = len(vs) - 1
        for j in range(m - 1):
            for k in range(n):
                k2 = (k + 1) % n; fs.append((j * n + k, (j + 1) * n + k, (j + 1) * n + k2, j * n + k2))
        for k in range(n): fs.append(((m - 1) * n + k, top, (m - 1) * n + (k + 1) % n))
        s._add(vs, fs)
    def blob(s, cx, cy, z, r_m, squash=0.85):
        X, Y = wx(cx), wy(cy); s._add([(X + a * r_m, Y + b * r_m, z + c * r_m * squash) for a, b, c in ICO_V], ICO_F)
    def prism(s, cx, cy, w, d, z0, h, rot=0.0):
        """fronton : prisme triangulaire, le faîte dans le sens de la largeur w"""
        c, sn = math.cos(rot), math.sin(rot); vs = []
        for (u, v, z) in ((-w / 2, -d / 2, z0), (w / 2, -d / 2, z0), (w / 2, d / 2, z0), (-w / 2, d / 2, z0), (-w / 2, 0, z0 + h), (w / 2, 0, z0 + h)):
            vs.append((wx(cx + u * c - v * sn), wy(cy + u * sn + v * c), z))
        s._add(vs, [(0, 1, 2, 3), (0, 4, 5, 1), (2, 5, 4, 3), (0, 3, 4), (1, 5, 2)])
    def flush(s):
        if s.v: add_mesh(s.name, s.v, s.f, s.mat, s.col, s.smooth)

def bt_marque(bs):
    """retient où en sont ces objets (pour effacer ensuite ce qu'on vient d'y ajouter : bt_annule)"""
    return [(b_, len(b_.v), len(b_.f)) for b_ in bs if isinstance(b_, Batch)]
def bt_annule(m):
    for b_, nv_, nf_ in m: del b_.v[nv_:]; del b_.f[nf_:]

B_MARB = Batch('Colonnes, balustrades, corniches (marbre)', M['temple'], C_DEC)
B_DOME = Batch('Domes', M['dome'], C_DEC, smooth=True)
B_GOLD = Batch('Dorures (faites des domes)', M['gold'], C_DEC)
B_PORTE = Batch('Portes des maisons et des batiments', M['porteb'], C_DEC)
def porte(x, y, nx, ny, z, larg=5.0, haut=2.1):
    """une porte sur une façade : (x, y) = le milieu du seuil, (nx, ny) = vers dehors ; un cadre de marbre, un battant de bois sombre"""
    ang = math.atan2(ny, nx) + math.pi / 2
    B_MARB.box(x + nx * 0.3, y + ny * 0.3, larg + 2.2, 0.9, z, z + haut + 0.35, ang); B_PORTE.box(x + nx * 0.7, y + ny * 0.7, larg, 0.5, z, z + haut, ang)
def arcades(B, xa, ya, xb, yb, z_sol, h_pile, n, ep=2.0, z_haut=None, z_bas=None, fond=None, plafond=True):
    """UNE ARCADE (Romain, 11 décembre, 14 h 30, avec son image de référence : « des sortes de balustrades, comme des arcades… tout arcadé ») : n arches en plein
    cintre de (xa, ya) à (xb, yb) (unités du plan), le sol à z_sol (m), des piliers de h_pile m jusqu'à la naissance des arches ; au-dessus, le mur plein (les
    écoinçons) jusqu'à z_haut, et une corniche. ep : l'épaisseur (unités). z_bas : jusqu'où descendent les piliers. fond : une galerie derrière (côté gauche du
    sens a → b), de cette profondeur (unités) : son sol, son mur du fond, et son plafond (plafond=False : à ciel ouvert). Rend (z de la corniche, angle)."""
    L = math.hypot(xb - xa, yb - ya); ang = math.atan2(yb - ya, xb - xa); dx, dy = (xb - xa) / L, (yb - ya) / L; nx, ny = -dy, dx
    b = L / n; pw = max(1.2, b * 0.2); r = (b - pw) / 2; zs = z_sol + h_pile; za = zs + r * SX
    z_haut = za + 0.5 if z_haut is None else max(z_haut, za + 0.3); zb = z_sol - 0.5 if z_bas is None else z_bas
    def Q(s, o, z): return (wx(xa + dx * s + nx * o), wy(ya + dy * s + ny * o), z)
    for k in range(n + 1):                                                 # les piliers, leur chapiteau, leur base
        s = k * b; cx, cy = xa + dx * s, ya + dy * s
        B.box(cx, cy, pw, ep, zb, zs, ang); B.box(cx, cy, pw + 0.7, ep + 0.5, zs - 0.28, zs, ang); B.box(cx, cy, pw + 0.6, ep + 0.4, z_sol, z_sol + 0.25, ang)
    NA = 10
    for k in range(n):                                                     # le mur au-dessus de chaque arche (une face devant, une derrière) et le dessous de l'arche
        s0, s1 = k * b + pw / 2, (k + 1) * b - pw / 2; sc = (s0 + s1) / 2
        arc = [(sc + r * math.cos(math.pi - math.pi * j / NA), zs + r * SX * math.sin(math.pi - math.pi * j / NA)) for j in range(NA + 1)]
        for o in (ep / 2, -ep / 2):                                         # (en triangles, depuis les coins du haut)
            vs = [Q(s_, o, z_) for (s_, z_) in arc] + [Q(s0, o, z_haut), Q(sc, o, z_haut), Q(s1, o, z_haut)]
            B._add(vs, [(11, j, j + 1) for j in range(5)] + [(11, 5, 12)] + [(13, j, j + 1) for j in range(5, 10)] + [(13, 12, 5)])
        vs = []
        for (s_, z_) in arc: vs += [Q(s_, ep / 2, z_), Q(s_, -ep / 2, z_)]
        B._add(vs, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(NA)])
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    B.box(mx, my, L + 1.0, ep + 0.9, z_haut - 0.05, z_haut + 0.35, ang)    # la corniche
    if fond:
        fx, fy = mx + nx * (ep / 2 + fond / 2), my + ny * (ep / 2 + fond / 2)
        B.box(fx, fy, L, fond, zb, z_sol, ang)                             # le sol de la galerie
        B.box(mx + nx * (ep / 2 + fond + 0.5), my + ny * (ep / 2 + fond + 0.5), L, 1.0, zb, z_haut, ang)     # le mur du fond
        if plafond: B.box(fx, fy, L, fond, z_haut - 0.35, z_haut, ang)
    return z_haut + 0.35, ang
B_NICHE = Batch("Arcades : le fond des arches (l'ombre)", mat("ombre des arcades", (0.15, 0.13, 0.11)), C_DEC)
ARC_REF, ARC_H = 2.35, 2.72                     # les rangs d'arcades des murs : le niveau de départ et la hauteur d'un rang (= une volée du grand escalier)
def mur_arcades(xa, ya, xb, yb, nx, ny, top, sol, baie=8.0, evite=None, d=0.8, k_max=None, n_rangs=None):
    """LES ARCADES SUR LES MURS (Romain, 11 décembre, 14 h 30 : « des arcades qui s'empilent les unes sur les autres tout le long ») : sur la face d'un mur, de
    (xa, ya) à (xb, yb), (nx, ny) vers dehors, des rangs d'arcades en relief (piliers, arches, fond d'ombre, un bandeau par rang), à des niveaux communs à
    toute la ville (ARC_REF + k ARC_H) pour que les rangs se suivent d'un mur à l'autre. top(t), sol(t) : le haut du mur et le sol devant, t de 0 à 1."""
    L = math.hypot(xb - xa, yb - ya)
    if L < 5.0: return 0
    nb = max(1, int(round(L / baie))); b = L / nb; dx, dy = (xb - xa) / L, (yb - ya) / L; ang = math.atan2(dy, dx); pw = 1.4; r = (b - pw) / 2; n_t = 0
    def Q(s_, o_, z_): return (wx(xa + dx * s_ + nx * o_), wy(ya + dy * s_ + ny * o_), z_)
    for i in range(nb):
        ts = np.linspace(i / nb, (i + 1) / nb, 5); hi_b = min(top(t) for t in ts); lo_b = max(sol(t) for t in ts); lo_min = min(sol(t) for t in ts)
        s0, s1 = i * b, (i + 1) * b; sc = (s0 + s1) / 2
        if evite and evite(xa + dx * sc + nx * 1.5, ya + dy * sc + ny * 1.5): continue
        k = int(math.ceil((lo_b - 1.0 - ARC_REF) / ARC_H)); premier = True
        while ARC_REF + (k + 1) * ARC_H - 0.5 - r * SX - max(ARC_REF + k * ARC_H, lo_b) < 0.7 and k < 40: k += 1     # le premier rang qui a la place
        k_haut = k_max if n_rangs is None else (k + n_rangs - 1 if k_max is None else min(k_max, k + n_rangs - 1))     # n_rangs : seulement les rangs du bas
        while ARC_REF + (k + 1) * ARC_H <= hi_b - 0.2 and (k_haut is None or k <= k_haut):
            zb = ARC_REF + k * ARC_H; zt = zb + ARC_H; zs = zt - 0.35 - r * SX - 0.15; k += 1
            if zs - max(zb, lo_b) < 0.7: continue
            if any(vu_combat(xa + dx * s_ + nx * d, ya + dy * s_ + ny * d, z_, 0.02) for s_ in (s0, sc, s1) for z_ in (max(zb, lo_b), zs, zt)): continue    # (l'image des combats ne change pas)
            zpb = min(zb, lo_min - 0.3) if premier else zb; premier = False
            for s_ in (s0, s1):                                            # les piliers (partagés avec la baie voisine), leur chapiteau
                px_, py_ = xa + dx * s_ + nx * (d + 0.2) / 2, ya + dy * s_ + ny * (d + 0.2) / 2
                B_MARB.box(px_, py_, pw, d + 0.2, zpb, zs, ang); B_MARB.box(px_ + nx * 0.1, py_ + ny * 0.1, pw + 0.5, d + 0.4, zs - 0.22, zs, ang)
            arc = [(sc + r * math.cos(math.pi - math.pi * j / 10), zs + r * SX * math.sin(math.pi - math.pi * j / 10)) for j in range(11)]
            vs = [Q(s_, d, z_) for (s_, z_) in arc] + [Q(s0 + pw / 2, d, zt - 0.35), Q(sc, d, zt - 0.35), Q(s1 - pw / 2, d, zt - 0.35)]      # le mur au-dessus de l'arche :
            B_MARB._add(vs, [(11, j, j + 1) for j in range(5)] + [(11, 5, 12)] + [(13, j, j + 1) for j in range(5, 10)] + [(13, 12, 5)])        # en triangles, depuis ses coins
            vs = []
            for (s_, z_) in arc: vs += [Q(s_, d, z_), Q(s_, 0.2, z_)]
            B_MARB._add(vs, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(10)])        # le dessous de l'arche
            nb_x_, nb_y_ = xa + dx * sc + nx * 0.3, ya + dy * sc + ny * 0.3                      # le fond de l'arche, dans l'ombre : un panneau et son demi-rond
            B_NICHE.box(nb_x_, nb_y_, 2 * r + 0.1, 0.2, max(zb, lo_min - 0.3), zs + 0.02, ang)
            vs = [Q(sc, 0.38, zs)] + [Q(s_, 0.38, z_) for (s_, z_) in arc]; B_NICHE._add(vs, [(0, j + 1, j + 2) for j in range(10)])
            mx_, my_ = xa + dx * sc + nx * (d + 0.5) / 2, ya + dy * sc + ny * (d + 0.5) / 2
            B_MARB.box(mx_, my_, b + 0.02, d + 0.5, zt - 0.35, zt, ang); n_t += 1        # le bandeau du rang
    return n_t
def secteur(B, C, ri, ro, t0, t1, z0, z1):
    """un morceau de couronne plein : du rayon ri à ro (unités), des angles t0 à t1 (degrés du plan), de z0 à z1 (m)"""
    vs = []
    for (z_) in (z0, z1):
        for (r_, t_) in ((ri, t0), (ro, t0), (ro, t1), (ri, t1)):
            a_ = math.radians(t_); vs.append((wx(C[0] + r_ * math.cos(a_)), wy(C[1] + r_ * math.sin(a_)), z_))
    B._add(vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
def jardiniere_fleurs(x, y, ang, L, z, graine, larg=2.4):
    """une jardinière de marbre pleine de fleurs : longueur L (unités), posée à z"""
    B_MARB.box(x, y, L, larg, z, z + 0.45, ang); B_BUIS.box(x, y, L - 0.5, larg - 0.6, z + 0.45, z + 0.62, ang)
    c_, s_ = math.cos(ang), math.sin(ang); n_ = max(2, int(L / 1.3))
    for k in range(n_):
        u_ = -L / 2 + 0.7 + (L - 1.4) * k / (n_ - 1)
        for v_ in (-0.45, 0.45):
            B_TFL[(graine + k + (v_ > 0)) % len(B_TFL)].box(x + u_ * c_ - v_ * s_, y + u_ * s_ + v_ * c_, 0.7, 0.7, z + 0.6, z + 0.9, ang)
def roue_a_eau(name, x, y, zc, R, ang_axe, larg, mat, coll):
    """une roue à eau : (x, y) le milieu (unités du plan), zc la hauteur de l'axe, R le rayon et larg la largeur (m), ang_axe : la direction de l'axe (plan)"""
    ea = Vector((math.cos(ang_axe), -math.sin(ang_axe), 0.0)); eh = Vector((-math.sin(ang_axe), -math.cos(ang_axe), 0.0)); ez = Vector((0.0, 0.0, 1.0))
    C = Vector((wx(x), wy(y), zc)); vs, fs = [], []
    def boite(phi, p0, p1, q, t0, t1):                                    # une planche : de p0 à p1 le long du rayon d'angle phi, épaisseur q, de t0 à t1 le long de l'axe
        er = eh * math.cos(phi) + ez * math.sin(phi); et = -eh * math.sin(phi) + ez * math.cos(phi); b = len(vs)
        for (pp, qq, tt) in ((p0, -q, t0), (p1, -q, t0), (p1, q, t0), (p0, q, t0), (p0, -q, t1), (p1, -q, t1), (p1, q, t1), (p0, q, t1)):
            vs.append(tuple(C + er * pp + et * qq + ea * tt))
        fs.extend([(b, b + 1, b + 2, b + 3), (b + 7, b + 6, b + 5, b + 4), (b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 6, b + 2), (b + 2, b + 6, b + 7, b + 3), (b + 3, b + 7, b + 4, b)])
    NJ = 28
    for side in (-1, 1):                                                   # les deux jantes et leurs rayons
        t0, t1 = side * larg / 2 - 0.06, side * larg / 2 + 0.06
        for k in range(NJ):
            a0 = 2 * math.pi * k / NJ; L_ = 2 * R * math.sin(math.pi / NJ) / 2 + 0.02
            er_ = (a0 + math.pi / NJ); boite(er_, R - 0.16, R, L_, t0, t1)
        for k in range(8): boite(2 * math.pi * k / 8 + 0.2, 0.15, R - 0.1, 0.05, t0, t1)
    for k in range(16): boite(2 * math.pi * k / 16, R - 0.5, R + 0.08, 0.035, -larg / 2, larg / 2)      # les aubes
    boite(0.0, -0.18, 0.18, 0.18, -larg / 2 - 0.5, larg / 2 + 0.5)        # l'axe
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); return o
def engrenage(xf, yf, nx, ny, zc, R, nom, dents=14, coll=None):
    """une grande roue dentée dorée, posée à plat sur une façade : (xf, yf) le pied du mur, (nx, ny) vers dehors ; R en unités du plan"""
    px_, py_ = -ny, nx; vs = [(wx(xf + nx * 0.25), wy(yf + ny * 0.25), zc)]
    for k in range(dents * 4):
        a = 2 * math.pi * k / (dents * 4); rr = R if (k % 4) in (1, 2) else R - 0.9
        vs.append((wx(xf + nx * 0.25 + px_ * rr * math.cos(a)), wy(yf + ny * 0.25 + py_ * rr * math.cos(a)), zc + rr * math.sin(a) * SX))
    n_ = dents * 4; fs = [(0, 1 + k, 1 + (k + 1) % n_) for k in range(n_)]
    b = len(vs)
    for k in range(16):
        a = 2 * math.pi * k / 16; vs.append((wx(xf + nx * 0.35 + px_ * R * 0.35 * math.cos(a)), wy(yf + ny * 0.35 + py_ * R * 0.35 * math.cos(a)), zc + R * 0.35 * math.sin(a) * SX))
    fs.append(tuple(range(b, b + 16)))
    add_mesh(nom, vs, fs, M['gold'], coll or C_DEC)
B_ETAG = Batch('Etages et tourelles des maisons', M['propre'], C_MAI)
B_WALK = Batch('Allees et escaliers', M['voie'], C_CHE)
B_PONT = Batch('Ponts et parapets', M['temple'], C_CHE)
B_POST = Batch('Lanternes : pieds', M['temple'], C_JAR)
B_LANT = Batch('Lanternes : cristaux', M['lant'], C_JAR)
B_MASS = Batch('Massifs fleuris', M['massif'], C_JAR)
# Romain, 10 décembre, 21 h 23, dans Blender : « il y a énormément de blocs roses… il va falloir tous les enlever, ils sont posés n'importe comment ».
# Le rose = les massifs de fleurs. On n'en met plus aucun dans la maquette : les fleurs seront demandées à la peinture.
MASSIFS_ROSES = False
if not MASSIFS_ROSES: B_MASS._add = lambda *a, **k: None
# Romain, 10 décembre, 22 h 51 : « tu vas retirer tous les arbres et tous les petits murets bizarres ».
# ARBRES : les arbres du plan, les petits arbres plantés au hasard, les cyprès, ceux du belvédère, du parvis et des terrasses, et aussi les haies et les buissons
# en boule (vus de haut, ce sont des arbres). Restent : les buissons des jardinières du parvis et du temple (ils sont sur l'image des combats).
# PETITS_MURETS : les jardinières de marbre posées au hasard sur les pentes, les niches dans les talus, les bancs, les bordures des jardins, et (22 h 57 :
# « tu retires les petites rambardes autour des chemins ») tous les parapets le long des chemins, même sur les ponts, et les deux bouts de balustrade posés
# devant l'école et l'arsenal. Restent : les balustrades des places et des toits, les jardinières du parvis et des murs du temple (image des combats).
ARBRES = False; PETITS_MURETS = False
B_BUSH = Batch('Buissons et petits arbres', M['vert'], C_JAR, smooth=True)
B_TRNK = Batch('Petits arbres : troncs', M['tronc'], C_JAR)
B_BANC = Batch('Bancs et vasques', M['temple'], C_JAR)
B_CX1 = Batch('Petits cristaux turquoise', M['cx1'], C_JAR); B_CX2 = Batch('Petits cristaux violets', M['cx2'], C_JAR)
# Romain, 10 décembre, 23 h 42 : « enlève-moi aussi tous les cristaux », « sauf celui de l'Étoile : on peut garder les cristaux au centre, c'est sympa ».
# Enlevés : les petits cristaux posés au sol, les grands cristaux des places, du parvis et du temple, ceux des piliers de la voûte, ceux qui pendent du plafond.
# Restent : le bouquet de cristaux au centre de la place de l'Étoile ; l'œil de l'observatoire ; Elyra et Raban dans leur cristal, au fond du temple (l'histoire).
CRISTAUX = False
CRISTAUX_PLAFOND = True          # Romain, 11 décembre, 0 h 43 : « les cristaux du plafond, oui, il faut les remettre »
if not CRISTAUX: B_CX1._add = lambda *a, **k: None; B_CX2._add = lambda *a, **k: None
B_EAU = Batch('Fontaines des jardins', M['eau'], C_EAU)
B_ARD = Batch('Toits d ardoise bleu nuit', M['dome'], C_DEC); B_FEU = Batch('Braseros', M['feu'], C_DEC); B_CYP = Batch('Cypres et arbres en pointe', M['vert'], C_JAR)
if not ARBRES: B_CYP._add = lambda *a, **k: None
B_LDOM = Batch('Domes au loin', M['dome'], C_LOIN, smooth=True); B_LTOUR = Batch('Tours au loin', M['loin'], C_LOIN)
JARDINS_PARTOUT = True            # Romain, 11 décembre, 3 h 19 : « vraiment partout, mais pas désordonné… proprement » (voir « LES JARDINS PARTOUT », plus bas)
B_FLEUR = Batch('Jardins : fleurs (bordures des chemins)', M['fleur'], C_JAR, smooth=True)
B_FLEURB = Batch('Jardins : fleurs des jardinieres des toits', M['fleur'], C_JAR)
B_MASOR = Batch('Jardins : massifs fleuris', M['massif_or'], C_JAR)
B_HAIE = Batch('Jardins : haies basses', M['haie'], C_JAR)
B_BUIS = Batch('Jardins : buissons', M['buisson'], C_JAR, smooth=True)
B_PARB = Batch('Jardins : petits arbres', M['petit_arbre'], C_JAR, smooth=True)
B_GARB = Batch('Jardins : grands arbres reperes', M['arbre_rep'], C_JAR, smooth=True)
B_JTRO = Batch('Jardins : troncs', M['tronc'], C_JAR)
B_RANG = Batch('Jardins : rangees des pentes', M['rangee'], C_JAR)
B_BCRI = Batch('Bornes : cristaux', M['lant'], C_JAR)
B_MURET = Batch('Terrasses : murets', M['muret'], C_JAR)
M['terre'] = mat('terre des jardinieres', (0.36, 0.25, 0.15)); B_TERRE = Batch('Jardinieres : terre', M['terre'], C_JAR)
B_TFL = [Batch('Terrasses : fleurs ' + nom_c, M['ter_' + nom_c], C_JAR) for nom_c, col_c in TER_COULEURS]
B_TMA = [Batch('Terrasses : massifs ' + nom_c, M['ter_' + nom_c], C_JAR) for nom_c, col_c in TER_COULEURS]
def _ico(n_):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n_, radius=1.0); bm.verts.index_update()
    V_ = [tuple(v_.co) for v_ in bm.verts]; F_ = [tuple(v_.index for v_ in f_.verts) for f_ in bm.faces]; bm.free(); return V_, F_
ICO2_V, ICO2_F = _ico(2); ICO1_V, ICO1_F = _ico(1)
def boule(B, cx, cy, z, r_m, squash=0.85, fin=True):
    """une boule lisse (buisson, houppier, touffe de fleurs) : centre (cx, cy) du plan, à la hauteur z, rayon r_m en mètres"""
    V_, F_ = (ICO2_V, ICO2_F) if fin else (ICO1_V, ICO1_F)
    X, Y = wx(cx), wy(cy); B._add([(X + a * r_m, Y + b * r_m, z + c * r_m * squash) for a, b, c in V_], F_)

def ground_minmax(cx, cy, w, d, rot=0.0):
    c, s = math.cos(rot), math.sin(rot); hs = []
    for (u, v) in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5), (0, 0), (0, -.5), (0, .5), (-.5, 0), (.5, 0)):
        hs.append(hz(cx + u * w * c - v * d * s, cy + u * w * s + v * d * c))
    return min(hs), max(hs)
def near_path(x, y, d): return float(np.hypot(PTS[:, 0] - x, PTS[:, 1] - y).min()) < d

def roof_balustrade(x0, y0, x1, y1, top):
    for (a0, b0, a1, b1) in ((x0, y0, x1, y0 + 1), (x0, y1 - 1, x1, y1), (x0, y0 + 1.05, x0 + 1, y1 - 1.05), (x1 - 1, y0 + 1.05, x1, y1 - 1.05)): B_MARB.rect(a0, b0, a1, b1, top, top + 0.9)
def dome_on(cx, cy, r, z):
    B_MARB.cyl(cx, cy, r, z, z + 1.1, 12); B_DOME.dome(cx, cy, r, z + 1.1); B_GOLD.cyl(cx, cy, 0.7, z + 1.1 + r * SX - 0.1, z + 1.1 + r * SX + 1.1, 6, r_top=0.1)
def portico(x0, y0, x1, y1, lo, top_col, side, depth=6.0, r=1.3):
    """colonnade avec fronton sur un côté : 'n', 's', 'e' ou 'o'"""
    if side in ('n', 's'):
        L = x1 - x0; n = max(4, int(L / 8)); yy = (y0 - depth + 1.2) if side == 'n' else (y1 + depth - 1.2)
        for k in range(n):
            x = x0 + 2 + (L - 4) * k / (n - 1); B_MARB.cyl(x, yy, r, hz(x, yy) - 0.3, top_col, 8)
        ym = (y0 - depth / 2) if side == 'n' else (y1 + depth / 2)
        B_MARB.rect(x0, ym - depth / 2, x1, ym + depth / 2, top_col, top_col + 0.6); B_MARB.prism((x0 + x1) / 2, ym, L, depth, top_col + 0.6, min(2.4, L * SX * 0.22), 0.0)
    else:
        L = y1 - y0; n = max(4, int(L / 8)); xx = (x0 - depth + 1.2) if side == 'o' else (x1 + depth - 1.2)
        for k in range(n):
            y = y0 + 2 + (L - 4) * k / (n - 1); B_MARB.cyl(xx, y, r, hz(xx, y) - 0.3, top_col, 8)
        xm = (x0 - depth / 2) if side == 'o' else (x1 + depth / 2)
        B_MARB.rect(xm - depth / 2, y0, xm + depth / 2, y1, top_col, top_col + 0.6); B_MARB.prism(xm, (y0 + y1) / 2, L, depth, top_col + 0.6, min(2.4, L * SX * 0.22), math.pi / 2)
def nearest_side(x0, y0, x1, y1):
    mids = {'n': ((x0 + x1) / 2, y0 - 8), 's': ((x0 + x1) / 2, y1 + 8), 'o': (x0 - 8, (y0 + y1) / 2), 'e': (x1 + 8, (y0 + y1) / 2)}
    return min(mids, key=lambda k: float(np.hypot(STOPS[:, 0] - mids[k][0], STOPS[:, 1] - mids[k][1]).min()))

BAT_COTE = {}                                            # le côté du portique de chaque grand bâtiment (pour les jardinières autour)
def building(name, x0, y0, x1, y1, h, material=None, roof=True, collection=None, dome=True, side=None):
    """grand bâtiment : enfoncé dans le sol, toit plat à balustrade, dôme(s), colonnade à fronton du côté des arrêts"""
    lo, hi = ground_minmax((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
    e = ENT_BAT.get(name)
    if e: hi = e[3]                                      # posé sur sa terrasse : sa hauteur part de sa porte
    top = hi + h
    if e: side = e[0]; lo = min(lo, e[3] - 0.3); porte(e[1], e[2], COTES[e[0]][0], COTES[e[0]][1], e[3], larg=8.0, haut=2.8)      # la porte, sous la colonnade
    rect(name, x0, y0, x1, y1, lo - 0.6, top, material or M['bat'], collection)
    if roof: rect(name + ' toit', x0 - 1.5, y0 - 1.5, x1 + 1.5, y1 + 1.5, top, top + 0.5, M['toit'], collection)
    roof_balustrade(x0 - 1.5, y0 - 1.5, x1 + 1.5, y1 + 1.5, top + 0.5)
    w, d = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if dome:
        r = 0.27 * min(w, d)
        if w > 1.7 * d:
            for sx in (-1, 1): dome_on(cx + sx * w / 4, cy, r, top + 0.5)
        elif d > 1.7 * w:
            for sy in (-1, 1): dome_on(cx, cy + sy * d / 4, r, top + 0.5)
        else: dome_on(cx, cy, r * 1.15, top + 0.5)
    BAT_COTE[name] = side or nearest_side(x0, y0, x1, y1)
    portico(x0, y0, x1, y1, lo, min(top - 0.8, hi + 6.0), BAT_COTE[name])
    if TOITS_VERTS:                                                      # LES TOITS VÉGÉTALISÉS : le toit plat autour des dômes
        ev_ = []
        if dome:
            r = 0.27 * min(w, d)
            if w > 1.7 * d: ev_ += [(sx * w / 4, 0.0, r + 1.4) for sx in (-1, 1)]
            elif d > 1.7 * w: ev_ += [(0.0, sy * d / 4, r + 1.4) for sy in (-1, 1)]
            else: ev_.append((0.0, 0.0, r * 1.15 + 1.4))
        for (hx_, hy_, hr_) in CHEMINEES.get(name, []): ev_.append((hx_ - cx, hy_ - cy, hr_ + 1.5))
        toit_jardin(cx, cy, 0.0, w / 2 + 0.6, d / 2 + 0.6, top + 0.5, ev_, int(x0 * 3 + y0))
    return lo, hi, top
CHEMINEES = {'Forge': [(400.6, 100.2, 4.0)]}

# ---------- terrain : le plat = rocher gris ; ce qui monte = rocher gris foncé. (Avant le 11 décembre, 18 h 09 : du vert, des jardins en terrasses et en espalier ;
# Romain : « une autre couleur que le vert pour tout ce qui est au niveau du sol… je veux pas que Nano Banana il prenne ça pour de l'herbe… c'est des rochers…
# mets-moi du gris plutôt. ») ----------
def grid_mesh(name, Zg, collection):
    ny, nx = Zg.shape; GXg, GYg = GX, GY
    MD_, CD_ = MONT_D > 0, CAVE_D > 0; GD_ = GR_DANS if 'GR_DANS' in globals() else None; GN_ = GR_NOIR if 'GR_NOIR' in globals() else None
    if RECUL_PALAIS and name == 'Terrain':
        # (le recul) des rangées régulières dans le plan d'APRÈS : pour chaque colonne, leurs places dans le plan d'avant (le recul les y remettra exactement) ;
        # la bande étirée garde ainsi un carreau de 40 cm, et le sud du terrain s'allonge de RECUL
        nyn = ny + int(RECUL // ST); Yn = Y0 + np.arange(nyn) * ST; yf_ = np.arange(Y0, Y0 + (ny - 1) * ST + 1e-9, 0.25)
        GYo = np.empty((nyn, nx))
        for i_ in range(nx): GYo[:, i_] = np.interp(Yn, yf_ + recul_dy(xs[i_], yf_), yf_)
        fj_ = np.clip((GYo - Y0) / ST, 0, ny - 1.001); j0_ = fj_.astype(int); v_ = fj_ - j0_; ii_ = np.arange(nx)[None, :]; jn_ = np.rint(fj_).astype(int)
        Zg = Zg[j0_, ii_] * (1 - v_) + Zg[j0_ + 1, ii_] * v_
        MD_, CD_ = MD_[jn_, ii_], CD_[jn_, ii_]
        if GD_ is not None: GD_ = GD_[jn_, ii_]
        if GN_ is not None: GN_ = GN_[jn_, ii_]
        GXg, GYg = np.broadcast_to(xs[None, :], (nyn, nx)), GYo; ny = nyn
    V = np.empty((ny * nx, 3), dtype=np.float32)
    V[:, 0] = ((GXg - CX) * SX).ravel(); V[:, 1] = (-(GYg - CY) * SX).ravel(); V[:, 2] = Zg.ravel()
    ii, jj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
    a = (jj * nx + ii).ravel(); F = np.stack([a, a + nx, a + nx + 1, a + 1], axis=1).astype(np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate()
    ob = bpy.data.objects.new(name, me); collection.objects.link(ob)
    for m_ in (M['roche'], M['espalier'], M['paroi'], M['paroi_sombre'], M['noir']): me.materials.append(m_)
    z00, z01, z10, z11 = Zg[:-1, :-1], Zg[:-1, 1:], Zg[1:, :-1], Zg[1:, 1:]
    rise = np.maximum(np.maximum(np.abs(z00 - z01), np.abs(z00 - z10)), np.maximum(np.abs(z11 - z01), np.abs(z11 - z10))) / (ST * SX)
    mont = MD_[:-1, :-1] | MD_[:-1, 1:] | MD_[1:, :-1] | MD_[1:, 1:]
    mont = mont | CD_[:-1, :-1] | CD_[:-1, 1:] | CD_[1:, :-1] | CD_[1:, 1:]          # la paroi de la caverne, tout autour
    if GD_ is not None: mont = mont | GD_[:-1, :-1] | GD_[:-1, 1:] | GD_[1:, :-1] | GD_[1:, 1:]          # la grande grotte : sol et parois de roche nue          # la paroi nue de la montagne du belvédère
    idx_ = np.where(mont, 2, (rise > 0.7).astype(np.int32))
    if GN_ is not None:                     # le fond du boyau de la grotte : de plus en plus sombre, jusqu'au noir
        nr = np.maximum(np.maximum(GN_[:-1, :-1], GN_[:-1, 1:]), np.maximum(GN_[1:, :-1], GN_[1:, 1:]))
        idx_ = np.where(nr >= 0.75, 4, np.where(nr >= 0.35, 3, idx_))
    me.polygons.foreach_set('material_index', idx_.astype(np.int32).ravel()); me.update()
    return ob
# ---------- LA GRANDE GROTTE (sa forme : GR_C, GR_R, gr_front, gr_dans, plus haut). Le terrain est une simple nappe de hauteurs, il ne sait pas faire de plafond :
# le sol est creusé sous la colline (ZC, pour le dessin du terrain seulement : hz() garde le dessus de la colline, où tout le reste est posé), et le dessus de la colline
# devient une dalle à part, épaisse de 1,2 m (« Grotte : la voûte »), posée au niveau exact du sol d'avant. Côté entrée, la dalle s'arrête en arc : l'entrée fait 10 m de
# large, 17 m de haut au milieu ; dedans, le plafond monte jusqu'à 23 m. Le canal continue dedans jusqu'au fond. Pas de chemin dedans (Romain : « non »). ----------
if LAC_ELYRA:          # LE CANAL DU BASSIN : sous le petit pont et dans le dessus de la colline (la voûte de la grotte), le sol creusé jusqu'au fond du bassin
    s_l_ = (GX - 226.0) * LAC_U[0] + (GY - 588.0) * LAC_U[1]; o_l_ = (GX - 226.0) * LAC_N[0] + (GY - 588.0) * LAC_N[1]
    m_c_ = ((s_l_ >= LAC_PONT[0]) & (s_l_ <= LAC_PONT[1]) & (o_l_ >= -LAC_PONT[2] - 0.6) & (o_l_ <= LAC_PONT[2] + 0.8)) | (dist_poly(LAC_CANAL, GX, GY) < 5.6)
    Z = np.where(m_c_, np.minimum(Z, LAC_Z - 1.1), Z)
    m_l_ = in_poly(LAC_P, GX, GY); d_l_ = dist_poly(LAC_P + [LAC_P[0]], GX, GY)        # le bassin lui-même, à nouveau (les talus de l'escalier l'avaient repris)
    Z = np.where(m_l_, np.minimum(Z, LAC_Z - 1.1), Z); Z = np.where(~m_l_ & (d_l_ < 2.0), np.minimum(Z, LAC_Z + 0.5), Z)
if 'Grand laboratoire' in ENT_BAT:       # la cour et la galerie du grand laboratoire : le sol juste sous leur dallage (rien qui perce)
    z_lb_ = ENT_BAT['Grand laboratoire'][3]
    for (a0_, b0_, a1_, b1_) in LAB_COUR + ((98.5, 447.5, 104.5, 512.5),): Z = np.where((GX >= a0_ - 0.5) & (GX <= a1_ + 0.5) & (GY >= b0_ - 0.5) & (GY <= b1_ + 0.5), np.minimum(Z, z_lb_ - 0.1), Z)
if MAISON_RONDE:
    Z = np.where(mr_terrasse(GX, GY), MR_Z - 0.35, Z)                     # la terrasse de la maison ronde, à nouveau à plat (les talus des maisons et des chemins l'avaient reprise),
                                                                          # un peu sous son dallage (caché dans son plein : pas de terrain qui perce)
    q_ = (GX >= MR_ARC[0] - MR_ARC[2]) & (GX <= MR_ARC[0]) & (GY >= MR_ARC[1] - MR_ARC[2]) & (GY <= MR_ARC[1]) & (np.hypot(GX - MR_ARC[0], GY - MR_ARC[1]) <= MR_ARC[2] + 0.5)
    r_ = ((GX >= MR_XO - 0.5) & (GX <= 476.0) & (GY >= 432.0) & (GY <= 482.0)) | ((GX >= MR_ARC[0]) & (GX <= MR_XO) & (GY >= 468.0) & (GY <= 500.0))
    Z = np.where(r_ & ~q_, np.minimum(Z, GL[1] - 0.4), Z)                 # sous les pleins de marbre : plus bas (caché dedans ; aucune pente ne déborde devant les alcôves)
    Z = np.where(q_, np.minimum(Z, GL[0] - 0.05), Z)                      # sous le quart de cercle : au niveau de l'esplanade, devant
    m_p_ = ((GX >= MR_ARC[0]) & (GX <= MR_XO) & (GY >= 465.0) & (GY <= 469.0)) | ((GX >= 441.0) & (GX <= MR_XO + 2.0) & (GY >= 432.0) & (GY <= 469.0))
    Z = np.where(m_p_, np.minimum(Z, GL[1] - 0.35), Z)                    # au pied de ses faces à alcôves : le sol du balcon et du bas de la voie sacrée (pas de talus devant)
    m_e_ = (GX >= 407.0) & (GX <= MR_ARC[0]) & (GY >= 465.0) & (GY <= MR_ARC[1]) & ~mr_terrasse(GX, GY)
    Z = np.where(m_e_, np.minimum(Z, GL[0] - 0.05), Z)                    # devant le coin arrondi : l'esplanade du pied du grand escalier continue
    if ARCADES_MAISON101:                                                 # devant les alcôves sous la petite maison (et ses deux nouvelles) : plus de talus, le sol de la voie sacrée
        for y_ in range(378, 434, 2):
            j_ = int(round((y_ - Y0) / ST)); zv_ = Z[j_, int(round((432 - X0) / ST))]
            for x_ in range(434, 448, 2): i_ = int(round((x_ - X0) / ST)); Z[j_, i_] = min(Z[j_, i_], zv_ - 0.05)     # (jusque sous le plein de marbre)
GR_DANS = gr_dans(GX, GY); GR_VOUTE = GR_DANS & (GY > gr_front(GX))
GR_SALLE = gr_dans(GX, GY, boyau=False); gr_db, gr_tb = gr_tunnel(GX, GY)
GR_BOYAU = GR_DANS & ~GR_SALLE                                   # le boyau : son plafond descend de 14 m à 5 m (la roche au-dessus s'épaissit)
# le plafond du boyau est voûté (plus haut au milieu, plus bas sur les côtés) : une roche plus naturelle qu'un plafond plat
gr_hw = np.maximum(16.0 - 8.0 * gr_tb, 1.0); gr_arche = 0.45 + 0.55 * np.sqrt(np.clip(1.0 - (gr_db / gr_hw) ** 2, 0.0, 1.0))
GR_EPZ = np.where(GR_BOYAU, np.maximum(GR_EP, Z - (0.3 + (14.0 - 9.0 * gr_tb) * gr_arche)), GR_EP)
GR_NOIR = np.where(GR_BOYAU, np.clip((gr_tb - 0.25) / 0.6, 0, 1), 0.0)       # 0 : roche ; 1 : noir
dgi = dist_poly(GR_LIGNE, GX, GY); gr_sol = 0.3 + 0.25 * np.sin(GX * 0.37) * np.cos(GY * 0.29)
ZC = np.where(GR_DANS, np.where(dgi < 11, -1.3, np.where(dgi < 13.5, -1.3 + (dgi - 11) / 2.5 * (gr_sol + 1.3), gr_sol)), Z)
def hz_de(Zg, x, y):
    fi = min(max((x - X0) / ST, 0), NX - 1.001); fj = min(max((y - Y0) / ST, 0), NY - 1.001); i, j = int(fi), int(fj); u, v = fi - i, fj - j
    return Zg[j, i] * (1 - u) * (1 - v) + Zg[j, i + 1] * u * (1 - v) + Zg[j + 1, i] * (1 - u) * v + Zg[j + 1, i + 1] * u * v
def gr_voute():
    cells = set(); ouvert = GR_DANS & ~GR_VOUTE
    for j, i in zip(*np.nonzero(GR_VOUTE)):
        for (dj, di) in ((0, 0), (-1, 0), (0, -1), (-1, -1)):
            if 0 <= j + dj < NY - 1 and 0 <= i + di < NX - 1: cells.add((j + dj, i + di))
    cells = {(j, i) for (j, i) in cells if not (ouvert[j, i] or ouvert[j + 1, i] or ouvert[j, i + 1] or ouvert[j + 1, i + 1])}
    vs, fs, mi, idx = [], [], [], {}
    def v(j, i, bas):
        if (j, i, bas) not in idx: idx[(j, i, bas)] = len(vs); vs.append((float((GX[j, i] - CX) * SX), float(-(GY[j, i] - CY) * SX), float(Z[j, i] + 0.02 - (GR_EPZ[j, i] if bas else 0.0))))
        return idx[(j, i, bas)]
    for (j, i) in cells:
        a, b, c, d = (j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)
        zz = [Z[q] for q in (a, b, c, d)]; raide = (max(zz) - min(zz)) / (ST * SX) > 0.7
        fs.append(tuple(v(*q, False) for q in (a, b, c, d))); mi.append(1 if raide else 0)
        fs.append(tuple(v(*q, True) for q in (d, c, b, a))); mi.append(2 if GR_NOIR[j, i] < 0.35 else (3 if GR_NOIR[j, i] < 0.75 else 4))
        for (p_, q_, nb) in ((a, b, (j, i - 1)), (b, c, (j + 1, i)), (c, d, (j, i + 1)), (d, a, (j - 1, i))):
            if nb not in cells: fs.append((v(*p_, False), v(*q_, False), v(*q_, True), v(*p_, True))); mi.append(2 if GR_NOIR[j, i] < 0.35 else (3 if GR_NOIR[j, i] < 0.75 else 4))
    me = bpy.data.meshes.new('Grotte : la voute (le dessus de la colline)'); me.from_pydata(vs, [], fs); me.update()
    for m_ in (M['roche'], M['espalier'], M['paroi'], M['paroi_sombre'], M['noir']): me.materials.append(m_)
    me.polygons.foreach_set('material_index', np.array(mi, dtype=np.int32)); me.update()
    ob = bpy.data.objects.new('Grotte : la voute (le dessus de la colline)', me); C_TER.objects.link(ob); return len(cells)
n_vt = gr_voute()
B_STAL = Batch('Grotte : stalagmites et stalactites', M['paroi'], C_TER); rgr = random.Random(17); n_sg = n_st = 0
for essai in range(1600):
    x = rgr.uniform(GR_C[0] - GR_R[0] - 14, GR_C[0] + GR_R[0]); y = rgr.uniform(512.0, 662.0); r = rgr.uniform(0.7, 2.3); L = rgr.uniform(0.25, 1.0)
    if not bool(gr_dans(x, y)) or not bool(gr_dans(x + 3, y)) or not bool(gr_dans(x - 3, y)) or not bool(gr_dans(x, y + 3)) or not bool(gr_dans(x, y - 3)): continue
    sous_voute = y > float(gr_front(x)) + 12.0; dl = dist1(GR_LIGNE, x, y); fond = hz_de(ZC, x, y); haut_ = hz(x, y) - hz_de(GR_EPZ, x, y)
    if essai % 2 == 0 and n_sg < 30 and dl > 12.0 and y > float(gr_front(x)) + 6.0:              # une stalagmite : du sol vers le haut
        B_STAL.cyl(x, y, r * 1.3, fond - 0.2, fond + min(1.0 + L * 4.5, (haut_ - fond) * 0.45), 7, r_top=0.12); n_sg += 1
    elif essai % 2 == 1 and n_st < 40 and sous_voute and haut_ - fond > 4.0:          # une stalactite : de la voûte vers le bas
        B_STAL.cyl(x, y, 0.1, haut_ - min(1.2 + L * 4.5, (haut_ - fond) * 0.4), haut_ + 0.3, 7, r_top=r * 1.2); n_st += 1
for (x, y) in ((206.0, 560.0), (232.0, 572.0), (214.0, 582.0)):      # trois colonnes : une stalagmite et une stalactite qui se sont rejointes
    fond = hz_de(ZC, x, y); haut_ = hz(x, y) - GR_EP; mil = fond + (haut_ - fond) * 0.55
    B_STAL.cyl(x, y, 3.0, fond - 0.2, mil, 9, r_top=1.1); B_STAL.cyl(x, y, 1.1, mil - 0.1, haut_ + 0.3, 9, r_top=3.4)
print('la grande grotte :', n_vt, 'carreaux de voute,', n_sg, 'stalagmites,', n_st, 'stalactites, 3 colonnes ; plafond jusqu a', round(float(np.max(np.where(GR_VOUTE, Z - GR_EP, -9))), 1), 'm')
grid_mesh('Terrain', ZC, C_TER)
if HANGAR_SOUS_PALAIS:          # le couloir et la grotte du hangar passent sous la rampe du haut du grand escalier et sous le parvis : le terrain (caché sous eux) y est
    import bmesh as bmt_        # percé — pas abaissé : sinon ses pentes traversent la salle, et ses bords se voient à côté du parvis sur l'image des combats
    ot_ = bpy.data.objects['Terrain']; bm_ = bmesh.new(); bm_.from_mesh(ot_.data); sup_ = []
    for f_ in bm_.faces:
        c_ = f_.calc_center_median(); x_, y_ = c_.x / SX + CX, CY - c_.y / SX
        if (329.5 <= x_ <= 343.5 and (507.0 if RECUL_PALAIS else 493.5) <= y_ <= 518.0 and min(v_.co.z for v_ in f_.verts) < 15.0) or (dans_grotte(x_, y_) and max(v_.co.z for v_ in f_.verts) < GROTTE_TOIT + 0.1): sup_.append(f_)
    bmesh.ops.delete(bm_, geom=sup_, context='FACES_ONLY'); bm_.to_mesh(ot_.data); bm_.free(); print('le terrain perce sous le hangar :', len(sup_), 'carreaux')
for a_ in JARDIN_ALLEES:                              # les allées du jardin : une bande de gravier de 1 m, posée sur le sol taillé
    pts, h_ = a_['P'], a_['h']; tx_ = np.gradient(pts[:, 0]); ty_ = np.gradient(pts[:, 1]); tn = np.hypot(tx_, ty_) + 1e-9; vs = []; fs = []
    for k_ in range(len(pts)):
        nx_, ny_ = -ty_[k_] / tn[k_] * 2.5, tx_[k_] / tn[k_] * 2.5
        vs += [(wx(pts[k_, 0] + nx_), wy(pts[k_, 1] + ny_), h_[k_] + 0.03), (wx(pts[k_, 0] - nx_), wy(pts[k_, 1] - ny_), h_[k_] + 0.03)]
        if k_: fs.append((2 * k_ - 2, 2 * k_ - 1, 2 * k_ + 1, 2 * k_))
    add_mesh(a_['nom'], vs, fs, M['gravier'], C_CHE)

# ---------- eau ----------
def ribbon(name, P, width, zfun, material, collection, step=2.0, lift=0.0):
    pts = []
    for (a, b), (c, d) in zip(P[:-1], P[1:]):
        L = math.hypot(c - a, d - b); n = max(1, int(L / step))
        for k in range(n): pts.append((a + (c - a) * k / n, b + (d - b) * k / n))
    pts.append(tuple(P[-1])); vs = []; fs = []
    for k, (x, y) in enumerate(pts):
        x2, y2 = pts[min(k + 1, len(pts) - 1)]; x1, y1 = pts[max(k - 1, 0)]
        tx, ty = x2 - x1, y2 - y1; L = math.hypot(tx, ty) or 1; nxn, nyn = -ty / L, tx / L
        z = zfun(x, y) + lift
        vs.append((wx(x + nxn * width / 2), wy(y + nyn * width / 2), z)); vs.append((wx(x - nxn * width / 2), wy(y - nyn * width / 2), z))
    for k in range(len(pts) - 1): fs.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    return add_mesh(name, vs, fs, material, collection)
ribbon('Grand canal', CANAL_LONG + [list(q) for q in GR_LIGNE[2:6]], 24, lambda x, y: -0.45, M['eau'], C_EAU)                 # l'eau continue dans la grande grotte
ribbon('Grand canal, au fond du boyau (dans le noir)', [list(q) for q in GR_LIGNE[5:]], 24, lambda x, y: -0.45, M['noir'], C_EAU)       # puis dans le boyau, jusqu'au noir
# (l'ancienne petite grotte, un trou noir en arche, est remplacée par la grande grotte)
for i, S in enumerate(D['streams']):
    ribbon(f'Ruisseau {i+1}', S, 5.5, lambda x, y: hz(x, y), M['eau'], C_EAU, step=1.0, lift=0.2)
# la cascade : elle dévale la paroi de la montagne (25 m), sur l'éperon, puis tombe dans le bassin du canal
ribbon('Cascade sur la paroi', [(447, 22), (447, 67.5)], 16, lambda x, y: hz(x, y), M['eau'], C_EAU, step=1.0, lift=0.6)
top_fall = hz(447, 67.5) + 0.6
# LA BOUCHE DE LA CASCADE — Romain, 11 décembre, vers 13 h 05, à la voix : « est-ce que tu peux me faire aussi un beau trou dans la roche pour la cascade
# principale ? Histoire que ça soit bien fait, logique, pour qu'ils comprennent mieux ». En haut de la cascade, l'eau sort de la montagne par une grande bouche
# de grotte : une arche de roche brute (des blocs, comme l'arche derrière le temple), 3,6 m de large et 3 m de haut, le noir derrière ; l'eau coule sur son
# seuil, puis descend la paroi. De gros rochers autour la raccrochent à la montagne.
CASCADE_BOUCHE = True
if CASCADE_BOUCHE:
    B_SRC = Batch('Cascade : la bouche de la source (roche)', M['paroi'], C_TER); rsr_ = random.Random(71)
    xs_, ys_ = 447.0, 21.0; zs0_ = max(hz(xs_, ys_), hz(xs_, ys_ - 3)) - 0.2; RB_ = 9.0; HB_ = 3.0
    rect('Cascade : le noir de la bouche', xs_ - RB_ - 1.0, ys_ - 9.0, xs_ + RB_ + 1.0, ys_ - 0.6, zs0_ - 0.3, zs0_ + HB_ + 0.4, M['noir'], C_TER)
    ot_ = bpy.data.objects['Terrain']; bm_ = bmesh.new(); bm_.from_mesh(ot_.data); sup_ = []      # le trou : la montagne est percée devant le noir (sinon on ne voit que sa pente)
    for f_ in bm_.faces:
        c_ = f_.calc_center_median(); x_, y_ = c_.x / SX + CX, CY - c_.y / SX
        if abs(x_ - xs_) < RB_ + 0.5 and ys_ - 9.0 < y_ < ys_ + 1.5 and zs0_ + 0.1 < c_.z < zs0_ + HB_ + 0.3: sup_.append(f_)
    bmesh.ops.delete(bm_, geom=sup_, context='FACES_ONLY'); bm_.to_mesh(ot_.data); bm_.free(); print('la bouche de la cascade : la montagne percee,', len(sup_), 'carreaux')
    for k_ in range(11):                                                      # l'arche : des blocs de roche en demi-ovale
        a_ = math.pi * k_ / 10; x_ = xs_ + (RB_ + 1.6) * math.cos(a_); z_ = zs0_ + (HB_ - RB_ * SX) * (1.0 if 0 < k_ < 10 else 0.4) + (RB_ + 1.6) * SX * math.sin(a_) * 1.05
        r_ = rsr_.uniform(2.6, 3.8); B_SRC.cyl(x_, ys_ + rsr_.uniform(-0.6, 0.6), r_, z_ - r_ * SX * 1.1, z_ + r_ * SX * 1.0, 7, r_top=r_ * rsr_.uniform(0.6, 0.9))
    for sg_ in (-1, 1):                                                       # les piédroits, jusqu'au seuil
        for k_ in range(3):
            r_ = rsr_.uniform(2.8, 3.6); B_SRC.cyl(xs_ + sg_ * (RB_ + 1.8), ys_ + rsr_.uniform(-0.5, 0.5), r_, zs0_ - 0.8 + k_ * 0.9, zs0_ + 0.2 + k_ * 0.9, 7, r_top=r_ * 0.8)
    for k_ in range(9):                                                       # au-dessus et autour : de gros rochers qui la raccrochent à la montagne
        a_ = math.pi * (k_ + 0.5) / 9; x_ = xs_ + (RB_ + 7.0) * math.cos(a_); z_ = zs0_ + HB_ * 0.4 + (RB_ + 7.0) * SX * math.sin(a_)
        r_ = rsr_.uniform(4.0, 6.0); bas_ = min(z_ - r_ * SX * 1.4, hz(x_, ys_ - 2.0) - 0.5)
        if abs(x_ - xs_) < RB_ + r_: bas_ = max(bas_, zs0_ + HB_ + 0.3)          # pas devant le trou
        B_SRC.cyl(x_, ys_ - rsr_.uniform(1.0, 3.0), r_, bas_, z_ + r_ * SX * 0.9, 7, r_top=r_ * 0.55)
    ribbon('Cascade : l eau qui sort de la bouche', [(xs_, ys_ - 8.0), (xs_, ys_ + 1.5)], 14, lambda x, y: zs0_ + 0.12, M['eau'], C_EAU, step=1.0, lift=0.0)
    B_SRC.rect(xs_ - RB_ - 0.5, ys_ - 1.5, xs_ + RB_ + 0.5, ys_ + 1.2, zs0_ - 1.2, zs0_ + 0.05)        # le seuil de pierre, sous l'eau
    print('la bouche de la cascade : en', (xs_, ys_), 'a', round(zs0_, 2), 'm')
add_mesh("Chute d'eau", [(wx(431), wy(79), -0.4), (wx(451), wy(79), -0.4), (wx(455), wy(67.5), top_fall), (wx(439), wy(67.5), top_fall)], [(0, 1, 2, 3)], M['eau'], C_EAU)
cyl('Bassin de la chute', 440, 84, 13, -0.5, -0.4, 24, M['eau'], C_EAU)
if BASSIN_LUXE:
    n_ = 64; vs_ = [(wx(BP_C[0]), wy(BP_C[1]), pond_level - 0.25)] + [(wx(BP_C[0] + (BP_A + 0.6) * math.cos(2 * math.pi * k / n_)), wy(BP_C[1] + (BP_B + 0.6) * math.sin(2 * math.pi * k / n_)), pond_level - 0.25) for k in range(n_)]
    add_mesh('Bassin du parc', vs_, [(0, 1 + k, 1 + (k + 1) % n_) for k in range(n_)], M['eau'], C_EAU)
else: cyl('Bassin du parc', 108, 272, 20, pond_level - 0.5, pond_level - 0.25, 28, M['eau'], C_EAU)
# Romain, 11 décembre, 9 h 07 : « une sorte de carré au-dessus de l'eau » à la croisée des chemins : « j'aimerais bien peut-être qu'il soit un peu rond, pas
# carré » : la place du pont est ronde (8,4 m de diamètre) ; son kiosque est posé plus bas (« LE KIOSQUE DE LA PLACE DU PONT »)
KQ_Z = zp
cyl('Place du pont (ronde)', PONT_ROND[0], PONT_ROND[1], PONT_ROND[2], zp - 0.6, zp, 64, M['pave'], C_CHE)

# ---------- les allées : dalles, marches, ponts, parapets, lanternes ----------
n_marches = n_ponts = 0
# Romain, 10 décembre, 21 h 20 (il a regardé la maquette dans Blender : « des pylônes de partout », « des murs de partout qui ressemblent à rien ») :
# « tu enlèves tous les pylônes, et les escaliers, tu mets pas de petits murs à côté ». Donc : plus de lanternes sur pied le long des allées ni
# dans le sol libre, plus de murets le long des allées et des escaliers. Restent : les parapets des PONTS, les deux pylônes à lanterne du parvis
# (ils sont sur l'image des combats) et les grands piliers qui portent la voûte (ils sont sur son image de référence).
LANTERNES_SUR_PIED = False; MURETS_DES_ALLEES = False
ESC_A_PART = [(332, 628, 358, 692), (259, 543, 287, 573), (403, 542, 431, 574)]      # l'escalier du temple, celui de la terrasse ouest, celui de la terrasse est
for path in PATHS:
    if path.get('custom'): continue                                      # le grand escalier : construit juste après
    pts, h, onc, fixed, W = path['pts'], path['h'], path['onc'], path['fixed'], path['w']
    n = len(pts); seg = []
    for i in range(n - 1):
        if fixed[i] and fixed[i + 1]: continue                       # sur une place : la place fait le sol
        mx, my = (pts[i, 0] + pts[i + 1, 0]) / 2, (pts[i, 1] + pts[i + 1, 1]) / 2
        if any(x0 <= mx <= x1 and y0 <= my <= y1 for (x0, y0, x1, y1) in ESC_A_PART): continue      # les escaliers du temple sont construits à part
        q = round(((h[i] + h[i + 1]) / 2) / 0.16) * 0.16
        over_stream = stream_d(mx, my) < 4.5
        if over_stream: q = max(q, hz(mx, my) + 0.8)
        ang = math.atan2(pts[i + 1, 1] - pts[i, 1], pts[i + 1, 0] - pts[i, 0])
        seg.append((i, q, bool(onc[i] or onc[i + 1]), over_stream, ang))
    k = 0
    while k < len(seg):
        j = k
        while j + 1 < len(seg) and seg[j + 1][0] == seg[j][0] + 1 and abs(seg[j + 1][1] - seg[k][1]) < 1e-6 and seg[j + 1][2] == seg[k][2] and seg[j + 1][3] == seg[k][3] and abs(seg[j + 1][4] - seg[k][4]) < 1e-3: j += 1
        i0, i1 = seg[k][0], seg[j][0] + 1; q, bridge, strm, ang = seg[k][1], seg[k][2], seg[k][3], seg[k][4]
        ax, ay, bx, by = pts[i0, 0], pts[i0, 1], pts[i1, 0], pts[i1, 1]; mx, my = (ax + bx) / 2, (ay + by) / 2; L = math.hypot(bx - ax, by - ay)
        B_WALK.box(mx, my, L + 0.25, W, q - (0.55 if (bridge or strm) else 0.8), q, ang); n_marches += 1
        ux, uy = math.cos(ang), math.sin(ang)
        for sgn in (-1, 1):
            lx, ly = mx - uy * (W / 2 + 2.5) * sgn, my + ux * (W / 2 + 2.5) * sgn
            if ((bridge or strm) and not GRANDS_PARTERRES) or (MURETS_DES_ALLEES and q - hz(lx, ly) > 0.9):     # (avec les grands parterres : les ponts ont des balustrades, plus bas)
                B_PONT.box(mx - uy * (W / 2 - 0.4) * sgn, my + ux * (W / 2 - 0.4) * sgn, L + 0.25, 0.8, q, q + 0.95, ang)
        if bridge or strm: n_ponts += 1
        k = j + 1
    # lanternes de cristal le long de l'allée, une tous les 3 m, un côté puis l'autre
    for i in range(6, n - 6, 10):
        if not LANTERNES_SUR_PIED: break
        if fixed[i] or any(x0 - 3 <= pts[i, 0] <= x1 + 3 and y0 - 3 <= pts[i, 1] <= y1 + 3 for (x0, y0, x1, y1) in ESC_A_PART): continue
        ang = math.atan2(pts[i + 1, 1] - pts[i, 1], pts[i + 1, 0] - pts[i, 0]); sgn = 1 if (i // 10) % 2 else -1
        lx, ly = pts[i, 0] - math.sin(ang) * (W / 2 + 1.0) * sgn, pts[i, 1] + math.cos(ang) * (W / 2 + 1.0) * sgn
        z = max(h[i] - 0.2, hz(lx, ly))
        B_POST.cyl(lx, ly, 0.5, z - 0.3, z + 1.7, 6); B_LANT.blob(lx, ly, z + 1.95, 0.22, 1.2)
print('dalles et marches', n_marches, '; morceaux de pont', n_ponts)

# ---------- les chemins réglés : paliers, allées en pente douce, volées de marches, ponts ----------
def reg_dalle(path, a, b, za, zb, pont=False):
    """un morceau de sol du chemin, de l'abscisse a à b (dans un même segment droit), de la hauteur za à zb ; parapets sur un pont ou un ruisseau"""
    global n_ponts
    if b - a < 0.05: return
    pos_ = path.get('posn', path['pos'])                                # (avec le recul : dessiné dans le plan d'après, puis ramené)
    xa, ya, ang, _ = pos_(a + 1e-4); xb, yb = pos_(b - 1e-4)[:2]; W = path['w']; mx, my = (xa + xb) / 2, (ya + yb) / 2
    mo_ = path['pos']((a + b) / 2)[:2]; ruisseau = stream_d(*mo_) < 4.5; ep = 0.55 if (pont or ruisseau) else 0.8
    if abs(zb - za) < 1e-4: vs, fs = box_geo(mx, my, (b - a) + 0.2, W, za - ep, za, ang)
    else:
        ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy * W / 2, ux * W / 2
        vs = [(wx(x + sx * nx), wy(y + sx * ny), z - e_) for e_ in (ep, 0.0) for (x, y, z, sx) in ((xa, ya, za, -1), (xb, yb, zb, -1), (xb, yb, zb, 1), (xa, ya, za, 1))]
        fs = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    B_WALK._add(vers_avant_w(vs) if 'posn' in path else vs, fs)
    if (pont or ruisseau) and PETITS_MURETS:                 # Romain, 22 h 57 : « tu retires les petites rambardes autour des chemins » — même sur les ponts
        ux, uy = math.cos(ang), math.sin(ang); zt = max(za, zb)
        for sg in (-1, 1): B_PONT.box(mx - uy * (W / 2 - 0.4) * sg, my + ux * (W / 2 - 0.4) * sg, (b - a) + 0.2, 0.8, min(za, zb) - ep, zt + 0.95, ang)
        n_ponts += 1
n_vol = n_mar = 0
for path in PATHS:
    if not path.get('regle'): continue
    S = path['S']
    for pc in path['pieces']:
        q, s0, s1 = pc[0], pc[1], pc[2]
        if q in ('place', 'ext'): continue
        if q == 'volee':
            n = pc[5]; r = (pc[4] - pc[3]) / n; T = (s1 - s0) / max(1, n - 1); n_vol += 1; n_mar += n
            for i in range(1, n): reg_dalle(path, s0 + (i - 1) * T, s0 + i * T, pc[3] + i * r, pc[3] + i * r)
            continue
        # plat, pont, rampe : coupé aux tournants et en morceaux de 4 unités au plus
        coupes = sorted({s0, s1} | {v for v in S if s0 < v < s1}); pts2 = []
        for u, v in zip(coupes[:-1], coupes[1:]):
            m = max(1, int(math.ceil((v - u) / 4.0))); pts2 += [(u + (v - u) * k / m, u + (v - u) * (k + 1) / m) for k in range(m)]
        for u, v in pts2:
            f = lambda t: pc[3] + (pc[4] - pc[3]) * (t - s0) / max(s1 - s0, 1e-6)
            reg_dalle(path, u, v, f(u), f(v), pont=(q == 'pont'))
    for j in range(1, len(S) - 1):                                   # un palier rond à chaque tournant
        if j in path.get('faux', ()): continue
        x, y = path['P'][j]
        if plat_top(x, y) is None:
            k = int(np.argmin(np.hypot(path['pts'][:, 0] - x, path['pts'][:, 1] - y)))
            if 'posn' in path:
                xn_, yn_ = path['Pn'][j]; vs_, fs_ = cyl_geo(xn_, yn_, path['w'] / 2 + 0.3, path['hn'][k] - 0.8, path['hn'][k], 14); B_WALK._add(vers_avant_w(vs_), fs_)
            else: B_WALK.cyl(x, y, path['w'] / 2 + 0.3, path['h'][k] - 0.8, path['h'][k], 14)
for k, (x, y) in SPX.items():                                        # un palier rond à chaque arrêt qui n'est pas sur une place
    if LIBRE[k]:
        wmax = max([REG_LARGES.get(frozenset(e), 9.0) for e in REG_EDGES if k in e] or [9.0])
        ep_ = 0.55 if dist1(CANAL_LONG, x, y) < 17 else 0.8
        if RECUL_PALAIS:
            xn_, yn_ = recul_pt(x, y); zo_ = KZ * float(recul_dy(x, y)); vs_, fs_ = cyl_geo(xn_, yn_, wmax / 2 + 1.5, ZS[k] - zo_ - ep_, ZS[k] - zo_, 16); B_WALK._add(vers_avant_w(vs_), fs_)
        else: B_WALK.cyl(x, y, wmax / 2 + 1.5, ZS[k] - ep_, ZS[k], 16)
print('chemins regles :', sum(1 for p_ in PATHS if p_.get('regle')), '; volees', n_vol, '; marches', n_mar)

# ---------- le grand escalier du temple : les marches, les paliers, les murs (petits jardins en espalier), le jardin du haut ----------
# LE HANGAR DES GOLEMS SOUS LE PALAIS — Romain, 11 décembre, 13 h 08 – 13 h 09 : « je l'aurais bien mis dans l'escalier qui part du marché et qui monte vers
# le palais. Là, tu ouvres un trou sur un endroit où c'est plat, et tu fais une sorte de porte qui va sous le palais, et là, il y a le hangar qui est sous le
# palais ; et sous le palais, c'est pas une pièce carrée… l'intérieur, c'est un peu de la grotte » ; « la porte de l'entrée, tu la fais un petit peu en pierre,
# en forme d'arche en pierre, une porte assez petite… c'est ouvert… juste l'arche d'entrée, plein de morceaux de pierre, et là on peut rentrer là-dedans et on
# rentre dans une immense grotte avec plein de golems » ; l'intérieur : « on le dira dans le prompt, je pense que ça suffit » (il n'est pas dans la maquette) ;
# « et du coup, là où il y a le hangar, tu mets autre chose » (« LA BIBLIOTHÈQUE D'ELYRA »).
# La porte : sur le palier 3 du grand escalier (le palier droit de la rampe du milieu, presque dans l'axe du temple), dans le mur du fond (qui monte de 10 m
# jusqu'au jardin du haut) : une arche en plein cintre de grosses pierres (1,3 m de large, 2,35 m de haut), ouverte, le noir derrière.
if GRAND_ESCALIER:
    HG_X, HG_Y, HG_R = 336.25, 495.0, 3.25                               # le milieu de la porte, le mur (en unités du plan), la demi-largeur de l'ouverture
    HG_Z = next((e[5] for e in GE if e[0] == 'palier' and e[6] == 'Palier 3'), GL[3]); HG_PIED = 1.7; HG_HAUT = HG_Z + HG_PIED + HG_R * SX + 0.05
    if RECUL_PALAIS: HG_Y = 509.0         # (le couloir part du dessous du parvis ; la porte, dans la montagne, est faite après le recul)
    B_GEMUR = Batch('Grand escalier : murs (petits jardins en espalier)', M['espalier'], C_CHE)
    JARDINIERES_ESCALIER = False      # essayé : des rangs de jardinières blanches sur les murs, ça écrasait l'escalier ; le vert foncé dit déjà « petits jardins »
    nm = nmur = njar = 0
    MURS_ARCADES = True; GE_MURS = {}; ARC_REF, ARC_H = GE_H0, GE_F       # les rangs d'arcades : alignés sur les paliers du grand escalier
    # Romain, 11 décembre, 17 h 46 : « enlève-moi toutes les galeries, à la limite tu peux garder juste les 2 premières, du bas… et tu les fais arrêter au premier
    # palier de l'escalier » ; « tu enlèves tous les étages… le troisième, quatrième, cinquième, sixième… et le deuxième étage, tu enlèves juste une alcôve pour
    # que ça se finisse sur le premier palier de l'escalier » ; « les alcôves en bas, près de la rivière, tu les enlèves » : seulement les deux rangs du bas
    # (k = 0 et 1), et seulement à l'est du palier 1 (x ≥ 338)
    GE_ARC_KMAX, GE_ARC_X0 = 1, 338.0
    for e in GE:
        kind, x0, y0, x1, y1 = e[:5]
        if kind == 'palier':
            if e[6].startswith(('Esplanade', 'Seuil')): rect('Grand escalier : ' + e[6], x0, y0, x1, y1, e[5] - 0.6, e[5], M['pave'], C_CHE)
            else: B_WALK.rect(x0, y0, x1, y1, e[5] - 0.6, e[5])
        elif kind == 'volee':
            for i in range(1, GE_N):                                       # 16 marches entre deux paliers (la 17e hauteur = le palier du haut)
                zt = e[6] - (e[6] - e[5]) / GE_N * i; a, b = (i - 1) * GE_T, i * GE_T
                r_ = {'o': (x0 + a, y0, x0 + b, y1), 'e': (x1 - b, y0, x1 - a, y1), 'n': (x0, y0 + a, x1, y0 + b), 's': (x0, y1 - b, x1, y1 - a)}[e[7]]
                B_WALK.rect(*r_, zt - 0.8, zt); nm += 1
    def ge_dessus(x, y):
        """ce qu'il y a juste là : (hauteur, 'escalier') sur le grand escalier ou son jardin, (hauteur, 'terrain') ailleurs"""
        s = ge_sol(x, y)
        return (s, 'escalier') if s is not None else (min(hz(x, y), hz(x + 0.1, y + 0.1)), 'terrain')
    def ge_jardinieres(px, py, nx, ny, haut, bas, passage):
        """des petits jardins accrochés au mur, en rangs décalés ; jamais plus bas que 2,3 m au-dessus d'un passage"""
        ang = math.atan2(ny, nx) + math.pi / 2; k = 0; zt = haut - 1.0; mini = bas + (2.3 if passage else 0.5)
        while zt - 0.6 > mini and k < 12:
            off = 2.0 if k % 2 else -2.0
            qx, qy = px + nx * 2.1 - ny * off, py + ny * 2.1 + nx * off
            B_MARB.box(qx, qy, 6.0, 2.6, zt - 0.6, zt, ang); B_BUSH.box(qx, qy, 5.2, 2.0, zt, zt + 0.4, ang)
            k += 1; zt -= 1.5
        return k
    # les murs : sur chaque bord, par morceaux de 1,5 unité ; le mur est posé du côté le plus bas, il monte jusqu'au dessus du côté le plus haut
    for e in GE:
        kind, x0, y0, x1, y1 = e[:5]
        for (ax, ay, bx, by, nx, ny) in ((x0, y0, x1, y0, 0, -1), (x0, y1, x1, y1, 0, 1), (x0, y0, x0, y1, -1, 0), (x1, y0, x1, y1, 1, 0)):
            L = math.hypot(bx - ax, by - ay); n = max(1, int(math.ceil(L / 1.5))); jar = 0.0
            for k in range(n):
                t0, t1 = k / n, (k + 1) / n; mx, my = ax + (bx - ax) * (t0 + t1) / 2, ay + (by - ay) * (t0 + t1) / 2
                h_in = ge_sol(mx - nx * 0.4, my - ny * 0.4)
                if h_in is None: continue
                h_out, quoi = ge_dessus(mx + nx * 0.4, my + ny * 0.4)
                if quoi == 'terrain':
                    hf = hz(mx + nx * 2.5, my + ny * 2.5)
                    h_out = min(h_out, hf) if max(h_out, hf) < h_in else max(h_out, hf)
                if quoi == 'escalier' and h_out >= h_in - 0.25: continue        # l'autre côté s'en occupe (ou c'est de plain-pied)
                if abs(h_in - h_out) < 0.25: continue
                lo, hi = min(h_in, h_out), max(h_in, h_out); sg = 1 if h_out < h_in else -1      # +1 : le mur est dehors ; -1 : dedans
                if ny:
                    ya, yb = sorted((my, my + sg * ny * 0.8)); lo_m = lo - 0.4
                    if HANGAR_SOUS_PALAIS and ny == -1 and abs(ay - HG_Y) < 0.01 and abs(mx - HG_X) < HG_R + 0.6 and lo < HG_Z + 1.0: lo_m = HG_HAUT      # la porte : le mur s'ouvre
                    B_GEMUR.rect(ax + (bx - ax) * t0, ya, ax + (bx - ax) * t1, yb, lo_m, hi - 0.02)
                else:
                    xa, xb = sorted((mx, mx + sg * nx * 0.8)); B_GEMUR.rect(xa, ay + (by - ay) * t0, xb, ay + (by - ay) * t1, lo - 0.4, hi - 0.02)
                nmur += 1; jar += L / n
                if MURS_ARCADES and sg > 0 and hi - lo > 2.2: GE_MURS.setdefault((x0, y0, x1, y1, nx, ny), []).append((k, n, t0, t1, mx + nx * 0.8, my + ny * 0.8, lo, hi))
                if JARDINIERES_ESCALIER and hi - lo > 3.0 and jar >= 9.0 and sg > 0:      # des jardinières sur les grands murs (côté bas = dehors)
                    jar = 0.0; njar += ge_jardinieres(mx + nx * 0.8, my + ny * 0.8, nx, ny, hi, lo, quoi == 'escalier')
    n_arc_ = 0
    for (x0, y0, x1, y1, nx, ny), segs_ in GE_MURS.items():             # les arcades sur les grands murs du dehors : par morceaux qui se suivent
        segs_.sort(); runs_ = [[segs_[0]]]
        for q_ in segs_[1:]:
            if q_[0] == runs_[-1][-1][0] + 1: runs_[-1].append(q_)
            else: runs_.append([q_])
        for run_ in runs_:
            if len(run_) < 4: continue
            P0 = (run_[0][4] - (x1 - x0) * (run_[0][3] - run_[0][2]) / 2, run_[0][5] - (y1 - y0) * (run_[0][3] - run_[0][2]) / 2)
            P1 = (run_[-1][4] + (x1 - x0) * (run_[-1][3] - run_[-1][2]) / 2, run_[-1][5] + (y1 - y0) * (run_[-1][3] - run_[-1][2]) / 2)
            def seg_(t, run_=run_): return run_[min(len(run_) - 1, int(t * len(run_)))]
            def pres_porte(x, y): return (HANGAR_SOUS_PALAIS and abs(x - HG_X) < HG_R + 4.5 and abs(y - HG_Y) < 4.0) or x < GE_ARC_X0
            n_arc_ += mur_arcades(P0[0], P0[1], P1[0], P1[1], nx, ny, lambda t, f=seg_: f(t)[7] - 0.02, lambda t, f=seg_: f(t)[6], evite=pres_porte, k_max=GE_ARC_KMAX)
    print('grand escalier : les arcades des murs,', n_arc_, 'arches')
    # le jardin du haut (entre la rampe 2 et le parvis, à l'ouest de l'arrivée) : une haie basse, sous la balustrade (rien qui dépasse dans l'image des combats)
    if not RECUL_PALAIS: B_BUSH.rect(286, 497, 338, 506.5, GE_HP - 0.9, GE_HP - 0.55)
    # règle 9 : une entrée à chaque bâtiment du trajet — le four à pain du marché (la halle est ouverte)
    B_LANT.rect(382.6, 402.5, 383.0, 406.5, zm + 0.15, zm + 2.3)
    print('grand escalier :', nm, 'marches,', nmur, 'morceaux de mur,', njar, 'jardinieres ; une marche =', round(GE_R * 100, 1), 'cm ; niveaux', [round(z, 2) for z in GL])
    M['pierre_arche'] = mat("pierre (l arche du hangar des golems)", (0.52, 0.47, 0.40))
    def porte_hangar_(HG_X, HG_Y, HG_Z, B_GEMUR):
        """l'arche de pierre de l'entrée du hangar des golems, tournée vers le nord, dans le mur (ou la roche) en HG_Y"""
        yf_, yb_ = HG_Y - 1.3, HG_Y - 0.35                                # les pierres dépassent un peu du mur (son devant : HG_Y - 0.8)
        HG_HAUT = HG_Z + HG_PIED + HG_R * SX + 0.05
        rect('Hangar des golems : le seuil', HG_X - HG_R - 0.6, HG_Y - 2.2, HG_X + HG_R + 0.6, HG_Y - 0.3, HG_Z - 0.1, HG_Z + 0.04, M['pierre_arche'], C_CHE)
        rjp_ = random.Random(31)
        for sg_ in (-1, 1):                                              # les piédroits : des blocs empilés, un large, un étroit
            z_ = HG_Z + 0.04
            for k_, hk_ in enumerate((0.62, 0.55, 0.53)):
                w_ = 2.4 if (k_ + (sg_ > 0)) % 2 == 0 else 1.9
                xa_ = HG_X + sg_ * HG_R; xb_ = HG_X + sg_ * (HG_R + w_)
                rect('Hangar des golems : piedroit', min(xa_, xb_), yf_ + rjp_.uniform(0, 0.15), max(xa_, xb_), yb_, z_, z_ + hk_ - 0.03, M['pierre_arche'], C_CHE); z_ += hk_
        zs_ = HG_Z + 0.04 + HG_PIED; r0_ = HG_R * SX; NV_ = 9; vs_, fs_ = [], []
        for k_ in range(NV_):                                            # les claveaux (la clé au milieu, un peu plus grande)
            a0_, a1_ = math.pi * k_ / NV_ + 0.022, math.pi * (k_ + 1) / NV_ - 0.022
            r1_ = r0_ + (0.52 if k_ == NV_ // 2 else 0.42) + rjp_.uniform(-0.03, 0.05); dy_ = 0.25 if k_ == NV_ // 2 else rjp_.uniform(0.0, 0.12)
            b_ = len(vs_)
            for (yy_) in (yf_ - dy_, yb_):
                for (a_, r_) in ((a0_, r0_), (a1_, r0_), (a1_, r1_), (a0_, r1_)):
                    vs_.append((wx(HG_X) - r_ * math.cos(a_), wy(yy_), zs_ + r_ * math.sin(a_)))
            fs_ += [(b_, b_ + 1, b_ + 2, b_ + 3), (b_ + 4, b_ + 7, b_ + 6, b_ + 5), (b_, b_ + 4, b_ + 5, b_ + 1), (b_ + 1, b_ + 5, b_ + 6, b_ + 2), (b_ + 2, b_ + 6, b_ + 7, b_ + 3), (b_ + 3, b_ + 7, b_ + 4, b_)]
        add_mesh('Hangar des golems : les claveaux de l arche', vs_, fs_, M['pierre_arche'], C_CHE)
        for sg_ in (-1, 1):                                              # les écoinçons : deux pierres qui ferment les coins au-dessus des piédroits
            rect('Hangar des golems : pierre d angle', min(HG_X + sg_ * (HG_R + 0.3), HG_X + sg_ * (HG_R + 3.0)), yf_ + 0.1, max(HG_X + sg_ * (HG_R + 0.3), HG_X + sg_ * (HG_R + 3.0)), yb_, zs_ + 0.3, zs_ + 0.85, M['pierre_arche'], C_CHE)
        if B_GEMUR is not None: B_GEMUR.rect(329.0, HG_Y - 0.05, 340.5, HG_Y + 2.6, HG_HAUT + 0.4, 20.35)   # le dessus de la porte, derrière le mur : bouché (le terrain y est percé pour le couloir)
        print('le hangar des golems sous le palais : la porte (', round(HG_X, 1), ',', round(HG_Y, 1), '), seuil a', round(HG_Z, 2), 'm, arche de', round(2 * HG_R * SX, 2), 'm sur', round(HG_HAUT - HG_Z, 2), 'm')
    if HANGAR_SOUS_PALAIS and not RECUL_PALAIS: porte_hangar_(HG_X, HG_Y, HG_Z, B_GEMUR)

# ---------- LES TOITS VÉGÉTALISÉS — Romain, 11 décembre, 11 h 54 : « on va végétaliser absolument tous les toits… toute la terrasse ouverte, je veux
# qu'elle soit remplie de petits arbres, de petits buissons, de fleurs… on met rien sur le dôme, bien sûr, mais tout ce qui est autour du dôme… dès qu'on
# peut poser sur un bâtiment, sur un truc plat, tu poses dessus ». La règle, sur chaque toit plat (maisons et grands bâtiments) : contre la balustrade, une
# bande de fleurs (une couleur par côté) ; à chaque coin, un petit arbre ; partout ailleurs, en quinconce, des buissons et des touffes de fleurs ; rien sur
# un dôme, un étage, une tourelle, une pergola, une jardinière déjà là ; rien sur un toit qui se voit sur l'image des combats.
TOITS_VERTS = True; NT_ = dict(toits=0, fleurs=0, arbres=0, buissons=0)
def toit_jardin(cx, cy, ang, hw, hd, z, evite, graine):
    """un toit plat : le rectangle (±hw, ±hd) autour de (cx, cy), tourné de ang, son sol à z ; evite : des ronds (u, v, r) et des rectangles (u0, v0, u1, v1)"""
    c_, s_ = math.cos(ang), math.sin(ang)
    def P(u, v): return cx + u * c_ - v * s_, cy + u * s_ + v * c_
    if any(vu_combat(*P(u, v), z + 1.0, 0.15) for u in (-hw, 0, hw) for v in (-hd, 0, hd)): return
    def libre(u, v, r):
        if abs(u) > hw - r or abs(v) > hd - r: return False
        for e_ in evite:
            if len(e_) == 3 and math.hypot(u - e_[0], v - e_[1]) < e_[2] + r: return False
            if len(e_) == 4 and e_[0] - r < u < e_[2] + r and e_[1] - r < v < e_[3] + r: return False
        return True
    rr = random.Random(graine); NT_['toits'] += 1
    for k_, (u0, v0, u1, v1) in enumerate(((-hw + 1.0, -hd + 1.0, hw - 1.0, -hd + 1.0), (-hw + 1.0, hd - 1.0, hw - 1.0, hd - 1.0),
                                          (-hw + 1.0, -hd + 2.4, -hw + 1.0, hd - 2.4), (hw - 1.0, -hd + 2.4, hw - 1.0, hd - 2.4))):
        Bf_ = B_TFL[(graine + k_) % len(B_TFL)]; L_ = math.hypot(u1 - u0, v1 - v0); n_ = max(1, int(L_ / 1.25))
        for i in range(n_ + 1):                                                    # la bande de fleurs contre la balustrade
            u, v = u0 + (u1 - u0) * i / n_, v0 + (v1 - v0) * i / n_
            if not libre(u, v, 0.6): continue
            x, y = P(u, v); Bf_.cyl(x, y, 0.62, z, z + 0.22 + 0.06 * (i % 2), 6, r_top=0.4); NT_['fleurs'] += 1
    coins_ = []
    for su_ in (-1, 1):                                                            # un petit arbre à chaque coin
        for sv_ in (-1, 1):
            u, v = su_ * (hw - 3.2), sv_ * (hd - 3.2)
            if libre(u, v, 2.0):
                x, y = P(u, v); B_JTRO.cyl(x, y, 0.45, z, z + 1.1, 6); boule(B_PARB, x, y, z + 1.55, 0.75, 0.9); coins_.append((u, v, 2.6)); NT_['arbres'] += 1
    for j_, v in enumerate(np.arange(-hd + 3.2, hd - 3.1, 2.6)):                  # ailleurs, en quinconce : des buissons et des touffes de fleurs
        for i_, u in enumerate(np.arange(-hw + 3.2 + (j_ % 2) * 1.6, hw - 3.1, 3.2)):
            if not libre(u, v, 1.2) or any(math.hypot(u - a_, v - b_) < r_ for a_, b_, r_ in coins_): continue
            x, y = P(u, v)
            if (i_ + j_) % 3 == 0:
                boule(B_BUIS, x, y, z + 0.32, 0.42, 0.85); NT_['buissons'] += 1
            else:
                Bf_ = B_TFL[(graine + i_ + 2 * j_) % len(B_TFL)]
                for (du, dv) in ((-0.5, -0.3), (0.5, -0.3), (0.0, 0.45)):
                    x2, y2 = P(u + du, v + dv); Bf_.cyl(x2, y2, 0.55, z, z + 0.24, 6, r_top=0.36)
                NT_['fleurs'] += 1

# ---------- maisons : boîte + corniche + balustrade de toit + dôme, étage, tourelle ou jardin de toit + colonnade ----------
n_toits = 0; MAISON_COL = {}
for k, (x, y, a, kind, t, v) in enumerate(LOTS):
    if kind == 'retire': continue                                    # à cheval sur une place ou un bâtiment, ou sans entrée possible
    lo, hi = ground_minmax(x, y, 28, 22, a)
    c, s = math.cos(a), math.sin(a)
    def L2W(u, w_): return x + u * c - w_ * s, y + u * s + w_ * c
    rr = random.Random(k * 97 + 13)
    if kind == 'maison':
        h = rr.choice([3.2, 3.6, 4.0, 4.6, 5.2]); top = hi + h; ent = ENT_LOT.get(k)      # Romain, 23 h 40 : « des maisons très hautes, on sait pas pourquoi » (elles faisaient de 5 à 8,2 m)
        if ent:                                                       # sa porte, au bout de sa venelle
            (u, w_, nu, nw), zd = LOT_COTES[ent[0]], ent[1]; hi = zd; top = zd + h; lo = min(lo, zd - 0.3)      # posée sur sa terrasse : sa hauteur part de sa porte
            px, py = L2W(u, w_); porte(px, py, nu * c - nw * s, nu * s + nw * c, zd)
        box(f'Maison {k:03d}', x, y, 28, 22, lo - 0.5, top, a, M['propre'], C_MAI)
        B_MARB.box(x, y, 30, 24, top, top + 0.3, a)
        for (u, w_, ww, dd) in ((0, -11.4, 29.6, 0.8), (0, 11.4, 29.6, 0.8), (-14.4, 0, 0.8, 21.9), (14.4, 0, 0.8, 21.9)):
            px, py = L2W(u, w_); B_MARB.box(px, py, ww, dd, top + 0.3, top + 1.15, a)
        vv = rr.random()
        if vv < 0.34:
            dome_on(x, y, 7.5, top + 0.3)
        elif vv < 0.60:
            px, py = L2W(-3.5, 0); B_ETAG.box(px, py, 17, 13, top + 0.3, top + 3.3, a); B_MARB.box(px, py, 18.6, 14.6, top + 3.3, top + 3.55, a)
            if rr.random() < 0.55: dome_on(px, py, 4.6, top + 3.55)
        elif vv < 0.80:
            su, sv = rr.choice([-1, 1]), rr.choice([-1, 1]); px, py = L2W(su * 10, sv * 7)
            B_ETAG.cyl(px, py, 4.4, lo - 0.5, top + 3.4, 10); B_MARB.cyl(px, py, 5.0, top + 3.4, top + 3.7, 10)
            B_DOME.cyl(px, py, 4.8, top + 3.7, top + 6.0, 10, r_top=0.2); B_GOLD.cyl(px, py, 0.5, top + 5.9, top + 6.8, 5, r_top=0.08)
        else:
            for (u, w_) in ((-8, -5), (4, -5), (-8, 5), (4, 5)):
                px, py = L2W(u, w_); B_MARB.cyl(px, py, 0.6, top + 0.3, top + 2.7, 6)
            px, py = L2W(-2, 0); B_MARB.box(px, py, 15, 12.5, top + 2.7, top + 2.95, a)
            for (u, w_) in ((9, -6), (9, 6)):
                px, py = L2W(u, w_); (ARBRES and B_BUSH.blob(px, py, top + 0.95, 0.7)); (JARDINS_PARTOUT and boule(B_BUIS, px, py, top + 0.85, 0.55))
        if JARDINS_PARTOUT and vv >= 0.34:
            # LES JARDINS PARTOUT, règle 6 : sur un toit plat, une jardinière de fleurs le long de chaque grand côté, contre la balustrade (pas sur les maisons à
            # dôme ; à côté d'une tourelle, la jardinière s'arrête avant elle)
            for sw in (-1, 1):
                u0_, u1_ = -12.0, 12.0
                if vv < 0.80 and vv >= 0.60 and sw == sv: u0_, u1_ = (-12.0, 3.5) if su > 0 else (-3.5, 12.0)
                px, py = L2W((u0_ + u1_) / 2, sw * 9.4)
                B_MARB.box(px, py, u1_ - u0_, 2.0, top + 0.3, top + 0.75, a); B_FLEURB.box(px, py, u1_ - u0_ - 0.6, 1.4, top + 0.75, top + 0.98, a); n_toits += 1
        if TOITS_VERTS:                                                  # LES TOITS VÉGÉTALISÉS : tout le reste du toit
            ev_ = []
            if vv < 0.34: ev_.append((0.0, 0.0, 8.7))                    # le dôme
            else:
                if JARDINS_PARTOUT:                                      # les jardinières déjà là, le long des grands côtés
                    for sw in (-1, 1):
                        u0_, u1_ = -12.0, 12.0
                        if 0.60 <= vv < 0.80 and sw == sv: u0_, u1_ = (-12.0, 3.5) if su > 0 else (-3.5, 12.0)
                        ev_.append((u0_ - 0.3, (8.3 if sw > 0 else -10.6), u1_ + 0.3, (10.6 if sw > 0 else -8.3)))
                if vv < 0.60: ev_.append((-12.8, -7.3, 5.8, 7.3))         # l'étage
                elif vv < 0.80: ev_.append((su * 10.0, sv * 7.0, 5.8))   # la tourelle
                else: ev_ += [(-10.2, -7.0, 6.2, 7.0), (9.0, 6.0, 1.6), (9.0, -6.0, 1.6)]          # la pergola, ses deux buissons
            toit_jardin(x, y, a, 13.6, 10.6, top + 0.3, ev_, k * 7 + 3)
        seule = sum(1 for q in BLOC.values() if q == BLOC.get(k)) <= 1
        if rr.random() < 0.62 and (seule or (ent and ent[0] in (0, 1))):          # colonnade à fronton, côté bas de la pente (une maison collée à une autre : seulement du côté de sa porte)
            n1, n2 = L2W(0, 15), L2W(0, -15); sgn = 1 if hz(*n1) <= hz(*n2) else -1
            top_col = min(top - 0.6, hi + 3.4)
            if ent and ent[0] in (0, 1): sgn = 1 if ent[0] == 0 else -1; top_col = min(top - 0.3, max(top_col, ent[1] + 2.7))      # la colonnade fait le porche de la porte
            if GRANDS_PARTERRES and MAISON_SGN.get(k): sgn = MAISON_SGN[k]          # le côté décidé avant de tailler le sol (les grands parterres l'ont laissé libre)
            for u in (-10.5, -3.5, 3.5, 10.5):
                px, py = L2W(u, sgn * 13.6); B_MARB.cyl(px, py, 0.95, hz(px, py) - 0.3, top_col, 8)
            px, py = L2W(0, sgn * 13.0); B_MARB.box(px, py, 25, 4.6, top_col, top_col + 0.5, a); B_MARB.prism(px, py, 25, 4.6, top_col + 0.5, 1.4, a); MAISON_COL[k] = sgn
    else:
        box(f'Jardin {k:03d} ({kind})', x, y, 28, 22, lo - 0.5, hi + 0.25, a, M['roche'], C_MAI)
        for (u, w_, ww, dd) in ((0, -11, 29, 1), (0, 11, 29, 1), (-14, 0, 1, 20.9), (14, 0, 1, 20.9)) if PETITS_MURETS else ():
            px, py = L2W(u, w_); B_MARB.box(px, py, ww, dd, hi + 0.25, hi + 1.0, a)
        if kind == 'potager':
            for i in range(3):
                for j in range(2):
                    px, py = L2W(-8.9 + i * 8.6, -5.3 + j * 10); B_BUSH.box(px, py, 7.2, 8.4, hi + 0.25, hi + 0.6, a)
        elif kind == 'jardin':
            B_BANC.cyl(x, y, 3.4, hi + 0.25, hi + 0.8, 10); B_EAU.cyl(x, y, 2.7, hi + 0.8, hi + 0.86, 10)
            for (u, w_) in ((-8.5, -6), (8.5, -6), (-8.5, 6), (8.5, 6)):
                px, py = L2W(u, w_); B_MASS.box(px, py, 7.5, 5.5, hi + 0.25, hi + 0.7, a)
            if rr.random() < 0.4:
                for u in (-11, -3.7, 3.7, 11):
                    px, py = L2W(u, -8.8); B_MARB.cyl(px, py, 0.55, hi + 0.25, hi + 2.7, 6)
                px, py = L2W(0, -8.8); B_MARB.box(px, py, 25, 2.4, hi + 2.7, hi + 2.95, a)

# ---------- végétation du plan ----------
def tree_meshes():
    out = {}
    for key in ('v0', 'v1', 'v2'):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for vtx in bm.verts: vtx.co.z = vtx.co.z * 1.15 + 2.1
        me = bpy.data.meshes.new('houppier ' + key); bm.to_mesh(me); bm.free(); me.materials.append(M[key])
        for p in me.polygons: p.use_smooth = True
        out[key] = me
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.16, radius2=0.12, depth=1.6)
    for vtx in bm.verts: vtx.co.z += 0.8
    tr = bpy.data.meshes.new('tronc'); bm.to_mesh(tr); bm.free(); tr.materials.append(M['tronc'])
    return out, tr
CROWN, TRUNK = tree_meshes()
for k, (x, y, s, t) in enumerate(D['trees']):
    key = 'v2'; r = max(0.6, s * SX * 1.7); z = hz(x, y)
    if near_path(x, y, 4.0 if s < 3.2 else 7.5) or np.hypot(STOPS[:, 0] - x, STOPS[:, 1] - y).min() < (6 if s < 3.2 else 13) or in_ge_zone(x, y, 3.0): continue
    if not ARBRES: continue                    # ni arbres ni haies de boules vertes (vues de haut, ce sont des arbres)
    if s < 3.2:   # haie, buisson
        o = bpy.data.objects.new(f'Buisson {k:03d}', CROWN[key]); o.location = (wx(x), wy(y), z - 1.3 * r); o.scale = (r, r, r * 0.8); C_VEG.objects.link(o); continue
    if not ARBRES: continue
    o = bpy.data.objects.new(f'Arbre {k:03d}', CROWN[key]); o.location = (wx(x), wy(y), z + 0.2); o.scale = (r, r, r); C_VEG.objects.link(o)
    o2 = bpy.data.objects.new(f'Arbre {k:03d} tronc', TRUNK); o2.location = (wx(x), wy(y), z - 0.2); o2.scale = (r, r, r * 1.1); C_VEG.objects.link(o2)

# ---------- balustrades et colonnades des places ----------
def balu_line(x0, y0, x1, y1, z, h=0.95, piece=4.0):
    L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / piece)); ang = math.atan2(y1 - y0, x1 - x0)
    for k in range(n):
        mx, my = x0 + (x1 - x0) * (k + .5) / n, y0 + (y1 - y0) * (k + .5) / n
        if near_path(mx, my, 6.5): continue
        B_MARB.box(mx, my, L / n + 0.1, 0.9, z, z + h, ang)
def balu_ring(cx, cy, r, z, n=56, a0=0.0, a1=2 * math.pi):
    for k in range(n):
        a = a0 + (a1 - a0) * (k + .5) / n; mx, my = cx + math.cos(a) * r, cy + math.sin(a) * r
        if near_path(mx, my, 6.5): continue
        B_MARB.box(mx, my, (a1 - a0) * r / n + 0.1, 0.9, z, z + 0.95, a + math.pi / 2)
def colonnade(x0, y0, x1, y1, z, h=4.4, step=8.0, r=1.0, beam=3.0):
    L = math.hypot(x1 - x0, y1 - y0); n = max(2, int(L / step) + 1); ang = math.atan2(y1 - y0, x1 - x0); last = None
    for k in range(n):
        px, py = x0 + (x1 - x0) * k / (n - 1), y0 + (y1 - y0) * k / (n - 1)
        if near_path(px, py, 5.5): last = None; continue
        B_MARB.cyl(px, py, r, z, z + h, 8)
        if last is not None: B_MARB.box((px + last[0]) / 2, (py + last[1]) / 2, math.hypot(px - last[0], py - last[1]) + 2 * r, beam, z + h, z + h + 0.5, ang)
        last = (px, py)

# ---------- grands lieux ----------
# Belvédère et ses jardins
rect('Belvedere terrasse', 277, 29, 393, 80, zb - 4, zb + 0.3, M['pave'])
BELV_BALU = True                        # Romain, 11 décembre, 12 h 49 : les murets autour du belvédère remplacés par une balustrade (« LES JARDINS DU BELVÉDÈRE »)
for (x0, y0, x1, y1) in ((277, 29, 278.5, 80), (391.5, 29, 393, 80), (277, 78.5, 326, 80), (344, 78.5, 393, 80)) if not BELV_BALU else ():   # pas de muret au fond : la paroi
    B_MARB.rect(x0, y0, x1, y1, zb + 0.3, zb + 1.3)
colonnade(282, 33, 388, 33, zb + 0.3, h=4.2, step=9.0)
def gs(lx, ly, cx, cy, k): return cx + (lx - cx) * k, cy + (ly - cy) * k
BELV_JARDINS = True                     # Romain, 11 décembre, 11 h 54 : les jardins du belvédère sont refaits (« LES JARDINS DU BELVÉDÈRE », plus bas)
for bx0 in (299, 343) if not BELV_JARDINS else ():
    for i in range(2):
        for j in range(2):
            x0, y0 = gs(bx0 + i * 15, 43 + j * 11, 335, 55, 1.35); x1, y1 = gs(bx0 + i * 15 + 13, 43 + j * 11 + 9, 335, 55, 1.35)
            B_MASS.rect(x0, y0, x1, y1, zb + 0.3, zb + 1.0)
for (tx, ty) in ((299, 41), (372, 41), (299, 67), (372, 67), (328, 42), (345, 42), (328, 66), (345, 66)):
    x, y = gs(tx, ty, 335, 55, 1.35)
    if not ARBRES: continue
    o = bpy.data.objects.new('Belvedere arbre', CROWN['v0']); o.location = (wx(x), wy(y), zb + 0.4); o.scale = (1.1, 1.1, 1.1); C_VEG.objects.link(o)
    o2 = bpy.data.objects.new('Belvedere arbre tronc', TRUNK); o2.location = (wx(x), wy(y), zb + 0.2); o2.scale = (1.1, 1.1, 1.2); C_VEG.objects.link(o2)
fx, fy = gs(336, 52, 335, 55, 1.35); cyl('Belvedere fontaine', fx, fy, 5, zb + 0.3, zb + 0.9, 16, M['temple']); cyl('Belvedere fontaine eau', fx, fy, 4, zb + 0.9, zb + 0.95, 16, M['eau'], C_EAU)

# Observatoire (L'Oeil)
cyl('Observatoire parvis', 509, 184, OBS_R, zo - 3, zo + 0.3, 48, M['pave'])
if OBS_ARCADES:                                                           # L'OBSERVATOIRE : LE SOCLE — un rond plein, et deux rangées d'arcades en relief tout autour
    cyl("L observatoire : le socle", 509, 184, OBS_R - 0.05, zo - OBS_SOCLE - 1.5, zo - 2.9, 48, M['bat'])
    ref_, h_ = ARC_REF, ARC_H; ARC_REF, ARC_H = zo - OBS_SOCLE, (OBS_SOCLE + 0.3) / 2.0; n_obs_ = 0; NOB_ = 28
    for k in range(NOB_):
        a0_, a1_ = 2 * math.pi * k / NOB_, 2 * math.pi * (k + 1) / NOB_; am_ = (a0_ + a1_) / 2
        xa_, ya_ = 509 + OBS_R * math.cos(a1_), 184 + OBS_R * math.sin(a1_); xb_, yb_ = 509 + OBS_R * math.cos(a0_), 184 + OBS_R * math.sin(a0_)
        n_obs_ += mur_arcades(xa_, ya_, xb_, yb_, math.cos(am_), math.sin(am_), lambda t: zo + 0.3 + 0.2, lambda t, x=xa_, y=ya_: zo - OBS_SOCLE, baie=9.0,
                              evite=lambda x, y: near_path(x, y, 5.0))
    ARC_REF, ARC_H = ref_, h_
    print("l observatoire : le socle a arcades,", n_obs_, 'arches ; la butte abaissee de', OBS_SOCLE, 'm')
balu_ring(509, 184, OBS_R - 1.5, zo + 0.3)
for k in range(20):
    a = 2 * math.pi * k / 20; cyl('Observatoire colonne', 509 + math.cos(a) * 52 * OBS_K, 184 + math.sin(a) * 52 * OBS_K, 1.7, zo + 0.3, zo + 5.3, 10, M['temple'])
def ring(name, cx, cy, r0, r1, z0, z1, material, n=48, a0=0.0, a1=2 * math.pi, collection=None):
    vs = []; fs = []; closed = abs((a1 - a0) - 2 * math.pi) < 1e-6; m = n if closed else n + 1
    for k in range(m):
        a = a0 + (a1 - a0) * k / n
        for (r, z) in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)): vs.append((wx(cx + math.cos(a) * r), wy(cy + math.sin(a) * r), z))
    for k in range(n if closed else n):
        b0 = 4 * k; b1 = 4 * ((k + 1) % m)
        if not closed and k == n: break
        for (p, q) in ((0, 1), (1, 2), (2, 3), (3, 0)): fs.append((b0 + p, b0 + q, b1 + q, b1 + p))
    if not closed: fs.append((0, 1, 2, 3)); fs.append((4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n))
    return add_mesh(name, vs, fs, material, collection or C_BAT)
ring('Observatoire anneau', 509, 184, 49 * OBS_K, 55 * OBS_K, zo + 5.3, zo + 6.0, M['temple'])
cyl('Observatoire tour', 509, 184, 26 * OBS_K, zo + 0.3, zo + 9, 32, M['bat'])
if 'Observatoire' in ENT_SPEC: e = ENT_SPEC['Observatoire']; porte(509 + (26 * OBS_K - 0.3) * e[2], 184 + (26 * OBS_K - 0.3) * e[3], e[2], e[3], zo + 0.3, larg=7.0, haut=2.8)      # la porte de la tour, face à l'arrivée du chemin
B_MARB.cyl(509, 184, 27.5 * OBS_K, zo + 9, zo + 9.5, 32)
B_DOME.dome(509, 184, 26 * OBS_K, zo + 9.5, n=32, m=10)
# ---------- LE KIOSQUE DE LA PLACE DU PONT — Romain, 11 décembre, 9 h 07 : « mettre un grand kiosque dessus » ; « et tu vois, faire en sorte qu'il soit joli ».
# Un kiosque rond de 6 m de diamètre au milieu de la place ronde : une colonne de marbre tous les 15° sur son cercle, sauf devant les cinq chemins (on passe
# dessous sans rien heurter) ; chapiteaux dorés, un anneau de marbre et sa frise dorée, une coupole bleue, une lanterne à colonnettes et sa flèche dorée ;
# au sol, un cercle de marbre et une étoile à huit branches ; au bord de la place, au-dessus de l'eau, une balustrade entre les chemins.
KQ = (358.0, 262.0); KQ_R = 15.0; KQ_PL = PONT_ROND[2]
kq_dirs = []
for p_ in PATHS:
    P_ = p_['P']
    for a_, b_ in ((P_[0], P_[1]), (P_[-1], P_[-2])):
        if math.hypot(a_[0] - KQ[0], a_[1] - KQ[1]) < 3.0: kq_dirs.append((math.atan2(b_[1] - a_[1], b_[0] - a_[0]), p_['w']))
def kq_libre(a, R, marge):
    return all(abs((a - d_ + math.pi) % (2 * math.pi) - math.pi) >= math.asin(min(1.0, (w_ / 2 + marge) / R)) for d_, w_ in kq_dirs)
# Romain, 11 décembre, 10 h 42 : « j'aimerais qu'il y ait 2 colonnes sur chaque zone où il n'y a pas d'accès… devant chaque petit muret, il faut qu'il y ait
# des colonnes ; là, il y a un petit muret sans colonne : tu me mets 2 colonnes ». Donc : entre deux chemins, devant chaque bout de balustrade du bord,
# exactement deux colonnes, chacune au quart de la place libre ; là où la place est trop étroite (le muret de l'est, entre le chemin de l'est et celui du
# sud-est), deux colonnes jumelles, serrées l'une contre l'autre (leurs socles se touchent), sans entrer dans le passage des chemins (leur fût en reste à 14 cm).
n_kq = 0; KQ_COLS = []
def kq_lat(a, d_, w_): return KQ_R * abs(math.sin((a - d_ + math.pi) % (2 * math.pi) - math.pi)) - w_ / 2          # à combien du bord du chemin
for i_, (d0, w0) in enumerate(sorted(kq_dirs)):
    d1, w1 = sorted(kq_dirs)[(i_ + 1) % len(kq_dirs)]
    if d1 <= d0: d1 += 2 * math.pi
    b0 = d0 + math.asin(min(1.0, (w0 / 2 + 1.5) / (KQ_PL - 1.0))); b1 = d1 - math.asin(min(1.0, (w1 / 2 + 1.5) / (KQ_PL - 1.0)))
    if b1 - b0 < 0.15: continue                                          # pas de balustrade entre ces deux chemins (trop près) : pas de colonnes
    a0 = d0 + math.asin(min(1.0, (w0 / 2 + 1.6) / KQ_R)); a1 = d1 - math.asin(min(1.0, (w1 / 2 + 1.6) / KQ_R)); F_ = a1 - a0
    if F_ / 2 >= 0.24: KQ_COLS += [a0 + F_ / 4, a1 - F_ / 4]; continue
    m_ = (a0 + a1) / 2; c2_ = [m_ - 1.05 / KQ_R, m_ + 1.05 / KQ_R]
    if min(kq_lat(c2_[0], d0, w0), kq_lat(c2_[1], d1, w1)) < 0.7: print('ATTENTION : kiosque, pas de place pour deux colonnes entre deux chemins'); continue
    KQ_COLS += c2_
for a in KQ_COLS:
    x, y = KQ[0] + math.cos(a) * KQ_R, KQ[1] + math.sin(a) * KQ_R; n_kq += 1
    B_MARB.cyl(x, y, 1.6, KQ_Z, KQ_Z + 0.3, 8); B_MARB.cyl(x, y, 1.0, KQ_Z + 0.3, KQ_Z + 4.0, 12); B_GOLD.cyl(x, y, 1.0, KQ_Z + 4.0, KQ_Z + 4.25, 8, r_top=1.5)
ring('Kiosque du pont : anneau', KQ[0], KQ[1], KQ_R - 1.7, KQ_R + 1.7, KQ_Z + 4.25, KQ_Z + 4.95, M['temple'], n=64)
ring('Kiosque du pont : frise doree', KQ[0], KQ[1], KQ_R + 1.7, KQ_R + 1.95, KQ_Z + 4.45, KQ_Z + 4.7, M['gold'], n=64)
ring('Kiosque du pont : corniche', KQ[0], KQ[1], KQ_R - 1.0, KQ_R + 2.4, KQ_Z + 4.95, KQ_Z + 5.15, M['temple'], n=64)
B_DOME.dome(KQ[0], KQ[1], KQ_R + 1.8, KQ_Z + 5.15, n=40, m=12, squash=0.55)
kq_haut = KQ_Z + 5.15 + (KQ_R + 1.8) * SX * 0.55
for k in range(8):                                                       # la lanterne : huit colonnettes, une petite coupole, la flèche
    a = 2 * math.pi * (k + 0.5) / 8; B_MARB.cyl(KQ[0] + math.cos(a) * 3.2, KQ[1] + math.sin(a) * 3.2, 0.35, kq_haut - 0.3, kq_haut + 1.0, 6)
B_MARB.cyl(KQ[0], KQ[1], 4.0, kq_haut + 1.0, kq_haut + 1.2, 16); B_DOME.dome(KQ[0], KQ[1], 3.8, kq_haut + 1.2, n=16, m=5, squash=0.8)
B_GOLD.cyl(KQ[0], KQ[1], 0.6, kq_haut + 1.2 + 3.8 * SX * 0.8 - 0.1, kq_haut + 1.2 + 3.8 * SX * 0.8 + 1.5, 6, r_top=0.06)
B_GOLD.cyl(KQ[0], KQ[1], 0.9, kq_haut + 1.2 + 3.8 * SX * 0.8 + 0.3, kq_haut + 1.2 + 3.8 * SX * 0.8 + 0.55, 8)
ring('Kiosque du pont : cercle de marbre au sol', KQ[0], KQ[1], KQ_R - 0.8, KQ_R + 2.2, KQ_Z + 0.025, KQ_Z + 0.045, M['temple'], n=64)      # (posé 2 cm au-dessus : la mesure des chemins doit voir le sol dessous)
for k in range(8):                                                       # l'étoile à huit branches, au sol (on marche dessus : 3 cm)
    a = 2 * math.pi * k / 8 + math.pi / 8; L_ = KQ_R - 3.0
    vs_ = [(wx(KQ[0]), wy(KQ[1]), KQ_Z + 0.035), (wx(KQ[0] + math.cos(a - 0.13) * 4.0), wy(KQ[1] + math.sin(a - 0.13) * 4.0), KQ_Z + 0.035),
           (wx(KQ[0] + math.cos(a) * L_), wy(KQ[1] + math.sin(a) * L_), KQ_Z + 0.035), (wx(KQ[0] + math.cos(a + 0.13) * 4.0), wy(KQ[1] + math.sin(a + 0.13) * 4.0), KQ_Z + 0.035)]
    add_mesh(f'Kiosque du pont : etoile {k + 1}', vs_, [(0, 1, 2, 3)], M['gold'], C_DEC)
angs_ = sorted(kq_dirs)                                                  # la balustrade du bord, entre les chemins
for i_ in range(len(angs_)):
    (d0, w0), (d1, w1) = angs_[i_], angs_[(i_ + 1) % len(angs_)]
    if d1 <= d0: d1 += 2 * math.pi
    a0 = d0 + math.asin(min(1.0, (w0 / 2 + 1.5) / (KQ_PL - 1.0))); a1 = d1 - math.asin(min(1.0, (w1 / 2 + 1.5) / (KQ_PL - 1.0)))
    if a1 - a0 < 0.15: continue
    ring(f'Place du pont : balustrade {i_ + 1}', KQ[0], KQ[1], KQ_PL - 1.6, KQ_PL - 0.4, KQ_Z, KQ_Z + 0.95, M['temple'], n=max(4, int((a1 - a0) / 0.12)), a0=a0, a1=a1)
print('le kiosque de la place du pont :', n_kq, 'colonnes,', len(kq_dirs), 'chemins')
cyl("Observatoire l'oeil", 509, 184, 5.5, zo + 9.5 + 26 * OBS_K * SX - 0.3, zo + 9.5 + 26 * OBS_K * SX + 0.4, 16, M['cristal'])

# Amphithéâtre (La Lyre) : gradins au nord, scène au sud ; colonnade au sommet du mur du fond ; la scène ouverte sur le parc
radii = [20, 28, 36, 44, 52, 60]
for i in range(5): ring(f'Amphitheatre gradin {i+1}', 140, 196, radii[i], radii[i + 1], za - 1, za + 0.7 * (i + 1), M['bat'], n=28, a0=math.pi, a1=2 * math.pi)
ring('Amphitheatre mur du fond', 140, 196, 60, 63, za - 1, za + 6.5, M['bat'], n=28, a0=math.pi, a1=2 * math.pi)
for k in range(15):
    a = math.pi + math.pi * (k + .5) / 15; cyl('Amphitheatre colonne', 140 + math.cos(a) * 61.5, 196 + math.sin(a) * 61.5, 1.2, za + 6.5, za + 10.0, 8, M['temple'])
ring('Amphitheatre entablement', 140, 196, 59.5, 63.5, za + 10.0, za + 10.6, M['temple'], n=28, a0=math.pi, a1=2 * math.pi)
rect('Amphitheatre scene', 108, 198, 172, 220, za - 1, za + 1.0, M['pave'])
# la fontaine de la scène (« LA FONTAINE DE LA SCÈNE ») : un grand bassin rond, une vasque à deux étages, un jet ; puis les quatre bassins en cascade jusqu'au lac
zf_ = LV['fontaine']
ring('Fontaine de la scene, margelle', FONT_C[0], FONT_C[1], FONT_R - 1.0, FONT_R, zf_ - 0.2, zf_ + 0.65, M['temple'])
cyl('Fontaine de la scene, eau', FONT_C[0], FONT_C[1], FONT_R - 1.0, zf_ - 0.2, zf_ + 0.45, 32, M['eau'], C_EAU)
cyl('Fontaine de la scene, pied', FONT_C[0], FONT_C[1], 1.6, zf_ + 0.45, zf_ + 1.9, 12, M['temple'])
cyl('Fontaine de la scene, grande vasque', FONT_C[0], FONT_C[1], 5.0, zf_ + 1.9, zf_ + 2.3, 20, M['temple'], r_top=6.0)
cyl('Fontaine de la scene, eau de la grande vasque', FONT_C[0], FONT_C[1], 5.6, zf_ + 2.25, zf_ + 2.32, 20, M['eau'], C_EAU)
cyl('Fontaine de la scene, colonnette', FONT_C[0], FONT_C[1], 0.8, zf_ + 2.3, zf_ + 3.4, 10, M['temple'])
cyl('Fontaine de la scene, petite vasque', FONT_C[0], FONT_C[1], 2.2, zf_ + 3.4, zf_ + 3.7, 16, M['temple'], r_top=2.8)
cyl('Fontaine de la scene, jet', FONT_C[0], FONT_C[1], 0.35, zf_ + 3.7, zf_ + 5.2, 8, M['eau'], C_EAU)
pr_ = (z_haut + 0.25)
for k_, (bx, by, bz) in enumerate(CASC):
    ang_ = math.atan2(cy1 - cy0, cx1 - cx0)
    box(f'Fontaine de la scene, cascade {k_ + 1} (bassin)', bx, by, 7.2, 6.0, bz - 0.9, bz + 0.25, ang_, M['temple'])
    box(f'Fontaine de la scene, cascade {k_ + 1} (eau)', bx, by, 6.0, 4.8, bz + 0.2, bz + 0.27, ang_, M['eau'], C_EAU)
    ux_, uy_ = math.cos(ang_), math.sin(ang_); fx_, fy_ = bx - ux_ * 3.4, by - uy_ * 3.4          # la chute d'eau qui y tombe, depuis le bassin d'au-dessus
    box(f'Fontaine de la scene, cascade {k_ + 1} (chute)', fx_, fy_, 0.5, 3.2, bz + 0.25, pr_ - 0.02, ang_, M['eau'], C_EAU); pr_ = bz + 0.27
# le bassin miroir au pied de l'observatoire (« LE BASSIN MIROIR »), d'où part le ruisseau
zmi_ = LV['miroir']
rect('Bassin miroir, margelle', MIROIR[0] - 1.0, MIROIR[1] - 1.0, MIROIR[2] + 1.0, MIROIR[3] + 1.0, zmi_ - 0.6, zmi_ + 0.4, M['temple'])
rect('Bassin miroir, eau', MIROIR[0], MIROIR[1], MIROIR[2], MIROIR[3], zmi_ + 0.35, zmi_ + 0.42, M['miroir'], C_EAU)
# Romain, 11 décembre, 1 h 50 : « l'amphithéâtre, il y a une sorte de scène avec des arches devant. Enlève les 4 colonnes avec le panneau. Mets juste la scène
# et c'est tout. » (les 4 colonnes, le linteau et le fronton devant la scène sont enlevés)

# Parc de la Lyre : kiosque à musique
zk = ENT_ZK
cyl('Kiosque socle', 172, 298, 10, zk - 0.5, zk + 0.5, 8, M['temple'])
for k in range(8):
    a = k * math.pi / 4 + .39; cyl('Kiosque colonne', 172 + math.cos(a) * 8.5, 298 + math.sin(a) * 8.5, .7, zk + 0.5, zk + 3.6, 6, M['temple'])
B_MARB.cyl(172, 298, 10.5, zk + 3.6, zk + 4.0, 8); B_DOME.dome(172, 298, 9.5, zk + 4.0, n=8, m=4, squash=0.8); B_GOLD.cyl(172, 298, 0.6, zk + 5.3, zk + 6.4, 5, r_top=0.08)

# Grand marché
rect('Marche dalle', 332, 396, 400, 468, zm - 3, zm + 0.15, M['pave'])
for (px, py) in ((338, 400), (350, 400), (362, 400), (338, 410), (350, 410), (362, 410)): cyl('Halle colonne', px, py, .9, zm, zm + 4.5, 8, M['temple'])
rect('Halle toit', 335.5, 397.5, 364.5, 412.5, zm + 4.5, zm + 5.1, M['toit']); B_MARB.prism(350, 405, 29, 15, zm + 5.1, 2.0, 0.0)
rect('Four a pain', 383, 399, 396, 410, zm, zm + 2.6, M['bat']); cyl('Four a pain dome', 389.5, 404.5, 5.2, zm + 2.6, zm + 4.2, 12, M['toit'], r_top=1.2); cyl('Four a pain feu', 389.5, 411, 1.5, zm + 0.4, zm + 1.2, 8, M['feu'])
# les étals : plus bas (LE MARCHÉ ÉTALÉ), sur la place et le long des rues autour
cyl('Marche fontaine', 366, 434, 5, zm + 0.15, zm + 0.9, 16, M['temple']); cyl('Marche fontaine eau', 366, 434, 4.2, zm + 0.9, zm + 0.95, 16, M['eau'], C_EAU)
if not BALCONS_MARCHE: colonnade(401.5, 398, 401.5, 466, zm + 0.15, h=4.4)      # (11 décembre : remplacée par les balcons du marché)
if not GRAND_ESCALIER: colonnade(334, 469.5, 398, 469.5, zm + 0.15, h=4.4)      # le grand escalier monte juste derrière : le marché s'ouvre au sud sur son esplanade
balu_line(332, 396, 400, 396, zm + 0.15)
rect('Ponton', 304, 426, 333, 433, -0.1, 0.15, M['bois'], C_DIV)
rect('Petit marche de la serre', *PSERRE, LV['pserre'] - 2.5, LV['pserre'] + 0.15, M['pave'])
box('Barque', 271, 472, 18, 6, -0.45, 0.05, math.radians(124), M['bois'], C_DIV)       # elle descend un peu le canal : le pont du marché passe là où elle était

# bâtiments du village
building('Auberge', 272, 211, 328, 247, 9.0)
building('Forge', 367, 91, 409, 122, 6.0, dome=False); cyl('Forge cheminee', 400.6, 100.2, 4, hz(400, 100), hz(400, 100) + 11.5, 10, M['bat']); cyl('Forge feu', 400.6, 100.2, 2.6, hz(400, 100) + 11.5, hz(400, 100) + 11.8, 10, M['feu'])
building('Fonderie', 261, 130, 311, 162, 7.0, dome=False); cyl('Fonderie four', 321, 145, 8, hz(321, 145) - 0.5, hz(321, 145) + 12.5, 14, M['bat'], r_top=5); cyl('Fonderie feu', 321, 145, 4.2, hz(321, 145) + 12.5, hz(321, 145) + 12.8, 12, M['feu'])
# Romain, vers 23 h 52 : le moulin « est tout de travers, il rentre à moitié dans le pont […] le remettre un peu droit par rapport à son moulin » : il recule de
# 3 m vers le nord (il ne touche plus le pont) et sa roue est droite, contre son mur, dans le canal
building('Moulin', 282, 353, 316, 379, 5.5, side='o')
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=2.6, radius2=2.6, depth=1.1)
me = bpy.data.meshes.new('Moulin roue'); bm.to_mesh(me); bm.free(); me.materials.append(M['bois'])
o = bpy.data.objects.new('Moulin roue', me); o.location = (wx(320.0), wy(366), 0.9); o.rotation_euler = (0, math.pi / 2, 0); C_BAT.objects.link(o)
zl = ENT_ZL
for (px, py) in ((142, 584), (170, 584), (142, 601), (170, 601)): cyl('Lavoir colonne', px, py, .8, zl - 0.3, zl + 2.8, 8, M['temple'])
rect('Lavoir toit', 139, 581, 173, 604, zl + 2.8, zl + 3.2, M['toit']); B_MARB.prism(156, 592.5, 34, 23, zl + 3.2, 1.6, 0.0); rect('Lavoir bassin', 145, 587, 167, 598, zl - 0.2, zl + 0.2, M['eau'], C_EAU)
building('Ecole des apprentis', 578, 522, 620, 550, 8.0)
if PETITS_MURETS: balu_line(578, 565, 620, 565, hz(599, 558))
building('Maison du conseil', 459, 293, 505, 324, 9.5, side='s')
building('Atelier des golems', 584, 97, 651, 131, 8.0, side='s')
for (px, py) in ((592, 142), (604, 146), (636, 141), (645, 146)): cyl('Atelier piece', px, py, 2.6, hz(px, py), hz(px, py) + 0.5, 10, M['automate'], C_DIV)
building('Arsenal', 494, 452, 567, 478, 8.5, side='s')
zy = hz(530, 492)
if PETITS_MURETS: balu_line(494, 501, 567, 501, zy)
box('Baliste affut', 517, 492, 4, 12, zy, zy + 1.2, 0, M['bois'], C_DIV); box('Baliste arc', 517, 488, 20, 1.5, zy + 1.1, zy + 1.5, 0, M['bois'], C_DIV)
for k in range(5): box('Carreaux', 541 + k * 5, 492, 1.2, 10, zy, zy + 0.5, 0, M['pilier'], C_DIV)
# LE GRAND LABORATOIRE (l'atelier des alchimistes) — Romain, 11 décembre, 17 h 54, à la voix : « que tu élargisses l'atelier d'alchimie… qui est derrière la
# serre… jusqu'à ce qu'il touche quasiment les autres bâtiments qui sont à sa droite et à sa gauche » ; 18 h 03, son image de référence : un palais de marbre
# blanc et d'or, une galerie d'arches au rez-de-chaussée et une terrasse à balustres dessus, des fenêtres cintrées à l'étage, un avant-corps à colonnes et à
# fronton au milieu, un grand dôme sur un tambour à colonnes, des toits d'ardoise bleu-gris, une haute cheminée de marbre à anneaux dorés qui fume, de petites
# cheminées de laiton, une cour à balustres devant, avec ses alambics. Vu de la serre, il s'étend maintenant du nord au sud (y = 447 → 513), presque jusqu'à
# ses deux voisins ; sa façade et sa porte regardent l'allée, à l'est (la porte au milieu, sous l'arche du milieu ; le chemin d'entrée traverse la cour).
e_lb_ = ENT_BAT.get('Grand laboratoire')
lo_lb_, hi_lb_ = ground_minmax(65.0, 480.0, 68.0, 66.0)
ZP_LB = e_lb_[3] if e_lb_ else hi_lb_; lo_lb_ = min(lo_lb_, ZP_LB - 0.3)
Z1_LB, Z2_LB = ZP_LB + 4.6, ZP_LB + 8.8                                    # le dessus de la galerie (la terrasse) ; la corniche
B_ARDL = Batch("Grand laboratoire : toits d'ardoise", mat('ardoise bleu-gris', (0.34, 0.40, 0.50)), C_BAT)
B_FUM = Batch('Grand laboratoire : la fumee de la grande cheminee', mat('fumee', (0.80, 0.80, 0.82)), C_BAT, smooth=True)
rect('Grand laboratoire', 31, 449, 99, 511, lo_lb_ - 0.6, Z2_LB, M['temple'], C_BAT)
B_MARB.rect(30, 448, 100, 512, Z2_LB - 0.05, Z2_LB + 0.4)                   # la corniche
B_ARDL.prism(64.5, 480, 63.0, 69.0, Z2_LB + 0.4, 3.0, math.pi / 2)            # le grand toit d'ardoise (le faîte du nord au sud)
# la galerie d'arches du rez-de-chaussée, et la terrasse au-dessus
B_NICHE.rect(31.5, 449.5, 99.05, 510.5, ZP_LB, Z1_LB - 0.4)                  # (le fond, dans l'ombre, derrière les arches)
rect('Grand laboratoire : la galerie (sol)', 99, 448.5, 103.8, 511.5, lo_lb_ - 0.5, ZP_LB, M['pave'], C_BAT)
arcades(B_MARB, 103.0, 449.0, 103.0, 511.0, ZP_LB, 2.4, 5, ep=1.4, z_haut=Z1_LB, z_bas=lo_lb_ - 0.5)
B_MARB.rect(99, 448.0, 104.2, 512.0, Z1_LB - 0.35, Z1_LB)                     # le plafond de la galerie, le sol de la terrasse
B_MARB.rect(99, 447.6, 104.2, 449.0, lo_lb_ - 0.5, Z1_LB); B_MARB.rect(99, 511.0, 104.2, 512.4, lo_lb_ - 0.5, Z1_LB)     # les deux bouts de la galerie
for (a0_, b0_, a1_, b1_) in ((103.2, 448.0, 104.2, 512.0), (99.5, 448.0, 104.2, 449.0), (99.5, 511.0, 104.2, 512.0)): B_MARB.rect(a0_, b0_, a1_, b1_, Z1_LB, Z1_LB + 0.95)   # la balustrade de la terrasse
for y_ in np.linspace(449.5, 511.5, 12): B_MARB.box(103.7, y_, 1.2, 1.2, Z1_LB, Z1_LB + 1.15)
B_GOLD.rect(103.05, 448.0, 104.35, 512.0, Z1_LB - 0.55, Z1_LB - 0.35)          # un filet d'or sous la terrasse
if e_lb_: porte(99.0, e_lb_[2], 1, 0, ZP_LB, larg=6.5, haut=3.0)
# l'étage : cinq fenêtres cintrées (au-dessus des arches), encadrées de marbre, une clé d'or
def fen_lb_(y, z0, z1, l):
    B_MARB.box(99.25, y, 0.5, l + 1.4, z0 - 0.3, z1 + 0.45); B_PORTE.box(99.55, y, 0.5, l, z0, z1)
    B_PORTE.cyl(99.55, y, l / 2, z1 - 0.01, z1 + 0.01, 8); B_GOLD.box(99.6, y, 0.6, 1.0, z1 + 0.15, z1 + 0.75)
for y_ in (455.2, 467.6, 492.4, 504.8): fen_lb_(y_, Z1_LB + 0.8, Z1_LB + 2.8, 4.6)
# l'avant-corps du milieu : deux colonnes à chapiteaux d'or, une grande fenêtre, un médaillon d'or, le fronton
B_MARB.rect(97.0, 472.5, 100.4, 487.5, Z1_LB, Z2_LB + 1.6); B_MARB.rect(96.6, 472.0, 100.8, 488.0, Z2_LB + 1.3, Z2_LB + 1.7)
for y_ in (473.6, 486.4):
    B_MARB.cyl(101.2, y_, 1.05, Z1_LB, Z2_LB + 1.1, 10); B_GOLD.box(101.2, y_, 2.4, 2.4, Z2_LB + 1.0, Z2_LB + 1.35); B_MARB.box(101.2, y_, 2.6, 2.6, Z1_LB, Z1_LB + 0.3)
B_MARB.rect(100.4, 472.4, 102.6, 487.6, Z2_LB + 1.3, Z2_LB + 1.75)
B_MARB.box(100.55, 480.0, 0.4, 7.4, Z1_LB + 0.6, Z1_LB + 3.6); B_PORTE.box(100.8, 480.0, 0.4, 6.0, Z1_LB + 0.7, Z1_LB + 3.2); B_PORTE.cyl(100.8, 480.0, 3.0, Z1_LB + 3.19, Z1_LB + 3.21, 10)
vs_m_ = []; n_m_ = 14                                                    # le médaillon : un disque d'or, à plat sur la façade
for xf_ in (100.45, 100.85):
    for k_ in range(n_m_): a_ = 2 * math.pi * k_ / n_m_; vs_m_.append((wx(xf_), wy(480.0 + 5.0 * math.cos(a_)), Z2_LB + 0.15 + 1.0 * math.sin(a_)))
B_GOLD._add(vs_m_, [tuple(range(n_m_)), tuple(range(2 * n_m_ - 1, n_m_ - 1, -1))] + [(k_, (k_ + 1) % n_m_, n_m_ + (k_ + 1) % n_m_, n_m_ + k_) for k_ in range(n_m_)])
B_MARB.prism(99.8, 480.0, 6.4, 16.8, Z2_LB + 1.75, 1.7, 0.0); B_GOLD.box(102.9, 480.0, 0.4, 1.2, Z2_LB + 1.75, Z2_LB + 3.8)
# le grand dôme, sur un tambour à colonnes (au sud, du côté de la façade)
TX_, TY_, TR_ = 78.0, 497.0, 8.0
B_MARB.cyl(TX_, TY_, TR_ + 1.6, Z2_LB, Z2_LB + 1.2, 16); B_MARB.cyl(TX_, TY_, TR_ - 0.6, Z2_LB + 1.2, Z2_LB + 4.4, 16)
for k_ in range(12):
    a_ = 2 * math.pi * k_ / 12; B_MARB.cyl(TX_ + (TR_ + 0.6) * math.cos(a_), TY_ + (TR_ + 0.6) * math.sin(a_), 0.55, Z2_LB + 1.2, Z2_LB + 4.2, 8)
    B_PORTE.box(TX_ + (TR_ - 0.5) * math.cos(a_ + math.pi / 12), TY_ + (TR_ - 0.5) * math.sin(a_ + math.pi / 12), 0.5, 2.2, Z2_LB + 1.8, Z2_LB + 3.6, a_ + math.pi / 12)
B_GOLD.cyl(TX_, TY_, TR_ + 1.3, Z2_LB + 4.2, Z2_LB + 4.6, 16); B_MARB.cyl(TX_, TY_, TR_ + 1.1, Z2_LB + 4.6, Z2_LB + 5.2, 16)
B_DOME.dome(TX_, TY_, TR_, Z2_LB + 5.2, n=16, m=6)
B_MARB.cyl(TX_, TY_, 1.6, Z2_LB + 5.2 + TR_ * SX - 0.2, Z2_LB + 5.2 + TR_ * SX + 1.0, 8); B_DOME.dome(TX_, TY_, 1.8, Z2_LB + 5.2 + TR_ * SX + 1.0)
B_GOLD.cyl(TX_, TY_, 0.5, Z2_LB + 5.2 + TR_ * SX + 1.3, Z2_LB + 5.2 + TR_ * SX + 2.6, 6, r_top=0.1)
# deux petites tourelles à dôme aux coins de la façade
for y_ in (452.5, 507.5):
    B_MARB.rect(88.0, y_ - 4.5, 98.0, y_ + 4.5, Z2_LB, Z2_LB + 1.6); dome_on(93.0, y_, 3.8, Z2_LB + 1.6)
# LA GRANDE CHEMINÉE de marbre à anneaux dorés (au nord, côté façade), qui fume
CH_X, CH_Y = 78.0, 457.0; zc0_, zc1_ = Z2_LB + 0.4, Z2_LB + 15.5
B_MARB.rect(CH_X - 5.5, CH_Y - 5.5, CH_X + 5.5, CH_Y + 5.5, Z2_LB, Z2_LB + 2.0); B_GOLD.rect(CH_X - 5.7, CH_Y - 5.7, CH_X + 5.7, CH_Y + 5.7, Z2_LB + 2.0, Z2_LB + 2.35)
cyl('Laboratoire : la grande cheminee', CH_X, CH_Y, 4.4, Z2_LB + 2.35, zc1_, 16, M['temple'], C_BAT, r_top=3.7)
for zk_ in (Z2_LB + 3.4, Z2_LB + 7.5, Z2_LB + 11.5): B_GOLD.cyl(CH_X, CH_Y, 4.8 - 0.06 * (zk_ - Z2_LB), zk_, zk_ + 0.55, 16)     # les anneaux dorés
B_GOLD.cyl(CH_X, CH_Y, 4.3, zc1_, zc1_ + 1.1, 16, r_top=4.9); B_MARB.cyl(CH_X, CH_Y, 4.9, zc1_ + 1.1, zc1_ + 1.4, 16)
cyl('Laboratoire : la lueur dans la cheminee', CH_X, CH_Y, 3.4, zc1_ + 1.3, zc1_ + 1.45, 12, mat('lueur verte', (0.45, 0.95, 0.78), emit=3), C_BAT)
rf_ = random.Random(211)                                                   # la fumée : des boules qui montent et grossissent, poussées vers le sud
for k_ in range(9):
    t_ = k_ / 8; r_ = 3.2 + 7.0 * t_; x_ = CH_X + rf_.uniform(-1.5, 1.5) + 4.0 * t_; y_ = CH_Y + 22.0 * t_ ** 1.3 + rf_.uniform(-1.5, 1.5); z_ = zc1_ + 1.6 + 7.5 * t_
    B_FUM.blob(x_, y_, z_, r_ * SX, 0.8)
for (xc_, yc_) in ((48.0, 455.0), (48.0, 505.0), (60.0, 455.0)):          # trois petites cheminées de laiton, sur le toit
    zr_ = Z2_LB + 0.4 + 3.0 * (1 - abs(xc_ - 64.5) / 34.5)
    cyl('Laboratoire : petite cheminee de laiton', xc_, yc_, 1.5, zr_ - 0.5, zr_ + 3.2, 10, M['automate'], C_BAT); B_GOLD.cyl(xc_, yc_, 2.0, zr_ + 3.2, zr_ + 3.7, 10)
# la cour devant : deux ailes dallées à balustres, le chemin d'entrée entre elles ; ses alambics
for (a0_, b0_, a1_, b1_) in LAB_COUR:
    rect('Grand laboratoire : la cour', a0_ + 0.8, b0_, a1_, b1_, lo_lb_ - 0.5, ZP_LB, M['pave'], C_BAT)
    B_MARB.rect(a1_ - 0.9, b0_, a1_, b1_, ZP_LB, ZP_LB + 0.9)
    yi_ = b1_ if b0_ < 480 else b0_; B_MARB.rect(a0_ + 0.8, yi_ - 0.45, a1_, yi_ + 0.45, ZP_LB, ZP_LB + 0.9)
    for (xb_, yb_) in ((a1_ - 0.45, b0_ + 0.5), (a1_ - 0.45, b1_ - 0.5), (a0_ + 1.3, yi_)): B_MARB.box(xb_, yb_, 1.3, 1.3, ZP_LB, ZP_LB + 1.15)
for (xa_, ya_) in ((108.0, 455.0), (108.0, 462.5), (108.0, 497.5), (108.0, 505.0)):   # les alambics : une panse de laiton, un col, un bec
    B_GOLD.cyl(xa_, ya_, 2.0, ZP_LB, ZP_LB + 0.3, 10); cyl('Alambic', xa_, ya_, 2.4, ZP_LB + 0.3, ZP_LB + 1.5, 10, M['automate'], C_DIV, r_top=1.6)
    cyl('Alambic', xa_, ya_, 0.6, ZP_LB + 1.5, ZP_LB + 2.6, 8, M['automate'], C_DIV, r_top=0.4); box('Alambic', xa_ - 1.4, ya_, 3.0, 0.5, ZP_LB + 2.4, ZP_LB + 2.6, 0.0, M['automate'], C_DIV)
BAT_COTE['Grand laboratoire'] = 'e'
print('le grand laboratoire : porte a', round(ZP_LB, 2), 'm', ('(y ' + str(round(e_lb_[2], 1)) + ')') if e_lb_ else '(PAS D ENTREE)', '; terrasse', round(Z1_LB, 2), '; corniche', round(Z2_LB, 2), '; haut de la cheminee', round(zc1_ + 1.4, 1))
# Serres du Chaudron
if 'Serre' in ENT_BAT: e = ENT_BAT['Serre']; porte(e[1], e[2], COTES[e[0]][0], COTES[e[0]][1], e[3], larg=6.0, haut=2.4)
rect('Serre', SERRE[0], SERRE[1], SERRE[2], SERRE[3], zs - 0.4, zs + 3.6, M['verre']); rect('Serre faite', SERRE[0], (SERRE[1] + SERRE[3]) / 2 - 6, SERRE[2], (SERRE[1] + SERRE[3]) / 2 + 6, zs + 3.6, zs + 5.0, M['verre'])
for xx in np.linspace(SERRE[0] + 0.5, SERRE[2] - 0.5, 8):
    for yy in (SERRE[1] - 0.8, SERRE[3] + 0.8): B_MARB.cyl(xx, yy, 0.6, zs - 0.4, zs + 3.8, 6)
# Thermes (zt reprend la hauteur des thermes : la variable sert à d'autres calculs plus haut — c'est pour ça qu'ils « volaient »)
zt = LV['thermes']
rect('Thermes sol', 30, 150, 70, 228, zt - 2, zt + 0.3, M['pave'])
for (x0, y0, x1, y1) in ((30, 150, 70, 152), (30, 226, 70, 228), (30, 150, 32, 228)): rect('Thermes mur', x0, y0, x1, y1, zt + 0.3, zt + 4.5, M['bat'])
for k in range(8): cyl('Thermes colonne', 69, 154 + k * 10.3, 1.2, zt + 0.3, zt + 4.5, 8, M['temple'])
rect('Thermes linteau', 67.5, 150, 70.5, 228, zt + 4.5, zt + 5.1, M['temple']); dome_on(50, 152, 6, zt + 4.5); dome_on(50, 226, 6, zt + 4.5)
for py in (156, 192): rect('Thermes bassin', 35, py, 65, py + 30, zt + 0.3, zt + 0.42, M['eau'], C_EAU)
# Hangar : les golems d'Elyra endormis, marqués du corbeau de Grosbec (Bible 0b.7 quater) — jusqu'au 11 décembre, 13 h 09 : le hangar est maintenant sous le
# palais (« LE HANGAR DES GOLEMS SOUS LE PALAIS »). À sa place (Romain, 13 h 40 : « un atelier des golems, pourquoi pas » ; 13 h 42 : « un bâtiment un petit peu
# original, avec une horloge, et 2 moulins de chaque côté, ça peut être sympa ») : LA GRANDE HORLOGE DE L'ATELIER DES GOLEMS (l'atelier des golems voisin,
# au sud, en fait partie) : une longue halle basse, au milieu de sa façade ouest une tour carrée à grande horloge dorée et clocheton à dôme (la porte est à
# son pied, là où était celle du hangar), et à chaque bout de la façade un moulin : une tour ronde, son toit en cône, ses quatre ailes de bois tournées vers
# l'ouest. Un jardin sur le toit de la halle.
if HANGAR_SOUS_PALAIS:
    zg_ = zh + 0.1
    rect("Atelier des golems : la halle", 566, 36, 648, 82, zh - 1.0, zg_ + 7.0, M['bat']); rect("Atelier des golems : la halle, toit", 564.5, 34.5, 649.5, 83.5, zg_ + 7.0, zg_ + 7.5, M['toit'])
    roof_balustrade(564.5, 34.5, 649.5, 83.5, zg_ + 7.5)
    for yy_ in (47.0, 71.0):                                          # deux grandes portes d'atelier, de chaque côté de la tour
        porte(566, yy_, -1, 0, zg_, larg=7.0, haut=3.4)
    rect("Atelier des golems : la tour de l horloge", 556, 52, 570, 66, zh - 1.0, zg_ + 14.5, M['bat'])
    rect("Atelier des golems : la tour, corniche", 555, 51, 571, 67, zg_ + 14.5, zg_ + 15.1, M['temple'])
    for (cx_, cy_) in ((557.2, 53.2), (568.8, 53.2), (557.2, 64.8), (568.8, 64.8)): cyl("Atelier des golems : le clocheton, colonne", cx_, cy_, 0.8, zg_ + 15.1, zg_ + 18.0, 8, M['temple'])
    rect("Atelier des golems : le clocheton, corniche", 555.5, 51.5, 570.5, 66.5, zg_ + 18.0, zg_ + 18.5, M['temple']); dome_on(563, 59, 6.0, zg_ + 18.5)
    porte(556, 59, -1, 0, zg_, larg=6.0, haut=3.2)
    # l'horloge : un cadran sur la face ouest de la tour (et un plus petit au nord et au sud), un anneau doré, deux aiguilles
    def cadran(xf, yf, nx, ny, zc, R, nom):
        px_, py_ = -ny, nx                                              # la direction « à droite » sur la face
        def P(u, v, d=0.0): return (wx(xf + nx * d + px_ * u), wy(yf + ny * d + py_ * u), zc + v * SX)
        n_ = 32; vs_ = [P(0, 0, 0.15)] + [P(R * math.cos(2 * math.pi * k / n_), R * math.sin(2 * math.pi * k / n_), 0.15) for k in range(n_)]
        add_mesh(nom + " : cadran", vs_, [(0, 1 + k, 1 + (k + 1) % n_) for k in range(n_)], M['temple'], C_DEC)
        vs_, fs_ = [], []
        for k in range(n_):
            a0, a1 = 2 * math.pi * k / n_, 2 * math.pi * (k + 1) / n_; b_ = len(vs_)
            vs_ += [P(R * math.cos(a0), R * math.sin(a0), 0.25), P(R * math.cos(a1), R * math.sin(a1), 0.25), P((R + 0.9) * math.cos(a1), (R + 0.9) * math.sin(a1), 0.25), P((R + 0.9) * math.cos(a0), (R + 0.9) * math.sin(a0), 0.25)]
            fs_.append((b_, b_ + 1, b_ + 2, b_ + 3))
        for k in range(12):                                             # les douze heures
            a_ = 2 * math.pi * k / 12; b_ = len(vs_); c_, s_ = math.cos(a_), math.sin(a_)
            vs_ += [P((R - 0.9) * c_ - 0.2 * s_, (R - 0.9) * s_ + 0.2 * c_, 0.22), P((R - 0.2) * c_ - 0.2 * s_, (R - 0.2) * s_ + 0.2 * c_, 0.22), P((R - 0.2) * c_ + 0.2 * s_, (R - 0.2) * s_ - 0.2 * c_, 0.22), P((R - 0.9) * c_ + 0.2 * s_, (R - 0.9) * s_ - 0.2 * c_, 0.22)]
            fs_.append((b_, b_ + 1, b_ + 2, b_ + 3))
        for (a_, l_, w_) in ((math.radians(60), R * 0.55, 0.35), (math.radians(-80), R * 0.85, 0.25)):     # les aiguilles (dix heures moins dix… à peu près)
            b_ = len(vs_); c_, s_ = math.cos(a_), math.sin(a_)
            vs_ += [P(-w_ * s_, w_ * c_, 0.3), P(l_ * c_ - w_ * s_, l_ * s_ + w_ * c_, 0.3), P(l_ * c_ + w_ * s_, l_ * s_ - w_ * c_, 0.3), P(w_ * s_, -w_ * c_, 0.3)]
            fs_.append((b_, b_ + 1, b_ + 2, b_ + 3))
        add_mesh(nom + " : anneau, heures et aiguilles", vs_, fs_, M['gold'], C_DEC)
    cadran(556, 59, -1, 0, zg_ + 10.5, 5.2, "Atelier des golems : la grande horloge")
    cadran(563, 52, 0, -1, zg_ + 10.5, 3.6, "Atelier des golems : l horloge nord"); cadran(563, 66, 0, 1, zg_ + 10.5, 3.6, "Atelier des golems : l horloge sud")
    # les deux moulins
    for (my_, nom_) in ((38.0, 'nord'), (80.0, 'sud')):
        cyl(f"Atelier des golems : le moulin {nom_}", 564, my_, 7.5, zh - 1.0, zg_ + 10.0, 16, M['bat'], r_top=6.2)
        cyl(f"Atelier des golems : le moulin {nom_}, toit", 564, my_, 7.0, zg_ + 10.0, zg_ + 13.0, 16, M['toit'], r_top=0.4)
        porte(556.6, my_, -1, 0, zg_, larg=3.2, haut=2.4)
        hx_, hz_ = 556.0, zg_ + 9.0; cyl(f"Atelier des golems : le moulin {nom_}, moyeu", hx_ + 0.6, my_, 0.9, hz_ - 0.18, hz_ + 0.18, 8, M['bois'])
        vs_, fs_ = [], []
        for k in range(4):                                              # quatre ailes en croix de Saint-André, dans le plan de la façade
            a_ = math.radians(45 + 90 * k); c_, s_ = math.cos(a_), math.sin(a_); b_ = len(vs_)
            for (r_, w_) in ((1.4, -0.4), (12.0, -0.4), (12.0, 2.6), (1.4, 2.6)):
                vs_.append((wx(hx_), wy(my_ + r_ * c_ - w_ * s_), hz_ + (r_ * s_ + w_ * c_) * SX))
            fs_.append((b_, b_ + 1, b_ + 2, b_ + 3))
            b_ = len(vs_)                                               # le bras de l'aile (la vergue)
            for (r_, w_) in ((0.0, -0.25), (12.4, -0.25), (12.4, 0.25), (0.0, 0.25)):
                vs_.append((wx(hx_ - 0.05), wy(my_ + r_ * c_ - w_ * s_), hz_ + (r_ * s_ + w_ * c_) * SX))
            fs_.append((b_, b_ + 1, b_ + 2, b_ + 3))
        add_mesh(f"Atelier des golems : le moulin {nom_}, ailes", vs_, fs_, M['bois'], C_DEC)
    if TOITS_VERTS: toit_jardin(607.0, 59.0, 0.0, 40.5, 22.0, zg_ + 7.5, [(-44.0, -21.0, 9.0), (-44.0, 21.0, 9.0), (-44.0, 0.0, 9.0)], 607)
else:
    for (x0, y0, x1, y1) in ((556, 34, 650, 36), (648, 34, 650, 84), (556, 82, 650, 84), (556, 34, 558, 51), (556, 67, 558, 84)): rect('Hangar mur', x0, y0, x1, y1, zh - 1.5, zh + 10, M['bat'])
    rect('Hangar linteau', 556, 51, 558, 67, zh + 7, zh + 10, M['bat']); rect('Hangar toit', 554, 32, 652, 86, zh + 10, zh + 10.6, M['toit']); rect('Hangar sol', 556, 34, 650, 84, zh - 1.5, zh + 0.1, M['pave'])
    roof_balustrade(554, 32, 652, 86, zh + 10.6)
    for yy in (46, 72): B_MARB.cyl(552.5, yy, 1.6, zh - 1.0, zh + 10, 10)
    B_MARB.prism(553, 59, 30, 5, zh + 10.6, 2.6, math.pi / 2)
    for i in range(6):
        x = 570 + i * 14
        for gy in (40, 54, 68):
            cyl("Golem d'Elyra endormi corps", x, gy, 4.6, zh + 0.1, zh + 2.6, 10, M['golemE'], C_DIV, r_top=3.6); cyl("Golem d'Elyra endormi tete", x, gy, 2.0, zh + 2.6, zh + 3.4, 8, M['golemE'], C_DIV)
            box('Corbeau peint', x, gy + 4.2, 3, 0.4, zh + 1.4, zh + 2.2, 0, M['noir'], C_DIV)
# Tour des guetteurs
ztw = ENT_ZTW                                    # le socle fait 1,55 m (il en faisait 2,5) : la porte de la tour se rejoint par une seule volée de marches depuis l'arrêt
ztp = ENT_SPEC['Tour des guetteurs'][4] if 'Tour des guetteurs' in ENT_SPEC else ztw + 1.6      # le seuil de la tour = le niveau de la place de l'Étoile
cyl('Tour socle', 615, 351, 24, ztw - 2.5, ztp - 0.05, 14, M['mur'], r_top=19)
cyl('Tour des guetteurs', 615, 351, 16, ztp - 0.3, ztw + 24, 20, M['bat'])
if 'Tour des guetteurs' in ENT_SPEC: porte(599.5, 351, -1, 0, ztp, larg=8.0, haut=3.0)
if 'Tour des guetteurs, porte sud' in ENT_SPEC: porte(615, 366.6, 0, 1, ztp, larg=6.0, haut=2.6)          # au bout de la rue de la tour
for zz in (ztw + 8, ztw + 16): B_MARB.cyl(615, 351, 17, zz, zz + 0.5, 20)
cyl('Tour chemin de ronde', 615, 351, 19, ztw + 24, ztw + 24.6, 20, M['temple'])
for k in range(16):
    if k % 2 == 0:
        a = k * math.pi / 8; B_MARB.box(615 + math.cos(a) * 17.5, 351 + math.sin(a) * 17.5, 3.4, 5, ztw + 24.6, ztw + 25.8, a)
cyl('Salle des cartes', 615, 351, 10.5, ztw + 24.6, ztw + 28, 16, M['bat']); B_MARB.cyl(615, 351, 11.5, ztw + 28, ztw + 28.4, 16)
B_DOME.dome(615, 351, 10.5, ztw + 28.4, n=16, m=6); B_GOLD.cyl(615, 351, 0.7, ztw + 28.4 + 10.5 * SX - 0.1, ztw + 28.4 + 10.5 * SX + 1.6, 6, r_top=0.08)
box('Entree du dedale', 588, 368, 12, 8, ztw - 1.5, ztw + 2.6, 0.5, M['noir'])
# Place de l'Etoile : colonnade en rond
cyl("Place de l'Etoile", 530, 360, 42, ze - 2, ze + 0.12, 40, M['pave'])
vs = []; n = 16
for k in range(n):
    a = k * math.pi / 8 - math.pi / 2; q = 12 if k % 2 else 34
    vs.append((wx(530 + math.cos(a) * q), wy(360 + math.sin(a) * q), ze + 0.2))
add_mesh("Etoile au sol", vs, [tuple(range(n - 1, -1, -1))], M['temple'], C_BAT)
# Romain, 11 décembre, 0 h 49 – 0 h 51 : l'eau qui sortait de la place « au milieu de nulle part » part maintenant d'un bassin « assez grand » autour des cristaux
# (« mais faut quand même qu'on voie l'étoile » : 4,6 m de large, les branches de l'étoile partent de son bord) ; une rigole dans le dallage l'emmène jusqu'au bord
# de la place, entre deux branches de l'étoile ; de là, le ruisseau descend au canal.
cyl('Etoile bassin', 530, 360, ET_R, ze + 0.12, ze + 0.55, 32, M['temple']); cyl('Etoile bassin eau', 530, 360, ET_R - 0.9, ze + 0.55, ze + 0.6, 32, M['eau'], C_EAU)
ra_, rb_ = ET_R - 0.5, 43.0; mx_, my_ = 530 + math.cos(ET_A) * (ra_ + rb_) / 2, 360 + math.sin(ET_A) * (ra_ + rb_) / 2
B_MARB.box(mx_, my_, rb_ - ra_, 3.6, ze + 0.08, ze + 0.17, ET_A); box('Etoile rigole (eau)', mx_, my_, rb_ - ra_, 2.2, ze + 0.08, ze + 0.19, ET_A, M['eau'], C_EAU)      # vers le sud-sud-ouest, entre deux branches de l'étoile, loin de l'arrêt
for k in range(20):
    a = 2 * math.pi * k / 20; px, py = 530 + math.cos(a) * 39.5, 360 + math.sin(a) * 39.5
    if not near_path(px, py, 6.0): B_MARB.cyl(px, py, 1.2, ze + 0.12, ze + 5.2, 8)
ring('Etoile entablement', 530, 360, 37.8, 41.2, ze + 5.2, ze + 5.8, M['temple'])
# Citerne, mémorial
zc = hz(430, 298); cyl('Citerne margelle', 430, 298, 9, zc - 1, zc + 1.0, 16, M['temple']); cyl('Citerne puits', 430, 298, 6.5, zc + 0.95, zc + 1.02, 16, M['noir'])
for k in range(6):
    a = k * math.pi / 3; B_MARB.cyl(430 + math.cos(a) * 8, 298 + math.sin(a) * 8, 0.6, zc + 1.0, zc + 3.4, 6)
B_MARB.cyl(430, 298, 9.4, zc + 3.4, zc + 3.8, 12); B_DOME.dome(430, 298, 8.6, zc + 3.8, n=12, m=4, squash=0.8)
# LE CHEMIN DE LA CITERNE — Romain, 11 décembre, 13 h 43 – 14 h 21 : « il y a un petit kiosque, et il y a aucun chemin d'accès pour ce petit kiosque » ; « tu as
# qu'à faire un petit chemin, pas des escaliers et tout machin, juste un petit chemin » ; « tu mets des petits cailloux autour du petit chemin, ça fera sympa » ;
# le kiosque (son image de 14 h 21) : la rotonde de la citerne. Une allée de gravier d'1 m, posée sur le sol, du chemin b4-v au pied de la rotonde, bordée de
# deux rangs de petits cailloux de chaque côté.
CHEMIN_CITERNE = True
if CHEMIN_CITERNE:
    pch_ = next((p_ for p_ in PATHS if p_['name'] in ('Allee b4-v', 'Allee v-b4')), None)
    if pch_ is not None:
        P_ = [tuple(q) for q in pch_['P']]; best_ = None
        for (ax_, ay_), (bx_, by_) in zip(P_[:-1], P_[1:]):
            dx_, dy_ = bx_ - ax_, by_ - ay_; t_ = min(1.0, max(0.0, ((430 - ax_) * dx_ + (298 - ay_) * dy_) / (dx_ * dx_ + dy_ * dy_)))
            q_ = (ax_ + t_ * dx_, ay_ + t_ * dy_); d_ = math.hypot(430 - q_[0], 298 - q_[1])
            if best_ is None or d_ < best_[0]: best_ = (d_, q_)
        d_, (qx_, qy_) = best_; ux_, uy_ = (430 - qx_) / d_, (298 - qy_) / d_
        x0_, y0_ = qx_ + ux_ * (pch_['w'] / 2 - 1.0), qy_ + uy_ * (pch_['w'] / 2 - 1.0); x1_, y1_ = 430 - ux_ * 9.3, 298 - uy_ * 9.3
        L_ = math.hypot(x1_ - x0_, y1_ - y0_); n_ = max(2, int(L_ / 0.8)); vs_, fs_ = [], []
        for k_ in range(n_ + 1):
            t_ = k_ / n_; x_, y_ = x0_ + (x1_ - x0_) * t_, y0_ + (y1_ - y0_) * t_
            for sg_ in (-1, 1): vs_.append((wx(x_ - uy_ * 2.5 * sg_), wy(y_ + ux_ * 2.5 * sg_), hz(x_ - uy_ * 2.5 * sg_, y_ + ux_ * 2.5 * sg_) + 0.05))
            if k_: fs_.append((2 * k_ - 2, 2 * k_ - 1, 2 * k_ + 1, 2 * k_))
        add_mesh('Chemin de la citerne', vs_, fs_, M['gravier'], C_CHE)
        B_CAIL = Batch('Chemin de la citerne : petits cailloux', mat('petits cailloux', (0.80, 0.78, 0.73)), C_JAR); rcl_ = random.Random(83); n_cl_ = 0
        for sg_ in (-1, 1):
            for (off_, dec_) in ((2.95, 0.0), (3.6, 0.35)):
                tt_ = dec_
                while tt_ < L_ - 0.4:
                    x_, y_ = x0_ + ux_ * tt_ - uy_ * off_ * sg_, y0_ + uy_ * tt_ + ux_ * off_ * sg_
                    boule(B_CAIL, x_ + rcl_.uniform(-0.12, 0.12), y_ + rcl_.uniform(-0.12, 0.12), hz(x_, y_) + 0.02, rcl_.uniform(0.045, 0.085), 0.55, fin=False); n_cl_ += 1
                    tt_ += rcl_.uniform(0.6, 0.85)
        print('le chemin de la citerne :', round(L_ * SX, 1), 'm,', n_cl_, 'petits cailloux')
# Cratère : le fond brûlé (les gravats sont enlevés)
if not CRATERE_ENLEVE: cyl('Cratere : fond brule', CRAT[0], CRAT[1], 7.5, hz(*CRAT) - 0.4, hz(*CRAT) + 0.06, 24, mat('fond brule du cratere', (0.10, 0.08, 0.08)), C_DIV)
for k in range(40):
    a = random.random() * 6.283; q = 27 + random.random() * 14; x, y = 452 + math.cos(a) * q, 500 + math.sin(a) * q; s = 2 + random.random() * 5
    hh, rot = random.random() * 1.5, random.random() * 3          # tirés même quand on ne pose rien : le hasard qui suit ne se décale plus quand un chemin change
    if True: continue                                   # les blocs de gravats posés autour brouillaient la forme : le cratère = une cuvette, un bourrelet, un fond brûlé
    box('Cratere gravats', x, y, s, s, hz(x, y) - 0.3, hz(x, y) + 0.3 + hh, rot, M['maison'], C_DIV)
# Cour d'Elyra = le parvis des combats, et le temple d'Elyra : LA MÊME FORME QUE DANS LES COMBATS
# (l'image de Romain : jeu/maquettes/combat-barde/images/temple.jpg ; debout : jeu/maquettes/essai-3d/origine/salle-barde/temple-romain/).
# On regarde le temple vers le sud : la droite de l'image = l'ouest du plan (x plus petit). Le temple est agrandi de 13 % par rapport à l'image.
TX = 345.0; zc = zcour + 0.15; zp = zt2 + 0.6; zsd = zc + 1.4; zs2 = zc + 2.8; HT = 6.1   # axe ; dessus du parvis, du socle, des terrasses de côté ; hauteur des colonnes
rect("Cour d'Elyra (parvis des combats, 24 m x 25 m)", 285, 507, 405, 651, zcour - 24, zc, M['pave'])
if GRAND_ESCALIER:                                                            # le bord nord : fermé, sauf l'arrivée du grand escalier (dans l'axe du temple)
    for k in range(30):
        mx = 285 + 4 * (k + 0.5)
        if not 337 < mx < 353: B_MARB.box(mx, 507, 4.1, 0.9, zc, zc + 0.95, 0.0)
else: balu_line(285, 507, 405, 507, zc)
balu_line(285, 507, 285, 518, zc); balu_line(405, 507, 405, 540, zc)
for px in (TX - 42.5, TX + 42.5):                                             # les deux grands pylônes à lanterne du parvis
    B_MARB.box(px, 524.5, 6.4, 6.4, zc, zc + 0.45); B_MARB.box(px, 524.5, 4.8, 4.8, zc + 0.45, zc + 1.9); B_MARB.box(px, 524.5, 5.8, 5.8, zc + 1.9, zc + 2.1)
    B_LANT.box(px, 524.5, 3.4, 3.4, zc + 2.1, zc + 3.3); B_GOLD.cyl(px, 524.5, 2.9, zc + 3.3, zc + 4.0, 6, r_top=0.15)
def jardiniere(x0, y0, x1, y1, z, quoi):
    """une jardinière de marbre du parvis : un massif fleuri, avec un cristal, un buisson taillé ou un petit arbre"""
    if near_path((x0 + x1) / 2, (y0 + y1) / 2, 6.5): return 0
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    B_MARB.rect(x0, y0, x1, y1, z, z + 0.5); B_MASS.rect(x0 + 0.6, y0 + 0.6, x1 - 0.6, y1 - 0.6, z + 0.5, z + 0.8)
    if quoi == 'cristal': (B_CX2 if (int(mx) + int(my)) % 2 else B_CX1).cyl(mx, my, 1.4, z + 0.6, z + 2.4, 5, r_top=0.08); B_CX2.cyl(mx + 1.6, my + 1.0, 0.8, z + 0.6, z + 1.5, 5, r_top=0.06)
    elif quoi == 'buisson': B_BUSH.blob(mx, my, z + 1.25, 0.6)
    elif quoi == 'arbre': (ARBRES and (B_TRNK.cyl(mx, my, 0.45, z + 0.5, z + 1.9, 6), B_BUSH.blob(mx, my, z + 2.6, 0.95)))
    elif quoi == 'cypres': B_CYP.cyl(mx, my, 1.8, z + 0.6, z + 3.4, 8, r_top=0.15)
    return 1
nj = 0; QUOI = ('cristal', 'buisson', 'arbre', 'cristal', 'cypres', 'buisson')
for k, y0 in enumerate(range(564, 648, 9)): nj += jardiniere(285.8, y0, 292.5, y0 + 7.5, zc, QUOI[k % 6]) + jardiniere(397.5, y0 + 10, 404.2, y0 + 17.5, zc, QUOI[(k + 2) % 6]) if y0 + 17.5 < 651 else jardiniere(285.8, y0, 292.5, y0 + 7.5, zc, QUOI[k % 6])
for k, y0 in enumerate(range(511, 538, 9)): nj += jardiniere(397.5, y0, 404.2, y0 + 7.5, zc, QUOI[(k + 1) % 6]) + jardiniere(285.8, y0, 292.5, y0 + 7.5, zc, QUOI[(k + 3) % 6]) * (y0 < 522)
# (pas de jardinières le long du bord nord : sur l'image des combats, ce bord du parvis est nu)
for (px, py) in ((300, 556), (390, 556), (318, 524), (372, 524)):                                                        # de grands pots à arbuste taillé
    if GRAND_ESCALIER and (px, py) == (372, 524): continue       # comme avant (l'ancienne voie sacrée passait là) ; l'image des combats n'a pas de pot ici
    if not near_path(px, py, 6.5): B_BANC.cyl(px, py, 1.5, zc, zc + 0.9, 8, r_top=1.9); B_BUSH.blob(px, py, zc + 1.6, 0.6); nj += 1
print('jardinieres du parvis :', nj)
# l'escalier (14 marches, 3,6 m de large) entre deux limons, quatre braseros, les massifs et les deux cyprès, la petite balustrade du pied
NST = 17; YE = 651 - NST * 1.2; HP = zp - zc                       # 17 marches de 24 cm de giron, 3 m de haut
for k in range(NST): B_WALK.rect(TX - 9, YE + (651 - YE) * k / NST, TX + 9, YE + (651 - YE) * (k + 1) / NST, zc - 0.3, zc + HP * (k + 1) / NST)
for sg in (-1, 1):
    xa, xb = sorted((TX + sg * 9, TX + sg * 11))
    for k in range(8): B_MARB.rect(xa, YE + (651 - YE) * k / 8, xb, YE + (651 - YE) * (k + 1) / 8, zc - 0.3, zc + HP * (k + 1) / 8 + 0.45)
    B_MARB.box(TX + sg * 10, YE - 1.5, 2.8, 2.8, zc, zc + 1.1); B_FEU.blob(TX + sg * 10, YE - 1.5, zc + 1.35, 0.27)
    B_MARB.box(TX + sg * 10, 652.5, 2.6, 2.6, zp, zp + 1.0); B_FEU.blob(TX + sg * 10, 652.5, zp + 1.25, 0.25)
    xa, xb = sorted((TX + sg * 11, TX + sg * 31))
    B_BUSH.rect(xa, 635, xb, 651, zc, zc + 0.35); B_MASS.rect(xa + 1.5, 636.5, xb - 1.5, 640.5, zc + 0.35, zc + 0.6); B_MARB.rect(xa, 633.6, xb, 634.6, zc, zc + 0.8)
    B_CYP.cyl(TX + sg * 17.5, 646, 2.7, zc + 0.3, zc + 4.4, 8, r_top=0.2)
    B_CX2.cyl(TX + sg * 25, 639, 1.6, zc + 0.3, zc + 1.9, 5, r_top=0.08); B_CX2.cyl(TX + sg * 27.5, 640.5, 1.0, zc + 0.3, zc + 1.3, 5, r_top=0.08)
B_BUSH.rect(384, 636, 394, 650, zc, zc + 0.35); B_MASS.rect(385.5, 644, 392.5, 649, zc + 0.35, zc + 0.6)
# le socle, sa balustrade, ses deux cristaux violets
rect("Temple d'Elyra : socle", TX - 26, 651, TX + 26, 726, zcour - 24, zp, M['temple'])
for sg in (-1, 1):
    xa, xb = sorted((TX + sg * 11, TX + sg * 26)); B_MARB.rect(xa, 651, xb, 652, zp, zp + 0.95)
    xa, xb = sorted((TX + sg * 25, TX + sg * 26)); B_MARB.rect(xa, 652.05, xb, 661, zp, zp + 0.95)
    B_MARB.box(TX + sg * 25.5, 651.5, 1.8, 1.8, zp + 0.95, zp + 1.25); B_MARB.blob(TX + sg * 25.5, 651.5, zp + 1.42, 0.17)
    B_CX2.cyl(TX + sg * 22, 655.5, 1.2, zp, zp + 1.5, 5, r_top=0.08)
# la façade : quatre colonnes (deux paires, chapiteaux dorés), la porte de cristal en arche au cadre doré, une statue entre les colonnes de chaque paire
for (x0, y0, x1, y1, z0, z1) in ((TX - 20, 684, TX - 5.5, 686, 0, HT), (TX + 5.5, 684, TX + 20, 686, 0, HT), (TX - 5.5, 684, TX + 5.5, 686, 5.6, HT),
                                 (TX - 20, 686, TX - 18, 724, 0, HT), (TX + 18, 686, TX + 20, 724, 0, HT), (TX - 20, 724, TX + 20, 726, 0, HT)):
    rect("Temple d'Elyra : mur", x0, y0, x1, y1, zp + z0, zp + z1, M['temple'])
rect("Temple d'Elyra : porte de cristal", TX - 5.5, 684.7, TX + 5.5, 685.5, zp, zp + 4.7, M['porte'], C_DIV)
rect("Temple d'Elyra : porte de cristal (arche)", TX - 3.8, 684.7, TX + 3.8, 685.5, zp + 4.7, zp + 5.25, M['porte'], C_DIV)
B_GOLD.rect(TX - 6.6, 683.4, TX - 5.5, 684, zp, zp + 5.25); B_GOLD.rect(TX + 5.5, 683.4, TX + 6.6, 684, zp, zp + 5.25); B_GOLD.rect(TX - 6.6, 683.4, TX + 6.6, 684, zp + 5.25, zp + 5.6)
for dx in (-17.5, -8.5, 8.5, 17.5):
    B_MARB.box(TX + dx, 680, 4.4, 4.4, zp, zp + 0.35); B_GOLD.cyl(TX + dx, 680, 2.0, zp + 0.35, zp + 0.55, 10)
    B_MARB.cyl(TX + dx, 680, 1.7, zp + 0.55, zp + HT - 0.7, 10); B_GOLD.cyl(TX + dx, 680, 1.7, zp + HT - 0.7, zp + HT, 8, r_top=2.4)
for dx in (-13, 13):
    B_MARB.box(TX + dx, 682.2, 3.2, 3.2, zp, zp + 0.7); B_MARB.cyl(TX + dx, 682.2, 1.3, zp + 0.7, zp + 2.6, 8, r_top=0.85); B_MARB.blob(TX + dx, 682.2, zp + 2.85, 0.2)
# l'entablement, le fronton au médaillon d'or, la pointe dorée du faîte, les deux urnes des coins
B_MARB.rect(TX - 21.5, 677.8, TX + 21.5, 726.5, zp + HT, zp + HT + 0.6); B_MARB.rect(TX - 23.5, 676.6, TX + 23.5, 727.2, zp + HT + 0.6, zp + HT + 1.3)
B_MARB.prism(TX, (676.6 + 727.2) / 2, 727.2 - 676.6, 47, zp + HT + 1.3, 2.75, math.pi / 2)
B_GOLD.box(TX, 676.4, 4.6, 0.5, zp + HT + 2.0, zp + HT + 3.3); B_GOLD.cyl(TX, 677.6, 1.5, zp + HT + 4.1, zp + HT + 5.4, 6, r_top=0.12)
for sg in (-1, 1): B_MARB.cyl(TX + sg * 22.3, 677.8, 1.1, zp + HT + 1.3, zp + HT + 2.2, 8, r_top=0.7); B_GOLD.cyl(TX + sg * 22.3, 677.8, 0.7, zp + HT + 2.2, zp + HT + 2.9, 6, r_top=0.1)
# les deux tourelles fines à toit sombre, en retrait de chaque côté
for sg in (-1, 1):
    B_MARB.box(TX + sg * 30, 690, 6.4, 6.4, zsd - 0.5, zp + 6.4); B_MARB.box(TX + sg * 30, 690, 7.6, 7.6, zp + 6.4, zp + 6.75)
    B_ARD.cyl(TX + sg * 30, 690, 3.6, zp + 6.75, zp + 8.3, 8, r_top=0.5); B_GOLD.cyl(TX + sg * 30, 690, 0.5, zp + 8.3, zp + 9.7, 6, r_top=0.05)
# les deux terrasses de côté (1,2 m sous le socle), leurs balustrades
rect("Temple d'Elyra : terrasse ouest", 285, 651, TX - 26, 703, zcour - 24, zsd, M['pave']); rect("Temple d'Elyra : terrasse est", TX + 26, 651, 405, 703, zcour - 24, zsd, M['pave'])
for (x0, y0, x1, y1) in ((285, 651, 299, 652), (313, 651, TX - 26, 652), (TX + 26, 651, 376.5, 652), (382.5, 651, 400, 652), (285, 702, TX - 26, 703), (TX + 26, 702, 405, 703), (285, 690, 286, 702), (404, 700, 405, 702)):
    B_MARB.rect(x0, y0, x1, y1, zsd, zsd + 0.95)
# à l'ouest (à droite sur l'image) : le pavillon aux trois arches éclairées, fronton, toit d'ardoise, ses marches vers le parvis, la grande vasque
B_MARB.rect(295, 654.5, 317, 665, zsd, zsd + 3.6)
for x in (296, 302.7, 309.3, 316): B_MARB.cyl(x, 653.2, 0.8, zsd, zsd + 3.6, 8)
for x in (299.35, 306, 312.65): B_LANT.rect(x - 1.7, 654.1, x + 1.7, 654.5, zsd, zsd + 2.6)
B_MARB.rect(294, 652, 318, 665.6, zsd + 3.6, zsd + 4.2); B_ARD.prism(306, 658.8, 13.6, 24, zsd + 4.2, 1.6, math.pi / 2)
B_MARB.cyl(295, 652.8, 0.9, zsd + 4.2, zsd + 4.9, 8, r_top=0.6)
for k in range(6): B_WALK.rect(299, 645 + k, 313, 646 + k, zc - 0.3, zc + (zsd - zc) * (k + 1) / 6)
B_BANC.cyl(321.5, 647.5, 1.7, zc + 0.35, zc + 1.2, 8, r_top=2.0); B_MASS.blob(321.5, 647.5, zc + 1.35, 0.35)
# à l'est (à gauche sur l'image) : le petit édicule à quatre colonnes, porte éclairée, fronton, toit d'ardoise, ses marches
B_MARB.rect(374, 655, 385, 663.5, zsd, zsd + 3.0)
for x in (374.6, 378, 381, 384.4): B_MARB.cyl(x, 653.6, 0.6, zsd, zsd + 3.0, 8)
B_LANT.rect(378.3, 654.6, 380.7, 655, zsd, zsd + 2.3)
B_MARB.rect(373, 652.6, 386, 664, zsd + 3.0, zsd + 3.5); B_ARD.prism(379.5, 658.3, 11.4, 13, zsd + 3.5, 1.3, math.pi / 2)
for k in range(6): B_WALK.rect(376.5, 645 + k, 382.5, 646 + k, zc - 0.3, zc + (zsd - zc) * (k + 1) / 6)
# derrière, deux ailes basses à toit en terrasse (des arcades à l'ouest), et des massifs sur les terrasses
rect("Palais a arcades (a droite sur l'image)", 286, 670, TX - 27, 701, zsd, zsd + 7.0); roof_balustrade(286, 670, TX - 27, 701, zsd + 7.0); B_MARB.rect(285.5, 669.5, TX - 26.5, 701.5, zsd + 3.6, zsd + 3.9)
B_MARB.rect(297, 681, 307, 689, zsd + 7.0, zsd + 8.8); B_ARD.prism(302, 685, 8.6, 11, zsd + 8.8, 1.1, math.pi / 2)        # le petit pavillon à fronton posé sur son toit
rect("Temple d'Elyra : aile est", TX + 27, 678, 396, 701, zsd, zsd + 3.6); roof_balustrade(TX + 27, 678, 396, 701, zsd + 3.6)
for x in (288, 294, 300, 306, 312, 317): B_MARB.cyl(x, 668.6, 0.7, zsd, zsd + 3.6, 8)
B_MARB.rect(287, 667.6, 318, 670, zsd + 3.6, zsd + 4.0)
for (x0, y0, x1, y1) in ((374, 666, 396, 676), (388, 653.5, 399, 663)):
    B_MARB.rect(x0, y0, x1, y1, zsd, zsd + 0.35); B_MASS.rect(x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8, zsd + 0.35, zsd + 0.65); B_BUSH.blob((x0 + x1) / 2, (y0 + y1) / 2, zsd + 1.1, 0.6)
# ---------- les deux terrasses de côté et les bâtiments de l'image des combats (10 décembre, 18 h : « côté gauche et côté droit, il y a pas la place
# de mettre tous les bâtiments qu'il y a normalement » — Romain). À gauche de l'image = l'est du plan ; à droite = l'ouest. ----------
def rotonde(nom, cx, cy, r, z, etages, h_et=3.6):
    """une rotonde à dôme : tambour à arcades par étage, balcon à balustrade, dôme bleu nuit, lanterne dorée"""
    for e in range(etages):
        z0 = z + e * h_et; cyl(nom + ' tambour', cx, cy, r if e == 0 else r - 1.2, z0, z0 + h_et, 16, M['temple'])
        B_MARB.cyl(cx, cy, r + 1.2, z0 + h_et - 0.3, z0 + h_et, 16)
        for k in range(8):
            a = k * math.pi / 4 + 0.39; rr = (r if e == 0 else r - 1.2) + 0.15
            B_LANT.box(cx + math.cos(a) * rr, cy + math.sin(a) * rr, 2.4, 0.5, z0 + 0.5, z0 + h_et - 1.0, a + math.pi / 2)      # les arcades éclairées
    zt_ = z + etages * h_et; rd = r - (1.2 if etages > 1 else 0) - 0.6
    B_DOME.dome(cx, cy, rd, zt_, squash=1.0); B_MARB.cyl(cx, cy, 1.6, zt_ + rd * SX - 0.1, zt_ + rd * SX + 0.9, 8); B_GOLD.cyl(cx, cy, 1.2, zt_ + rd * SX + 0.9, zt_ + rd * SX + 2.0, 6, r_top=0.08)
def portique(nom, x0, y0, x1, y1, z, h, face):
    """un pavillon à colonnes et fronton ; face = 'o' (il regarde vers l'ouest) ou 'e'"""
    rect(nom, x0, y0, x1, y1, z, z + h, M['temple'])
    xf = x0 - 2.2 if face == 'o' else x1 + 2.2
    n = max(4, int((y1 - y0) / 6) + 1)
    for k in range(n): B_MARB.cyl(xf, y0 + 1.2 + (y1 - y0 - 2.4) * k / (n - 1), 0.9, z, z + h, 8)
    xa, xb = (x0 - 3.4, x1 + 0.6) if face == 'o' else (x0 - 0.6, x1 + 3.4)
    B_MARB.rect(xa, y0 - 0.6, xb, y1 + 0.6, z + h, z + h + 0.6); B_ARD.prism((xa + xb) / 2, (y0 + y1) / 2, xb - xa, y1 - y0 + 1.2, z + h + 0.6, (y1 - y0) * SX * 0.42, 0.0)
    B_GOLD.box(xa - 0.2 if face == 'o' else xb + 0.2, (y0 + y1) / 2, 0.5, 3.0, z + h + 0.9, z + h + 0.9 + (y1 - y0) * SX * 0.22, 0.0)
    B_LANT.rect(*((x0 - 0.4, (y0 + y1) / 2 - 1.6, x0, (y0 + y1) / 2 + 1.6) if face == 'o' else (x1, (y0 + y1) / 2 - 1.6, x1 + 0.4, (y0 + y1) / 2 + 1.6)), z, z + h * 0.62)
def portique45(nom, cx, cy, W, D, z, h, ang):
    """un pavillon à colonnes et fronton, tourné : sa façade regarde dans la direction `ang` (angle du plan). Comme les deux pavillons de l'image, tournés vers le parvis."""
    c, sn = math.cos(ang), math.sin(ang)
    box(nom, cx, cy, W, D, z, z + h, ang, M['temple'])
    n = max(4, int(D / 5) + 1); uf = W / 2 + 1.8
    for k in range(n):
        v = -D / 2 + 1.0 + (D - 2.0) * k / (n - 1); B_MARB.cyl(cx + uf * c - v * sn, cy + uf * sn + v * c, 0.8, z, z + h, 8)
    ex, ey = cx + 1.2 * c, cy + 1.2 * sn
    B_MARB.box(ex, ey, W + 5.0, D + 1.2, z + h, z + h + 0.55, ang); B_ARD.prism(ex, ey, W + 5.0, D + 1.2, z + h + 0.55, D * SX * 0.4, ang)
    B_GOLD.box(cx + (W / 2 + 3.75) * c, cy + (W / 2 + 3.75) * sn, 0.5, 2.4, z + h + 0.8, z + h + 0.8 + D * SX * 0.2, ang)
    B_LANT.box(cx + (W / 2 + 0.2) * c, cy + (W / 2 + 0.2) * sn, 0.4, 3.0, z, z + h * 0.6, ang)
    for k in range(3):                                                    # trois marches devant
        u = W / 2 + 3.4 + k * 1.3; B_WALK.box(cx + u * c, cy + u * sn, 1.3, D * 0.8, z - 0.3, z - 0.02 - 0.0 * k, ang)
def escalier(x0, y0, x1, y1, z0, z1, sens, n=16):
    """un grand escalier droit entre deux balustrades ; sens = 'e', 'o', 'n' ou 's' : le côté vers lequel il monte"""
    for k in range(n):
        t0_, t1_ = k / n, (k + 1) / n; zz = z0 + (z1 - z0) * (k + 1) / n
        if sens == 'e': a = (x0 + (x1 - x0) * t0_, y0, x0 + (x1 - x0) * t1_, y1)
        elif sens == 'o': a = (x1 - (x1 - x0) * t1_, y0, x1 - (x1 - x0) * t0_, y1)
        elif sens == 's': a = (x0, y0 + (y1 - y0) * t0_, x1, y0 + (y1 - y0) * t1_)
        else: a = (x0, y1 - (y1 - y0) * t1_, x1, y1 - (y1 - y0) * t0_)
        B_WALK.rect(a[0], a[1], a[2], a[3], z0 - 0.3, zz)
        if sens in ('e', 'o'): B_MARB.rect(a[0], y0 - 1, a[2], y0, z0 - 0.3, zz + 0.95); B_MARB.rect(a[0], y1, a[2], y1 + 1, z0 - 0.3, zz + 0.95)
        else: B_MARB.rect(x0 - 1, a[1], x0, a[3], z0 - 0.3, zz + 0.95); B_MARB.rect(x1, a[1], x1 + 1, a[3], z0 - 0.3, zz + 0.95)
# À L'OUEST (à droite sur l'image) : la terrasse haute au-dessus du canal, son escalier le long du mur, le portique à 45°, la rotonde à deux étages
for (x0, y0, x1, y1) in ((250, 518, 261, 648), (261, 518, 285, 544), (261, 572, 285, 648)): rect("Terrasse ouest du temple", x0, y0, x1, y1, zcour - 24, zs2, M['pave'])
escalier(261, 545, 285, 571, zc, zs2, 'o', 16)      # comme sur l'image des combats : il monte du parvis vers l'ouest, en face de celui de l'est
for (x0, y0, x1, y1) in ((284, 518, 285, 544), (284, 572, 285, 648), (251.05, 518, 284, 519), (251.05, 647, 284, 648)): B_MARB.rect(x0, y0, x1, y1, zs2, zs2 + 0.95)
balu_line(250.5, 518, 250.5, 648, zs2)                 # le bord ouest : ouvert là où le chemin part dans la pente
portique45("Grand temple tourne (a droite sur l'image)", 266, 531, 16, 13, zs2, 4.8, -math.pi / 4)      # mesuré sur l'image : tout près, au bout nord de la terrasse
rotonde("Rotonde haute (a droite sur l'image)", 259, 611, 9, zs2, 3, h_et=2.7)      # mesuré sur l'image : une tour ronde fine, 12 m de haut, à côté du temple
rotonde("Petit kiosque a dome (a droite sur l'image)", 274, 598, 4, zs2, 1, h_et=2.6)
B_MARB.rect(251.5, 577, 257, 587, zs2, zs2 + 0.5); B_EAU.rect(252.3, 577.8, 256.2, 586.2, zs2 + 0.5, zs2 + 0.56)        # le bassin d'où part la cascade
B_EAU.rect(248.6, 579, 250, 584, hz(246, 581) - 0.3, zs2 + 0.4)                                            # la cascade du temple, qui tombe vers le canal
for k, (x0, y0, x1, y1) in enumerate(((252, 574, 261, 592), (266, 576, 283, 590), (252, 630, 270, 644))):
    B_MARB.rect(x0, y0, x1, y1, zs2, zs2 + 0.4); B_MASS.rect(x0 + 0.7, y0 + 0.7, x1 - 0.7, y1 - 0.7, zs2 + 0.4, zs2 + 0.7)
    for q in range(max(1, int((y1 - y0) / 9))): (ARBRES and (B_TRNK.cyl((x0 + x1) / 2, y0 + 5 + q * 9, 0.45, zs2 + 0.4, zs2 + 1.8, 6), B_BUSH.blob((x0 + x1) / 2, y0 + 5 + q * 9, zs2 + 2.5, 0.95)))
# À L'EST (à gauche sur l'image) : la terrasse haute, son grand escalier, le pavillon à 45°, la rotonde, le bâtiment à arcades du fond ; le mémorial
for (x0, y0, x1, y1) in ((429, 540, 462, 705), (405, 540, 429, 544), (405, 572, 429, 705)): rect("Terrasse est du temple", x0, y0, x1, y1, zcour - 24, zs2, M['pave'])
escalier(405, 545, 429, 571, zc, zs2, 'e', 16)
for (x0, y0, x1, y1) in ((405, 573, 406, 650), (461, 540, 462, 586.5), (461, 597.5, 462, 705), (406.05, 540, 460.95, 541), (406.05, 704, 460.95, 705)): B_MARB.rect(x0, y0, x1, y1, zs2, zs2 + 0.95)      # une ouverture : le haut de l'escalier de l'est
portique45("Pavillon a colonnes tourne (a gauche sur l'image)", 433, 606, 14, 11, zs2, 3.6, -3 * math.pi / 4)
rotonde("Rotonde (a gauche sur l'image)", 420, 662, 13, zs2, 2, h_et=3.3)      # mesuré sur l'image : à côté du temple, deux étages et un dôme
rect("Arcades en haut de l'escalier (a gauche sur l'image)", 446, 556, 462, 584, zs2, zs2 + 3.6); roof_balustrade(446, 556, 462, 584, zs2 + 3.6)
for y in (561, 567, 573, 579): B_LANT.rect(445.6, y - 1.7, 446, y + 1.7, zs2 + 0.3, zs2 + 2.8)
rect("Haute maison a fenetres du fond (a gauche sur l'image)", 432, 630, 446, 644, zs2, zs2 + 8.2); roof_balustrade(432, 630, 446, 644, zs2 + 8.2); B_MARB.rect(431.5, 629.5, 446.5, 644.5, zs2 + 4.0, zs2 + 4.3)
for y in (633.5, 637, 640.5):
    for z0 in (0.6, 4.9): B_LANT.rect(431.6, y - 1.0, 432, y + 1.0, zs2 + z0, zs2 + z0 + 2.6); B_LANT.rect(432 + (y - 633.5) + 2.5, 629.6, 432 + (y - 633.5) + 4.5, 630, zs2 + z0, zs2 + z0 + 2.6)
cyl('Memorial socle', 413, 585, 5, zs2, zs2 + 0.5, 8, M['temple']); box('Memorial stele', 413, 584.5, 4.2, 1.8, zs2 + 0.5, zs2 + 2.8, 0, M['temple'])
for k, (x0, y0, x1, y1) in enumerate(((408, 624, 427, 644), (432, 544, 444, 554), (408, 576, 418, 579), (436, 686, 458, 702))):
    B_MARB.rect(x0, y0, x1, y1, zs2, zs2 + 0.4); B_MASS.rect(x0 + 0.7, y0 + 0.7, x1 - 0.7, y1 - 0.7, zs2 + 0.4, zs2 + 0.7)
    if y1 - y0 > 8: (ARBRES and (B_TRNK.cyl((x0 + x1) / 2, (y0 + y1) / 2, 0.45, zs2 + 0.4, zs2 + 1.8, 6), B_BUSH.blob((x0 + x1) / 2, (y0 + y1) / 2, zs2 + 2.5, 0.95)))
# les murs de la colline du temple : des petits jardins creusés dans le mur, en rangs décalés (rien de nu)
def wall_garden(x, y, nx, ny, z_top, vus_seulement=False):
    """(nx, ny) = vers l'extérieur du mur. On descend tant qu'on est au-dessus du sol. vus_seulement : seulement ceux qui se voient sur l'image des combats"""
    ang = math.atan2(ny, nx) + math.pi / 2; g = hz(x + nx * 4.0, y + ny * 4.0); r_ = 0; n_ = 0
    while z_top - 1.0 - 1.5 * r_ - 0.6 > g + 0.4 and r_ < 14:
        zt = z_top - 1.0 - 1.5 * r_; off = 2.0 if r_ % 2 else -2.0
        px, py = x + nx * 0.9 - ny * off, y + ny * 0.9 + nx * off
        if vus_seulement and not any(vu_combat(px + ex_, py + ey_, z_, 0.03) for ex_ in (-3.2, 0.0, 3.2) for ey_ in (-3.2, 0.0, 3.2) for z_ in (zt - 0.6, zt + 0.6)): r_ += 1; continue
        n_ += 1
        B_MARB.box(px, py, 6.0, 2.6, zt - 0.6, zt, ang); B_BUSH.box(px, py, 5.2, 2.0, zt, zt + 0.4, ang)
        if r_ % 2 == 0: B_MASS.box(px, py, 3.0, 1.4, zt + 0.4, zt + 0.6, ang)
        r_ += 1
    return n_
nwg = 0
MURS_ARCADES_TEMPLE = True          # 11 décembre, 14 h 30 : Romain, « des sortes de jardinières horribles… tu pourrais les enlever et mettre des arcades qui s'empilent »
if MURS_ARCADES_TEMPLE:
    def sol_mur_(x, y):
        g_ = hz(x, y); s_ = ge_sol(x, y) if GRAND_ESCALIER else None; return g_ if s_ is None else max(g_, s_)
    def mur_(xa, ya, xb, yb, nx, ny, z_top):
        def sol_(t): x_, y_ = xa + (xb - xa) * t, ya + (yb - ya) * t; return sol_mur_(x_ + nx * 4.0, y_ + ny * 4.0)
        return mur_arcades(xa, ya, xb, yb, nx, ny, lambda t: z_top, sol_, evite=lambda x, y: near_path(x, y, 3.5), n_rangs=2)    # 17 h 49 : « même chose » (les deux rangs du bas)
    # (les deux petits murs de chaque côté du parvis, x = 285 et x = 405, gardent leurs petits jardins : ils sont au bas de l'image des combats)
    # (11 décembre, 17 h 48 — Romain : « et celles qui sont sur les côtés aussi… celles qui sont sur le côté droit » : plus d'arcades sur le mur nord de la terrasse ouest)
    for (xa, ya, xb, yb, nx, ny, zt_) in ((462, 540, 405, 540, 0, -1, zs2),
                                          (405, 705, 462, 705, 0, 1, zs2), (462, 705, 462, 540, 1, 0, zs2), (285, 703, 405, 703, 0, 1, zsd)):
        nwg += mur_(xa, ya, xb, yb, nx, ny, zt_)
    print('les murs de la colline du temple : des arcades,', nwg, 'arches (a la place des petits jardins)')
    n_vus_ = 0                                                             # les petits jardins qui se voient sur l'image des combats restent (elle ne change pas)
    for x in range(255, 284, 8): n_vus_ += wall_garden(x, 518, 0, -1, zs2, vus_seulement=True)
    for x in range(410, 460, 8):
        if not near_path(x, 539, 7.5): n_vus_ += wall_garden(x, 540, 0, -1, zs2, vus_seulement=True)
    print('   (gardes, parce qu ils se voient sur l image des combats :', n_vus_, 'petits jardins)')
for x in range(290, 402, 8) if not MURS_ARCADES_TEMPLE else []:
    if not near_path(x, 506, 7.5): nwg += wall_garden(x, 507, 0, -1, zc)                 # le grand mur nord du parvis
for y in range(512, 518, 8): nwg += wall_garden(285, y, -1, 0, zc)
for y in range(512, 538, 8):
    if not near_path(406, y, 7.5): nwg += wall_garden(405, y, 1, 0, zc)
for x in (range(255, 284, 8) if not MURS_ARCADES_TEMPLE else []): nwg += wall_garden(x, 518, 0, -1, zs2)      # la terrasse ouest : son mur nord (à l'ouest et au sud, plus de mur : la pente douce)
for x in (range(410, 460, 8) if not MURS_ARCADES_TEMPLE else []):
    if not near_path(x, 539, 7.5): nwg += wall_garden(x, 540, 0, -1, zs2)                 # la terrasse est : nord (côté cratère)
    nwg += wall_garden(x, 705, 0, 1, zs2)
for y in (range(545, 705, 8) if not MURS_ARCADES_TEMPLE else []):
    if not near_path(463, y, 7.5): nwg += wall_garden(462, y, 1, 0, zs2)
for x in (range(290, 402, 8) if not MURS_ARCADES_TEMPLE else []): nwg += wall_garden(x, 703, 0, 1, zsd)                        # derrière le temple
print('petits jardins dans les murs du temple :', nwg)
for x in range(290, 404, 9):                                              # au pied du mur, derrière le temple
    if near_path(x, 708, 9): continue
    z = hz(x, 708); B_MARB.box(x, 708, 7.5, 5, z - 1.5, z + 0.3); B_MASS.box(x, 708, 6.5, 4, z + 0.3, z + 0.65)
    if (x // 9) % 2: (ARBRES and (B_TRNK.cyl(x, 708, 0.5, z + 0.3, z + 1.9, 6), B_BUSH.blob(x, 708, z + 2.7, 1.1)))
def crystal(name, x, y, z, r, h, material):
    vs = [(wx(x), wy(y), z)] + [(wx(x + math.cos(a) * r), wy(y + math.sin(a) * r), z + h * .45) for a in [k * math.pi / 3 for k in range(6)]] + [(wx(x), wy(y), z + h)]
    fs = [(0, 1 + (k + 1) % 6, 1 + k) for k in range(6)] + [(7, 1 + k, 1 + (k + 1) % 6) for k in range(6)]
    return add_mesh(name, vs, fs, material, C_DIV)
crystal('Elyra (cristal)', TX - 8, 707, zp + 0.3, 4.5, 5.0, M['cristal']); crystal('Raban dans son cristal', TX + 8, 707, zp + 0.2, 4.2, 4.4, M['raban'])
for (x, y) in ((296, 522), (394, 541), (303, 642), (387, 642), (281, 613), (436, 572), (345, 734)):      # jamais SUR un arrêt (s1 et s4 étaient dedans : vue noire)
    z = stand(x, y)
    cyl("Petit golem d'Elyra corps", x, y, 1.6, z, z + 1.5, 8, M['golemE'], C_DIV, r_top=1.2); cyl("Petit golem d'Elyra tete", x, y, .9, z + 1.5, z + 2.0, 8, M['golemE'], C_DIV)

# ---------- piliers géants qui portent la voûte (les 4 du plan + d'autres au loin) et cristaux géants ----------
CEIL_F = None                    # le plafond plus bas (« LE PLAFOND PLUS BAS », à la fin) : une fois calculé, ceil_z le suit
def ceil_z0(X, Y): return 62 - 74.8 * max(0.0, math.hypot(X, Y) / 180.0 - 0.55) ** 1.6
def ceil_z(X, Y): return CEIL_F(X, Y) if CEIL_F else ceil_z0(X, Y)
def spike(name, X, Y, Zs, r, h, material, collection, down=False, tilt=(0.0, 0.0)):
    """cristal : pointe à 6 côtés ; (X, Y, Zs) en mètres = le pied (ou l'attache au plafond si down)"""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * 0.12, depth=h)
    for v in bm.verts: v.co.z += h / 2
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(material)
    o = bpy.data.objects.new(name, me); o.location = (X, Y, Zs); o.rotation_euler = ((math.pi if down else 0) + tilt[0], tilt[1], random.random() * 6.28); collection.objects.link(o); return o
CXM = ['cx1', 'cx2', 'cx3', 'cx1', 'cx2']
def cluster_up(name, px, py, z, size, collection=None):
    rr = random.Random(int(px * 7 + py * 13))
    for k in range(5):
        a = k * 1.2566 + rr.uniform(-.3, .3); d = 0 if k == 0 else size * 0.22
        h = size * (1.0 if k == 0 else rr.uniform(0.45, 0.8))
        spike(name, wx(px) + math.cos(a) * d, wy(py) + math.sin(a) * d, z - 0.3, size * 0.16, h, M[CXM[(k + int(px)) % 5]], collection or C_DIV, tilt=(0 if k == 0 else math.sin(a) * 0.35, 0 if k == 0 else -math.cos(a) * 0.35))
def cluster_down(name, X, Y, size, collection):
    rr = random.Random(int(X * 3 + Y * 5)); zc0 = ceil_z(X, Y) + 2
    for k in range(rr.randint(4, 7)):
        a = rr.uniform(0, 6.28); d = 0 if k == 0 else rr.uniform(0.1, 0.35) * size
        h = size * (1.0 if k == 0 else rr.uniform(0.35, 0.75))
        spike(name, X + math.cos(a) * d, Y + math.sin(a) * d, zc0, size * 0.11, h, M[CXM[(k + int(abs(X))) % 5]], collection, down=True, tilt=(rr.uniform(-.12, .12), rr.uniform(-.12, .12)))
def giant_pillar(name, px, py, lit, collection):
    X, Y = wx(px), wy(py); z = hz(px, py); top = ceil_z(X, Y)
    cyl(name + ' socle', px, py, 26, z - 2, z + 1.2, 28, M['marbre'], collection); cyl(name + ' base', px, py, 20, z + 1.2, z + 3.2, 28, M['marbre'], collection, r_top=15)
    cyl(name + ' fut', px, py, 15, z + 3.2, top - 9, 28, M['marbre'], collection, r_top=13)
    for zz in (z + 12, z + 24, z + 36):
        if zz < top - 10: cyl(name + ' anneau dore', px, py, 16.5, zz, zz + 0.9, 28, M['gold'], collection)
    cyl(name + ' chapiteau', px, py, 13, top - 9, top + 4, 28, M['marbre'], collection, r_top=34)
    for k in range(6):
        a = k * math.pi / 3
        if CRISTAUX: spike(name + (' cristal allume' if lit else ' cristal eteint'), X + math.cos(a) * 3.6, Y + math.sin(a) * 3.6, z + 7.5, 0.55, 3.2, M['allume'] if lit else M['pilier'], collection, tilt=(math.sin(a) * 0.5, -math.cos(a) * 0.5))
for i, (px, py, lit) in enumerate(D['pillars']): giant_pillar(f'Pilier de la voute {i+1}', px, py, lit, C_BAT)
PIL_LOIN = [(-120, 120), (-150, 480), (100, -140), (420, -170), (800, 60), (830, 420), (780, 760), (380, 860), (60, 840), (-190, 760), (232, 800), (462, 800)]
for i, (px, py) in enumerate(PIL_LOIN):
    if mont_d(px, py) <= 0 and bool(cave_dedans(px, py)): giant_pillar(f'Pilier de la voute au loin {i+1}', px, py, False, C_LOIN)
# L'ARCHE DU FOND : derrière le temple, deux grands piliers de roche nue (5,6 m de large en bas, qui s'évasent en haut), et la voûte qui descend sur eux en arche :
# une bande de roche en demi-cercle d'un pilier à l'autre (22 m d'écartement), et la roche qui la relie à la voûte ; derrière, l'alcôve se referme.
B_ROC = Batch("L'arche du fond : piliers et arche de roche", M['paroi'], C_TER)
z_pied = max(hz(*ARCHE_P[0]), hz(*ARCHE_P[1])) - 1.0; z_naiss = 44.0; R_arc = (ARCHE_P[1][0] - ARCHE_P[0][0]) / 2.0; xc_arc = (ARCHE_P[0][0] + ARCHE_P[1][0]) / 2.0; y_arc = ARCHE_P[0][1]
for (px_, py_) in ARCHE_P:
    B_ROC.cyl(px_, py_, 14.0, z_pied, z_naiss - 8.0, 11, r_top=15.5); B_ROC.cyl(px_, py_, 15.5, z_naiss - 8.0, z_naiss + 2.0, 11, r_top=24.0)
    B_ROC.cyl(px_ + 3.0, py_ + 5.0, 9.0, z_pied, z_naiss - 14.0, 7, r_top=6.0)                       # un contrefort, pour que ça ne fasse pas une colonne trop lisse
vs_a, fs_a = [], []; NA = 18; ep_ = 12.0; prof_ = 30.0                                                  # l'arche : épaisseur 2,4 m, profondeur 6 m
for k_ in range(NA + 1):
    th = math.pi * k_ / NA; cx_ = xc_arc + (R_arc - 6.0) * math.cos(th)
    for (rr, yy) in ((R_arc - 6.0, y_arc - prof_ / 2), (R_arc - 6.0 + ep_, y_arc - prof_ / 2), (R_arc - 6.0 + ep_, y_arc + prof_ / 2), (R_arc - 6.0, y_arc + prof_ / 2)):
        vs_a.append((wx(xc_arc + rr * math.cos(th)), wy(yy), z_naiss + rr * SX * math.sin(th) * 0.9))
for k_ in range(NA):
    a0_, a1_ = 4 * k_, 4 * (k_ + 1)
    for q_ in range(4): fs_a.append((a0_ + q_, a0_ + (q_ + 1) % 4, a1_ + (q_ + 1) % 4, a1_ + q_))
add_mesh("L'arche du fond (la voute qui descend sur les piliers)", vs_a, fs_a, M['paroi'], C_TER)
z_cle = z_naiss + (R_arc - 6.0 + ep_) * SX * 0.9
# la roche entre l'arche et la voûte (la voûte « vient sur les piliers »), et de chaque côté la paroi qui rejoint les piliers : des masses de roche irrégulières
# (des cônes renversés qui pendent de la voûte, comme une draperie de pierre), pas des blocs taillés
rroc = random.Random(29)
for k_ in range(15):
    u_ = -R_arc - 30.0 + (2 * R_arc + 60.0) * k_ / 14.0; bas_ = z_cle - 1.0 + 2.5 * abs(u_) / R_arc + rroc.uniform(-1.0, 1.5)
    if abs(u_) > R_arc - 4.0: bas_ = min(bas_, z_naiss - 6.0 + rroc.uniform(-3.0, 2.0))
    B_ROC.cyl(xc_arc + u_ + rroc.uniform(-3, 3), y_arc + rroc.uniform(-6, 10), rroc.uniform(4.0, 7.0), bas_, 72.0, 7, r_top=rroc.uniform(16.0, 22.0))
for (px_, py_) in ARCHE_P:                                                                                # des bosses sur les piliers, pour qu'ils aient l'air de roche
    for k_ in range(4):
        a_ = rroc.uniform(0, 2 * math.pi); zz_ = rroc.uniform(z_pied + 4, z_naiss - 6)
        B_ROC.cyl(px_ + math.cos(a_) * 11.0, py_ + math.sin(a_) * 11.0, rroc.uniform(4.0, 6.5), zz_ - rroc.uniform(4, 8), zz_ + rroc.uniform(4, 8), 6, r_top=rroc.uniform(2.0, 4.0))
# LES CRISTAUX DE L'ARCHE — Romain, 11 décembre, 13 h 49 : « l'arche que tu as faite derrière le temple… est-ce que tu peux mettre des énormes cristaux là, qui
# soient jolis, un peu en forme d'arche, pour que vraiment on mette en valeur encore plus le temple d'Elyra » ; « ils sont derrière… là où il y a les 2 piliers ».
# Une couronne de grands cristaux qui suit l'arche par-dessus, tournés vers l'extérieur (comme des rayons), les plus grands en haut, par grappes de trois ; et
# deux gerbes au pied des deux piliers. Rien de ce qui se verrait sur l'image des combats (testé cristal par cristal : la pointe, le milieu, le pied).
ARCHE_CRISTAUX = False            # 11 décembre, 14 h 17 : Romain ne veut pas de couronne → « LES CRISTAUX DES DEUX PILIERS » (dans « LE PLAFOND PLUS BAS », plus bas)
if ARCHE_CRISTAUX:
    n_ac_ = [0, 0]; rac_ = random.Random(61); CXA_ = [M['cx1'], M['cx2'], M['cx3']]
    def cristal_dirige(name, X, Y, Z, r, h, mat_, th, coll):
        """un cristal (pointe à 6 côtés) de pied (X, Y, Z) en mètres, tourné dans le plan de l'arche : th = l'angle depuis l'horizontale vers l'est"""
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r * 0.1, depth=h)
        for v in bm.verts: v.co.z += h / 2
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat_)
        o = bpy.data.objects.new(name, me); o.location = (X, Y, Z); o.rotation_euler = (0.0, math.pi / 2 - th, 0.0); coll.objects.link(o); return o
    def vu_cristal(X, Y, Z, h, th):
        for f_ in (0.0, 0.5, 1.0):
            x_, z_ = X + math.cos(th) * h * f_, Z + math.sin(th) * h * f_
            if vu_combat(340 + x_ / SX, 350 - Y / SX, z_, 0.03): return True
        return False
    xca_, yca_ = wx(xc_arc), wy(y_arc - prof_ / 2 - 1.0)
    rext_ = (R_arc - 6.0 + ep_) * SX                                                     # le rayon du dessus de l'arche (en mètres, l'arche est écrasée de 0,9 en hauteur)
    for k_ in range(13):
        th_ = math.pi * (k_ + 0.5) / 13
        for (dth_, fh_, fr_) in ((0.0, 1.0, 1.0), (-0.16, 0.62, 0.75), (0.16, 0.62, 0.75)):
            t2_ = th_ + dth_ + rac_.uniform(-0.04, 0.04)
            X_ = xca_ + (rext_ - 0.4) * math.cos(th_); Z_ = z_naiss + (rext_ - 0.4) * math.sin(th_) * 0.9
            h_ = (4.0 + 5.0 * math.sin(th_) ** 2) * fh_ * rac_.uniform(0.85, 1.1); r_ = h_ * 0.16 * fr_
            Y_ = yca_ + rac_.uniform(-0.8, 0.8)
            if vu_cristal(X_, Y_, Z_, h_, t2_): n_ac_[1] += 1; continue
            cristal_dirige("Cristaux de l'arche", X_, Y_, Z_, r_, h_, CXA_[(k_ + int(dth_ * 10)) % 3], t2_, C_DIV); n_ac_[0] += 1
    for (px_, py_) in ARCHE_P:                                                            # au pied des deux piliers, une gerbe de cristaux
        for k_ in range(6):
            a_ = 2 * math.pi * k_ / 6 + 0.3; X_, Y_ = wx(px_) + math.cos(a_) * 3.2, wy(py_ - 14.0) + math.sin(a_) * 1.2
            Z_ = hz(px_, py_ - 14.0) - 0.3; h_ = rac_.uniform(3.0, 6.5); t2_ = math.pi / 2 + rac_.uniform(-0.35, 0.35)
            if vu_cristal(X_, Y_, Z_, h_, t2_): n_ac_[1] += 1; continue
            cristal_dirige("Cristaux de l'arche (pied des piliers)", X_, Y_, Z_, h_ * 0.18, h_, CXA_[k_ % 3], t2_, C_DIV); n_ac_[0] += 1
    print("les cristaux de l'arche :", n_ac_[0], 'poses,', n_ac_[1], "enleves (ils se verraient sur l'image des combats)")
rngc = random.Random(11)
if CRISTAUX_PLAFOND: cluster_down('Cristal geant du plafond (centre)', -4.0, -6.0, 30.0, C_VOUTE)
for k in range(34):
    X, Y = rngc.uniform(-120, 120), rngc.uniform(-120, 120)
    q_ = rngc.uniform(9, 20)
    if CRISTAUX_PLAFOND and mont_d(340 + X / SX, 350 - Y / SX) <= 0: cluster_down('Cristal geant du plafond', X, Y, q_, C_VOUTE)
fxb, fyb = gs(336, 52, 335, 55, 1.35)
for (px, py, z, size) in [(530, 360, ze + 0.55, 5.0), (366, 434, zm + 0.9, 3.6), (fxb, fyb, zb + 0.9, 3.0), (108, 272, pond_level - 0.3, 4.2), (291, 646, zcour + 0.15 + 1.4 + 7.0, 3.0), (385, 639, zcour + 0.15 + 1.4 + 3.6, 2.6),
                          (112, 226, za, 3.0), (168, 226, za, 3.0), (452, 150, zo + 0.3, 3.6), (566, 150, zo + 0.3, 3.6), (452, 218, zo + 0.3, 3.6), (566, 218, zo + 0.3, 3.6),
                          (300, 588, zcour + 0.15, 3.8), (390, 588, zcour + 0.15, 3.8)]:
    if CRISTAUX or (px, py) == (530, 360): cluster_up('Cristal geant', px, py, z, size)

# ---------- rien de sauvage : tout le sol libre est planté et meublé (massifs, buissons, petits arbres, lanternes, bancs, cristaux) ----------
OGX, OGY = np.meshgrid(np.arange(0, 681, dtype=float), np.arange(0, 701, dtype=float))
OCC = (OGX < 28) | (OGX > 652) | (OGY < 32) | (OGY > 668)
OCC |= dist_poly(CANAL_LONG, OGX, OGY) < 14.5
for S in D['streams']: OCC |= dist_poly(S, OGX, OGY) < 4.5
for path in PATHS: OCC |= dist_poly(path['P'], OGX, OGY) < path['w'] / 2 + 2.0
for (rx, ry, rw, rh) in D['rec']: OCC |= (OGX > rx - 1) & (OGX < rx + rw + 1) & (OGY > ry - 1) & (OGY < ry + rh + 1)
for (ex, ey, er) in D['exc']: OCC |= np.hypot(OGX - ex, OGY - ey) < er
for (zx0, zy0, zx1, zy1) in (GE_ZONE if GRAND_ESCALIER else []): OCC |= (OGX > zx0 - 3) & (OGX < zx1 + 3) & (OGY > zy0 - 3) & (OGY < zy1 + 3)     # le grand escalier : rien de posé au hasard
for (px, py, lit) in D['pillars']: OCC |= np.hypot(OGX - px, OGY - py) < 28
for (x, y, a, kind, t, v) in LOTS:
    if kind == 'retire': continue
    c, s = math.cos(a), math.sin(a); u = (OGX - x) * c + (OGY - y) * s; w_ = -(OGX - x) * s + (OGY - y) * c
    OCC |= (np.abs(u) < 16.5) & (np.abs(w_) < 13.5)
OCC |= np.hypot((OGX - 108) / 26, (OGY - 272) / 14) < 1; OCC |= np.hypot(OGX - 172, OGY - 298) < 13; OCC |= np.hypot(OGX - 615, OGY - 351) < 26
OCC |= gr_dans(OGX, OGY) & (OGY <= gr_front(OGX) + 2.0)                  # l'entaille ouverte de l'entrée de la grande grotte
OCC |= np.hypot(OGX - 430, OGY - 298) < 12; OCC |= np.hypot(OGX - 413, OGY - 585) < 7
OCC_SANS_ARBRES = OCC.copy()                     # (les arbres du plan ne sont plus posés, mais leur place reste libre pour les massifs ; pas pour les étals)
for (x, y, s, t) in D['trees']:
    if s >= 3.2: OCC |= np.hypot(OGX - x, OGY - y) < 3.0
for a_ in JARDIN_ALLEES: OCC |= dist_poly([tuple(q) for q in a_['P'][::3]] + [tuple(a_['P'][-1])], OGX, OGY) < 4.5
OCC |= np.hypot(OGX - FONT_C[0], OGY - FONT_C[1]) < FONT_R + 3; OCC |= dist_poly(FONT_CASC, OGX, OGY) < 7
OCC |= (OGX > MIROIR[0] - 3) & (OGX < MIROIR[2] + 3) & (OGY > MIROIR[1] - 3) & (OGY < MIROIR[3] + 3)

# ---------- LE MARCHÉ ÉTALÉ — Romain, 11 décembre, 1 h 53 – 1 h 55 : « étaler les étals sur toute la zone […] que le marché, il soit pas juste sur une place,
# qu'il soit un peu plus étalé » ; « tu mets sur la route à côté de la serre, t'en mets un petit peu au-dessus, en dessous du cratère, sur les hauteurs, à
# droite à gauche » ; « tu agrandis vraiment la zone du marché ». Des étals sur la place (autour de la fontaine, hors des quatre allées qui en partent : le pont
# à l'ouest, l'escalier nord, l'escalier de l'est, le grand escalier au sud) et le long des rues tout autour : un étal tous les 3 m environ, de chaque côté,
# là où le sol est plat et libre (pas sur un escalier, un pont, un ruisseau, une maison, une entrée).
B_ECOM = Batch('Etals du marche : comptoirs et poteaux', M['bois'], C_BAT)
B_ETOI = [Batch('Etals du marche : toiles ' + c_, M[m_], C_BAT) for c_, m_ in (('rouges', 'etal1'), ('bleues', 'etal2'), ('ocre', 'etal3'))]
ETALS = []
def etal_cases(cx, cy, ang, mu=6.0, mv=4.6):
    i0_, i1_, j0_, j1_ = int(cx - 10), int(cx + 11), int(cy - 10), int(cy + 11)
    if i0_ < 0 or j0_ < 0 or i1_ >= OGX.shape[1] or j1_ >= OGX.shape[0]: return None
    gx_ = OGX[j0_:j1_, i0_:i1_]; gy_ = OGY[j0_:j1_, i0_:i1_]; c_, s_ = math.cos(ang), math.sin(ang)
    u_ = (gx_ - cx) * c_ + (gy_ - cy) * s_; v_ = -(gx_ - cx) * s_ + (gy_ - cy) * c_
    return (slice(j0_, j1_), slice(i0_, i1_)), (np.abs(u_) <= mu) & (np.abs(v_) <= mv)
def etal_pose(cx, cy, ang, cote, sol=None):
    """un étal de 2,2 m sur 1,6 m : une toile sur quatre poteaux, un comptoir du côté de l'allée (cote : de quel côté est l'allée, +1 ou -1 selon la normale)"""
    c_, s_ = math.cos(ang), math.sin(ang); nx_, ny_ = -s_, c_
    if sol is None:
        hs = [hz(cx + u * c_ + v * nx_, cy + u * s_ + v * ny_) for u in (-5.5, 0, 5.5) for v in (-4, 0, 4)]; z0, z1 = min(hs) - 0.15, max(hs)
    else: z0, z1 = sol, sol
    B_ECOM.box(cx - cote * 2.2 * nx_, cy - cote * 2.2 * ny_, 10.0, 2.6, z0, z1 + 0.95, ang)
    FRUITS_ = [B_TFL[0], B_TFL[4], B_TFL[1], B_PARB, B_TFL[6], B_TFL[0]]          # Romain : « des petits étals avec plein de fruits » : des petits tas en rangs
    for iu_, u in enumerate(np.arange(-4.2, 4.3, 1.4)):
        Bf_ = FRUITS_[(iu_ + len(ETALS)) % len(FRUITS_)]
        for v in (-0.6, 0.6): Bf_.cyl(cx - cote * 2.2 * nx_ + u * c_ + v * nx_, cy - cote * 2.2 * ny_ + u * s_ + v * ny_, 0.55, z1 + 0.95, z1 + 1.18, 8, r_top=0.25)
    for u in (-5.0, 5.0):
        for v in (-3.5, 3.5): B_ECOM.cyl(cx + u * c_ + v * nx_, cy + u * s_ + v * ny_, 0.3, z0, z1 + 2.3, 5)
    B_ETOI[len(ETALS) % 3].box(cx, cy, 11.0, 8.0, z1 + 2.3, z1 + 2.42, ang); ETALS.append((cx, cy, ang))
# ce qui est déjà pris : les chemins et les venelles (un étal peut border l'allée, à 16 cm du bord), les ruisseaux, les maisons, les bâtiments, les places,
# le canal, le cratère, la montagne, la grotte, le grand escalier, les allées du jardin
ETAL_OCC = (LAB[:OCC.shape[0], :OCC.shape[1]] != 0) | (np.hypot(OGX - CRAT[0], OGY - CRAT[1]) < 37) | mont_dedans(OGX, OGY) | gr_dans(OGX, OGY)
for p_ in PATHS: ETAL_OCC |= dist_poly([tuple(q) for q in p_['P']], OGX, OGY) < p_['w'] / 2 + 0.8
for S_ in D['streams']: ETAL_OCC |= dist_poly(S_, OGX, OGY) < 4.5
for (x, y, a, kind, t, v) in LOTS:
    if kind == 'retire': continue
    c, s_ = math.cos(a), math.sin(a); u = (OGX - x) * c + (OGY - y) * s_; w_ = -(OGX - x) * s_ + (OGY - y) * c
    ETAL_OCC |= (np.abs(u) < 16.5) & (np.abs(w_) < 13.5)
for (zx0, zy0, zx1, zy1) in (GE_ZONE if GRAND_ESCALIER else []): ETAL_OCC |= (OGX > zx0 - 3) & (OGX < zx1 + 3) & (OGY > zy0 - 3) & (OGY < zy1 + 3)
for a_ in JARDIN_ALLEES: ETAL_OCC |= dist_poly([tuple(q) for q in a_['P'][::3]] + [tuple(a_['P'][-1])], OGX, OGY) < 4.5
B_SOCLE = Batch('Etals du marche : socles de pierre', M['pave'], C_BAT)
def etal_place(rect_, top_, exclus, pas=(9.5, 8.5)):
    """des étals sur une place : de haut en bas, de gauche à droite, au premier endroit libre (en long ou en travers), hors des allées qui la traversent"""
    PL = np.zeros(OCC.shape, bool); PL[int(rect_[1]) + 1:int(rect_[3]), int(rect_[0]) + 1:int(rect_[2])] = True
    PL &= ~exclus
    for p_ in PATHS:
        if p_.get('venelle') and not p_['name'].startswith('Allee de Serre'): continue
        if dist1([tuple(q) for q in p_['P']], (rect_[0] + rect_[2]) / 2, (rect_[1] + rect_[3]) / 2) > 80: continue
        PL &= dist_poly([tuple(q) for q in p_['P']], OGX, OGY) > p_['w'] / 2 + 1.0
    n0 = len(ETALS)
    for cy_ in np.arange(rect_[1] + 5.0, rect_[3] - 4.0, 1.0):
        for cx_ in np.arange(rect_[0] + 6.0, rect_[2] - 5.0, 1.0):
            for ang_ in (0.0, math.pi / 2):
                r_ = etal_cases(cx_, cy_, ang_, 5.8, 4.2)
                if r_ is None or not PL[r_[0]][r_[1]].all(): continue
                etal_pose(cx_, cy_, ang_, 1, top_); r2 = etal_cases(cx_, cy_, ang_, *pas); PL[r2[0]][r2[1]] = False
                ETAL_OCC[np.hypot(OGX - cx_, OGY - cy_) < 8] = True; break
    return len(ETALS) - n0
# 1. sur la grande place : autour de la fontaine, en dehors des quatre allées (le pont, l'escalier nord, l'escalier de l'est, le grand escalier)
ex_ = ((OGX >= 334) & (OGX <= 366) & (OGY >= 396) & (OGY <= 414)) | ((OGX >= 381) & (OGY <= 413)) | (np.hypot(OGX - 366, OGY - 434) <= 7.0)   # la halle, le four, la fontaine
n_grande = etal_place((332, 396, 400, 468), zm + 0.15, ex_)
# 2. sur la petite place devant la serre, au bout du pont
n_serre = etal_place(PSERRE, LV['pserre'] + 0.15, np.zeros(OCC.shape, bool))
# 3. tout autour, là où il reste de la place : de la serre à la voie sacrée, du dessus du marché au cratère ; chaque étal tourné vers la rue la plus proche
#    (à 5 m au plus), sur un sol presque plat (1,2 m d'écart au plus sous l'étal : un socle de pierre rattrape la pente)
ZONE_M = (198, 338, 500, 548)
segs_ = []
for p_ in PATHS:
    if not p_.get('regle') or p_.get('venelle') or p_.get('roche'): continue
    for (a, b), (c, e) in zip(p_['P'][:-1], p_['P'][1:]): segs_.append((a, b, c, e, p_['w'], p_))
re_ = random.Random(5); cands_ = [(x, y) for y in np.arange(ZONE_M[1], ZONE_M[3], 3.0) for x in np.arange(ZONE_M[0], ZONE_M[2], 3.0)]; re_.shuffle(cands_)
n_rues = 0; n_rues_prt = 0
for (x, y) in cands_:
    if ETAL_OCC[int(y), int(x)]: continue
    best = None
    for (a, b, c, e, w, p_) in segs_:
        vx, vy = c - a, e - b; L2 = vx * vx + vy * vy + 1e-9; t = max(0.0, min(1.0, ((x - a) * vx + (y - b) * vy) / L2)); dd = math.hypot(x - a - t * vx, y - b - t * vy) - w / 2
        if best is None or dd < best[0]: best = (dd, math.atan2(vy, vx), p_, a + t * vx, b + t * vy, (x - a - t * vx, y - b - t * vy))
    dd, ang, p_, px, py, (nx_, ny_) = best
    if not (5.4 <= dd <= 31.6): continue
    r_ = etal_cases(x, y, ang)
    if r_ is None or ETAL_OCC[r_[0]][r_[1]].any(): continue
    c_, s_ = math.cos(ang), math.sin(ang); hs = [hz(x + u * c_ - v * s_, y + u * s_ + v * c_) for u in (-5.5, 0, 5.5) for v in (-4, 0, 4)]
    hp = float(p_['h'][int(np.argmin(np.hypot(p_['pts'][:, 0] - px, p_['pts'][:, 1] - py)))])
    if max(hs) - min(hs) > 1.2 or not (hp - 2.5 <= max(hs) <= hp + 1.0): continue
    cote = 1 if (-s_ * nx_ + c_ * ny_) > 0 else -1                 # de quel côté de la rue est l'étal (le comptoir regarde la rue)
    sur_prt_ = GRANDS_PARTERRES and bool((PZONE[r_[0]] & r_[1]).any())          # sur un grand parterre : il est décidé (pour ne rien changer aux autres), pas dessiné
    if sur_prt_: mq_ = bt_marque([B_SOCLE, B_ECOM, B_PARB] + B_ETOI + B_TFL)
    if max(hs) - min(hs) > 0.15: B_SOCLE.box(x, y, 11.6, 8.6, min(hs) - 0.2, max(hs), ang)
    etal_pose(x, y, ang, cote, max(hs)); ETAL_OCC[np.hypot(OGX - x, OGY - y) < 10.5] = True; n_rues += 1
    if sur_prt_: bt_annule(mq_); n_rues_prt += 1
for (cx_, cy_, a_) in ETALS: OCC |= np.hypot(OGX - cx_, OGY - cy_) < 7.5
print('le marche etale :', n_grande, 'etals sur la grande place,', n_serre, 'sur la place de la serre,', n_rues - n_rues_prt, 'autour, dans les rues (', n_rues_prt, 'laisses aux grands parterres )')

rs = random.Random(21); cnt = dict(massif=0, buisson=0, arbre=0, lanterne=0, cristal=0, banc=0)
SCAT_B = [globals().get(n_) for n_ in ('B_MARB', 'B_BUSH', 'B_MASS', 'B_TRNK', 'B_CYP', 'B_POST', 'B_LANT', 'B_CX1', 'B_CX2', 'B_BANC')]; mq_ = None; n_scat_prt = 0
for gy in range(34, 668, 6):
    for gx in range(30, 652, 6):
        if mq_: bt_annule(mq_); mq_ = None                 # le tour d'avant tombait sur un grand parterre : on efface (les tirages au sort restent les mêmes)
        x = gx + rs.uniform(-1.6, 1.6); y = gy + rs.uniform(-1.6, 1.6)
        if OCC[int(round(y)), int(round(x))]: continue
        if GRANDS_PARTERRES and PZONE[int(round(y)), int(round(x))]: mq_ = bt_marque(SCAT_B); n_scat_prt += 1
        z = hz(x, y); sl = max(abs(hz(x + 2.5, y) - hz(x - 2.5, y)), abs(hz(x, y + 2.5) - hz(x, y - 2.5)))
        ang = math.atan2(hz(x, y + 2) - hz(x, y - 2), hz(x + 2, y) - hz(x - 2, y)) + math.pi / 2
        if sl > 0.6:
            if not PETITS_MURETS: continue                       # plus de jardinières ni de niches posées au hasard sur les pentes : la pente reste un jardin (vert)
            # une pente : des jardinières de marbre en gradins (les « massifs en espalier »), une par pas de grille
            if sl > 3.2:                                        # un vrai mur (bord de place, de terrasse) : des petits jardins creusés dedans
                if rs.random() < 0.7:
                    B_MARB.box(x, y, 5.8, 3.0, z - 0.55, z + 0.1, ang); B_BUSH.box(x, y, 5.0, 2.4, z + 0.1, z + 0.5, ang); cnt['niche'] = cnt.get('niche', 0) + 1
                    if rs.random() < 0.5: B_MASS.box(x, y, 3.0, 1.6, z + 0.5, z + 0.7, ang)
                continue
            ca, sa = math.cos(ang), math.sin(ang); lows = [hz(x + u * ca - w_ * sa, y + u * sa + w_ * ca) for u in (-3, 0, 3) for w_ in (-2.2, 2.2)]
            top = z + 0.3; B_MARB.box(x, y, 6.4, 4.6, min(lows) - 0.4, top, ang)
            q = rs.random()
            if q < 0.55: B_MASS.box(x, y, 5.4, 3.6, top, top + 0.4, ang); cnt['massif'] += 1
            elif q < 0.85: B_BUSH.box(x, y, 5.4, 3.6, top, top + 0.25, ang); B_BUSH.blob(x, y, top + 0.55, rs.uniform(0.5, 0.75)); cnt['buisson'] += 1
            else:
                r = rs.uniform(0.9, 1.25); B_BUSH.box(x, y, 5.4, 3.6, top, top + 0.25, ang); (ARBRES and (B_TRNK.cyl(x, y, 0.5, top, top + 1.6, 6), B_BUSH.blob(x, y, top + 1.5 + r * 0.8, r))); cnt['arbre'] += 1
            cnt['jardiniere'] = cnt.get('jardiniere', 0) + 1
            continue
        q = rs.random()
        if q < 0.50: B_MASS.box(x, y, 5.2, 3.3, z - 0.1, z + 0.45, ang); cnt['massif'] += 1
        elif q < 0.68: rv = rs.uniform(0.45, 0.7); (ARBRES and B_BUSH.blob(x, y, z + 0.4, rv)); cnt['buisson'] += 1
        elif q < 0.80:
            if near_path(x, y, 8.0): (ARBRES and B_BUSH.blob(x, y, z + 0.4, 0.6)); cnt['buisson'] += 1
            else:
                r = rs.uniform(1.0, 1.4); cnt['arbre'] += 1
                if rs.random() < 0.33: B_CYP.cyl(x, y, 2.4, z + 0.1, z + rs.uniform(3.2, 4.6), 8, r_top=0.2)       # un arbre en pointe (cyprès)
                else: (ARBRES and (B_TRNK.cyl(x, y, 0.55, z - 0.2, z + 1.7, 6), B_BUSH.blob(x, y, z + 1.6 + r * 0.8, r)))
        elif q < 0.86:
            if LANTERNES_SUR_PIED: B_POST.cyl(x, y, 0.5, z - 0.2, z + 1.5, 6); B_LANT.blob(x, y, z + 1.75, 0.22, 1.2); cnt['lanterne'] += 1
        elif q < 0.90: (B_CX1 if rs.random() < .5 else B_CX2).cyl(x, y, 1.1, z - 0.2, z + rs.uniform(1.2, 2.2), 5, r_top=0.08); cnt['cristal'] += 1
        elif PETITS_MURETS: B_BANC.box(x, y, 6.0, 1.8, z - 0.1, z + 0.45, ang); cnt['banc'] += 1
if mq_: bt_annule(mq_); mq_ = None
print('sol libre meuble :', cnt, '(', n_scat_prt, 'effaces : sur les grands parterres )')

# ---------- LES JARDINS PARTOUT — Romain, 11 décembre, 3 h 19 : « Ouais, tu peux lancer, mais essaye de m'en mettre vraiment partout, mais pas désordonné.
# Tu essaies de me les mettre proprement, quoi » ; et « même sur le toit des bâtiments… des plantes » ; 2 h 00 : « pour les jardins, tu peux remettre des petits
# arbres… tu mets plein de petits buissons, de petits arbres » (du moulin à l'amphithéâtre). Rien n'est posé au hasard : chaque plante suit une règle, et chaque
# sorte de plante a sa couleur (pour que le peintre la retrouve d'une vue à l'autre) :
#   1. les grands arbres repères (vert bleuté) : peu nombreux, toujours aux mêmes endroits (JARDIN_REPERES, avec leur nom) ;
#   2. une bordure de fleurs (lavande) le long de chaque chemin, des deux côtés, là où le sol est de plain-pied avec lui (pas sur les ponts ni les places) ;
#   3. du moulin à l'amphithéâtre (JARDIN_ZONE) : des petits arbres et des buissons en allée le long des allées du jardin, des buissons le long des ruisseaux ;
#   4. des haies basses taillées (vert sombre) au bord de chaque terrasse qui domine une pente ;
#   5. des massifs fleuris (jaune d'or) en rangées le long des chemins, sur le plat libre (hors du jardin du moulin) ;
#   6. sur les toits plats des maisons : des jardinières de fleurs (voir les maisons ; pas sur les dômes).
# Rien sur les places, les chemins, l'eau, les étals, ni dans ce que voit l'image des combats (le parvis, la cour, le grand escalier).
# les grands arbres repères : choisis le 11 décembre parmi les endroits les plus dégagés de chaque quartier (REPERES=1 python3 build.py les liste),
# hors de ce que voit l'image des combats ; leur nom = le quartier, pour en parler et pour le peintre
if JARDINS_PARTOUT:
    from scipy import ndimage as ndi_
    H1_, W1_ = OGX.shape
    HZ1 = ndi_.map_coordinates(Z, [(OGY - Y0) / ST, (OGX - X0) / ST], order=1, mode='nearest')        # la hauteur du sol, unité par unité
    GY1_, GX1_ = np.gradient(HZ1); PENTE1 = np.hypot(GX1_, GY1_)                                    # en mètres par unité (0,2 m)
    LAB1 = LAB[:H1_, :W1_]
    VOCC = (LAB1 == -1) | ndi_.binary_dilation(LAB1 >= 1000, iterations=7)     # places, bord, canal, temple, cratère, grotte, montagne ; bâtiments et leurs colonnades
    for (x, y, a, kind, t, v) in LOTS:
        if kind == 'retire': continue
        c, s_ = math.cos(a), math.sin(a); u = (OGX - x) * c + (OGY - y) * s_; w_ = -(OGX - x) * s_ + (OGY - y) * c
        VOCC |= (np.abs(u) < 16.0) & (np.abs(w_) < 16.0)
    def fenetre(P, marge):
        P = np.asarray(P, float); x0 = max(0, int(P[:, 0].min() - marge)); x1 = min(W1_, int(P[:, 0].max() + marge) + 1)
        y0 = max(0, int(P[:, 1].min() - marge)); y1 = min(H1_, int(P[:, 1].max() + marge) + 1)
        if x1 <= x0 or y1 <= y0: return None, None
        return (slice(y0, y1), slice(x0, x1)), dist_poly([tuple(q) for q in P], OGX[y0:y1, x0:x1], OGY[y0:y1, x0:x1])
    CHEM_D = np.full(OGX.shape, 1e9)                  # distance au bord du chemin le plus proche
    for p_ in PATHS:
        sl_, d_ = fenetre(p_['P'], p_['w'] / 2 + 40)
        if sl_ is not None: CHEM_D[sl_] = np.minimum(CHEM_D[sl_], d_ - p_['w'] / 2)
    RUIS_D = np.full(OGX.shape, 1e9)
    for S_ in D['streams']:
        sl_, d_ = fenetre(S_, 30)
        if sl_ is not None: RUIS_D[sl_] = np.minimum(RUIS_D[sl_], d_)
    ALLEE_D = np.full(OGX.shape, 1e9)
    for a_ in JARDIN_ALLEES:
        sl_, d_ = fenetre(a_['P'][::2], 40)
        if sl_ is not None: ALLEE_D[sl_] = np.minimum(ALLEE_D[sl_], d_)
    VOCC |= (CHEM_D < 0.4) | (RUIS_D < 4.5) | (ALLEE_D < 3.2)
    for (cx_, cy_, a_) in ETALS: VOCC |= np.hypot(OGX - cx_, OGY - cy_) < 8.0
    VOCC |= (OGX > 248) & (OGX < 440) & (OGY > 490)                     # ce que voit l'image des combats : on n'y touche pas
    if GRANDS_PARTERRES: VOCC |= PZONE                                    # les grands parterres, les bornes et les étals des routes, et leurs abords (placés plus haut)
    FOCC = np.zeros(OGX.shape, bool)                                     # ce que les jardins ont déjà pris
    def pris(cx, cy, r):
        i0, i1, j0, j1 = int(cx - r), int(cx + r) + 1, int(cy - r), int(cy + r) + 1
        if i0 < 0 or j0 < 0 or i1 >= W1_ or j1 >= H1_: return True
        m_ = np.hypot(OGX[j0:j1, i0:i1] - cx, OGY[j0:j1, i0:i1] - cy) <= r
        return bool((VOCC[j0:j1, i0:i1] & m_).any() or (FOCC[j0:j1, i0:i1] & m_).any())
    def prendre(cx, cy, r):
        i0, i1, j0, j1 = max(0, int(cx - r)), min(W1_, int(cx + r) + 1), max(0, int(cy - r)), min(H1_, int(cy + r) + 1)
        FOCC[j0:j1, i0:i1] |= np.hypot(OGX[j0:j1, i0:i1] - cx, OGY[j0:j1, i0:i1] - cy) <= r
    def rect_masque(cx, cy, ang, hw, hd):
        r = math.hypot(hw, hd); i0, i1, j0, j1 = int(cx - r), int(cx + r) + 1, int(cy - r), int(cy + r) + 1
        if i0 < 0 or j0 < 0 or i1 >= W1_ or j1 >= H1_: return None
        c_, s_ = math.cos(ang), math.sin(ang); gx_, gy_ = OGX[j0:j1, i0:i1] - cx, OGY[j0:j1, i0:i1] - cy
        return (slice(j0, j1), slice(i0, i1)), (np.abs(gx_ * c_ + gy_ * s_) <= hw) & (np.abs(-gx_ * s_ + gy_ * c_) <= hd)
    def pris_rect(cx, cy, ang, hw, hd):
        r_ = rect_masque(cx, cy, ang, hw, hd)
        return True if r_ is None else bool(((VOCC[r_[0]] | FOCC[r_[0]]) & r_[1]).any())
    def prendre_rect(cx, cy, ang, hw, hd):
        r_ = rect_masque(cx, cy, ang, hw, hd)
        if r_ is not None: FOCC[r_[0]] |= r_[1]
    def h1(x, y): return float(HZ1[min(max(int(round(y)), 0), H1_ - 1), min(max(int(round(x)), 0), W1_ - 1)])
    nj = dict(reperes=0, bordures=0, petits_arbres=0, buissons=0, haies=0, massifs=0, toits=n_toits)
    # 1. les grands arbres repères : un tronc de 4 m, un grand houppier
    def grand_arbre(x, y):
        z = h1(x, y); B_JTRO.cyl(x, y, 1.4, z - 0.3, z + 4.2, 8, r_top=1.0)
        boule(B_GARB, x, y, z + 5.0, 2.3, 0.8); boule(B_GARB, x + 3.0, y - 2.0, z + 5.9, 1.5, 0.85); boule(B_GARB, x - 2.5, y + 2.5, z + 5.6, 1.4, 0.85)
        prendre(x, y, 6.0); nj['reperes'] += 1
    for (nom_, x, y) in JARDIN_REPERES: grand_arbre(x, y)
    # 1 bis. LES BORNES À CRISTAL — Romain, 11 décembre, 8 h 17 : « au bord de tes routes… on va établir la règle que tu vas mettre un petit pylône avec un joli
    #        cristal, un peu comme sur la photo de référence… des jolis cristaux avec une jolie forme… un petit piquet le long des routes, tous les 5 mètres ».
    #        La règle : sur chaque chemin et chaque escalier, des deux côtés, face à face, une borne tous les 5 m (25 unités), la première à 2,5 m du départ ;
    #        pas sur les ponts ni sur les places ; pas à moins de 2,4 m d'une borne d'un autre chemin (aux carrefours) ; rien qui gêne. La borne, comme sur son
    #        image de référence (`essais-peinture/reference-style-romain.jpg`) : un pilier carré de marbre blanc (socle, fût, chapiteau) d'1,07 m et, dessus,
    #        un cristal ambre lumineux, taillé à six pans, en pointe (55 cm). Elle remplace la lavande à cet endroit.
    BORNES = []; PMASK = np.zeros(OGX.shape, bool)      # là où il y a une borne : la bordure s'interrompt, mais continue de l'autre côté
    def borne(x, y, zs, zb, ang):
        z0 = min(zs, zb) - 0.2
        B_MARB.box(x, y, 2.5, 2.5, z0, zb + 0.16, ang); B_MARB.box(x, y, 1.8, 1.8, zb + 0.16, zb + 0.95, ang); B_MARB.box(x, y, 2.4, 2.4, zb + 0.95, zb + 1.07, ang)
        B_BCRI.cyl(x, y, 0.3, zb + 1.07, zb + 1.16, 6, r_top=0.62); B_BCRI.cyl(x, y, 0.62, zb + 1.16, zb + 1.44, 6); B_BCRI.cyl(x, y, 0.62, zb + 1.44, zb + 1.68, 6, r_top=0.03)
    BALU_BORNES = set()
    if GRANDS_PARTERRES:
        # 1 bis 0. LES BALUSTRADES AU BORD DU VIDE — Romain, 11 décembre, 10 h 40 : « toutes les routes qui donnent sur une pente très escarpée, ou carrément une
        #    falaise, tu mets les petites rambardes en forme de colonnes, comme sur l'image de référence ». (Le 10 décembre, 22 h 57, il avait fait enlever les
        #    parapets de tous les chemins : ici, seulement au bord du vide.) La règle :
        #    - le long de chaque chemin et escalier (pas sur les ponts ni les places, ni dans le rocher), de chaque côté, là où le sol tombe à pic à côté du chemin :
        #      plus bas qu'une pente à 45° partant du bord (de 30 cm au moins), et plus d'1 m plus bas à 2 m du bord ;
        #    - la balustrade comme sur l'image de référence : un socle de marbre (qui descend jusqu'au sol, en petit mur), des balustres en forme de petites colonnes
        #      renflées, une main courante à 90 cm, un pilier tous les 2,5 m (là où tombe une borne : la borne devient ce pilier, son cristal posé dessus) ;
        #    - elle suit le chemin (à plat le long d'un palier, en pente le long d'une volée) ; elle s'ouvre là où part un autre chemin ;
        #    - Romain, 11 h 22 : « il faut qu'elles soient toujours au bord d'un escalier, et pas derrière une jardinière… jamais derrière un petit parterre…
        #      tu les remets devant le parterre, contre l'escalier » : là où un grand parterre est entre le chemin et le vide, la balustrade reste au bord du
        #      chemin (son socle prend la place du petit trottoir du parterre), le parterre derrière elle ;
        #    - rien dans ce que voit l'image des combats.
        nj['balustrades_m'] = 0.0; nj['balustres'] = 0
        def balustre_seg(xa, ya, za, xb, yb, zb, zbas, pil=(True, True), crist=(False, False)):
            """une balustrade droite de (xa, ya) à (xb, yb) ; za, zb : le dessus de son socle à chaque bout ; zbas : le bas du socle (le sol), ou None (posée sur un mur)"""
            L = math.hypot(xb - xa, yb - ya)
            if L < 0.6: return
            ang = math.atan2(yb - ya, xb - xa); cx, cy = (xa + xb) / 2, (ya + yb) / 2
            if zbas is not None: B_MARB.pente(cx, cy, L + 0.02, 0.9, min(zbas, za - 0.25), za, min(zbas, zb - 0.25), zb, ang)       # le socle (et le mur dessous)
            B_MARB.pente(cx, cy, L + 0.02, 1.2, za + 0.68, za + 0.8, zb + 0.68, zb + 0.8, ang)                                     # la main courante
            n_ = max(1, int(round(L / 0.9)))
            for k in range(n_):                                                                                                  # les balustres
                t = (k + 0.5) / n_; x, y, z = xa + (xb - xa) * t, ya + (yb - ya) * t, za + (zb - za) * t
                B_MARB.cyl(x, y, 0.22, z, z + 0.3, 6, r_top=0.38); B_MARB.cyl(x, y, 0.38, z + 0.3, z + 0.68, 6, r_top=0.2); nj['balustres'] += 1
            for e_, (x, y, z) in enumerate(((xa, ya, za), (xb, yb, zb))):
                if not pil[e_]: continue
                B_MARB.box(x, y, 1.3, 1.3, z - 0.25 if zbas is None else min(zbas, z - 0.25), z + 0.92, ang); B_MARB.box(x, y, 1.6, 1.6, z + 0.92, z + 1.0, ang)
                if crist[e_]:                                                                                                   # le cristal d'une borne
                    B_BCRI.cyl(x, y, 0.3, z + 1.0, z + 1.09, 6, r_top=0.62); B_BCRI.cyl(x, y, 0.62, z + 1.09, z + 1.37, 6); B_BCRI.cyl(x, y, 0.62, z + 1.37, z + 1.61, 6, r_top=0.03)
            nj['balustrades_m'] += L * SX
        def combat_(x, y): return 200 < x < 470 and y > 470
        PRT_M = np.zeros(OGX.shape, bool); ETAL_M = np.zeros(OGX.shape, bool)  # là où il y a un grand parterre, un étal des routes (et 12 cm autour)
        for q in PARTERRES:
            r_ = rect_masque(q['x'], q['y'], q['ang'], q['L'] / 2 + 0.6, q['D'] / 2 + 0.6)
            if r_ is not None: (ETAL_M if q['sorte'] == 'etal' else PRT_M)[r_[0]] |= r_[1]
        def dans_(M_, x, y):
            i, j = int(round(x)), int(round(y)); return 0 <= i < W1_ and 0 <= j < H1_ and bool(M_[j, i])
        MAIS_M = (LAB1 >= 1000)                                               # les maisons et les bâtiments : le sol dessous ne compte pas pour « le vide »
        for L_ in LOTS:
            if L_[3] == 'retire': continue
            c_, s_ = math.cos(L_[2]), math.sin(L_[2]); u = (OGX - L_[0]) * c_ + (OGY - L_[1]) * s_; w_ = -(OGX - L_[0]) * s_ + (OGY - L_[1]) * c_
            MAIS_M |= (np.abs(u) < 15.5) & (np.abs(w_) < 12.5)
        for bb_ in BATS: MAIS_M |= (OGX > bb_[1] - 1.5) & (OGX < bb_[3] + 1.5) & (OGY > bb_[2] - 1.5) & (OGY < bb_[4] + 1.5)
        def maison_(x, y):
            i, j = int(round(x)), int(round(y)); return not (0 <= i < W1_ and 0 <= j < H1_) or bool(MAIS_M[j, i])
        BOITES_ = [(min(q_[0] for q_ in p_['P']) - p_['w'] / 2 - 3, max(q_[0] for q_ in p_['P']) + p_['w'] / 2 + 3, min(q_[1] for q_ in p_['P']) - p_['w'] / 2 - 3,
                    max(q_[1] for q_ in p_['P']) + p_['w'] / 2 + 3) for p_ in PATHS]
        def autre_chemin(x, y, ip_, marge):
            for jp_, p_ in enumerate(PATHS):
                if jp_ == ip_: continue
                b_ = BOITES_[jp_]
                if not (b_[0] <= x <= b_[1] and b_[2] <= y <= b_[3]): continue
                if dist1([tuple(q) for q in p_['P']], x, y) - p_['w'] / 2 < marge: return True
            return False
        # Romain, 11 h 36 : « il faut qu'elles soient collées à l'escalier et pas posées au sol… des fois, il y a les piliers qui descendent très bas et ça fait
        # des bugs » → la balustrade est posée SUR le chemin, à son bord (son socle sur les marches, rien ne descend plus bas) ; « il peut pas y avoir de toutes
        # petites barrières… à chaque fois qu'il y a une barrière, il faut que ça soit tout le long de l'escalier jusqu'à la prochaine jonction » → dès qu'un bout
        # du bord donne sur le vide, la balustrade court tout le long de ce côté du chemin, jusqu'à la prochaine jonction (un autre chemin, une place, un pont,
        # un étal, une maison, le bout du chemin) ; rien de moins de 3 m.
        # Et LES PONTS : « sous l'escalier, tu vas créer des jolies arches élégantes pour faire des ponts… tout ce qui passe au-dessus de l'eau, tu fais des jolies
        # colonnades pour tenir le pont… et sur chaque pont, de chaque côté, des barrières en colonnade, toujours les mêmes » → sous chaque passage au-dessus du
        # canal ou d'un ruisseau, une arcade : des arches en plein cintre (moins hautes s'il n'y a pas la place) entre des piles faites de colonnes à base et
        # chapiteau (une pile pleine au bord, sur la berge) ; sous la place ronde du pont, une colonnade en cercle ; sur chaque pont, une balustrade de chaque côté.
        BALU_BORNES = set(); BALU_TRONCONS = []; nj['arches'] = nj['colonnes_ponts'] = 0
        PALAIS_ARRETS = {'k', 'gA', 'y1', 'y2', 's1', 's2', 's4', 's5', 'sE', 'sT'}      # les arrêts du haut, autour du palais d'Elyra
        def tracer(ip_, cote, sa_, sb_, ss_, bx, by, bh, tx, ty, vl_, coudes_, bornes_, nom, quoi):
            """une balustrade sur le bord du chemin, de sa_ à sb_ ; les bornes de ce côté qui tombent dessus deviennent ses piliers (le cristal dessus)"""
            bs_ = []
            for b_ in bornes_:
                x_, y_, _, s0, _, _ = b_; i0_ = min(int(round(s0)), len(ss_) - 1)
                if not (sa_ - 2.0 <= s0 <= sb_ + 2.0): continue
                if ((x_ - bx[i0_]) * (-ty[i0_]) + (y_ - by[i0_]) * tx[i0_]) * cote > 0:
                    BALU_BORNES.add((round(x_, 2), round(y_, 2))); bs_.append(min(max(s0, sa_), sb_))
            cuts = {sa_, sb_} | set(bs_) | {q for q in coudes_ if sa_ + 0.5 < q < sb_ - 0.5}
            cuts |= {12.5 * k for k in range(int(sa_ / 12.5) + 1, int(sb_ / 12.5) + 1) if sa_ + 2.0 < 12.5 * k < sb_ - 2.0}
            cuts = sorted(cuts); fin_ = []
            for a_, b_ in zip(cuts[:-1], cuts[1:]):
                if b_ - a_ < 0.8: continue
                ia_, ib_ = int(round(a_)), int(round(b_))
                if abs(math.atan2(ty[ib_], tx[ib_]) - math.atan2(ty[ia_], tx[ia_])) > 0.12 and b_ - a_ > 3.0:      # dans un tournant : en deux
                    m_ = (a_ + b_) / 2; fin_ += [(a_, m_), (m_, b_)]
                else: fin_.append((a_, b_))
            for k_, (a_, b_) in enumerate(fin_):
                xa, ya = (np.interp(a_, ss_, bx) - np.interp(a_, ss_, ty) * vl_ * cote, np.interp(a_, ss_, by) + np.interp(a_, ss_, tx) * vl_ * cote)
                xb, yb = (np.interp(b_, ss_, bx) - np.interp(b_, ss_, ty) * vl_ * cote, np.interp(b_, ss_, by) + np.interp(b_, ss_, tx) * vl_ * cote)
                za, zb = float(np.interp(a_, ss_, bh)) + 0.12, float(np.interp(b_, ss_, bh)) + 0.12
                balustre_seg(xa, ya, za, xb, yb, zb, min(za, zb) - 0.5, pil=(True, k_ == len(fin_) - 1),          # le socle posé sur les marches
                             crist=(any(abs(a_ - q) < 0.6 for q in bs_), any(abs(b_ - q) < 0.6 for q in bs_)))
            BALU_TRONCONS.append((nom, cote, round(sa_), round(sb_), quoi))
        def arcade(ss_, bx, by, bh, tx, ty, W, sa_, sb_, ep_):
            """sous le chemin, de sa_ à sb_ (au-dessus de l'eau) : des arches entre des piles ; ep_ : l'épaisseur du dallage (le dessous du chemin)"""
            Lb = sb_ - sa_
            if Lb < 2.0: return
            n_ = max(1, int(round(Lb / 10.0))); sk_ = [sa_ + Lb * k / n_ for k in range(n_ + 1)]; pw_ = 2.6
            def F(s):
                x, y = float(np.interp(s, ss_, bx)), float(np.interp(s, ss_, by)); t1, t2 = float(np.interp(s, ss_, tx)), float(np.interp(s, ss_, ty)); tn_ = math.hypot(t1, t2) + 1e-9
                return x, y, t1 / tn_, t2 / tn_, float(np.interp(s, ss_, bh)) - ep_
            def sol(s): x, y, t1, t2, _ = F(s); return min(h1(x - t2 * v, y + t1 * v) for v in (-W / 2, 0.0, W / 2))
            zs_pile = {}
            for k in range(n_):
                A_, B_ = sk_[k] + (pw_ / 2 if k > 0 or n_ == 1 else pw_ / 2), sk_[k + 1] - pw_ / 2; c_ = B_ - A_
                if c_ < 1.5: continue
                xa, ya, t1, t2, zda = F(A_); _, _, _, _, zdb = F(B_); zd_ = min(zda, zdb)
                gmin_ = min(sol(A_ + c_ * q) for q in (0.0, 0.5, 1.0)); gpile_ = max(sol(A_), sol(B_))
                rise = min(c_ / 2 * SX, zd_ - 0.15 - (gpile_ + 0.4))
                if rise < 0.2: continue
                zsp = zd_ - 0.15 - rise; zs_pile[k] = min(zs_pile.get(k, 9e9), zsp); zs_pile[k + 1] = min(zs_pile.get(k + 1, 9e9), zsp)
                ang = math.atan2(t2, t1); nx_, ny_ = -t2, t1; V_ = W / 2 + 0.15; vs = []; fs = []; N_ = 12
                for sg_ in (1, -1):
                    for i in range(N_ + 1):
                        th = math.pi * i / N_; u = c_ / 2 * (1 - math.cos(th)); z = zsp + rise * math.sin(th)
                        x, y = xa + t1 * u + nx_ * V_ * sg_, ya + t2 * u + ny_ * V_ * sg_
                        vs.append((wx(x), wy(y), z)); vs.append((wx(x), wy(y), zd_ + 0.05))
                o_ = 2 * (N_ + 1)
                for i in range(N_):
                    a_, b_ = 2 * i, 2 * (i + 1)
                    fs.append((a_, b_, b_ + 1, a_ + 1)); fs.append((o_ + a_ + 1, o_ + b_ + 1, o_ + b_, o_ + a_)); fs.append((o_ + a_, o_ + b_, b_, a_))
                B_MARB._add(vs, fs); nj['arches'] += 1
            for k, zsp in zs_pile.items():                                # les piles : des colonnes à base et chapiteau ; une pile pleine sur la berge
                x, y, t1, t2, zd_ = F(sk_[k]); g_ = sol(sk_[k]); ang = math.atan2(t2, t1); nx_, ny_ = -t2, t1
                B_MARB.box(x, y, pw_, W + 0.3, zsp - 0.12, zd_ + 0.05, ang)                                   # l'imposte, d'où partent les arches
                if zsp - g_ < 1.2 or k in (0, n_):
                    B_MARB.box(x, y, pw_, W + 0.3, g_ - 0.3, zsp - 0.12, ang); continue
                vv_ = [-(W / 2 - 1.1), W / 2 - 1.1] + ([0.0] if W >= 12 else [])
                for v in vv_:
                    cx_, cy_ = x + nx_ * v, y + ny_ * v
                    B_MARB.box(cx_, cy_, 2.4, 2.4, g_ - 0.3, g_ + 0.25, ang); B_MARB.cyl(cx_, cy_, 0.95, g_ + 0.25, zsp - 0.4, 12)
                    B_MARB.box(cx_, cy_, 2.6, 2.6, zsp - 0.4, zsp - 0.12, ang); nj['colonnes_ponts'] += 1
        for ip_, p_ in enumerate(PATHS):
            if not p_.get('regle') or p_.get('roche') or 'pieces' not in p_: continue
            pts, hh, W = p_['pts'], p_['h'], p_['w']
            S1 = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])))]); L1 = S1[-1]
            if L1 < 6: continue
            Lp = p_['S'][-1]; sauf_ = [(pc[1] * L1 / Lp, pc[2] * L1 / Lp) for pc in p_['pieces'] if pc[0] in ('pont', 'place', 'ext')]
            ponts_ = [(pc[1] * L1 / Lp, pc[2] * L1 / Lp) for pc in p_['pieces'] if pc[0] == 'pont']
            coudes_ = sorted({pc[k] * L1 / Lp for pc in p_['pieces'] for k in (1, 2)})
            ss_ = np.arange(0.0, L1 + 1e-6, 1.0); bx = np.interp(ss_, S1, pts[:, 0]); by = np.interp(ss_, S1, pts[:, 1]); bh = np.interp(ss_, S1, hh)
            tx = np.gradient(bx); ty = np.gradient(by); tn = np.hypot(tx, ty) + 1e-9; tx = tx / tn; ty = ty / tn
            bornes_ = [b_ for b_ in BORNES_PREVUES if b_[2] == ip_]
            # là où le chemin passe sur un ruisseau (un petit pont)
            sur_ = [0 <= int(round(x)) < W1_ and 0 <= int(round(y)) < H1_ and RUIS_D[int(round(y)), int(round(x))] < 4.5 for x, y in zip(bx, by)]
            ruis_ = []
            for i, v in enumerate(sur_):
                if v and (not ruis_ or i - ruis_[-1][1] > 2): ruis_.append([i, i])
                elif v: ruis_[-1][1] = i
            ruis_ = [(max(0.0, a - 1.5), min(L1, b + 1.5)) for a, b in ruis_]
            for cote in (-1, 1):
                vl_ = W / 2 - 0.45                                             # la ligne de la balustrade : SUR le chemin, à son bord
                def pt(i, d): return bx[i] - ty[i] * d * cote, by[i] + tx[i] * d * cote
                raide = np.zeros(len(ss_), bool); barr = np.zeros(len(ss_), bool)
                for i in range(len(ss_)):
                    s = ss_[i]; xl, yl = pt(i, W / 2 + 0.6)
                    if (s < 4.0 or s > L1 - 4.0 or any(a0 - 1.0 <= s <= a1 + 1.0 for a0, a1 in sauf_) or any(a0 - 1.0 <= s <= a1 + 1.0 for a0, a1 in ruis_)
                            or not (0 <= xl < W1_ and 0 <= yl < H1_) or vu_combat(xl, yl, bh[i] + 0.5, 0.15) or dans_(ETAL_M, xl, yl) or dans_(ETAL_M, *pt(i, W / 2 + 1.5))
                            or maison_(*pt(i, W / 2 + 1.5)) or autre_chemin(xl, yl, ip_, 1.0)):
                        barr[i] = True; continue
                    ob_ = W / 2                                                # un parterre entre le chemin et le vide : on regarde le vide derrière lui
                    if dans_(PRT_M, xl, yl) or dans_(PRT_M, *pt(i, W / 2 + 1.5)):
                        ob_ = next((W / 2 + d_ for d_ in np.arange(1.5, 14.0, 0.5) if not dans_(PRT_M, *pt(i, W / 2 + d_))), W / 2 + 14.0) - 0.5
                    h_ = bh[i]
                    if any(maison_(*pt(i, ob_ + d_)) for d_ in (1.5, 3.0, 5.0, 8.0)): continue            # une maison juste à côté : ce n'est pas le vide
                    if not any(h_ - h1(*pt(i, ob_ + d_)) - d_ * SX > 0.3 for d_ in (1.5, 3.0, 5.0)): continue      # plus bas qu'une pente à 45° partant du bord
                    if h_ - min(h1(*pt(i, ob_ + d_)) for d_ in (8.0, 10.0)) < 1.0: continue                         # et plus d'1 m plus bas à 2 m du bord
                    raide[i] = True
                if PALAIS_ARRETS & set(p_['name'].replace('Allee ', '').split('-')) and not p_.get('venelle'):
                    raide = ~barr                                              # Romain, 11 h 54 : « tous les escaliers pour monter jusqu'au palais » : tout du long
                garde = np.zeros(len(ss_), bool)                              # tout le long, jusqu'à la prochaine jonction
                for i in np.nonzero(raide)[0]:
                    if garde[i]: continue
                    a_ = i
                    while a_ - 1 >= 0 and not barr[a_ - 1]: a_ -= 1
                    b_ = i
                    while b_ + 1 < len(ss_) and not barr[b_ + 1]: b_ += 1
                    garde[a_:b_ + 1] = True
                i = 0
                while i < len(garde):
                    if not garde[i]: i += 1; continue
                    j = i
                    while j + 1 < len(garde) and garde[j + 1]: j += 1
                    if j - i >= 15: tracer(ip_, cote, float(ss_[i]), float(ss_[j]), ss_, bx, by, bh, tx, ty, vl_, coudes_, bornes_, p_['name'], 'vide')   # rien de moins de 3 m
                    i = j + 1
                for (a_, b_) in ponts_ + ruis_:                                # sur chaque pont : une balustrade de chaque côté
                    xm_, ym_ = pt(int(round((a_ + b_) / 2)), W / 2)
                    if vu_combat(xm_, ym_, float(np.interp((a_ + b_) / 2, ss_, bh)) + 0.5, 0.15): continue
                    a2_, b2_ = max(0.0, a_ - 1.0), min(L1, b_ + 1.0)
                    if b2_ - a2_ >= 2.0: tracer(ip_, cote, a2_, b2_, ss_, bx, by, bh, tx, ty, vl_, coudes_, bornes_, p_['name'], 'pont')
            for (a_, b_) in ponts_: arcade(ss_, bx, by, bh, tx, ty, W, a_, b_, 0.8)                  # sous le pont du canal
            for (a_, b_) in ruis_: arcade(ss_, bx, by, bh, tx, ty, W, a_ + 1.0, b_ - 1.0, 0.55)        # sous le petit pont du ruisseau
        # LE GRAND ESCALIER ET L'ESCALIER DE L'EST (jusqu'au palais d'Elyra) — Romain, 11 h 54 : « des rambardes sur toute la montée pour aller au palais…
        # sur tout l'escalier qui monte » : une balustrade sur les deux grands côtés de chaque volée (posée sur les marches), et sur le bord du vide des deux
        # grands paliers tournants (le canal, le cratère) ; rien de ce qui se voit sur l'image des combats.
        # Puis Romain, 12 h 45 : « pour l'escalier qui monte vers le palais, depuis le marché, et même l'autre côté aussi, les rambardes, tu les mets même sur le
        # sol plat, pour éviter que les personnes qui montent tombent » → les paliers aussi : leurs côtés dans le prolongement des volées, et tout le tour des
        # paliers tournants (sauf le côté où arrivent les volées). Pas le pied ni le haut qui donnent sur le marché, le parvis, la terrasse ou le quartier.
        # Les côtés de chaque palier, en unités du plan : 'y0' / 'y1' = le bord où y est le plus petit / le plus grand ; 'x0' / 'x1' = pareil pour x.
        GE_PALIERS_BALU = {'Palier 1': ('y0', 'y1'), 'Palier du canal': ('y0', 'y1', 'x0'), 'Palier 3': ('y0',), 'Palier 4': ('y0', 'y1'),
                           'Palier du cratere': ('y0', 'y1', 'x1'), 'Palier 6': ('y0', 'y1'), 'Haut du grand escalier': ('y0',),
                           'Haut de l escalier de l est': ('x1',), 'Palier est 1': ('x0', 'x1'), 'Palier est 2': ('x0', 'x1'),
                           'Tournant de l escalier de l est': ('y1', 'x0', 'x1'), 'Palier est 4': ('x0', 'x1')}
        GE_SAUTES, GE_POSES = [], []
        GE_HAUT_COMBAT = True                  # Romain, 13 h 06 : « ouais, on la met quand même, c'est pas grave » (654 pixels tout en bas de l'image des combats)
        if GRAND_ESCALIER:
            def ge_balu(xa, ya, za, xb, yb, zb):
                n_ = max(1, int(math.hypot(xb - xa, yb - ya) / 12.5 + 0.999))
                for k_ in range(n_):
                    t0, t1 = k_ / n_, (k_ + 1) / n_
                    pa = (xa + (xb - xa) * t0, ya + (yb - ya) * t0, za + (zb - za) * t0); pb = (xa + (xb - xa) * t1, ya + (yb - ya) * t1, za + (zb - za) * t1)
                    # Romain, 12 h 46 : « tu fais arriver la rambarde jusqu'en haut ; là, tu t'es arrêté à moitié » → on n'enlève plus que ce qui est vraiment dans
                    # le cadre de l'image des combats (avant : avec une marge de 15 % autour, par prudence) ; on teste les deux bouts et le milieu, du pied au haut
                    pm = tuple((a_ + b_) / 2 for a_, b_ in zip(pa, pb))
                    # L'escalier de l'est : vérifié au rendu (11 décembre, 12 h 55) : toutes ses balustrades ne changent rien à l'image des combats (le test est
                    # prudent). Le haut du grand escalier, côté du vide (la dernière volée et le palier du haut) : il se voit tout en bas de l'image des combats
                    # (654 pixels, sur les 15 dernières lignes) → GE_HAUT_COMBAT, en attente de Romain. Côté du parvis (le mur) : rien.
                    if pa[0] > 450 or (GE_HAUT_COMBAT and pa[1] < 500): pass
                    elif any(vu_combat(*q_[:2], q_[2] + z_, 0.01) for q_ in (pa, pm, pb) for z_ in (-0.5, 0.0, 0.7, 1.4)):
                        GE_SAUTES.append((pa, pb, True)); continue
                    balustre_seg(*pa, *pb, min(pa[2], pb[2]) - 0.5, pil=(True, True)); GE_POSES.append((pa, pb))
                BALU_TRONCONS.append(('Grand escalier', 0, 0, 0, 'escalier du palais'))
            for e in GE:
                if e[0] == 'volee':
                    x0, y0, x1, y1, zb_, zh_, sens = e[1:8]; zlo, zhi = zb_ + 0.12, zh_ + 0.12
                    if sens in ('o', 'e'):                                   # elle monte vers l'ouest ou l'est : ses grands côtés sont nord et sud
                        za, zbb = (zhi, zlo) if sens == 'o' else (zlo, zhi)
                        for yy in (y0 + 0.45, y1 - 0.45): ge_balu(x0, yy, za, x1, yy, zbb)
                    else:
                        za, zbb = (zhi, zlo) if sens == 'n' else (zlo, zhi)
                        for xx in (x0 + 0.45, x1 - 0.45): ge_balu(xx, y0, za, xx, y1, zbb)
                elif e[0] == 'palier' and e[6] in GE_PALIERS_BALU:
                    x0, y0, x1, y1, z_ = e[1:6]; zz_ = z_ + 0.12
                    for c_ in GE_PALIERS_BALU[e[6]]:
                        if c_ == 'y0': ge_balu(x0, y0 + 0.45, zz_, x1, y0 + 0.45, zz_)
                        elif c_ == 'y1': ge_balu(x0, y1 - 0.45, zz_, x1, y1 - 0.45, zz_)
                        elif c_ == 'x0': ge_balu(x0 + 0.45, y0, zz_, x0 + 0.45, y1, zz_)
                        else: ge_balu(x1 - 0.45, y0, zz_, x1 - 0.45, y1, zz_)
        print('balustrades des escaliers du palais :', len(GE_POSES), 'bouts poses ;', len(GE_SAUTES), 'enleves (visibles sur l image des combats) :',
              [(round(a_[0]), round(a_[1]), round(b_[0]), round(b_[1]), 'dans le cadre') for a_, b_, v_ in GE_SAUTES])
        # sous la place ronde du pont (le kiosque) : une colonnade en cercle et une poutre de marbre
        n_kc_ = 0
        for k in range(16):
            a = 2 * math.pi * k / 16; x, y = PONT_ROND[0] + math.cos(a) * 17.5, PONT_ROND[1] + math.sin(a) * 17.5; g_ = h1(x, y)
            if KQ_Z - 0.6 - g_ < 1.2: continue
            B_MARB.box(x, y, 2.6, 2.6, g_ - 0.3, g_ + 0.25, a); B_MARB.cyl(x, y, 1.0, g_ + 0.25, KQ_Z - 0.95, 12); B_MARB.box(x, y, 2.8, 2.8, KQ_Z - 0.95, KQ_Z - 0.62, a); n_kc_ += 1
        if n_kc_: ring('Place du pont : poutre sous la place', PONT_ROND[0], PONT_ROND[1], 16.0, 19.0, KQ_Z - 0.75, KQ_Z - 0.55, M['temple'], n=48)
        nj['colonnes_ponts'] += n_kc_
        print('balustrades :', sum(1 for t_ in BALU_TRONCONS if t_[4] == 'vide'), 'le long du vide,', sum(1 for t_ in BALU_TRONCONS if t_[4] == 'pont'), 'sur les ponts ;',
              round(nj['balustrades_m']), 'm,', len(BALU_BORNES), 'bornes devenues piliers ;', nj['arches'], 'arches,', nj['colonnes_ponts'], 'colonnes sous les ponts')
    if GRANDS_PARTERRES:                                                 # les bornes sont placées plus haut (« LES GRANDS PARTERRES ») : entre deux parterres
        for (x, y, ip_, s0, h0_, ang_) in BORNES_PREVUES:
            if (round(x, 2), round(y, 2)) in BALU_BORNES: continue          # devenue un pilier de balustrade (son cristal est dessus)
            zs_ = h1(x, y)
            if not (-1.0 < zs_ - h0_ < 0.3): continue
            borne(x, y, zs_, h0_, ang_); BORNES.append((x, y, ip_, s0)); prendre(x, y, 1.8)
            i0b, i1b, j0b, j1b = int(x - 2), int(x + 2) + 1, int(y - 2), int(y + 2) + 1
            PMASK[j0b:j1b, i0b:i1b] |= np.hypot(OGX[j0b:j1b, i0b:i1b] - x, OGY[j0b:j1b, i0b:i1b] - y) <= 1.8
    else:
        for ip_, p_ in enumerate(PATHS):
            if not p_.get('regle') or p_.get('roche') or 'pieces' not in p_: continue
            pts, hh, W = p_['pts'], p_['h'], p_['w']
            S1 = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])))]); L1 = S1[-1]
            Lp = p_['S'][-1]; sauf = [(pc[1], pc[2]) for pc in p_['pieces'] if pc[0] in ('pont', 'place')]
            for s0 in np.arange(12.5, L1 - 6.0, 25.0):
                if any(a0 - 2.0 <= s0 * Lp / L1 <= a1 + 2.0 for a0, a1 in sauf): continue
                x0_, y0_, h0_ = np.interp(s0, S1, pts[:, 0]), np.interp(s0, S1, pts[:, 1]), np.interp(s0, S1, hh)
                i_ = min(int(np.searchsorted(S1, s0)), len(pts) - 1); i0_ = max(i_ - 1, 0)
                tx_, ty_ = pts[i_, 0] - pts[i0_, 0], pts[i_, 1] - pts[i0_, 1]; tn_ = math.hypot(tx_, ty_) + 1e-9; tx_, ty_ = tx_ / tn_, ty_ / tn_
                for cote in (-1, 1):
                    x, y = x0_ - ty_ * (W / 2 + 2.4) * cote, y0_ + tx_ * (W / 2 + 2.4) * cote          # dans l'alignement des jardinières
                    if pris(x, y, 1.0): continue
                    zs_ = h1(x, y)
                    if not (-1.0 < zs_ - h0_ < 0.3): continue
                    if any(math.hypot(x - bx_, y - by_) < 12.0 and not (bp_ == ip_ and bs_ == s0) for (bx_, by_, bp_, bs_) in BORNES): continue
                    borne(x, y, zs_, h0_, math.atan2(ty_, tx_)); BORNES.append((x, y, ip_, s0)); prendre(x, y, 1.8)
                    i0b, i1b, j0b, j1b = int(x - 2), int(x + 2) + 1, int(y - 2), int(y + 2) + 1
                    PMASK[j0b:j1b, i0b:i1b] |= np.hypot(OGX[j0b:j1b, i0b:i1b] - x, OGY[j0b:j1b, i0b:i1b] - y) <= 1.8
    nj['bornes'] = len(BORNES)
    # 8. LES TERRASSES (le sol est taillé plus haut, « LES TERRASSES ») : un muret de pierre claire entre deux terrasses de niveaux différents, tous pareils
    #    (0,44 m d'épaisseur, une couvertine à 20 cm au-dessus de la terrasse du haut) ; les cases étant alignées sur le chemin, les murets sont parallèles au
    #    chemin ou perpendiculaires à lui
    nj['murets'] = nj['fleurs_terrasses'] = 0
    if TERRASSES_PARTOUT:
        from skimage import measure as skm_
        def ter_id(x, y):
            i, j = int(round(x)), int(round(y))
            if 0 <= i < TFW and 0 <= j < TFH and TOK[j, i] and TWF[j, i] > 0.9: return int(TLAB[j, i]), int(round(TFL[j, i] / TER_PAS))
            return 0, -9999
        def tbil(A, x, y):
            fi = min(max(x, 0.0), TFW - 1.001); fj = min(max(y, 0.0), TFH - 1.001); i, j = int(fi), int(fj); u, v = fi - i, fj - j
            return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
        def rond(x, y, z, coul):
            B_TFL[coul % len(B_TFL)].cyl(x, y, 0.8, z - 0.06, z + 0.16, 8, r_top=0.45); prendre(x, y, 0.8); nj['fleurs_terrasses'] += 1
        FLz = np.where(TOK, TFL, ZF); FLs = ndi_.gaussian_filter(FLz, 1.0); GXH_ = np.gradient(FLs, axis=1); GYH_ = np.gradient(FLs, axis=0)
        for k_lv in range(int(np.nanmin(TFL) / TER_PAS) - 1, int(np.nanmax(TFL) / TER_PAS) + 1):
            for C_ in skm_.find_contours(FLz, (k_lv + 0.5) * TER_PAS):
                if len(C_) < 3: continue
                R_ = resample([(float(q[1]), float(q[0])) for q in C_], 1.5)
                if len(R_) >= 5:                                         # lissé : un muret droit, pas en marches d'escalier
                    Rs_ = R_.copy(); Rs_[2:-2] = sum(R_[k:len(R_) - 4 + k] for k in range(5)) / 5.0; R_ = Rs_
                N_ = []
                for (x, y) in R_:
                    gx_, gy_ = tbil(GXH_, x, y), tbil(GYH_, x, y); gn_ = math.hypot(gx_, gy_) + 1e-9; N_.append((gx_ / gn_, gy_ / gn_))     # vers le haut
                ok_ = []; Hs_ = []
                for (x, y), (nx_, ny_) in zip(R_, N_):
                    (ih_, lh_), (ib_, lb_) = ter_id(x + nx_ * 2.5, y + ny_ * 2.5), ter_id(x - nx_ * 2.5, y - ny_ * 2.5)
                    ok_.append(ih_ > 0 and ib_ > 0 and lb_ == k_lv and lh_ > k_lv and not pris(x, y, 1.2)); Hs_.append((lb_ * TER_PAS, lh_ * TER_PAS))
                i = 0
                while i < len(ok_):
                    if not ok_[i]: i += 1; continue
                    j = i
                    while j + 1 < len(ok_) and ok_[j + 1]: j += 1
                    if j - i + 1 >= 5:                                       # un muret fait au moins 1,5 m
                        for k in range(i, j + 1):
                            a0_, a1_ = R_[max(k - 1, i)], R_[min(k + 1, j)]; ang = math.atan2(a1_[1] - a0_[1], a1_[0] - a0_[0]); x, y = R_[k]; zb_, zh_ = Hs_[k]
                            B_MURET.box(x, y, 1.9, 2.2, zb_ - 0.15, zh_ + 0.12, ang); B_MURET.box(x, y, 1.9, 2.6, zh_ + 0.12, zh_ + 0.2, ang); nj['murets'] += 1
                        for k in range(i, j + 1): prendre(R_[k][0], R_[k][1], 1.5)
                    i = j + 1
    # 1 ter. LES ÉTALS AU BORD DES ROUTES — Romain, 11 décembre, à la voix : « sur l'image de référence, des petits étals avec plein de fruits et tout ça, il y
    #    en a un peu partout » ; « au bord des routes, quoi ». Placés plus haut (« LES GRANDS PARTERRES ») : de temps en temps, entre deux bornes, à la place
    #    d'un parterre, sur le sol mis au niveau du chemin.
    def petit_etal(cx, cy, ang, cote, z0, z1):
        """un petit étal de 1,6 m sur 1,2 m : une toile sur quatre poteaux, un comptoir de fruits du côté du chemin"""
        c_, s_ = math.cos(ang), math.sin(ang); nx_, ny_ = -s_, c_; kx, ky = cx - cote * 1.6 * nx_, cy - cote * 1.6 * ny_
        B_ECOM.box(kx, ky, 7.0, 2.2, z0, z1 + 0.95, ang)
        for u in (-3.5, 3.5):
            for v in (-2.6, 2.6): B_ECOM.cyl(cx + u * c_ + v * nx_, cy + u * s_ + v * ny_, 0.28, z0, z1 + 2.2, 5)
        B_ETOI[len(ETALS) % 3].box(cx, cy, 8.0, 6.0, z1 + 2.2, z1 + 2.3, ang); ETALS.append((cx, cy, ang))
        FR_ = [B_TFL[0], B_TFL[4], B_TFL[1], B_PARB, B_TFL[6]]
        for iu_, u in enumerate(np.arange(-2.8, 2.9, 1.4)):
            for v in (-0.5, 0.5): FR_[(iu_ + len(ETALS)) % len(FR_)].cyl(kx + u * c_ + v * nx_, ky + u * s_ + v * ny_, 0.5, z1 + 0.95, z1 + 1.16, 8, r_top=0.22)
    for (x, y, ang, cote, g_) in ETALS_PREVUS: petit_etal(x, y, ang, cote, g_ - 0.15, g_ + 0.02); prendre_rect(x, y, ang, 4.8, 3.6)
    nj['etals_des_routes'] = len(ETALS_PREVUS)
    # 2. LES GRANDS PARTERRES — Romain, 11 décembre, 9 h 54 – 9 h 57 (voir « LES GRANDS PARTERRES », plus haut : où ils vont, et le sol taillé dessous).
    #    Comme sur l'image de référence : un grand parterre d'un seul tenant, bordé de marbre blanc, plein de rangs de légumes et de fleurs (une couleur par
    #    rang). Le long des chemins, le bord est un petit trottoir (16 cm de large, 10 cm au-dessus du chemin) ; contre les façades, un petit muret (40 cm) ;
    #    un petit pilier à chaque coin (sauf là où il y a une borne). Le parterre suit le sol taillé : à plat, ou en pente douce le long d'une rampe.
    LEGUMES = [B_TFL[0], B_PARB, B_TFL[4], B_TFL[1], B_PARB, B_TFL[6], B_TFL[3], B_TFL[5]]
    nj['parterres_chemins'] = nj['parterres_facades'] = 0
    def grand_parterre(q):
        x, y, ang, L, D, us, gs = q['x'], q['y'], q['ang'], q['L'], q['D'], q['us'], q['gs']
        c_, s_ = math.cos(ang), math.sin(ang)
        def P(u, v): return x + u * c_ - v * s_, y + u * s_ + v * c_
        def zg(u): return float(np.interp(u, us, gs))
        def morceaux(u0, u1):                                                          # de u0 à u1, coupé là où la pente change (bas et haut d'une volée)
            b_ = [u0] + [q_ for q_ in us if u0 + 0.05 < q_ < u1 - 0.05] + [u1]; return list(zip(b_[:-1], b_[1:]))
        def bande(B, v, larg, u0, u1, dz0, dz1):                                         # une bande qui suit le sol du parterre, de u0 à u1, entre +dz0 et +dz1
            for (a_, b_) in morceaux(u0, u1):
                B.pente(*P((a_ + b_) / 2, v), b_ - a_ + 0.01, larg, zg(a_) + dz0, zg(a_) + dz1, zg(b_) + dz0, zg(b_) + dz1, ang)
        chemin_ = q['sorte'] == 'chemin'
        haut_, terre_, kw_ = (0.22, 0.14, 0.8) if chemin_ else (0.40, 0.31, 0.9)        # le bord : un petit trottoir le long d'un chemin, un petit muret contre une façade
        for v in (-(D / 2 - kw_ / 2), D / 2 - kw_ / 2): bande(B_MARB, v, kw_, -L / 2, L / 2, -0.15, haut_)          # les deux grands côtés
        dos_ = (q['cote'] if chemin_ else 1.0) * (D / 2 - kw_ / 2)                         # le côté du fond (loin du chemin, de la façade) : là où le sol est
        for (a0_, b0_) in morceaux(-L / 2, L / 2):                                           # plus bas, le bord descend jusqu'au sol, en petit muret
            uu_ = np.linspace(a0_, b0_, max(2, int(b0_ - a0_) + 1))                          # (pas là où le fond touche une maison : seulement le long du reste)
            lib_ = [not any(maison_(*P(u, dos_ + math.copysign(e_, dos_))) for e_ in (1.2, 2.4)) for u in uu_]
            k_ = 0
            while k_ < len(uu_):
                if not lib_[k_]: k_ += 1; continue
                m_ = k_
                while m_ + 1 < len(uu_) and lib_[m_ + 1]: m_ += 1
                a_, b_ = float(uu_[k_]) if k_ else a0_, float(uu_[m_]) if m_ < len(uu_) - 1 else b0_
                k_ = m_ + 1
                if b_ - a_ < 1.5: continue
                zb_ = min(h1(*P(u, dos_ + math.copysign(e_, dos_))) for u in np.linspace(a_, b_, max(2, int(b_ - a_) + 1)) for e_ in (1.2, 2.4)) - 0.1
                if zb_ < min(zg(a_), zg(b_)) - 0.2:
                    B_MARB.pente(*P((a_ + b_) / 2, dos_), b_ - a_ + 0.01, kw_, zb_, zg(a_) - 0.1, zb_, zg(b_) - 0.1, ang); nj['murets_parterres'] = nj.get('murets_parterres', 0) + 1
        for u in (-(L / 2 - kw_ / 2), L / 2 - kw_ / 2):                                   # les deux bouts
            B_MARB.box(*P(u, 0), kw_, D - 2 * kw_ + 0.02, zg(u) - 0.15, zg(u) + haut_, ang)
        Li_, Di_ = L - 2 * kw_, D - 2 * kw_
        bande(B_TERRE, 0.0, Di_ + 0.02, -Li_ / 2, Li_ / 2, -0.15, terre_)                # la terre
        nr_ = max(2, int(Di_ / 1.8))
        for r_ in range(nr_):                                                           # des rangs de légumes et de fleurs, une couleur par rang
            v = -Di_ / 2 + Di_ * (r_ + 0.5) / nr_; Bl = LEGUMES[(3 * q.get('coul', 0) + r_) % len(LEGUMES)]
            bande(B_PARB, v, 0.9, -Li_ / 2 + 0.3, Li_ / 2 - 0.3, terre_ - 0.02, terre_ + 0.08)
            for u in np.arange(-Li_ / 2 + 0.9, Li_ / 2 - 0.5, 1.6):
                z_ = zg(u) + terre_; Bl.cyl(*P(u, v), 0.62, z_, z_ + 0.2, 6, r_top=0.42)
        # les petits piliers des coins : le long d'un chemin, aux deux coins du fond, et devant là où il n'y a pas de borne ; contre une façade, aux deux coins
        # du devant (pas contre le mur)
        if chemin_: av_ = -q['cote'] * (D / 2 - 0.55); ar_ = q['cote'] * (D / 2 - 0.55); coins_ = [(-1, ar_), (1, ar_)] + [(sg_, av_) for sg_, b_ in ((-1, q['borne'][0]), (1, q['borne'][1])) if not b_]
        else: coins_ = [(-1, D / 2 - 0.55), (1, D / 2 - 0.55)] + ([(-1, -(D / 2 - 0.55)), (1, -(D / 2 - 0.55))] if q['sorte'] == 'belv' else [])
        for (sg_, v) in coins_:
            u = sg_ * (L / 2 - 0.55); z_ = zg(u) + haut_
            B_MARB.box(*P(u, v), 1.1, 1.1, z_ - 0.1, z_ + 0.22, ang); B_MARB.box(*P(u, v), 1.35, 1.35, z_ + 0.22, z_ + 0.28, ang)
        prendre_rect(x, y, ang, L / 2 + 0.3, D / 2 + 0.3)
        nj['parterres_chemins' if chemin_ else 'parterres_facades'] += 1
    for q in PARTERRES:
        if q['sorte'] in ('chemin', 'facade'): grand_parterre(q)
    # LES JARDINS DU BELVÉDÈRE — Romain, 11 décembre, 11 h 54 : « pareil sur le belvédère : là, tu me fais plein de jardins avec des jardinières, tu fais un truc
    # joli, un peu symétrique ». Symétrique autour de l'axe du belvédère (x = 335 : la fontaine, l'arrêt, l'escalier qui descend) : de chaque côté, des
    # parterres bordés d'un petit muret à piliers (une couleur par rang, la même des deux côtés) ; le passage en biais qui arrive du
    # coin nord-est (le chemin de la cascade) est laissé libre, et le même passage est laissé libre en miroir à l'ouest (une grille de 4 x 4 parterres
    # de chaque côté, moins ceux du passage, comme une allée en diagonale) ; devant, contre la balustrade, une
    # rangée de petits arbres et de jardinières ; au fond, entre les colonnes, des buissons.
    if BELV_JARDINS:
        z0b_ = zb + 0.3; nj['belvedere'] = 0
        pbel_ = next((p_ for p_ in PATHS if p_['name'] == 'Allee pR-b1'), None)
        def couloir_(x, y, m):                                                # sur le chemin de la cascade, ou sur son miroir
            if pbel_ is None: return False
            P_ = [tuple(q) for q in pbel_['P']]
            return min(dist1(P_, x, y), dist1(P_, 670.0 - x, y)) < pbel_['w'] / 2 + m
        def libre_belv(x0, y0, x1, y1, m):
            return not any(couloir_(x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, m) for a in (0, 0.25, 0.5, 0.75, 1) for b in (0, 0.5, 1))
        for ci_, (bx0, bx1) in enumerate(((317.0, 326.0), (306.4, 315.4), (295.8, 304.8), (285.2, 294.2))):      # de l'axe vers le bord
            for ri_, (by0, by1) in enumerate(((37.5, 44.0), (45.6, 52.1), (53.7, 60.2), (61.8, 68.3))):
                if not (libre_belv(bx0, by0, bx1, by1, 1.0) and libre_belv(670.0 - bx1, by0, 670.0 - bx0, by1, 1.0)): continue      # symétrique : les deux, ou aucun
                for (x0, x1) in ((bx0, bx1), (670.0 - bx1, 670.0 - bx0)):
                    grand_parterre(dict(sorte='belv', x=(x0 + x1) / 2, y=(by0 + by1) / 2, ang=0.0, L=x1 - x0, D=by1 - by0, us=[-(x1 - x0) / 2, (x1 - x0) / 2],
                                        gs=[z0b_, z0b_], coul=40 + ri_ * 3 + ci_)); nj['belvedere'] += 1
        for xt_ in (288.0, 303.0, 318.0):                                     # devant : petits arbres et jardinières contre la balustrade
            for x_ in (xt_, 670.0 - xt_):
                if couloir_(x_, 73.5, 2.5): continue
                B_JTRO.cyl(x_, 73.5, 0.5, z0b_, z0b_ + 1.4, 6); boule(B_PARB, x_, 73.5, z0b_ + 1.95, 0.9, 0.9)
        for (xa_, xb_) in ((280.0, 286.0), (290.0, 301.0), (305.0, 316.0), (320.0, 325.5)):
            for (x0, x1) in ((xa_, xb_), (670.0 - xb_, 670.0 - xa_)):
                if not libre_belv(x0, 75.5, x1, 77.8, 0.8): continue
                B_MARB.rect(x0, 75.5, x1, 77.8, z0b_, z0b_ + 0.5); B_TERRE.rect(x0 + 0.4, 75.9, x1 - 0.4, 77.4, z0b_, z0b_ + 0.42)
                for u_ in np.arange(x0 + 1.0, x1 - 0.6, 1.4): B_TFL[(int(abs(u_ - 335.0) / 1.4) % 2) * 4].cyl(u_, 76.65, 0.55, z0b_ + 0.42, z0b_ + 0.66, 6, r_top=0.35)
        # Romain, 12 h 49 : « pour le belvédère, tu remplaces les murets qui entourent le belvédère par une rambarde avec des colonnes, et tu fais bien en sorte
        # que les rambardes arrivent bien jusqu'à l'escalier, que ça soit symétrique à l'escalier » → la même balustrade que partout (socle, balustres, main
        # courante, un pilier tous les 2,5 m) sur les trois bords (pas au fond : la colonnade et la roche) ; devant, elle s'arrête de chaque côté pile sur la
        # balustrade de l'escalier qui descend (là où sa ligne passe le bord) ; sur le côté est, elle s'ouvre là où arrive le passage dans la roche.
        if BELV_BALU:
            zbz_ = z0b_ + 0.12; nbb_ = 0
            def belv_balu(xa, ya, xb, yb):
                global nbb_
                n_ = max(1, int(math.hypot(xb - xa, yb - ya) / 12.5 + 0.999))
                for k_ in range(n_):
                    t0, t1 = k_ / n_, (k_ + 1) / n_
                    balustre_seg(xa + (xb - xa) * t0, ya + (yb - ya) * t0, zbz_, xa + (xb - xa) * t1, ya + (yb - ya) * t1, zbz_, z0b_ - 0.4, pil=(True, True)); nbb_ += 1
            yf_ = 80.0 - 0.45; xl_, xr_ = 326.0, 344.0
            pst_ = next((p_ for p_ in PATHS if p_['name'] in ('Allee b1-b2', 'Allee b2-b1')), None)
            if pst_ is not None:                                              # où les deux balustrades de l'escalier passent le bord de devant
                P_ = [tuple(q) for q in pst_['P']]
                for (ax_, ay_), (bx_, by_) in zip(P_[:-1], P_[1:]):
                    if (ay_ - yf_) * (by_ - yf_) <= 0 and ay_ != by_:
                        t_ = (yf_ - ay_) / (by_ - ay_); xc_ = ax_ + (bx_ - ax_) * t_; L_ = math.hypot(bx_ - ax_, by_ - ay_)
                        dx_ = (pst_['w'] / 2 - 0.45) * L_ / abs(by_ - ay_); xl_, xr_ = xc_ - dx_, xc_ + dx_; break
            belv_balu(277.45, yf_, xl_, yf_); belv_balu(xr_, yf_, 392.55, yf_)
            for xs_ in (277.45, 392.55):                                      # les côtés, du fond au devant ; ouverts là où arrive un chemin
                ys_ = np.arange(29.0, yf_ + 0.01, 0.5)
                ok_ = [not any(dist1([tuple(q) for q in p_['P']], xs_, y_) < p_['w'] / 2 + 1.0 for p_ in PATHS if p_ is not pst_ and (p_['name'].endswith('-b1') or p_['name'].startswith('Allee b1-'))) for y_ in ys_]
                i_ = 0
                while i_ < len(ys_):
                    if not ok_[i_]: i_ += 1; continue
                    j_ = i_
                    while j_ + 1 < len(ys_) and ok_[j_ + 1]: j_ += 1
                    if ys_[j_] - ys_[i_] >= 3.0: belv_balu(xs_, float(ys_[i_]), xs_, float(ys_[j_]))
                    i_ = j_ + 1
            print('le belvedere : balustrade de', round(277.45, 1), 'a', round(xl_, 2), 'et de', round(xr_, 2), 'a', 392.55, '(l escalier entre les deux) ;', nbb_, 'bouts')
        for xc_ in np.arange(286.5, 335.0, 9.0):                              # au fond, entre les colonnes : des buissons
            for x_ in (xc_, 670.0 - xc_):
                if not couloir_(x_, 35.6, 1.5): boule(B_BUIS, x_, 35.6, z0b_ + 0.35, 0.45, 0.85)

    # ---------- LE GRAND BASSIN DU PARC : LES DÉCORS (Romain, 13 h 11 : « des décos dignes des plus grands jardins… tout ce qu'on peut trouver dans des jardins
    # luxueux ») : une margelle de marbre tout autour (ouverte là où arrivent les petites cascades et là où part le ruisseau) ; au milieu, une fontaine à deux
    # vasques et un grand jet, et quatre petits jets autour ; des nénuphars ; sur la rive, des statues et des vases Médicis fleuris sur leurs piédestaux, en
    # alternance ; entre eux, des ifs taillés en cône et des buis en boule sur tige ; des bancs de marbre face à l'eau. Rien sur un chemin, une allée, un ruisseau.
    if BASSIN_LUXE:
        M['nenuphar'] = mat('nenuphars', (0.28, 0.46, 0.20)); B_NEN = Batch('Bassin du parc : nenuphars', M['nenuphar'], C_JAR)
        zbp_ = pond_level - 0.25; zmg_ = pond_level + 0.3; nd_ = dict(statues=0, vases=0, ifs=0, bancs=0, nenuphars=0)
        TA_ = (BP_C[0] - BP_A - 6.6, BP_C[1])                                # le temple de l'amour, au bord ouest (au-dessus du jardin des thermes)
        S_PARC = next((S_ for S_ in D['streams'] if math.hypot(S_[0][0] - 100, S_[0][1] - 284) < 3), None)
        def ell_(t, da=0.0): return BP_C[0] + (BP_A + da) * math.cos(t), BP_C[1] + (BP_B + da) * math.sin(t)
        def ouvert_(x, y, m):                                             # là où l'eau entre ou sort : la margelle s'ouvre
            if dist1([tuple(q) for q in FONT_CASC], x, y) < m: return True
            return S_PARC is not None and dist1([tuple(q) for q in S_PARC], x, y) < m
        def libre_deco(x, y, r):                                          # rien sur un chemin, une allée, un ruisseau, une cascade ; sur du sol presque plat
            global POURQUOI_
            for p_ in PATHS:
                b_ = (min(q_[0] for q_ in p_['P']) - 40, max(q_[0] for q_ in p_['P']) + 40, min(q_[1] for q_ in p_['P']) - 40, max(q_[1] for q_ in p_['P']) + 40)
                if b_[0] <= x <= b_[1] and b_[2] <= y <= b_[3] and dist1([tuple(q) for q in p_['P']], x, y) - p_['w'] / 2 < r + 1.0: POURQUOI_ = 'chemin ' + p_['name']; return False
            for a_ in JARDIN_ALLEES:
                if dist1([tuple(q) for q in a_['P'][::2]], x, y) < r + 3.4: POURQUOI_ = 'allee ' + str(a_.get('name', a_.get('nom', '?'))); return False
            for S_ in D['streams']:
                if dist1([tuple(q) for q in S_], x, y) < r + 3.5: POURQUOI_ = 'ruisseau'; return False
            if dist1([tuple(q) for q in FONT_CASC], x, y) < r + 4.0: POURQUOI_ = 'cascade'; return False
            if math.hypot(x - TA_[0], y - TA_[1]) < r + 9.5: POURQUOI_ = 'temple de l amour'; return False
            hs_ = [h1(x + u, y + v) for u in (-r, 0, r) for v in (-r, 0, r)]
            POURQUOI_ = 'pente ' + str(round(max(hs_) - min(hs_), 2))
            return max(hs_) - min(hs_) < 0.7
        # la margelle
        NMG_ = 120; vs_, fs_ = [], []
        for k_ in range(NMG_):
            t0_, t1_ = 2 * math.pi * k_ / NMG_, 2 * math.pi * (k_ + 1) / NMG_
            xm_, ym_ = ell_((t0_ + t1_) / 2, 1.1)
            if ouvert_(xm_, ym_, 4.0): continue
            bas_ = min(min(h1(*ell_(t_, d_)) for t_ in (t0_, t1_) for d_ in (0.0, 2.2)) - 0.4, zbp_ - 0.4)
            b_ = len(vs_)
            for z_ in (bas_, zmg_):
                for (t_, d_) in ((t0_, 0.0), (t1_, 0.0), (t1_, 2.2), (t0_, 2.2)):
                    x_, y_ = ell_(t_, d_); vs_.append((wx(x_), wy(y_), z_))
            fs_ += [(b_ + 4, b_ + 5, b_ + 6, b_ + 7), (b_, b_ + 1, b_ + 5, b_ + 4), (b_ + 2, b_ + 3, b_ + 7, b_ + 6), (b_ + 1, b_ + 2, b_ + 6, b_ + 5), (b_ + 3, b_, b_ + 4, b_ + 7)]
        add_mesh('Bassin du parc : margelle de marbre', vs_, fs_, M['temple'], C_DEC)
        # la fontaine du milieu : deux vasques, un grand jet ; quatre petits jets autour
        cx_, cy_ = BP_C
        B_MARB.cyl(cx_, cy_, 4.2, zbp_ - 0.4, zbp_ + 0.3, 20); B_MARB.cyl(cx_, cy_, 4.6, zbp_ + 0.3, zbp_ + 0.42, 20)
        B_MARB.cyl(cx_, cy_, 1.0, zbp_ + 0.42, zbp_ + 1.35, 10, r_top=0.8)
        B_MARB.cyl(cx_, cy_, 1.2, zbp_ + 1.35, zbp_ + 1.62, 16, r_top=3.4); B_EAU.cyl(cx_, cy_, 3.1, zbp_ + 1.56, zbp_ + 1.63, 16)
        B_MARB.cyl(cx_, cy_, 0.55, zbp_ + 1.62, zbp_ + 2.4, 8, r_top=0.45)
        B_MARB.cyl(cx_, cy_, 0.7, zbp_ + 2.4, zbp_ + 2.6, 12, r_top=2.0); B_EAU.cyl(cx_, cy_, 1.8, zbp_ + 2.55, zbp_ + 2.61, 12)
        B_GOLD.cyl(cx_, cy_, 0.45, zbp_ + 2.6, zbp_ + 2.95, 8, r_top=0.2)
        B_EAU.cyl(cx_, cy_, 0.32, zbp_ + 2.95, zbp_ + 5.6, 8, r_top=0.06)                  # le grand jet
        for t_ in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2):
            x_, y_ = cx_ + 0.6 * BP_A * math.cos(t_), cy_ + 0.6 * BP_B * math.sin(t_)
            B_MARB.cyl(x_, y_, 0.9, zbp_ - 0.3, zbp_ + 0.12, 8); B_EAU.cyl(x_, y_, 0.22, zbp_ + 0.12, zbp_ + 1.7, 6, r_top=0.04)
        # la petite île : la fontaine est posée sur un îlot de gazon cerclé de fleurs (Claude à la voix, 13 h 10 : « une petite île », d'accord de Romain)
        M['pelouse'] = mat('gazon', (0.30, 0.50, 0.24)); B_GAZ = Batch('Jardins : gazon', M['pelouse'], C_JAR)
        B_MARB.cyl(cx_, cy_, 7.4, zbp_ - 0.4, zbp_ + 0.12, 24); B_GAZ.cyl(cx_, cy_, 7.0, zbp_ + 0.12, zbp_ + 0.2, 24)
        for k_ in range(28):
            a_ = 2 * math.pi * k_ / 28; B_TFL[(k_ // 2) % 7].cyl(cx_ + 5.9 * math.cos(a_), cy_ + 5.9 * math.sin(a_), 0.5, zbp_ + 0.2, zbp_ + 0.48, 6, r_top=0.3)
        # les nénuphars
        rn_ = random.Random(37)
        for k_ in range(60):
            if nd_['nenuphars'] >= 22: break
            t_ = rn_.uniform(0, 2 * math.pi); e_ = rn_.uniform(0.62, 0.9); x_, y_ = cx_ + e_ * BP_A * math.cos(t_), cy_ + e_ * BP_B * math.sin(t_)
            if ouvert_(x_, y_, 5.0) or min(math.hypot(x_ - (cx_ + 0.6 * BP_A * math.cos(a_)), y_ - (cy_ + 0.6 * BP_B * math.sin(a_))) for a_ in (0.0, math.pi / 2, math.pi, 3 * math.pi / 2)) < 3.0: continue
            r_ = rn_.uniform(0.9, 1.6); B_NEN.cyl(x_, y_, r_, zbp_ + 0.01, zbp_ + 0.05, 9); nd_['nenuphars'] += 1
            if rn_.random() < 0.45: B_TFL[rn_.choice((1, 4, 6))].cyl(x_ + 0.3, y_ - 0.2, 0.42, zbp_ + 0.05, zbp_ + 0.32, 6, r_top=0.16)
        # sur la rive : statues et vases, en alternance ; entre eux, des ifs en cône et des buis en boule ; des bancs
        def statue(x, y, g, ang):
            B_MARB.box(x, y, 3.4, 3.4, g - 0.3, g + 0.95, ang); B_MARB.box(x, y, 3.9, 3.9, g + 0.95, g + 1.1, ang)
            B_MARB.cyl(x, y, 1.3, g + 1.1, g + 1.28, 10)
            B_MARB.cyl(x, y, 0.95, g + 1.28, g + 2.45, 10, r_top=0.6); B_MARB.cyl(x, y, 0.62, g + 2.45, g + 2.85, 10, r_top=0.45)
            boule(B_MARB, x, y, g + 3.02, 0.13, 1.1)
            c_, s_ = math.cos(ang), math.sin(ang); B_MARB.box(x + 0.55 * c_, y + 0.55 * s_, 0.4, 0.4, g + 2.55, g + 3.35, ang)       # le bras levé
            nd_['statues'] += 1
        def vase(x, y, g, ang, coul):
            B_MARB.box(x, y, 3.0, 3.0, g - 0.3, g + 0.85, ang); B_MARB.box(x, y, 3.4, 3.4, g + 0.85, g + 1.0, ang)
            B_MARB.cyl(x, y, 0.75, g + 1.0, g + 1.2, 10, r_top=0.4); B_MARB.cyl(x, y, 0.4, g + 1.2, g + 1.38, 8)
            B_MARB.cyl(x, y, 0.75, g + 1.38, g + 1.95, 12, r_top=1.45); B_MARB.cyl(x, y, 1.55, g + 1.95, g + 2.05, 12)
            B_TERRE.cyl(x, y, 1.35, g + 1.95, g + 2.08, 10)
            for k_ in range(5):
                a_ = 2 * math.pi * k_ / 5; boule(B_TFL[(coul + k_) % 7] if k_ % 2 else B_BUIS, x + 0.7 * math.cos(a_), y + 0.7 * math.sin(a_), g + 2.22, 0.17, 0.9)
            boule(B_TFL[coul % 7], x, y, g + 2.35, 0.2, 0.9); nd_['vases'] += 1
        def if_cone(x, y, g):
            B_MARB.box(x, y, 2.6, 2.6, g - 0.2, g + 0.45); B_TERRE.box(x, y, 2.2, 2.2, g + 0.45, g + 0.5)
            B_CYP.cyl(x, y, 1.55, g + 0.5, g + 3.3, 10, r_top=0.05); nd_['ifs'] += 1
        def buis_tige(x, y, g):
            B_MARB.box(x, y, 2.4, 2.4, g - 0.2, g + 0.45); B_TERRE.box(x, y, 2.0, 2.0, g + 0.45, g + 0.5)
            B_JTRO.cyl(x, y, 0.25, g + 0.5, g + 1.7, 6); boule(B_BUIS, x, y, g + 1.95, 0.42, 1.0); nd_['ifs'] += 1
        NR_ = 14
        for k_ in range(NR_):
            t_ = 2 * math.pi * (k_ + 0.5) / NR_; x_, y_ = ell_(t_, 5.2)
            ang_ = math.atan2(y_ - BP_C[1], x_ - BP_C[0])
            if ouvert_(x_, y_, 6.0) or not libre_deco(x_, y_, 2.0):
                if os.environ.get('DBG_BASSIN'): print('  bassin : refuse', k_, round(x_, 1), round(y_, 1), 'ouvert' if ouvert_(x_, y_, 6.0) else POURQUOI_)
                continue
            g_ = h1(x_, y_)
            (statue if k_ % 2 == 0 else (lambda a, b, c, d: vase(a, b, c, d, k_)))(x_, y_, g_, ang_ + math.pi)
            for dt_ in (-1, 1):                                            # de chaque côté : un if (côté statue) ou un buis (côté vase)
                x2_, y2_ = ell_(t_ + dt_ * math.pi / NR_ * 0.55, 6.2)
                if ouvert_(x2_, y2_, 5.0) or not libre_deco(x2_, y2_, 1.4): continue
                (if_cone if k_ % 2 == 0 else buis_tige)(x2_, y2_, h1(x2_, y2_))
        for t_ in (0.0, math.pi * 0.5, math.pi, math.pi * 1.5):            # les bancs, face à l'eau, plus loin
            for dt_ in (0.0, 0.12, -0.12, 0.24, -0.24):
                x_, y_ = ell_(t_ + dt_, 7.6)
                if ouvert_(x_, y_, 6.0) or not libre_deco(x_, y_, 2.6): continue
                g_ = h1(x_, y_); a_ = math.atan2(y_ - BP_C[1], x_ - BP_C[0]) + math.pi / 2; c_, s_ = math.cos(a_), math.sin(a_)
                B_BANC.box(x_, y_, 8.0, 2.2, g_ + 0.42, g_ + 0.56, a_)
                for u_ in (-3.0, 3.0): B_BANC.box(x_ + u_ * c_, y_ + u_ * s_, 1.2, 1.8, g_ - 0.1, g_ + 0.42, a_)
                nd_['bancs'] += 1; break
        # le temple de l'amour : une rotonde de huit colonnes sur trois marches, une coupole, l'Amour au milieu, au bord ouest de l'esplanade du bassin
        zta_ = pond_level + 0.15
        for k_, (r_, h_) in enumerate(((8.4, 0.16), (7.6, 0.32), (6.8, 0.48))): B_MARB.cyl(TA_[0], TA_[1], r_, zta_ - 0.3 if k_ == 0 else zta_, zta_ + h_, 24)
        for k_ in range(8):
            a_ = 2 * math.pi * k_ / 8 + math.pi / 8; xk_, yk_ = TA_[0] + 5.6 * math.cos(a_), TA_[1] + 5.6 * math.sin(a_)
            B_MARB.cyl(xk_, yk_, 0.75, zta_ + 0.48, zta_ + 0.62, 8); B_MARB.cyl(xk_, yk_, 0.5, zta_ + 0.62, zta_ + 3.5, 10); B_GOLD.cyl(xk_, yk_, 0.62, zta_ + 3.5, zta_ + 3.7, 8, r_top=0.75)
        B_MARB.cyl(TA_[0], TA_[1], 6.6, zta_ + 3.7, zta_ + 4.15, 24); B_GOLD.cyl(TA_[0], TA_[1], 6.7, zta_ + 3.82, zta_ + 3.94, 24)
        B_DOME.dome(TA_[0], TA_[1], 6.4, zta_ + 4.15); B_GOLD.cyl(TA_[0], TA_[1], 0.5, zta_ + 4.15 + 6.4 * SX - 0.1, zta_ + 4.15 + 6.4 * SX + 0.9, 6, r_top=0.05)
        statue(TA_[0], TA_[1], zta_ + 0.48 - 0.95 + 0.3, 0.0)                    # (sur un petit piédestal)
        print('le grand bassin du parc :', nd_, '; la petite ile, le temple de l amour en', TA_)
    # ---------- LE JARDIN DES THERMES : LES DÉCORS (Romain, 13 h 36 : « c'est vide et c'est pas très joli ») : un jardin à la française dans l'axe des thermes.
    # Au nord, contre le mur des thermes, un buffet d'eau (trois filets d'eau dans un long bassin, deux vases) ; au milieu, un parterre de broderie (quatre
    # carrés bordés de buis, un losange de buis dedans, des fleurs de deux couleurs) autour d'un bassin rond à jet ; au sud, un miroir d'eau à trois petits jets
    # entre deux allées doubles d'arbres taillés ; au bout de l'axe, une gloriette (six colonnes, une coupole) ; des ifs en cône aux coins ; un escalier vers
    # le chemin du parc. Le mur des thermes et celui de la terrasse du bassin en marbre ; une balustrade sur le bord sud.
    if JARDIN_THERMES and BASSIN_LUXE:
        zj_ = JT_Z; nj_t = dict(arbres=0)
        for x_ in np.arange(JT_X0, JT_X1, 4.0):                              # le mur du nord (celui des thermes) et celui de l'est (la terrasse du bassin)
            B_MURET.rect(x_, JT_Y0 - 1.5, min(x_ + 4.0, JT_X1 + 1.5), JT_Y0, zj_ - 0.5, max(zj_ + 0.6, max(hz(x_ + u_, JT_Y0 - 2.5) for u_ in (0.0, 2.0, 4.0))))
        for y_ in np.arange(JT_Y0 - 1.5, JT_Y1, 4.0):
            B_MURET.rect(JT_X1, y_, JT_X1 + 1.5, min(y_ + 4.0, JT_Y1), zj_ - 0.5, max(zj_ + 0.6, max(hz(JT_X1 + 2.5, y_ + v_) for v_ in (0.0, 2.0, 4.0))))
        B_GAZ.rect(JT_X0, JT_Y0, JT_X1, JT_Y1, zj_ - 0.05, zj_ + 0.02)                          # le sol : du gazon, et les allées dallées dessus
        B_WALK.rect(JT_AXE - 3.0, JT_Y0, JT_AXE + 3.0, JT_Y1, zj_ - 0.05, zj_ + 0.06)
        B_WALK.rect(JT_X0, 239.0, JT_X1, 241.5, zj_ - 0.05, zj_ + 0.06); B_WALK.rect(JT_X0, 263.0, JT_X1, 265.5, zj_ - 0.05, zj_ + 0.06)
        # le buffet d'eau
        B_MARB.rect(36.0, JT_Y0, 64.0, 237.5, zj_, zj_ + 0.5); B_EAU.rect(36.6, JT_Y0 + 0.2, 63.4, 236.9, zj_ + 0.35, zj_ + 0.42)
        for x_ in (43.0, 50.0, 57.0):
            B_MARB.cyl(x_, JT_Y0 - 0.2, 1.4, zj_ + 2.8, zj_ + 3.2, 10, r_top=0.9); B_GOLD.cyl(x_, JT_Y0 - 0.4, 0.6, zj_ + 3.2, zj_ + 3.8, 8, r_top=0.2)
            B_EAU.box(x_, JT_Y0 + 0.6, 1.0, 0.3, zj_ + 0.42, zj_ + 2.85)
        vase(33.0, 234.8, zj_, 0.0, 2); vase(67.0, 234.8, zj_, 0.0, 5)
        # le parterre de broderie et son bassin rond
        cxp_, cyp_ = JT_AXE, 252.0
        B_MARB.cyl(cxp_, cyp_, 6.4, zj_, zj_ + 0.45, 24); B_EAU.cyl(cxp_, cyp_, 5.8, zj_ + 0.35, zj_ + 0.41, 24)
        B_MARB.cyl(cxp_, cyp_, 0.7, zj_ + 0.41, zj_ + 0.9, 8); B_EAU.cyl(cxp_, cyp_, 0.28, zj_ + 0.9, zj_ + 3.1, 8, r_top=0.05)
        for (bx0, bx1) in ((26.0, 45.0), (55.0, 74.0 - 2.0)):
            for (by0, by1) in ((242.5, 250.0), (254.0, 262.0)):
                B_TERRE.rect(bx0, by0, bx1, by1, zj_, zj_ + 0.08)
                for (ax_, ay_, bx_, by_) in ((bx0, by0, bx1, by0 + 0.7), (bx0, by1 - 0.7, bx1, by1), (bx0, by0, bx0 + 0.7, by1), (bx1 - 0.7, by0, bx1, by1)):
                    B_HAIE.rect(ax_, ay_, bx_, by_, zj_, zj_ + 0.38)
                mx_, my_ = (bx0 + bx1) / 2, (by0 + by1) / 2; hx_, hy_ = (bx1 - bx0) / 2 - 1.6, (by1 - by0) / 2 - 1.3
                for (p0, p1) in (((mx_ - hx_, my_), (mx_, my_ - hy_)), ((mx_, my_ - hy_), (mx_ + hx_, my_)), ((mx_ + hx_, my_), (mx_, my_ + hy_)), ((mx_, my_ + hy_), (mx_ - hx_, my_))):
                    L_ = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); B_HAIE.box((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, L_ + 0.5, 0.6, zj_, zj_ + 0.34, math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
                for u_ in np.arange(bx0 + 1.4, bx1 - 1.0, 1.25):
                    for v_ in np.arange(by0 + 1.3, by1 - 1.0, 1.25):
                        dentro_ = abs(u_ - mx_) / hx_ + abs(v_ - my_) / hy_ < 0.82
                        if abs(abs(u_ - mx_) / hx_ + abs(v_ - my_) / hy_ - 1.0) < 0.12: continue
                        B_TFL[1 if dentro_ else 3].cyl(u_, v_, 0.42, zj_ + 0.08, zj_ + 0.3, 6, r_top=0.25)
        for (x_, y_) in ((25.0, 240.2), (JT_X1 - 1.0, 240.2), (25.0, 264.3), (JT_X1 - 1.0, 264.3)): if_cone(x_, y_, zj_)
        # le miroir d'eau et les allées d'arbres taillés
        B_MARB.rect(JT_AXE - 4.0, 268.0, JT_AXE + 4.0, 284.0, zj_, zj_ + 0.32); B_EAU.rect(JT_AXE - 3.4, 268.6, JT_AXE + 3.4, 283.4, zj_ + 0.24, zj_ + 0.29)
        for y_ in (271.0, 276.0, 281.0): B_EAU.cyl(JT_AXE, y_, 0.18, zj_ + 0.29, zj_ + 1.5, 6, r_top=0.03)
        for x_ in (JT_AXE - 16.0, JT_AXE - 10.0, JT_AXE + 10.0, JT_AXE + 16.0):
            for y_ in (268.5, 274.0, 279.5, 285.0, 290.5):
                B_MARB.box(x_, y_, 2.2, 2.2, zj_, zj_ + 0.4); B_TERRE.box(x_, y_, 1.8, 1.8, zj_ + 0.4, zj_ + 0.45)
                B_JTRO.cyl(x_, y_, 0.28, zj_ + 0.45, zj_ + 2.3, 6); boule(B_BUIS, x_, y_, zj_ + 2.75, 0.55, 1.0); boule(B_BUIS, x_, y_, zj_ + 1.35, 0.32, 1.0); nj_t['arbres'] += 1
        # la gloriette, au bout de l'axe
        gxc_, gyc_ = JT_AXE, 290.5
        B_MARB.cyl(gxc_, gyc_, 6.6, zj_, zj_ + 0.3, 20)
        for k_ in range(6):
            a_ = 2 * math.pi * k_ / 6 + math.pi / 6; B_MARB.cyl(gxc_ + 5.2 * math.cos(a_), gyc_ + 5.2 * math.sin(a_), 0.45, zj_ + 0.3, zj_ + 2.8, 8)
        B_MARB.cyl(gxc_, gyc_, 6.0, zj_ + 2.8, zj_ + 3.1, 20); B_DOME.dome(gxc_, gyc_, 5.8, zj_ + 3.1); B_GOLD.cyl(gxc_, gyc_, 0.4, zj_ + 3.0 + 5.8 * SX, zj_ + 3.9 + 5.8 * SX, 6, r_top=0.05)
        B_BANC.box(gxc_, gyc_ + 2.2, 5.0, 1.6, zj_ + 0.72, zj_ + 0.82)
        # la balustrade du sud, ouverte sur l'escalier vers le chemin du parc ; l'escalier
        zbj_ = zj_ + 0.12; xe0_, xe1_ = 60.0, 67.0
        for (xa_, xb_) in ((JT_X0 + 0.5, xe0_), (xe1_, JT_X1 - 0.5)):
            n_ = max(1, int((xb_ - xa_) / 12.5 + 0.999))
            for k_ in range(n_): balustre_seg(xa_ + (xb_ - xa_) * k_ / n_, JT_Y1 - 0.45, zbj_, xa_ + (xb_ - xa_) * (k_ + 1) / n_, JT_Y1 - 0.45, zbj_, zj_ - 0.4, pil=(True, True))
        zb_esc_ = h1((xe0_ + xe1_) / 2, JT_Y1 + 9.0); ne_ = max(1, int(round((zj_ - zb_esc_) / 0.16)))
        for k_ in range(ne_):
            zt_ = zj_ - (zj_ - zb_esc_) * (k_ + 1) / ne_; B_WALK.rect(xe0_, JT_Y1 + k_ * 1.5, xe1_, JT_Y1 + (k_ + 1) * 1.5, min(zt_, h1((xe0_ + xe1_) / 2, JT_Y1 + (k_ + 1) * 1.5)) - 0.6, zt_)
        print('le jardin des thermes :', nj_t['arbres'], 'arbres taillés ; escalier de', ne_, 'marches vers le chemin du parc (', round(zj_ - zb_esc_, 2), 'm )')
    # ---------- LA POINTE DES DEUX RUISSEAUX (Romain, 13 h 05 – 13 h 06) : au bout du chemin qui vient du kiosque, une terrasse de plain-pied avec lui, entre
    # les deux ruisseaux qui vont au canal, en pointe vers le canal ; au milieu une petite fontaine ronde et sa statue ; deux parterres ; un banc tourné vers la
    # pointe ; une balustrade tout autour, sauf du côté du chemin.
    if POINTE:
        zpt_ = ZS['m2']
        def axe_(pt):
            return min(D['streams'], key=lambda S_: dist1([tuple(q) for q in S_], *pt))
        SN_, SS_ = axe_((312, 322)), axe_((312, 344))
        def y_sur(S_, x):
            P_ = [tuple(q) for q in S_]
            for (ax_, ay_), (bx_, by_) in zip(P_[:-1], P_[1:]):
                if min(ax_, bx_) <= x <= max(ax_, bx_) and ax_ != bx_: return ay_ + (by_ - ay_) * (x - ax_) / (bx_ - ax_)
            return None
        # Romain, 13 h 37 : « c'est pas droit et les éléments, ils se rentrent l'un dans l'autre » ; 13 h 40 : « c'est pas trop massif, c'est juste que les
        # barrières au-dessus, elles étaient pas droites » → la terrasse est maintenant un rectangle droit, dans l'axe de la vallée entre les deux ruisseaux, et
        # une pointe symétrique ; chaque chose a sa place, rien ne se touche : la fontaine au milieu, le banc devant la pointe, deux parterres à l'entrée
        # (s'il y a la place), la balustrade en lignes droites sur les deux grands côtés et la pointe.
        xs_ = np.arange(304.0, 323.0, 1.0); mids_, ecarts_ = [], []
        for x_ in xs_:
            yn_, ys_ = y_sur(SN_, x_), y_sur(SS_, x_)
            if yn_ is None or ys_ is None: continue
            mids_.append((x_, (yn_ + ys_) / 2)); ecarts_.append(ys_ - yn_)
        if len(mids_) >= 8:
            A_ = np.polyfit([m_[0] for m_ in mids_], [m_[1] for m_ in mids_], 1); th_ = math.atan(A_[0]); dx_, dy_ = math.cos(th_), math.sin(th_); nx_, ny_ = -dy_, dx_
            H_ = math.floor((min(ecarts_) - 2 * 4.6) * math.cos(th_) / 2 * 2) / 2                  # la demi-largeur, au demi-pas
            x0_ = 300.5; O_ = (x0_, float(np.polyval(A_, x0_)))                                     # l'entrée (s = 0) : elle mord sur le rond du bout du chemin
            def P_(s, u): return (O_[0] + s * dx_ + u * nx_, O_[1] + s * dy_ + u * ny_)
            L_ = 0.0
            while L_ < 30 and dist1(CANAL_LONG, *P_(L_ + 1.0, 0.0)) > 15.5 + H_ * 0.5: L_ += 1.0
            T_ = min(7.0, H_); L_ -= T_                                                             # le rectangle, puis la pointe
            cx_, cy_ = P_(L_ / 2, 0.0)
            g_ = min(h1(*P_(s_, u_)) for s_ in (0, L_ / 2, L_) for u_ in (-H_, 0, H_))
            B_MURET.box(cx_, cy_, L_, 2 * H_, min(g_, zpt_) - 0.6, zpt_ - 0.3, th_); B_WALK.box(cx_, cy_, L_, 2 * H_, zpt_ - 0.3, zpt_, th_)
            vs_ = [P_(L_, -H_), P_(L_ + T_, 0.0), P_(L_, H_)]; gt_ = min(min(h1(*v_) for v_ in vs_), zpt_) - 0.6
            add_mesh('La pointe des deux ruisseaux : la pointe', [(wx(v_[0]), wy(v_[1]), zpt_) for v_ in vs_] + [(wx(v_[0]), wy(v_[1]), gt_) for v_ in vs_],
                     [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], M['voie'], C_CHE)
            add_mesh('La pointe des deux ruisseaux : le mur de la pointe', [(wx(v_[0]), wy(v_[1]), zpt_ - 0.3) for v_ in vs_] + [(wx(v_[0]), wy(v_[1]), gt_) for v_ in vs_],
                     [(0, 3, 4, 1), (1, 4, 5, 2)], M['muret'], C_CHE)
            sf_ = L_ * 0.5; xc_, yc_ = P_(sf_, 0.0); rf_ = min(3.2, H_ - 2.4)                    # la fontaine ronde et sa statue
            B_MARB.cyl(xc_, yc_, rf_, zpt_, zpt_ + 0.45, 20); B_EAU.cyl(xc_, yc_, rf_ - 0.4, zpt_ + 0.37, zpt_ + 0.42, 20)
            B_MARB.cyl(xc_, yc_, 0.8, zpt_ + 0.42, zpt_ + 1.15, 8); B_MARB.cyl(xc_, yc_, 0.55, zpt_ + 1.15, zpt_ + 1.35, 8)
            B_MARB.cyl(xc_, yc_, 0.62, zpt_ + 1.35, zpt_ + 2.35, 8, r_top=0.38); boule(B_MARB, xc_, yc_, zpt_ + 2.52, 0.12, 1.1)
            for k_ in range(6):
                a_ = 2 * math.pi * k_ / 6; B_EAU.cyl(xc_ + (rf_ - 1.3) * math.cos(a_), yc_ + (rf_ - 1.3) * math.sin(a_), 0.12, zpt_ + 0.42, zpt_ + 1.0, 5, r_top=0.03)
            sb2_ = L_ - 1.8; bx_, by_ = P_(sb2_, 0.0)                                                # le banc, en travers, tourné vers la pointe
            B_BANC.box(bx_, by_, 2.2, 2 * H_ - 4.0, zpt_ + 0.42, zpt_ + 0.56, th_)
            for v_ in (-(H_ - 3.0), H_ - 3.0): B_BANC.box(*P_(sb2_, v_), 1.8, 1.2, zpt_ - 0.05, zpt_ + 0.42, th_)
            n_prt_ = 0
            if H_ >= 6.5 and sf_ - rf_ > 7.5:                                                       # deux parterres à l'entrée, entre l'allée et la balustrade
                for sg_ in (-1, 1):
                    qx_, qy_ = P_(1.5 + (sf_ - rf_ - 2.5) / 2, sg_ * (2.4 + (H_ - 1.4 - 2.4) / 2))
                    grand_parterre(dict(sorte='belv', x=qx_, y=qy_, ang=th_, L=sf_ - rf_ - 2.5 - 1.5, D=H_ - 1.4 - 2.4, us=[-(sf_ - rf_ - 4.0) / 2, (sf_ - rf_ - 4.0) / 2],
                                        gs=[zpt_, zpt_], coul=44 + (sg_ > 0))); n_prt_ += 1
            zbz_ = zpt_ + 0.12
            def pt_balu(Q_):
                for (xa_, ya_), (xb_, yb_) in zip(Q_[:-1], Q_[1:]):
                    n_ = max(1, int(math.hypot(xb_ - xa_, yb_ - ya_) / 12.5 + 0.999))
                    for k_ in range(n_):
                        t0, t1 = k_ / n_, (k_ + 1) / n_
                        balustre_seg(xa_ + (xb_ - xa_) * t0, ya_ + (yb_ - ya_) * t0, zbz_, xa_ + (xb_ - xa_) * t1, ya_ + (yb_ - ya_) * t1, zbz_, zpt_ - 0.4, pil=(True, True))
            pch_ = next((p_ for p_ in PATHS if p_['name'] in ('Allee b4-m2', 'Allee m2-b4')), None)
            for sg_ in (-1, 1):
                s0_ = 0.6
                while pch_ is not None and s0_ < 4.0 and dist1([tuple(q) for q in pch_['P']], *P_(s0_, sg_ * (H_ - 0.45))) - pch_['w'] / 2 < 1.2: s0_ += 0.5
                pt_balu([P_(s0_, sg_ * (H_ - 0.45)), P_(L_, sg_ * (H_ - 0.45)), P_(L_ + T_ - 0.7, 0.0)])
            print('la pointe des deux ruisseaux : un rectangle de', L_, 'sur', 2 * H_, 'unites, tourne de', round(math.degrees(th_), 1), 'degres, et sa pointe de', T_,
                  '; a', round(zpt_, 2), 'm ;', n_prt_, 'parterres')
        else: print('ATTENTION : la pointe des deux ruisseaux n a pas la place', len(mids_))
    # ---------- L'HORLOGE DES DEUX ROUES À EAU, REFAITE (voir HORLOGE_EAU, au début ; d'après l'image de référence de Romain) : en travers de la colline, du
    # ruisseau du nord à celui du sud. Au milieu, la tour à grosse horloge dorée (un cadran à l'est, un à l'ouest, des roues dentées dorées au nord et au sud,
    # des colonnes aux coins, un dôme), posée sur un étage à colonnes et fenêtres en plein cintre (deux petites rotondes à dôme sur son toit) ; au nord et au sud,
    # une aile plus basse, et au bout de chaque aile une grande roue à eau dans le ruisseau, son axe et sa roue dentée contre le mur. La porte à l'est, sous un
    # fronton, sur un perron à balustrade ; un grand escalier descend jusqu'au bout de la boucle de l'allée du jardin.
    if HORLOGE_EAU:
        def eau_ici(x, y):                                                # le niveau de l'eau du ruisseau le plus proche
            best_ = (1e9, None)
            for ob_ in bpy.data.objects:
                if not ob_.name.startswith('Ruisseau') or ob_.type != 'MESH': continue
                for v_ in ob_.data.vertices:
                    d_ = math.hypot(v_.co.x / SX + CX - x, CY - v_.co.y / SX - y)
                    if d_ < best_[0]: best_ = (d_, v_.co.z)
            return best_[1]
        def sol_bas(x0, y0, x1, y1): return min(h1(x_, y_) for x_ in np.linspace(x0, x1, 6) for y_ in np.linspace(y0, y1, 6))
        def fen_h(x, y, nx, ny, z0, w, h):                                # une fenêtre en plein cintre (le noir, l'appui, un petit fronton plat)
            ang_ = math.atan2(ny, nx) + math.pi / 2; ux_, uy_ = -ny, nx; wu_ = w / SX; r_ = w / 2
            B_NICHE.box(x + nx * 0.2, y + ny * 0.2, wu_, 0.4, z0, z0 + h - r_, ang_)
            vs = [(wx(x + nx * 0.41), wy(y + ny * 0.41), z0 + h - r_)] + [(wx(x + nx * 0.41 + ux_ * wu_ / 2 * math.cos(math.pi * j / 8)), wy(y + ny * 0.41 + uy_ * wu_ / 2 * math.cos(math.pi * j / 8)),
                                                                            z0 + h - r_ + r_ * math.sin(math.pi * j / 8)) for j in range(9)]
            B_NICHE._add(vs, [(0, j + 1, j + 2) for j in range(8)])
            B_MARB.box(x + nx * 0.35, y + ny * 0.35, wu_ + 0.9, 0.7, z0 - 0.16, z0, ang_)
            B_MARB.box(x + nx * 0.3, y + ny * 0.3, wu_ + 1.3, 0.6, z0 + h - 0.02, z0 + h + 0.22, ang_)
        X0h_, X1h_, Y0h_, Y1h_, ZB_ = HE_X0, HE_X1, HE_Y0, HE_Y1, HE_ZB; XC_ = (X0h_ + X1h_) / 2; YC_ = (Y0h_ + Y1h_) / 2
        ZE_ = ZB_ + 6.4                                                   # le haut de l'étage
        # le socle (de marbre, du sol le plus bas jusqu'au sol de la porte) et l'étage
        lo_c_ = sol_bas(X0h_, Y0h_, X1h_, Y1h_)
        B_MARB.rect(X0h_ - 0.8, Y0h_ - 0.8, X1h_ + 0.8, Y1h_ + 0.8, lo_c_ - 0.8, ZB_ + 0.3)
        rect("L horloge des deux roues : l etage", X0h_, Y0h_, X1h_, Y1h_, ZB_, ZE_, M['bat'], C_BAT)
        B_MARB.rect(X0h_ - 0.9, Y0h_ - 0.9, X1h_ + 0.9, Y1h_ + 0.9, ZE_, ZE_ + 0.55); roof_balustrade(X0h_ - 0.6, Y0h_ - 0.6, X1h_ + 0.6, Y1h_ + 0.6, ZE_ + 0.55)
        n_f_ = 0
        for (xf_, nx_) in ((X1h_, 1.0), (X0h_, -1.0)):                    # les deux grandes façades (est, ouest) : colonnes et fenêtres sur deux rangs
            for yc_ in np.linspace(Y0h_ + 0.6, Y1h_ - 0.6, 7): B_MARB.cyl(xf_ + nx_ * 0.6, yc_, 0.65, ZB_ + 0.3, ZE_, 10)
            for k_, yf_ in enumerate(np.linspace(Y0h_ + 2.3, Y1h_ - 2.3, 6)):
                if not (nx_ > 0 and abs(yf_ - YC_) < 5.0): fen_h(xf_, yf_, nx_, 0.0, ZB_ + 0.9, 0.8, 2.0); n_f_ += 1
                fen_h(xf_, yf_, nx_, 0.0, ZB_ + 3.7, 0.8, 1.9); n_f_ += 1
        for (yf_, ny_) in ((Y0h_, -1.0), (Y1h_, 1.0)):                    # les deux petits côtés
            for xf_ in (X0h_ + 4.0, X1h_ - 4.0):
                if abs(xf_ - XC_) > 1: fen_h(xf_, yf_, 0.0, ny_, ZB_ + 3.7, 0.8, 1.9); n_f_ += 1
        # la porte à l'est, son fronton ; le perron à balustrade ; le grand escalier jusqu'à l'allée du jardin
        porte(X1h_, YC_, 1.0, 0.0, ZB_, larg=5.0, haut=2.6)
        B_MARB.rect(X1h_ + 0.6, YC_ - 4.6, X1h_ + 1.6, YC_ + 4.6, ZB_ + 2.9, ZB_ + 3.3)
        B_MARB.prism(X1h_ + 1.1, YC_, 1.0, 9.6, ZB_ + 3.3, 1.1, 0.0)
        xe0_, ye0_, ye1_, ne_ = HE_ESC; lo_p_ = sol_bas(X1h_, ye0_, xe0_, ye1_)
        B_MARB.rect(X1h_, ye0_ - 1.0, xe0_, ye1_ + 1.0, lo_p_ - 0.6, ZB_ - 0.45); B_WALK.rect(X1h_, ye0_ - 1.0, xe0_, ye1_ + 1.0, ZB_ - 0.45, ZB_)
        zpied_ = h1(xe0_ + ne_ * 1.5 + 1.5, (ye0_ + ye1_) / 2) + 0.05; rm_ = (ZB_ - zpied_) / ne_
        for i_ in range(ne_):
            xa_ = xe0_ + i_ * 1.5; zt_ = ZB_ - (i_ + 1) * rm_
            B_WALK.rect(xa_, ye0_, xa_ + 1.5 + 0.02, ye1_, min(zpied_, zt_) - 0.5, zt_)
        for ys_ in (ye0_ - 0.6, ye1_ + 0.6):                              # les limons, des balustrades le long de l'escalier et du perron
            B_MARB.rect(X1h_ + 1.0, ys_ - 0.5, xe0_, ys_ + 0.5, lo_p_ - 0.6, ZB_)
            for i_ in range(ne_): B_MARB.rect(xe0_ + i_ * 1.5, ys_ - 0.5, xe0_ + (i_ + 1) * 1.5, ys_ + 0.5, zpied_ - 0.5, ZB_ - (i_ + 1) * rm_)
            balustre_seg(X1h_ + 1.5, ys_, ZB_, xe0_, ys_, ZB_, None, pil=(True, False))
            balustre_seg(xe0_, ys_, ZB_, xe0_ + ne_ * 1.5, ys_, zpied_, None, pil=(True, True))
        # la tour de l'horloge : sur l'étage, au milieu
        T0_, T1_ = 8.0, 8.0; ZT_ = ZE_ + 8.6
        rect("L horloge des deux roues : la tour", XC_ - T0_, YC_ - T1_, XC_ + T0_, YC_ + T1_, ZE_, ZT_, M['bat'], C_BAT)
        for (dx_, dy_) in ((-1, -1), (1, -1), (-1, 1), (1, 1)): B_MARB.cyl(XC_ + dx_ * (T0_ + 0.2), YC_ + dy_ * (T1_ + 0.2), 0.85, ZE_ + 0.55, ZT_, 10)
        B_MARB.rect(XC_ - T0_ - 0.5, YC_ - T1_ - 0.5, XC_ + T0_ + 0.5, YC_ + T1_ + 0.5, ZE_ + 1.9, ZE_ + 2.2)        # le bandeau sous l'horloge
        zc_ = ZE_ + 5.2
        cadran(XC_ + T0_, YC_, 1.0, 0.0, zc_, 6.2, "L horloge des deux roues : l horloge est")
        cadran(XC_ - T0_, YC_, -1.0, 0.0, zc_, 6.2, "L horloge des deux roues : l horloge ouest")
        engrenage(XC_, YC_ - T1_, 0.0, -1.0, zc_ + 0.3, 5.0, "L horloge des deux roues : la roue dentee nord")
        engrenage(XC_, YC_ + T1_, 0.0, 1.0, zc_ + 0.3, 5.0, "L horloge des deux roues : la roue dentee sud")
        engrenage(XC_ + 1.5, YC_ - T1_, 0.0, -1.0, zc_ - 1.9, 2.6, "L horloge des deux roues : la petite roue dentee nord", dents=10)
        engrenage(XC_ - 1.5, YC_ + T1_, 0.0, 1.0, zc_ - 1.9, 2.6, "L horloge des deux roues : la petite roue dentee sud", dents=10)
        B_MARB.rect(XC_ - T0_ - 0.9, YC_ - T1_ - 0.9, XC_ + T0_ + 0.9, YC_ + T1_ + 0.9, ZT_, ZT_ + 0.6)
        for (dx_, dy_) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):          # les quatre clochetons dorés aux coins
            B_MARB.cyl(XC_ + dx_ * T0_, YC_ + dy_ * T1_, 0.9, ZT_ + 0.6, ZT_ + 1.5, 8); B_GOLD.cyl(XC_ + dx_ * T0_, YC_ + dy_ * T1_, 0.6, ZT_ + 1.5, ZT_ + 2.6, 8, r_top=0.08)
        B_MARB.cyl(XC_, YC_, 6.6, ZT_ + 0.6, ZT_ + 1.6, 16); dome_on(XC_, YC_, 6.2, ZT_ + 1.6)
        # deux petites rotondes à dôme sur le toit de l'étage, au nord et au sud de la tour
        for yr_ in (Y0h_ + 3.2, Y1h_ - 3.2):
            for k_ in range(8): B_MARB.cyl(XC_ + 2.4 * math.cos(2 * math.pi * k_ / 8), yr_ + 2.4 * math.sin(2 * math.pi * k_ / 8), 0.35, ZE_ + 0.55, ZE_ + 2.5, 6)
            B_MARB.cyl(XC_, yr_, 2.9, ZE_ + 2.5, ZE_ + 2.9, 12); dome_on(XC_, yr_, 2.6, ZE_ + 2.9)
        # les deux ailes, et au bout de chacune une grande roue à eau dans son ruisseau
        n_r_ = 0
        for (nom_, ya_, yb_, sg_) in (("nord", 291.6, Y0h_, -1), ("sud", Y1h_, 338.6, 1)):
            lo_a_ = sol_bas(XC_ - 6.5, ya_, XC_ + 6.5, yb_)
            y_bout_ = ya_ if sg_ < 0 else yb_                             # le mur du bout, vers le ruisseau
            y_eau_ = next(y_ for y_ in np.arange(y_bout_, y_bout_ + sg_ * 30.0, sg_ * 0.25) if stream_d(XC_, y_) < 0.6)
            ze_ = eau_ici(XC_, y_eau_); ze_ = h1(XC_, y_eau_) if ze_ is None else ze_; Rr_ = 2.2; zx_ = ze_ + Rr_ - 0.45
            zf_ = max(ZB_, zx_ - 2.2) if sg_ < 0 else ZB_                  # (l'aile du nord, plus haut sur la colline : son sol suit la pente, son toit celui de l'étage)
            za_ = ZE_ if sg_ < 0 else ZE_ - 1.6
            B_MARB.rect(XC_ - 7.3, ya_ - 0.6, XC_ + 7.3, yb_ + 0.6, lo_a_ - 0.8, zf_ + 0.3)
            rect(f"L horloge des deux roues : l aile {nom_}", XC_ - 6.5, ya_, XC_ + 6.5, yb_, zf_, za_, M['bat'], C_BAT)
            B_MARB.rect(XC_ - 7.0, ya_ - 0.5, XC_ + 7.0, yb_ + 0.5, za_, za_ + 0.45); roof_balustrade(XC_ - 6.7, ya_ - 0.3, XC_ + 6.7, yb_ + 0.3, za_ + 0.45)
            for xf_, nx_ in ((XC_ + 6.5, 1.0), (XC_ - 6.5, -1.0)):
                fen_h(xf_, (ya_ + yb_) / 2, nx_, 0.0, zf_ + 0.8, 0.8, min(2.0, za_ - zf_ - 1.1)); n_f_ += 1
            roue_a_eau(f"L horloge des deux roues : la roue a eau {nom_}", XC_, y_eau_, zx_, Rr_, math.pi / 2, 0.9, M['bois'], C_BAT)
            yh_ = y_eau_ - sg_ * 3.2; ym_ = (yh_ + y_bout_) / 2                 # l'axe, du moyeu jusqu'au mur ; sa grande roue dentée contre le mur
            box(f"L horloge des deux roues : l axe {nom_}", XC_, ym_, 0.8, abs(y_bout_ - yh_) + 0.8, zx_ - 0.2, zx_ + 0.2, 0.0, M['automate'], C_BAT)
            if lo_a_ < zx_ - 0.3: B_MARB.rect(XC_ - 1.4, min(y_bout_, y_bout_ - sg_ * 1.6), XC_ + 1.4, max(y_bout_, y_bout_ - sg_ * 1.6), lo_a_ - 0.8, zx_ - 0.25)   # le palier de l'axe
            engrenage(XC_, y_bout_, 0.0, float(sg_), zx_, 3.4, f"L horloge des deux roues : la roue dentee de l axe {nom_}")
            print(f"l horloge des deux roues : la roue {nom_} dans le ruisseau en y =", round(y_eau_, 1), ", l'eau a", round(ze_, 2), "m, l'axe a", round(zx_, 2), 'm')
            n_r_ += 1
        print("l horloge des deux roues (refaite) : de", round(lo_c_, 2), "a", round(ZT_ + 1.6 + 1.1 + 6.2 * SX + 1.1, 1), "m ; la porte a", ZB_, "m, l escalier de", ne_, "marches jusqu a",
              round(zpied_, 2), "m ;", n_f_, "fenetres ;", n_r_, "roues")
    # ---------- LA MAISON RONDE AUX ARCADES (à la place du cratère), SES DEUX GRADINS EN ARRONDI ; LES BALCONS DU MARCHÉ ; SOUS LA PETITE MAISON (voir
    # CRATERE_ENLEVE, au début). La maison est au niveau du palier du cratère (le grand escalier y donne, de plain-pied) ; du côté du marché, son podium descend
    # en deux gradins en arc de cercle : deux rangées d'arcades l'une au-dessus de l'autre, une galerie derrière chaque arche, un jardin sur chaque gradin.
    if MAISON_RONDE:
        # L'ÉTAGE DE LA MAISON RONDE (voir MAISON_RONDE, au début ; Romain, 17 h 50) : une terrasse à 8 m, des alcôves sur ses faces qui donnent sur le marché et
        # sur le balcon sud (le rang des alcôves du grand escalier qui finit à 7,65 m), une balustrade au bord ; la maison ronde posée au milieu, des jardins autour.
        C_ = MR_C; ZP_ = MR_Z; n_mr_ = 0
        ref_, h_ = ARC_REF, ARC_H; ARC_REF, ARC_H = GL[0], GE_F                   # les rangs des alcôves du grand escalier
        # le plein de la terrasse et son dallage
        B_MARB.rect(MR_XO, 432.0, 476.0, 482.0, 1.5, ZP_ - 0.6); B_WALK.rect(MR_XO, 432.0, 476.0, 482.0, ZP_ - 0.6, ZP_)
        B_MARB.rect(430.0, 468.0, MR_XO, 500.0, 1.5, ZP_ - 0.6); B_WALK.rect(430.0, 468.0, MR_XO, 500.0, ZP_ - 0.6, ZP_)
        ax_, ay_, ar_ = MR_ARC
        B_MARB.rect(ax_, 468.0, 430.0, 483.0, 1.5, ZP_ - 0.6); B_WALK.rect(ax_, 468.0, 430.0, 483.0, ZP_ - 0.6, ZP_)
        secteur(B_MARB, (ax_, ay_), 0.0, ar_, 180.0, 270.0, 1.5, ZP_ - 0.6); secteur(B_WALK, (ax_, ay_), 0.0, ar_, 180.0, 270.0, ZP_ - 0.6, ZP_)
        B_MARB.cyl(MR_HC[0], MR_HC[1], 26.0, ZP_ - 0.6, ZP_ - 0.03, 64)                               # le plein sous le dallage rond
        B_WALK.rect(407.0, 466.6, ax_, ay_, GL[0] - 0.6, GL[0])                                          # devant le coin arrondi : l'esplanade continue
        B_MARB.rect(409.0, 466.3, ax_ + 1.0, 467.1, GL[0] - 0.5, GL[1])                                    # et le balcon sud du marché, au-dessus, a son bord
        balustre_seg(409.0, 466.7, GL[1], ax_ + 0.5, 466.7, GL[1], None, pil=(False, True))
        n_ = 64; vs_ = [(wx(MR_HC[0]), wy(MR_HC[1]), ZP_)] + [(wx(MR_HC[0] + 26.0 * math.cos(2 * math.pi * k / n_)), wy(MR_HC[1] + 26.0 * math.sin(2 * math.pi * k / n_)), ZP_) for k in range(n_)]
        add_mesh("La maison ronde : la terrasse (dessus)", vs_, [(0, 1 + k, 1 + (k + 1) % n_) for k in range(n_)], M['pave'], C_CHE)
        # les faces qui donnent sur le marché (à l'ouest) et sur le balcon sud du marché (au nord) : le mur, un rang d'alcôves, une balustrade
        faces_ = [(MR_XO, 468.0, MR_XO, 432.0, -1.0, 0.0), (ax_, 468.0, MR_XO, 468.0, 0.0, -1.0)]
        for k_ in range(3):                                               # le quart de cercle, en trois morceaux droits (une alcôve chacun) : du grand mur à la face nord
            a0_, a1_ = math.radians(180.0 + 30.0 * k_), math.radians(180.0 + 30.0 * (k_ + 1)); am_ = (a0_ + a1_) / 2
            faces_.append((ax_ + ar_ * math.cos(a0_), ay_ + ar_ * math.sin(a0_), ax_ + ar_ * math.cos(a1_), ay_ + ar_ * math.sin(a1_), math.cos(am_), math.sin(am_)))
        secteur(B_MARB, (ax_, ay_), ar_ - 1.6, ar_, 180.0, 270.0, GL[0] - 0.5, ZP_ + 0.05)                  # le mur du quart de cercle
        for (xa_, ya_, xb_, yb_, nx_, ny_) in faces_:
            L_ = math.hypot(xb_ - xa_, yb_ - ya_); ang_ = math.atan2(yb_ - ya_, xb_ - xa_)
            def sol_mr_(t, xa_=xa_, ya_=ya_, xb_=xb_, yb_=yb_, nx_=nx_, ny_=ny_): return h1(xa_ + (xb_ - xa_) * t + nx_ * 3.0, ya_ + (yb_ - ya_) * t + ny_ * 3.0)
            lo_ = min(sol_mr_(t_) for t_ in np.linspace(0, 1, 9))
            if abs(nx_) > 0.999 or abs(ny_) > 0.999: B_MARB.box((xa_ + xb_) / 2 - nx_ * 0.8, (ya_ + yb_) / 2 - ny_ * 0.8, L_ + 1.6, 1.6, lo_ - 0.6, ZP_ + 0.05, ang_)
            n_mr_ += mur_arcades(xa_, ya_, xb_, yb_, nx_, ny_, lambda t: ZP_ + 0.05, sol_mr_, baie=7.0 if L_ > 9.0 else L_ - 0.2, n_rangs=2)
            balustre_seg(xa_ - nx_ * 0.8, ya_ - ny_ * 0.8, ZP_, xb_ - nx_ * 0.8, yb_ - ny_ * 0.8, ZP_, None, pil=(True, True))
        ARC_REF, ARC_H = ref_, h_
        # ailleurs, le sol d'à côté est plus haut (la pente de l'est, le palier du cratère, la terrasse est du temple) : un mur de soutènement, vu de la terrasse
        n_sout_ = 0
        for k in (range(64) if not RECUL_PALAIS else ()):                # (avec le recul : plus de murs de soutènement, voir « AUTOUR DE LA MAISON RONDE »)
            a0_, a1_ = 360.0 * k / 64, 360.0 * (k + 1) / 64; am_ = math.radians((a0_ + a1_) / 2)
            xo_, yo_ = MR_HC[0] + 29.0 * math.cos(am_), MR_HC[1] + 29.0 * math.sin(am_)
            if bool(mr_terrasse(xo_, yo_)): continue
            zo_ = h1(xo_, yo_)
            if zo_ > ZP_ + 0.4: secteur(B_GEMUR, MR_HC, 26.0, 27.4, a0_, a1_, ZP_ - 0.6, zo_ + 0.1); secteur(B_MARB, MR_HC, 25.9, 27.5, a0_, a1_, zo_ + 0.1, zo_ + 0.35); n_sout_ += 1
        for y_ in (np.arange(432.0, 482.0, 5.0) if not RECUL_PALAIS else ()):     # le bord est du rectangle
            zo_ = max(h1(478.5, y_), h1(478.5, y_ + 5.0))
            if zo_ > ZP_ + 0.4 and not bool(mr_terrasse(478.5, y_ + 2.5)): B_GEMUR.rect(476.0, y_, 477.4, y_ + 5.0, ZP_ - 0.6, zo_ + 0.1); B_MARB.rect(475.9, y_, 477.5, y_ + 5.0, zo_ + 0.1, zo_ + 0.35); n_sout_ += 1
        # des jardins autour de la maison : des jardinières et des petits arbres en couronne
        rmr_ = random.Random(7); TT0_ = (MR_HC[0] + 13.0, MR_HC[1] + 9.0)
        for k in range(14):
            a_ = 2 * math.pi * (k + 0.5) / 14; x_, y_ = MR_HC[0] + 20.5 * math.cos(a_), MR_HC[1] + 20.5 * math.sin(a_)
            if math.hypot(x_ - TT0_[0], y_ - TT0_[1]) < 9.0 or not bool(mr_terrasse(x_ + 4 * math.cos(a_), y_ + 4 * math.sin(a_))): continue
            if k % 2 == 0: jardiniere_fleurs(x_, y_, a_ + math.pi / 2, 5.0, ZP_, 3 * k + 11)
            else: B_JTRO.cyl(x_, y_, 0.5, ZP_ - 0.2, ZP_ + 1.4, 6); boule(B_PARB, x_, y_, ZP_ + 2.0, 0.9, 0.9)
        for (x_, y_) in ((452.0, 440.0), (466.0, 440.0), (452.0, 458.0), (466.0, 458.0)):          # et devant, entre la maison et le marché
            B_JTRO.cyl(x_, y_, 0.5, ZP_ - 0.2, ZP_ + 1.4, 6); boule(B_PARB, x_, y_, ZP_ + 2.0, 0.9, 0.9)
        jardiniere_fleurs(459.0, 449.0, 0.0, 9.0, ZP_, 5)
        # LA MAISON RONDE : une loggia de dix arches autour d'un noyau, un étage, une terrasse à balustrade, un dôme et sa lanterne ; une petite tour à côté
        HC_ = (C_[0] + 1.0, C_[1] + 3.0)
        cyl('La maison ronde : le noyau', *HC_, 8.0, ZP_ - 0.3, ZP_ + 3.3, 24, M['bat'])
        for k in range(10):
            a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
            xa_, ya_ = HC_[0] + 12.5 * math.cos(a0), HC_[1] + 12.5 * math.sin(a0); xb_, yb_ = HC_[0] + 12.5 * math.cos(a1), HC_[1] + 12.5 * math.sin(a1)
            arcades(B_MARB, xa_, ya_, xb_, yb_, ZP_, 1.9, 1, ep=1.4, z_haut=ZP_ + 2.95, z_bas=ZP_ - 0.3, fond=3.2)
        cyl("La maison ronde : l etage", *HC_, 11.6, ZP_ + 3.3, ZP_ + 6.2, 24, M['bat'])
        cyl("La maison ronde : la corniche", *HC_, 13.2, ZP_ + 6.2, ZP_ + 6.7, 24, M['temple'])
        for k in range(8):                                                  # des fenêtres rondes à l'étage (des hublots éclairés)
            a_ = 2 * math.pi * (k + 0.5) / 8; cyl("La maison ronde : fenetre", HC_[0] + 11.75 * math.cos(a_), HC_[1] + 11.75 * math.sin(a_), 1.6, ZP_ + 4.4, ZP_ + 5.0, 8, M['lant'], C_DEC)
        P_ = [(HC_[0] + 12.9 * math.cos(2 * math.pi * k / 16), HC_[1] + 12.9 * math.sin(2 * math.pi * k / 16)) for k in range(17)]
        for k in range(16): balustre_seg(P_[k][0], P_[k][1], ZP_ + 6.7, P_[k + 1][0], P_[k + 1][1], ZP_ + 6.7, None, pil=(k % 4 == 0, False))
        dome_on(*HC_, 8.5, ZP_ + 6.7)
        cyl("La maison ronde : la lanterne", *HC_, 1.6, ZP_ + 6.7 + 1.1 + 8.5 * SX, ZP_ + 6.7 + 1.1 + 8.5 * SX + 1.3, 8, M['lant'], C_DEC)
        porte(HC_[0] - 8.0, HC_[1], -1, 0, ZP_, larg=3.2, haut=2.2)
        TT_ = (HC_[0] + 13.0, HC_[1] + 9.0)                                 # la petite tour du belvédère, à l'arrière
        rect("La maison ronde : la petite tour", TT_[0] - 3.5, TT_[1] - 3.5, TT_[0] + 3.5, TT_[1] + 3.5, ZP_ - 0.5, ZP_ + 9.5, M['bat'])
        for (dx_, dy_) in ((-2.8, -2.8), (2.8, -2.8), (-2.8, 2.8), (2.8, 2.8)): B_MARB.cyl(TT_[0] + dx_, TT_[1] + dy_, 0.6, ZP_ + 9.5, ZP_ + 11.3, 6)
        rect("La maison ronde : la petite tour, toit", TT_[0] - 4.0, TT_[1] - 4.0, TT_[0] + 4.0, TT_[1] + 4.0, ZP_ + 11.3, ZP_ + 11.6, M['temple'])
        cyl("La maison ronde : la petite tour, fleche", *TT_, 4.2, ZP_ + 11.6, ZP_ + 14.6, 4, M['dome'], r_top=0.2)
        print('la maison ronde : sur son etage, a', round(ZP_, 2), 'm ;', n_mr_, 'alcoves sur les faces du marche ;', n_sout_, 'morceaux de mur de soutenement')
    if BALCONS_MARCHE:                                                    # LES BALCONS DU MARCHÉ, des deux côtés de l'escalier de la voie sacrée
        zb0_, zb1_ = GL[0], GL[1]; n_bal_ = 0
        for (yN_, yS_, xE_, nb_) in ((397.5, 431.6, 427.0, 5), (448.4, 466.6, 441.0, 3)):
            arcades(B_MARB, 402.6, yS_, 402.6, yN_, zb0_ + 0.15, 1.15, nb_, ep=1.6, z_haut=zb1_ - 0.35, z_bas=zb0_ - 0.5, fond=6.0)
            B_MARB.rect(409.0, yN_, xE_, yS_, zb0_ - 0.5, zb1_ - 0.4)                    # le plein, derrière la galerie
            B_WALK.rect(401.8, yN_, xE_, yS_, zb1_ - 0.4, zb1_)                           # le balcon
            balustre_seg(402.2, yN_ + 0.3, zb1_, 402.2, yS_ - 0.3, zb1_, None)           # au bord, au-dessus du marché
            ye_ = yS_ if yN_ < 432 else yN_                                             # du côté de l'escalier
            balustre_seg(402.2, ye_, zb1_, 427.0, ye_, zb1_, None)
            if yN_ < 432: balustre_seg(402.2, yN_ + 0.3, zb1_, xE_, yN_ + 0.3, zb1_, None)
            else: balustre_seg(402.2, yS_ - 0.3, zb1_, 409.0, yS_ - 0.3, zb1_, None); B_MARB.rect(401.8, yS_ - 0.2, 409.0, yS_ + 0.6, zb0_ - 0.5, zb1_)
            for k in range(3):                                                    # des jardinières de fleurs le long de la balustrade, des petits arbres
                y_ = yN_ + (yS_ - yN_) * (k + 0.5) / 3
                jardiniere_fleurs(406.0, y_, math.pi / 2, min(8.0, (yS_ - yN_) / 3 - 2.0), zb1_, 11 * k + nb_)
                if xE_ - 412 > 6: B_JTRO.cyl(414.5, y_, 0.5, zb1_, zb1_ + 1.5, 6); boule(B_PARB, 414.5, y_, zb1_ + 2.1, 0.9, 0.9)
            for y_e in (yN_, yS_): B_MARB.rect(402.6, y_e - 0.5, 410.4, y_e + 0.5, zb0_ - 0.5, zb1_ - 0.4)        # les deux bouts de la galerie : fermés
            n_bal_ += nb_
        print('les balcons du marche :', n_bal_, 'arches, au niveau de la voie sacree (', round(zb1_, 2), 'm )')
    if LAC_ELYRA:                                                         # LE GRAND BASSIN D'ELYRA (voir LAC_ELYRA, au début)
        n_ = len(LAC_P); n_lac_ = dict(arches_murs=0, balustrades=0, balustrades_vues=0)
        add_mesh("Le grand bassin d Elyra : l eau", [(wx(x), wy(y), LAC_Z) for (x, y) in LAC_P], [tuple(range(n_))], M['eau'], C_EAU)
        ang_esc_ = math.atan2(LAC_U[1], LAC_U[0])
        for i in range(n_):                                               # la margelle, tout autour (sauf sous le pont et au pied de la falaise) ; dehors, le mur
            (xa_, ya_), (xb_, yb_) = LAC_P[i], LAC_P[(i + 1) % n_]; L_ = math.hypot(xb_ - xa_, yb_ - ya_); ang_ = math.atan2(yb_ - ya_, xb_ - xa_)
            if i in (2, 6): continue                                      # (2 : l'ouverture sous le pont ; 6 : la falaise)
            nx_, ny_ = -(yb_ - ya_) / L_, (xb_ - xa_) / L_
            if bool(in_poly(LAC_P, (xa_ + xb_) / 2 + nx_ * 0.5, (ya_ + yb_) / 2 + ny_ * 0.5)): nx_, ny_ = -nx_, -ny_      # (nx, ny) : vers dehors
            sol_ = [h1(xa_ + (xb_ - xa_) * t_ + nx_ * 3.0, ya_ + (yb_ - ya_) * t_ + ny_ * 3.0) for t_ in np.linspace(0.05, 0.95, 9)]
            B_MARB.box((xa_ + xb_) / 2 + nx_ * 0.8, (ya_ + yb_) / 2 + ny_ * 0.8, L_ + 1.6, 1.6, min(LAC_Z - 1.2, min(sol_) - 0.6), LAC_Z + 0.55, ang_)
            if i in (0, 4, 5) and L_ > 4.0:                               # une balustrade sur la margelle (pas sur l'image des combats)
                pa_, pb_ = (xa_ + nx_ * 0.8, ya_ + ny_ * 0.8), (xb_ + nx_ * 0.8, yb_ + ny_ * 0.8)
                if any(vu_combat(pa_[0] + (pb_[0] - pa_[0]) * t_, pa_[1] + (pb_[1] - pa_[1]) * t_, LAC_Z + 1.5, 0.02) for t_ in np.linspace(0, 1, 12)): n_lac_['balustrades_vues'] += 1
                else: balustre_seg(pa_[0], pa_[1], LAC_Z + 0.55, pb_[0], pb_[1], LAC_Z + 0.55, None, pil=(True, True)); n_lac_['balustrades'] += 1
            if LAC_Z + 0.55 - min(sol_) > 2.8:                            # un mur haut (vers le bas de l'escalier, et à l'ouest) : deux rangs d'arcades, comme partout
                ref_, h_ = ARC_REF, ARC_H; ARC_REF, ARC_H = LAC_Z + 0.25 - 2 * 2.6, 2.6
                ox_, oy_ = nx_ * 1.6, ny_ * 1.6
                def sol_mur_l_(t, xa_=xa_, ya_=ya_, xb_=xb_, yb_=yb_, nx_=nx_, ny_=ny_): return h1(xa_ + (xb_ - xa_) * t + nx_ * 3.5, ya_ + (yb_ - ya_) * t + ny_ * 3.5)
                n_lac_['arches_murs'] += mur_arcades(xa_ + ox_, ya_ + oy_, xb_ + ox_, yb_ + oy_, nx_, ny_, lambda t: LAC_Z + 0.55, sol_mur_l_, baie=7.0, n_rangs=2)
                ARC_REF, ARC_H = ref_, h_
        # la galerie à arcades de l'est (contre la pente de la terrasse ouest du temple) : le toit au niveau de la terrasse
        arcades(B_MARB, 241.0, 664.5, 241.0, 588.5, LAC_Z + 0.55, 2.9, 9, ep=1.6, z_haut=zs2 - 0.35, z_bas=LAC_Z - 1.2, fond=4.5)
        # (pas de balustrade sur son toit : elle se verrait sur l'image des combats)
        # LE PETIT PONT : l'escalier passe au-dessus de l'eau, sur une arche en plein cintre (2,4 m d'ouverture) ; ses deux faces, et les culées
        ps0_, ps1_, pf_ = LAC_PONT; pm_ = (ps0_ + ps1_) / 2; pr_ = (ps1_ - ps0_) / 2; z_sp_ = LAC_Z + 0.7
        p_esc_ = next(p_ for p_ in PATHS if p_['name'] == 'Allee s2-g4')
        S_e_ = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(p_esc_['pts'][:, 0]), np.diff(p_esc_['pts'][:, 1])))])
        def h_esc_(s_): return float(np.interp(s_, S_e_, p_esc_['h']))
        NP_ = 16; arc_ = [(pm_ - pr_ * math.cos(math.pi * j / NP_), z_sp_ + pr_ * SX * math.sin(math.pi * j / NP_)) for j in range(NP_ + 1)]
        def P3_(s_, o_, z_): x_, y_ = lac_pt(s_, o_); return (wx(x_), wy(y_), z_)
        for sg_ in (1, -1):                                               # les deux faces (côté bassin, côté canal) : de l'arche jusque sous les marches
            o_in_, o_out_ = sg_ * 4.2, sg_ * (pf_ + 0.1); vs, fs = [], []
            for j, (s_, z_) in enumerate(arc_):
                zt_ = h_esc_(s_) - 0.25
                vs += [P3_(s_, o_in_, z_), P3_(s_, o_out_, z_), P3_(s_, o_out_, zt_), P3_(s_, o_in_, zt_)]
            for j in range(NP_):
                a_, b_ = 4 * j, 4 * (j + 1)
                for q_ in range(4): fs.append((a_ + q_, b_ + q_, b_ + (q_ + 1) % 4, a_ + (q_ + 1) % 4))
            B_MARB._add(vs, fs)
            for (s_, z_) in (arc_[0], arc_[-1]):                          # les impostes, d'où part l'arche
                x_, y_ = lac_pt(s_, sg_ * (pf_ + 0.1)); B_MARB.box(x_, y_, 1.8, 0.7, z_ - 0.2, z_, ang_esc_)
            x_, y_ = lac_pt(pm_, sg_ * (pf_ + 0.2)); B_MARB.box(x_, y_, 1.4, 0.6, z_sp_ + pr_ * SX - 0.35, z_sp_ + pr_ * SX + 0.35, ang_esc_)      # la clé
        vs = [P3_(s_, o_, z_) for (s_, z_) in arc_ for o_ in (-pf_ - 0.1, pf_ + 0.1)]                   # le dessous de l'arche
        B_NICHE._add(vs, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(NP_)])
        for (sa_, sb_) in ((ps0_ - 1.6, ps0_), (ps1_, ps1_ + 1.6)):        # les culées, de l'eau jusque sous les marches
            x_, y_ = lac_pt((sa_ + sb_) / 2, 0.0); B_MARB.box(x_, y_, sb_ - sa_, 2 * pf_ + 0.2, LAC_Z - 1.2, min(h_esc_(sa_), h_esc_(sb_)) - 0.25, ang_esc_)
        vs = [P3_(s_, o_, LAC_Z) for (s_, o_) in ((ps0_, pf_ + 0.3), (ps1_, pf_ + 0.3), (ps1_, -pf_ - 0.6), (ps0_, -pf_ - 0.6))]
        add_mesh("Le grand bassin d Elyra : l eau sous le pont", vs, [(0, 1, 2, 3)], M['eau'], C_EAU)
        # LE CANAL : du pont jusqu'au bord de la voûte de la grotte, entre deux murs de marbre ; puis l'eau passe par-dessus et tombe en rideau devant la grotte
        ribbon("Le grand bassin d Elyra : le canal", LAC_CANAL, 11, lambda x, y: LAC_Z, M['eau'], C_EAU, step=1.0, lift=0.0)
        for (xa_, ya_), (xb_, yb_) in zip(LAC_CANAL[:-1], LAC_CANAL[1:]):
            L_ = math.hypot(xb_ - xa_, yb_ - ya_); ang_ = math.atan2(yb_ - ya_, xb_ - xa_); nx_, ny_ = -(yb_ - ya_) / L_, (xb_ - xa_) / L_
            for sg_ in (-1, 1):
                ex_, ey_ = (xa_ + xb_) / 2 + nx_ * 6.1 * sg_, (ya_ + yb_) / 2 + ny_ * 6.1 * sg_
                haut_ = max(LAC_Z + 0.55, max(h1(xa_ + (xb_ - xa_) * t_ + nx_ * 8.0 * sg_, ya_ + (yb_ - ya_) * t_ + ny_ * 8.0 * sg_) for t_ in (0.0, 0.5, 1.0)) + 0.25)
                B_MARB.box(ex_, ey_, L_ + 1.2, 1.2, LAC_Z - 1.2, haut_, ang_)
        xl_, yl_ = LAC_CANAL[-1]; dxl_, dyl_ = xl_ - LAC_CANAL[-2][0], yl_ - LAC_CANAL[-2][1]; Ll_ = math.hypot(dxl_, dyl_); dxl_, dyl_ = dxl_ / Ll_, dyl_ / Ll_
        nxl_, nyl_ = -dyl_, dxl_
        def C3_(u_, v_, z_): return (wx(xl_ + dxl_ * u_ + nxl_ * v_), wy(yl_ + dyl_ * u_ + nyl_ * v_), z_)
        B_MARB.box(xl_ + dxl_ * 0.2, yl_ + dyl_ * 0.2, 11.0, 1.2, LAC_Z - 1.6, LAC_Z - 0.1, math.atan2(nyl_, nxl_))       # le seuil de pierre, d'où l'eau tombe
        add_mesh("Le grand bassin d Elyra : la chute par-dessus la grotte",
                 [C3_(0.0, -5.5, LAC_Z), C3_(0.0, 5.5, LAC_Z), C3_(1.6, 5.7, LAC_Z - 0.5), C3_(1.6, -5.7, LAC_Z - 0.5),
                  C3_(5.0, 6.6, -0.45), C3_(5.0, -6.6, -0.45)], [(0, 1, 2, 3), (3, 2, 4, 5)], M['eau'], C_EAU)
        # LA CASCADE DE LA FALAISE : elle sort d'une bouche noire, haut dans la falaise, et glisse le long de la roche jusque dans le bassin
        (fxa_, fya_), (fxb_, fyb_) = LAC_FALAISE; Lf_ = math.hypot(fxb_ - fxa_, fyb_ - fya_); ef_ = ((fxb_ - fxa_) / Lf_, (fyb_ - fya_) / Lf_); rf_ = (ef_[1], -ef_[0])
        if rf_[1] < 0: rf_ = (-rf_[0], -rf_[1])                          # rf_ : vers la roche (le sud)
        xf_ = 200.0; tf_ = (xf_ - fxa_) / (fxb_ - fxa_); yf_ = fya_ + (fyb_ - fya_) * tf_
        z_bouche_ = LAC_Z + 17.0
        d_b_ = next(d_ for d_ in np.arange(2.0, 60.0, 0.5) if hz(xf_ + rf_[0] * d_, yf_ + rf_[1] * d_) >= z_bouche_)
        xb_c_, yb_c_ = xf_ + rf_[0] * d_b_, yf_ + rf_[1] * d_b_; ang_f_ = math.atan2(ef_[1], ef_[0]); RBF_, HBF_ = 6.0, 2.8
        box("Le grand bassin d Elyra : le noir de la bouche de la cascade", xb_c_ + rf_[0] * 7.0, yb_c_ + rf_[1] * 7.0, 2 * RBF_ + 2.0, 12.0, z_bouche_ - 0.3, z_bouche_ + HBF_ + 0.4, ang_f_, M['noir'], C_TER)
        ot_ = bpy.data.objects['Terrain']; bm_ = bmesh.new(); bm_.from_mesh(ot_.data); sup_ = []      # la falaise percée devant le noir
        for f_ in bm_.faces:
            c_ = f_.calc_center_median(); x_, y_ = c_.x / SX + CX, CY - c_.y / SX; u_ = (x_ - xb_c_) * ef_[0] + (y_ - yb_c_) * ef_[1]; v_ = (x_ - xb_c_) * rf_[0] + (y_ - yb_c_) * rf_[1]
            if abs(u_) < RBF_ + 0.5 and -3.0 < v_ < 7.5 and z_bouche_ + 0.1 < c_.z < z_bouche_ + HBF_ + 0.3: sup_.append(f_)
        bmesh.ops.delete(bm_, geom=sup_, context='FACES_ONLY'); bm_.to_mesh(ot_.data); bm_.free()
        B_PAR = Batch("Le grand bassin d Elyra : la bouche de la cascade (roche)", M['paroi'], C_TER); rpl_ = random.Random(97)
        def F2_(u_, v_): return xb_c_ + ef_[0] * u_ + rf_[0] * v_, yb_c_ + ef_[1] * u_ + rf_[1] * v_
        for k_ in range(9):                                               # l'arche de la bouche : des blocs de roche en demi-ovale
            a_ = math.pi * k_ / 8; x_, y_ = F2_((RBF_ + 1.4) * math.cos(a_), rpl_.uniform(-0.5, 0.8)); z_ = z_bouche_ + (HBF_ - RBF_ * SX) * (1.0 if 0 < k_ < 8 else 0.3) + (RBF_ + 1.4) * SX * math.sin(a_) * 1.05
            r_ = rpl_.uniform(2.2, 3.2); B_PAR.cyl(x_, y_, r_, z_ - r_ * SX * 1.1, z_ + r_ * SX, 7, r_top=r_ * rpl_.uniform(0.6, 0.9))
        for sg_ in (-1, 1):
            for k_ in range(3):
                x_, y_ = F2_(sg_ * (RBF_ + 1.6), rpl_.uniform(-0.4, 0.4)); r_ = rpl_.uniform(2.4, 3.0); B_PAR.cyl(x_, y_, r_, z_bouche_ - 0.9 + k_ * 0.9, z_bouche_ + 0.1 + k_ * 0.9, 7, r_top=r_ * 0.8)
        x_, y_ = F2_(0.0, 1.5); B_PAR.box(x_, y_, 2 * RBF_ + 1.0, 4.0, z_bouche_ - 1.2, z_bouche_ + 0.05, ang_f_)          # le seuil, sous l'eau qui sort
        ribbon("Le grand bassin d Elyra : l eau qui sort de la bouche", [F2_(0.0, 7.0), F2_(0.0, -0.5)], 2 * RBF_ - 1.0, lambda x, y: z_bouche_ + 0.12, M['eau'], C_EAU, step=1.0, lift=0.0)
        def z_casc_(x, y): return max(min(hz(x, y) + 0.7, z_bouche_ + 0.12), LAC_Z + 0.03)
        ribbon("Le grand bassin d Elyra : la cascade de la falaise", [F2_(0.0, -0.5), (xf_ - rf_[0] * 3.0, yf_ - rf_[1] * 3.0)], 2 * RBF_ - 1.0, z_casc_, M['eau'], C_EAU, step=0.5, lift=0.0)
        print("le grand bassin d Elyra : l eau a", LAC_Z, "m ;", n_lac_, "; la cascade de la falaise tombe de", round(z_bouche_, 1), "m (", round(d_b_, 1), "unites dans la roche )")
    # LA TOUR DE L'EAU — Romain, 11 décembre, 17 h 48, à la voix : « les alcôves… sur le côté droit… Et là, pour faire joli, une tour ou un bâtiment qui vient du
    # bas, de là où il y a l'eau, jusqu'en quasiment en haut… ça comblerait tout le mur. » Contre le mur nord de la terrasse ouest du temple (y = 518), au-dessus du
    # canal qui entre dans la grotte : un haut bâtiment étroit de cinq étages (6 m de large) qui part du quai et de l'eau, et une tour ronde à dôme, les pieds dans
    # le canal ; leur toit juste sous la terrasse (la tour ronde la dépasse un peu, avec son dôme).
    TOUR_EAU = not RECUL_PALAIS          # (12 décembre, 13 h 07 : « l'horrible bâtiment que tu m'as fait sur le côté… il faut l'enlever »)
    if TOUR_EAU:
        # (mesuré sur l'image des combats : à l'est de x = 271, tout ce qui dépasse 19,25 m s'y voit, dans le coin en bas à droite ; d'abord une aile plus basse ;
        # puis Romain accepte que ce bord change : le bâtiment entier, de x = 252 à 283, monte jusqu'à 21,4 m)
        ty0_, ty1_ = 507.0, 516.9; zbas_ = -1.6; ztop_ = 21.4          # (pas dans le mur : la salle des golems est derrière)
        def fen_(x, y, nx, ny, z0, w, h):                                 # une fenêtre en plein cintre : le noir, et l'appui de marbre (w, h en mètres)
            ang_ = math.atan2(ny, nx) + math.pi / 2; ux_, uy_ = -ny, nx; wu_ = w / SX; r_ = w / 2
            B_NICHE.box(x + nx * 0.2, y + ny * 0.2, wu_, 0.4, z0, z0 + h - r_, ang_)
            vs = [(wx(x + nx * 0.41), wy(y + ny * 0.41), z0 + h - r_)] + [(wx(x + nx * 0.41 + ux_ * wu_ / 2 * math.cos(math.pi * j / 8)), wy(y + ny * 0.41 + uy_ * wu_ / 2 * math.cos(math.pi * j / 8)),
                                                                            z0 + h - r_ + r_ * math.sin(math.pi * j / 8)) for j in range(9)]
            B_NICHE._add(vs, [(0, j + 1, j + 2) for j in range(8)])
            B_MARB.box(x + nx * 0.35, y + ny * 0.35, wu_ + 0.9, 0.7, z0 - 0.16, z0, ang_)
            B_MARB.box(x + nx * 0.3, y + ny * 0.3, wu_ + 1.3, 0.6, z0 + h - 0.02, z0 + h + 0.22, ang_)          # le petit fronton plat au-dessus
        n_fen_ = 0
        # (vers 18 h, à la voix : Romain accepte que le bord droit de l'image des combats change pour la falaise, la cascade et la tour : plus d'aile basse)
        for (nom_, xa_, xb_, zh_, etages_, xfs_) in (("le batiment", 252.0, 283.0, ztop_, (2.2, 6.0, 9.8, 13.6, 17.4), (256.5, 264.0, 271.5, 279.0)),):
            rect("La tour de l eau : " + nom_, xa_, ty0_, xb_, ty1_, zbas_, zh_, M['bat'], C_BAT)
            B_MARB.rect(xa_ - 0.6, ty0_ - 0.6, xb_ + 0.6, ty1_, zbas_, 2.2)                     # le socle, dans l'eau et sur le quai
            for zb_ in etages_[1:]: B_MARB.rect(xa_ - 0.4, ty0_ - 0.4, xb_ + 0.4, ty1_, zb_ - 0.15, zb_ + 0.15)      # les bandeaux des étages
            B_MARB.rect(xa_ - 1.0, ty0_ - 1.0, xb_ + 1.0, ty1_, zh_, zh_ + 0.5)      # la corniche
            roof_balustrade(xa_ - 0.6, ty0_ - 0.6, xb_ + 0.6, ty1_ - 0.2, zh_ + 0.5)
            for k_, zb_ in enumerate(etages_):
                for xf_ in xfs_:
                    if k_ == 0 and xf_ == xfs_[-1]: continue                  # (la porte, sur le quai)
                    fen_(xf_, ty0_, 0.0, -1.0, zb_ + 0.8, 0.9, 2.2 if zb_ < 17.0 else 2.0); n_fen_ += 1
        porte(279.0, ty0_, 0.0, -1.0, 0.6, larg=4.6, haut=2.3)
        # la tour ronde, les pieds dans le canal
        rcx_, rcy_, rr_ = 247.0, 510.5, 5.6; zrt_ = 23.2
        cyl("La tour de l eau : la tour ronde", rcx_, rcy_, rr_, zbas_, zrt_, 16, material=M['bat'], collection=C_BAT)
        B_MARB.cyl(rcx_, rcy_, rr_ + 0.6, zbas_, 1.2, 16)
        for zb_ in (6.0, 9.8, 13.6, 17.4): B_MARB.cyl(rcx_, rcy_, rr_ + 0.4, zb_ - 0.15, zb_ + 0.15, 16)
        B_MARB.cyl(rcx_, rcy_, rr_ + 1.0, zrt_, zrt_ + 0.45, 16); dome_on(rcx_, rcy_, rr_, zrt_ + 0.45)
        for zb_ in (2.2, 6.0, 9.8, 13.6, 17.4):
            for a_ in (-2.36, -1.75):                                     # deux fenêtres par étage, vers le nord-ouest (le canal, la grotte) et vers le nord
                nx_, ny_ = math.cos(a_), math.sin(a_); fen_(rcx_ + nx_ * rr_, rcy_ + ny_ * rr_, nx_, ny_, zb_ + 1.0, 0.7, 1.8); n_fen_ += 1
        # la porte sur l'eau : une grande arche noire au pied de la tour ronde, côté canal, et un perron de marbre
        fen_(rcx_ - rr_ * 0.82, rcy_ - rr_ * 0.57, -0.82, -0.57, -0.4, 1.4, 2.0)
        vu_t_ = [(x_, round(z_, 1)) for (x_, z_) in ((271.0, ztop_ + 1.4), (283.6, ztop_ + 1.4), (rcx_, zrt_ + 3.5)) for y_ in (506.0, 512.0, 517.0) if vu_combat(x_, y_, z_, 0.0)]
        print("la tour de l eau :", n_fen_, "fenetres ; vue sur l image des combats :", vu_t_)
    if ARCADES_MAISON101:                                                 # SOUS LA PETITE MAISON (à l'est de la voie sacrée) : un mur à arcades, sous son portique
        B_MARB.rect(441.6, 380.0, 447.5, 432.0, 4.3, 8.85)               # (vers 18 h : « au moins une arcade de plus, voire 2 » : jusqu'à y = 380)
        def sol101_(t): return h1(435.0, 432.0 - 52.0 * t)
        n101_ = mur_arcades(441.6, 432.0, 441.6, 380.0, -1, 0, lambda t: 8.85, sol101_)
        print('sous la petite maison : un mur de', n101_, 'arches')
    for k_, sg_ in MAISON_COL.items():                                                   # la colonnade est-elle bien là où on l'avait prévue ?
        if MAISON_SGN.get(k_) != sg_: print('ATTENTION : maison', k_, 'colonnade', sg_, 'prevue', MAISON_SGN.get(k_))
    for k_, sg_ in MAISON_SGN.items():
        if sg_ and k_ not in MAISON_COL and LOTS[k_][3] == 'maison': print('ATTENTION : maison', k_, 'colonnade prevue', sg_, 'mais pas dessinee')
    for nom_b, cs_ in BAT_COTE.items():
        if BAT_COTE_PREVU.get(nom_b) != cs_: print('ATTENTION : batiment', nom_b, 'portique', cs_, 'prevu', BAT_COTE_PREVU.get(nom_b))
    # 3. du moulin à l'amphithéâtre : une allée de petits arbres et de buissons le long des allées du jardin, des buissons le long des ruisseaux
    def dans_zone(x, y): return JARDIN_ZONE[0] <= x <= JARDIN_ZONE[2] and JARDIN_ZONE[1] <= y <= JARDIN_ZONE[3]
    def petit_arbre(x, y):
        z = h1(x, y); B_JTRO.cyl(x, y, 0.55, z - 0.2, z + 1.5, 6); boule(B_PARB, x, y, z + 2.2, 0.95, 0.9); prendre(x, y, 4.0); nj['petits_arbres'] += 1
    def buisson(x, y, r=0.5):
        z = h1(x, y); boule(B_BUIS, x, y, z + r * 0.55, r, 0.8); prendre(x, y, r / SX + 0.8); nj['buissons'] += 1
    for a_ in JARDIN_ALLEES:
        P_ = a_['P']; S1 = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 1])))])
        for k_, s0 in enumerate(np.arange(4.0, S1[-1] - 3.0, 6.5)):
            x0_, y0_ = np.interp(s0, S1, P_[:, 0]), np.interp(s0, S1, P_[:, 1]); i_ = min(int(np.searchsorted(S1, s0)), len(P_) - 1); i0_ = max(i_ - 1, 0)
            tx_, ty_ = P_[i_, 0] - P_[i0_, 0], P_[i_, 1] - P_[i0_, 1]; tn_ = math.hypot(tx_, ty_) + 1e-9; nx_, ny_ = -ty_ / tn_, tx_ / tn_
            for cote in (-1, 1):
                if (k_ + (cote > 0)) % 2 == 0:                               # un petit arbre d'un côté, un buisson en face, et on alterne
                    x, y = x0_ + nx_ * 7.0 * cote, y0_ + ny_ * 7.0 * cote
                    if dans_zone(x, y) and not pris(x, y, 3.0) and PENTE1[int(round(y)), int(round(x))] < 0.16: petit_arbre(x, y)
                else:
                    x, y = x0_ + nx_ * 5.5 * cote, y0_ + ny_ * 5.5 * cote
                    if dans_zone(x, y) and not pris(x, y, 2.0) and PENTE1[int(round(y)), int(round(x))] < 0.16: buisson(x, y, 0.45)
    for S_ in D['streams']:
        P_ = resample(S_, 1.0); S1 = np.arange(len(P_), dtype=float)
        for s0 in np.arange(3.0, len(P_) - 3.0, 9.0):
            i_ = int(s0); x0_, y0_ = P_[i_]; tx_, ty_ = P_[i_ + 1] - P_[i_ - 1]; tn_ = math.hypot(tx_, ty_) + 1e-9; nx_, ny_ = -ty_ / tn_, tx_ / tn_
            for cote in (-1, 1):
                x, y = x0_ + nx_ * 7.0 * cote, y0_ + ny_ * 7.0 * cote
                if dans_zone(x, y) and not pris(x, y, 2.2) and PENTE1[int(round(y)), int(round(x))] < 0.15: buisson(x, y, 0.5)
    for j_, y in enumerate(np.arange(JARDIN_ZONE[1] + 6, JARDIN_ZONE[3] - 4, 11.0)):
        for x in np.arange(JARDIN_ZONE[0] + 6 + (j_ % 2) * 6.5, JARDIN_ZONE[2] - 4, 13.0):     # en quinconce, comme un verger
            if not pris(x, y, 4.5) and PENTE1[int(round(y)), int(round(x))] < 0.12 and ALLEE_D[int(round(y)), int(round(x))] > 8: petit_arbre(x, y)
    # où mettre les grands arbres repères : les endroits les plus dégagés, quartier par quartier (aide pour choisir JARDIN_REPERES)
    if os.environ.get('REPERES'):
        DL_ = ndi_.distance_transform_edt(~(VOCC | FOCC))
        for by_ in range(0, H1_, 110):
            for bx_ in range(0, W1_, 110):
                blk = DL_[by_:by_ + 110, bx_:bx_ + 110]
                if blk.size and blk.max() >= 9: j_, i_ = np.unravel_index(int(np.argmax(blk)), blk.shape); print('REPERE possible', bx_ + i_, by_ + j_, round(float(blk.max()), 1), round(h1(bx_ + i_, by_ + j_), 1))
    RJ_ = dict(zone=0, pris=0, pente=0, pentes=[]); RJ_['autre chemin'] = 0
    if TERRASSES_PARTOUT:
        # les fleurs des terrasses : des bandes parallèles au chemin, deux par terrasse (à 0,5 m et à 1,2 m de son bord côté chemin), chaque bande faite de deux
        # rangs de petits ronds en quinconce (un tous les 32 cm) ; une couleur par terrasse : la couleur suit la bande et le tronçon (deux terrasses voisines
        # n'ont jamais la même)
        for ip_, p_ in enumerate(TPATHS):
            P_ = np.asarray(p_['P'], float); SP_ = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 1])))]); W = p_['w']
            for cote in (-1, 1):
                for b in range(6):
                    for (off_, dec_) in ((2.4, 0.0), (3.5, 0.8), (6.0, 0.0), (7.1, 0.8)):
                        de_ = W / 2 + 3.0 + b * TER_PROF + off_
                        for k, s0 in enumerate(np.arange(0.8 + dec_, SP_[-1], 1.6)):
                            i_ = min(max(int(np.searchsorted(SP_, s0)) - 1, 0), len(P_) - 2); dx, dy = P_[i_ + 1] - P_[i_]; Ls_ = math.hypot(dx, dy) + 1e-9
                            t_ = (s0 - SP_[i_]) / Ls_; nx_, ny_ = -dy / Ls_ * cote, dx / Ls_ * cote
                            x, y = P_[i_, 0] + dx * t_ + nx_ * de_, P_[i_, 1] + dy * t_ + ny_ * de_
                            ix, iy = int(round(x)), int(round(y))
                            if not (0 <= ix < TFW and 0 <= iy < TFH) or not TOK[iy, ix] or TWF[iy, ix] < 0.95: continue
                            if TBP[iy, ix] != ip_ or TBC[iy, ix] != cote or TBAND[iy, ix] != b: continue
                            lab_ = TLAB[iy, ix]
                            if any(ter_id(x + dx / Ls_ * e_, y + dy / Ls_ * e_)[0] != lab_ for e_ in (-2.2, 2.2)): continue     # pas contre un muret en travers
                            if pris(x, y, 0.75): continue
                            rond(x, y, float(TFL[iy, ix]), b + 3 * int(TSEG[iy, ix]))
    def massif_coeur(x, y, w, d, z0, z1, a):           # sur une terrasse, le massif prend la couleur de la terrasse (une couleur par terrasse) ; ailleurs, jaune d'or
        tid_ = ter_id(x, y)[0] if TERRASSES_PARTOUT else 0
        (B_TMA[tid_ % len(B_TMA)] if tid_ else B_MASOR).box(x, y, w, d, z0, z1, a)
    # 5. les massifs fleuris : en rangées le long des chemins (3 rangées au plus), sur le plat libre ; un massif de 2,2 m sur 1,2 m tous les 3 m
    for p_ in PATHS:
        if not p_.get('regle') or p_.get('roche') or p_.get('venelle'): continue
        pts, W = p_['pts'], p_['w']
        S1 = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1])))]); L1 = S1[-1]
        for cote in (-1, 1):
            for rang in range(3):
                off = W / 2 + 7.5 + rang * 9.0
                for s0 in np.arange(8.0, L1 - 8.0, 15.0):
                    x0_, y0_ = np.interp(s0, S1, pts[:, 0]), np.interp(s0, S1, pts[:, 1]); i_ = min(int(np.searchsorted(S1, s0)), len(pts) - 1); i0_ = max(i_ - 1, 0)
                    tx_, ty_ = pts[i_, 0] - pts[i0_, 0], pts[i_, 1] - pts[i0_, 1]; tn_ = math.hypot(tx_, ty_) + 1e-9; tx_, ty_ = tx_ / tn_, ty_ / tn_
                    x, y = x0_ - ty_ * off * cote, y0_ + tx_ * off * cote
                    if dans_zone(x, y) or (TERRASSES_PARTOUT and ter_id(x, y)[0]): RJ_['zone'] += 1; continue
                    if pris_rect(x, y, math.atan2(ty_, tx_), 6.5, 4.0): RJ_['pris'] += 1; continue
                    if CHEM_D[int(round(y)), int(round(x))] < off - W / 2 - 3.0: RJ_['autre chemin'] += 1; continue          # plus près d'un autre chemin : ce n'est plus sa rangée
                    hs_ = [h1(x + u * tx_ - v * ty_, y + u * ty_ + v * tx_) for u in (-5.5, 0, 5.5) for v in (-3, 0, 3)]
                    if max(hs_) - min(hs_) > 0.45: RJ_['pente'] += 1; RJ_['pentes'].append(round(max(hs_) - min(hs_), 1)); continue
                    a_ = math.atan2(ty_, tx_); B_HAIE.box(x, y, 11.0, 6.0, min(hs_) - 0.12, max(hs_) + 0.2, a_); massif_coeur(x, y, 9.4, 4.4, min(hs_) - 0.12, max(hs_) + 0.26, a_); prendre_rect(x, y, math.atan2(ty_, tx_), 7.0, 4.5); nj['massifs'] += 1
    # 5 bis. le plat libre loin des chemins : des massifs sur un quadrillage fixe (tous les 3 m d'est en ouest, tous les 2 m du nord au sud), en long ou en
    #        travers selon le chemin le plus proche : vus de haut, ils s'alignent
    gcy_, gcx_ = np.gradient(np.minimum(CHEM_D, 200.0))
    for y in np.arange(36.0, H1_ - 36, 10.0):
        for x in np.arange(32.0, W1_ - 32, 15.0):
            ix, iy = int(x), int(y)
            if dans_zone(x, y) or VOCC[iy, ix] or FOCC[iy, ix] or CHEM_D[iy, ix] < 12.0 or PENTE1[iy, ix] > 0.05 or (TERRASSES_PARTOUT and ter_id(x, y)[0]): continue
            a_ = 0.0 if abs(gcy_[iy, ix]) >= abs(gcx_[iy, ix]) else math.pi / 2          # le chemin le plus proche court plutôt d'est en ouest : massif en long
            if a_: x = x - 2.5                                                         # (en travers : 10 unités de large, sur le même quadrillage)
            ca_, sa_ = math.cos(a_), math.sin(a_)
            if pris_rect(x, y, a_, 6.5, 4.0): continue
            hs_ = [h1(x + u * ca_ - v * sa_, y + u * sa_ + v * ca_) for u in (-5.5, 0, 5.5) for v in (-3, 0, 3)]
            if max(hs_) - min(hs_) > 0.35: continue
            B_HAIE.box(x, y, 11.0, 6.0, min(hs_) - 0.12, max(hs_) + 0.2, a_); massif_coeur(x, y, 9.4, 4.4, min(hs_) - 0.12, max(hs_) + 0.26, a_)
            prendre_rect(x, y, a_, 8.0, 5.5); nj['massifs'] += 1; nj['massifs_loin'] = nj.get('massifs_loin', 0) + 1
    # 7. les pentes : des rangées de plantes qui suivent la pente (une courbe de niveau tous les 0,8 m de hauteur), comme des cultures en espalier ;
    #    pas sur le plat (les massifs), ni sur les murs (trop raide), ni dans le jardin du moulin (les arbres)
    from skimage import measure as skm_
    HL_ = ndi_.gaussian_filter(HZ1, 3.0); gyl_, gxl_ = np.gradient(HL_); PL_ = np.hypot(gxl_, gyl_)
    RANG_OK = ~VOCC & (PL_ > 0.03) & (PL_ < 0.16)
    if TERRASSES_PARTOUT: RANG_OK &= ~(TWF > 0.3)          # pas sur les terrasses
    nj['rangees'] = 0
    for lev in np.arange(math.floor(float(HL_.min())), float(HL_.max()), 1.2):
        for C_ in skm_.find_contours(HL_, lev):
            if len(C_) < 6: continue
            R_ = resample([(float(q[1]), float(q[0])) for q in C_], 3.0)
            ok_ = []
            for (x, y) in R_:
                ix, iy = int(round(x)), int(round(y))
                ok_.append(0 <= ix < W1_ and 0 <= iy < H1_ and bool(RANG_OK[iy, ix]) and not dans_zone(x, y) and not pris(x, y, 1.4))
            i = 0
            while i < len(ok_):
                if not ok_[i]: i += 1; continue
                j = i
                while j + 1 < len(ok_) and ok_[j + 1]: j += 1
                if j - i + 1 >= 6:                                         # une rangée fait au moins 3 m
                    for k in range(i, j + 1):
                        a0_, a1_ = R_[max(k - 1, i)], R_[min(k + 1, j)]; ang = math.atan2(a1_[1] - a0_[1], a1_[0] - a0_[0]); z = h1(*R_[k])
                        boule(B_BUIS, R_[k][0], R_[k][1], z + 0.12, 0.34, 0.8, fin=False); nj['rangees'] += 1
                    for k in range(i, j + 1): prendre(R_[k][0], R_[k][1], 1.5)
                i = j + 1
    # 7 bis. ESSAI (pas encore validé) — LES JARDINS SUSPENDUS. Romain, 11 décembre, à la voix : les zones vertes où il n'y a rien, « qu'est-ce qu'on fait
    #    là ? » ; Claude propose des jardins suspendus sur les pentes trop raides pour des terrasses ; Romain : « tu peux me montrer ce que ça pourrait donner ?
    #    tu peux faire un essai ? ». Seulement avec ESSAI_SUSPENDUS=1 (la maquette livrée n'en a pas). L'idée : sur les pentes raides libres (plus de 40°), des
    #    rangs de plantes retombantes qui suivent les courbes de niveau, tous les 50 cm de hauteur : un petit rebord vert, des tiges qui pendent dessous, et
    #    des fleurs dessus, une couleur par rang (en bandes, comme les terrasses).
    if os.environ.get('ESSAI_SUSPENDUS'):
        M['suspendu'] = mat('jardin suspendu : plantes retombantes (vert vif)', (0.26, 0.52, 0.18))
        B_SUSP = Batch('Jardins suspendus : plantes retombantes (ESSAI)', M['suspendu'], C_JAR)
        HS_ = ndi_.gaussian_filter(HZ1, 1.0); gys_, gxs_ = np.gradient(HS_); PS_ = np.hypot(gxs_, gys_)
        SUSP_OK = ~VOCC & ~FOCC & (PS_ > 0.17) & ~((OGX > 200) & (OGX < 470) & (OGY > 470)) & (MAIS_M == False if GRANDS_PARTERRES else True)
        if TERRASSES_PARTOUT: SUSP_OK &= ~(TWF > 0.5)
        nj['suspendus'] = 0
        for kl_, lev in enumerate(np.arange(math.floor(float(HS_.min())), float(HS_.max()), 0.5)):
            for C_ in skm_.find_contours(HS_, lev):
                if len(C_) < 4: continue
                R_ = resample([(float(q[1]), float(q[0])) for q in C_], 1.5)
                ok_ = [0 <= int(round(x)) < W1_ and 0 <= int(round(y)) < H1_ and bool(SUSP_OK[int(round(y)), int(round(x))]) for (x, y) in R_]
                i = 0
                while i < len(ok_):
                    if not ok_[i]: i += 1; continue
                    j = i
                    while j + 1 < len(ok_) and ok_[j + 1]: j += 1
                    if j - i + 1 >= 3:
                        Bf_ = B_TFL[kl_ % len(B_TFL)]
                        for k in range(i, j):
                            (xa, ya), (xb, yb) = R_[k], R_[k + 1]; xm, ym = (xa + xb) / 2, (ya + yb) / 2; ang = math.atan2(yb - ya, xb - xa)
                            ix, iy = int(round(xm)), int(round(ym)); gx_, gy_ = gxs_[iy, ix], gys_[iy, ix]; gn_ = math.hypot(gx_, gy_) + 1e-9
                            dx_, dy_ = -gx_ / gn_, -gy_ / gn_                                  # vers le bas de la pente
                            B_SUSP.box(xm, ym, math.hypot(xb - xa, yb - ya) + 0.2, 1.6, lev - 0.12, lev + 0.1, ang)          # le rebord vert
                            for t_ in (-0.4, 0.3):                                            # des tiges qui pendent
                                px_, py_ = xm + (xb - xa) * t_ + dx_ * 0.9, ym + (yb - ya) * t_ + dy_ * 0.9
                                B_SUSP.box(px_, py_, 0.5, 0.35, lev - 0.55 - 0.12 * (k % 3), lev - 0.05, ang)
                            if k % 2 == 0: Bf_.cyl(xm, ym, 0.55, lev + 0.06, lev + 0.24, 6, r_top=0.35)      # une fleur sur deux
                            nj['suspendus'] += 1
                    i = j + 1
    print('les jardins partout :', nj); RJ_['pentes'] = sorted(RJ_['pentes'])[::20]; print('massifs refuses :', RJ_)

# ---------- ville au loin (hors du quartier visité) : des boîtes, des dômes, des tours ----------
rng = random.Random(3); n = 0
# (11 décembre, la falaise du bassin : dans le coin sud-ouest, ce que faisait chaque case avant — 0 : rien, 1 : refusée pour la pente, 2 : une maison — pour tirer le
# hasard exactement comme avant : sinon toute la ville au loin d'après bouge, jusque sur le bord gauche de l'image des combats)
LOIN_VIEUX = {(105, 696): 2, (142, 696): 0, (179, 696): 0, (216, 696): 2, (253, 696): 0, (105, 729): 2, (142, 729): 0, (179, 729): 0, (216, 729): 2, (253, 729): 0,
              (105, 762): 2, (142, 762): 0, (179, 762): 2, (216, 762): 0, (253, 762): 0, (105, 795): 2, (142, 795): 0, (179, 795): 2, (216, 795): 0, (253, 795): 0,
              (105, 828): 2, (142, 828): 0, (179, 828): 0, (216, 828): 0, (253, 828): 0}
def loin_pose(x, y, w, d, a, lo, top, q):
    global n
    box(f'Loin {n:04d}', x, y, w, d, lo - 0.5, top, a, M['loin'], C_LOIN); n += 1
    if q < 0.32: B_LTOUR.cyl(x, y, 0.3 * min(w, d), top, top + 1.0, 10); B_LDOM.dome(x, y, 0.3 * min(w, d), top + 1.0, n=10, m=4)
    elif q < 0.42: B_LTOUR.cyl(x, y, 5, top, top + 7, 8); B_LDOM.cyl(x, y, 5.6, top + 7, top + 10, 8, r_top=0.3)
for gy in range(-228, 930, 33):
    for gx in range(-228, 910, 37):
        x = gx + rng.uniform(-9, 9); y = gy + rng.uniform(-8, 8)
        if 6 < x < 674 and 10 < y < 690: continue
        if LAC_ELYRA and (gx, gy) in LOIN_VIEUX:
            v_ = LOIN_VIEUX[(gx, gy)]
            if v_ == 0: continue
            w, d = rng.uniform(24, 34), rng.uniform(20, 28); a = rng.uniform(0, 3.14)
            if v_ == 1: continue
            ch_ = rng.choice([4.6, 5.4, 6.2, 7, 7.8, 9.5]); q = rng.random(); lo, hi = ground_minmax(x, y, w, d, a)
            if bool(cave_dedans(x, y)) and all(bool(cave_dedans(x + dx_, y + dy_)) for dx_ in (-14, 14) for dy_ in (-12, 12)) and hi - lo <= 6: loin_pose(x, y, w, d, a, lo, hi + ch_, q)
            continue
        if not bool(cave_dedans(x, y)) or (240 < x < 450 and y < 830): continue          # pas dans la roche, pas dans l'alcôve de l'arche (Romain, 3 h 07 – 3 h 17)
        if 255 < x < 435 and y < 760: continue          # Romain, 2 h 56 : « deux carrés posés dans l'entrée du temple, en plein milieu », « un autre carré un peu derrière, sur la gauche » : des boîtes de la ville au loin, dans le temple
        if mont_d(x, y) > 0 or mont_d(x, y + 22) > 0 or mont_d(x - 20, y + 10) > 0 or mont_d(x + 20, y + 10) > 0: continue      # plus de ville derrière le belvédère : la montagne
        if dist1(CANAL, x, y) < 26: continue
        w, d = rng.uniform(24, 34), rng.uniform(20, 28); a = rng.uniform(0, 3.14)
        lo, hi = ground_minmax(x, y, w, d, a)
        if hi - lo > 6: continue
        top = hi + rng.choice([4.6, 5.4, 6.2, 7, 7.8, 9.5]); q = rng.random()
        loin_pose(x, y, w, d, a, lo, top, q)
print('maisons au loin', n)

for b in Batch.ALL: b.flush()

# ---------- LE HANGAR DES GOLEMS SOUS LE PALAIS (refait, 11 décembre, 14 h 20 — Romain : « la salle est toute petite et il n'y a pas assez de golems, et il me
# faut vraiment le triple de ça. Et l'échelle aussi des golems : les gros, ils sont 10 fois plus hauts normalement ») : la salle prend tout le dessous du parvis
# et du temple (environ 30 m sur 39 m), son sol au niveau du marché (2,2 m), 18 m sous la voûte. Tout ce qui était plein là-dessous (le parvis, le socle du
# temple, les terrasses : des blocs qui descendaient jusqu'à -3 m) est découpé : leur dessus et leurs côtés extérieurs ne bougent pas. On arrive par le couloir
# sur un balcon de roche, à 10,4 m, puis un grand escalier descend au milieu de l'armée. Les golems d'Elyra en rangs, face à l'entrée, une allée au milieu :
# les petits devant, les gros derrière, les deux colosses (13 m) au fond.
if HANGAR_SOUS_PALAIS:
    (gcx_, gcy_), GA_, GB_ = GROTTE_C, GROTTE_A, GROTTE_B; zf_, HGH_ = GROTTE_SOL, GROTTE_H
    def bruit_(t, f):
        return 0.04 * math.sin(3 * t + 1.3 + 2 * f) + 0.03 * math.sin(7 * t + 0.5 + 3 * f) + 0.02 * math.sin(13 * t + 2.0 - 5 * f) + 0.012 * math.sin(23 * t + 4 * f)
    def sup_ell(t):                                                        # un rectangle aux coins très arrondis
        c_, s_ = math.cos(t), math.sin(t); return math.copysign(abs(c_) ** 0.5, c_), math.copysign(abs(s_) ** 0.5, s_)
    def gpt(t, f):
        u_, v_ = sup_ell(t); rr_ = math.cos(f) ** 0.35 * (1 + bruit_(t, f))
        zz_ = min(zf_ + HGH_ * math.sin(f) ** 0.7 * (1 + 0.5 * bruit_(t + 1.7, f)), zf_ + HGH_) if f > 0 else zf_
        x_, y_ = gcx_ + GA_ * rr_ * u_, gcy_ + GB_ * rr_ * v_
        x_ = min(max(x_, GROTTE_CUTS[0][0] + 1.0), GROTTE_CUTS[1][2] - 1.0); y_ = min(max(y_, GROTTE_CUTS[0][1] + 1.0), GROTTE_CUTS[0][3] - 1.0)          # la paroi reste dans ce qui est creusé
        if not GROTTE_CUTS[1][1] + 1.0 <= y_ <= GROTTE_CUTS[1][3] - 1.0: x_ = min(x_, GROTTE_CUTS[0][2] - 1.0)
        return x_, y_, zz_
    # où le couloir rencontre la paroi du sud (la paroi est irrégulière : on la cherche)
    y_paroi_ = max(gpt(2 * math.pi * i / 2000, (math.pi / 2) * j / 60)[1] for i in range(1000, 2000) for j in range(60)
                   if abs(gpt(2 * math.pi * i / 2000, (math.pi / 2) * j / 60)[0] - HG_X) < 4.0 and HG_Z < gpt(2 * math.pi * i / 2000, (math.pi / 2) * j / 60)[2] < HG_Z + 1.0)
    y_bout_ = y_paroi_ + 0.5                                              # (au ras du sol du couloir : plus haut, la paroi penche vers la salle)
    CUTS_ = [(C[0], C[1], zf_ - 0.6, C[2], C[3], GROTTE_TOIT) for C in GROTTE_CUTS] + [(HG_X - 13.0, HG_Y - (4.0 if RECUL_PALAIS else 0.0), HG_Z - 0.4, HG_X + 13.0, y_bout_ + 2.0, HG_Z + 6.5)]
    def moins_(B, C):
        """la boîte B moins la boîte C (x0, y0, z0, x1, y1, z1) : au plus six boîtes"""
        if B[3] <= C[0] or C[3] <= B[0] or B[4] <= C[1] or C[4] <= B[1] or B[5] <= C[2] or C[5] <= B[2]: return [B]
        out_ = []; x0, y0, z0, x1, y1, z1 = B
        if x0 < C[0]: out_.append((x0, y0, z0, C[0], y1, z1)); x0 = C[0]
        if x1 > C[3]: out_.append((C[3], y0, z0, x1, y1, z1)); x1 = C[3]
        if y0 < C[1]: out_.append((x0, y0, z0, x1, C[1], z1)); y0 = C[1]
        if y1 > C[4]: out_.append((x0, C[4], z0, x1, y1, z1)); y1 = C[4]
        if z0 < C[2]: out_.append((x0, y0, z0, x1, y1, C[2]))
        if z1 > C[5]: out_.append((x0, y0, C[5], x1, y1, z1))
        return out_
    n_blocs_ = 0; n_faces_ = 0; noms_blocs_ = []
    for ob_ in list(bpy.data.objects):
        if ob_.type != 'MESH' or ob_.name == 'Terrain' or ob_.name.startswith('Voute'): continue
        me_ = ob_.data; nv_ = len(me_.vertices)
        if nv_ == 0: continue
        co_ = np.empty(nv_ * 3); me_.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3); Mw_ = np.array(ob_.matrix_world); co_ = co_ @ Mw_[:3, :3].T + Mw_[:3, 3]
        px_ = co_[:, 0] / SX + CX; py_ = CY - co_[:, 1] / SX; pz_ = co_[:, 2]
        if not any(px_.max() > C[0] and px_.min() < C[3] and py_.max() > C[1] and py_.min() < C[4] and pz_.max() > C[2] and pz_.min() < C[5] for C in CUTS_): continue
        if nv_ == 8 and len(set(np.round(px_, 3))) == 2 and len(set(np.round(py_, 3))) == 2 and len(set(np.round(pz_, 3))) == 2:     # un bloc droit : découpé
            boites_ = [(px_.min(), py_.min(), pz_.min(), px_.max(), py_.max(), pz_.max())]
            for C in CUTS_: boites_ = [b2_ for b_ in boites_ for b2_ in moins_(b_, C)]
            mat_ = me_.materials[0] if len(me_.materials) else None; col_ = ob_.users_collection[0]; nom_ = ob_.name
            bpy.data.objects.remove(ob_, do_unlink=True)
            for k_, b_ in enumerate(boites_): rect(nom_ if k_ == 0 else f'{nom_} ({k_})', b_[0], b_[1], b_[3], b_[4], b_[2], b_[5], mat_, col_)
            n_blocs_ += 1; noms_blocs_.append(nom_)
        else:                                                              # le reste (des lots de petits morceaux) : ce qui est tout entier dedans est enlevé
            dedans_ = np.zeros(nv_, bool)
            for C in CUTS_: dedans_ |= (px_ > C[0] - 0.3) & (px_ < C[3] + 0.3) & (py_ > C[1] - 0.3) & (py_ < C[4] + 0.3) & (pz_ > C[2] - 0.1) & (pz_ < C[5] - 0.2)
            dedans_ &= np.array([dans_grotte(a_, b_) for a_, b_ in zip(px_, py_)]) | ((np.abs(px_ - HG_X) < 13.3) & (py_ < GROTTE_CUTS[0][1] + 12.0))
            if not dedans_.any(): continue
            bm_ = bmesh.new(); bm_.from_mesh(me_); bm_.verts.ensure_lookup_table()
            sup_ = [f_ for f_ in bm_.faces if all(dedans_[v_.index] for v_ in f_.verts)]
            if sup_: bmesh.ops.delete(bm_, geom=sup_, context='FACES'); n_faces_ += len(sup_)
            bm_.to_mesh(me_); bm_.free()
    C_GOL = bpy.data.collections.new('13 Hangar des golems (sous le palais)'); sc.collection.children.link(C_GOL)
    HB_ROC = Batch('Hangar des golems : roche (stalactites, balcon)', M['paroi'], C_GOL); HB_MAR = Batch('Hangar des golems : marbre (escalier, balustrades)', M['temple'], C_GOL)
    HB_SOL = Batch('Hangar des golems : sols', M['pave'], C_GOL)
    NT_, NP_ = 120, 18; vs_, fs_ = [], []
    for j in range(NP_):
        for i in range(NT_):
            x_, y_, z_ = gpt(2 * math.pi * i / NT_, (math.pi / 2) * j / NP_); vs_.append((wx(x_), wy(y_), z_))
    top_ = len(vs_); vs_.append((wx(gcx_), wy(gcy_), zf_ + HGH_))
    n_trou_ = 0
    for j in range(NP_ - 1):
        for i in range(NT_):
            a_, b_ = j * NT_ + i, j * NT_ + (i + 1) % NT_
            xm_, ym_, zm_ = gpt(2 * math.pi * (i + 0.5) / NT_, (math.pi / 2) * (j + 0.5) / NP_)
            if ym_ < gcy_ and abs(xm_ - HG_X) < 7.5 and HG_Z - 0.5 < zm_ < HG_Z + 4.4: n_trou_ += 1; continue           # là où arrive le couloir
            fs_.append((a_, b_, b_ + NT_, a_ + NT_))
    for i in range(NT_): fs_.append(((NP_ - 1) * NT_ + i, (NP_ - 1) * NT_ + (i + 1) % NT_, top_))
    add_mesh('Hangar des golems : la grotte (parois et voute)', vs_, fs_, M['paroi'], C_GOL, smooth=True)
    add_mesh('Hangar des golems : le sol', [(wx(gcx_), wy(gcy_), zf_)] + [vs_[i] for i in range(NT_)], [(0, 1 + i, 1 + (i + 1) % NT_) for i in range(NT_)], M['pave'], C_GOL)
    # le couloir : de la porte du palier 3 à la salle ; son bout s'évase derrière la paroi, pour qu'on ne voie pas de jour autour
    vs_, fs_ = [], []; NS_ = 16; y_a = HG_Y - 0.6; NL_ = int(y_bout_ - y_a) + 1
    for k in range(NL_):
        y_ = y_a + (y_bout_ - y_a) * k / (NL_ - 1); f_ = k / (NL_ - 1); ev_ = max(0.0, 1 - (y_bout_ - y_) / 5.0)
        w_ = 3.4 + 2.2 * f_ ** 1.5 + 7.0 * ev_ ** 2; h_ = 2.45 + 1.0 * f_ ** 1.5 + 2.6 * ev_ ** 2
        for q in range(NS_ + 1):
            a_ = math.pi * q / NS_; n_ = 1 + (0.07 * math.sin(5 * a_ + 0.7 * y_) if 0 < q < NS_ else 0)
            vs_.append((wx(HG_X - w_ * math.cos(a_) * n_), wy(y_), HG_Z + h_ * math.sin(a_) ** 0.45 * n_))
    for k in range(NL_ - 1):
        for q in range(NS_): a_, b_ = k * (NS_ + 1) + q, (k + 1) * (NS_ + 1) + q; fs_.append((a_, a_ + 1, b_ + 1, b_))
        a_, b_ = k * (NS_ + 1), (k + 1) * (NS_ + 1); fs_.append((a_, b_, b_ + NS_, a_ + NS_))          # le sol (aussi large que le couloir, même évasé)
    add_mesh('Hangar des golems : le couloir', vs_, fs_, M['paroi'], C_GOL, smooth=True)
    HB_SOL.rect(HG_X - 3.6, y_a, HG_X + 3.6, y_bout_, HG_Z - 0.3, HG_Z + 0.01)
    # le balcon de roche, contre la paroi du sud, et le grand escalier au milieu
    bx0_, bx1_, by1_ = gcx_ - 21.0, gcx_ + 21.0, y_paroi_ + 17.0
    HB_ROC.rect(bx0_, y_paroi_ - 6.0, bx1_, by1_, zf_ - 0.2, HG_Z - 0.3); HB_SOL.rect(bx0_, y_paroi_ - 6.0, bx1_, by1_, HG_Z - 0.3, HG_Z)
    rbl_ = random.Random(89)
    for k in range(10):                                                    # le dessous du balcon : des rochers, pas un mur droit
        x_ = bx0_ + (bx1_ - bx0_) * (k + 0.5) / 10; r_ = rbl_.uniform(3.0, 4.5); HB_ROC.cyl(x_, by1_ - 1.5 + rbl_.uniform(-0.6, 0.6), r_, zf_ - 0.2, HG_Z - rbl_.uniform(0.6, 2.5), 7, r_top=r_ * 0.6)
    ESC_W_ = 6.0; NE_ = int(round((HG_Z - zf_) / 0.16)); PE_ = 1.5
    for k in range(NE_):                                                   # 16 cm sur 30 cm, plein jusqu'au sol
        zt_ = HG_Z - (HG_Z - zf_) * (k + 1) / NE_; y0e_ = by1_ + k * PE_; HB_MAR.rect(gcx_ - ESC_W_, y0e_, gcx_ + ESC_W_, y0e_ + PE_, zf_ - 0.1, zt_)
    yesc_ = by1_ + NE_ * PE_
    def bal_(xa, ya, xb, yb, za, zb):                                      # une balustrade simple : main courante, socle, balustres, piliers aux bouts
        L_ = math.hypot(xb - xa, yb - ya); ang_ = math.atan2(yb - ya, xb - xa); n_ = max(1, int(L_ / 1.0))
        HB_MAR.pente((xa + xb) / 2, (ya + yb) / 2, L_, 1.0, za + 0.75, za + 0.88, zb + 0.75, zb + 0.88, ang_)
        HB_MAR.pente((xa + xb) / 2, (ya + yb) / 2, L_, 1.0, za - 0.05, za + 0.1, zb - 0.05, zb + 0.1, ang_)
        for k in range(n_):
            t_ = (k + 0.5) / n_; HB_MAR.cyl(xa + (xb - xa) * t_, ya + (yb - ya) * t_, 0.3, za + (zb - za) * t_ + 0.1, za + (zb - za) * t_ + 0.75, 6, r_top=0.2)
        for (x_, y_, z_) in ((xa, ya, za), (xb, yb, zb)): HB_MAR.box(x_, y_, 1.3, 1.3, z_ - 0.1, z_ + 1.0, ang_)
    zb_ = HG_Z + 0.05
    bal_(bx0_ + 0.6, by1_ - 0.6, gcx_ - ESC_W_ - 0.6, by1_ - 0.6, zb_, zb_); bal_(gcx_ + ESC_W_ + 0.6, by1_ - 0.6, bx1_ - 0.6, by1_ - 0.6, zb_, zb_)
    bal_(bx0_ + 0.6, y_paroi_ + 3.0, bx0_ + 0.6, by1_ - 0.6, zb_, zb_); bal_(bx1_ - 0.6, y_paroi_ + 3.0, bx1_ - 0.6, by1_ - 0.6, zb_, zb_)
    for sg_ in (-1, 1): bal_(gcx_ + sg_ * (ESC_W_ - 0.5), by1_, gcx_ + sg_ * (ESC_W_ - 0.5), yesc_, HG_Z + 0.05, zf_ + 0.1)
    # les golems d'Elyra (11 décembre, 18 h 05 et 18 h 07 — Romain : « tu t'étais trompé de modèle de golem… on les avait utilisés pour la phase 1 et 2 du
    # Pisteur de l'enquête 10 » ; « que tu mettes les grands de part et d'autre de l'escalier. Et plus on va au fond de la salle, plus c'est les petits. ») :
    # les neuf golems de Tripo du combat du Pisteur (prepare_golems.py), face à l'entrée ; les deux colosses de chaque côté de l'escalier, puis des rangs
    # de plus en plus petits jusqu'au fond (les rôdeurs). TAILLES_GOLEMS : leur hauteur ici, en mètres (le colosse reste huit fois plus haut qu'un rôdeur).
    # Chaque golem posé est vérifié point par point sous la voûte (VOUTE_ : la hauteur de la voûte au-dessus de chaque point du sol, 40 cm de marge) : ce
    # qui toucherait n'est pas posé.
    TAILLES_GOLEMS = {'colosse': 13.0, 'faucheur': 3.6, 'cuirasse': 3.2, 'javelot': 3.2, 'mortier': 2.9, 'porte-dalle': 2.7, 'belier': 2.1, 'reparateur': 1.9, 'rodeur': 1.45}
    RANGS_GOLEMS = [['colosse'], ['faucheur'], ['cuirasse', 'javelot'], ['mortier', 'porte-dalle'], ['belier', 'reparateur'], ['reparateur', 'rodeur'], ['rodeur'], ['rodeur'], ['rodeur']]
    GOLEMS_LIB = os.path.join(HERE, 'golems_maquette.blend'); n_g_ = {}; rg_ = random.Random(53)
    # la voûte : sa hauteur au-dessus de chaque case d'une unité du plan (la plus basse de la case et de ses voisines)
    VX0_, VY0_ = int(GROTTE_CUTS[0][0]) - 2, int(GROTTE_CUTS[0][1]) - 2; VNX_, VNY_ = int(GROTTE_CUTS[1][2]) + 3 - VX0_, int(GROTTE_CUTS[0][3]) + 3 - VY0_
    VOUTE_ = np.full((VNY_, VNX_), np.inf)
    for t_ in np.linspace(0, 2 * math.pi, 1800, endpoint=False):
        for f_ in np.linspace(0, math.pi / 2, 400):
            x_, y_, z_ = gpt(t_, f_); i_, j_ = int(x_ - VX0_), int(y_ - VY0_)
            if 0 <= i_ < VNX_ and 0 <= j_ < VNY_ and z_ < VOUTE_[j_, i_]: VOUTE_[j_, i_] = z_
    VOUTE_[np.isinf(VOUTE_)] = zf_ + HGH_
    from scipy import ndimage as ndi_g
    VOUTE_ = ndi_g.minimum_filter(VOUTE_, size=3) - 0.4
    # (hors de la salle : la voûte est au sol)
    tt_ = np.linspace(0, 2 * math.pi, 720, endpoint=False); bord_ = np.array([gpt(t_, 0.0)[:2] for t_ in tt_])
    JJ_, II_ = np.mgrid[0:VNY_, 0:VNX_]; PX_, PY_ = VX0_ + II_ + 0.5, VY0_ + JJ_ + 0.5
    ang_ = np.arctan2(PY_ - gcy_, PX_ - gcx_); rb_ = np.interp(ang_, np.arctan2(bord_[:, 1] - gcy_, bord_[:, 0] - gcx_)[np.argsort(np.arctan2(bord_[:, 1] - gcy_, bord_[:, 0] - gcx_))],
                                                    np.hypot(bord_[:, 0] - gcx_, bord_[:, 1] - gcy_)[np.argsort(np.arctan2(bord_[:, 1] - gcy_, bord_[:, 0] - gcx_))], period=2 * math.pi)
    VOUTE_[np.hypot(PX_ - gcx_, PY_ - gcy_) > rb_ - 1.5] = zf_
    def voute_(px, py):
        i_ = np.clip((px - VX0_).astype(int), 0, VNX_ - 1); j_ = np.clip((py - VY0_).astype(int), 0, VNY_ - 1); return VOUTE_[j_, i_]
    if os.path.exists(GOLEMS_LIB):
        with bpy.data.libraries.load(GOLEMS_LIB, link=False) as (src_, dst_): dst_.objects = [n for n in src_.objects if n.startswith('Golem ')]
        GM_ = {}; PTS_ = {}
        for o_ in dst_.objects:
            nm_ = o_.name[6:]; GM_[nm_] = o_.data; o_.data.materials.clear(); o_.data.materials.append(M['golemE']); bpy.data.objects.remove(o_, do_unlink=True)
            co_ = np.empty(len(GM_[nm_].vertices) * 3); GM_[nm_].vertices.foreach_get('co', co_); PTS_[nm_] = co_.reshape(-1, 3)[::2]
        def taille(nom):                                                   # l'échelle, la largeur et la profondeur (unités du plan)
            p_ = PTS_[nom]; k_ = TAILLES_GOLEMS[nom] / p_[:, 2].max()
            return k_, (p_[:, 0].max() - p_[:, 0].min()) * k_ / SX, (p_[:, 1].max() - p_[:, 1].min()) * k_ / SX
        def tient(nom, x, y, a):                                           # le golem posé là (tourné de a) est-il tout entier sous la voûte ?
            k_ = taille(nom)[0]; p_ = PTS_[nom] * k_; c_, s_ = math.cos(a), math.sin(a)
            X_ = c_ * p_[:, 0] - s_ * p_[:, 1]; Y_ = s_ * p_[:, 0] + c_ * p_[:, 1]
            return bool(np.all(zf_ + p_[:, 2] < voute_(x + X_ / SX, y - Y_ / SX)))
        def poser(nom, x, y, a):
            k_ = taille(nom)[0]; o_ = bpy.data.objects.new(f'Golem d Elyra endormi : {nom}', GM_[nom]); C_GOL.objects.link(o_)
            o_.location = (wx(x), wy(y), zf_); o_.scale = (k_, k_, k_); o_.rotation_euler = (0, 0, a); n_g_[nom] = n_g_.get(nom, 0) + 1
        y_ = by1_ + 4.0; RANGS_POSES_ = []
        for noms_ in RANGS_GOLEMS:
            d_ = max(taille(n_)[2] for n_ in noms_); allee_ = 8.5 if y_ < yesc_ + 2 else 6.0
            for essai_ in range(40):                                       # le rang recule tant que son premier golem touche la voûte
                if tient(noms_[0], gcx_ + allee_ + taille(noms_[0])[1] / 2, y_ + taille(noms_[0])[2] / 2, 0.0): break
                y_ += 1.0
            for sg_ in (-1, 1):
                xa_ = allee_; q_ = 0
                while True:
                    nom_ = noms_[q_ % len(noms_)]; k_, l_, dn_ = taille(nom_); x_ = gcx_ + sg_ * (xa_ + l_ / 2); yy_ = y_ + dn_ / 2 + rg_.uniform(-0.3, 0.3)
                    a_ = math.radians(rg_.uniform(-3, 3))
                    if not tient(nom_, x_, yy_, a_): break
                    poser(nom_, x_, yy_, a_); xa_ += l_ + (0.5 if l_ < 10 else 1.0); q_ += 1
            y_ += d_ + 1.6; RANGS_POSES_.append((noms_, round(float(y_ - d_ - 1.6), 1), round(float(d_), 1), sum(n_g_.values())))
    rs_ = random.Random(61); n_st_ = 0
    for k in range(300):                                                   # des stalactites, assez haut pour les colosses
        if n_st_ >= 46: break
        t_ = rs_.uniform(0, 2 * math.pi); f_ = rs_.uniform(0.5, 1.45); x_, y_, zt_ = gpt(t_, f_); l_ = rs_.uniform(0.8, 2.4)
        if zt_ - l_ < zf_ + 15.0: continue
        HB_ROC.cyl(x_, y_, 0.05, zt_ - l_, zt_ + 0.6, 6, r_top=rs_.uniform(1.0, 2.0)); n_st_ += 1
    for b_ in (HB_ROC, HB_MAR, HB_SOL): b_.flush()
    if os.environ.get('DBG_VOUTE'): np.save(os.environ['DBG_VOUTE'], VOUTE_); print('VOUTE_ grille', VX0_, VY0_, VOUTE_.shape)
    if os.path.exists(GOLEMS_LIB): print('les rangs de golems (noms, y du devant, profondeur, total) :', RANGS_POSES_, '; le fond de la salle a y', round(gcy_ + GB_, 1))
    print('le hangar des golems sous le palais : la salle de', round((GROTTE_CUTS[1][2] - GROTTE_CUTS[0][0]) * SX, 1), 'm sur', round((GROTTE_CUTS[0][3] - GROTTE_CUTS[0][1]) * SX, 1),
          'm,', HGH_, 'm de haut ;', n_blocs_, 'blocs decoupes', sorted(set(noms_blocs_))[:12], ';', n_faces_, 'faces enlevees ;', n_trou_, 'carreaux ouverts pour le couloir (paroi a y',
          round(y_paroi_, 1), ') ; escalier de', NE_, 'marches ; golems :', sum(n_g_.values()), n_g_)

# ---------- LE PLAFOND PLUS BAS — Romain, 11 décembre, 11 h 54 : « j'aimerais aussi que tu me baisses le plafond, qu'il soit beaucoup plus bas, qu'on ait
# vraiment l'impression que le plafond soit beaucoup plus proche, et les cristaux, ils sont presque au niveau des bâtiments. Fais bien attention à ce
# qu'aucun cristal ne soit rentré à l'intérieur d'un bâtiment. » Le plafond (la voûte) suit maintenant la ville : on mesure la hauteur de tout ce qui est
# posé (bâtiments, dômes, toits, arbres, ponts, ville au loin ; pas la roche des parois ni de la montagne, qui montent jusqu'à lui), sur une grille de 4 m ;
# le plafond passe 9 m au-dessus de cette hauteur lissée, jamais à moins de 5 m de ce qui est dessous, jamais plus haut qu'avant. Les cristaux du plafond
# pendent jusqu'à 1,5 m au-dessus de ce qui est dessous (dans tout leur rayon) : aucun n'entre dans un bâtiment. Les grands piliers vont jusqu'au nouveau
# plafond.
PLAFOND_BAS = True
if PLAFOND_BAS:
    from scipy import ndimage as ndi_c
    PB_N, PB_S, PB_0 = 136, 4.0, -272.0                                 # la grille : 136 x 136 cases de 4 m, de -272 m à +272 m
    HM_ = np.full((PB_N, PB_N), -1e9)
    def pb_ij(X, Y): return np.clip(((X - PB_0) / PB_S).astype(int), 0, PB_N - 1), np.clip(((Y - PB_0) / PB_S).astype(int), 0, PB_N - 1)
    for ob_ in bpy.data.objects:
        if ob_.type != 'MESH' or any(c_.name.startswith('07') for c_ in ob_.users_collection): continue
        if ob_.name.startswith(('Pilier de la voute', "L'arche du fond", 'Terrain', 'Cristal geant du plafond')): continue
        me_ = ob_.data; nvx_ = len(me_.vertices)
        if not nvx_: continue
        co_ = np.empty(nvx_ * 3); me_.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3)
        M_ = np.array(ob_.matrix_world); co_ = co_ @ M_[:3, :3].T + M_[:3, 3]
        i_, j_ = pb_ij(co_[:, 0], co_[:, 1]); np.maximum.at(HM_, (j_, i_), co_[:, 2])
    roc_ = (MONT_D > 0) | (CAVE_D > 0)                                   # le terrain, sauf la roche des parois et de la montagne
    i_, j_ = pb_ij(((GX - CX) * SX)[~roc_], (-(GY - CY) * SX)[~roc_]); np.maximum.at(HM_, (j_, i_), ZC[~roc_])
    HMD_ = ndi_c.maximum_filter(HM_, size=3)                              # ce qui est dessous, à 4 m près
    vide_ = HMD_ < -1e8
    HMS_ = ndi_c.gaussian_filter(np.where(vide_, 0.0, HMD_), 4.0) / np.maximum(ndi_c.gaussian_filter((~vide_).astype(float), 4.0), 1e-3)
    PXc_ = PB_0 + (np.arange(PB_N) + 0.5) * PB_S
    CEIL0_ = np.array([[ceil_z0(X, Y) for X in PXc_] for Y in PXc_])
    CEIL_ = np.maximum(HMS_ + 9.0, HMD_ + 5.0); CEIL_ = ndi_c.gaussian_filter(CEIL_, 1.0); CEIL_ = np.maximum(CEIL_, HMD_ + 5.0)
    # Romain, 11 décembre, 12 h 23 : « remonte un petit peu le plafond quand même. Mais laisse le côté vraiment irrégulier par certains endroits. L'idée,
    # c'est que du belvédère jusqu'au palais d'Elyra, on ait vraiment la vue dégagée. » → le plafond remonte de PB_PLUS en moyenne ; des bosses et des creux
    # en plus (PB_BOSSES), forts par endroits, presque rien ailleurs ; jamais à moins de 7 m de ce qui est dessous. Et LA VUE DU BELVÉDÈRE : de l'arrêt du
    # belvédère (b1, à hauteur d'yeux) jusqu'au haut de l'arche du fond derrière le temple, rien ne descend sous la ligne de vue (plus 2,5 m), dans un
    # couloir qui s'élargit (le temple, ses terrasses et un peu de chaque côté) ; sur les côtés du couloir, le plafond redescend doucement ; derrière l'arche,
    # il redescend vers le fond de la grotte.
    # Puis (12 h 39) : « remonte un petit peu le plafond pour que depuis le belvédère, on voie bien l'arche, qu'on voie bien le temple d'Elyra » → +2 m de plus
    # partout, et la ligne de vue vise 10 m au-dessus du haut de l'arche (au lieu de 2 m), dans un couloir plus large ; là, le plafond peut passer au-dessus
    # de l'ancien.
    PB_PLUS, PB_BOSSES = 7.0, 3.0
    rnd_ = np.random.RandomState(23)
    N1_ = ndi_c.gaussian_filter(rnd_.randn(PB_N, PB_N), 3.0); N1_ /= N1_.std()            # les bosses et les creux (une douzaine de mètres de large)
    N2_ = ndi_c.gaussian_filter(rnd_.randn(PB_N, PB_N), 7.0); N2_ /= N2_.std()            # où c'est très irrégulier, où c'est presque lisse
    CEIL_ = np.maximum(CEIL_ + PB_PLUS + PB_BOSSES * (0.25 + np.clip(N2_, 0.0, 1.5)) * N1_, HMD_ + 7.0)
    CEIL_ = np.where(vide_, CEIL0_, np.minimum(CEIL_, CEIL0_))
    VUE_E = (wx(SPX['b1'][0]), wy(SPX['b1'][1]), ZS['b1'] + 1.6)                         # l'œil, au belvédère
    VUE_T = (wx(TX), wy(ARCHE_P[0][1] - 15.0), z_cle + 10.0)                             # 10 m au-dessus du haut de l'arche du fond, derrière le temple
    VUE_L = math.hypot(VUE_T[0] - VUE_E[0], VUE_T[1] - VUE_E[1]); VUE_U = ((VUE_T[0] - VUE_E[0]) / VUE_L, (VUE_T[1] - VUE_E[1]) / VUE_L)
    VUE_P = (VUE_T[2] - VUE_E[2]) / VUE_L; VUE_TAN = math.tan(math.radians(13.0))
    def vue_sl(X, Y):                                                                    # le long de la vue, et de côté
        return (X - VUE_E[0]) * VUE_U[0] + (Y - VUE_E[1]) * VUE_U[1], abs(-(X - VUE_E[0]) * VUE_U[1] + (Y - VUE_E[1]) * VUE_U[0])
    GXc_, GYc_ = np.meshgrid(PXc_, PXc_); s_, l_ = vue_sl(GXc_, GYc_)
    def vue_req(s_, l_):                                                                 # la hauteur que le plafond doit avoir là pour ne pas cacher la vue
        r_ = VUE_E[2] + VUE_P * np.minimum(s_, VUE_L) + 3.0 - np.maximum(s_ - VUE_L, 0.0) * 1.0 - 0.35 * np.maximum(0.0, l_ - (4.0 + np.maximum(s_, 0.0) * VUE_TAN))
        return np.where(s_ > 0.0, r_, -1e9)
    REQ_ = vue_req(s_, l_)
    CEIL_ = np.where(vide_, CEIL_, np.maximum(np.minimum(CEIL_, CEIL0_), REQ_))
    def vue_min(X, Y, R):                                                                 # un cristal de rayon R ici : jusqu'où il peut descendre sans cacher la vue
        s, l = vue_sl(X, Y)
        if s < -R or s > VUE_L + R or l > 4.0 + max(s, 0.0) * VUE_TAN + R + 6.0: return -1e9
        return VUE_E[2] + VUE_P * min(max(s, 0.0), VUE_L) + 1.0
    def CEIL_F(X, Y):
        fi = min(max((X - PB_0) / PB_S - 0.5, 0.0), PB_N - 1.001); fj = min(max((Y - PB_0) / PB_S - 0.5, 0.0), PB_N - 1.001); i, j = int(fi), int(fj); u, v = fi - i, fj - j
        return float(CEIL_[j, i] * (1 - u) * (1 - v) + CEIL_[j, i + 1] * u * (1 - v) + CEIL_[j + 1, i] * (1 - u) * v + CEIL_[j + 1, i + 1] * u * v)
    def dessous_(X, Y, R):                                                # le plus haut de ce qui est dessous, dans un rond de R mètres
        i0, i1 = int((X - R - PB_0) / PB_S), int((X + R - PB_0) / PB_S) + 1; j0, j1 = int((Y - R - PB_0) / PB_S), int((Y + R - PB_0) / PB_S) + 1
        sub_ = HM_[max(0, j0):min(PB_N, j1 + 1), max(0, i0):min(PB_N, i1 + 1)]; return float(sub_.max()) if sub_.size else -1e9
    # les grands piliers jusqu'au nouveau plafond, les cristaux du plafond refaits (mêmes places, plus courts)
    for ob_ in [o_ for o_ in bpy.data.objects if o_.name.startswith(('Pilier de la voute', 'Cristal geant du plafond'))]: bpy.data.objects.remove(ob_, do_unlink=True)
    for i, (px, py, lit) in enumerate(D['pillars']): giant_pillar(f'Pilier de la voute {i+1}', px, py, lit, C_BAT)
    for i, (px, py) in enumerate(PIL_LOIN if 'PIL_LOIN' in globals() else []):
        if mont_d(px, py) <= 0 and bool(cave_dedans(px, py)): giant_pillar(f'Pilier de la voute au loin {i+1}', px, py, False, C_LOIN)
    n_cr_ = 0; n_cr_court_ = 0
    def cristal_bas(name, X, Y, q_):
        global n_cr_, n_cr_court_
        def place_(X_, Y_): return ceil_z(X_, Y_) - max(max(dessous_(X_, Y_, q_ * 0.45 + 4.0), -50.0) + 1.5, vue_min(X_, Y_, q_ * 0.45 + 4.0))
        libre_ = place_(X, Y)
        if libre_ < 4.0:                                                 # pas la place juste là (un bâtiment dessous) : le plus près, à 40 m au plus, où il y en a
            cands_ = [(math.hypot(dx_, dy_), X + dx_, Y + dy_) for dx_ in np.arange(-40, 41, 8.0) for dy_ in np.arange(-40, 41, 8.0)]
            for d_, X2, Y2 in sorted(cands_):
                if place_(X2, Y2) >= 4.0 and mont_d(340 + X2 / SX, 350 - Y2 / SX) <= 0 and bool(cave_dedans(340 + X2 / SX, 350 - Y2 / SX)): X, Y = X2, Y2; libre_ = place_(X, Y); n_cr_court_ += 1; break
            else: return
        cluster_down(name, X, Y, min(q_, libre_), C_VOUTE); n_cr_ += 1
    rngc = random.Random(11)
    if CRISTAUX_PLAFOND: cristal_bas('Cristal geant du plafond (centre)', -4.0, -6.0, 30.0)
    for k in range(34):
        X, Y = rngc.uniform(-120, 120), rngc.uniform(-120, 120); q_ = rngc.uniform(9, 20)
        if CRISTAUX_PLAFOND and mont_d(340 + X / SX, 350 - Y / SX) <= 0: cristal_bas('Cristal geant du plafond', X, Y, q_)
    # LES CRISTAUX DES DEUX PILIERS DE L'ARCHE (Romain, 11 décembre, 14 h 17 — à la place de la couronne de 13 h 49, qu'il n'a pas voulue) : « il faut que les
    # cristaux ils viennent du plafond… ils viennent se poser contre les gros piliers… des énormes cristaux, plus gros que la plupart des autres… pas de couronne…
    # juste des énormes cristaux posés sur les deux gros piliers, et qui débordent un peu, de façon naturelle ». Sur chaque pilier, une grappe qui sort de la roche
    # de la voûte et vient s'appuyer sur le haut du pilier (le chapiteau de roche : 4,8 m de rayon à 46 m) : trois très gros au milieu, d'autres qui débordent
    # par-dessus le bord et pendent un peu. Rien de ce qui se verrait sur l'image des combats (testé le long de chaque cristal : il est raccourci, ou enlevé).
    PILIERS_CRISTAUX = True
    if PILIERS_CRISTAUX:
        from mathutils import Quaternion
        def cristal_axe(name, A, B, r, mat_, coll, tour):
            """un cristal à six pans, de l'attache A (en haut, dans la roche) à la pointe B, en mètres : un prisme un peu effilé, puis la pointe"""
            d_ = Vector(B) - Vector(A); h_ = d_.length; vs_ = []; fs_ = []
            for (zz_, rr_) in ((0.0, r), (h_ * 0.7, r * 0.82)):
                for q in range(6): vs_.append((rr_ * math.cos(q * math.pi / 3), rr_ * math.sin(q * math.pi / 3), zz_))
            vs_.append((0.0, 0.0, h_))
            for q in range(6): fs_.append((q, (q + 1) % 6, 6 + (q + 1) % 6, 6 + q)); fs_.append((6 + q, 6 + (q + 1) % 6, 12))
            fs_.append(tuple(range(5, -1, -1)))
            me_ = bpy.data.meshes.new(name); me_.from_pydata(vs_, [], fs_); me_.update(); me_.materials.append(mat_)
            o_ = bpy.data.objects.new(name, me_); o_.location = A; o_.rotation_mode = 'QUATERNION'
            o_.rotation_quaternion = d_.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), tour); coll.objects.link(o_); return o_
        def vu_axe(A, B, r):
            for f_ in np.linspace(0.0, 1.0, 9):
                P_ = Vector(A) + (Vector(B) - Vector(A)) * f_
                if vu_combat(340 + P_.x / SX, 350 - P_.y / SX, P_.z, 0.02 + r * 0.004): return True
            return False
        rpc_ = random.Random(83); n_pc_ = [0, 0, 0]; CXP_ = [M['cx1'], M['cx2'], M['cx3']]
        for ip_, (px_, py_) in enumerate(ARCHE_P):
            sg_ = -1 if px_ < xc_arc else 1                                   # le côté du dehors (le pilier de l'ouest : vers l'ouest)
            # (rayon de la pointe autour du pilier, hauteur de la pointe, rayon de l'attache, rayon du cristal) ; l'angle : surtout du côté du temple
            GRAPPE_ = [(19, 46.5, 7, 3.2), (22, 45.5, 9, 2.8), (17, 47.0, 5, 3.4),
                       (27, 42.0, 13, 2.0), (29, 40.5, 15, 1.8), (26, 43.0, 12, 2.2), (30, 41.0, 16, 1.6), (28, 39.5, 14, 1.7),
                       (32, 42.5, 19, 1.1), (31, 43.5, 20, 1.0), (33, 41.5, 18, 1.2), (30, 44.0, 21, 0.9)]
            for k_, (rt_, zt_, ra_, r_) in enumerate(GRAPPE_):
                a_ = -math.pi / 2 + sg_ * (k_ * 2.399 % 4.2 - 1.75) + rpc_.uniform(-0.2, 0.2)     # de -100° à +140° autour de « vers le temple », plus vers le dehors
                ca_, sa_ = math.cos(a_), math.sin(a_); da_ = a_ + rpc_.uniform(-0.35, 0.35)
                A_ = (wx(px_ + math.cos(da_) * ra_), wy(py_ + math.sin(da_) * ra_), 0.0)
                A_ = (A_[0], A_[1], CEIL_F(A_[0], A_[1]) + 1.5)                     # 11 décembre, 17 h 43 (Romain) : « fais-les arriver jusqu'en haut, jusqu'au plafond »
                B_ = (wx(px_ + ca_ * rt_), wy(py_ + sa_ * rt_), zt_ + rpc_.uniform(-0.6, 0.6))
                for essai_ in range(5):
                    if not vu_axe(A_, B_, r_): break
                    B_ = tuple(A_[q] + (B_[q] - A_[q]) * 0.8 for q in range(3)); n_pc_[2] += 1
                else: n_pc_[1] += 1; continue
                cristal_axe("Cristaux des piliers de l'arche", A_, B_, r_, CXP_[(k_ + ip_) % 3], C_VOUTE, rpc_.uniform(0, 1.05)); n_pc_[0] += 1
        print("les cristaux des piliers de l'arche :", n_pc_[0], 'poses,', n_pc_[1], "enleves et", n_pc_[2], "fois raccourcis (ils se verraient sur l'image des combats)")
    print('les toits vegetalises :', NT_)
    print('le plafond plus bas :', round(float(CEIL_[~vide_].min()), 1), 'a', round(float(CEIL_[~vide_].max()), 1), 'm (avant : jusqu a 62) ; au-dessus du centre :',
          round(CEIL_F(0.0, 0.0), 1), 'm ;', n_cr_, 'cristaux du plafond, dont', n_cr_court_, 'deplaces (pas la place juste au-dessus d un batiment, ou dans la vue du belvedere)')
    print('la vue du belvedere : de', tuple(round(v, 1) for v in VUE_E), 'a', tuple(round(v, 1) for v in VUE_T), '; plafond au-dessus du temple :', round(CEIL_F(wx(TX), wy(690.0)), 1), 'm')

# ---------- voûte de la caverne ----------
nv = 60; vs = []; fs = []; rng = random.Random(5)
for j in range(nv + 1):
    for i in range(nv + 1):
        x = -420 + i * 14; y = -410 + j * 14
        d = math.hypot((x) / 300, (y) / 300)
        z = 62 - 34 * max(0, d - 0.55) ** 1.6 * 2.2 + 5 * math.sin(x * .031) * math.cos(y * .027) + rng.uniform(-1.5, 1.5)
        if PLAFOND_BAS: z = max(min(z, CEIL_F(x * 0.6, y * 0.6)), float(vue_req(*vue_sl(x * 0.6, y * 0.6)))) + rng.uniform(-0.8, 0.8)
        vs.append((x * 0.6, y * 0.6, z))
for j in range(nv):
    for i in range(nv):
        a = j * (nv + 1) + i; fs.append((a, a + 1, a + nv + 2, a + nv + 1))
add_mesh('Voute', vs, fs, M['voute'], C_VOUTE, smooth=True)

# ---------- LE RECUL, APPLIQUÉ (voir RECUL_PALAIS, en haut) : tout ce qui est au sud de la falaise recule de RECUL unités ----------
# Chaque objet est poussé vers le sud de recul_dy, de l'une de ces façons :
#   - le terrain, la voûte, l'eau, les allées et les escaliers : point par point (dans la bande, ils s'étirent) ;
#   - un bâtiment d'un seul tenant (un objet de moins de 70 unités de côté, dans les maisons, les grands bâtiments, la ville au loin) : d'un bloc,
#     du recul de son milieu ; ce qui est posé dessus ou contre lui (toits, fleurs, balustrades, portes, dômes…) bouge avec lui ;
#   - le reste, morceau par morceau (chaque forme séparée d'un lot) : d'un bloc, du recul de son milieu ; un morceau de plus de 4 unités (mur, rampe,
#     jardinière) qui est dans la bande s'étire point par point (pour rester le long de son chemin) ;
#   - les objets placés (cristaux, golems, roue du moulin) : leur place.
if RECUL_PALAIS:
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    from mathutils import Matrix
    ETIRES_COL_ = {'02 Eau', '10 Allees, escaliers, ponts'}; ETIRES_OBJ_ = {'Terrain', 'Voute'}; BLOCS_COL_ = {'03 Maisons', '04 Grands batiments', '06 Ville au loin'}
    DECOR_COL_ = {'05 Vegetation', '11 Colonnes, balustrades, domes', '12 Massifs et lanternes'}; DECOR_NOMS_ = ('Jardinieres', 'Jardins', 'Terrasses : ', 'Etals')
    n_r_ = dict(places=0, d_un_bloc=0, etires=0, batiments=0, par_morceaux=0, morceaux_lies=0, morceaux_etires=0)
    objs_ = []; EMP_ = []
    MT_X0, MT_X1 = 279.0, 492.0                                                   # la montagne (le plan d'après) : de la rive du canal au bout de l'escalier de l'est
    def mt_dans(x, y, m=1.5):
        """dans la montagne (le plan d'après), à m unités près de ses bords nord et sud"""
        return (x > MT_X0) & (x < MT_X1) & (y > np.interp(x, _RB_X, _RB_N) + m) & (y < np.interp(x, _RB_X, _RB_S) + RECUL - m)
    n_r_['enleves_de_la_montagne'] = 0
    for ob_ in list(bpy.data.objects):
        if ob_.type != 'MESH': continue
        cols_ = {c_.name for c_ in ob_.users_collection}
        if tuple(ob_.location) != (0.0, 0.0, 0.0) or tuple(ob_.rotation_euler) != (0.0, 0.0, 0.0) or tuple(ob_.scale) != (1.0, 1.0, 1.0) or ob_.data.users > 1:
            L_ = ob_.location; d_ = float(recul_dy(L_.x / SX + CX, CY - L_.y / SX))      # (matrix_world n'est pas encore à jour ici)
            if d_ > 0: ob_.location.y -= d_ * SX; ob_.location.z -= d_ * KZ; n_r_['places'] += 1
            continue
        me_ = ob_.data; nv_ = len(me_.vertices)
        if nv_ == 0: continue
        co_ = np.empty(nv_ * 3); me_.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3)
        px_, py_ = co_[:, 0] / SX + CX, CY - co_[:, 1] / SX; d_ = recul_dy(px_, py_)
        if d_.max() <= 1e-9: continue
        bat_ = bool(cols_ & BLOCS_COL_) and px_.max() - px_.min() <= 70 and py_.max() - py_.min() <= 70
        objs_.append((ob_, cols_, co_, px_, py_, d_, bat_))
        if bat_: EMP_.append((px_.min(), py_.min(), px_.max(), py_.max(), float(recul_dy((px_.min() + px_.max()) / 2, (py_.min() + py_.max()) / 2))))
    def emprise_dy_(cx, cy):
        """le recul du plus petit bâtiment d'un seul tenant qui contient ces points (à 1,5 unité près) ; nan s'il n'y en a pas"""
        out_ = np.full(len(cx), np.nan); best_ = np.full(len(cx), np.inf)
        for (x0, y0, x1, y1, dd) in EMP_:
            m_ = (cx >= x0 - 1.5) & (cx <= x1 + 1.5) & (cy >= y0 - 1.5) & (cy <= y1 + 1.5) & ((x1 - x0) * (y1 - y0) < best_)
            out_[m_] = dd; best_[m_] = (x1 - x0) * (y1 - y0)
        return out_
    for ob_, cols_, co_, px_, py_, d_, bat_ in objs_:
        if d_.min() >= RECUL - 1e-9: co_[:, 1] -= RECUL * SX; co_[:, 2] -= BAISSE; n_r_['d_un_bloc'] += 1
        elif ob_.name in ETIRES_OBJ_ or cols_ & ETIRES_COL_: co_[:, 1] -= d_ * SX; co_[:, 2] -= d_ * KZ; n_r_['etires'] += 1
        elif bat_:
            db_ = float(recul_dy((px_.min() + px_.max()) / 2, (py_.min() + py_.max()) / 2)); co_[:, 1] -= db_ * SX; co_[:, 2] -= db_ * KZ; n_r_['batiments'] += 1
        else:
            me_ = ob_.data; nv_ = len(co_); n_r_['par_morceaux'] += 1
            ed_ = np.empty(len(me_.edges) * 2, dtype=np.int64); me_.edges.foreach_get('vertices', ed_); ed_ = ed_.reshape(-1, 2)
            nc_, lab_ = connected_components(coo_matrix((np.ones(len(ed_)), (ed_[:, 0], ed_[:, 1])), shape=(nv_, nv_)), directed=False)
            x0_ = np.full(nc_, np.inf); x1_ = np.full(nc_, -np.inf); y0_ = np.full(nc_, np.inf); y1_ = np.full(nc_, -np.inf); a_ = np.full(nc_, np.inf); b_ = np.full(nc_, -np.inf)
            np.minimum.at(x0_, lab_, px_); np.maximum.at(x1_, lab_, px_); np.minimum.at(y0_, lab_, py_); np.maximum.at(y1_, lab_, py_)
            np.minimum.at(a_, lab_, d_); np.maximum.at(b_, lab_, d_)
            cx_, cy_ = (x0_ + x1_) / 2, (y0_ + y1_) / 2; dc_ = recul_dy(cx_, cy_)
            lie_ = np.full(nc_, np.nan); pres_ = (b_ > 0) & (a_ < RECUL)
            if pres_.any(): lie_[pres_] = emprise_dy_(cx_[pres_], cy_[pres_])
            long_ = (np.maximum(x1_ - x0_, y1_ - y0_) > 4.0) & (b_ - a_ > 1.0) & np.isnan(lie_)      # (une rampe, un mur, une jardinière : s'étire, pour rester le long de son chemin)
            n_r_['morceaux_lies'] += int((~np.isnan(lie_)).sum()); n_r_['morceaux_etires'] += int(long_.sum())
            if os.environ.get('ETIRES_DEBUG'):
                for c_q in np.nonzero(long_)[0]: print('ETIRE', ob_.name[:40], round(x0_[c_q]), round(x1_[c_q]), round(y0_[c_q]), round(y1_[c_q]), '->', round(y0_[c_q] + a_[c_q]), round(y1_[c_q] + b_[c_q]))
            dv_ = np.where(long_[lab_], d_, np.where(np.isnan(lie_), dc_, lie_)[lab_]); co_[:, 1] -= dv_ * SX; co_[:, 2] -= dv_ * KZ
            # ce qui était dans la bande et se retrouve dans la montagne (des fleurs, des arbres, des jardinières du bord du cratère, étirés) : enlevé
            ny_ = np.full(nc_, np.inf); np.minimum.at(ny_, lab_, CY - co_[:, 1] / SX); my_ = np.full(nc_, -np.inf); np.maximum.at(my_, lab_, CY - co_[:, 1] / SX)
            sup_c_ = pres_ & mt_dans(cx_, (ny_ + my_) / 2)
            # (21 h 47) un décor de jardin (jardinière, haie, petit arbre, balustrade, étal) que la bande étirerait de plus de 4 unités : enlevé, pas déformé (la
            # place est regarnie après, dans le plan d'après : « LES VIDES COMBLÉS »)
            if cols_ & DECOR_COL_ or ob_.name.startswith(DECOR_NOMS_): sup_c_ |= long_ & (b_ - a_ > 4.0)
            if sup_c_.any():
                ob_.data.vertices.foreach_set('co', co_.ravel()); bm_ = bmesh.new(); bm_.from_mesh(ob_.data); bm_.verts.ensure_lookup_table()
                bmesh.ops.delete(bm_, geom=[bm_.verts[i] for i in np.nonzero(sup_c_[lab_])[0]], context='VERTS'); bm_.to_mesh(ob_.data); bm_.free()
                n_r_['enleves_de_la_montagne'] += int(sup_c_.sum()); ob_.data.update(); continue
        ob_.data.vertices.foreach_set('co', co_.ravel()); ob_.data.update()
    SPX_AVANT_ = dict(SPX)                                                        # (pour les lignes des chemins, calculées dans le plan d'avant : chemins.json)
    for k_ in list(SPX): ZS[k_] -= float(recul_dy(*SPX[k_])) * KZ; SPX[k_] = recul_pt(*SPX[k_]); SP[k_] = list(SPX[k_])
    print('le recul du palais :', RECUL, 'unites (', RECUL * SX, 'm ), baisse de', BAISSE, 'm ;', n_r_, ';', len(EMP_), 'batiments d un seul tenant dans la bande ou au sud')

    # ---------- LA MONTAGNE (le plan d'après) : elle remplit la crevasse laissée par le recul, dans la bande, de x 279 (la rive du canal) à 492 (le bout de
    # l'escalier de l'est), de ce qui ne bouge pas au nord (le marché, le bord du cratère) à ce qui a reculé et descendu au sud (le parvis, la terrasse est) ;
    # des croupes et des ravines qui descendent la pente. Au milieu, elle porte les terrasses du palais (plus bas).
    ot_ = bpy.data.objects['Terrain']; me_ = ot_.data; NXT_ = NX; NYT_ = len(me_.vertices) // NXT_
    co_ = np.empty(len(me_.vertices) * 3); me_.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3)
    zt_ = co_[:, 2].reshape(NYT_, NXT_).copy(); Yn_ = Y0 + np.arange(NYT_) * ST
    nN_ = np.interp(xs, _RB_X, _RB_N); nS_ = np.interp(xs, _RB_X, _RB_S) + RECUL
    zpied_ = np.array([np.interp(nN_[i] - 3.0, Yn_, zt_[:, i]) for i in range(NXT_)]); zhaut_ = np.array([np.interp(nS_[i] + 1.0, Yn_, zt_[:, i]) for i in range(NXT_)])
    mil_ = (xs >= 300.0) & (xs <= 398.0); zpied_ = np.where(mil_, LV['marche'], zpied_); zhaut_ = np.where(mil_, LV['cour'] - 0.35 - BAISSE, zhaut_)
    noy_ = np.ones(21) / 21.0                                                    # lissés sur ±20 unités (sinon : des sillons droits, d'une colonne à l'autre)
    zpied_ = np.convolve(np.pad(zpied_, 10, mode='edge'), noy_, mode='valid'); zhaut_ = np.convolve(np.pad(zhaut_, 10, mode='edge'), noy_, mode='valid')
    def mt_base(x, y, zp, zh, n_, s_):
        t = np.clip((y - n_) / (s_ - n_), 0, 1); f = 0.5 * t ** 1.6 + 0.5 * t
        # des croupes et des ravines qui descendent la pente (dans le sens de y), en serpentant un peu ; quelques bosses de travers, plus petites
        r = (1.5 * np.sin(2 * np.pi * (x + 6.0 * np.sin(y / 37.0)) / 38.0 + 0.6) + 0.7 * np.sin(2 * np.pi * (x + 4.0 * np.sin(y / 19.0 + 1.0)) / 16.0 + 2.1)
             + 0.35 * np.sin(2 * np.pi * (0.3 * x + y) / 21.0 + 0.4 * np.sin(x / 13.0)) + 0.2 * np.sin(x / 3.3 + y / 4.1))
        return zp + (zh - zp) * f + np.sin(np.pi * t) ** 0.7 * r
    GXn_, GYn_ = np.meshgrid(xs, Yn_)
    zm_ = mt_base(GXn_, GYn_, zpied_[None, :], zhaut_[None, :], nN_[None, :], nS_[None, :])
    wb_ = np.clip((GXn_ - MT_X0) / 21.0, 0, 1) * np.clip((MT_X1 - GXn_) / 21.0, 0, 1); wb_ = wb_ * wb_ * (3 - 2 * wb_)
    wb_ = wb_ * ((GYn_ >= nN_[None, :]) & (GYn_ <= nS_[None, :]))
    zt_ = zt_ * (1 - wb_) + zm_ * wb_

    # ---------- LES TERRASSES DU PALAIS ET LE GRAND ESCALIER (le plan d'après) — Romain, 12 décembre, 18 h 34 – 18 h 41, à la voix, avec son image de référence
    # de la ville d'Elyra : « des grands espaliers balconnés, avec des grandes terrasses, et un escalier un peu droit comme ça » ; « je trouve ça plus
    # impressionnant, plus joli » ; « des terrasses qui montent petit à petit » ; « je veux pas qu'on ait l'impression que le palais soit posé sur un carré en
    # hauteur » ; « des jolis jardins, des kiosques, des trucs jolis sur les balcons » ; « que ça soit bien dense » ; le palais reste le point le plus haut.
    # Le parvis (baissé de 6 m) est à 13,2 m au-dessus du marché : quatre terrasses en gradins de 2,6 m (un mur de marbre à arcades, une balustrade au bord), de
    # 6 à 7 m de profondeur, entre le marché et le parvis ; au milieu, dans l'axe du temple, un grand escalier droit de cinq volées de 17 marches (15,4 cm sur
    # 30 cm, 27°), une volée entre deux terrasses, aussi large que l'ouverture de la balustrade du parvis (3,2 m). Sur chaque terrasse : une allée le long du
    # bord, de grands parterres à bordure de marbre (une couleur de fleurs par terrasse), de petits arbres, des kiosques ronds à coupole (pas sur la plus haute :
    # aucun toit ne dépasse le parvis), des fontaines, des statues ; à l'est, au-delà du cratère, les terrasses s'élargissent (une loggia). Le mur du pied,
    # au niveau du marché, porte le portail du hangar des golems.
    MT_VOL = (GE_N - 1) * GE_T                                                   # une volée : 16 girons de 30 cm (24 unités)
    TZ_HAUT = zc - BAISSE                                                        # le dessus du parvis (baissé)
    TZ = [LV['marche'] + k * (TZ_HAUT - LV['marche']) / 5 for k in range(6)]     # TZ[0] : le marché ; TZ[1..4] : les terrasses ; TZ[5] : le parvis
    TX0, TX1, TXA = 337.0, 353.0, 345.0                                          # le grand escalier (l'axe du temple : 345)
    T_PAL = [8.0, 8.0, 8.0, 8.0]                                                 # les paliers entre les volées (1,6 m : de vrais paliers ; les arrêts gW et k sont à côté)
    TY0 = 506.0 + RECUL + 1.0 - 5 * MT_VOL - sum(T_PAL)                           # le pied de l'escalier : la dernière volée arrive au bord du parvis (y 607)
    T_VOL, T_PALIERS = [], []; y_ = TY0
    for k_ in range(5):
        T_VOL.append((y_, y_ + MT_VOL, TZ[k_], TZ[k_ + 1])); y_ += MT_VOL
        if k_ < 4: T_PALIERS.append((y_, y_ + T_PAL[k_], TZ[k_ + 1])); y_ += T_PAL[k_]
    T_Y = [466.0] + [v_[1] for v_ in T_VOL[:4]] + [y_]                          # les terrasses : T0 (au niveau du marché) de 466 au mur 1, T1 du mur 1 au mur 2… T4 jusqu'au parvis
    T_ARRET = {'gW': (TX1 + 9.0, T_PALIERS[1][1] - 1.0), 'k': (TX1 + 9.0, T_PALIERS[3][1] - 1.0)}      # les deux arrêts du milieu : sur les terrasses 2 et 4, à l'est
    def t_pres_arret(x0, y0, x1, y1, m=6.5):
        return any(x0 - m < ax_ < x1 + m and y0 - m < ay_ < y1 + m for (ax_, ay_) in T_ARRET.values())
    TXW = 292.0; TXW_S = 266.0                                                   # le bord ouest des terrasses : 292 pour les deux du bas ; au-dessus, jusqu'au canal
    def t_xw(k): return TXW if k < 2 else TXW_S                                # (où l'aqueduc les porte, « AQUEDUC », plus bas)
    def t_xe(y): return 404.0 if y < 526.0 else 460.0                          # le bord est (au nord de y 526 : la terrasse de la maison ronde, qui ne bouge pas)
    T_RECTS = []                                                                 # (x0, y0, x1, y1, terrasse k)
    for k_ in range(5):
        ya_, yb_ = T_Y[k_], T_Y[k_ + 1]
        if ya_ < 526.0 < yb_: T_RECTS += [(t_xw(k_), ya_, 404.0, 526.0, k_), (t_xw(k_), 526.0, 460.0, yb_, k_)]
        else: T_RECTS.append((t_xw(k_), ya_, t_xe(ya_ + 0.5), yb_, k_))
    # LE TOUR, À GAUCHE (Romain, 12 décembre, 21 h 03 : « fais en sorte que les terrasses, elles fassent le tour… à droite et à gauche du temple » ; 21 h 23 :
    # « ouais, vas-y ») : le ravin de roche entre les terrasses et la ville de l'est est remplacé par leur prolongement, jusqu'à x 496 : au niveau de la terrasse 3
    # (E2, E3 : à côté de la 2, plus haute qu'elle ; à côté de la 3, de plain-pied) et de la terrasse 4 (E4, jusqu'au mur nord de la terrasse est, y 640).
    # Vers l'est, un mur à arcades descend vers la ville de l'est ; au nord et au sud, la roche monte.
    E_RECTS = [(462.0, 526.0, 496.0, 543.0, 3), (460.0, 543.0, 496.0, 575.0, 3), (460.0, 575.0, 496.0, 640.0, 4)]
    T_RECTS += E_RECTS
    def t_niveau(x, y):
        """le niveau du dessus (m) en (x, y) : une terrasse (TZ[k]) ou l'escalier ; None ailleurs"""
        if TX0 <= x <= TX1:
            for (ya_, yb_, za_, zb_) in T_VOL:
                if ya_ <= y < yb_: return za_ + (zb_ - za_) * (y - ya_) / MT_VOL
        for (x0_, y0_, x1_, y1_, k_) in T_RECTS:
            if x0_ <= x <= x1_ and y0_ <= y <= y1_: return TZ[k_]
        if TX0 <= x <= TX1 and TY0 <= y <= 466.0: return TZ[0]
        return None
    # le terrain sous les terrasses (35 cm sous leur dessus) ; autour, la montagne colle à leurs bords : au plus 0,2 m plus bas par unité (une pente de 45°),
    # au plus 0,6 m plus haut (la roche qui les borde) ; à l'ouest, pas plus loin que la rive du canal (x 262)
    qx_, qy_, qz_, qe_ = [], [], [], []
    for (x0_, y0_, x1_, y1_, k_) in T_RECTS:
        for x_ in np.arange(x0_, x1_ + 1e-6, 1.0):
            for y_q in np.arange(y0_, y1_ + 1e-6, 1.0):
                h_q = t_niveau(x_, y_q); qx_.append(x_); qy_.append(y_q); qz_.append((TZ[k_] if h_q is None else h_q) - 0.35); qe_.append(x0_ >= 460.0)
    for (ya_, yb_, za_, zb_) in T_VOL[:1]:                                       # (le bas de la première volée, dans le marché)
        for x_ in np.arange(TX0, TX1 + 1e-6, 1.0):
            for y_q in np.arange(ya_, 466.0, 1.0): qx_.append(x_); qy_.append(y_q); qz_.append(za_ + (zb_ - za_) * (y_q - ya_) / MT_VOL - 0.35); qe_.append(False)
    QX_, QY_, QZ_, QE_ = np.array(qx_), np.array(qy_), np.array(qz_), np.array(qe_); arb_ = cKDTree(np.stack([QX_, QY_], 1))
    zone_ = (GXn_ > 262) & (GXn_ < 512) & (GYn_ > 440) & (GYn_ < 660)
    dq_, iq_ = arb_.query(np.stack([GXn_[zone_], GYn_[zone_]], 1)); h_ = QZ_[iq_]; e_ = np.maximum(dq_ - 0.75, 0.0)
    bas_e_ = np.where((ancien_ := zt_[zone_]) > -0.5, np.where(QE_[iq_], -99.0, h_ - 0.2 * e_), -99.0)       # (à l'est du tour : un mur, pas de talus qui monterait sur la ville)
    nouv_ = np.where(dq_ <= 0.75, h_, np.clip(ancien_, bas_e_, h_ + 0.6 * e_))      # (le lit du canal ne monte pas)
    loin_ = (dq_ > 0.75) & ~((GYn_[zone_] >= np.interp(GXn_[zone_], _RB_X, _RB_N)) & (GYn_[zone_] <= np.interp(GXn_[zone_], _RB_X, _RB_S) + RECUL))
    zt_[zone_] = np.where(loin_, ancien_, nouv_)                                  # (hors de la bande : rien ne change, sauf sous les terrasses)
    # DERRIÈRE LE PALAIS (Romain, 18 h 29 : « derrière le palais, il y ait pas de descente… ça continue de monter vers la roche du mur ») : le creux entre l'arrière
    # du temple et la paroi est comblé ; la roche monte du niveau du palais jusqu'à la paroi.
    TP_Y0 = 724.0 + RECUL; TP_Z = TZ_HAUT - 0.3
    # L'image des combats ne change pas : là où le creux se voit sur l'image (entre le temple et les rotondes), le remplissage s'arrête juste sous ce qu'on voit
    # (vu_combat : la carte de profondeur de l'image, dans le plan d'avant ; ici, tout a reculé et descendu avec la caméra).
    m_ = (GXn_ > 258) & (GXn_ < 442) & (GYn_ > TP_Y0 + 2.0) & (GYn_ < TP_Y0 + 140.0); n_cache_ = n_vu_ = 0; zt_av_ = zt_.copy()
    vise_ = TP_Z + 0.12 * (GYn_ - TP_Y0 - 2.0) + 0.6 * np.sin(GXn_ / 7.0) * np.sin(GYn_ / 9.0)
    for j_, i_ in zip(*np.nonzero(m_ & (vise_ > zt_))):
        x_, y_q, lo_, hi_ = float(xs[i_]), float(Yn_[j_]), float(zt_[j_, i_]), float(vise_[j_, i_])
        if not vu_combat(x_, y_q - RECUL, hi_ + BAISSE, 0.02): zt_[j_, i_] = hi_; n_cache_ += 1; continue
        for it_ in range(7):
            mi2_ = (lo_ + hi_) / 2
            if vu_combat(x_, y_q - RECUL, mi2_ + BAISSE, 0.02): hi_ = mi2_
            else: lo_ = mi2_
        zt_[j_, i_] = lo_; n_vu_ += 1
    from scipy.ndimage import minimum_filter
    monte_ = np.where(m_, zt_ - zt_av_, 0.0); zt_ = np.where(m_, zt_av_ + minimum_filter(monte_, size=5), zt_)
    print('derriere le palais : le creux comble ;', n_cache_, 'points en entier,', n_vu_, 'arretes sous ce qu on voit sur l image des combats')
    for ob_ in list(bpy.data.objects):                                           # (ce qui était dans le creux : la petite statue de golem)
        if ob_.name.startswith('Petit golem') and ob_.type == 'MESH' and len(ob_.data.vertices):
            v0_ = ob_.data.vertices[0].co; x_, y_q = v0_.x / SX + CX, CY - v0_.y / SX
            if 258 < x_ < 442 and TP_Y0 < y_q < TP_Y0 + 140: bpy.data.objects.remove(ob_, do_unlink=True)
    # LES CHEMINS DE LA BANDE, TAILLÉS À NOUVEAU (le plan d'après) : dans la bande, le terrain du plan d'avant est trop serré (un carreau y devient 4 à 5 fois plus
    # long) : deux chemins voisins s'y marchaient dessus, et le sol dépassait d'une marche. Ici, sur le terrain d'après (des carreaux de 40 cm partout) : sous chaque
    # chemin, chaque petit chemin d'entrée et chaque palier d'arrêt qui passe dans la bande, le sol au moins 25 cm sous les dalles (sous la plus basse des dalles
    # voisines) ; à côté, jamais plus haut qu'une pente douce qui part de leur bord (pas de mur).
    Nb_ = np.interp(GXn_, _RB_X, _RB_N) - 10.0; Sb_ = np.interp(GXn_, _RB_X, _RB_S) + RECUL + 10.0; bande_ = (GYn_ >= Nb_) & (GYn_ <= Sb_)
    jb_, ib_ = np.nonzero(bande_); XB_, YB_ = GXn_[jb_, ib_], GYn_[jb_, ib_]
    DCB_ = dist_poly(CANAL_LONG, XB_, recul_inv(XB_, YB_)); arb_b_ = cKDTree(np.stack([XB_, YB_], 1)); n_tb_ = 0
    for p_ in PATHS + VENELLES:
        if 'posn' not in p_: continue
        pn_ = p_['pts'].copy(); pn_[:, 1] = pn_[:, 1] + recul_dy(pn_[:, 0], pn_[:, 1])
        dedans_ = (pn_[:, 1] >= np.interp(pn_[:, 0], _RB_X, _RB_N) - 10.0) & (pn_[:, 1] <= np.interp(pn_[:, 0], _RB_X, _RB_S) + RECUL + 10.0)
        if not dedans_.any(): continue
        demi_ = p_['w'] / 2 + 0.5; proches_ = sorted(set(i_ for l_ in arb_b_.query_ball_point(pn_[dedans_], demi_ + 4.5) for i_ in l_))
        if not proches_: continue
        proches_ = np.array(proches_); arb_p_ = cKDTree(pn_); dq_, iq_ = arb_p_.query(np.stack([XB_[proches_], YB_[proches_]], 1)); hq_ = p_['hn'][iq_] - 0.25
        for n_q, l_q in enumerate(arb_p_.query_ball_point(np.stack([XB_[proches_], YB_[proches_]], 1), demi_ + 1.5)):     # (le plus bas des dalles voisines)
            if l_q: hq_[n_q] = min(hq_[n_q], float(p_['hn'][l_q].min()) - 0.25)
        ok_ = DCB_[proches_] > 13.5; jj_, ii_ = jb_[proches_], ib_[proches_]
        coeur_ = ok_ & (dq_ <= demi_); talus_ = ok_ & ~coeur_
        zt_[jj_[coeur_], ii_[coeur_]] = np.minimum(zt_[jj_[coeur_], ii_[coeur_]], hq_[coeur_])      # (jamais remonté : deux chemins qui se croisent, le plus bas gagne)
        zt_[jj_[talus_], ii_[talus_]] = np.minimum(zt_[jj_[talus_], ii_[talus_]], hq_[talus_] + (dq_[talus_] - demi_) * 0.6); n_tb_ += 1
    for k_, (x_, y_q) in SPX.items():
        if not LIBRE.get(k_) or k_ not in ZS: continue
        if not (np.interp(x_, _RB_X, _RB_N) - 10.0 <= y_q <= np.interp(x_, _RB_X, _RB_S) + RECUL + 10.0): continue
        l_ = np.array(arb_b_.query_ball_point((x_, y_q), REG_STOP + 1.5), dtype=int)
        if len(l_): l_ = l_[DCB_[l_] > 13.5]; zt_[jb_[l_], ib_[l_]] = np.minimum(zt_[jb_[l_], ib_[l_]], ZS[k_] - 0.25)
    print('les chemins de la bande, tailles a nouveau dans le terrain d apres :', n_tb_)
    co_[:, 2] = zt_.ravel(); me_.vertices.foreach_set('co', co_.ravel()); me_.update()
    # la couleur des carreaux : la roche nue (la paroi) là où c'est raide, le sol ailleurs
    nl_ = len(me_.loops); vi_ = np.empty(nl_, dtype=np.int64); me_.loops.foreach_get('vertex_index', vi_); FQ_ = vi_.reshape(-1, 4)
    mi_ = np.empty(len(me_.polygons), dtype=np.int32); me_.polygons.foreach_get('material_index', mi_)
    zf_ = co_[FQ_, 2]; rise_ = (zf_.max(1) - zf_.min(1)) / (ST * SX); fx_ = co_[FQ_, 0].mean(1) / SX + CX; fy_ = CY - co_[FQ_, 1].mean(1) / SX
    dans_m_ = (((fx_ > MT_X0) & (fx_ < MT_X1) & (fy_ > np.interp(fx_, _RB_X, _RB_N) - 1) & (fy_ < np.interp(fx_, _RB_X, _RB_S) + RECUL + 1))
               | ((fx_ > 258) & (fx_ < 442) & (fy_ > TP_Y0) & (fy_ < TP_Y0 + 140)))
    mi_ = np.where(dans_m_, np.where(rise_ > 0.75, 2, 0), mi_).astype(np.int32); me_.polygons.foreach_set('material_index', mi_); me_.update()
    # LE PORTAIL DU HANGAR DES GOLEMS (avant : sur le palier 3 de l'escalier en lacets) : dans le mur du pied (mur 1), à l'ouest de l'escalier, sur l'esplanade au
    # niveau du marché ; un couloir sous les terrasses (plat sous la première, puis en pente douce) rejoint l'ancien, sous le parvis (descendu de 6 m)
    HG_XP, HG_YP, HG_ZP = 321.0, T_Y[1] - 0.2, TZ[0]
    HG_HAUT_P = HG_ZP + HG_PIED + HG_R * SX + 0.05
    bm_ = bmesh.new(); bm_.from_mesh(me_); sup_ = []
    for f_ in bm_.faces:                                                         # le terrain est percé derrière la porte
        c_ = f_.calc_center_median(); x_, y_q = c_.x / SX + CX, CY - c_.y / SX
        if abs(x_ - HG_XP) <= HG_R + 1.2 and HG_YP - 2.5 <= y_q <= HG_YP + 6.0 and min(v_.co.z for v_ in f_.verts) < HG_HAUT_P + 0.5: sup_.append(f_)
    bmesh.ops.delete(bm_, geom=sup_, context='FACES_ONLY'); bm_.to_mesh(me_); bm_.free()

    # les batches de la montée (faits ici, après le recul : ils se vident à la fin du bloc)
    B_TW = Batch('Montee du palais : marches, paliers et dallage des terrasses', M['voie'], C_CHE)
    B_TMUR = Batch('Montee du palais : murs des terrasses (marbre)', M['temple'], C_BAT)
    B_AV_ = (B_MARB, B_NICHE, B_BUIS, B_TFL, B_BCRI, B_DOME, B_GOLD, B_PARB, B_JTRO, B_EAU, vu_combat)
    B_MARB = Batch('Montee du palais : balustrades, colonnes, corniches (marbre)', M['temple'], C_DEC)
    B_NICHE = Batch("Montee du palais : le fond des arches (l'ombre)", B_AV_[1].mat, C_DEC)
    B_BUIS = Batch('Montee du palais : buissons des parterres', M['buisson'], C_JAR, smooth=True)
    B_TFL = [Batch('Montee du palais : fleurs ' + b_.name.split('fleurs ')[-1], b_.mat, C_JAR) for b_ in B_AV_[3]]
    B_BCRI = Batch('Montee du palais : cristaux des bornes', M['lant'], C_JAR)
    B_DOME = Batch('Montee du palais : coupoles des kiosques', M['dome'], C_DEC, smooth=True)
    B_GOLD = Batch('Montee du palais : dorures', M['gold'], C_DEC)
    B_PARB = Batch('Montee du palais : petits arbres', M['petit_arbre'], C_JAR, smooth=True)
    B_JTRO = Batch('Montee du palais : troncs', M['tronc'], C_JAR)
    B_EAU = Batch('Montee du palais : eau des fontaines', M['eau'], C_EAU)
    def vu_combat(*a, **k): return False                                         # (les arcades : on vérifie l'image des combats au rendu)
    # l'escalier : cinq volées pleines (chaque marche descend jusqu'au sol de la terrasse du bas), les paliers
    for k_, (ya_, yb_, za_, zb_) in enumerate(T_VOL):
        for i_ in range(1, GE_N):
            zm_ = zb_ - (zb_ - za_) / GE_N * i_; y1_m = yb_ - (i_ - 1) * GE_T; y0_m = yb_ - i_ * GE_T
            B_TW.rect(TX0, y0_m, TX1, y1_m, za_ - 0.45, zm_)
    for (ya_, yb_, z_) in T_PALIERS: B_TW.rect(TX0, ya_, TX1, yb_, z_ - 0.45, z_)
    # les terrasses : le dallage (30 cm), le mur de devant (du dessus de la terrasse du bas, 30 cm plus bas, jusqu'au dessus), les murs des côtés (jusqu'au terrain)
    def sol_terrain(x, y): return float(np.interp(y, Yn_, zt_[:, min(max(int(round((x - X0) / ST)), 0), NXT_ - 1)]))
    for (x0_, y0_, x1_, y1_, k_) in T_RECTS:
        B_TW.rect(x0_, y0_, x1_, y1_, TZ[k_] - 0.3, TZ[k_] - (0.005 if k_ else 0.0))
    for k_ in range(1, 5):                                                       # le mur k : devant la terrasse k (face au nord, en T_Y[k] - 1)
        yw_ = T_Y[k_]; xe_ = t_xe(yw_ + 0.5)
        if t_xw(k_) < t_xw(k_ - 1):                                              # (là où il n'y a pas de terrasse dessous : jusqu'au terrain)
            bas_w = min(sol_terrain(x_, yw_ - 3.0) for x_ in np.arange(t_xw(k_) - 2.0, t_xw(k_ - 1) + 0.1, 2.0)) - 0.5
            B_TMUR.rect(t_xw(k_) - 2.0, yw_ - 1.0, t_xw(k_ - 1) - 2.0, yw_ + 1.0, bas_w, TZ[k_])
        for (xa_, xb_) in ((t_xw(k_ - 1) - 2.0, TX0), (TX1, xe_ + 2.0)):
            if k_ == 1 and xa_ < HG_XP < xb_:                                     # (le mur du pied s'ouvre pour le portail)
                B_TMUR.rect(xa_, yw_ - 1.0, HG_XP - HG_R, yw_ + 1.0, TZ[k_ - 1] - 0.3, TZ[k_]); B_TMUR.rect(HG_XP + HG_R, yw_ - 1.0, xb_, yw_ + 1.0, TZ[k_ - 1] - 0.3, TZ[k_])
                B_TMUR.rect(HG_XP - HG_R, yw_ - 1.0, HG_XP + HG_R, yw_ + 1.0, HG_HAUT_P - 0.3, TZ[k_])
            else: B_TMUR.rect(xa_, yw_ - 1.0, xb_, yw_ + 1.0, TZ[k_ - 1] - 0.3, TZ[k_])
    if True:                                                                     # le bord nord de l'élargissement est (y 526, de x 404 à 460), face au cratère
        k_ = next(k_ for (x0_, y0_, x1_, y1_, k_) in T_RECTS if y0_ == 526.0)
        B_TMUR.rect(404.0, 524.0, 462.0, 526.0, min(sol_terrain(x_, 523.0) for x_ in range(404, 463, 4)) - 0.5, TZ[k_])
    for (x0_, y0_, x1_, y1_, k_) in T_RECTS:                                     # les murs des côtés (ouest, est)
        if (x0_, y0_, x1_, y1_, k_) in E_RECTS: continue
        for xs_, xm_ in ((x0_ - 2.0, x0_), (x1_, x1_ + 2.0)):
            bas_ = min(min(sol_terrain(xs_ - 1.0, y_q), sol_terrain(xs_ - 6.0, y_q)) if xs_ < x0_ else sol_terrain(xm_ + 1.0, y_q) for y_q in np.arange(y0_, y1_ + 0.1, 2.0))
            if bas_ < TZ[k_] - 0.4: B_TMUR.rect(xs_, y0_ - 1.0, xm_, y1_ + 1.0, bas_ - 0.5, TZ[k_])
    # les arcades des murs : une rangée de petites arches aveugles (fond d'ombre) sur chaque mur de terrasse, comme sur l'image de référence
    n_arc_t_ = 0; ARC_AV_ = (ARC_REF, ARC_H)
    for k_ in range(1, 6):
        yw_ = T_Y[k_] - (0.0 if k_ == 5 else 1.0); ARC_REF, ARC_H = TZ[k_ - 1], TZ[k_] - TZ[k_ - 1] - 0.25
        if k_ == 5: segs_ = [(285.0, TX0 - 0.5), (TX1 + 0.5, 405.0)]                 # (le mur nord du parvis : sous son bord)
        else: segs_ = [(t_xw(k_ - 1) - 2.0, TX0 - 0.5), (TX1 + 0.5, t_xe(T_Y[k_] + 0.5) + 2.0)]
        for (xa_, xb_) in segs_:
            ev_ = (lambda x, y: abs(x - HG_XP) < HG_R + 7.0) if k_ == 1 else None
            n_arc_t_ += mur_arcades(xa_, yw_, xb_, yw_, 0, -1, lambda t: TZ[k_] - 0.02, lambda t: TZ[k_ - 1], baie=8.0, evite=ev_, k_max=0)
    # L'AQUEDUC — Romain, 18 h 40, sur son image de référence : « sur le côté, il y a des sortes d'aqueducs, où les gens marchent dessus, des sortes de ponts »,
    # « ça pourrait être super sympa aussi » ; 18 h 41 : « avec les aqueducs sur le côté, jolis ». Le côté ouest des terrasses 2 à 4 (au-dessus du canal, qui
    # descend là en rapides) : au lieu d'un mur, un aqueduc à deux étages d'arches (de grandes arches en bas, les pieds dans l'eau ; de petites en haut), et sur
    # son dessus, le long de la balustrade, une rigole où l'eau coule d'une terrasse à l'autre en petites cascades.
    n_aq_ = 0
    for k_ in range(2, 5):
        ya_, yb_ = T_Y[k_] - 1.0, T_Y[k_ + 1] + (1.0 if k_ < 4 else 0.0)
        zb_ = max(sol_terrain(TXW_S - 8.0, y_q) for y_q in np.arange(ya_, yb_ + 0.1, 2.0)) + 0.2; h1_ = (TZ[k_] - zb_) * 0.6
        for (r0_, r1_, bb_) in ((zb_, zb_ + h1_, 14.0), (zb_ + h1_, TZ[k_], 7.0)):
            ARC_REF, ARC_H = r0_, r1_ - r0_ - 0.25
            n_aq_ += mur_arcades(TXW_S - 2.0, yb_, TXW_S - 2.0, ya_, -1, 0, lambda t, r1_=r1_: r1_ - 0.02, lambda t, r0_=r0_: r0_, baie=bb_, k_max=0)
        B_MARB.rect(TXW_S + 0.9, T_Y[k_] + 0.5, TXW_S + 1.1, T_Y[k_ + 1] - 0.5, TZ[k_], TZ[k_] + 0.35)          # la rigole : ses deux bords, l'eau
        B_MARB.rect(TXW_S + 2.5, T_Y[k_] + 0.5, TXW_S + 2.7, T_Y[k_ + 1] - 0.5, TZ[k_], TZ[k_] + 0.35)
        B_EAU.rect(TXW_S + 1.1, T_Y[k_] + 0.5, TXW_S + 2.5, T_Y[k_ + 1] - 0.5, TZ[k_] + 0.18, TZ[k_] + 0.22)
        if k_ > 2: B_EAU.rect(TXW_S + 1.1, T_Y[k_] - 1.2, TXW_S + 2.5, T_Y[k_] + 0.6, TZ[k_ - 1] + 0.2, TZ[k_] + 0.22)       # la petite cascade, d'une terrasse à l'autre
    # LES MURS DE CÔTÉ (là où une terrasse domine le terrain : à l'est, au-dessus de la terrasse de la maison ronde et du cratère ; à l'ouest, les deux du bas) :
    # des rangs d'arcades comme sur les murs de devant (des arches de 3 m, la dernière juste sous la terrasse), au lieu d'un mur nu
    n_arc_c_ = 0
    for (x0_, y0_, x1_, y1_, k_) in T_RECTS:
        if k_ == 0 or (x0_, y0_, x1_, y1_, k_) in E_RECTS or x1_ == 460.0: continue
        faces_ = [(x1_ + 2.0, y0_ - 1.0, x1_ + 2.0, y1_ + 1.0, 1.0, 0.0, 3.0)]
        if k_ < 2: faces_.append((x0_ - 2.0, y1_ + 1.0, x0_ - 2.0, y0_ - 1.0, -1.0, 0.0, -3.0))
        if y0_ == 526.0: faces_.append((404.0, 524.0, 462.0, 524.0, 0.0, -1.0, None))
        for (xa_, ya_, xb_, yb_, nxa_, nya_, dx_s) in faces_:
            def sol_f(t, xa_=xa_, ya_=ya_, xb_=xb_, yb_=yb_, nxa_=nxa_, nya_=nya_): return sol_terrain(xa_ + (xb_ - xa_) * t + nxa_ * 3.0, ya_ + (yb_ - ya_) * t + nya_ * 3.0)
            bas_c = min(sol_f(t) for t in np.linspace(0, 1, 9))
            if TZ[k_] - bas_c < 2.0: continue
            ARC_H = 3.0; ARC_REF = TZ[k_] - 0.3 - ARC_H * math.ceil((TZ[k_] - 0.3 - bas_c) / ARC_H)
            n_arc_c_ += mur_arcades(xa_, ya_, xb_, yb_, nxa_, nya_, lambda t, k_=k_: TZ[k_] - 0.02, sol_f, baie=8.0)
    ARC_REF, ARC_H = ARC_AV_
    # les balustrades : au bord de chaque terrasse (sauf devant l'escalier), sur ses côtés, et des deux côtés de chaque volée ; une borne à cristal aux deux bouts
    # de chaque volée (les bornes de la ville)
    nb_ = 0
    def vasque_(x, y, z, c):
        """une vasque de marbre fleurie, posée sur un pilier de balustrade (z : le dessus du pilier)"""
        B_MARB.cyl(x, y, 0.3, z, z + 0.12, 8, r_top=0.5); B_MARB.cyl(x, y, 0.55, z + 0.12, z + 0.42, 10, r_top=0.8); B_GOLD.cyl(x, y, 0.82, z + 0.4, z + 0.46, 10)
        B_TFL[c % len(B_TFL)].blob(x, y, z + 0.55, 0.17, 0.8); B_BUIS.blob(x + 0.35, y - 0.2, z + 0.5, 0.1, 0.9)
    def t_balu(xa, ya, za, xb, yb, zb, crist=(False, False), fleurs=None):
        global nb_
        n_ = max(1, int(math.hypot(xb - xa, yb - ya) / 12.5 + 0.999))
        for k_b in range(n_):
            t0, t1 = k_b / n_, (k_b + 1) / n_
            pa = (xa + (xb - xa) * t0, ya + (yb - ya) * t0, za + (zb - za) * t0); pb = (xa + (xb - xa) * t1, ya + (yb - ya) * t1, za + (zb - za) * t1)
            balustre_seg(*pa, *pb, min(pa[2], pb[2]) - 0.5, pil=(True, True), crist=(crist[0] and k_b == 0, crist[1] and k_b == n_ - 1)); nb_ += 1
            if fleurs is not None:                                               # (des vasques fleuries sur les piliers, une sur deux)
                if k_b < n_ - 1 and k_b % 2 == 0: vasque_(pb[0], pb[1], pb[2] + 1.0, fleurs)
    for k_v, (ya_, yb_, za_, zb_) in enumerate(T_VOL):
        for xx_ in (TX0 + 0.45, TX1 - 0.45):
            if k_v < 4: t_balu(xx_, ya_, za_ + 0.12, xx_, yb_, zb_ + 0.12, crist=(True, True))
            else:                                                                # la dernière : elle s'arrête 1,5 unité avant le parvis, sans pilier au bout
                yh_ = yb_ - 1.5; zh_ = za_ + (zb_ - za_) * (yh_ - ya_) / MT_VOL
                t_balu(xx_, ya_, za_ + 0.12, xx_, (ya_ + yh_) / 2, (za_ + zh_) / 2 + 0.12, crist=(True, False))
                balustre_seg(xx_, (ya_ + yh_) / 2, (za_ + zh_) / 2 + 0.12, xx_, yh_, zh_ + 0.12, min((za_ + zh_) / 2, zh_) - 0.4, pil=(False, False)); nb_ += 1
    for k_ in range(1, 5):
        yb_ = T_Y[k_] + 0.45; xe_ = t_xe(T_Y[k_] + 0.5); z_ = TZ[k_] + 0.12
        c_v = next(i_ for i_, b_ in enumerate(B_TFL) if b_.name.endswith(('rose', 'rouge', 'violet', 'jaune')[k_ - 1]))
        if k_ == 1:
            t_balu(TXW + 0.45, yb_, z_, HG_XP - 8.0, yb_, z_, fleurs=c_v); t_balu(HG_XP + 8.0, yb_, z_, TX0 - 0.5, yb_, z_, fleurs=c_v)
        else: t_balu(TXW + 0.45, yb_, z_, TX0 - 0.5, yb_, z_, fleurs=c_v)
        t_balu(TX1 + 0.5, yb_, z_, xe_ - 0.45, yb_, z_, fleurs=c_v)
    for (x0_, y0_, x1_, y1_, k_) in T_RECTS:
        if k_ == 0 or (x0_, y0_, x1_, y1_, k_) in E_RECTS: continue
        z_ = TZ[k_] + 0.12
        t_balu(x0_ + 0.45, y0_ + 0.45, z_, x0_ + 0.45, y1_ - 0.45, z_)
        if y0_ == 526.0 and not MAISON_RONDE: t_balu(404.5, 526.45, z_, x1_ - 0.45, 526.45, z_)
        if x1_ == 460.0: continue                                                 # (à l'est : le tour continue)
        if x1_ == 404.0 and MAISON_RONDE: continue                                # (à l'est : la bande au sud de la maison ronde, « AUTOUR DE LA MAISON RONDE »)
        if not (y1_ >= T_Y[5] - 0.5 and x1_ > 404.5) and x1_ < 461: t_balu(x1_ - 0.45, y0_ + 0.45, z_, x1_ - 0.45, y1_ - 0.45, z_)
        elif x1_ > 404.5: t_balu(x1_ - 0.45, y0_ + 0.45, z_, x1_ - 0.45, y1_ - 0.45, z_)
    # le portail : l'arche de pierre, et autour un portail de marbre (deux pilastres, un fronton) qui monte un peu au-dessus de la terrasse 1
    porte_hangar_(HG_XP, HG_YP, HG_ZP, None)
    for sg_ in (-1, 1): B_MARB.box(HG_XP + sg_ * (HG_R + 3.6), T_Y[1] - 1.6, 2.0, 1.4, HG_ZP, TZ[1] + 1.3)
    B_MARB.box(HG_XP, T_Y[1] - 1.5, 2 * HG_R + 9.0, 1.6, TZ[1] - 0.1, TZ[1] + 1.3); B_MARB.box(HG_XP, T_Y[1] - 1.5, 2 * HG_R + 10.0, 2.0, TZ[1] + 1.3, TZ[1] + 1.5)
    B_MARB.prism(HG_XP, T_Y[1] - 1.5, 2 * HG_R + 9.6, 1.8, TZ[1] + 1.5, 0.8)
    B_GOLD.cyl(HG_XP, T_Y[1] - 2.2, 0.7, TZ[1] + 0.3, TZ[1] + 1.1, 8)
    rect('Hangar des golems : le noir derriere la porte', HG_XP - HG_R, HG_YP, HG_XP + HG_R, HG_YP + 1.2, HG_ZP - 0.05, HG_HAUT_P - 0.1, M['noir'], C_GOL)
    # le couloir sous les terrasses : plat sous la terrasse 1, puis en pente douce jusqu'à l'ancien (sous le parvis, à x 336,25, 6 m plus bas qu'avant)
    vs_, fs_ = [], []; NS_ = 16; ya_c, yb_c = HG_YP + 1.0, 509.6 + RECUL; NL_ = int(yb_c - ya_c) + 1; z_fin = HG_Z - BAISSE
    for k_ in range(NL_):
        y_c = ya_c + (yb_c - ya_c) * k_ / (NL_ - 1); u_ = min(max((y_c - (T_Y[2] + 3.0)) / 50.0, 0.0), 1.0); u_ = u_ * u_ * (3 - 2 * u_)
        x_c = HG_XP + (HG_X - HG_XP) * min(max((y_c - T_Y[2]) / 70.0, 0.0), 1.0); z_c = HG_ZP + (z_fin - HG_ZP) * u_; h_c = 2.2 + 0.25 * min(max((y_c - yb_c + 20.0) / 20.0, 0.0), 1.0)
        for q in range(NS_ + 1):
            a_ = math.pi * q / NS_; n_ = 1 + (0.07 * math.sin(5 * a_ + 0.7 * y_c) if 0 < q < NS_ else 0)
            vs_.append((wx(x_c - 3.4 * math.cos(a_) * n_), wy(y_c), z_c + h_c * math.sin(a_) ** 0.45 * n_))
    for k_ in range(NL_ - 1):
        for q in range(NS_): a_, b_ = k_ * (NS_ + 1) + q, (k_ + 1) * (NS_ + 1) + q; fs_.append((a_, a_ + 1, b_ + 1, b_))
        a_, b_ = k_ * (NS_ + 1), (k_ + 1) * (NS_ + 1); fs_.append((a_, b_, b_ + NS_, a_ + NS_))
    add_mesh('Hangar des golems : le couloir sous les terrasses', vs_, fs_, M['paroi'], C_GOL, smooth=True)

    # ---------- LES JARDINS DES TERRASSES : sur chaque terrasse, de devant à derrière : une allée le long de la balustrade (4 unités), une rangée de grands
    # parterres à bordure de marbre (une couleur de fleurs par terrasse), une allée, puis les kiosques, les fontaines, les petits arbres, contre le mur arcadé de la
    # terrasse du dessus. Symétrique de part et d'autre de l'escalier.
    def parterre_(x0, y0, x1, y1, z, c):
        """un grand parterre : bordure de marbre en trottoir, des petits piliers aux coins, rempli de fleurs (couleur c), une bordure de buis"""
        if x1 - x0 < 3.0 or y1 - y0 < 3.0: return
        for (a0, b0, a1, b1) in ((x0, y0, x1, y0 + 0.6), (x0, y1 - 0.6, x1, y1), (x0, y0, x0 + 0.6, y1), (x1 - 0.6, y0, x1, y1)): B_MARB.rect(a0, b0, a1, b1, z - 0.05, z + 0.22)
        for (a_, b_) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): B_MARB.box(a_, b_, 1.0, 1.0, z - 0.05, z + 0.5); B_MARB.box(a_, b_, 1.3, 1.3, z + 0.5, z + 0.58)
        B_BUIS.rect(x0 + 0.6, y0 + 0.6, x1 - 0.6, y1 - 0.6, z - 0.05, z + 0.12)
        B_TFL[c % len(B_TFL)].rect(x0 + 1.3, y0 + 1.3, x1 - 1.3, y1 - 1.3, z + 0.1, z + 0.3)
    def arbre_(x, y, z, r=1.6, h=1.6):
        """un petit arbre taillé en boule, dans un bac de marbre"""
        B_MARB.box(x, y, 2.0, 2.0, z, z + 0.5); B_JTRO.cyl(x, y, 0.25, z + 0.5, z + h, 6); B_PARB.blob(x, y, z + h + r * SX * 0.6, r * SX, 0.9)
    def kiosque_(cx, cy, z, R=5.5, H=2.3):
        """un kiosque rond : un socle, huit colonnes à chapiteau doré, un anneau à frise dorée, une coupole bleue, une flèche dorée ; rend le haut"""
        B_MARB.cyl(cx, cy, R + 1.4, z, z + 0.3, 24)
        for k_c in range(8):
            a_ = 2 * math.pi * (k_c + 0.5) / 8; x_, y_c = cx + R * math.cos(a_), cy + R * math.sin(a_)
            B_MARB.cyl(x_, y_c, 0.6, z + 0.3, z + 0.45, 8); B_MARB.cyl(x_, y_c, 0.42, z + 0.45, z + 0.3 + H, 8); B_GOLD.cyl(x_, y_c, 0.42, z + 0.3 + H, z + 0.45 + H, 8, r_top=0.65)
        zt_k = z + 0.45 + H; B_MARB.cyl(cx, cy, R + 1.0, zt_k, zt_k + 0.4, 24); B_GOLD.cyl(cx, cy, R + 1.08, zt_k + 0.12, zt_k + 0.26, 24)
        B_DOME.dome(cx, cy, R + 0.8, zt_k + 0.4, n=20, m=6, squash=0.65); top_ = zt_k + 0.4 + (R + 0.8) * SX * 0.65
        B_GOLD.cyl(cx, cy, 0.35, top_ - 0.05, top_ + 0.7, 6, r_top=0.04)
        return top_ + 0.7
    def fontaine_(cx, cy, z, R=4.0):
        """une fontaine ronde : une margelle de marbre, l'eau, une vasque sur une colonnette"""
        B_MARB.cyl(cx, cy, R, z, z + 0.45, 20); B_EAU.cyl(cx, cy, R - 0.6, z + 0.38, z + 0.42, 20)
        B_MARB.cyl(cx, cy, 0.5, z + 0.4, z + 1.1, 8); B_MARB.cyl(cx, cy, 1.6, z + 1.1, z + 1.3, 12, r_top=1.9); B_EAU.cyl(cx, cy, 1.4, z + 1.28, z + 1.3, 12)
        B_GOLD.cyl(cx, cy, 0.25, z + 1.3, z + 1.8, 6, r_top=0.05)
    def statue_(cx, cy, z):
        """une statue dorée sur un piédestal de marbre (2,4 m en tout)"""
        B_MARB.box(cx, cy, 2.4, 2.4, z, z + 0.25); B_MARB.box(cx, cy, 1.8, 1.8, z + 0.25, z + 1.2); B_MARB.box(cx, cy, 2.2, 2.2, z + 1.2, z + 1.35)
        B_GOLD.cyl(cx, cy, 0.5, z + 1.35, z + 2.1, 8, r_top=0.4); B_GOLD.blob(cx, cy, z + 2.25, 0.16, 1.0)
    n_k_ = n_f_ = n_p_ = n_a_ = 0; haut_max_ = 0.0
    for k_ in range(1, 5):
        z = z_ = TZ[k_]; y0_ = T_Y[k_]; y1_ = T_Y[k_ + 1] - 1.0                                     # (une couleur par terrasse : ni bleu ni blanc, qu'on prendrait pour de l'eau ou du marbre)
        c_ = next(i_ for i_, b_ in enumerate(B_TFL) if b_.name.endswith(('rose', 'rouge', 'violet', 'jaune')[k_ - 1]))
        xe_n = t_xe(y0_ + 0.5); xe_s = t_xe(y1_ - 0.5)
        yp0, yp1 = y0_ + 4.0, y0_ + 11.0                                           # la rangée de parterres
        for (xa_, xb_) in ((t_xw(k_) + (5.0 if k_ >= 2 else 2.0), TX0 - 4.0), (TX1 + 4.0, min(xe_n, 404.0) - 2.0)):       # des parterres de 9 à 12 unités, séparés par des passages de 2 (l'élargissement est : à part)
            n_pp = max(1, int(round((xb_ - xa_) / 12.0))); L_p = (xb_ - xa_ - 2.0 * (n_pp - 1)) / n_pp
            for i_ in range(n_pp):
                a_ = xa_ + i_ * (L_p + 2.0)
                if k_ == 1 and a_ < HG_XP + 9.0 and a_ + L_p > HG_XP - 9.0: continue      # (devant le portail : l'allée)
                if t_pres_arret(a_, yp0, a_ + L_p, yp1): continue                  # (autour des arrêts gW et k : le dallage)
                parterre_(a_, yp0, a_ + L_p, yp1, z, c_); n_p_ += 1
        ym_ = (yp1 + 2.0 + y1_) / 2                                                # la rangée du fond : kiosques, fontaines, arbres
        for sg_ in (-1, 1):
            xk_ = TXA + sg_ * 30.0
            if k_ < 4: haut_max_ = max(haut_max_, kiosque_(xk_, ym_, z)); n_k_ += 1
            else: fontaine_(xk_, ym_, z); n_f_ += 1
            for dx_ in (12.0, 20.0):                                               # de petits arbres de chaque côté du kiosque
                for s2_ in (-1, 1):
                    xa_ = xk_ + s2_ * dx_
                    if t_xw(k_) + 5.0 < xa_ < (xe_s if xa_ > TXA else TX0 - 4.0) - 3.0 and abs(xa_ - TXA) > 12.0: arbre_(xa_, ym_ + 1.5, z); n_a_ += 1
            if k_ >= 2 and sg_ < 0:                                                # à l'ouest, au-dessus de l'aqueduc : une fontaine (les terrasses 2 et 3) ou un kiosque
                (fontaine_(284.0, ym_, z, R=3.5) if k_ < 4 else statue_(284.0, ym_, z)); n_f_ += 1
            ys_ = y0_ + 6.0 if k_ < 4 else y1_ - 6.0
            if not t_pres_arret(TXA + sg_ * 10.5 - 1.2, ys_ - 1.2, TXA + sg_ * 10.5 + 1.2, ys_ + 1.2): statue_(TXA + sg_ * 10.5, ys_, z)   # des statues qui encadrent l'arrivée de l'escalier
        if xe_s > 405.0:                                                           # l'élargissement est : des parterres, une fontaine ou une loggia
            ya_e = max(y0_, 526.0) + 3.0; yb_e = y1_ - 2.0
            if k_ == 3:                                                            # la loggia : une galerie ouverte à colonnes, un toit-terrasse fleuri, une coupole
                lx0, lx1, ly0, ly1 = 416.0, 454.0, ya_e + 2.0, yb_e - 2.0
                B_MARB.rect(lx0, ly0, lx1, ly1, z, z + 0.3)
                for x_ in np.arange(lx0 + 1.0, lx1 - 0.9, 4.2):
                    for y_c in (ly0 + 1.0, ly1 - 1.0): B_MARB.cyl(x_, y_c, 0.45, z + 0.3, z + 3.2, 8); B_GOLD.cyl(x_, y_c, 0.45, z + 3.2, z + 3.35, 8, r_top=0.65)
                B_MARB.rect(lx0, ly0, lx1, ly1, z + 3.35, z + 3.75); B_GOLD.rect(lx0 - 0.1, ly0 - 0.1, lx1 + 0.1, ly1 + 0.1, z + 3.45, z + 3.55)
                B_BUIS.rect(lx0 + 1.0, ly0 + 1.0, lx1 - 1.0, ly1 - 1.0, z + 3.75, z + 3.9); B_TFL[c_].rect(lx0 + 2.0, ly0 + 2.0, lx1 - 2.0, ly1 - 2.0, z + 3.85, z + 4.0)
                B_DOME.dome((lx0 + lx1) / 2, (ly0 + ly1) / 2, 4.0, z + 3.75, n=16, m=5, squash=0.7); haut_max_ = max(haut_max_, z + 3.75 + 4.0 * SX * 0.7)
                B_TW.rect(lx0 + 1.0, ly0 + 1.0, lx1 - 1.0, ly1 - 1.0, z + 0.3, z + 0.32)
            else:
                xm_e = (405.0 + 460.0) / 2
                parterre_(408.0, ya_e, xm_e - 6.0, yb_e, z, c_); parterre_(xm_e + 6.0, ya_e, 457.0, yb_e, z, c_); fontaine_(xm_e, (ya_e + yb_e) / 2, z, R=3.5); n_p_ += 2; n_f_ += 1
    # PLUS DENSE (Romain, 18 h 41 : « bien dense », « des jolis jardins… des trucs jolis sur les balcons ») : au pied du mur arcadé du fond de chaque terrasse, une
    # rangée de jardinières fleuries (la couleur de la terrasse) et de petits arbres en bac ; des bancs de marbre derrière les parterres, face à la ville
    n_j_ = n_b_ = 0
    for k_ in range(1, 5):
        z = TZ[k_]; y0_ = T_Y[k_]; y1_ = T_Y[k_ + 1] - 1.0; xe_s = t_xe(y1_ - 0.5)
        c_ = next(i_ for i_, b_ in enumerate(B_TFL) if b_.name.endswith(('rose', 'rouge', 'violet', 'jaune')[k_ - 1]))
        xmax_ = (404.0 if k_ in (2, 4) else xe_s) - 2.5                            # (sur l'élargissement est des terrasses 2 et 4 : ses grands parterres vont jusqu'au fond)
        for (xa_, xb_) in ((t_xw(k_) + 4.0, TX0 - 2.5), (TX1 + 2.5, xmax_)):
            x_ = xa_; i_ = 0
            while x_ + 2.0 <= xb_:
                if i_ % 3 == 2: arbre_(x_ + 1.0, y1_ - 1.4, z, r=1.4, h=1.4); x_ += 3.0          # un petit arbre en bac
                else:
                    L_j = min(6.0, xb_ - x_)
                    if L_j >= 2.5:
                        B_MARB.rect(x_, y1_ - 2.4, x_ + L_j, y1_ - 0.3, z, z + 0.45); B_MARB.rect(x_ - 0.15, y1_ - 2.55, x_ + L_j + 0.15, y1_ - 0.15, z + 0.45, z + 0.55)
                        B_TFL[c_].rect(x_ + 0.4, y1_ - 2.0, x_ + L_j - 0.4, y1_ - 0.7, z + 0.5, z + 0.72); n_j_ += 1
                    x_ += L_j + 1.0
                i_ += 1
        ym0_, ym1_ = y0_ + 15.5, y0_ + 21.0                                       # une deuxième rangée de parterres, plus petits, entre les kiosques
        for (xa_, xb_) in ((t_xw(k_) + (5.0 if k_ >= 2 else 2.0), TX0 - 4.0), (TX1 + 4.0, min(t_xe(ym0_), 404.0) - 2.0)):
            x_ = xa_
            while x_ + 5.0 <= xb_:
                L_p = min(8.0, xb_ - x_)
                if any(abs(x_ + L_p / 2 - (TXA + sg_ * 30.0)) < L_p / 2 + 8.5 for sg_ in (-1, 1)) or (k_ >= 2 and abs(x_ + L_p / 2 - 284.0) < L_p / 2 + 5.5) \
                   or t_pres_arret(x_, ym0_, x_ + L_p, ym1_, m=6.5): x_ += 2.0; continue
                parterre_(x_, ym0_, x_ + L_p, ym1_, z, c_); n_p_ += 1; x_ += L_p + 2.5
        yb_c = y0_ + 12.6                                                         # les bancs : derrière la rangée de parterres, tournés vers la ville
        for (xa_, xb_) in ((t_xw(k_) + (5.0 if k_ >= 2 else 2.0), TX0 - 4.0), (TX1 + 4.0, min(t_xe(y0_ + 0.5), 404.0) - 2.0)):
            for x_ in np.arange(xa_ + 6.0, xb_ - 3.0, 14.0):
                if t_pres_arret(x_ - 2.0, yb_c - 1.0, x_ + 2.0, yb_c + 1.0, m=6.5): continue
                B_MARB.box(x_, yb_c, 4.0, 1.0, z, z + 0.42); B_MARB.box(x_, yb_c + 0.45, 4.0, 0.25, z + 0.42, z + 0.85)
                for sx_ in (-1.85, 1.85): B_MARB.box(x_ + sx_, yb_c + 0.1, 0.3, 1.2, z, z + 0.62)
                n_b_ += 1
    print('les terrasses : plus dense :', n_j_, 'jardinieres au fond,', n_b_, 'bancs ;', n_arc_c_, 'arches sur les murs de cote')
    # le haut : de petites colonnes dorées aux deux côtés de l'arrivée sur le parvis
    print('les terrasses du palais : niveaux', [round(z_, 2) for z_ in TZ], '; murs en y', [round(y_, 1) for y_ in T_Y], ';', n_p_, 'parterres,', n_k_, 'kiosques,',
          n_f_, 'fontaines,', n_a_, 'petits arbres ;', n_arc_t_, 'arches ;', nb_, 'bouts de balustrade ; le plus haut toit :', round(haut_max_, 2), 'm (le parvis :', round(TZ_HAUT, 2), ')')
    # ---------- LE TOUR DES TERRASSES (Romain, 21 h 03 – 21 h 23) : à gauche (E2, E3, E4, plus haut) et à droite, côté de l'eau (W1, W2, W3) ----------
    def coul_(nom_c): return next(i_ for i_, b_ in enumerate(B_TFL) if b_.name.endswith(nom_c))
    def vider_(rects, faces_de=(), z_min=-99.0, z_max=99.0):
        """enlève ce qui était là (plantes, murets, balustrades, rochers de la grotte…) : chaque morceau dont le milieu est dans un des rectangles ; pour les
        grands objets de faces_de (la voûte de la grotte, le canal du bassin), les faces dont le milieu y est"""
        n_ = 0
        for ob_ in list(bpy.data.objects):
            if ob_.type != 'MESH' or ob_.name in ('Terrain', 'Voute', 'Grand canal') or ob_.name.startswith(('Terrasse ouest', 'Terrasse est', 'Montee du palais')): continue
            if any(c_.name.startswith(('07', '08')) for c_ in ob_.users_collection): continue
            me_o = ob_.data; nv_o = len(me_o.vertices)
            if not nv_o: continue
            co_o = np.empty(nv_o * 3); me_o.vertices.foreach_get('co', co_o); co_o = co_o.reshape(-1, 3)
            M_o = np.array(ob_.matrix_world); co_o = co_o @ M_o[:3, :3].T + M_o[:3, 3]; px_o = co_o[:, 0] / SX + CX; py_o = CY - co_o[:, 1] / SX
            if not any(((px_o > r_[0] - 2) & (px_o < r_[2] + 2) & (py_o > r_[1] - 2) & (py_o < r_[3] + 2)).any() for r_ in rects): continue
            bm_o = bmesh.new(); bm_o.from_mesh(me_o); bm_o.verts.ensure_lookup_table()
            if ob_.name in faces_de:
                sup_o = [f_ for f_ in bm_o.faces if any(r_[0] <= px_o[[v_.index for v_ in f_.verts]].mean() <= r_[2] and r_[1] <= py_o[[v_.index for v_ in f_.verts]].mean() <= r_[3] for r_ in rects)]
                bmesh.ops.delete(bm_o, geom=sup_o, context='FACES'); n_ += len(sup_o)
            else:
                ed_o = np.array([[e_.verts[0].index, e_.verts[1].index] for e_ in bm_o.edges], dtype=np.int64).reshape(-1, 2)
                nc_o, lab_o = connected_components(coo_matrix((np.ones(len(ed_o)), (ed_o[:, 0], ed_o[:, 1])), shape=(nv_o, nv_o)), directed=False)
                cx_o = np.zeros(nc_o); cy_o = np.zeros(nc_o); cz_o = np.zeros(nc_o); nn_o = np.bincount(lab_o, minlength=nc_o).astype(float)
                np.add.at(cx_o, lab_o, px_o); np.add.at(cy_o, lab_o, py_o); np.add.at(cz_o, lab_o, co_o[:, 2]); cx_o /= nn_o; cy_o /= nn_o; cz_o /= nn_o
                sup_c = np.zeros(nc_o, bool)
                for r_ in rects: sup_c |= (cx_o >= r_[0]) & (cx_o <= r_[2]) & (cy_o >= r_[1]) & (cy_o <= r_[3]) & (cz_o >= z_min) & (cz_o <= z_max)
                if not sup_c.any(): bm_o.free(); continue
                bmesh.ops.delete(bm_o, geom=[bm_o.verts[i_] for i_ in np.nonzero(sup_c[lab_o])[0]], context='VERTS'); n_ += int(sup_c.sum())
            bm_o.to_mesh(me_o); bm_o.free(); me_o.update()
        return n_
    def balu_bord_(xa, ya, xb, yb, z, c=None):
        t_balu(xa, ya, z + 0.12, xb, yb, z + 0.12, fleurs=c)
    # 1. À GAUCHE : E2 + E3 (au niveau de la terrasse 3), E4 (au niveau de la terrasse 4)
    n_v_e = vider_([(r_[0], r_[1], r_[2], min(r_[3], 637.0)) for r_ in E_RECTS], z_min=-5.0)
    B_TMUR.rect(460.0, 524.0, 462.0, 543.0, TZ[2] - 0.3, TZ[3])                          # le mur entre la terrasse 2 (plus bas) et E2, face à l'ouest
    ARC_H = TZ[3] - TZ[2] - 0.25; ARC_REF = TZ[2]
    n_arc_e = mur_arcades(460.0, 543.0, 460.0, 524.0, -1, 0, lambda t: TZ[3] - 0.02, lambda t: TZ[2], baie=8.0, k_max=0)
    B_TMUR.rect(460.0, 574.0, 498.0, 576.0, TZ[3] - 0.3, TZ[4])                          # le mur de devant de E4 (dans le prolongement du mur 4)
    ARC_H = TZ[4] - TZ[3] - 0.25; ARC_REF = TZ[3]
    n_arc_e += mur_arcades(462.0, 574.0, 498.0, 574.0, 0, -1, lambda t: TZ[4] - 0.02, lambda t: TZ[3], baie=8.0, k_max=0)
    for (x0_, y0_, x1_, y1_, k_) in E_RECTS:                                             # vers l'est : un mur à arcades jusqu'au sol de la ville de l'est
        segs_ = []
        for ya_s in np.arange(y0_, y1_ - 0.1, 8.0):
            yb_s = min(ya_s + 8.0, y1_); b_s = min(sol_terrain(x1_ + 3.0, y_q) for y_q in np.linspace(ya_s, yb_s, 4)); segs_.append((ya_s, yb_s, b_s))
        for (ya_s, yb_s, b_s) in segs_:
            if b_s < TZ[k_] - 0.4: B_TMUR.rect(x1_, ya_s - (1.0 if ya_s == y0_ else 0.0), x1_ + 2.0, yb_s + (1.0 if yb_s == y1_ else 0.0), b_s - 0.5, TZ[k_])
            if b_s < TZ[k_] - 1.0: balu_bord_(x1_ - 0.45, ya_s + (0.45 if ya_s == y0_ else 0.0), x1_ - 0.45, yb_s - (0.45 if yb_s == y1_ else 0.0), TZ[k_])
        b_min = min(b_s for (_, _, b_s) in segs_)
        if TZ[k_] - b_min >= 2.0:
            ARC_H = 3.0; ARC_REF = TZ[k_] - 0.3 - ARC_H * math.ceil((TZ[k_] - 0.3 - b_min) / ARC_H)
            n_arc_e += mur_arcades(x1_ + 2.0, y0_, x1_ + 2.0, y1_, 1, 0, lambda t, k_=k_: TZ[k_] - 0.02, lambda t, x1_=x1_, y0_=y0_, y1_=y1_: sol_terrain(x1_ + 3.0, y0_ + (y1_ - y0_) * t), baie=8.0)
    balu_bord_(462.45, 526.45, 462.45, 542.55, TZ[3], coul_('violet'))                  # au bord de E2, au-dessus de la terrasse 2
    balu_bord_(460.5, 575.45, 495.55, 575.45, TZ[4], coul_('jaune'))                     # au bord de E4, au-dessus de E3
    z = TZ[3]                                                                          # les jardins de E2 + E3 : un kiosque, des parterres violets, des arbres, des bancs
    haut_max_ = max(haut_max_, kiosque_(479.0, 551.0, z))
    for (a_, b_, c_q, d_) in ((465.0, 529.0, 475.0, 538.0), (483.0, 529.0, 493.0, 538.0), (465.0, 563.0, 475.0, 572.0), (483.0, 563.0, 493.0, 572.0)):
        parterre_(a_, b_, c_q, d_, z, coul_('violet')); n_p_ += 1
    for (x_, y_q) in ((465.5, 551.0), (492.5, 551.0), (479.0, 541.0)): arbre_(x_, y_q, z); n_a_ += 1
    z = TZ[4]                                                                          # les jardins de E4 : une fontaine, des parterres jaunes, des statues, des arbres
    fontaine_(478.0, 612.0, z); n_f_ += 1
    for (a_, b_, c_q, d_) in ((464.0, 580.0, 476.0, 590.0), (481.0, 580.0, 493.0, 590.0), (464.0, 597.0, 474.0, 605.0), (482.0, 597.0, 492.0, 605.0),
                              (464.0, 622.0, 474.0, 634.0), (482.0, 622.0, 492.0, 634.0)):
        parterre_(a_, b_, c_q, d_, z, coul_('jaune')); n_p_ += 1
    for (x_, y_q) in ((469.0, 614.0), (487.0, 614.0)): statue_(x_, y_q, z)
    for (x_, y_q) in ((478.0, 600.0), (478.0, 626.0), (466.0, 594.0), (490.0, 594.0)): arbre_(x_, y_q, z); n_a_ += 1
    # 2. À DROITE, CÔTÉ DE L'EAU : W1, W2, W3, qui descendent vers l'ouest depuis la terrasse ouest du temple (18,07 m), au-dessus de la gorge du canal (là où
    # était l'entrée de la grotte) ; le canal passe dessous et sort par les grandes arches du mur nord ; l'eau du grand bassin passe sous W2 et W1 et tombe en
    # cascade par une arche du mur nord, dans le canal. Les marches : une volée de 17 marches de chaque terrasse à la suivante, le long de son mur.
    WX = [250.0, 234.0, 212.0, 196.0]; WZ = [18.07, TZ[5], TZ[4], TZ[3]]; WY0, WY1 = 607.0, 655.0
    W_RECTS = [(WX[k_ + 1], WY0, WX[k_], WY1, k_ + 1) for k_ in range(3)]
    n_v_w = vider_([(WX[3] - 1.0, WY0 - 1.0, WX[0] - 0.4, WY1)], faces_de=('Grotte : la voute (le dessus de la colline)', 'Le grand bassin d Elyra : le canal'))
    def sol_w(x, y): return sol_terrain(x, y)
    for (x0_, y0_, x1_, y1_, k_) in W_RECTS:
        z_ = WZ[k_]; B_TW.rect(x0_, y0_, x1_, y1_, z_ - 0.3, z_)
        B_TMUR.rect(x0_ - 2.0, y0_ - 2.0, x1_, y0_, min(sol_w(x_, y0_ - 3.0) for x_ in np.arange(x0_ - 2.0, x1_ + 0.1, 2.0)) - 0.5, z_)       # le mur nord (sur la gorge)
        B_TMUR.rect(x0_ - 2.0, y0_ - 2.0, x0_, y1_ + 2.0, min(sol_w(x0_ - 3.0, y_q) for y_q in np.arange(y0_, y1_ + 0.1, 4.0)) - 0.5, z_)   # le mur ouest
        if not (k_ == 2):                                                              # le mur sud (contre le rocher de la grotte) ; sous W2 : l'eau du bassin entre
            B_TMUR.rect(x0_ - 2.0, y1_, x1_, y1_ + 2.0, -7.5, z_)
        else:
            B_TMUR.rect(x0_ - 2.0, y1_, x1_, y1_ + 2.0, 12.25, z_); B_TMUR.rect(x0_ - 2.0, y1_, x0_ + 1.0, y1_ + 2.0, -7.5, 12.25); B_TMUR.rect(x1_ - 2.0, y1_, x1_, y1_ + 2.0, -7.5, 12.25)
        # les arcades du mur nord : trois étages (grandes en bas, les pieds dans la gorge, puis moyennes, puis petites)
        zb_w = min(sol_w(x_, y0_ - 4.0) for x_ in np.arange(x0_, x1_ + 0.1, 2.0)) + 0.2; H_w = z_ - zb_w
        for (r0_, r1_, bb_) in ((zb_w, zb_w + H_w * 0.45, 14.0), (zb_w + H_w * 0.45, zb_w + H_w * 0.78, 10.0), (zb_w + H_w * 0.78, z_, 7.0)):
            ARC_REF, ARC_H = r0_, r1_ - r0_ - 0.25
            n_arc_e += mur_arcades(x0_ - 2.0, y0_ - 2.0, x1_, y0_ - 2.0, 0, -1, lambda t, r1_=r1_: r1_ - 0.02, lambda t, r0_=r0_: r0_, baie=bb_, k_max=0)
        # le mur ouest : la plus basse (W3) domine la gorge : trois étages aussi ; les autres : un rang, au-dessus de la terrasse suivante
        if k_ == 3:
            zb_w = min(sol_w(x0_ - 4.0, y_q) for y_q in np.arange(y0_, y1_ + 0.1, 2.0)) + 0.2; H_w = z_ - zb_w
            etages_ = ((zb_w, zb_w + H_w * 0.45, 14.0), (zb_w + H_w * 0.45, zb_w + H_w * 0.78, 10.0), (zb_w + H_w * 0.78, z_, 7.0))
        else: etages_ = ((WZ[k_ + 1], z_, 8.0),)
        for (r0_, r1_, bb_) in etages_:
            ARC_REF, ARC_H = r0_, r1_ - r0_ - 0.25
            n_arc_e += mur_arcades(x0_ - 2.0, y1_ + 2.0, x0_ - 2.0, y0_ - 2.0, -1, 0, lambda t, r1_=r1_: r1_ - 0.02, lambda t, r0_=r0_: r0_, baie=bb_, k_max=0)
    # les volées : de chaque niveau au suivant, sur la terrasse du bas, le long du mur de celle du haut (x de X - 6 à X) ; en haut, un palier collé au niveau d'en haut
    for k_ in range(3):
        xs1 = WX[k_]; xs0 = xs1 - 6.0; zh = WZ[k_]; zl = WZ[k_ + 1]; n_m = 17; ya_v = WY1 - 3.5 - 16 * GE_T; yb_v = WY1 - 3.5
        B_TW.rect(xs0, yb_v, xs1, WY1 - 0.5, zl - 0.3, zh)                                      # le palier du haut
        for i_ in range(1, n_m):
            zm_ = zh - (zh - zl) / n_m * i_; B_TW.rect(xs0, yb_v - i_ * GE_T, xs1, yb_v - (i_ - 1) * GE_T, zl - 0.3, zm_)
        t_balu(xs0 + 0.45, ya_v, zl + 0.12, xs0 + 0.45, yb_v, zh + 0.12, crist=(True, False))   # la balustrade du côté du vide
        balu_bord_(xs0 + 0.45, yb_v, xs0 + 0.45, WY1 - 0.95, zh)
    # les balustrades des bords (nord, ouest, sud), avec des vasques ; la terrasse ouest du temple : ouverte en haut de la première volée
    vider_([(248.5, WY1 - 4.5, 252.5, WY1 + 0.5)], z_min=17.0)
    for (x0_, y0_, x1_, y1_, k_) in W_RECTS:
        z_ = WZ[k_]; c_w = coul_(('orange', 'jaune', 'violet')[k_ - 1])
        balu_bord_(x0_ + 0.45, y0_ + 0.45, x1_ - 0.45, y0_ + 0.45, z_, c_w)
        balu_bord_(x0_ + 0.45, y0_ + 0.45, x0_ + 0.45, (y1_ - 4.0) if k_ < 3 else y1_ - 0.45, z_, c_w)
        balu_bord_(x0_ + 0.45, y1_ - 0.45, x1_ - 6.45, y1_ - 0.45, z_)
        # les jardins : des parterres, une fontaine ou des statues, des arbres, des bancs (pas de kiosque : ils dépasseraient le parvis)
        xa_j, xb_j = x0_ + 2.0, x1_ - 8.0
        parterre_(xa_j, y0_ + 3.0, xb_j, y0_ + 13.0, z_, c_w); parterre_(xa_j, y1_ - 13.0, xb_j, y1_ - 4.0, z_, c_w); n_p_ += 2
        xm_j = (xa_j + xb_j) / 2
        if xb_j - xa_j >= 9.0: fontaine_(xm_j, (y0_ + y1_) / 2, z_, R=3.5); n_f_ += 1
        else: statue_(xm_j, (y0_ + y1_) / 2, z_)
        for y_q in (y0_ + 16.5, y1_ - 16.5): arbre_(xa_j + 0.5, y_q, z_); arbre_(xb_j - 0.5, y_q, z_); n_a_ += 2
    B_TMUR.rect(WX[0], WY0 - 2.0, WX[0] + 2.0, 618.0, min(sol_w(WX[0] + 1.0, y_q) for y_q in np.arange(WY0, 618.1, 2.0)) - 0.5, WZ[1])   # le coin de W1 sur la gorge
    balu_bord_(WX[0] - 0.45, WY0 + 0.45, WX[0] - 0.45, 617.5, WZ[1])
    # la cascade : l'eau du bassin, passée sous les terrasses, tombe d'une arche du mur nord de W1 dans le canal
    xc0, xc1 = 242.0, 249.0; zc_h = 12.0
    B_NICHE.box((xc0 + xc1) / 2, WY0 - 2.3, xc1 - xc0 + 0.6, 0.3, zc_h - 0.2, zc_h + 1.4)
    B_MARB.rect(xc0 - 0.6, WY0 - 3.6, xc1 + 0.6, WY0 - 2.0, zc_h - 0.35, zc_h - 0.1)
    B_EAU.rect(xc0, WY0 - 3.5, xc1, WY0 - 2.0, zc_h - 0.15, zc_h)
    B_EAU.rect(xc0 + 0.2, WY0 - 3.9, xc1 - 0.2, WY0 - 3.5, -6.45, zc_h - 0.05)
    # ---------- AUTOUR DE LA MAISON RONDE (Romain, 21 h 47 : « répare tous les bugs autour de la maison ronde… il est entouré de murs… enlève tout ça… il faut
    # vraiment que tout soit comblé ») : plus de murs de soutènement (ils montaient jusqu'à 18 m, contre ce qui restait de l'ancienne falaise) ; au sud de la
    # maison, la bande S1 (de x 404 à 480, jusqu'aux terrasses) est mise au niveau de la terrasse 2, qu'elle prolonge : des parterres, une fontaine, des arbres ;
    # la maison ronde la domine de 66 cm (des balustrades, deux petits escaliers) ; à l'est, contre le plateau de la ville de l'est, un mur à arcades.
    n_v_mr = 0
    if MAISON_RONDE:
        S1_Z = TZ[2]
        def mr_garde_(cx, cy): return bool(mr_terrasse(cx, cy))
        # ce qui était là (les murs, les rochers fleuris, les jardinières de l'ancienne falaise) — pas ce qui est sur la terrasse de la maison
        for ob_ in list(bpy.data.objects):
            if ob_.type != 'MESH' or ob_.name in ('Terrain', 'Voute') or ob_.name.startswith(('La maison ronde', 'Montee du palais', 'Maison ', 'Arsenal')): continue
            if any(c_.name.startswith(('02', '07', '08')) for c_ in ob_.users_collection): continue
            me_o = ob_.data; nv_o = len(me_o.vertices)
            if not nv_o: continue
            co_o = np.empty(nv_o * 3); me_o.vertices.foreach_get('co', co_o); co_o = co_o.reshape(-1, 3); px_o = co_o[:, 0] / SX + CX; py_o = CY - co_o[:, 1] / SX
            if not (((px_o > 402) & (px_o < 484) & (py_o > 428) & (py_o < 528))).any(): continue
            ed_o = np.empty(len(me_o.edges) * 2, dtype=np.int64); me_o.edges.foreach_get('vertices', ed_o); ed_o = ed_o.reshape(-1, 2)
            nc_o, lab_o = connected_components(coo_matrix((np.ones(len(ed_o)), (ed_o[:, 0], ed_o[:, 1])), shape=(nv_o, nv_o)), directed=False)
            nn_o = np.bincount(lab_o, minlength=nc_o).astype(float); cx_o = np.bincount(lab_o, px_o, nc_o) / nn_o; cy_o = np.bincount(lab_o, py_o, nc_o) / nn_o
            ex_o = np.zeros(nc_o); np.maximum.at(ex_o, lab_o, np.abs(px_o - cx_o[lab_o]) + np.abs(py_o - cy_o[lab_o]))
            dans_ = (((cx_o >= 404) & (cx_o <= 480) & (cy_o >= 483) & (cy_o <= 526)) | ((cx_o >= 476) & (cx_o <= 482) & (cy_o >= 430) & (cy_o <= 483))) & (ex_o < 40)
            dans_ &= ~np.array([mr_garde_(cx_o[c_], cy_o[c_]) for c_ in range(nc_o)])
            if not dans_.any(): continue
            bm_o = bmesh.new(); bm_o.from_mesh(me_o); bm_o.verts.ensure_lookup_table()
            bmesh.ops.delete(bm_o, geom=[bm_o.verts[i_] for i_ in np.nonzero(dans_[lab_o])[0]], context='VERTS'); bm_o.to_mesh(me_o); bm_o.free(); me_o.update(); n_v_mr += int(dans_.sum())
        # le terrain : S1 au niveau de la terrasse 2 ; entre la maison et le mur est, au niveau de la maison
        me_t = bpy.data.objects['Terrain'].data; co_t = np.empty(len(me_t.vertices) * 3); me_t.vertices.foreach_get('co', co_t); co_t = co_t.reshape(-1, 3)
        zt_ = co_t[:, 2].reshape(NYT_, NXT_)
        s1_ = (GXn_ >= 404.0) & (GXn_ <= 480.5) & (GYn_ >= 483.0) & (GYn_ <= 526.0) & ~mr_terrasse(GXn_, GYn_)
        zt_[s1_] = S1_Z - 0.35
        e0_ = (GXn_ >= 476.0) & (GXn_ <= 480.5) & (GYn_ >= 430.0) & (GYn_ < 483.0); zt_[e0_] = MR_Z - 0.4
        co_t[:, 2] = zt_.ravel(); me_t.vertices.foreach_set('co', co_t.ravel()); me_t.update()
        B_TW.rect(404.0, 483.0, 480.0, 526.0, S1_Z - 0.3, S1_Z)
        # à l'ouest, au-dessus de la terrasse 1 : un mur à arcades, une balustrade
        B_TMUR.rect(404.0, 483.0, 406.0, 511.0, TZ[1] - 0.3, S1_Z)
        ARC_REF, ARC_H = TZ[1], S1_Z - TZ[1] - 0.25
        n_arc_e += mur_arcades(404.0, 511.0, 404.0, 483.0, -1, 0, lambda t: S1_Z - 0.02, lambda t: TZ[1], baie=8.0, k_max=0)
        balu_bord_(406.45, 483.45, 406.45, 510.55, S1_Z, coul_('rouge'))
        # au nord-ouest, au-dessus de l'esplanade du marché (x 404 à 409) : un mur, une balustrade
        B_TMUR.rect(404.0, 481.0, 409.0, 483.0, min(sol_terrain(x_, 480.0) for x_ in (404.0, 406.0, 408.0)) - 0.5, S1_Z)
        balu_bord_(404.5, 483.45, 408.6, 483.45, S1_Z)
        # la maison ronde domine S1 de 66 cm : des balustrades au bord de sa terrasse, deux petits escaliers (4 marches)
        def petit_esc_(x0, x1, y_haut, sens):
            for i_ in range(1, 4):
                zm_ = MR_Z - (MR_Z - S1_Z) / 4 * i_; ya_ = y_haut + sens * (i_ - 1) * 1.5; yb_ = y_haut + sens * i_ * 1.5
                B_TW.rect(x0, min(ya_, yb_), x1, max(ya_, yb_), S1_Z - 0.3, zm_)
        petit_esc_(418.0, 424.0, 483.0, 1); petit_esc_(450.0, 456.0, 521.0, 1)
        balu_bord_(409.5, 482.55, 417.5, 482.55, MR_Z); balu_bord_(424.5, 482.55, 429.5, 482.55, MR_Z); balu_bord_(429.55, 483.0, 429.55, 500.0, MR_Z)
        arc_ = [a_ for a_ in np.linspace(math.radians(8.0), math.radians(166.0), 25)]
        for a0_, a1_ in zip(arc_[:-1], arc_[1:]):
            if abs(math.degrees((a0_ + a1_) / 2) - 90.0) < 8.0: continue                     # (l'escalier du sud)
            xa_, ya_ = MR_HC[0] + 25.55 * math.cos(a0_), MR_HC[1] + 25.55 * math.sin(a0_); xb_, yb_ = MR_HC[0] + 25.55 * math.cos(a1_), MR_HC[1] + 25.55 * math.sin(a1_)
            if min(xa_, xb_) < 429.5: continue
            balustre_seg(xa_, ya_, MR_Z + 0.12, xb_, yb_, MR_Z + 0.12, MR_Z - 0.5, pil=(True, False)); nb_ += 1
        # à l'est, contre le plateau de la ville de l'est : un mur à arcades (deux rangs), de y 430 à 526
        for (xw_, ya_w, yb_w, zb_w) in ((476.0, 430.0, 483.0, MR_Z), (480.0, 483.0, 526.0, S1_Z)):
            for ya_s in np.arange(ya_w, yb_w - 0.1, 6.0):
                yb_s = min(ya_s + 6.0, yb_w); zh_s = max(sol_terrain(483.5, y_q) for y_q in np.linspace(ya_s, yb_s, 4))
                if zh_s > zb_w + 0.3: B_TMUR.rect(xw_, ya_s, 482.0, yb_s, zb_w - 0.5, zh_s + 0.1); B_MARB.rect(xw_ - 0.1, ya_s, 482.2, yb_s, zh_s + 0.1, zh_s + 0.35)
            ARC_REF, ARC_H = zb_w, 2.8
            n_arc_e += mur_arcades(xw_, yb_w, xw_, ya_w, -1, 0, lambda t, ya_w=ya_w, yb_w=yb_w: sol_terrain(483.5, yb_w + (ya_w - yb_w) * t), lambda t, zb_w=zb_w: zb_w, baie=8.0)
        # au nord de E2 (plus haut que S1) : un mur à arcades et une balustrade
        B_TMUR.rect(462.0, 524.0, 480.0, 526.0, S1_Z - 0.3, TZ[3])
        ARC_REF, ARC_H = S1_Z, TZ[3] - S1_Z - 0.25
        n_arc_e += mur_arcades(462.0, 524.0, 480.0, 524.0, 0, -1, lambda t: TZ[3] - 0.02, lambda t: S1_Z, baie=8.0, k_max=0)
        balu_bord_(462.45, 526.45, 479.5, 526.45, TZ[3], coul_('violet'))
        # les jardins de S1 (des fleurs rouges, comme la terrasse 2) : à l'ouest, une fontaine entre quatre parterres ; des arbres, des bancs
        z = S1_Z; c_s = coul_('rouge')
        fontaine_(416.0, 505.0, z, R=3.5); n_f_ += 1
        for (a_, b_, c_q, d_) in ((407.5, 490.0, 414.5, 498.0), (417.5, 490.0, 427.0, 498.0), (407.5, 512.0, 414.5, 522.0), (417.5, 512.0, 427.0, 522.0)):
            parterre_(a_, b_, c_q, d_, z, c_s); n_p_ += 1
        for (x_, y_q) in ((409.0, 505.0), (424.0, 505.0), (473.0, 512.0), (477.0, 519.0), (433.0, 512.0)): arbre_(x_, y_q, z); n_a_ += 1
    ARC_REF, ARC_H = ARC_AV_
    print('le tour des terrasses : a gauche', len(E_RECTS), 'terrasses (', n_v_e, 'morceaux enleves ) ; a droite 3 terrasses sur la gorge (', n_v_w,
          'morceaux enleves ) ;', n_arc_e, 'arches ; autour de la maison ronde :', n_v_mr, 'morceaux enleves')
    for b_ in (B_TW, B_TMUR, B_MARB, B_NICHE, B_BUIS, B_BCRI, B_DOME, B_GOLD, B_PARB, B_JTRO, B_EAU) + tuple(B_TFL): b_.flush()
    B_MARB, B_NICHE, B_BUIS, B_TFL, B_BCRI, B_DOME, B_GOLD, B_PARB, B_JTRO, B_EAU, vu_combat = B_AV_
    # les arrêts de la montée : le pied (sur le marché, ne bouge pas), les deux grands paliers du milieu, le haut (au bord du parvis, reculé avec lui)
    # (sur la terrasse, juste à côté du palier : sur le palier même, à 1 m de l'arrêt on serait sur une marche)
    for key, (ya_, yb_, z_) in (('gW', T_PALIERS[1]), ('k', T_PALIERS[3])):
        SP[key] = list(T_ARRET[key]); SPX[key] = T_ARRET[key]; ZS[key] = z_
    MT_CHEMINS = {('m4', 'gW'): [SPX['m4'], (TXA, TY0 - 5.0), (TXA, (T_PALIERS[1][0] + T_PALIERS[1][1]) / 2), SPX['gW']],
                  ('gW', 'k'): [SPX['gW'], (TXA, (T_PALIERS[1][0] + T_PALIERS[1][1]) / 2), (TXA, (T_PALIERS[3][0] + T_PALIERS[3][1]) / 2), SPX['k']],
                  ('k', 'gA'): [SPX['k'], (TXA, (T_PALIERS[3][0] + T_PALIERS[3][1]) / 2), SPX['gA']]}

# ---------- LES VIDES COMBLÉS (Romain, 12 décembre, 21 h 47 : « toutes les zones où il n'y a rien, tu combles, tu mets des terrasses, des arcades, tu mets un
# peu ce que tu veux… des massifs de fleurs. Et il faut que tous les trous soient comblés ») ----------
# On regarde la maquette d'en haut, tous les 40 cm : là où l'on voit le sol nu (du rocher à plat ou en pente douce, pas une paroi), à au moins 40 cm de tout le
# reste (chemins, maisons, murs, eau), on pose des jardins : de grands et petits parterres à bordure de marbre (des fleurs de toutes les couleurs), de petits
# arbres en bac, des fontaines ; sur une pente, le parterre est posé sur un socle de marbre (une petite terrasse). Rien sur les parois ni sur la roche trop
# raide. Rien de ce qu'on verrait sur l'image des combats (vu_combat). Pas de maison : chaque maison doit avoir sa porte et son chemin (règles 8 et 9).
VIDES_COMBLES = RECUL_PALAIS
if VIDES_COMBLES:
    for c_ in bpy.data.collections:
        if c_.name.startswith('07'): c_.hide_viewport = True
    dg_v = bpy.context.evaluated_depsgraph_get(); dg_v.update()
    PV = 2.0; vx_ = np.arange(-230.0, 910.0, PV); vy_ = np.arange(-230.0, Y0 + (NYT_ - 1) * ST - 6.0, PV)
    KV = np.zeros((len(vy_), len(vx_)), np.int8); HV = np.zeros((len(vy_), len(vx_)))
    for j_, y_ in enumerate(vy_):
        for i_, x_ in enumerate(vx_):
            ok_, loc_, nrm_, idx_, ob_, mtx_ = sc.ray_cast(dg_v, Vector((wx(x_), wy(y_), 300.0)), Vector((0, 0, -1)))
            if not ok_: continue
            ob_ = ob_.original if hasattr(ob_, 'original') else ob_
            if ob_.name == 'Terrain':
                mi_ = ob_.data.polygons[idx_].material_index; KV[j_, i_] = 1 if (mi_ == 0 and nrm_.z > 0.9) else 2; HV[j_, i_] = loc_.z
            elif any(c_.name.startswith('02') for c_ in ob_.users_collection): KV[j_, i_] = 4
            else: KV[j_, i_] = 3
    for c_ in bpy.data.collections:
        if c_.name.startswith('07'): c_.hide_viewport = False
    from scipy import ndimage as ndi_v
    LIBRE_V = (KV == 1) & ~ndi_v.binary_dilation((KV == 3) | (KV == 4), iterations=1)
    PRIS_V = ~LIBRE_V
    def v_pris(j0, i0, nj, ni):
        if j0 < 0 or i0 < 0 or j0 + nj > PRIS_V.shape[0] or i0 + ni > PRIS_V.shape[1]: return True
        return bool(PRIS_V[j0:j0 + nj, i0:i0 + ni].any())
    def v_vu(x0, y0, x1, y1, z):
        """est-ce qu'on le verrait sur l'image des combats (dans le plan d'avant, avec ce que le recul a fait)"""
        for (x_, y_) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, (y0 + y1) / 2)):
            yo_ = float(recul_inv(x_, y_))
            if vu_combat(x_, yo_, z + KZ * float(recul_dy(x_, yo_)), 0.05): return True
        return False
    B_AV_V = (B_MARB, B_BUIS, B_TFL, B_PARB, B_JTRO, B_EAU, B_GOLD)
    B_MARB = Batch('Jardins des vides : bordures, socles, bacs (marbre)', M['temple'], C_DEC)
    B_BUIS = Batch('Jardins des vides : buis', M['buisson'], C_JAR, smooth=True)
    B_TFL = [Batch('Jardins des vides : fleurs ' + b_.name.split('fleurs ')[-1], b_.mat, C_JAR) for b_ in B_AV_V[2]]
    B_PARB = Batch('Jardins des vides : petits arbres', M['petit_arbre'], C_JAR, smooth=True)
    B_JTRO = Batch('Jardins des vides : troncs', M['tronc'], C_JAR)
    B_EAU = Batch('Jardins des vides : eau des fontaines', M['eau'], C_EAU)
    B_GOLD = Batch('Jardins des vides : dorures', M['gold'], C_DEC)
    rv_ = random.Random(1212); n_vp = n_va = n_vf = n_vm = n_vs = n_vvu = 0
    # chaque coin de jardin (un morceau d'un seul tenant du sol nu) a sa couleur de fleurs (comme les terrasses : une couleur par jardin ; ni bleu ni blanc) ;
    # ses parterres sont tous pareils, en rangs (un jardin à la française), une fontaine au milieu s'il y a la place, de petits arbres dans les coins qui restent
    COUL_V = [i_ for i_, b_ in enumerate(B_TFL) if b_.name.endswith(('rouge', 'jaune', 'orange', 'rose', 'violet'))]
    ZONES_V, NZ_V = ndi_v.label(LIBRE_V, structure=np.ones((3, 3)))
    TZ_V = ndi_v.find_objects(ZONES_V)
    def v_pose(sorte_, j_, i_, nj_, ni_, c_):
        global n_vp, n_va, n_vf, n_vm, n_vs, n_vvu
        if v_pris(j_, i_, nj_, ni_): return False
        hs_ = HV[j_:j_ + nj_, i_:i_ + ni_]; zmin_, zmax_ = float(hs_.min()), float(hs_.max())
        if zmax_ - zmin_ > 1.0: return False
        x0_, y0_ = vx_[i_] - PV / 2 + 0.2, vy_[j_] - PV / 2 + 0.2; x1_, y1_ = x0_ + ni_ * PV - 0.4, y0_ + nj_ * PV - 0.4; z_ = zmax_ + 0.02
        if v_vu(x0_, y0_, x1_, y1_, z_ + {'fontaine': 1.9, 'arbre': 2.6, 'parterre': 0.6, 'massif': 0.5}[sorte_]): n_vvu += 1; return False
        if zmax_ - zmin_ > 0.12: B_MARB.rect(x0_ - 0.1, y0_ - 0.1, x1_ + 0.1, y1_ + 0.1, zmin_ - 0.3, z_); n_vs += 1     # sur la pente : un socle (une petite terrasse)
        cx_, cy_ = (x0_ + x1_) / 2, (y0_ + y1_) / 2
        if sorte_ == 'fontaine': fontaine_(cx_, cy_, z_, R=min(x1_ - x0_, y1_ - y0_) / 2); n_vf += 1
        elif sorte_ == 'arbre': arbre_(cx_, cy_, z_); n_va += 1
        elif sorte_ == 'parterre': parterre_(x0_, y0_, x1_, y1_, z_, c_); n_vp += 1
        else:
            B_MARB.rect(x0_, y0_, x1_, y1_, z_ - 0.05, z_ + 0.15); B_BUIS.blob(cx_, cy_, z_ + 0.3, 0.32, 0.8)
            for k_ in range(3): B_TFL[c_].blob(cx_ + rv_.uniform(-0.7, 0.7), cy_ + rv_.uniform(-0.7, 0.7), z_ + 0.35, 0.14, 0.8)
            n_vm += 1
        PRIS_V[max(0, j_ - 1):j_ + nj_ + 1, max(0, i_ - 1):i_ + ni_ + 1] = True           # (et une allée de 40 cm autour)
        return True
    for zi_, sl_ in enumerate(TZ_V):
        if sl_ is None: continue
        c_ = COUL_V[(zi_ * 7 + 3) % len(COUL_V)]; dj_, di_ = sl_[0].stop - sl_[0].start, sl_[1].stop - sl_[1].start
        nb_ = (4, 3) if di_ >= dj_ else (3, 4)                                         # (les parterres dans le sens du jardin)
        if (ZONES_V[sl_] == zi_ + 1).sum() > 180:                                     # une fontaine au milieu des grands jardins
            jj_, ii_ = np.argwhere(ZONES_V[sl_] == zi_ + 1).mean(0).astype(int)
            for (dj2, di2) in ((0, 0), (-3, 0), (3, 0), (0, -3), (0, 3), (-3, -3), (3, 3)):
                if v_pose('fontaine', sl_[0].start + jj_ - 3 + dj2, sl_[1].start + ii_ - 3 + di2, 7, 7, c_): break
        for (sorte_, nj_, ni_) in (('parterre',) + nb_, ('arbre', 2, 2), ('massif', 2, 2)):
            for j_ in range(sl_[0].start, sl_[0].stop):
                for i_ in range(sl_[1].start, sl_[1].stop):
                    if ZONES_V[j_, i_] == zi_ + 1 and not PRIS_V[j_, i_]:
                        if sorte_ == 'arbre' and (j_ // 3 + i_ // 3) % 2: continue
                        v_pose(sorte_, j_, i_, nj_, ni_, c_)
    for b_ in (B_MARB, B_BUIS, B_PARB, B_JTRO, B_EAU, B_GOLD) + tuple(B_TFL): b_.flush()
    B_MARB, B_BUIS, B_TFL, B_PARB, B_JTRO, B_EAU, B_GOLD = B_AV_V
    print('les vides combles : sol nu vu d en haut', int((KV == 1).sum()), 'cases de 40 cm ;', n_vp, 'parterres,', n_vm, 'petits massifs,', n_va, 'petits arbres,',
          n_vf, 'fontaines ;', n_vs, 'sur un socle (en pente) ;', n_vvu, 'pas poses (on les verrait sur l image des combats)')

# ---------- arrêts : une caméra panoramique par arrêt ----------
NOMS = dict(b1='Belvedere', b2='Escalier du belvedere', w1="Chute d'eau", b4='Place du pont', a='Sortie de la Lyre', o="Pied de l'observatoire", v='Voie sacree haut',
            e="Place de l'Etoile", c='Jardins du Chaudron', t='Serres', k='Cratere', y1="Cour d'Elyra", y2='Dans le temple', n1='Quartier nord-ouest', p1='Pilier nord-ouest',
            n4='Ruelle haute', a2='Gradins de la Lyre', wl1='Parc cote ouest', wl2='Sous le parc', g2='Jardins hauts', g3='Jardins bas', p3='Pilier sud-ouest', g4='Rive sud-ouest',
            s1='Jardins du temple ouest', s2='Derriere le temple ouest', s3='Rive du temple', s4='Entree de la cour', s5='Derriere le temple est', s6='Quartier du temple', p4='Pilier allume',
            e2='Pilier est', e3='Sous la tour des guetteurs', e4='Arsenal', ne1='La grande horloge des golems', ne2='Atelier des golems', o2="Derriere l'observatoire", m2='Rive ouest',
            v2='Voie sacree bas', m4='Quai du marche', pk='Parc de la Lyre', ab='Auberge', fg='Forge et fonderie', mk='Grand marche', lb='Grand laboratoire')
if GRAND_ESCALIER: NOMS.update(sE="Haut de l'escalier de l'est", sT="Tournant de l'escalier de l'est", s6="Pied de l'escalier de l'est", m4='Pied du grand escalier', gW='Grand escalier, palier du canal', k='Grand escalier, palier du cratere', gA='Haut du grand escalier')
NOMS.update(sr='Bout du pont du marche', mN='Haut du marche', pR='Entree du passage de la roche', aS='A cote de la scene')
if RECUL_PALAIS: NOMS.update(m4='Pied de la montee du palais', gW='Montee du palais, premier tournant', k='Montee du palais, deuxieme tournant', gA='Haut de la montee du palais')
GE_NOUVEAUX = (['gW', 'gA', 'sE', 'sT'] if GRAND_ESCALIER else []) + ['sr', 'mN', 'pR', 'aS']       # numérotés après les anciens (s3 enlevé le 11 décembre : les numéros après lui reculent d'un)
for i, key in enumerate(sorted(k for k in SP if k not in GE_NOUVEAUX) + GE_NOUVEAUX):
    x, y = SPX[key]; z = ZS[key]
    cam = bpy.data.cameras.new(f'Arret {key}'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; cam.clip_start = 0.05; cam.clip_end = 2000
    ob = bpy.data.objects.new(f'Arret {i+1:02d} {key} - {NOMS.get(key, key)}', cam); ob.location = (wx(x), wy(y), z + 1.6); ob.rotation_euler = (math.pi / 2, 0, 0)
    ob['arret'] = key; C_CAM.objects.link(ob)

# caméras de contrôle
def look_at(ob, target):
    d = Vector(target) - ob.location; ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.cameras.new('Vue ensemble'); cam.lens = 30; cam.clip_end = 3000
ob = bpy.data.objects.new('Vue ensemble', cam); ob.location = (-30, -150 - RECUL * SX, 105); C_CAM.objects.link(ob); look_at(ob, (0, -6 - RECUL * SX / 2, 4)); sc.camera = ob
cam = bpy.data.cameras.new('Vue de dessus'); cam.type = 'ORTHO'; cam.ortho_scale = 142; cam.clip_end = 3000
ob = bpy.data.objects.new('Vue de dessus', cam); ob.location = (0, -RECUL * SX / 2, 200); C_CAM.objects.link(ob)
# La caméra de l'image des combats (jeu/maquettes/combat-barde/images/temple.jpg), mesurée sur cette image le 10 décembre : objectif de 28,8 mm,
# plongée de 15,6°, 12,2 m au-dessus du parvis, dans l'axe du temple, 42,8 m au nord du pied de l'escalier. Dans Blender : regarder par cette caméra,
# et mettre l'image des combats en fond pour voir ce qui se superpose (essais-peinture/calage-combat_traits.jpg).
cam = bpy.data.cameras.new('Image des combats'); cam.lens = 28.8; cam.clip_start = 0.05; cam.clip_end = 3000
ob = bpy.data.objects.new('Camera de l image des combats', cam); ob.location = (wx(TX), wy(YE - 42.76 / 0.2 + RECUL), zc + 12.2 - BAISSE); ob.rotation_euler = (math.pi / 2 - math.radians(15.6), 0, math.pi); C_CAM.objects.link(ob)      # (reculée avec le parvis)
cam = bpy.data.cameras.new('Vue rapprochee'); cam.lens = 35; cam.clip_end = 3000
ob = bpy.data.objects.new('Vue rapprochee', cam); ob.location = (18, -62 - RECUL * SX, 34); C_CAM.objects.link(ob); look_at(ob, (2, -8 - RECUL * SX / 2, 6))

# lumière de travail
sun = bpy.data.lights.new('Soleil de travail', 'SUN'); sun.energy = 2.5; sun.angle = 0.2
so = bpy.data.objects.new('Soleil de travail', sun); so.rotation_euler = (math.radians(50), 0, math.radians(-40)); sc.collection.objects.link(so)
w = bpy.data.worlds.new('Monde'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.6, 0.7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.55

bpy.ops.wm.save_as_mainfile(filepath=HERE + '/Brumeval ville d en bas maquette.blend')
print('objets', len(bpy.data.objects))
# pour mesure_chemins.py : les arrêts (où ils sont vraiment) et, pour chaque chemin, la ligne qu'on suit en marchant
def recul_ligne(P):
    """une ligne du plan d'avant, dans le plan d'après (redécoupée tous les 1 unité : dans la bande, une ligne droite devient courbe)"""
    if not RECUL_PALAIS: return [[float(x), float(y)] for x, y in P]
    if len(P) < 2: return [list(recul_pt(*P[0]))]
    Q = resample([tuple(q) for q in P], 0.1); Q[:, 1] += recul_dy(Q[:, 0], Q[:, 1])           # (finement, puis un point par unité du plan d'après :
    sq_ = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(Q[:, 0]), np.diff(Q[:, 1])))])     #  dans la bande, une unité d'avant en fait jusqu'à six)
    t_ = np.unique(np.concatenate([np.arange(0.0, sq_[-1], 1.0), [sq_[-1]]]))
    return [[float(np.interp(t, sq_, Q[:, 0])), float(np.interp(t, sq_, Q[:, 1]))] for t in t_]
SPX_APRES_ = dict(SPX)
if RECUL_PALAIS: SPX.clear(); SPX.update(SPX_AVANT_)
LIGNES_AV_ = {(a, b): (GE_CHEMINS[(a, b)] if (a, b) in GE_CHEMINS else reg_ligne(a, b)) for a, b in D['edges']}
SPX.clear(); SPX.update(SPX_APRES_)
def recul_z(x, y): return float(recul_dy(x, y)) * KZ
json.dump(dict(venelles=[dict(nom=v_['name'], P=recul_ligne([[float(q) for q in v_['pos'](1.3)[:2]]] + [[float(q[0]), float(q[1])] for q in v_['P'][1:]]),
                              z0=float(v_['h'][0]) - recul_z(*v_['pos'](1.3)[:2]), z1=float(v_['h'][-1]) - recul_z(*v_['P'][-1][:2])) for v_ in VENELLES],
               stops={k: [float(SPX[k][0]), float(SPX[k][1]), float(ZS[k])] for k in SPX},
               edges=[dict(a=a, b=b, P=recul_ligne(LIGNES_AV_[(a, b)]), lacets=(a, b) in GE_CHEMINS) for a, b in D['edges']]
                     + ([dict(a=a, b=b, P=[[float(x), float(y)] for x, y in P_], lacets=True) for (a, b), P_ in MT_CHEMINS.items()] if RECUL_PALAIS else [])),
          open(HERE + '/chemins.json', 'w'), indent=0)
